"""Test per report_rows --json. ROSSO by design (pilota T06)."""

import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("report_rows.py")


def test_json_flag(tmp_path):
    src = tmp_path / "in.jsonl"
    src.write_text('{"a": 1}\n{"a": 2}\n', encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--json", str(src)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == [{"a": 1}, {"a": 2}]


def test_tabella_default(tmp_path):
    src = tmp_path / "in.jsonl"
    src.write_text('{"a": 1}\n', encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(src)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert "a" in proc.stdout  # tabella, non JSON
