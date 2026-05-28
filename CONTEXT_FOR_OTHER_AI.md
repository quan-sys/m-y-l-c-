# Context For Another AI

If you cannot browse or fetch this GitHub repository directly, use this file as the handoff context.

## Repository

GitHub repo:

```text
https://github.com/quan-sys/m-y-l-c-.git
```

Project:

```text
vn-pipeline
```

Purpose:

```text
Vietnamese stock screening pipeline for HOSE/HNX/UPCoM, running layers L0-L7 only.
```

Do not add L8-L10.

## Important Files

Read these first if you have repo access:

```text
README.md
AI_HANDOFF.md
src/pipeline.py
src/provider.py
src/data_sanity.py
src/report_gen.py
output/report.html
output/shortlist.csv
output/watchlist.csv
output/filtered.csv
output/run.log
```

## How To Run

Use the local virtual environment only:

```powershell
.\.venv\Scripts\python.exe .\src\pipeline.py --use-cache
```

Do not run live fetch unless the user explicitly approves:

```powershell
.\.venv\Scripts\python.exe .\src\pipeline.py --confirm-full-fetch
```

## Latest Pipeline Status

Latest cache-only run completed successfully.

Layer checkpoints:

```text
L1 done | A:352 B:252 C:701 D:2 unknown:436 | time: 50.8s
L2 done | killed:0 | soft_flag:1743 | not_found:1731 | time: 8.5s
L3 done | killed:0 | remaining:1743 | time: 10.8s
L4 done | killed:1678 | avg_health:1.8 | time: 16.9s
L5 done | killed:17 | avg_quality:6.5 | time: 0.2s
L6 done | killed:44 | avg_MoS:21.2% | time: 0.2s
L7 done | killed:1 | final_candidates:3 | time: 0.0s
Sector ranking done | shortlist:2 | watchlist:1
Outputs ready in output | elapsed:87.6s
```

## Current Shortlist

```csv
rank,sector_rank,tier,ticker,exchange,company_name,sector,group,sector_group,profile,price,fair_value,mos,health_score,quality_score,rr,rsi_14,composite_score,reason_code,layer_failed,note
1,1,SHORTLIST,BIG,UPCoM,Cong ty Co phan Dau tu BIG Group Holdings,Hang Tieu dung / Thuc pham va do uong / San xuat thuc pham / Nuoi trong nong & hai san,A,A,Defensive,6.4,9.1318,0.2992,6.2,7.0,5.3355,,3.56,,,
2,2,SHORTLIST,AAM,HOSE,Cong ty Co Phan Thuy San MeKong,Hang Tieu dung / Thuc pham va do uong / San xuat thuc pham / Nuoi trong nong & hai san,A,A,Defensive,6.55,8.7606,0.2523,6.2,7.0,4.2187,42.8,2.88,,,
```

## Current Watchlist

```csv
rank,sector_rank,tier,ticker,exchange,company_name,sector,group,sector_group,profile,price,fair_value,mos,health_score,quality_score,rr,rsi_14,composite_score,reason_code,layer_failed,note
1,3,WATCHLIST,HSL,HOSE,Cong ty Co phan Dau tu Phat trien Thuc pham Hong Ha,Hang Tieu dung / Thuc pham va do uong / San xuat thuc pham / Thuc pham,A,A,Defensive,4.73,5.6037,0.1559,6.2,7.0,2.3089,34.38,1.39,,,
```

## Current Filter Reason Counts

```text
L_ILLIQUID: 633
L4_HEALTH: 597
L_NO_PRICE_DATA: 377
L_PRICE_ERROR: 71
L6_VALUATION: 44
L5_QUALITY: 17
L7_RSI: 1
```

## Implemented Fixes

- vnstock source moved from VCI to KBS.
- Added L4 data sanity gate:
  - `L_NO_PRICE_DATA`
  - `L_ILLIQUID`
  - `L_STALE_DATA`
  - `L_PRICE_ERROR`
- L4 kill threshold is `6.0`.
- L5 kill threshold is `7.0`.
- Null/unavailable audit data gets `audit_penalty = -3`.
- L6 kills fair value errors when `fair_value <= 0` or `fair_value / price > 20`.
- L7 kills RR overflow when `rr > 50`.
- Ranking is sector-aware by `A/B/C/D/UNKNOWN`.
- Shortlist uses top 2 per group, capped at 10.
- Watchlist uses next 3 per group, capped at 20.
- `sector_rank` is included in shortlist/watchlist.
- `UNKNOWN` group gets note `sector unverified`.
- `report.html` includes sortable sector breakdown tables.

## Known Caveat

Current cache leaves only 3 final candidates after L7, all in sector group `A`.

This means any strict requirement that the current shortlist contains at least 2 sector groups cannot pass with the current cached run. Do not fabricate candidates. The correct next step is to improve data coverage or run an approved live refresh.

## Safety Rules

- Never install packages globally.
- Never commit `.venv/`.
- Never commit `data/cache/`.
- Never commit `logs/`.
- Never delete `data/cache/`.
- Do not retry any endpoint more than 3 times.
- Stop if fetch errors exceed 30% of tickers.
- Stop on IP block detection.

