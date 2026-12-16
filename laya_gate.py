"""Gate System 1 canonico — soglie e helper condivisi da CLI, MCP e gateway.

Sorgente unica (hal_system1); ``hal_gateway/laya_gate.py`` è una copia
tracciata (mirror): il symlink assoluto non risolve su CI GitHub (repo
privato, non clonabile dal runner) e la guardia
``hal_gateway/tests/test_laya_gate_mirror.py`` verifica il drift dove il
sorgente esiste. I tre binding (`router.py` CLI, `mcp_laya.py`,
`laya_service.py` gateway) condividono le stesse soglie e non possono
divergere silenziosamente.
Modulo puro stdlib, nessun import da laya_service/server.

Telemetria di riferimento — laya_calls 2026-10-11→30 (8k chiamate):
* la ``confidence`` del server è 1 - entropia normalizzata e dipende da k: a
  k=2 solo il 6-8% dei verdetti supera 0,8 benché il 54% abbia top1>0,8 — usarla
  come soglia fa escalation inutili;
* il segnale corretto è il margine top1-top2: margin≥0,5 → accuracy 96,5% su
  `noul`; sulle decision-family (choice/routing) NO — rv7 2026-11-05: n=94 voti,
  37% anche a margin≥0,5/0,6 → k≥cap non è mai direttamente accettabile;
* a k≥4 i margini alti convivono con masse disperse e over-confidence
  misurata (rifactor a conf 0,99 errati): dal run rv7 il cap esclude `system1_direct`
  a prescindere da top1 (eccezione top1≥0,8 del 2026-10-31 revocata dai dati);
* 2026-12-01 (1.987 verdetti): sulle decision-family il margin è piatto
  36–41% a ogni banda — ``decision_family=True`` sopprime
  ``accept_with_caution`` anche sotto il cap (46–56% post ensemble);
  noul (99,9%, 1.601) non usa il flag: lì il margine discrimina.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
from datetime import UTC
from typing import Any

# Decision thresholds on the top-1 vs top-2 probability margin.
FAST_MARGIN = float(os.environ.get("LAYA_FAST_MARGIN", "0.5"))
ESCALATE_MARGIN = float(os.environ.get("LAYA_ESCALATE_MARGIN", "0.15"))

# 3-bucket routing thresholds (telemetry-driven): 39% of calls land in the
# unclear zone (margin < 0.4); ≥0.6 is the ~96,5% accuracy band.
ROUTE_FAST = float(os.environ.get("LAYA_ROUTE_FAST", "0.6"))
ROUTE_SELF_CONSISTENT = float(os.environ.get("LAYA_ROUTE_SELF_CONSISTENT", "0.4"))

# Direct gate k-aware: a k ≥ DIRECT_CAP_OPTIONS non basta il margine, serve
# top1 ≥ DIRECT_MIN_TOP1 (over-confidence misurata a k grande).
DIRECT_CAP_OPTIONS = int(os.environ.get("LAYA_DIRECT_CAP_OPTIONS", "4"))
DIRECT_MIN_TOP1 = float(os.environ.get("LAYA_DIRECT_MIN_TOP1", "0.8"))

# T-73140 (ok PO 2026-11-09): a k ≥ cap System 1 non è un decisore — il
# ranking top-N è il suo output autoritativo, la scelta finale è System 2.
SHORTLIST_TOP_N = 2


def shortlist_forced(n_options: int) -> bool:
    """True se il set di opzioni è troppo grande perché S1 scelga (T-73140)."""
    return n_options >= DIRECT_CAP_OPTIONS


def top_shortlist(
    probs: dict[str, float], n: int = SHORTLIST_TOP_N
) -> list[dict[str, Any]]:
    """Top-n {"option", "probability"} ordinate per probabilità (tie-break per
    nome, deterministico). Vuoto se probs assente."""
    if not probs:
        return []
    ranked = sorted(probs.items(), key=lambda kv: (-kv[1], kv[0]))
    return [{"option": o, "probability": round(p, 3)} for o, p in ranked[:n]]


def family_forced_escalation(function_family: str | None) -> bool:
    """rv8 f4 (C1'): LAYA_FAMILY_ESCALATION_OVERRIDES — lista virgolata di
    famiglie (mcp_routing, mcp_choice, ...) forzate a escalate_system2 dai
    binding. Lettura live dall'env: il gate si regola senza toccare codice."""
    if not function_family:
        return False
    raw = os.environ.get("LAYA_FAMILY_ESCALATION_OVERRIDES", "")
    return function_family in {item.strip() for item in raw.split(",") if item.strip()}


def _answer_probs(response: Any, options: list[str]) -> dict[str, float] | None:
    """Probabilities restricted to ``options`` and renormalized, or None if absent."""
    probs = response.get("probabilities") if isinstance(response, dict) else None
    if not isinstance(probs, dict):
        return None
    cleaned: dict[str, float] = {}
    for option in options:
        try:
            cleaned[option] = max(0.0, float(probs.get(option, 0.0)))
        except (TypeError, ValueError):
            cleaned[option] = 0.0
    total = sum(cleaned.values())
    if total <= 0:
        return None
    return {option: value / total for option, value in cleaned.items()}


def _top_and_margin(probs: dict[str, float]) -> tuple[str, float]:
    ranked = sorted(probs.items(), key=lambda item: item[1], reverse=True)
    top, first = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else 0.0
    return top, first - second


def verdict_directly_acceptable(
    n_options: int, top1: float, margin: float, fast: float
) -> bool:
    """True se il verdetto System 1 è accettabile senza seconda passata.

    Dal run rv7: con ``n_options`` ≥ ``DIRECT_CAP_OPTIONS`` il verdetto non è
    mai diretto — la telemetria (voti outcome n=94) misura decision-family 37%
    anche a margin≥0,6, con 29/56 errori dentro la zona direct; l'eccezione
    top1≥``DIRECT_MIN_TOP1`` del 2026-10-31 non reggeva (refactor a conf 0,99
    votati incorrect). ``top1`` resta in firma per compatibilità dei binding ma
    non interviene più. Sotto il cap vale solo il margine.
    """
    if n_options >= DIRECT_CAP_OPTIONS:
        return False
    return margin >= fast


def decision_recommendation(
    n_options: int,
    top1: float,
    margin: float,
    fast: float,
    unclear: float,
    decision_family: bool = False,
) -> str:
    """Etichetta Strategy C: direct / caution / escalate dal gate k-aware.

    T-73140 (ok PO 2026-11-09): a ``n_options`` ≥ ``DIRECT_CAP_OPTIONS`` la
    banda ``accept_with_caution`` è soppressa — la telemetria rv7 mostra che
    S1 su choice/routing k≥4 non discrimina (31–41% ≈ random, top-2 quasi
    sempre contenente la risposta voluta): S1 ordina (``top_shortlist``), la
    selezione finale è sempre System 2. Sotto il cap il comportamento è
    invariato.

    ``decision_family=True`` estende la soppressione anche sotto il
    cap: la telemetria 2026-12-01 (1.987 verdetti, finestra
    2026-10-11→12-01) misura sulle famiglie mcp_choice /
    mcp_routing / smart_option un'accuracy piatta 36–41% a ogni
    banda di margine, e la zona ``accept_with_caution`` vale
    46–56% anche dopo il pass di self-consistency — una moneta.
    Con il flag il ladder collassa: ``system1_direct`` solo a
    ``margin ≥ fast`` (70%, n=10 — unica banda sopra il caso),
    tutto il resto ``escalate_system2``. Il noul (1.601 verdetti,
    99,9%) non usa il flag: lì il margine è discriminante e il
    ladder storico resta valido.
    """
    if verdict_directly_acceptable(n_options, top1, margin, fast):
        return "system1_direct"
    if decision_family:
        return "escalate_system2"
    if shortlist_forced(n_options):
        return "escalate_system2"
    if margin >= unclear:
        return "accept_with_caution"
    return "escalate_system2"


# ---------------------------------------------------------------------------
# HT-068 — Il loop di calibrazione come consumatore normativo (docs/35 §3.1–3.2).
# L'artefatto `calibration-vN.json` (prodotto da fit_calibrate, T-CF110) è la
# versione NORMATIVA delle bande; `LAYA_CALIBRATION_TABLE` resta descrittiva
# (telemetria). Qui solo lettura/validazione: integrità sha256, freschezza,
# guardia Wilson (auto mai con n basso o LB sotto target), temperatura, set
# conformal, applicazione banda. Un artefatto rotto = artefatto assente: il
# gate degrada sulla scala margin, mai eccezioni.
# ---------------------------------------------------------------------------

CALIBRATION_MAX_AGE_DAYS_DEFAULT = 14
CALIBRATION_N_MIN_DEFAULT = 30
CALIBRATION_TARGET_DEFAULT = 0.90
_CALIB_NAME_RE = re.compile(r"^calibration-v(\d+)\.json$")


def calibration_sha(payload: dict) -> str:
    """sha256 canonico dell'artefatto (senza il campo `sha256` stesso)."""
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _calibration_latest(directory: str):
    """Il file `calibration-v<N>.json` con N massimo (bump = atto deliberato)."""
    best, best_n = None, -1
    try:
        names = os.listdir(directory)
    except OSError:
        return None
    for name in names:
        m = _CALIB_NAME_RE.match(name)
        if m and int(m.group(1)) > best_n:
            best, best_n = os.path.join(directory, name), int(m.group(1))
    return best


def load_calibration(artifact_path=None, directory=None, now=None, max_age_days=None):
    """Carica l'artefatto normativo: (doc | None, reason | None).

    Motivi: `sha-mismatch` | `stale` | `malformed`. `(None, None)` = assente:
    non è un errore, è la condizione naturale di shadow prima del primo bump
    (T-CF110). Envar: LAYA_CALIBRATION_ARTIFACT, LAYA_CALIBRATION_DIR,
    LAYA_CALIBRATION_MAX_AGE_DAYS (default 14).
    """
    from datetime import datetime, timedelta

    if artifact_path is None:
        artifact_path = (
            os.environ.get("LAYA_CALIBRATION_ARTIFACT") or ""
        ).strip() or None
    if directory is None:
        directory = (
            os.environ.get("LAYA_CALIBRATION_DIR") or ""
        ).strip() or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "benchmarks"
        )
    if max_age_days is None:
        try:
            max_age_days = float(
                os.environ.get("LAYA_CALIBRATION_MAX_AGE_DAYS")
                or CALIBRATION_MAX_AGE_DAYS_DEFAULT
            )
        except ValueError:
            max_age_days = CALIBRATION_MAX_AGE_DAYS_DEFAULT
    path = artifact_path or _calibration_latest(directory)
    if not path or not os.path.isfile(path):
        return None, None
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError):
        return None, "malformed"
    if not isinstance(doc, dict) or any(
        k not in doc for k in ("version", "generated_at", "sha256", "families")
    ):
        return None, "malformed"
    # Contratto canonico del generatore (fit_calibrate.canon_sha / META_KEYS =
    # calib_version, generated_at, sha256): la firma copre solo il contenuto
    # stabile. Includere generated_at nel body significava rifiutare ogni
    # artefatto reale (sha-mismatch perenne -> banda statica).
    body = {
        k: v
        for k, v in doc.items()
        if k not in ("calib_version", "generated_at", "sha256")
    }
    if calibration_sha(body) != doc["sha256"]:
        return None, "sha-mismatch"
    try:
        generated = datetime.fromisoformat(str(doc["generated_at"]))
        if generated.tzinfo is None:
            generated = generated.replace(tzinfo=UTC)
    except ValueError:
        return None, "malformed"
    if (now or datetime.now(UTC)) - generated > timedelta(days=max_age_days):
        return None, "stale"
    return doc, None


