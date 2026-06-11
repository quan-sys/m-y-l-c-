from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CACHE_DIR = ROOT_DIR / "data" / "cache"
DEFAULT_OUTPUT_DIR = ROOT_DIR / "output" / "legacy_structured_finance_export"

SOURCE_CONFIDENCE = "provisional_structured"
SOURCE_TYPE = "structured_legacy_cache"
FINANCE_SOURCE_NAME = "vnstock_finance_v1"
MARKET_SOURCE_NAME = "legacy_cafef_vnstock_cache"

LEGACY_TO_EXPORT_FIELD = {
    "revenue": "revenue",
    "gross_profit": "gross_profit",
    "financial_income": "financial_income",
    "net_income": "net_income",
    "assets": "total_assets",
    "liabilities": "total_liabilities",
    "equity": "equity",
    "receivables": "receivables",
    "cfo": "cfo",
    "capex": "capex",
}

REQUIRED_FINANCE_FIELDS = [
    "revenue",
    "gross_profit",
    "net_income",
    "total_assets",
    "total_liabilities",
    "equity",
    "cfo",
    "capex",
]

LONG_COLUMNS = [
    "ticker",
    "period",
    "period_type",
    "fiscal_year",
    "field_name",
    "raw_value",
    "value",
    "unit_raw",
    "currency",
    "source_name",
    "source_type",
    "source_confidence",
    "source_url",
    "fetched_at",
    "cache_key",
    "legacy_function",
    "missing_flag",
    "parse_status",
    "notes",
]

WIDE_COLUMNS = [
    "ticker",
    "exchange",
    "company_name",
    "sector_raw",
    "industry_raw",
    "period",
    "period_type",
    "fiscal_year",
    "revenue",
    "gross_profit",
    "net_income",
    "total_assets",
    "total_liabilities",
    "equity",
    "cfo",
    "capex",
    "source_name",
    "source_confidence",
    "provisional_only",
    "fetched_at",
    "finance_completeness_score",
    "missing_fields",
    "source_count",
]

MARKET_COLUMNS = [
    "ticker",
    "exchange",
    "company_name",
    "sector_raw",
    "industry_raw",
    "last_close",
    "last_price_date",
    "avg_volume_10d",
    "avg_volume_20d",
    "avg_volume_60d",
    "trading_days_60d",
    "source_name",
    "source_confidence",
    "fetched_at",
    "stale_price_flag",
    "missing_price_flag",
    "low_liquidity_flag",
]

QUALITY_COLUMNS = [
    "ticker",
    "has_income_statement",
    "has_balance_sheet",
    "has_cash_flow",
    "has_market_price",
    "has_volume",
    "finance_field_count",
    "missing_required_fields",
    "legacy_cache_status",
    "export_status",
    "notes",
]

