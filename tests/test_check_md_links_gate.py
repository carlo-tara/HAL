"""Spec del gate check-md-links.sh (nodo N43, HT-043).

Il gate scansiona i link relativi dei canoni; deve accettare un root opzionale
(iniettabile per il test) e NON deve segnalare link che vivono dentro codice
inline o blocchi fenced (falso positivo osservato su reference vendorizzate
che documentano sintassi markdown dentro backtick).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1] / "agents" / "scripts" / "check-md-links.sh"
)


def _mk(tmp: Path, body: str) -> Path:
    ref = tmp / "a-test" / "references"
    ref.mkdir(parents=True)
    (ref / "doc.md").write_text(body, encoding="utf-8")
    return tmp


def test_root_argument_honoured(tmp_path):
    # tree senza rotture: rc 0 (oggi il root e' fisso -> il fixture verrebbe ignorato: RED)
    _mk(tmp_path, "# ok\n\nUn link valido a [qui](other.md).\n")
    (tmp_path / "a-test" / "references" / "other.md").write_text(
        "x\n", encoding="utf-8"
    )
    r = subprocess.run(
        ["bash", str(SCRIPT), str(tmp_path)], capture_output=True, text=True
    )
    assert r.returncode == 0, r.stdout + r.stderr


def test_broken_link_still_fails(tmp_path):
    _mk(tmp_path, "# ok\n\nRotto: [là](missing.md).\n")
    r = subprocess.run(
        ["bash", str(SCRIPT), str(tmp_path)], capture_output=True, text=True
    )
    assert r.returncode != 0
    assert "missing.md" in (r.stdout + r.stderr)


def test_inline_code_link_ignored(tmp_path):
    _mk(
        tmp_path,
        "# ok\n\nL'upstream documenta `![](<path from flow root>)` come esempio "
        "di sintassi; non è un link del documento.\n",
    )
    r = subprocess.run(
        ["bash", str(SCRIPT), str(tmp_path)], capture_output=True, text=True
    )
    assert r.returncode == 0, r.stdout + r.stderr


def test_fenced_block_link_ignored(tmp_path):
    _mk(
        tmp_path,
        "# ok\n\n```md\n[esempio](file-insample.md)\n```\n\nFuori dal blocco tutto bene.\n",
    )
    r = subprocess.run(
        ["bash", str(SCRIPT), str(tmp_path)], capture_output=True, text=True
    )
    assert r.returncode == 0, r.stdout + r.stderr
