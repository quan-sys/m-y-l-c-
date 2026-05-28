from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from .utils import OUTPUT_DIR, json_for_html, write_csv


CSV_FIELDS = [
    "rank",
    "sector_rank",
    "tier",
    "ticker",
    "exchange",
    "company_name",
    "sector",
    "group",
    "sector_group",
    "profile",
    "price",
    "fair_value",
    "mos",
    "health_score",
    "quality_score",
    "rr",
    "rsi_14",
    "composite_score",
    "reason_code",
    "layer_failed",
    "note",
]


def normalize(value: float | None, low: float, high: float) -> float:
    if value is None:
        return 0.0
    return max(0.0, min(1.0, (value - low) / (high - low)))


def rank_and_tier(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    if any(rec.get("sector_rank") for rec in records):
        shortlist = sorted(
            [rec for rec in records if rec.get("tier") == "SHORTLIST"],
            key=lambda r: int(r.get("rank") or 0),
        )
        watchlist = sorted(
            [rec for rec in records if rec.get("tier") == "WATCHLIST"],
            key=lambda r: int(r.get("rank") or 0),
        )
        filtered: list[dict[str, Any]] = []
        for rec in records:
            rec.setdefault("sector_group", rec.get("group") or "UNKNOWN")
            if rec.get("tier") in {"SHORTLIST", "WATCHLIST"}:
                continue
            rec["tier"] = "FILTERED"
            filtered.append(rec)
        return shortlist, watchlist, filtered

    candidates = [r for r in records if r.get("active", True)]
    for rec in candidates:
        mos_norm = normalize(rec.get("mos"), 0.15, 0.60)
        quality_norm = normalize(rec.get("quality_score"), 6.0, 10.0)
        health_norm = normalize(rec.get("health_score"), 5.0, 10.0)
        rr_norm = normalize(rec.get("rr"), 2.0, 5.0)
        rec["composite_score"] = round(10 * (0.40 * mos_norm + 0.30 * quality_norm + 0.20 * health_norm + 0.10 * rr_norm), 2)
    candidates.sort(key=lambda r: r.get("composite_score", 0), reverse=True)
    for idx, rec in enumerate(candidates, 1):
        rec["rank"] = idx

    shortlist = [rec for rec in candidates if rec.get("composite_score", 0) > 7.0][:5]
    shortlist_ids = {id(rec) for rec in shortlist}
    watchlist = [
        rec
        for rec in candidates
        if id(rec) not in shortlist_ids
        and (6 <= int(rec.get("rank") or 0) <= 25 or 5.0 <= float(rec.get("composite_score") or 0) <= 7.0)
    ]
    for rec in shortlist:
        rec["tier"] = "SHORTLIST"
    for rec in watchlist:
        rec["tier"] = "WATCHLIST"

    selected = {id(r) for r in shortlist + watchlist}
    filtered: list[dict[str, Any]] = []
    for rec in records:
        if id(rec) in selected:
            continue
        if rec.get("active", True):
            score = float(rec.get("composite_score") or 0)
            rec["reason_code"] = "LOW_COMPOSITE" if score < 5.0 else "NOT_TOP25"
            rec["layer_failed"] = "RANK"
            rec["tier"] = "FILTERED"
        else:
            rec["tier"] = "FILTERED"
        filtered.append(rec)
    return shortlist, watchlist, filtered


def write_outputs(records: list[dict[str, Any]], macro: dict[str, Any], funnel: list[dict[str, Any]]) -> dict[str, int]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    shortlist, watchlist, filtered = rank_and_tier(records)
    funnel = list(funnel)
    if funnel and funnel[-1].get("label") == "Shortlist":
        funnel[-1]["count"] = len(shortlist)
    else:
        funnel.append({"label": "Shortlist", "count": len(shortlist)})
    write_csv(OUTPUT_DIR / "shortlist.csv", shortlist, CSV_FIELDS)
    write_csv(OUTPUT_DIR / "watchlist.csv", watchlist, CSV_FIELDS)
    write_csv(OUTPUT_DIR / "filtered.csv", filtered, CSV_FIELDS)
    write_report_html(records, shortlist, watchlist, filtered, macro, funnel)
    return {"shortlist": len(shortlist), "watchlist": len(watchlist), "filtered": len(filtered)}


def write_report_html(
    records: list[dict[str, Any]],
    shortlist: list[dict[str, Any]],
    watchlist: list[dict[str, Any]],
    filtered: list[dict[str, Any]],
    macro: dict[str, Any],
    funnel: list[dict[str, Any]],
) -> None:
    reason_counts = Counter(r.get("reason_code") or "PASS" for r in records if (r.get("reason_code") or r.get("tier") == "FILTERED"))
    top_reasons = reason_counts.most_common(10)
    sector_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "pass": 0})
    for rec in records:
        sector = rec.get("sector") or "Unknown"
        sector_stats[sector]["total"] += 1
        if rec.get("tier") in {"SHORTLIST", "WATCHLIST"}:
            sector_stats[sector]["pass"] += 1
    sector_rows = [
        {"sector": k, "total": v["total"], "pass": v["pass"], "pass_rate": round(v["pass"] / v["total"] * 100, 2) if v["total"] else 0}
        for k, v in sector_stats.items()
    ]
    sector_rows.sort(key=lambda r: r["total"], reverse=True)
    payload = {
        "macro": macro,
        "funnel": funnel,
        "topReasons": top_reasons,
        "sectorRows": sector_rows[:20],
        "sectorGroupTables": _sector_group_tables(shortlist + watchlist),
        "shortlist": _table_payload(shortlist),
        "watchlist": _table_payload(watchlist),
        "records": {r["ticker"]: r for r in shortlist + watchlist},
    }
    html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VN Stock Pipeline L0-L7 Report</title>
