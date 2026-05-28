# VN Stock Pipeline

Python pipeline for screening Vietnamese listed stocks across HOSE, HNX, and UPCoM.

The pipeline runs layers L0 through L7 only. It intentionally does not implement L8-L10.

## What It Produces

Generated files live in `output/`:

- `report.html` - standalone interactive HTML dashboard.
- `shortlist.csv` - buy candidates.
- `watchlist.csv` - watch candidates.
- `filtered.csv` - filtered tickers with `reason_code` and `layer_failed`.
- `run.log` - per-ticker run log.

Additional Markdown exports may also exist in `output/*.md` for easier review by other agents.

## Repo Layout

```text
src/
  pipeline.py       # orchestrator, L0 -> L7
  l0_macro.py       # macro overlay
  l1_classify.py    # industry classification
  l2_audit.py       # audit triage
  l3_cycle.py       # cycle gate
  l4_health.py      # financial health gate
  l5_quality.py     # quality gate
  l6_valuation.py   # valuation gate
  l7_timing.py      # entry timing gate
  data_sanity.py    # price/volume sanity gate
  kpi_config.py     # sector KPI dispatch/scoring
  provider.py       # data providers and normalizers
  report_gen.py     # CSV and HTML report generation
  utils.py          # cache, logging, fetch utilities
```

Ignored local/runtime directories:

- `.venv/`
- `data/cache/`
- `logs/`
- `__pycache__/`

Do not commit those unless there is a very explicit reason.

## Setup

Use the project virtual environment only.

```powershell
cd vn-pipeline
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If the path contains Vietnamese characters, PowerShell/pip may print encoding warnings. The important part is whether the command exits successfully.

## Run

Validate using existing cache only:

```powershell
.\.venv\Scripts\python.exe .\src\pipeline.py --use-cache
```

Do not run a live full fetch unless the user explicitly approves it.

Live full fetch command, only after approval:

```powershell
.\.venv\Scripts\python.exe .\src\pipeline.py --confirm-full-fetch
```

## Current Safety Rules

- Use `.venv/`; never install packages globally.
- Do not delete `data/cache/`.
- Do not retry any endpoint more than 3 times.
- Stop if fetch errors exceed 30% of total tickers.
- Stop on IP block detection.
- Allowed live domains are limited to vnstock endpoints, `vietstock.vn`, `cafef.vn`, `ssc.gov.vn`, `hsx.vn`, and `hnx.vn`.
- Do not add L8-L10.

## Current Implemented Fixes

- vnstock source moved from VCI to KBS.
- Added L4 data sanity gate for missing price data, illiquidity, stale prices, and price errors.
- L4 health threshold raised to `6.0`.
- L5 quality threshold raised to `7.0`.
- Missing/unavailable audit data gets a conservative `-3` audit penalty.
- L6 kills non-positive fair value or fair value greater than 20x price.
- L7 kills RR overflow greater than `50.0`.
- Ranking is sector-aware by `A/B/C/D/UNKNOWN`, with `sector_rank`.
- `report.html` includes sortable sector breakdown tables.

## Current Validation Snapshot

Last cache-only validation completed successfully with:

- `shortlist.csv`: 2 rows.
- `watchlist.csv`: 1 row.
- `filtered.csv`: 1740 rows.
- Total selected rows: 3.
- No selected row has `rr > 50`.
- No sanity-killed ticker survived to L6/L7.
- No selected row has `quality_score = 9.0` from unavailable audit data.

Known caveat: with the current cache, all final candidates are in sector group `A`. The code supports per-sector ranking, but cached data only leaves group `A` names alive after L7.
