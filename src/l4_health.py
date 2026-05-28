from __future__ import annotations

import time
from datetime import datetime
from statistics import mean
from typing import Any

from .data_sanity import sanity_check
from .kpi_config import score_health
from .provider import fetch_financial_indicators, fetch_vnstock_financial_statements
from .utils import Cache, Fetcher, RunLogger, elapsed, parse_number


KILL_THRESHOLD = 6.0


def _price_history_for_sanity(ticker: str, rec: dict[str, Any], cache: Cache) -> dict[str, Any] | None:
    cached_l7 = cache.load_ticker(ticker, "l7", ttl_days=None) or {}
    prices = cached_l7.get("prices")
    if isinstance(prices, list) and prices:
        return {"prices": prices}

    cached_l6 = cache.load_ticker(ticker, "l6", ttl_days=None) or {}
    cached_l4 = cache.load_ticker(ticker, "l4", ttl_days=None) or {}
    indicators = rec.get("indicators") or cached_l4.get("indicators") or {}
    price = _first_number(
        cached_l6.get("price"),
        rec.get("price"),
        indicators.get("price"),
        indicators.get("last_price"),
        _price_from_pe_eps(indicators),
    )
    volume = _first_number(
        cached_l6.get("volume"),
        rec.get("volume"),
        _raw_indicator_value(indicators, {"khoplenh10phien", "klgd10phien"}),
    )
    if price is None and volume is None:
        return None

    row = {
        "date": rec.get("last_trade_date") or datetime.now().strftime("%Y-%m-%d"),
        "close": price,
        "volume": volume if volume is not None else 0,
    }
    return {"prices": [row for _ in range(30)]}


def _first_number(*values: Any) -> float | None:
    for value in values:
        parsed = parse_number(value)
        if parsed is not None:
            return parsed
    return None


def _price_from_pe_eps(indicators: dict[str, Any]) -> float | None:
    pe = parse_number(indicators.get("pe"))
    eps = parse_number(indicators.get("eps"))
    if pe is None or eps is None or pe <= 0 or eps <= 0:
        return None
    price = pe * eps
    if price > 500 and price / 1000 <= 500:
        price = price / 1000
    return price


def _raw_indicator_value(indicators: dict[str, Any], codes: set[str]) -> Any:
    for row in indicators.get("raw") or []:
        code = str(row.get("Code") or row.get("Text") or "").lower()
        code = "".join(ch for ch in code if ch.isalnum())
        if code in codes:
            return row.get("Value")
    return None


def run(records: list[dict[str, Any]], cache: Cache, fetcher: Fetcher, logger: RunLogger, macro: dict[str, Any]) -> None:
    start = time.monotonic()
    killed = 0
    scores: list[float] = []
    macro_scores = macro.get("macro_score", {})
    for rec in records:
        if not rec.get("active", True):
            continue
        ticker = rec["ticker"]
        sanity_ok, sanity_reason = sanity_check(ticker, _price_history_for_sanity(ticker, rec, cache))
        if not sanity_ok:
            payload = {
                "sanity": {"pass": False, "reason_code": sanity_reason},
                "indicators": {},
                "financials": {},
                "kpi_scores": {},
                "health_score": 0.0,
            }
            rec.setdefault("layers", {})["L4"] = payload
            rec["indicators"] = {}
            rec["financials"] = {}
            rec["health_score"] = 0.0
            scores.append(rec["health_score"])
            rec.update({"active": False, "reason_code": sanity_reason, "layer_failed": "L4"})
            killed += 1
            logger.ticker(ticker, "L4", "killed", sanity_reason)
            continue

        cached = cache.load_ticker(ticker, "l4")
        if cached:
            payload = cached
        else:
            try:
                indicators = fetch_financial_indicators(ticker, fetcher)
                financials = fetch_vnstock_financial_statements(ticker)
                health, kpis = score_health(rec.get("profile", "Defensive"), financials, indicators, macro_scores.get(rec.get("group"), 0))
                payload = {"indicators": indicators, "financials": financials, "kpi_scores": kpis, "health_score": health}
            except Exception as exc:
                payload = {"error": str(exc), "indicators": {}, "financials": {}, "kpi_scores": {}, "health_score": 0.0}
            cache.save_ticker(ticker, "l4", payload)

        rec.setdefault("layers", {})["L4"] = payload
        rec["indicators"] = payload.get("indicators", {})
        rec["financials"] = payload.get("financials", {})
        rec["health_score"] = float(payload.get("health_score") or 0)
        scores.append(rec["health_score"])
        if rec["health_score"] < KILL_THRESHOLD:
            rec.update({"active": False, "reason_code": "L4_HEALTH", "layer_failed": "L4"})
            killed += 1
            logger.ticker(ticker, "L4", "killed", f"health={rec['health_score']:.2f}")
        else:
            logger.ticker(ticker, "L4", "pass", f"health={rec['health_score']:.2f}")
    avg = mean(scores) if scores else 0
    logger.log(f"✅ L4 done | killed:{killed} | avg_health:{avg:.1f} | time: {elapsed(start)}")
