from __future__ import annotations

from typing import Any

from .utils import cagr, clamp, norm_text, safe_div, score_between


GROUPS = {
    "A": "Defensive",
    "B": "Mild cyclical",
    "C": "Strong cyclical",
    "D": "Income",
    "UNKNOWN": "Unknown",
}

KPI_DISPATCH = {
    "Banking": ["NIM", "NPL", "CAR", "LDR", "CASA", "ROE", "P/B"],
    "Defensive": ["CAGR DT 5y", "gross_margin", "ROE", "FCF/NI"],
    "IncomePower": ["EBITDA_margin", "CFO trend", "D/E", "payout", "receivables/TS"],
    "Cyclical": ["commodity_spread vs avg10y", "CAPE", "EV/EBITDA_normalized"],
    "RealEstate": ["P/NAV", "presales_ratio", "D/E"],
}


def classify_sector(sector_text: str, company_name: str = "") -> tuple[str, str]:
    text = norm_text(f"{sector_text} {company_name}")
    if any(k in text for k in ("duoc", "y te", "benh vien", "thiet bi y", "tieu dung thiet yeu", "thuc pham", "sua", "cap nuoc", "nuoc sach", "cong nghe thong tin", "phan mem", "it services")):
        return "A", "Defensive"
    if any(k in text for k in ("ngan hang", "bank", "ban le", "khu cong nghiep", "kcn", "tien ich", "dien", "gas", "phan phoi")):
        return "B", "Banking" if ("ngan hang" in text or "bank" in text) else "Defensive"
    if any(k in text for k in ("bat dong san", "bds", "xay dung")):
        return "C", "RealEstate"
    if any(k in text for k in ("thep", "kim loai", "van tai bien", "hang hai", "dau khi", "chung khoan", "cao su", "hoa chat", "phan bon", "khai khoang")):
        return "C", "Cyclical"
    if any(k in text for k in ("nhiet dien", "bot", "reit", "co tuc", "dien than")):
        return "D", "IncomePower"
    if "tai chinh" in text or "bao hiem" in text:
        return "C", "Cyclical"
    return "UNKNOWN", "Defensive"


def macro_score_by_group(macro_data: dict[str, Any]) -> dict[str, int]:
    cpi = macro_data.get("cpi_yoy")
    credit = macro_data.get("credit_growth_ytd")
    usd = macro_data.get("usd_vnd_change_yoy")
    fed = macro_data.get("fed_rate")

    defensive = 1
    mild = 0
    strong = 0
    income = 0
    if cpi is not None and cpi > 5:
        defensive += 1
        mild -= 1
        strong -= 1
    if credit is not None and credit > 18:
        mild -= 1
        strong -= 1
    elif credit is not None and credit > 10:
        mild += 1
    if usd is not None and usd > 5:
        strong -= 1
    if fed is not None and fed > 4.5:
        strong -= 1
        income -= 1

    return {
        "A": int(clamp(defensive, -2, 2, 0)),
        "B": int(clamp(mild, -2, 2, 0)),
        "C": int(clamp(strong, -2, 2, 0)),
        "D": int(clamp(income, -2, 2, 0)),
        "UNKNOWN": 0,
    }


def score_health(profile: str, financials: dict[str, Any], indicators: dict[str, Any], macro_score: int = 0) -> tuple[float, dict[str, float]]:
    latest = financials.get("latest", {})
    hist = financials.get("history", {})
    revenue_hist = hist.get("revenue", [])
    cfo_hist = hist.get("cfo", [])
    net_income = latest.get("net_income")
    revenue = latest.get("revenue")
    equity = latest.get("equity")
    assets = latest.get("assets")
    debt = latest.get("liabilities")
    receivables = latest.get("receivables")
    gross_profit = latest.get("gross_profit")
    cfo = latest.get("cfo")
    capex = abs(latest.get("capex") or 0)
    eps = indicators.get("eps")
    pb = indicators.get("pb")
    pe = indicators.get("pe")

    roe = safe_div(net_income, equity)
    gross_margin = safe_div(gross_profit, revenue)
    de = safe_div(debt, equity)
    receivables_assets = safe_div(receivables, assets)
    fcf_ni = safe_div((cfo or 0) - capex, net_income)
    revenue_cagr = cagr(revenue_hist)
    cfo_trend = cagr([v for v in cfo_hist if v is not None])

    if profile == "Banking":
        parts = {
            "NIM": 5.0,
            "NPL": 5.0,
            "CAR": 5.0,
            "LDR": 5.0,
            "CASA": 5.0,
            "ROE": score_between(roe, 0.06, 0.20),
            "P/B": score_between(pb, 2.5, 0.8, inverse=False),
        }
        parts["P/B"] = score_between(pb, 3.0, 0.8, inverse=True)
    elif profile == "IncomePower":
        parts = {
            "EBITDA_margin": score_between(gross_margin, 0.10, 0.35),
            "CFO trend": score_between(cfo_trend, -0.10, 0.10),
            "D/E": score_between(de, 2.5, 0.4, inverse=True),
            "payout": 6.0,
            "receivables/TS": score_between(receivables_assets, 0.40, 0.08, inverse=True),
        }
    elif profile == "RealEstate":
        parts = {
            "P/NAV": 5.0,
            "presales_ratio": 5.0,
            "D/E": score_between(de, 2.5, 0.5, inverse=True),
            "receivables/TS": score_between(receivables_assets, 0.50, 0.10, inverse=True),
            "ROE": score_between(roe, 0.04, 0.16),
        }
    elif profile == "Cyclical":
        parts = {
            "commodity_spread vs avg10y": 5.0 + macro_score,
            "CAPE": score_between(pe, 25, 7, inverse=True),
            "EV/EBITDA_normalized": 5.0,
            "D/E": score_between(de, 2.0, 0.4, inverse=True),
            "ROE": score_between(roe, 0.04, 0.18),
        }
    else:
        parts = {
            "CAGR DT 5y": score_between(revenue_cagr, -0.02, 0.12),
            "gross_margin": score_between(gross_margin, 0.12, 0.42),
            "ROE": score_between(roe, 0.06, 0.20),
            "FCF/NI": score_between(fcf_ni, 0.20, 1.00),
            "P/E sanity": score_between(pe, 28, 10, inverse=True),
        }

    score = sum(parts.values()) / max(1, len(parts))
    return round(clamp(score + macro_score * 0.2), 2), {k: round(v, 2) for k, v in parts.items()}

