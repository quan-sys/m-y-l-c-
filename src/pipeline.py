from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import l0_macro, l1_classify, l2_audit, l3_cycle, l4_health, l5_quality, l6_valuation, l7_timing
from src.provider import fetch_universe, load_universe_file
from src.report_gen import write_outputs
from src.utils import Cache, Fetcher, IPBlockDetected, PipelineStop, RunLogger, estimate_runtime, ensure_dirs


SECTOR_GROUPS = ("A", "B", "C", "D", "UNKNOWN")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="VN stock pipeline L0-L7")
    parser.add_argument("--universe-file", type=Path, default=None, help="Optional CSV with ticker/exchange columns")
    parser.add_argument("--max-tickers", type=int, default=None, help="Limit tickers for smoke runs")
    parser.add_argument("--confirm-full-fetch", action="store_true", help="Required before fetching the full ~1500 ticker universe")
    parser.add_argument("--use-cache", action="store_true", default=True)
    parser.add_argument("--no-cache", action="store_false", dest="use_cache")
    parser.add_argument("--estimate-only", action="store_true", help="Print full-run estimate and exit")
    return parser.parse_args()


def active_count(records: list[dict[str, Any]]) -> int:
    return sum(1 for r in records if r.get("active", True))


def snapshot_funnel(records: list[dict[str, Any]], label: str) -> dict[str, Any]:
    return {"label": label, "count": active_count(records)}


def normalize(value: float | None, low: float, high: float) -> float:
    if value is None:
        return 0.0
    return max(0.0, min(1.0, (value - low) / (high - low)))


def sector_group(rec: dict[str, Any]) -> str:
    group = str(rec.get("sector_group") or rec.get("group") or "UNKNOWN").upper()
    return group if group in SECTOR_GROUPS else "UNKNOWN"


def composite_score(rec: dict[str, Any]) -> float:
    mos_norm = normalize(rec.get("mos"), 0.15, 0.60)
    quality_norm = normalize(rec.get("quality_score"), 6.0, 10.0)
    health_norm = normalize(rec.get("health_score"), 5.0, 10.0)
    rr_norm = normalize(rec.get("rr"), 2.0, 5.0)
    return round(10 * (0.40 * mos_norm + 0.30 * quality_norm + 0.20 * health_norm + 0.10 * rr_norm), 2)


def apply_sector_ranking(records: list[dict[str, Any]], logger: RunLogger) -> None:
    grouped: dict[str, list[dict[str, Any]]] = {group: [] for group in SECTOR_GROUPS}
    for rec in records:
        group = sector_group(rec)
        rec["sector_group"] = group
        if group == "UNKNOWN":
            rec["note"] = "sector unverified"
        if rec.get("active", True):
            rec["composite_score"] = composite_score(rec)
            grouped[group].append(rec)

    shortlist: list[dict[str, Any]] = []
    watchlist: list[dict[str, Any]] = []
    for group in SECTOR_GROUPS:
        ranked = sorted(grouped[group], key=lambda r: r.get("composite_score", 0), reverse=True)
        for idx, rec in enumerate(ranked, 1):
            rec["sector_rank"] = idx
        shortlist.extend(ranked[:2])
        watchlist.extend(ranked[2:5])

    shortlist = sorted(shortlist, key=lambda r: r.get("composite_score", 0), reverse=True)[:10]
    shortlist_ids = {id(rec) for rec in shortlist}
    watchlist = [rec for rec in sorted(watchlist, key=lambda r: r.get("composite_score", 0), reverse=True) if id(rec) not in shortlist_ids][:20]
    selected = {id(rec) for rec in shortlist + watchlist}

    for idx, rec in enumerate(shortlist, 1):
        rec["rank"] = idx
        rec["tier"] = "SHORTLIST"
    for idx, rec in enumerate(watchlist, 1):
        rec["rank"] = idx
        rec["tier"] = "WATCHLIST"
    for rec in records:
        if id(rec) in selected:
            continue
        if rec.get("active", True):
            rec["reason_code"] = "LOW_COMPOSITE_IN_SECTOR"
            rec["layer_failed"] = "RANK"
        rec["tier"] = "FILTERED"
    logger.log(f"Sector ranking done | shortlist:{len(shortlist)} | watchlist:{len(watchlist)}")


