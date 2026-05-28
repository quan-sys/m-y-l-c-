# AI Handoff Notes

This document is for another coding agent picking up the repository.

## Objective

Maintain and run a Vietnamese stock screening pipeline in `vn-pipeline`.

The required mission is L0-L7 screening only. Do not add L8-L10.

## Important Commands

Use the virtual environment in this repo:

```powershell
.\.venv\Scripts\python.exe .\src\pipeline.py --use-cache
```

Compile check:

```powershell
.\.venv\Scripts\python.exe -m compileall .\src
```

Check for old VCI source references:

```powershell
rg -n "VCI|vci" .\src
```

## Files To Read First

1. `README.md`
2. `src/pipeline.py`
3. `src/provider.py`
4. `src/data_sanity.py`
5. `src/report_gen.py`
6. `output/run.log`
7. `output/shortlist.csv`
8. `output/watchlist.csv`
9. `output/filtered.csv`

## Current State

The source code and latest generated outputs have been pushed to GitHub.

Latest source commit at handoff:

- `4d77912 Add VN stock pipeline source`

Previous output-only commit:

- `b2c698d Add VN stock pipeline output`

## Implementation Notes

The pipeline loads a cached universe and runs:

- L0 macro overlay
- L1 sector classification
- L2 audit triage
- L3 cycle position
- L4 financial health plus data sanity gate
- L5 quality
- L6 valuation
- L7 timing
- sector-aware ranking and report generation

Current ranking behavior:

- Group by `sector_group` (`A`, `B`, `C`, `D`, `UNKNOWN`).
- Sort each group by `composite_score` descending.
- Shortlist takes top 2 per group, capped at 10 total.
- Watchlist takes next 3 per group, capped at 20 total.
- Other active survivors become `LOW_COMPOSITE_IN_SECTOR`.
- `UNKNOWN` rows get note `sector unverified`.

## Known Caveat

The most recent cache-only run produced only 3 final candidates:

- Shortlist: `BIG`, `AAM`
- Watchlist: `HSL`

All 3 are sector group `A`.

This means a strict test requiring shortlist candidates from at least 2 sector groups cannot pass with the current cache data unless more non-A tickers survive the gates. Do not fabricate candidates to satisfy that condition.

## Security And Hygiene

No real credential was found in the committed source by a basic safety scan.

Do not commit:

- `.venv/`
- `data/cache/`
- `logs/`
- `__pycache__/`
- local shell history, credentials, or editor metadata

If live fetching is requested, confirm user approval first. The current safe validation mode is `--use-cache`.

## Last Validation Summary

Cache-only validation completed with exit code `0`.

Output files were present:

- `output/report.html`
- `output/shortlist.csv`
- `output/watchlist.csv`
- `output/filtered.csv`
- `output/run.log`

Acceptance checks verified locally:

- `sector_rank` exists in shortlist and watchlist.
- shortlist + watchlist <= 50.
- no selected row has `rr > 50`.
- no `L_ILLIQUID`, `L_STALE_DATA`, or `L_PRICE_ERROR` row survived to L6/L7.
- no selected row has `quality_score = 9.0` from unavailable/null audit data.