<style>
:root {{ --bg:#f6f8fb; --ink:#17202a; --muted:#637083; --line:#d9e0ea; --good:#138a5b; --warn:#b7791f; --bad:#bd3b3b; --blue:#2864a6; --panel:#ffffff; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:Arial, Helvetica, sans-serif; background:var(--bg); color:var(--ink); }}
header {{ padding:24px 32px; background:#0f2438; color:white; }}
h1 {{ margin:0 0 6px; font-size:28px; letter-spacing:0; }}
h2 {{ margin:0 0 14px; font-size:20px; }}
h3 {{ margin:18px 0 10px; font-size:16px; }}
main {{ max-width:1280px; margin:0 auto; padding:24px; }}
section {{ margin:0 0 24px; }}
.grid {{ display:grid; grid-template-columns:repeat(12, 1fr); gap:16px; }}
.panel {{ background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:16px; }}
.span4 {{ grid-column:span 4; }} .span6 {{ grid-column:span 6; }} .span8 {{ grid-column:span 8; }} .span12 {{ grid-column:span 12; }}
.metric {{ display:flex; justify-content:space-between; gap:16px; border-bottom:1px solid var(--line); padding:8px 0; font-size:14px; }}
.metric:last-child {{ border-bottom:0; }}
.muted {{ color:var(--muted); }}
.barrow {{ display:grid; grid-template-columns:130px 1fr 58px; align-items:center; gap:10px; margin:9px 0; font-size:13px; }}
.bar {{ height:16px; background:#edf2f7; border-radius:4px; overflow:hidden; }}
.bar span {{ display:block; height:100%; background:var(--blue); }}
table {{ width:100%; border-collapse:collapse; font-size:13px; }}
th, td {{ padding:9px 10px; border-bottom:1px solid var(--line); text-align:left; vertical-align:top; }}
th {{ cursor:pointer; background:#eef3f8; position:sticky; top:0; z-index:1; }}
tr.clickable:hover {{ background:#f1f7ff; }}
.pill {{ display:inline-block; border-radius:999px; padding:2px 8px; font-size:12px; background:#eaf3ee; color:var(--good); }}
.watch {{ background:#fff4da; color:var(--warn); }}
.scroll {{ max-height:520px; overflow:auto; border:1px solid var(--line); border-radius:8px; }}
.sector-block {{ margin-top:14px; }}
#modal {{ position:fixed; inset:0; background:rgba(15,36,56,.45); display:none; align-items:center; justify-content:center; padding:24px; }}
#modal.open {{ display:flex; }}
#modalContent {{ background:white; max-width:900px; max-height:82vh; overflow:auto; border-radius:8px; padding:18px; box-shadow:0 20px 60px rgba(0,0,0,.24); }}
button {{ border:1px solid var(--line); background:white; border-radius:6px; padding:8px 10px; cursor:pointer; }}
pre {{ white-space:pre-wrap; font-size:12px; line-height:1.45; background:#f7fafc; border:1px solid var(--line); border-radius:6px; padding:12px; }}
.pie {{ width:100%; min-height:260px; }}
@media (max-width: 900px) {{ .span4,.span6,.span8,.span12 {{ grid-column:span 12; }} main {{ padding:14px; }} header {{ padding:18px; }} }}
</style>
</head>
<body>
<header>
  <h1>VN Stock Pipeline L0-L7</h1>
  <div class="muted">Standalone report | generated after L7 | no L8-L10</div>
</header>
<main>
  <section class="grid">
    <div class="panel span4">
      <h2>Macro Summary</h2>
      <div id="macro"></div>
    </div>
    <div class="panel span8">
      <h2>Funnel</h2>
      <div id="funnel"></div>
    </div>
  </section>
  <section class="grid">
    <div class="panel span6">
      <h2>Top-10 Filter Reasons</h2>
      <div id="reasons"></div>
    </div>
    <div class="panel span6">
      <h2>Sector Breakdown</h2>
      <div id="sector"></div>
    </div>
  </section>
  <section class="panel">
    <h2>Shortlist</h2>
    <div class="scroll"><table id="shortlistTable"></table></div>
  </section>
  <section class="panel">
    <h2>Watchlist</h2>
    <div class="scroll"><table id="watchlistTable"></table></div>
  </section>
  <section class="panel">
    <h2>Sector Breakdown</h2>
    <div id="sectorGroupTables"></div>
  </section>
</main>
<div id="modal"><div id="modalContent"><button onclick="closeModal()">Close</button><div id="modalBody"></div></div></div>
<script>
const DATA = {json_for_html(payload)};
const cols = ["rank","ticker","exchange","sector","price","fair_value","mos","health_score","quality_score","rr","rsi_14","composite_score"];
const sectorCols = ["rank","ticker","company_name","price","fair_value","mos","health_score","quality_score","composite_score"];
function fmt(v, key) {{
  if (v === null || v === undefined) return "";
  if (key === "mos") return (Number(v)*100).toFixed(1)+"%";
  if (typeof v === "number") return Number.isInteger(v) ? v : v.toFixed(2);
  return String(v);
}}
function renderMacro() {{
  const el = document.getElementById("macro");
  const m = DATA.macro || {{}};
  const rows = ["usd_vnd","sbv_rate","cpi_yoy","credit_growth_ytd","fdi_6m","fed_rate","source"];
  el.innerHTML = rows.map(k => `<div class="metric"><span>${{k}}</span><strong>${{fmt(m[k])}}</strong></div>`).join("") +
    `<div class="metric"><span>macro_score</span><strong>${{JSON.stringify(m.macro_score || {{}})}}</strong></div>`;
}}
function barChart(id, rows, labelFn, valueFn) {{
  const max = Math.max(1, ...rows.map(valueFn));
  document.getElementById(id).innerHTML = rows.map(r => {{
    const v = valueFn(r); const w = Math.max(2, v/max*100);
    return `<div class="barrow"><div title="${{labelFn(r)}}">${{labelFn(r)}}</div><div class="bar"><span style="width:${{w}}%"></span></div><strong>${{v}}</strong></div>`;
  }}).join("");
}}
function renderTables() {{
  makeTable("shortlistTable", DATA.shortlist, "SHORTLIST");
  makeTable("watchlistTable", DATA.watchlist, "WATCHLIST");
}}
function makeTable(id, rows, tier, tableCols = cols) {{
  const table = document.getElementById(id);
  const header = `<thead><tr>${{tableCols.map(c=>`<th onclick="sortTable('${{id}}','${{c}}')">${{c}}</th>`).join("")}}</tr></thead>`;
  const body = `<tbody>${{renderRows(rows, tableCols)}}</tbody>`;
  table.dataset.rows = JSON.stringify(rows);
  table.dataset.cols = JSON.stringify(tableCols);
  table.innerHTML = header + body;
}}
function renderRows(rows, tableCols) {{
  return rows.map(r => `<tr class="clickable" onclick="openModal('${{r.ticker}}')">${{tableCols.map(c=>`<td>${{fmt(r[c], c)}}</td>`).join("")}}</tr>`).join("");
}}
function sortTable(id, key) {{
  const table = document.getElementById(id);
  const rows = JSON.parse(table.dataset.rows || "[]");
  const tableCols = JSON.parse(table.dataset.cols || JSON.stringify(cols));
  const asc = table.dataset.sortKey === key && table.dataset.sortDir !== "asc";
  rows.sort((a,b) => {{
    const av = a[key], bv = b[key];
    if (typeof av === "number" && typeof bv === "number") return asc ? av-bv : bv-av;
    return asc ? String(av).localeCompare(String(bv)) : String(bv).localeCompare(String(av));
  }});
  table.dataset.sortKey = key; table.dataset.sortDir = asc ? "asc" : "desc";
  table.dataset.rows = JSON.stringify(rows);
  table.querySelector("tbody").innerHTML = renderRows(rows, tableCols);
}}
function renderSectorGroupTables() {{
  const groups = ["A","B","C","D","UNKNOWN"];
  const tables = DATA.sectorGroupTables || {{}};
  const el = document.getElementById("sectorGroupTables");
  el.innerHTML = groups.map(group => {{
    const note = group === "UNKNOWN" ? " - sector unverified" : "";
    return `<div class="sector-block"><h3>${{group}}${{note}}</h3><div class="scroll"><table id="sectorTable_${{group}}"></table></div></div>`;
  }}).join("");
  groups.forEach(group => makeTable(`sectorTable_${{group}}`, tables[group] || [], "SECTOR", sectorCols));
}}
function renderSector() {{
  const rows = DATA.sectorRows || [];
  const total = rows.reduce((s,r)=>s+r.pass,0) || 1;
  let acc = 0;
  const colors = ["#2864a6","#138a5b","#b7791f","#bd3b3b","#5d5fef","#15808a","#8a5a20","#5b708a"];
  const stops = rows.slice(0,8).map((r,i) => {{
    const start = acc/total*100; acc += r.pass; const end = acc/total*100;
    return `${{colors[i%colors.length]}} ${{start}}% ${{end}}%`;
  }}).join(",");
  document.getElementById("sector").innerHTML = `<div class="pie" style="background:conic-gradient(${{stops || '#d9e0ea 0 100%'}}); border-radius:50%; max-width:260px; margin:0 auto 12px;"></div>` +
    rows.slice(0,10).map((r,i)=>`<div class="metric"><span>${{r.sector}}</span><strong>${{r.pass}}/${{r.total}} (${{r.pass_rate}}%)</strong></div>`).join("");
}}
function openModal(ticker) {{
  const rec = DATA.records[ticker];
  document.getElementById("modalBody").innerHTML = `<h2>${{ticker}} · ${{rec.company_name || ""}}</h2><pre>${{escapeHtml(JSON.stringify(rec.layers || {{}}, null, 2))}}</pre>`;
  document.getElementById("modal").classList.add("open");
}}
function closeModal() {{ document.getElementById("modal").classList.remove("open"); }}
function escapeHtml(s) {{ return s.replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c])); }}
renderMacro();
barChart("funnel", DATA.funnel || [], r=>r.label, r=>r.count);
barChart("reasons", DATA.topReasons || [], r=>r[0], r=>r[1]);
renderSector();
renderTables();
renderSectorGroupTables();
</script>
</body>
</html>"""
    (OUTPUT_DIR / "report.html").write_text(html, encoding="utf-8")


def _table_payload(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{key: rec.get(key, "") for key in CSV_FIELDS} for rec in rows]


def _sector_group_tables(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    groups = {group: [] for group in ("A", "B", "C", "D", "UNKNOWN")}
    for rec in rows:
        group = str(rec.get("sector_group") or rec.get("group") or "UNKNOWN").upper()
        if group not in groups:
            group = "UNKNOWN"
        groups[group].append(
            {
                "rank": rec.get("sector_rank") or rec.get("rank") or "",
                "ticker": rec.get("ticker", ""),
                "company_name": rec.get("company_name", ""),
                "price": rec.get("price", ""),
                "fair_value": rec.get("fair_value", ""),
                "mos": rec.get("mos", ""),
                "health_score": rec.get("health_score", ""),
                "quality_score": rec.get("quality_score", ""),
                "composite_score": rec.get("composite_score", ""),
            }
        )
    for values in groups.values():
        values.sort(key=lambda row: int(row.get("rank") or 0))
    return groups
