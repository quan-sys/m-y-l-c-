from __future__ import annotations

import math
import time
from statistics import mean
from typing import Any

from .provider import fetch_dividends, fetch_realtime_header
from .utils import Cache, Fetcher, RunLogger, elapsed, safe_div


def _fair_value_error(price: float | None, fair_value: float | None) -> bool:
    if fair_value is None:
        return False
    if fair_value <= 0:
        return True
    return bool(price and price > 0 and (fair_value / price) > 20)


def _calc_valuation(rec: dict[str, Any], market: dict[str, Any], dividends: dict[str, Any]) -> dict[str, Any]:
    price = market.get("price") or rec.get("price")
    indicators = rec.get("indicators", {})
    fin = rec.get("financials", {})
    latest = fin.get("latest", {})
    eps = indicators.get("eps")
    bvps = indicators.get("bvps")
    pb = indicators.get("pb")
    pe = indicators.get("pe")
    roe = safe_div(latest.get("net_income"), latest.get("equity")) or 0.10
    profile = rec.get("profile", "Defensive")
    fair = None
    method = profile

    if price is None:
        return {"price": None, "fair_value": None, "mos": -1.0, "method": method, "error": "missing price"}

    if profile == "Banking" and bvps:
        g, ke = 0.05, 0.13
        justified_pb = max(0.4, min(3.0, (roe - g) / (ke - g))) if ke > g else 1.0
        fair = justified_pb * bvps
        method = "Banking justified PB"
    elif profile == "Cyclical":
        eps_base = eps or safe_div(latest.get("net_income"), 1_000_000_000)
        fair = (eps_base or 0) * 10.0 if eps_base else None
        method = "Cyclical normalized PE proxy"
    elif profile == "RealEstate":
        fair = (bvps or 0) * 1.2 if bvps else ((eps or 0) * 9.0 if eps else None)
        method = "Real estate P/NAV proxy"
    elif profile == "IncomePower":
        dps = dividends.get("dps")
        if dps:
            fair = dps / (0.12 - 0.03)
        elif eps:
            fair = eps * 9.0
        method = "Income DDM"
    else:
        if eps and bvps and eps > 0 and bvps > 0:
            fair = math.sqrt(22.5 * eps * bvps)
        elif eps:
            fair = eps * 12.0
        method = "Defensive Graham"

    if fair is not None and _fair_value_error(price, fair):
        return {
            "price": round(price, 4),
            "fair_value": round(fair, 4),
            "mos": -1.0,
            "method": method,
            "reason_code": "L6_FAIRVALUE_ERROR",
            "inputs": {"eps": eps, "bvps": bvps, "pb": pb, "pe": pe, "roe": roe, "dps": dividends.get("dps")},
        }

    mos = ((fair - price) / fair) if fair and fair > 0 else -1.0
    return {
        "price": round(price, 4),
        "fair_value": round(fair, 4) if fair else None,
        "mos": round(mos, 4),
        "method": method,
        "inputs": {"eps": eps, "bvps": bvps, "pb": pb, "pe": pe, "roe": roe, "dps": dividends.get("dps")},
    }


def run(records: list[dict[str, Any]], cache: Cache, fetcher: Fetcher, logger: RunLogger) -> None:
    start = time.monotonic()
    killed = 0
    moss: list[float] = []
    for rec in records:
        if not rec.get("active", True):
            continue
        ticker = rec["ticker"]
        cached = cache.load_ticker(ticker, "l6")
        if cached:
            payload = cached
        else:
            try:
                market = fetch_realtime_header(ticker, fetcher)
                dividends = fetch_dividends(ticker, fetcher)
                payload = _calc_valuation(rec, market, dividends)
            except Exception as exc:
                payload = {"price": rec.get("price"), "fair_value": None, "mos": -1.0, "method": "error", "error": str(exc)}
            cache.save_ticker(ticker, "l6", payload)
        rec.setdefault("layers", {})["L6"] = payload
        rec["price"] = payload.get("price") or rec.get("price")
        rec["fair_value"] = payload.get("fair_value")
        rec["mos"] = float(payload.get("mos") if payload.get("mos") is not None else -1)
        if payload.get("reason_code") == "L6_FAIRVALUE_ERROR" or _fair_value_error(rec.get("price"), rec.get("fair_value")):
            rec.update({"active": False, "reason_code": "L6_FAIRVALUE_ERROR", "layer_failed": "L6"})
            killed += 1
            logger.ticker(ticker, "L6", "killed", "fair_value_error")
            continue
        if rec["mos"] >= 0:
            moss.append(rec["mos"])
        if rec["mos"] < 0.15:
            rec.update({"active": False, "reason_code": "L6_VALUATION", "layer_failed": "L6"})
            killed += 1
            logger.ticker(ticker, "L6", "killed", f"MoS={rec['mos']:.1%}")
        else:
            logger.ticker(ticker, "L6", "pass", f"MoS={rec['mos']:.1%}")
    avg = mean(moss) if moss else 0
    logger.log(f"✅ L6 done | killed:{killed} | avg_MoS:{avg:.1%} | time: {elapsed(start)}")
