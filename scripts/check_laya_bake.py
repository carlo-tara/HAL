#!/usr/bin/env python3
"""HT-077 — Gate meccanico della bake nei pesi (docs/30, Article 3, T-F04DB).

Baking facts nei pesi significa che il modello è una revisione del serving:
senza gate, promozione e rollback restano un giudizio di memoria. Questo script
legge il manifest del worker sthiti e giudica l'entry più recente:

  1. **firma** — entry `signed` con `signature` ed25519 verificata contro la
     pubblica fidata (`LAYA_BAKE_TRUSTED_KEYS`); entry legacy senza firma sono
     tollerate nella finestra shadow, bocciate in strict;
  2. **freschezza** — età ≤ `LAYA_BAKE_MAX_AGE_DAYS`;
  3. **campi metrici** — `kl` ≤ `LAYA_BAKE_KL_MAX` (su testo protetto ≤0.03,
     Article 3), `ece` ≤ `LAYA_BAKE_ECE_MAX`, `n_decision` ≥
     `LAYA_BAKE_N_DECISION_MIN` (power gate), tutti presenti nell'entry;
  4. **equivalenza runtime** — `template_hash` contro il bank runtime corrente
     (`LAYA_BAKE_EXPECT_TEMPLATE_HASH`, confronto T-F04DB; senza atteso, warn).

Modalità: `LAYA_SHADOW_BAKE_GATE=1` (default) = ogni fail diventa WARN con
exit 0 (shadow fino al flip documentato, post-HT-089 con manifest firmato);
`--strict`/`LAYA_STRICT_BAKE_GATE=1` = fail veri exit 1. `--report` = righe
riassuntive per status-all/mcp-health (mai exit ≠ 0 in report).

Uso:
    python3 scripts/check_laya_bake.py                 # shadow, default env
    python3 scripts/check_laya_bake.py --strict        # flip post-HT-089
    python3 scripts/check_laya_bake.py --report        # sezione humana
    python3 scripts/check_laya_bake.py --json          # esito macchina

Contratto firma: stesso sha256 canonico del body (chiavi signature/sig_alg/
signed escluse) del producer hal_system1 `services/sthiti/worker.py` — se i
due divergono ogni verifica è sha-mismatch perenne (lezione HT-078).
"""
from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

DEFAULT_MANIFEST = "/var/www/hal_state/sthiti/store/manifest.json"
SIG_KEYS = ("signature", "sig_alg", "signed")


