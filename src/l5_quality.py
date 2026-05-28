from __future__ import annotations

import time
from statistics import mean
from typing import Any

from .utils import Cache, Fetcher, RunLogger, elapsed, safe_div, score_between


KILL_THRESHOLD = 7.0


def _audit_data_unavailable(rec: dict[str, Any]) -> bool:
    audit = rec.get("layers", {}).get("L2")
    if not isinstance(audit, dict) or not audit:
        return True
    flags = audit.get("flags") or []
    failed_flags = ("PDF_FETCH_FAIL", "AUDIT_LOOKUP_FAIL", "PDF_NOT_FOUND")
    return bool(
        audit.get("not_found")
        or "audit_not_parseable" in flags
        or any(str(flag).startswith(failed_flags) for flag in flags)
        or (not audit.get("documents") and not audit.get("parse_results") and audit.get("audit_penalty") in (None, 0))
    )


def _audit_penalty(rec: dict[str, Any]) -> tuple[float, bool]:
    if _audit_data_unavailable(rec):
        # null audit = data unavailable, penalize conservatively
        audit_penalty = -3
        return float(audit_penalty), True
    audit_penalty = rec.get("audit_penalty")
    if audit_penalty is None:
        audit_penalty = rec.get("layers", {}).get("L2", {}).get("audit_penalty")
    if audit_penalty is None:
        # null audit = data unavailable, penalize conservatively
        audit_penalty = -3
        return float(audit_penalty), True
    return float(audit_penalty), False


def _quality_score(rec: dict[str, Any]) -> tuple[float, dict[str, Any]]:
    fin = rec.get("financials", {})
    latest = fin.get("latest", {})
    hist = fin.get("history", {})
    audit_penalty, audit_data_unavailable = _audit_penalty(rec)
    score = 10.0 + audit_penalty
    details: dict[str, Any] = {
        "base": 10.0,
        "audit_penalty": audit_penalty,
        "audit_data_unavailable": audit_data_unavailable,
    }

    rp_penalty = 0.0
    receivables_assets = safe_div(latest.get("receivables"), latest.get("assets"))
    if receivables_assets is not None:
        rp_penalty = max(0.0, (receivables_assets - 0.20) * 10.0)
    score -= rp_penalty
    details["related_party_proxy_penalty"] = round(rp_penalty, 2)

    payout_penalty = 0.0
    cfo = latest.get("cfo")
    ni = latest.get("net_income")
    if ni and cfo is not None and cfo < ni * 0.5:
        payout_penalty = 1.0
    score -= payout_penalty
    details["payout_inconsistency_penalty"] = payout_penalty

    roe = safe_div(latest.get("net_income"), latest.get("equity"))
    roe_bonus = max(0.0, min(1.0, ((roe or 0) - 0.15) * 5.0))
    score += roe_bonus
    details["roe_peer_bonus"] = round(roe_bonus, 2)
    return round(max(0.0, min(10.0, score)), 2), details


def run(records: list[dict[str, Any]], cache: Cache, fetcher: Fetcher, logger: RunLogger) -> None:
    start = time.monotonic()
    killed = 0
    scores: list[float] = []
    for rec in records:
        if not rec.get("active", True):
            continue
        ticker = rec["ticker"]
        cached = cache.load_ticker(ticker, "l5")
        if cached and not _audit_data_unavailable(rec):
            payload = cached
        else:
            quality, details = _quality_score(rec)
            payload = {"quality_score": quality, "details": details}
            if not cached:
                cache.save_ticker(ticker, "l5", payload)
        rec.setdefault("layers", {})["L5"] = payload
        rec["quality_score"] = float(payload.get("quality_score") or 0)
        scores.append(rec["quality_score"])
        if rec["quality_score"] < KILL_THRESHOLD:
            rec.update({"active": False, "reason_code": "L5_QUALITY", "layer_failed": "L5"})
            killed += 1
            logger.ticker(ticker, "L5", "killed", f"quality={rec['quality_score']:.2f}")
        else:
            logger.ticker(ticker, "L5", "pass", f"quality={rec['quality_score']:.2f}")
    avg = mean(scores) if scores else 0
    logger.log(f"✅ L5 done | killed:{killed} | avg_quality:{avg:.1f} | time: {elapsed(start)}")
