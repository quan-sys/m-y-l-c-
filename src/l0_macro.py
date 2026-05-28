from __future__ import annotations

import re
import time
from datetime import datetime, timedelta
from typing import Any

from .kpi_config import macro_score_by_group
from .utils import Cache, Fetcher, MACRO_PATH, RunLogger, elapsed, parse_number


MACRO_TTL_DAYS = 7


def _macro_cache_fresh(data: dict[str, Any]) -> bool:
    raw = data.get("fetched_at")
    try:
        saved_at = datetime.fromisoformat(str(raw).replace("Z", "+00:00")) if raw else datetime.fromtimestamp(MACRO_PATH.stat().st_mtime)
        if saved_at.tzinfo is not None:
            saved_at = saved_at.astimezone().replace(tzinfo=None)
    except Exception:
        return False
    return datetime.now() - saved_at <= timedelta(days=MACRO_TTL_DAYS)


def run(cache: Cache, fetcher: Fetcher, logger: RunLogger) -> dict[str, Any]:
    start = time.monotonic()
    if MACRO_PATH.exists():
        try:
            import json

            data = json.loads(MACRO_PATH.read_text(encoding="utf-8"))
            if data.get("macro_score") and _macro_cache_fresh(data):
                logger.log(f"✅ L0 done | macro_score loaded | time: {elapsed(start)}")
                return data
        except Exception:
            pass

    data: dict[str, Any] = {
        "usd_vnd": None,
        "usd_vnd_change_yoy": None,
        "sbv_rate": None,
        "cpi_yoy": None,
        "credit_growth_ytd": None,
        "fdi_6m": None,
        "fed_rate": None,
        "source": "vietstock/cafef best-effort with neutral fallback",
        "fetched_at": datetime.now().isoformat(),
        "notes": [],
    }

    # The requested macro sources include SBV/Fed, but those domains are not in
    # the task whitelist. We only probe whitelisted Vietstock/CafeF pages and
    # otherwise keep neutral values rather than requesting a new domain.
    for url in ("https://finance.vietstock.vn/du-lieu-vi-mo.htm", "https://cafef.vn/vi-mo-dau-tu.chn"):
        try:
            text = fetcher.get_text(url)
            lower = text.lower()
            cpi = re.search(r"cpi[^0-9\-]{0,40}([0-9]+(?:[,.][0-9]+)?)\s*%", lower)
            credit = re.search(r"t[ií]n d[uụ]ng[^0-9\-]{0,60}([0-9]+(?:[,.][0-9]+)?)\s*%", lower)
            if cpi and data["cpi_yoy"] is None:
                data["cpi_yoy"] = parse_number(cpi.group(1))
            if credit and data["credit_growth_ytd"] is None:
                data["credit_growth_ytd"] = parse_number(credit.group(1))
        except Exception as exc:
            data["notes"].append(f"macro probe failed: {url} | {exc}")

    data["macro_score"] = macro_score_by_group(data)
    MACRO_PATH.parent.mkdir(parents=True, exist_ok=True)
    import json

    MACRO_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.log(f"✅ L0 done | macro_score loaded | time: {elapsed(start)}")
    return data
