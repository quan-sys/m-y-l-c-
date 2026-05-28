from __future__ import annotations

import html
import io
import json
import re
import contextlib
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import quote

from .utils import Cache, Fetcher, RunLogger, clean_html, norm_text, parse_number, slugify_vi


EXCHANGE_MAP = {1: "HOSE", 2: "HNX", 9: "UPCoM"}
EXCHANGE_CODE = {"HOSE": 1, "HNX": 2, "UPCoM": 9, "UPCOM": 9}
UNIVERSE_SOURCE = "vnstock_all_symbols_v1"
CAFEF_KBY_SOURCE = "cafef_kby_common_stocks_v1"
VNSTOCK_SECTOR_SOURCE = "vnstock_symbols_by_industries_v1"
VNSTOCK_FINANCIAL_SOURCE = "vnstock_finance_v1"
VNSTOCK_FINANCE_MIN_INTERVAL_SECONDS = 16.0
_VNSTOCK_FINANCE_LAST_CALL = 0.0


def _today_ddmmyyyy() -> str:
    return datetime.now().strftime("%d/%m/%Y")


def fetch_universe(cache: Cache, fetcher: Fetcher, logger: RunLogger, *, use_cache: bool = True) -> list[dict[str, Any]]:
    cached = cache.load_market("universe")
    if use_cache and cached and cached.get("source") == UNIVERSE_SOURCE and len(cached.get("tickers", [])) >= 1000:
        logger.log(f"Universe cache hit | tickers:{len(cached['tickers'])}")
        return cached["tickers"]
    if use_cache and cached and cached.get("tickers"):
        logger.log(
            "Universe cache ignored | "
            f"cached_tickers:{len(cached['tickers'])} | source:{cached.get('source', 'unknown')} | "
            "reason: not current common-stock universe"
        )

    vnstock_rows = _fetch_vnstock_universe(fetcher, logger)
    if len(vnstock_rows) >= 1000:
        cache.save_market("universe", {"fetched_at": datetime.now().isoformat(), "source": UNIVERSE_SOURCE, "tickers": vnstock_rows})
        logger.log(f"Universe fetched | source:{UNIVERSE_SOURCE} | tickers:{len(vnstock_rows)}")
        return vnstock_rows

    kby_rows = _fetch_cafef_kby_universe(fetcher)
    if len(kby_rows) >= 1000:
        cache.save_market("universe", {"fetched_at": datetime.now().isoformat(), "source": CAFEF_KBY_SOURCE, "tickers": kby_rows})
        logger.log(f"Universe fetched | source:{CAFEF_KBY_SOURCE} | tickers:{len(kby_rows)}")
        return kby_rows

    tickers: dict[str, dict[str, Any]] = {}
    today = _today_ddmmyyyy()
    for exchange_type, exchange_name in EXCHANGE_MAP.items():
        url = (
            "https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx"
            f"?ExchangeType={exchange_type}&Symbol=ALL&StartDate={quote(today)}&EndDate={quote(today)}"
            "&PageIndex=1&PageSize=3000"
        )
        data = fetcher.get_json(url)
        rows = ((data or {}).get("Data") or {}).get("Data") or []
        for row in rows:
            symbol = str(row.get("Symbol") or "").upper().strip()
            if not symbol or not re.match(r"^[A-Z0-9]{2,8}$", symbol):
                continue
            tickers[symbol] = {
                "ticker": symbol,
                "exchange": exchange_name,
                "exchange_type": exchange_type,
                "price": parse_number(row.get("GiaDieuChinh") or row.get("GiaDongCua")),
                "last_trade_date": row.get("Ngay"),
                "company_name": "",
            }
    out = sorted(tickers.values(), key=lambda r: r["ticker"])
    cache.save_market("universe", {"fetched_at": datetime.now().isoformat(), "tickers": out})
    logger.log(f"Universe fetched | tickers:{len(out)}")
    return out


