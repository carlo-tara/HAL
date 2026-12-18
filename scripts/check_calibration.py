#!/usr/bin/env python3
"""HT-069 — gate CI sull'artefatto di calibrazione (docs/35 §3.1, T-CF110).

Verifica il `calibration-vN.json` che il gate consuma: integrità sha256,
freschezza, guardia «mai auto per decreto» (banda auto solo con n>=n_min e
wilson_lb>=target_precision). Artefatto assente = exit 0 con N/A dichiarato
il gate non blocca il checkout senza artefatto: il canone vive in
`hal_system1/benchmarks/` (gitignored); il verde reale si misura con
`LAYA_CALIBRATION_DIR` puntato al canone (CI) o nel consumer.

Uso: python3 scripts/check_calibration.py [--dir BENCH] [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import laya_gate  # noqa: E402


def resolve_directory(directory: str | None) -> str | None:
    for cand in (
        directory,
        os.environ.get("LAYA_CALIBRATION_DIR"),
        os.environ.get("LAYA_CALIBRATION_ARTIFACT"),
        *(str(ROOT / "benchmarks"),),
        # Il canonical di hal_system1/benchmarks si ossista SOLO con
        # LAYA_CALIBRATION_DIR esplicito (CI): senza, il gate non
        # accoppia il proprio pre-commit al WIP di T-CF110 (HT-078).
    ):
        if cand and Path(cand).is_dir():
            return cand
    return None


def check(directory: str | None = None) -> tuple[int, dict]:
    """(exit_code, report). 0 = ok o N/A dichiarato; 1 = artefatto incoerente."""
    artifact, reason = laya_gate.load_calibration(
        directory=resolve_directory(directory)
    )
    if artifact is None:
        if reason is None:
            return 0, {
                "status": "na",
                "note": "artefatto assente in ROOT (canone: hal_system1/benchmarks; "
                "CI: LAYA_CALIBRATION_DIR)",
            }
        return 1, {"status": "invalid", "reason": reason}
    problems: list[str] = []
    fams = artifact.get("families") or {}
    if not fams:
        problems.append("families vuote: artefatto senza senso")
    for fam, spec in fams.items():
        if spec.get("status") != "KEPT":
            continue
        try:
            n_min = int(spec.get("n_min", laya_gate.CALIBRATION_N_MIN_DEFAULT))
            target = float(
                spec.get("target_precision", laya_gate.CALIBRATION_TARGET_DEFAULT)
            )
        except (TypeError, ValueError):
            problems.append("%s: n_min/target_precision non numerici" % fam)
            continue
        for band in spec.get("bands") or []:
            if band.get("verdict") == "auto" and (
                int(band.get("n", 0)) < n_min
                or float(band.get("wilson_lb", 0.0)) < target
            ):
                problems.append(
                    "%s: banda auto per decreto (n=%s wilson_lb=%s, min n=%s target=%s)"
                    % (fam, band.get("n"), band.get("wilson_lb"), n_min, target)
                )
    if problems:
        return 1, {
            "status": "invalid",
            "version": artifact.get("version"),
            "problems": problems,
        }
    return 0, {
        "status": "ok",
        "version": artifact.get("version"),
        "families": sorted(fams),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--dir", default=None, help="directory degli artefatti calibration-vN.json"
    )
    ap.add_argument("--json", action="store_true", help="esito machine-readable")
    a = ap.parse_args(argv)
    code, rep = check(a.dir)
    if a.json:
        print(json.dumps(rep, ensure_ascii=False))
    elif rep["status"] == "na":
        print("check-calibration: N/A — %s" % rep["note"])
    elif rep["status"] == "ok":
        print(
            "check-calibration: OK (versione %s, famiglie %s)"
            % (rep["version"], ",".join(rep["families"]))
        )
    else:
        detail = rep.get("reason") or "; ".join(rep.get("problems") or [])
        print("check-calibration: FAIL — %s" % detail)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
