"""HT-077 — test del gate bake (check_laya_bake): fixture valid/stale/firma-sbagliata/
bank-sbagliata con exit code, modalità shadow vs strict.

Nessun servizio: si esercita evaluate()/main() su fixture JSON, firma generata al
runtime (roundtrip con entry_sha del gate = stesso contratto del producer HT-089).
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat


def _load_gate():
    spec = importlib.util.spec_from_file_location(
        "check_laya_bake", ROOT / "scripts" / "check_laya_bake.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gate = _load_gate()

FX = ROOT / "tests" / "fixtures" / "bake_manifest"


def _keypair(tmp_path: Path) -> tuple[Ed25519PrivateKey, str]:
    key = Ed25519PrivateKey.generate()
    pub = key.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
    pem = tmp_path / "bake_pub.pem"
    pem.write_bytes(pub)
    return key, str(pem)


def _load(name: str) -> dict:
    return json.loads((FX / name).read_text(encoding="utf-8"))


def _sign_with(key, entry: dict) -> dict:
    out = dict(entry)
    out["signature"] = key.sign(gate.entry_sha(out).encode("ascii")).hex()
    out["signed"] = True
    out["sig_alg"] = "ed25519"
    return out


def _fresh(entry: dict) -> dict:
    out = dict(entry)
    out["ts"] = int(time.time())
    return out


def _env(monkeypatch, pub_path: str, extra: dict | None = None) -> None:
    monkeypatch.setenv("LAYA_BAKE_TRUSTED_KEYS", pub_path)
    monkeypatch.setenv("LAYA_BAKE_EXPECT_TEMPLATE_HASH", "aa11bb22cc33dd44")
    for k, v in (extra or {}).items():
        monkeypatch.setenv(k, v)


def test_valid_firmata_strict_verde(tmp_path, monkeypatch):
    key, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    entry = _sign_with(key, _fresh(_load("valid.json")["bakes"][0]))
    got, findings = gate.evaluate({"bakes": [entry]}, strict=True)
    assert got is not None
    assert not [f for f in findings if f["level"] == "fail"], findings


def test_stale_strict_rosso(tmp_path, monkeypatch):
    _, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    stale = _load("stale.json")["bakes"][0]
    _, findings = gate.evaluate({"bakes": [stale]}, strict=True)
    assert {f["code"] for f in findings} >= {"stale"}


def test_firma_sbagliata_strict_rosso(tmp_path, monkeypatch):
    _, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    bad = _fresh(_load("firma_sbagliata.json")["bakes"][0])
    _, findings = gate.evaluate({"bakes": [bad]}, strict=True)
    assert {f["code"] for f in findings} & {"firma-invalida"}


def test_bank_sbagliata_strict_rosso(tmp_path, monkeypatch):
    _, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    bk = _fresh(_load("bank_sbagliata.json")["bakes"][0])
    _, findings = gate.evaluate({"bakes": [bk]}, strict=True)
    assert {f["code"] for f in findings} & {"bank-mismatch"}


def test_legacy_strict_rosso_shadow_warn(tmp_path, monkeypatch):
    _, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    leg = _load("legacy.json")["bakes"][0]
    _, strict_f = gate.evaluate({"bakes": [leg]}, strict=True)
    assert any(f["level"] == "fail" for f in strict_f)
    _, shadow_f = gate.evaluate({"bakes": [leg]}, strict=False)
    assert not [f for f in shadow_f if f["level"] == "fail"]
    assert {f["code"] for f in shadow_f} & {"legacy", "campo-assente"}


def test_main_shadow_exit0_strict_exit1(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("LAYA_BAKE_MANIFEST", str(FX / "stale.json"))
    monkeypatch.delenv("LAYA_STRICT_BAKE_GATE", raising=False)
    assert gate.main([]) == 0  # shadow: mai bloccante
    assert gate.main(["--strict"]) == 1  # strict: stale è fail


def test_kl_oltre_soglia_rosso(tmp_path, monkeypatch):
    key, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    hot = _sign_with(key, dict(_fresh(_load("valid.json")["bakes"][0]), kl=0.4))
    _, findings = gate.evaluate({"bakes": [hot]}, strict=True)
    assert {f["code"] for f in findings} & {"kl-oltre"}


def test_report_mai_fallisce(tmp_path, monkeypatch, capsys):
    _key, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    monkeypatch.setenv("LAYA_BAKE_MANIFEST", str(FX / "firma_sbagliata.json"))
    assert gate.main(["--report"]) == 0
    out = capsys.readouterr().out
    assert "bake:" in out and "firma-invalida" in out.lower()


def test_manifest_assente_valutato():
    _, findings = gate.evaluate(None, strict=True)
    assert {f["code"] for f in findings} == {"bake-assente"}


def test_entry_sha_stabile_con_ordinamento():
    a = {"b": 2, "a": 1, "signature": "x", "sig_alg": "ed25519", "signed": True}
    b = {"a": 1, "b": 2}
    assert gate.entry_sha(a) == gate.entry_sha(b)


def _forget_entry(ts: int | None = None) -> dict:
    """Entry forget come il producer HT-089: senza metrici bake (kl/ece/n_decision)."""
    return {
        "job_id": "forget-1",
        "ts": ts if ts is not None else int(time.time()),
        "status": "forget",
        "model": "Qwen/Qwen4-35B-A3B",
        "subjects": ["HT-080"],
        "template_hash": "aa11bb22cc33dd44",
    }


def test_forget_firmata_strict_verde(tmp_path, monkeypatch):
    """HT-080: forget firmata e fresca passa in strict anche senza metrici bake."""
    key, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    entry = _sign_with(key, _forget_entry())
    got, findings = gate.evaluate({"bakes": [entry]}, strict=True)
    assert [f for f in findings if f["level"] == "fail"] == []
    assert got is not None and got["status"] == "forget"


def test_forget_senza_metrici_nessun_campo_assente(tmp_path, monkeypatch):
    """Il campo-assente su n_decision non deve colpire le forget (era il WARN falso)."""
    key, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    entry = _sign_with(key, _forget_entry())
    entry.pop("n_decision", None)
    _, findings = gate.evaluate({"bakes": [entry]}, strict=True)
    assert "campo-assente" not in {f["code"] for f in findings}


def test_forget_legacy_ombra_poi_strict(tmp_path, monkeypatch):
    """Forget storica senza firma: warn in shadow, fail legacy in strict."""
    _, pub = _keypair(tmp_path)
    _env(monkeypatch, pub)
    entry = _forget_entry()
    _, shadow = gate.evaluate({"bakes": [entry]}, strict=False)
    assert {f["code"] for f in shadow if f["level"] == "warn"} >= {"legacy"}
    assert [f for f in shadow if f["level"] == "fail"] == []
    _, strict = gate.evaluate({"bakes": [entry]}, strict=True)
    assert "legacy" in {f["code"] for f in strict if f["level"] == "fail"}