def _fetch_vnstock_universe(fetcher: Fetcher, logger: RunLogger) -> list[dict[str, Any]]:
    try:
        from vnstock import Listing  # type: ignore[import-not-found]
    except Exception as exc:
        logger.log(f"vnstock universe unavailable | import_error:{exc}")
        return []

    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            listing = Listing(source="KBS")
            df = listing.all_symbols()
    except Exception as exc:
        logger.log(f"vnstock universe unavailable | fetch_error:{exc}")
        return []

    kby_map = {row["ticker"]: row for row in _fetch_cafef_kby_universe(fetcher)}
    rows: dict[str, dict[str, Any]] = {}
    for item in df.fillna("").to_dict("records"):
        ticker = str(item.get("symbol") or item.get("ticker") or "").upper().strip()
        if not re.match(r"^[A-Z0-9]{2,8}$", ticker):
            continue
        company_name = str(item.get("organ_name") or item.get("company_name") or item.get("name") or "").strip()
        kby = kby_map.get(ticker, {})
        rows[ticker] = {
            "ticker": ticker,
            "exchange": kby.get("exchange", ""),
            "exchange_type": kby.get("exchange_type", 1),
            "price": None,
            "last_trade_date": "",
            "company_name": company_name or kby.get("company_name", ""),
        }
    return sorted(rows.values(), key=lambda r: r["ticker"])


def _fetch_cafef_kby_universe(fetcher: Fetcher) -> list[dict[str, Any]]:
    text = fetcher.get_text("https://e.cafef.vn/kby.ashx")
    rows: dict[str, dict[str, Any]] = {}
    pattern = re.compile(r'\{i:\d+,c:"([^"]+)",m:"([^"]*)",o:"([^"]*)",san:(\d+)\}', re.S)
    excluded_terms = (
        "chung quyen",
        "chung chi quy",
        "quy etf",
        "quy dau tu",
        "trai phieu",
        "hop dong tuong lai",
        "future",
        "etf",
        "warrant",
    )
    for match in pattern.finditer(text):
        ticker = match.group(1).upper().strip()
        if not re.match(r"^[A-Z0-9]{2,8}$", ticker):
            continue
        san = int(match.group(4))
        if san not in EXCHANGE_MAP:
            continue
        company_name = html.unescape(match.group(2)).strip()
        normalized_name = norm_text(company_name)
        is_covered_warrant = bool(re.match(r"^C[A-Z]{2,4}\d{3,4}$", ticker))
        if is_covered_warrant or any(term in normalized_name for term in excluded_terms):
            continue
        rows[ticker] = {
            "ticker": ticker,
            "exchange": EXCHANGE_MAP[san],
            "exchange_type": san,
            "price": None,
            "last_trade_date": "",
            "company_name": company_name,
        }
    return sorted(rows.values(), key=lambda r: r["ticker"])


def load_universe_file(path: Path) -> list[dict[str, Any]]:
    import csv

    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            ticker = (row.get("ticker") or row.get("symbol") or row.get("Ticker") or row.get("Symbol") or "").upper().strip()
            if not ticker:
                continue
            exchange = (row.get("exchange") or row.get("Exchange") or "HOSE").strip().upper()
            if exchange == "UPCOM":
                exchange = "UPCoM"
            rows.append(
                {
                    "ticker": ticker,
                    "exchange": exchange,
                    "exchange_type": EXCHANGE_CODE.get(exchange, 1),
                    "price": parse_number(row.get("price")),
                    "last_trade_date": row.get("last_trade_date") or "",
                    "company_name": row.get("company_name") or row.get("name") or "",
                }
            )
    return rows


def fetch_cafef_financial_page(ticker: str, fetcher: Fetcher, year: int | None = None) -> str:
    year = year or datetime.now().year - 1
    url = f"https://s.cafef.vn/bao-cao-tai-chinh/{ticker.upper()}/incsta/{year}/0/0/0/ket-qua-hoat-dong-kinh-doanh-.chn"
    return fetcher.get_text(url)