def calibration_band(artifact, family: str, margin):
    """Banda d'arte per (famiglia, margin), con guardia anti-regressione.

    Auto solo se la famiglia è KEPT e la banda lo dichiara, con n >= n_min e
    Wilson LB >= target_precision: un bug del generatore non concede mai
    automisura al consumer (docs/35 §5: pavimento n, mai auto per decreto).
    """
    fam = (artifact.get("families") or {}).get(family) or {}
    if fam.get("status") != "KEPT" or margin is None:
        return None
    try:
        n_min = int(fam.get("n_min", CALIBRATION_N_MIN_DEFAULT))
        target = float(fam.get("target_precision", CALIBRATION_TARGET_DEFAULT))
    except (TypeError, ValueError):
        return None
    for band in fam.get("bands") or []:
        lo = band.get("lo")
        hi = band.get("hi")
        lo = float("-inf") if lo is None else float(lo)
        if hi is None or lo <= float(margin) < float(hi):
            verdict = band.get("verdict")
            if verdict not in ("auto", "review", "escalate"):
                verdict = "review"
            if verdict == "auto" and (
                int(band.get("n", 0)) < n_min
                or float(band.get("wilson_lb", 0.0)) < target
            ):
                verdict = "review"  # guardia: mai auto con prove insufficienti
            return dict(band, verdict=verdict)
    return None


