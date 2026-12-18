"""HT-069 — test del gate CI sull'artefatto di calibrazione.

Contratto: artefatto assente = N/A onesto (exit 0); sha truccato/stale/
malformed = exit 1; banda auto senza prove (n<n_min o wilson_lb<target) =
exit 1. Mai il contrario: il gate non concede automisura per decreto e non
blocca il CI prima della nascita del generatore (T-CF110).
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def _load_gate():
    """Carica scripts/check_calibration.py via importlib: il path dinamico in
    sys.path non è visibile al checker, che altrimenti lascia l'import non risolto."""
    spec = importlib.util.spec_from_file_location(
        "check_calibration", ROOT / "scripts" / "check_calibration.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


check = _load_gate().check

import laya_gate


def _artifact(families, version="v1", age_days=1, sign=True):
    payload = {
        "version": version,
        "generated_at": (datetime.now(UTC) - timedelta(days=age_days)).isoformat(),
        "families": families,
    }
    doc = dict(payload)
    # 4e24f38: il gate digere il body senza META_KEYS (calib_version,
    # generated_at, sha256); la fixture firma la stessa forma.
    body = {
        k: v
        for k, v in payload.items()
        if k not in ("calib_version", "generated_at", "sha256")
    }
    doc["sha256"] = laya_gate.calibration_sha(body) if sign else "0" * 64
    return doc


def _good_families():
    return {
        "mcp_choice": {
            "status": "KEPT",
            "temperature": 1.5,
            "target_precision": 0.90,
            "bands": [
                {
                    "lo": 0.0,
                    "hi": 0.30,
                    "n": 35,
                    "acc": 0.6,
                    "wilson_lb": 0.43,
                    "verdict": "review",
                },
                {
                    "lo": 0.30,
                    "hi": None,
                    "n": 50,
                    "acc": 0.94,
                    "wilson_lb": 0.91,
                    "verdict": "auto",
                },
            ],
        },
        "mcp_routing": {"status": "NOT-KEPT", "bands": []},
    }


def _write(td, doc, name="calibration-v1.json"):
    with open(os.path.join(td, name), "w", encoding="utf-8") as fh:
        json.dump(doc, fh)


class CheckCalibrationTests(unittest.TestCase):
    def test_absent_artifact_is_na_green(self):
        with tempfile.TemporaryDirectory() as td:
            code, rep = check(td)
        self.assertEqual(code, 0)
        self.assertEqual(rep["status"], "na")

    def test_valid_artifact_ok(self):
        with tempfile.TemporaryDirectory() as td:
            _write(td, _artifact(_good_families()))
            code, rep = check(td)
        self.assertEqual(code, 0)
        self.assertEqual(rep["status"], "ok")
        self.assertEqual(rep["version"], "v1")
        self.assertIn("mcp_choice", rep["families"])

    def test_auto_band_without_evidence_fails(self):
        fams = _good_families()
        fams["mcp_choice"]["bands"][1].update(n=4, wilson_lb=0.99)  # auto per decreto
        with tempfile.TemporaryDirectory() as td:
            _write(td, _artifact(fams))
            code, rep = check(td)
        self.assertEqual(code, 1)
        self.assertEqual(rep["status"], "invalid")
        self.assertTrue(any("auto per decreto" in p for p in rep["problems"]))

    def test_tampered_sha_fails(self):
        with tempfile.TemporaryDirectory() as td:
            _write(td, _artifact(_good_families(), sign=False))
            code, rep = check(td)
        self.assertEqual(code, 1)
        self.assertEqual(rep["reason"], "sha-mismatch")

    def test_stale_artifact_fails(self):
        with tempfile.TemporaryDirectory() as td:
            _write(td, _artifact(_good_families(), age_days=60))
            code, rep = check(td)
        self.assertEqual(code, 1)
        self.assertEqual(rep["reason"], "stale")

    def test_empty_families_fails(self):
        with tempfile.TemporaryDirectory() as td:
            _write(td, _artifact({}))
            code, rep = check(td)
        self.assertEqual(code, 1)
        self.assertTrue(any("families" in p for p in rep["problems"]))


if __name__ == "__main__":
    unittest.main()