def extract_company_link(financial_html: str) -> dict[str, str]:
    m = re.search(r"<a\s+href=['\"](?P<href>/du-lieu/(?P<exchange>[^/]+)/(?P<slug>[^'\"]+?)\.chn)['\"][^>]*title=['\"](?P<title>[^'\"]+)", financial_html, re.I)
    if not m:
        m = re.search(r"<a\s+href=['\"](?P<href>/du-lieu/(?P<exchange>[^/]+)/(?P<slug>[^'\"]+?)\.chn)['\"]", financial_html, re.I)
    if not m:
        return {"company_name": "", "exchange": "", "cafef_slug": ""}
    title = html.unescape(m.groupdict().get("title") or "")
    slug = m.group("slug")
    return {"company_name": title, "exchange": m.group("exchange").upper(), "cafef_slug": slug}


def fetch_sector_profile(ticker: str, exchange: str, cache: Cache, fetcher: Fetcher) -> dict[str, Any]:
    cached = cache.load_ticker(ticker, "l1")
    if cached and cached.get("source") == VNSTOCK_SECTOR_SOURCE and cached.get("sector_text"):
        return cached

    sector_map = _load_vnstock_sector_map(cache)
    sector_payload = sector_map.get(ticker.upper())
    if sector_payload:
        payload = {
            "ticker": ticker.upper(),
            "company_name": sector_payload.get("company_name", ""),
            "exchange": exchange,
            "cafef_slug": "",
            "vietstock_url": "",
            "sector_text": sector_payload.get("sector_text", ""),
            "sector_path": sector_payload.get("sector_path", []),
            "source": VNSTOCK_SECTOR_SOURCE,
            "fetched_at": datetime.now().isoformat(),
        }
        cache.save_ticker(ticker, "l1", payload)
        return payload

    fin_html = fetch_cafef_financial_page(ticker, fetcher)
    link = extract_company_link(fin_html)
    company_name = link.get("company_name") or ""
    cafef_slug = link.get("cafef_slug") or f"{ticker.lower()}-{slugify_vi(company_name)}"
    slug_tail = cafef_slug.split("-", 1)[1] if "-" in cafef_slug else slugify_vi(company_name)
    vietstock_url = f"https://finance.vietstock.vn/{ticker.upper()}-{slug_tail}.htm"
    sector_text = ""
    sector_path: list[str] = []
    try:
        page = fetcher.get_text(vietstock_url)
        block = re.search(r"<div[^>]+class=['\"][^'\"]*sector-level[^'\"]*['\"][^>]*>(.*?)</div>", page, flags=re.I | re.S)
        if block:
            sector_path = re.findall(r"<a[^>]*>(.*?)</a>", block.group(1), flags=re.I | re.S)
            sector_path = [clean_html(x) for x in sector_path if clean_html(x)]
            sector_text = " / ".join(sector_path)
    except Exception:
        sector_text = ""

    payload = {
        "ticker": ticker.upper(),
        "company_name": company_name,
        "exchange": exchange or link.get("exchange"),
        "cafef_slug": cafef_slug,
        "vietstock_url": vietstock_url,
        "sector_text": sector_text,
        "sector_path": sector_path,
        "source": "vietstock_page_fallback",
        "fetched_at": datetime.now().isoformat(),
    }
    cache.save_ticker(ticker, "l1", payload)
    return payload


