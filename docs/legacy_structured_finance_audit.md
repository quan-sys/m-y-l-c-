# Legacy Structured Finance Audit

Task: `LEGACY-STRUCTURED-FINANCE-01`

This audit documents neutral structured finance and market data available in the
legacy `m-y-l-c-` repo. It intentionally excludes old shortlist, valuation,
timing, fair-value, margin-of-safety, and buy-candidate concepts.

## Structured Finance Producers

- `src/provider.py::fetch_financial_indicators`
  - Source: CafeF `ChiSoTaiChinh.ashx`
  - Produces neutral market/statistical indicator payloads, including raw rows,
    `market_cap`, and average matched volume text when present.
  - EPS, P/E, P/B and similar valuation ratios exist in the legacy payload, but
    this export does not use them for ranking truth.
- `src/provider.py::fetch_financial_statements`
  - Source: CafeF structured financial statement pages.
  - Parses HTML tables for income statement, balance sheet, and cash flow values.
  - Mapped fields: `revenue`, `gross_profit`, `financial_income`, `net_income`,
    `assets`, `equity`, `liabilities`, `receivables`, `cfo`, `capex`.
- `src/provider.py::fetch_vnstock_financial_statements`
  - Source: vnstock `Finance(source="KBS", period="year")`.
  - Normalizes income statement, balance sheet, and cash flow frames through
    `_normalize_vnstock_statements`.
  - Mapped fields: `revenue`, `gross_profit`, `financial_income`, `net_income`,
    `assets`, `equity`, `liabilities`, `receivables`, `cfo`, `capex`.
- `src/l4_health.py`
  - Loads or creates ticker-level `l4.json` cache entries containing
    `indicators` and normalized `financials`.
  - Legacy `health_score` and KPI scoring are not exported as evidence priority.
- `src/l5_quality.py`
  - Consumes finance values for old quality scoring.
  - The quality score is not exported as ranking truth because it belongs to the
    old pipeline's decision logic.

## Market Data Producers

- `src/provider.py::fetch_universe`
  - Produces ticker, exchange, company name, and optional last traded price/date.
- `src/provider.py::fetch_realtime_header`
  - Produces market `price`, `reference_price`, `volume`, and exchange type.
- `src/provider.py::fetch_price_history`
  - Produces historical close and matched volume rows from CafeF price history.
- `output/filtered.csv`, `output/shortlist.csv`, and `output/watchlist.csv`
  - Contain legacy output rows. This task uses only neutral identity/market
    fields such as ticker, exchange, company name, sector, profile, and price.
  - Forbidden legacy decision fields are ignored.

## Available Fields

Finance fields exported when present:

- `revenue`
- `gross_profit`
- `financial_income`
- `net_income`
- `total_assets` mapped from legacy `assets`
- `total_liabilities` mapped from legacy `liabilities`
- `equity`
- `receivables`
- `cfo`
- `capex`

Fields such as `cash`, `inventory`, `short_term_debt`, and `long_term_debt` are
not present in the current legacy normalized cache and are not invented.

Market fields exported when present:

- `ticker`
- `exchange`
- `company_name`
- `sector_raw`
- `industry_raw`
- `last_close`
- `avg_volume_20d`
- `avg_volume_60d`
- `avg_volume_10d` from CafeF indicator cache when present
- `source_name`
- `fetched_at`

## Cache and Output Availability

Local cache is available under:

```text
data/cache/
```

Local legacy outputs are available under:

```text
output/shortlist.csv
output/watchlist.csv
output/filtered.csv
```

The exporter can run without live fetch by reading these local files. Missing
cache is handled by stopping with:

```text
CACHE_MISSING_LIVE_FETCH_NOT_APPROVED
```

## Live Fetch Guardrail

The default export command is cache-only:

```bash
python scripts/export_legacy_structured_finance.py --use-cache --output-dir output/legacy_structured_finance_export
```

Live fetch is not required for the current local state and is not used by this
task. If future work explicitly approves live fetch, it must be called with
`--confirm-live-fetch` and keep the legacy repo's existing fetcher constraints:
allowed domains only, max retries no more than 3, IP-block detection, and
configured error-stop thresholds.

## Confidence Policy

All exported finance values are marked:

```text
source_confidence=provisional_structured
```

These rows are not official verified BCTC/BCTN data. They are only used to
prioritize official evidence collection.