def enforce_full_fetch_gate(args: argparse.Namespace, cache: Cache, logger: RunLogger) -> None:
    cached = cache.load_market("universe")
    cached_count = len(cached.get("tickers", [])) if cached else 0
    planned_count = args.max_tickers or cached_count or 1500
    full_like = args.max_tickers is None or args.max_tickers > 100
    needs_universe_discovery = args.universe_file is None and cached_count == 0
    if args.estimate_only or (
        not args.confirm_full_fetch and (needs_universe_discovery or (full_like and cached_count < planned_count))
    ):
        estimate = estimate_runtime(1500 if planned_count < 1000 else planned_count)
        logger.log("Full-fetch approval gate reached. No full universe fetch has started.")
        logger.log(json.dumps(estimate, ensure_ascii=False, indent=2))
        raise PipelineStop(
            "CONFIRM_FULL_FETCH_REQUIRED: rerun with --confirm-full-fetch after user approval. "
            f"Estimated runtime: {estimate['runtime_human']} for ~{estimate['ticker_count']} tickers."
        )


def load_universe(args: argparse.Namespace, cache: Cache, fetcher: Fetcher, logger: RunLogger) -> list[dict[str, Any]]:
    if args.universe_file:
        records = load_universe_file(args.universe_file)
        logger.log(f"Universe loaded from file | tickers:{len(records)}")
    else:
        records = fetch_universe(cache, fetcher, logger, use_cache=args.use_cache)
    if args.max_tickers:
        records = records[: args.max_tickers]
        logger.log(f"Universe limited | max_tickers:{args.max_tickers}")
    for rec in records:
        rec["active"] = True
        rec["reason_code"] = ""
        rec["layer_failed"] = ""
        rec["layers"] = {}
        rec["rank"] = ""
        rec["tier"] = ""
    return records


def check_fetch_error_stop(records: list[dict[str, Any]], fetcher: Fetcher, logger: RunLogger) -> None:
    if not records:
        return
    # Stop if network errors exceed 30% of total tickers. This uses request
    # errors, capped by ticker count, as a conservative operational signal.
    if fetcher.error_count > len(records) * 0.30:
        summary = fetcher.errors[-20:]
        logger.log("STOP: Fetch error rate exceeded 30% of total tickers.")
        logger.log(json.dumps(summary, ensure_ascii=False, indent=2))
        raise PipelineStop("FETCH_ERROR_RATE_GT_30_PERCENT")


def main() -> int:
    ensure_dirs()
    args = parse_args()
    logger = RunLogger()
    cache = Cache()
    fetcher = Fetcher(logger)
    started = time.monotonic()
    try:
        enforce_full_fetch_gate(args, cache, logger)
        macro = l0_macro.run(cache, fetcher, logger)
        records = load_universe(args, cache, fetcher, logger)
        if not records:
            raise PipelineStop("No tickers available in universe.")
        funnel: list[dict[str, Any]] = [{"label": "Universe", "count": len(records)}]

        l1_classify.run(records, cache, fetcher, logger)
        check_fetch_error_stop(records, fetcher, logger)

        l2_audit.run(records, cache, fetcher, logger)
        funnel.append(snapshot_funnel(records, "After L2"))
        check_fetch_error_stop(records, fetcher, logger)

        l3_cycle.run(records, cache, fetcher, logger, macro)
        funnel.append(snapshot_funnel(records, "After L3"))

        l4_health.run(records, cache, fetcher, logger, macro)
        funnel.append(snapshot_funnel(records, "After L4"))
        check_fetch_error_stop(records, fetcher, logger)

        l5_quality.run(records, cache, fetcher, logger)
        funnel.append(snapshot_funnel(records, "After L5"))

        l6_valuation.run(records, cache, fetcher, logger)
        funnel.append(snapshot_funnel(records, "After L6"))
        check_fetch_error_stop(records, fetcher, logger)

        l7_timing.run(records, cache, fetcher, logger)
        funnel.append(snapshot_funnel(records, "After L7"))

        apply_sector_ranking(records, logger)
        output_counts = write_outputs(records, macro, funnel)
        if output_counts["shortlist"] == 0:
            logger.log('WARNING: no candidates passed all gates')
        logger.log(f"Outputs ready in {Path('output').as_posix()} | elapsed:{time.monotonic() - started:.1f}s")
        return 0
    except IPBlockDetected as exc:
        logger.log(f"STOP: IP block detected | {exc}")
        return 2
    except PipelineStop as exc:
        logger.log(f"STOP: {exc}")
        return 2
    except KeyboardInterrupt:
        logger.log("STOP: interrupted by user")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