def _load_vnstock_sector_map(cache: Cache) -> dict[str, dict[str, Any]]:
    cached = cache.load_market("vnstock_sector_map")
    if cached and cached.get("source") == VNSTOCK_SECTOR_SOURCE:
        return cached.get("sectors", {})

    try:
        from vnstock import Listing  # type: ignore[import-not-found]
    except Exception:
        return {}

    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            df = Listing(source="KBS").symbols_by_industries()
    except Exception:
        return {}

    sectors: dict[str, dict[str, Any]] = {}
    for item in df.fillna("").to_dict("records"):
        ticker = str(item.get("symbol") or "").upper().strip()
        if not ticker:
            continue
        level = int(parse_number(item.get("icb_level")) or 0)
        name = str(item.get("icb_name") or "").strip()
        if not name:
            continue
        payload = sectors.setdefault(
            ticker,
            {"company_name": str(item.get("organ_name") or "").strip(), "levels": {}},
        )
        payload["levels"][level] = name

    out: dict[str, dict[str, Any]] = {}
    for ticker, payload in sectors.items():
        path = [payload["levels"][level] for level in sorted(payload["levels"])]
        out[ticker] = {
            "company_name": payload.get("company_name", ""),
            "sector_path": path,
            "sector_text": " / ".join(path),
        }
    cache.save_market("vnstock_sector_map", {"source": VNSTOCK_SECTOR_SOURCE, "fetched_at": datetime.now().isoformat(), "sectors": out})
    return out


def fetch_financial_indicators(ticker: str, fetcher: Fetcher) -> dict[str, Any]:
    url = f"https://cafef.vn/du-lieu/Ajax/PageNew/ChiSoTaiChinh.ashx?Symbol={ticker.lower()}"
    raw = fetcher.get_json(url, referer=f"https://s.cafef.vn/du-lieu/hose/{ticker.lower()}.chn")
    rows = (raw or {}).get("Data") or []
    mapped: dict[str, Any] = {"raw": rows}
    for row in rows:
        code = str(row.get("Code") or row.get("Text") or "")
        label = norm_text(code)
        val = parse_number(row.get("Value"))
        if "epscoban" in label or label == "eps co ban":
            mapped["eps"] = val
        elif "p/e" in label:
            mapped["pe"] = val
        elif "giatriso" in label or "gia tri so sach" in label:
            mapped["bvps"] = val
        elif "beta" in label or "p/b" in label:
            mapped["pb"] = val
        elif "von hoa" in label:
            mapped["market_cap"] = val
    return mapped


def fetch_realtime_header(ticker: str, fetcher: Fetcher) -> dict[str, Any]:
    url = f"https://cafef.vn/du-lieu/Ajax/PageNew/PriceRealTimeHeader.ashx?Symbol={ticker.lower()}"
    raw = fetcher.get_json(url)
    data = (raw or {}).get("Data") or {}
    return {
        "price": parse_number(data.get("Gia")),
        "reference_price": parse_number(data.get("GiaThamChieu")),
        "volume": parse_number(data.get("KhoiLuong")),
        "exchange_type": data.get("MaSan"),
        "raw": data,
    }


def fetch_dividends(ticker: str, fetcher: Fetcher) -> dict[str, Any]:
    url = f"https://cafef.vn/du-lieu/Ajax/PageNew/LichSuKien.ashx?Symbol={ticker.lower()}"
    raw = fetcher.get_json(url)
    rows = (raw or {}).get("Data") or []
    cash_rates: list[float] = []
    for row in rows[:20]:
        text = " ".join(row.get("Text") or [])
        m = re.search(r"tiền,\s*tỷ lệ\s*([0-9,.]+)%", text, flags=re.I)
        if m:
            val = parse_number(m.group(1))
            if val is not None:
                cash_rates.append(val)
    # Vietnamese par value is typically 10,000 VND, i.e. 10 in CafeF price units.
    dps = sum(cash_rates[:4]) / 100.0 * 10.0 if cash_rates else None
    return {"dps": dps, "cash_rates": cash_rates, "raw": rows[:20]}


