from __future__ import annotations

import time
from collections import Counter
from typing import Any

from .kpi_config import classify_sector
from .provider import fetch_sector_profile
from .utils import Cache, Fetcher, RunLogger, elapsed


def run(records: list[dict[str, Any]], cache: Cache, fetcher: Fetcher, logger: RunLogger) -> None:
    start = time.monotonic()
    counts: Counter[str] = Counter()
    for rec in records:
        ticker = rec["ticker"]
        try:
            payload = fetch_sector_profile(ticker, rec.get("exchange", ""), cache, fetcher)
            group, profile = classify_sector(payload.get("sector_text", ""), payload.get("company_name", ""))
            rec.update(
                {
                    "company_name": payload.get("company_name") or rec.get("company_name", ""),
                    "sector": payload.get("sector_text") or "Unknown",
                    "group": group,
                    "profile": profile,
                }
            )
            rec.setdefault("layers", {})["L1"] = payload | {"group": group, "profile": profile}
            counts[group] += 1
            logger.ticker(ticker, "L1", "ok", f"{group}/{profile}")
        except Exception as exc:
            rec.update({"sector": "Unknown", "group": "UNKNOWN", "profile": "Defensive"})
            rec.setdefault("layers", {})["L1"] = {"error": str(exc), "group": "UNKNOWN", "profile": "Defensive"}
            counts["UNKNOWN"] += 1
            logger.ticker(ticker, "L1", "soft_error", str(exc))

    logger.log(
        "✅ L1 done | "
        f"A:{counts['A']} B:{counts['B']} C:{counts['C']} D:{counts['D']} unknown:{counts['UNKNOWN']} | "
        f"time: {elapsed(start)}"
    )

