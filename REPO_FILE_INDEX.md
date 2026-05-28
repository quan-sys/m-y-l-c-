# Uploaded File Index

This repository contains the important source code, outputs, and handoff notes needed for another AI or developer to understand the VN stock pipeline.

## Uploaded Code

```text
src/__init__.py
src/data_sanity.py
src/export_markdown.py
src/kpi_config.py
src/l0_macro.py
src/l1_classify.py
src/l2_audit.py
src/l3_cycle.py
src/l4_health.py
src/l5_quality.py
src/l6_valuation.py
src/l7_timing.py
src/pipeline.py
src/provider.py
src/report_gen.py
src/utils.py
```

## Uploaded Outputs

```text
output/report.html
output/shortlist.csv
output/watchlist.csv
output/filtered.csv
output/run.log
output/report.md
output/shortlist.md
output/watchlist.md
output/filtered.md
output/run.md
```

## Uploaded Docs

```text
README.md
AI_HANDOFF.md
CONTEXT_FOR_OTHER_AI.md
REPO_FILE_INDEX.md
requirements.txt
.gitignore
```

## Uploaded Small Runtime Context

```text
data/macro.json
```

## Not Uploaded On Purpose

These are intentionally ignored:

```text
.venv/
data/cache/
logs/
src/__pycache__/
*.pyc
```

Reasons:

- `.venv/` is huge and machine-specific.
- `data/cache/` can be large and may contain stale provider payloads.
- `logs/` duplicates `output/run.log` and is runtime noise.
- `__pycache__/` and `*.pyc` are generated Python bytecode.

For code review or continuation, start with `AI_HANDOFF.md`, then inspect `src/pipeline.py`, `src/provider.py`, and `src/report_gen.py`.

