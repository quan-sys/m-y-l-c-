from __future__ import annotations

from datetime import datetime
from typing import Any


def sanity_check(ticker: str, price_history: Any) -> tuple[bool, str]:
    prices = _extract_prices(price_history)
    if not prices:
        return False, "L_NO_PRICE_DATA"

    volumes = [_to_float(row.get("volume")) for row in prices if _to_float(row.get("volume")) is not None]
    avg_volume_30d = sum(volumes[-30:]) / len(volumes[-30:]) if volumes else 0.0
    if avg_volume_30d < 1_000:
        return False, "L_ILLIQUID"

    last_trade_date = _latest_trade_date(prices)
    if last_trade_date is not None and (datetime.now().date() - last_trade_date.date()).days > 30:
        return False, "L_STALE_DATA"

    price = _latest_price(prices)
    if price is None or price < 0.5 or price > 500:
        return False, "L_PRICE_ERROR"

    return True, ""


def _extract_prices(price_history: Any) -> list[dict[str, Any]]:
    if price_history is None:
        return []
    if isinstance(price_history, dict):
        prices = price_history.get("prices")
        return prices if isinstance(prices, list) else []
    return price_history if isinstance(price_history, list) else []


def _latest_price(prices: list[dict[str, Any]]) -> float | None:
    for row in reversed(prices):
        value = _to_float(row.get("close") or row.get("price"))
        if value is not None:
            return value
    return None


def _latest_trade_date(prices: list[dict[str, Any]]) -> datetime | None:
    for row in reversed(prices):
        value = row.get("date") or row.get("last_trade_date")
        parsed = _parse_date(value)
        if parsed is not None:
            return parsed
    return None


def _parse_date(value: Any) -> datetime | None:
    if not value:
        return None
    text = str(value).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f"):
        try:
            return datetime.strptime(text[: len(fmt)], fmt)
        except ValueError:
            continue
    return None


def _to_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
