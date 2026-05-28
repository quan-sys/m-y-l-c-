from __future__ import annotations

import time
from typing import Any

from .provider import fetch_price_history
from .utils import Cache, Fetcher, RunLogger, elapsed


RR_MAX = 50.0


def _rsi(closes: list[float], period: int = 14) -> float | None:
    if len(closes) <= period:
        return None
    gains: list[float] = []
    losses: list[float] = []
    for prev, cur in zip(closes[-period - 1 : -1], closes[-period:]):
        diff = cur - prev
        gains.append(max(0.0, diff))
        losses.append(max(0.0, -diff))
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))


def run(records: list[dict[str, Any]], cache: Cache, fetcher: Fetcher, logger: RunLogger) -> None:
    start = time.monotonic()
    killed = 0
    final_candidates = 0
    for rec in records:
        if not rec.get("active", True):
            continue
        ticker = rec["ticker"]
        cached = cache.load_ticker(ticker, "l7")
        if cached:
            payload = cached
        else:
            try:
                history = fetch_price_history(ticker, int(rec.get("exchange_type") or 1), fetcher)
                closes = [p["close"] for p in history.get("prices", []) if p.get("close") is not None]
                rsi = _rsi(closes)
                price = rec.get("price") or (closes[-1] if closes else None)
                fair = rec.get("fair_value")
                stop_loss = price * 0.92 if price else None
                rr = ((fair - price) / (price - stop_loss)) if fair and price and stop_loss and price > stop_loss else None
                payload = {
                    "rsi_14": round(rsi, 2) if rsi is not None else None,
                    "stop_loss": round(stop_loss, 4) if stop_loss else None,
                    "rr": round(rr, 4) if rr is not None else None,
                    "history_points": len(closes),
                }
            except Exception as exc:
                payload = {"rsi_14": None, "stop_loss": None, "rr": 0, "error": str(exc)}
            cache.save_ticker(ticker, "l7", payload)

        rec.setdefault("layers", {})["L7"] = payload
        rec["rsi_14"] = payload.get("rsi_14")
        rec["stop_loss"] = payload.get("stop_loss")
        rec["rr"] = float(payload.get("rr") or 0)
        if rec["rsi_14"] is not None and rec["rsi_14"] > 70:
            rec.update({"active": False, "reason_code": "L7_RSI", "layer_failed": "L7"})
            killed += 1
            logger.ticker(ticker, "L7", "killed", f"RSI={rec['rsi_14']:.1f}")
        elif rec["rr"] > RR_MAX:
            rec.update({"active": False, "reason_code": "L7_RR_OVERFLOW", "layer_failed": "L7"})
            killed += 1
            logger.ticker(ticker, "L7", "killed", f"RR={rec['rr']:.2f}")
        elif rec["rr"] < 2.0:
            rec.update({"active": False, "reason_code": "L7_RR", "layer_failed": "L7"})
            killed += 1
            logger.ticker(ticker, "L7", "killed", f"RR={rec['rr']:.2f}")
        else:
            final_candidates += 1
            logger.ticker(ticker, "L7", "pass", f"RR={rec['rr']:.2f}")
    logger.log(f"✅ L7 done | killed:{killed} | final_candidates:{final_candidates} | time: {elapsed(start)}")
