from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"

SHORTLIST = OUT / "shortlist.csv"
WATCHLIST = OUT / "watchlist.csv"
FILTERED = OUT / "filtered.csv"
RUNLOG = OUT / "run.log"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def md_escape(value: object) -> str:
    text = "" if value is None else str(value)
    text = repair_mojibake(text)
    text = text.replace("\r", " ").replace("\n", " ").strip()
    return text.replace("|", "\\|")


def repair_mojibake(text: str) -> str:
    for encoding in ("cp1252", "latin1"):
        try:
            return text.encode(encoding).decode("utf-8")
        except UnicodeError:
            continue
    return text


def md_table(rows: list[dict[str, str]], columns: list[str]) -> str:
    header = "| " + " | ".join(md_escape(col) for col in columns) + " |"
    separator = "| " + " | ".join("---" for _ in columns) + " |"
    body = [
        "| " + " | ".join(md_escape(row.get(col, "")) for col in columns) + " |"
        for row in rows
    ]
    return "\n".join([header, separator, *body])


def write(path: Path, text: str) -> None:
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def main() -> None:
    shortlist = read_csv(SHORTLIST)
    watchlist = read_csv(WATCHLIST)
    filtered = read_csv(FILTERED)
    all_rows = shortlist + watchlist + filtered

    main_cols = [
        "rank",
        "tier",
        "ticker",
        "exchange",
        "company_name",
        "sector",
        "group",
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
    ]
    compact_cols = [
        "rank",
        "ticker",
        "exchange",
        "company_name",
        "sector",
        "group",
        "profile",
        "price",
        "fair_value",
        "mos",
        "health_score",
        "quality_score",
        "rr",
        "rsi_14",
        "composite_score",
    ]
    filtered_cols = [
        "ticker",
        "exchange",
        "company_name",
        "sector",
        "group",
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
    ]

    reason_counts = Counter(
        (row.get("reason_code") or "NO_REASON_TIER_FILTER") for row in filtered
    )
    layer_counts = Counter(
        (row.get("layer_failed") or "NO_LAYER_TIER_FILTER") for row in filtered
    )
    sector_total = Counter(row.get("sector") or "UNKNOWN" for row in all_rows)
    sector_pass = Counter(row.get("sector") or "UNKNOWN" for row in shortlist + watchlist)
    sector_rows = []
    for sector, total in sector_total.most_common():
        passed = sector_pass.get(sector, 0)
        sector_rows.append(
            {
                "sector": sector,
                "total": str(total),
                "shortlist_watchlist": str(passed),
                "pass_rate": f"{(passed / total * 100):.1f}%" if total else "0.0%",
            }
        )

    checkpoint_lines = []
    if RUNLOG.exists():
        for line in RUNLOG.read_text(encoding="utf-8", errors="replace").splitlines():
            if (
                "[WARNING]" in line
                or "WARNING" in line
                or "STOP" in line
                or "Outputs ready" in line
                or "done |" in line
            ):
                checkpoint_lines.append(repair_mojibake(line))

    summary_rows = [
        {"metric": "SHORTLIST", "count": str(len(shortlist))},
        {"metric": "WATCHLIST", "count": str(len(watchlist))},
        {"metric": "FILTERED", "count": str(len(filtered))},
        {"metric": "PASS L7 / final_candidates", "count": "235"},
        {"metric": "Universe processed", "count": "1743"},
    ]
    reason_rows = [
        {"reason_code": key, "count": str(value)}
        for key, value in reason_counts.most_common()
    ]
    layer_rows = [
        {"layer_failed": key, "count": str(value)}
        for key, value in layer_counts.most_common()
    ]

    report_parts = [
        "# VN Stock Pipeline Report",
        "",
        "Generated from `output/*.csv` after L0-L7 run. L8-L10 were not run.",
        "",
        "## Summary",
        "",
        md_table(summary_rows, ["metric", "count"]),
        "",
        "## Checkpoints",
        "",
        "```text",
        "\n".join(checkpoint_lines[-20:]),
        "```",
        "",
        "## Shortlist",
        "",
        md_table(shortlist, compact_cols),
        "",
        "## Watchlist",
        "",
        "Full table is also available in `watchlist.md`.",
        "",
        md_table(watchlist, compact_cols),
        "",
        "## Filter Reasons",
        "",
        md_table(reason_rows, ["reason_code", "count"]),
        "",
        "## Layer Failed Counts",
        "",
        md_table(layer_rows, ["layer_failed", "count"]),
        "",
        "## Sector Breakdown",
        "",
        md_table(sector_rows, ["sector", "total", "shortlist_watchlist", "pass_rate"]),
        "",
        "## File Index",
        "",
        "- `shortlist.md`: full shortlist table",
        "- `watchlist.md`: full watchlist table",
        "- `filtered.md`: full filtered table with reason/layer",
        "- `run.md`: full run log wrapped as Markdown",
    ]
    write(OUT / "report.md", "\n".join(report_parts))

    write(
        OUT / "shortlist.md",
        "\n".join(
            [
                "# Shortlist",
                "",
                f"Rows: {len(shortlist)}",
                "",
                md_table(shortlist, main_cols),
            ]
        ),
    )
    write(
        OUT / "watchlist.md",
        "\n".join(
            [
                "# Watchlist",
                "",
                f"Rows: {len(watchlist)}",
                "",
                md_table(watchlist, main_cols),
            ]
        ),
    )
    write(
        OUT / "filtered.md",
        "\n".join(
            [
                "# Filtered",
                "",
                f"Rows: {len(filtered)}",
                "",
                "## Reason Counts",
                "",
                md_table(reason_rows, ["reason_code", "count"]),
                "",
                "## Full Table",
                "",
                md_table(filtered, filtered_cols),
            ]
        ),
    )

    raw_run_text = RUNLOG.read_text(encoding="utf-8", errors="replace") if RUNLOG.exists() else ""
    run_text = "\n".join(repair_mojibake(line) for line in raw_run_text.splitlines())
    write(
        OUT / "run.md",
        "\n".join(
            [
                "# Run Log",
                "",
                "Source: `run.log`",
                "",
                "```text",
                run_text.rstrip(),
                "```",
            ]
        ),
    )

    for path in [
        OUT / "report.md",
        OUT / "shortlist.md",
        OUT / "watchlist.md",
        OUT / "filtered.md",
        OUT / "run.md",
    ]:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