def fetch_price_history(ticker: str, exchange_type: int, fetcher: Fetcher, days: int = 420) -> dict[str, Any]:
    end = datetime.now()
    start = end - timedelta(days=days)
    url = (
        "https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx"
        f"?ExchangeType={exchange_type}&Symbol={ticker.upper()}"
        f"&StartDate={quote(start.strftime('%d/%m/%Y'))}&EndDate={quote(end.strftime('%d/%m/%Y'))}"
        "&PageIndex=1&PageSize=600"
    )
    raw = fetcher.get_json(url)
    rows = ((raw or {}).get("Data") or {}).get("Data") or []
    prices: list[dict[str, Any]] = []
    for row in rows:
        prices.append(
            {
                "date": row.get("Ngay"),
                "close": parse_number(row.get("GiaDieuChinh") or row.get("GiaDongCua")),
                "volume": parse_number(row.get("KhoiLuongKhopLenh")),
            }
        )
    prices = [p for p in prices if p["close"] is not None]
    prices.reverse()
    return {"prices": prices, "raw_count": len(rows)}


def parse_statement_table(page: str) -> dict[str, Any]:
    first = page.find('id="tableContent"')
    if first < 0:
        first = page.find("id='tableContent'")
    if first < 0:
        return {"headers": [], "rows": {}}
    header_area = page[max(0, first - 3500) : first]
    headers = [clean_html(x) for x in re.findall(r"<td[^>]+class=['\"]h_t[^'\"]*['\"][^>]*>(.*?)</td>", header_area, re.I | re.S)]
    headers = [h for h in headers if re.match(r"20\d{2}|Q\d", h)]
    body = page[first:]
    end = body.find("</table>")
    if end >= 0:
        body = body[:end]
    rows: dict[str, dict[str, Any]] = {}
    for match in re.finditer(r"<tr[^>]+id=['\"](?P<id>[^'\"]+)['\"][^>]*>(?P<row>.*?)</tr>", body, re.I | re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", match.group("row"), re.I | re.S)
        if len(cells) < 2:
            continue
        label = clean_html(cells[0])
        values: list[float | None] = []
        for cell in cells[1:]:
            if "BaoCaoTaiChinh_Chart" in cell:
                continue
            values.append(parse_number(clean_html(cell)))
        if headers:
            values = values[: len(headers)]
        rows[match.group("id")] = {"label": label, "values": values}
    return {"headers": headers, "rows": rows}


def _pick_row(rows: dict[str, Any], ids: list[str], labels: list[str]) -> list[float | None]:
    for row_id in ids:
        if row_id in rows:
            return rows[row_id].get("values") or []
    wanted = [norm_text(x) for x in labels]
    for row in rows.values():
        label = norm_text(row.get("label") or "")
        if any(w in label for w in wanted):
            return row.get("values") or []
    return []


def fetch_financial_statements(ticker: str, fetcher: Fetcher, year: int | None = None) -> dict[str, Any]:
    year = year or datetime.now().year - 1
    base = f"https://s.cafef.vn/bao-cao-tai-chinh/{ticker.upper()}"
    urls = {
        "inc": f"{base}/incsta/{year}/0/0/0/ket-qua-hoat-dong-kinh-doanh-.chn",
        "bal": f"{base}/bsheet/{year}/0/0/0/bang-can-doi-ke-toan-.chn",
        "cf": f"{base}/cashflow/{year}/0/0/0/bao-cao-luu-chuyen-tien-te-gian-tiep-.chn",
    }
    pages = {key: fetcher.get_text(url) for key, url in urls.items()}
    inc = parse_statement_table(pages["inc"])
    bal = parse_statement_table(pages["bal"])
    cf = parse_statement_table(pages["cf"])

    inc_rows, bal_rows, cf_rows = inc["rows"], bal["rows"], cf["rows"]
    series = {
        "revenue": _pick_row(inc_rows, ["01", "10"], ["doanh thu ban hang", "doanh thu thuan"]),
        "gross_profit": _pick_row(inc_rows, ["20"], ["loi nhuan gop"]),
        "financial_income": _pick_row(inc_rows, ["21"], ["doanh thu hoat dong tai chinh"]),
        "net_income": _pick_row(inc_rows, ["60"], ["loi nhuan sau thue"]),
        "assets": _pick_row(bal_rows, ["270"], ["tong cong tai san", "tong tai san"]),
        "equity": _pick_row(bal_rows, ["400", "410"], ["von chu so huu"]),
        "liabilities": _pick_row(bal_rows, ["300"], ["no phai tra"]),
        "receivables": _pick_row(bal_rows, ["130"], ["cac khoan phai thu", "phai thu ngan han"]),
        "cfo": _pick_row(cf_rows, ["20"], ["luu chuyen tien thuan tu hoat dong kinh doanh"]),
        "capex": _pick_row(cf_rows, ["21", "II.01"], ["tien chi de mua sam", "mua sam xay dung tscd"]),
    }
    headers = inc["headers"] or bal["headers"] or cf["headers"]
    latest = {key: (vals[-1] if vals else None) for key, vals in series.items()}
    return {
        "year": year,
        "headers": headers,
        "history": series,
        "latest": latest,
        "raw_row_counts": {"inc": len(inc_rows), "bal": len(bal_rows), "cf": len(cf_rows)},
    }


def fetch_vnstock_financial_statements(ticker: str) -> dict[str, Any]:
    from vnstock import Finance  # type: ignore[import-not-found]

    last_error: Exception | None = None
    for source in ("KBS",):
        try:
            _throttle_vnstock_finance()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                finance = Finance(source=source, symbol=ticker.upper(), period="year", get_all=True, show_log=False)
                inc = finance.income_statement(period="year")
                bal = finance.balance_sheet(period="year")
                cf = finance.cash_flow(period="year")
            payload = _normalize_vnstock_statements(ticker, source, inc, bal, cf)
            if payload.get("headers"):
                return payload
            last_error = ValueError(f"vnstock {source} returned no yearly headers for {ticker}")
        except BaseException as exc:
            if isinstance(exc, KeyboardInterrupt):
                raise
            last_error = exc
    raise RuntimeError(f"vnstock financial statements unavailable for {ticker}: {last_error}")


def _throttle_vnstock_finance() -> None:
    global _VNSTOCK_FINANCE_LAST_CALL
    now = time.monotonic()
    wait = VNSTOCK_FINANCE_MIN_INTERVAL_SECONDS - (now - _VNSTOCK_FINANCE_LAST_CALL)
    if wait > 0:
        time.sleep(wait)
    _VNSTOCK_FINANCE_LAST_CALL = time.monotonic()


def _normalize_vnstock_statements(ticker: str, source: str, inc: Any, bal: Any, cf: Any) -> dict[str, Any]:
    headers = _vnstock_year_headers([inc, bal, cf])
    inc_rows = _vnstock_rows_by_key(inc)
    bal_rows = _vnstock_rows_by_key(bal)
    cf_rows = _vnstock_rows_by_key(cf)

    series = {
        "revenue": _vnstock_pick_series(
            inc_rows,
            headers,
            ["net_sales", "revenue", "sales"],
            ["doanh thu thuan", "doanh thu ban hang", "sales"],
        ),
        "gross_profit": _vnstock_pick_series(inc_rows, headers, ["gross_profit"], ["loi nhuan gop", "gross profit"]),
        "financial_income": _vnstock_pick_series(
            inc_rows,
            headers,
            ["financial_income", "finance_income"],
            ["doanh thu hoat dong tai chinh", "financial income"],
        ),
        "net_income": _vnstock_pick_series(
            inc_rows,
            headers,
            ["post_tax_profit", "net_profit_after_tax", "net_income", "profit_after_tax"],
            ["loi nhuan sau thue", "net income", "profit after tax"],
        ),
        "assets": _vnstock_pick_series(bal_rows, headers, ["total_assets"], ["tong cong tai san", "tong tai san", "total assets"]),
        "equity": _vnstock_pick_series(
            bal_rows,
            headers,
            ["owner_equity", "owners_equity", "equity"],
            ["von chu so huu", "owner equity", "shareholders equity"],
        ),
        "liabilities": _vnstock_pick_series(
            bal_rows,
            headers,
            ["liabilities", "total_liabilities"],
            ["no phai tra", "liabilities", "total liabilities"],
        ),
        "receivables": _vnstock_pick_series(
            bal_rows,
            headers,
            ["short_term_receivables", "account_receivable", "accounts_receivable"],
            ["cac khoan phai thu", "phai thu ngan han", "receivables"],
        ),
        "cfo": _vnstock_pick_series(
            cf_rows,
            headers,
            ["net_cash_flows_from_operating_activities", "net_cash_flow_from_operating_activities", "operating_cash_flow"],
            ["luu chuyen tien thuan tu hoat dong kinh doanh", "operating activities"],
        ),
        "capex": _vnstock_pick_series(
            cf_rows,
            headers,
            ["purchase_of_fixed_assets", "capital_expenditure", "capex"],
            ["tien chi de mua sam", "mua sam xay dung tscd", "purchase of fixed assets"],
        ),
    }
    latest = {key: (vals[-1] if vals else None) for key, vals in series.items()}
    return {
        "source": VNSTOCK_FINANCIAL_SOURCE,
        "provider": source,
        "ticker": ticker.upper(),
        "year": int(headers[-1]) if headers else None,
        "headers": headers,
        "history": series,
        "latest": latest,
        "raw_row_counts": {"inc": len(inc_rows), "bal": len(bal_rows), "cf": len(cf_rows)},
    }


def _vnstock_year_headers(frames: list[Any]) -> list[str]:
    years: set[str] = set()
    for frame in frames:
        for col in getattr(frame, "columns", []):
            text = str(col)
            if re.fullmatch(r"20\d{2}", text):
                years.add(text)
    return sorted(years, key=int)[-5:]


def _vnstock_rows_by_key(frame: Any) -> list[dict[str, Any]]:
    records = frame.fillna("").to_dict("records") if hasattr(frame, "fillna") else []
    rows: list[dict[str, Any]] = []
    for row in records:
        item_id = norm_text(row.get("item_id") or "")
        item = norm_text(row.get("item") or "")
        item_en = norm_text(row.get("item_en") or "")
        rows.append({"item_id": item_id, "item": item, "item_en": item_en, "row": row})
    return rows


def _vnstock_pick_series(
    rows: list[dict[str, Any]], headers: list[str], item_ids: list[str], label_tokens: list[str]
) -> list[float | None]:
    wanted_ids = {norm_text(item_id) for item_id in item_ids}
    wanted_labels = [norm_text(token) for token in label_tokens]
    chosen: dict[str, Any] | None = None
    for row in rows:
        if row["item_id"] in wanted_ids:
            chosen = row["row"]
            break
    if chosen is None:
        for row in rows:
            haystack = f"{row['item']} {row['item_en']}"
            if any(token and token in haystack for token in wanted_labels):
                chosen = row["row"]
                break
    if chosen is None:
        return []
    return [parse_number(chosen.get(header)) for header in headers]


def discover_audit_documents(ticker: str, l1_payload: dict[str, Any], fetcher: Fetcher) -> list[dict[str, str]]:
    url = l1_payload.get("vietstock_url")
    if not url:
        return []
    page = fetcher.get_text(url)
    docs: list[dict[str, str]] = []
    for m in re.finditer(r"<a[^>]+href=['\"](?P<href>https://static[12]\.vietstock\.vn/data/[^'\"]+?\.pdf)['\"][^>]*>(?P<title>.*?)</a>", page, re.I | re.S):
        href = html.unescape(m.group("href"))
        title = clean_html(m.group("title"))
        title_norm = norm_text(title)
        if ticker.lower() in href.lower() and ("bctc" in title_norm or "bao cao tai chinh" in title_norm):
            docs.append({"url": href, "title": title})
    return docs[:5]
