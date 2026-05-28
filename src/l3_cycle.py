from __future__ import annotations

import time
from typing import Any

from .utils import Cache, Fetcher, RunLogger, elapsed, safe_div


def run(records: list[dict[str, Any]], cache: Cache, fetcher: Fetcher, logger: RunLogger, macro: dict[str, Any]) -> None:
    start = time.monotonic()
    killed = 0
    remaining = 0
    credit = macro.get("credit_growth_ytd")
    for rec in records:
        if not rec.get("active", True):
            continue
        ticker = rec["ticker"]
        group = rec.get("group")
        cached = cache.load_ticker(ticker, "l3")
        if cached:
            payload = cached
            kill = bool(payload.get("hard_kill"))
        else:
            payload = {"skipped": group == "A", "checks": []}
            kill = False
            if group == "A":
                payload["checks"].append("Group A skip")
            elif group == "B":
                if credit is not None and credit > 18:
                    payload["checks"].append("credit_growth_gt_18")
                    # NPL trend is not consistently public in CafeF; keep as flag only.
            elif group == "D":
                latest = rec.get("financial_preview", {}).get("latest", {})
                ratio = safe_div(latest.get("receivables"), latest.get("assets"))
                payload["receivables_assets"] = ratio
                if ratio is not None and ratio > 0.40:
                    kill = True
                    payload["hard_kill"] = True
            elif group == "C":
                # Commodity 10y spreads require non-whitelisted commodity sources. Use
                # macro proxy and keep neutral unless local cache provides a spread.
                payload["commodity_proxy"] = "neutral"
            cache.save_ticker(ticker, "l3", payload)

        rec.setdefault("layers", {})["L3"] = payload
        if kill:
            rec.update({"active": False, "reason_code": "L3_CYCLE", "layer_failed": "L3"})
            killed += 1
            logger.ticker(ticker, "L3", "killed", "L3_CYCLE")
        else:
            remaining += 1
            logger.ticker(ticker, "L3", "pass")
    logger.log(f"✅ L3 done | killed:{killed} | remaining:{remaining} | time: {elapsed(start)}")