def calibrated_probabilities(probs, temperature):
    """Temperature scaling: softmax(log p / T). T assente/<=0 = identità."""
    if not probs:
        return probs
    try:
        t = float(temperature)
    except (TypeError, ValueError):
        return dict(probs)
    if t <= 0:
        return dict(probs)
    logits = {k: math.log(max(float(p), 1e-12)) / t for k, p in probs.items()}
    top = max(logits.values())
    exps = {k: math.exp(v - top) for k, v in logits.items()}
    s = sum(exps.values()) or 1.0
    return {k: v / s for k, v in exps.items()}


def calibration_conformal_set(cal_probs, coverage: float = CALIBRATION_TARGET_DEFAULT):
    """Insieme conformal minimale: prefisso ordinato per probabilità calibrata
    la cui cumulata raggiunge la copertura. Quando sbaglia, sbaglia onestamente:
    la label vera c'è con probabilità >= copertura (docs/35 §3.1).
    """
    if not cal_probs:
        return []
    try:
        cov = float(coverage)
    except (TypeError, ValueError):
        cov = CALIBRATION_TARGET_DEFAULT
    ordered = sorted(cal_probs, key=lambda k: -float(cal_probs[k]))
    acc, out = 0.0, []
    for label in ordered:
        out.append(label)
        acc += float(cal_probs[label])
        if acc >= cov or len(out) == len(ordered):
            break
    return out


def apply_calibration_band(recommendation: str, verdict, k_forced: bool = False) -> str:
    """Banda → raccomandazione. La banda NON scavalca mai il gate k>=4
    (T-73140: a k>=4 System 1 only ranks) e non promuove mai oltre auto
    certificato: review declassa direct, escalate oscura direct.
    """
    if verdict is None:
        return recommendation
    if k_forced:
        return "escalate_system2"
    if verdict == "auto":
        return "system1_direct"
    if verdict == "review":
        return (
            "accept_with_caution"
            if recommendation == "system1_direct"
            else recommendation
        )
    if verdict == "escalate":
        return "escalate_system2"
    return recommendation
