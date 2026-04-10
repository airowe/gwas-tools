from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DATA = REPO_ROOT / "data" / "sample" / "pgc_mdd_sample.tsv"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "gwas_tools.cli", *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
    )


def test_validate_sample_data_succeeds() -> None:
    result = run_cli("validate", str(SAMPLE_DATA))
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    assert payload["rows"] == 5


def test_validate_reports_missing_columns() -> None:
    invalid_path = REPO_ROOT / "tests" / "invalid.tsv"
    invalid_path.write_text("trait\tstudy\tsnpid\nmdd\tpgc\trs1\n", encoding="utf-8")

    result = run_cli("validate", str(invalid_path))
    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert "chr" in payload["missing_columns"]

    invalid_path.unlink()


def test_summarize_returns_top_hits() -> None:
    result = run_cli("summarize", str(SAMPLE_DATA), "--top-n", "2")
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["rows"] == 5
    assert len(payload["top_hits"]) == 2