def _envf(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return default


def entry_sha(entry: dict) -> str:
    """sha256 canonico sul body dell'entry (chiavi di firma escluse)."""
    body = {k: v for k, v in entry.items() if k not in SIG_KEYS}
    blob = json.dumps(
        body, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return __import__("hashlib").sha256(blob).hexdigest()


def verify_signature(entry: dict, trusted_pem: str) -> bool | None:
    """True/False con la pubblica fidata; None se entry senza firma (legacy).

    La chiave è Ed25519 (firma su digest canonico dell'entry); il guard su tipo
    soddisfa il checker, che altrimenti vede l'unione dei tipi di
    ``public_key()`` e non prova l'esistenza di ``verify``.
    """
    sig = entry.get("signature")
    if not sig:
        return None
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives.serialization import load_pem_public_key

    path = Path(str(trusted_pem))
    blob = path.read_bytes() if path.is_file() else str(trusted_pem).encode("utf-8")
    pub = load_pem_public_key(blob)
    if not isinstance(pub, Ed25519PublicKey):
        raise TypeError("firma bake: chiave fidata non Ed25519")
    try:
        pub.verify(bytes.fromhex(sig), entry_sha(entry).encode("ascii"))
        return True
    except Exception:  # noqa: BLE001 — firma non valida o formato errato
        return False


def evaluate(
    manifest: dict | None, *, now: datetime | None = None, strict: bool = False
) -> tuple[dict | None, list[dict]]:
    """Giudica l'entry di bake più recente. Ritorna (entry, findings)."""
    now = now or datetime.now(UTC)
    findings: list[dict] = []

    def add(level: str, code: str, msg: str) -> None:
        findings.append({"level": level, "code": code, "msg": msg})

    bakes = (manifest or {}).get("bakes") or []
    if not bakes:
        add("fail", "bake-assente", "manifest senza bake (nessuna entry da giudicare)")
        return None, findings

    entry = max(bakes, key=lambda e: e.get("ts") or 0)
    shadow = not strict
    lvl = lambda f: "warn" if shadow and f == "fail" else f

    # 1) firma
    keys = os.environ.get("LAYA_BAKE_TRUSTED_KEYS", "")
    signed = bool(entry.get("signed"))
    if not signed:
        allow_legacy = os.environ.get("LAYA_BAKE_ALLOW_LEGACY", "0") == "1"
        if strict and not allow_legacy:
            add(
                "fail",
                "legacy",
                "entry senza firma (finestra shadow chiusa: LAYA_BAKE_ALLOW_LEGACY=1 solo per eccezioni)",
            )
        elif not strict:
            add("warn", "legacy", "entry senza firma tollerata in shadow")
    elif not keys:
        add(
            lvl("fail"),
            "chiave-assente",
            "entry firmata ma LAYA_BAKE_TRUSTED_KEYS non impostata: gate inerte sulla firma",
        )
    else:
        ok = verify_signature(entry, keys)
        if ok is False:
            add(
                "fail",
                "firma-invalida",
                "signature non verifica con la pubblica fidata (sha256 del body non corrisponde)",
            )
        elif ok is None:
            add("fail", "firma-mancante", "entry marcata signed ma senza signature")

    # 2) freschezza
    max_age = _envf("LAYA_BAKE_MAX_AGE_DAYS", 7)
    try:
        ts = datetime.fromtimestamp(float(entry.get("ts") or 0), UTC)
        age_days = (now - ts).total_seconds() / 86400
        if age_days > max_age:
            add(
                lvl("fail"),
                "stale",
                f"bake di {age_days:.1f} giorni fa oltre la finestra di {max_age:g}",
            )
        elif age_days < 0:
            add(
                lvl("fail"),
                "ts-futuro",
                f"ts nel futuro di {-age_days:.1f} giorni (orologio rotto)",
            )
    except (TypeError, ValueError):
        add("fail", "ts-invalido", f"ts non interpretabile: {entry.get('ts')!r}")

    # 3) campi metrici — non si applicano al forget: non inserisce fatti,
    #    kl/ece/n_decision sono senza oggetto e il bank non cambia stato
    #    (la firma sotto copre l'integrità dell'operazione).
    if entry.get("status") == "forget":
        return entry, findings
    missing = [
        f for f in ("template_hash", "kl", "ece", "n_decision") if f not in entry
    ]
    if missing:
        add(
            lvl("fail"),
            "campo-assente",
            f"entry predatata (campi {', '.join(missing)} non esposti dal producer)",
        )
    kl = entry.get("kl")
    if kl is not None:
        kl_max = _envf("LAYA_BAKE_KL_MAX", 0.03)
        if float(kl) > kl_max:
            add(
                "fail",
                "kl-oltre",
                f"kl {kl} > {kl_max:g} (soglia testo protetto, Article 3)",
            )
    ece = entry.get("ece")
    if ece is not None:
        ece_max = _envf("LAYA_BAKE_ECE_MAX", 0.10)
        if float(ece) > ece_max:
            add("fail", "ece-oltre", f"ece {ece} > {ece_max:g} (calibrazione VG-01)")
    n_dec = entry.get("n_decision")
    n_min = _envf("LAYA_BAKE_N_DECISION_MIN", 1)
    if n_dec is None and "n_decision" in missing:
        pass  # predatata: campo-assente già copre, non raddoppiare il rumore
    elif n_dec is None or float(n_dec or 0) < n_min:
        add(
            lvl("fail"),
            "n-decision",
            f"n_decision {n_dec} sotto la soglia di potenza {n_min:g}",
        )

    # 4) equivalenza runtime (T-F04DB)
    expected = os.environ.get("LAYA_BAKE_EXPECT_TEMPLATE_HASH", "")
    got = entry.get("template_hash")
    if got is None:
        pass  # predatata (campo-assente) o forget: nulla da confrontare
    elif expected:
        if got != expected:
            add(
                lvl("fail"),
                "bank-mismatch",
                f"template_hash {got!r} != runtime atteso {expected!r} (la bake non è il serving)",
            )
    else:
        add(
            lvl("fail"),
            "bank-nu",
            "LAYA_BAKE_EXPECT_TEMPLATE_HASH non impostato: equivalenza runtime non verificata",
        )

    return entry, findings


def format_report(entry: dict | None, findings: list[dict], *, strict: bool) -> str:
    mode = "strict" if strict else "shadow"
    if entry is None:
        return f"bake: nessuna entry giudicabile ({mode})"
    ts = datetime.fromtimestamp(float(entry.get("ts") or 0), UTC).strftime(
        "%Y-%m-%d %H:%M"
    )
    sig = "firmata" if entry.get("signed") else "legacy"
    lines = [f"bake: {entry.get('job_id', '?')} · {ts} · {sig} · {mode}"]
    for f in findings:
        lines.append(f"  [{f['level'].upper()}] {f['code']}: {f['msg']}")
    if not findings:
        lines.append("  [OK] nessun rilievo")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    report_only = "--report" in argv
    as_json = "--json" in argv
    strict = "--strict" in argv or os.environ.get("LAYA_STRICT_BAKE_GATE", "0") == "1"
    manifest_path = os.environ.get("LAYA_BAKE_MANIFEST", DEFAULT_MANIFEST)
    if "--manifest" in argv:
        manifest_path = argv[argv.index("--manifest") + 1]

    manifest = None
    try:
        manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        manifest = None

    entry, findings = evaluate(manifest, strict=strict)
    hard = [f for f in findings if f["level"] == "fail"]
    exit_code = 1 if (hard and strict and not report_only) else 0

    if report_only:
        print(format_report(entry, findings, strict=strict))
        return 0
    if as_json:
        print(
            json.dumps(
                {
                    "entry": entry,
                    "strict": strict,
                    "findings": findings,
                    "exit": exit_code,
                },
                ensure_ascii=False,
            )
        )
        return exit_code

    if not hard and not any(f["level"] == "warn" for f in findings):
        print("check-laya-bake: OK — bake corrente coerente")
    else:
        print(format_report(entry, findings, strict=strict))
        if strict:
            print(f"check-laya-bake: FAIL — {len(hard)} rilievi", file=sys.stderr)
        else:
            print(
                "check-laya-bake: SHADOW — rilievi non bloccanti (flip: LAYA_STRICT_BAKE_GATE=1)"
            )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