FORBIDDEN_BIAS_FIELDS = {
    "buy_candidate",
    "fair_value",
    "margin_of_safety",
    "mos",
    "target_price",
    "valuation_score",
    "timing_score",
    "rr",
    "rsi_14",
    "composite_score",
    "sector_rank",
    "tier",
    "reason_code",
    "layer_failed",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export neutral legacy structured finance data.")
    parser.add_argument("--use-cache", action="store_true", help="Read local data/cache only.")
    parser.add_argument("--cache-dir", default=str(DEFAULT_CACHE_DIR))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--confirm-live-fetch", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    cache_dir = Path(args.cache_dir)
    output_dir = Path(args.output_dir)

    if not cache_dir.exists() and not args.confirm_live_fetch:
        print("CACHE_MISSING_LIVE_FETCH_NOT_APPROVED")
        return 2
    if not cache_dir.exists() and args.confirm_live_fetch:
        print("LIVE_FETCH_NOT_IMPLEMENTED_FOR_EXPORT_SAFETY")
        return 2

    result = export_from_cache(cache_dir=cache_dir, output_dir=output_dir)
    print(
        {
            "output_dir": str(output_dir),
            "tickers_exported": result["tickers_exported"],
            "finance_rows_exported": result["finance_rows_exported"],
            "market_rows_exported": result["market_rows_exported"],
            "data_quality_distribution": result["data_quality_distribution"],
            "cache_only": True,
        }
    )
    return 0


def export_from_cache(cache_dir: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)

    universe = _load_universe(cache_dir)
    l1_by_ticker = _load_l1_profiles(cache_dir)
    output_rows = _load_neutral_legacy_output_rows(ROOT_DIR / "output")
    tickers = _discover_tickers(cache_dir, universe, output_rows)

    long_rows: list[dict[str, Any]] = []
    wide_rows: list[dict[str, Any]] = []
    market_rows: list[dict[str, Any]] = []
    quality_rows: list[dict[str, Any]] = []

    for ticker in tickers:
        identity = _identity_for_ticker(ticker, universe, l1_by_ticker, output_rows)
        l4 = _read_json(cache_dir / ticker / "l4.json") or {}
        financials = l4.get("financials") or {}
        fetched_at = _first_text(
            (financials.get("fetched_at") if isinstance(financials, dict) else ""),
            l4.get("_cache_saved_at"),
            identity.get("fetched_at"),
        )

        ticker_long_rows = _finance_long_rows(ticker, financials, fetched_at)
        long_rows.extend(ticker_long_rows)
        latest_wide = _finance_latest_wide(ticker, identity, financials, fetched_at)
        wide_rows.append(latest_wide)
        market = _market_row(ticker, identity, l4, output_rows.get(ticker, {}))
        market_rows.append(market)
        quality_rows.append(_quality_row(ticker, latest_wide, market, bool(l4)))

    _write_csv(output_dir / "legacy_structured_finance_long.csv", LONG_COLUMNS, long_rows)
    _write_csv(output_dir / "legacy_structured_finance_latest_wide.csv", WIDE_COLUMNS, wide_rows)
    _write_csv(output_dir / "legacy_market_liquidity.csv", MARKET_COLUMNS, market_rows)
    _write_csv(output_dir / "legacy_data_quality_flags.csv", QUALITY_COLUMNS, quality_rows)

    quality_distribution = Counter(row["export_status"] for row in quality_rows)
    summary = {
        "tickers_exported": len(tickers),
        "finance_rows_exported": len(long_rows),
        "market_rows_exported": len(market_rows),
        "data_quality_distribution": dict(sorted(quality_distribution.items())),
        "generated_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
    }
    (output_dir / "legacy_export_run_summary.md").write_text(_summary_markdown(summary), encoding="utf-8")
    return summary


def _load_universe(cache_dir: Path) -> dict[str, dict[str, Any]]:
    payload = _read_json(cache_dir / "_market" / "universe.json") or {}
    rows = payload.get("tickers") if isinstance(payload, dict) else []
    out: dict[str, dict[str, Any]] = {}
    for row in rows or []:
        ticker = _ticker(row.get("ticker") or row.get("symbol"))
        if ticker:
            item = dict(row)
            item["fetched_at"] = payload.get("fetched_at", "")
            out[ticker] = item
    return out


def _load_l1_profiles(cache_dir: Path) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for item in sorted(cache_dir.iterdir()) if cache_dir.exists() else []:
        if not item.is_dir() or item.name.startswith("_"):
            continue
        payload = _read_json(item / "l1.json")
        if isinstance(payload, dict):
            ticker = _ticker(payload.get("ticker") or item.name)
            if ticker:
                out[ticker] = payload
    return out


def _load_neutral_legacy_output_rows(output_root: Path) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    for name in ["shortlist.csv", "watchlist.csv", "filtered.csv"]:
        path = output_root / name
        if not path.exists():
            continue
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                ticker = _ticker(row.get("ticker"))
                if not ticker:
                    continue
                clean = {key: value for key, value in row.items() if key and key.lower() not in FORBIDDEN_BIAS_FIELDS}
                rows.setdefault(ticker, clean)
    return rows


def _discover_tickers(
    cache_dir: Path,
    universe: dict[str, dict[str, Any]],
    output_rows: dict[str, dict[str, Any]],
) -> list[str]:
    tickers = set(universe) | set(output_rows)
    if cache_dir.exists():
        for item in cache_dir.iterdir():
            if item.is_dir() and not item.name.startswith("_"):
                tickers.add(_ticker(item.name))
    return sorted(t for t in tickers if t)


def _identity_for_ticker(
    ticker: str,
    universe: dict[str, dict[str, Any]],
    l1_by_ticker: dict[str, dict[str, Any]],
    output_rows: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    uni = universe.get(ticker, {})
    l1 = l1_by_ticker.get(ticker, {})
    legacy = output_rows.get(ticker, {})
    sector_path = l1.get("sector_path") if isinstance(l1.get("sector_path"), list) else []
    return {
        "ticker": ticker,
        "exchange": _first_text(legacy.get("exchange"), l1.get("exchange"), uni.get("exchange")),
        "company_name": _first_text(legacy.get("company_name"), l1.get("company_name"), uni.get("company_name")),
        "sector_raw": _first_text(legacy.get("sector"), l1.get("sector_text")),
        "industry_raw": _first_text(legacy.get("group"), sector_path[-1] if sector_path else ""),
        "fetched_at": _first_text(l1.get("fetched_at"), uni.get("fetched_at")),
    }


def _finance_long_rows(ticker: str, financials: dict[str, Any], fetched_at: str) -> list[dict[str, Any]]:
    headers = [str(item) for item in financials.get("headers") or []]
    history = financials.get("history") or {}
    source_name = financials.get("source") or FINANCE_SOURCE_NAME
    provider = financials.get("provider") or ""
    rows: list[dict[str, Any]] = []
    for legacy_field, export_field in LEGACY_TO_EXPORT_FIELD.items():
        values = history.get(legacy_field) if isinstance(history, dict) else []
        if not isinstance(values, list):
            continue
        for idx, raw_value in enumerate(values):
            value = _to_number(raw_value)
            if value is None:
                continue
            period = headers[idx] if idx < len(headers) else ""
            rows.append(
                {
                    "ticker": ticker,
                    "period": period,
                    "period_type": "year" if re.fullmatch(r"20\d{2}", period) else "",
                    "fiscal_year": period if re.fullmatch(r"20\d{2}", period) else "",
                    "field_name": export_field,
                    "raw_value": raw_value,
                    "value": value,
                    "unit_raw": "legacy_source_unit_unverified",
                    "currency": "",
                    "source_name": source_name,
                    "source_type": SOURCE_TYPE,
                    "source_confidence": SOURCE_CONFIDENCE,
                    "source_url": "",
                    "fetched_at": fetched_at,
                    "cache_key": f"{ticker}/l4.json",
                    "legacy_function": "fetch_vnstock_financial_statements",
                    "missing_flag": False,
                    "parse_status": "PARSED_FROM_LEGACY_CACHE",
                    "notes": f"provider={provider}; not official verified BCTC",
                }
            )
    return rows


def _finance_latest_wide(
    ticker: str,
    identity: dict[str, Any],
    financials: dict[str, Any],
    fetched_at: str,
) -> dict[str, Any]:
    latest = financials.get("latest") or {}
    row = {column: "" for column in WIDE_COLUMNS}
    row.update(
        {
            "ticker": ticker,
            "exchange": identity.get("exchange", ""),
            "company_name": identity.get("company_name", ""),
            "sector_raw": identity.get("sector_raw", ""),
            "industry_raw": identity.get("industry_raw", ""),
            "period": str(financials.get("year") or ""),
            "period_type": "year" if financials.get("year") else "",
            "fiscal_year": str(financials.get("year") or ""),
            "source_name": financials.get("source") or FINANCE_SOURCE_NAME if latest else "",
            "source_confidence": SOURCE_CONFIDENCE,
            "provisional_only": True,
            "fetched_at": fetched_at,
        }
    )
    for legacy_field, export_field in LEGACY_TO_EXPORT_FIELD.items():
        if export_field not in row:
            continue
        value = _to_number(latest.get(legacy_field)) if isinstance(latest, dict) else None
        if value is not None:
            row[export_field] = value
    present = [field for field in REQUIRED_FINANCE_FIELDS if row.get(field) not in ("", None)]
    missing = [field for field in REQUIRED_FINANCE_FIELDS if field not in present]
    row["finance_completeness_score"] = round(len(present) / len(REQUIRED_FINANCE_FIELDS), 4)
    row["missing_fields"] = ";".join(missing)
    row["source_count"] = 1 if present else 0
    return row


def _market_row(
    ticker: str,
    identity: dict[str, Any],
    l4: dict[str, Any],
    legacy_output: dict[str, Any],
) -> dict[str, Any]:
    avg_volume_10d = _cafef_indicator_value(l4, "KhopLenh10Phien")
    last_close = _to_number(legacy_output.get("price"))
    fetched_at = _first_text(l4.get("_cache_saved_at"), identity.get("fetched_at"))
    has_price = last_close is not None
    has_volume = avg_volume_10d is not None
    return {
        "ticker": ticker,
        "exchange": identity.get("exchange", ""),
        "company_name": identity.get("company_name", ""),
        "sector_raw": identity.get("sector_raw", ""),
        "industry_raw": identity.get("industry_raw", ""),
        "last_close": last_close if has_price else "",
        "last_price_date": "",
        "avg_volume_10d": avg_volume_10d if has_volume else "",
        "avg_volume_20d": "",
        "avg_volume_60d": "",
        "trading_days_60d": "",
        "source_name": MARKET_SOURCE_NAME if has_price or has_volume else "",
        "source_confidence": SOURCE_CONFIDENCE,
        "fetched_at": fetched_at,
        "stale_price_flag": True if has_price else "",
        "missing_price_flag": not has_price,
        "low_liquidity_flag": bool(has_volume and avg_volume_10d < 1000),
    }


def _quality_row(
    ticker: str,
    finance_row: dict[str, Any],
    market_row: dict[str, Any],
    has_l4_cache: bool,
) -> dict[str, Any]:
    income_fields = ["revenue", "gross_profit", "net_income"]
    balance_fields = ["total_assets", "total_liabilities", "equity"]
    cash_flow_fields = ["cfo", "capex"]
    present_fields = [field for field in REQUIRED_FINANCE_FIELDS if finance_row.get(field) not in ("", None)]
    missing_fields = [field for field in REQUIRED_FINANCE_FIELDS if field not in present_fields]
    has_market_price = market_row.get("last_close") not in ("", None)
    has_volume = (
        market_row.get("avg_volume_10d") not in ("", None)
        or market_row.get("avg_volume_20d") not in ("", None)
        or market_row.get("avg_volume_60d") not in ("", None)
    )
    if not has_l4_cache:
        export_status = "CACHE_MISSING"
    elif not present_fields and not has_market_price and not has_volume:
        export_status = "INSUFFICIENT_DATA"
    elif has_market_price and has_volume and len(present_fields) >= 4:
        export_status = "OK_FOR_PROVISIONAL_SCREEN"
    else:
        export_status = "PARTIAL_PROVISIONAL_DATA"
    return {
        "ticker": ticker,
        "has_income_statement": any(finance_row.get(field) not in ("", None) for field in income_fields),
        "has_balance_sheet": any(finance_row.get(field) not in ("", None) for field in balance_fields),
        "has_cash_flow": any(finance_row.get(field) not in ("", None) for field in cash_flow_fields),
        "has_market_price": has_market_price,
        "has_volume": has_volume,
        "finance_field_count": len(present_fields),
        "missing_required_fields": ";".join(missing_fields),
        "legacy_cache_status": "L4_CACHE_PRESENT" if has_l4_cache else "L4_CACHE_MISSING",
        "export_status": export_status,
        "notes": "provisional structured data only; missing values were not zero-filled",
    }


def _cafef_indicator_value(l4: dict[str, Any], code: str) -> float | None:
    raw_rows = ((l4.get("indicators") or {}).get("raw") or []) if isinstance(l4, dict) else []
    for row in raw_rows:
        if str(row.get("Code") or "").strip().lower() == code.lower():
            return _to_number(row.get("Value"))
    return None


def _read_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return None


def _write_csv(path: Path, columns: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _summary_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# Legacy Structured Finance Export Summary",
        "",
        "## Run",
        f"- generated_at: {summary['generated_at']}",
        "- mode: cache_only",
        "- live_fetch_used: No",
        "",
        "## Counts",
        f"- tickers_exported: {summary['tickers_exported']}",
        f"- finance_rows_exported: {summary['finance_rows_exported']}",
        f"- market_rows_exported: {summary['market_rows_exported']}",
        "",
        "## Data Quality Distribution",
    ]
    for status, count in summary["data_quality_distribution"].items():
        lines.append(f"- {status}: {count}")
    lines.extend(
        [
            "",
            "## Safety",
            "- All finance rows are marked provisional_structured.",
            "- Missing finance values were not inferred or zero-filled.",
            "- Buy/sell/target/fair_value/margin_of_safety/timing fields were not exported.",
            "- No OCR, PDF parsing, REAL-DATA-02, Step19, or 01I-G reconciliation was run.",
        ]
    )
    return "\n".join(lines) + "\n"


def _to_number(value: Any) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return None
    text = text.replace("\u00a0", "").replace(",", "")
    text = text.replace("%", "")
    try:
        return float(text)
    except ValueError:
        return None


def _ticker(value: Any) -> str:
    return str(value or "").strip().upper()


def _first_text(*values: Any) -> str:
    for value in values:
        text = str(value or "").strip()
        if text:
            return text
    return ""


if __name__ == "__main__":
    raise SystemExit(main())
