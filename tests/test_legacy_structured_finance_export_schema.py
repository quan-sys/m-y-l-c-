import json
import importlib.util
from pathlib import Path


EXPORTER_PATH = Path(__file__).resolve().parents[1] / "scripts" / "export_legacy_structured_finance.py"
spec = importlib.util.spec_from_file_location("legacy_structured_finance_exporter", EXPORTER_PATH)
assert spec and spec.loader
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)

LONG_COLUMNS = exporter.LONG_COLUMNS
SOURCE_CONFIDENCE = exporter.SOURCE_CONFIDENCE
export_from_cache = exporter.export_from_cache


def test_export_schema_includes_required_columns(tmp_path: Path):
    cache_dir = tmp_path / "cache"
    ticker_dir = cache_dir / "AAA"
    ticker_dir.mkdir(parents=True)
    (cache_dir / "_market").mkdir()
    (cache_dir / "_market" / "universe.json").write_text(
        json.dumps({"tickers": [{"ticker": "AAA", "exchange": "HOSE"}]}),
        encoding="utf-8",
    )
    (ticker_dir / "l4.json").write_text(
        json.dumps(
            {
                "financials": {
                    "source": "vnstock_finance_v1",
                    "provider": "KBS",
                    "year": 2024,
                    "headers": ["2024"],
                    "history": {"revenue": [123.0]},
                    "latest": {"revenue": 123.0},
                },
                "_cache_saved_at": "2026-01-01T00:00:00",
            }
        ),
        encoding="utf-8",
    )

    result = export_from_cache(cache_dir=cache_dir, output_dir=tmp_path / "out")

    assert result["finance_rows_exported"] == 1
    assert {"ticker", "period", "field_name", "value", "source_name"}.issubset(LONG_COLUMNS)
    long_csv = (tmp_path / "out" / "legacy_structured_finance_long.csv").read_text(encoding="utf-8-sig")
    assert "revenue" in long_csv
    assert SOURCE_CONFIDENCE in long_csv


def test_missing_finance_fields_are_not_zero_filled(tmp_path: Path):
    cache_dir = tmp_path / "cache"
    ticker_dir = cache_dir / "BBB"
    ticker_dir.mkdir(parents=True)
    (ticker_dir / "l4.json").write_text(
        json.dumps(
            {
                "financials": {
                    "year": 2024,
                    "headers": ["2024"],
                    "history": {"revenue": [None], "net_income": []},
                    "latest": {"revenue": None, "net_income": None},
                }
            }
        ),
        encoding="utf-8",
    )

    result = export_from_cache(cache_dir=cache_dir, output_dir=tmp_path / "out")

    assert result["finance_rows_exported"] == 0
    wide_csv = (tmp_path / "out" / "legacy_structured_finance_latest_wide.csv").read_text(encoding="utf-8-sig")
    assert ",0," not in wide_csv
    quality_csv = (tmp_path / "out" / "legacy_data_quality_flags.csv").read_text(encoding="utf-8-sig")
    assert "missing values were not zero-filled" in quality_csv
