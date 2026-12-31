#!/usr/bin/env python3
"""HT-097 — EVAL spina dorsale: aggrega gli eval sparsi in un solo gate versionato.

Un comando che risponde «l'ecosistema è sano oggi?». Ogni membro è una misura
esistente (gold set, calibrazione, skill-qa, eval dei server); la suite li esegue
fuori dal contesto LLM (subprocess, CPU-only, zero token generativi), raccoglie
la riga standard `{run_id, rev, kind, target, score, verdict, note}` e appende lo
stato in `benchmark/history/eval-suite.jsonl`. Exit ≠0 se un membro è rosso o
mancante: il verdetto della suite È il gate.

Uso:
    python3 benchmark/runner/eval_suite.py [--json] [--members a,b] [--history PATH]

Membri (id → cosa prova):
    gold        hit-rate di System 1 sul gold set (scripts/gold_set_scoring.py
                + pred.jsonl prodotto dal runner benchmark/scripts/gold_set_pred_runner.py)
    calibrazione gate dell'artefatto di calibrazione (`make check-calibration`)
    skill-qa    quick_validate dei SKILL.md del canone (HT-036)
    mcp-tools   risposte evals.xml contro il ground del progetto (`make -C ../hal_mcp_tools check-evals`)
    seo         eval runner offline di hal_seo (`make -C ../hal_seo eval`)

Soglia: un membro è `pass` solo con exit 0; `score` è il numero significativo
se l'output lo espone (hit-rate per gold, conteggi dove disponibili), altrimenti
None. Righe di history consecutive → trend Δ per membro (ultima vs precedente).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT / "benchmark" / "history" / "eval-suite.jsonl"
TIMEOUT_S = 300


def _git_rev() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return out.stdout.strip() or "unknown"
    except Exception:  # noqa: BLE001 - la rev non deve far fallire il gate
        return "unknown"


def _score_from(stdout: str) -> float | None:
    """Estrae il numero significativo: hit_rate se presente, altrimenti il primo score."""
    m = re.search(r'"hit_rate"\s*:\s*([0-9.]+)', stdout)
    if m:
        return float(m.group(1))
    m = re.search(
        r"(?:score|accuracy|pass_rate|hit)\s*[:=]\s*([0-9.]+)", stdout, re.IGNORECASE
    )
    return float(m.group(1)) if m else None


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_S,
            check=False,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        return proc.returncode, out[-2000:]
    except FileNotFoundError:
        return 127, f"comando non trovato: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"timeout {TIMEOUT_S}s"


def member_gold() -> dict:
    gold = ROOT / "benchmark" / "gold_set" / "gold_set.jsonl"
    pred = ROOT / "benchmark" / "gold_set" / "pred.jsonl"
    if not gold.exists() or not pred.exists():
        return {
            "kind": "gold",
            "target": "scripts/gold_set_scoring.py",
            "exit": 1,
            "score": None,
            "note": "gold set o pred.jsonl mancanti (pred via benchmark/scripts/gold_set_pred_runner.py)",
        }
    code, out = run(
        [sys.executable, "scripts/gold_set_scoring.py", str(gold), str(pred)], ROOT
    )
    score = _score_from(out)
    # gold_set_scoring è report-only (exit 0 sempre): la soglia è della suite.
    # Il default è un FLOOR di regressione ancorato alla baseline reale
    # (hit-rate 0.3496 al 2026-12-30): la spina deve essere verde su repo
    # pulito e rossa se il gold set peggiora. Il target 0.9 di docs/35 §3.5
    # resta obiettivo di HT-005 (gold set etichettato), non soglia di gate.
    threshold = float(os.environ.get("EVAL_GOLD_MIN", "0.30"))
    if code == 0 and score is not None and score < threshold:
        code = 1
        out = f"hit_rate {score} < soglia {threshold}"
    return {
        "kind": "gold",
        "target": "scripts/gold_set_scoring.py",
        "exit": code,
        "score": score,
        "note": out.strip().splitlines()[-1][:200] if out.strip() else "",
    }


def member_calibration() -> dict:
    code, out = run(["make", "-s", "check-calibration"], ROOT)
    return {
        "kind": "calibrazione",
        "target": "make check-calibration",
        "exit": code,
        "score": None,
        "note": out.strip().splitlines()[-1][:200] if out.strip() else "",
    }


def member_skill_qa() -> dict:
    code, out = run([sys.executable, "agents/scripts/skill_qa.py"], ROOT)
    fails = [ln for ln in out.splitlines() if "FAIL" in ln or "ERROR" in ln]
    return {
        "kind": "skill-qa",
        "target": "skill_qa.py (HT-036 quick_validate)",
        "exit": code,
        "score": None,
        "note": (fails[0][:200] if fails else "tutti i SKILL.md validi"),
    }


def member_repo(repo: str, target: str, make_target: str) -> dict:
    path = ROOT.parent / repo
    if not path.exists():
        return {
            "kind": f"server:{repo}",
            "target": make_target,
            "exit": 1,
            "score": None,
            "note": f"repo non presente in {path} (hook HT-099)",
        }
    code, out = run(["make", "-s", make_target], path)
    return {
        "kind": f"server:{repo}",
        "target": make_target,
        "exit": code,
        "score": _score_from(out),
        "note": out.strip().splitlines()[-1][:200] if out.strip() else "",
    }


def member_shadow() -> dict:
    code, out = run([sys.executable, "scripts/eval_shadow.py", "--json"], ROOT)
    decision, delta = None, None
    for line in reversed(out.splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        decision = row.get("decision")
        delta = (row.get("gate") or {}).get("delta_success_rate")
        break
    note = (
        f"decision: {decision}"
        if decision
        else (out.strip().splitlines()[-1][:200] if out.strip() else "")
    )
    if delta is not None:
        note += f" · Δ success {delta:+.4f}"
    return {
        "kind": "shadow",
        "target": "scripts/eval_shadow.py (HT-098 rollback_metrics gate)",
        "exit": code,
        "score": None,
        "note": note,
    }


def member_tool_cards() -> dict:
    """HT-099: card tool-eval del gateway — 1 tool x >=10 coppie Q&A->gold."""
    cards_dir = ROOT / "eval" / "tool-cards"
    cards = sorted(cards_dir.glob("*.md")) if cards_dir.is_dir() else []
    thin = []
    for c in cards:
        text = c.read_text(encoding="utf-8")
        n_qa = sum(1 for ln in text.splitlines() if ln.startswith("### Q"))
        if n_qa < 10:
            thin.append(f"{c.name}:{n_qa}")
    ok = bool(cards) and not thin
    return {
        "kind": "tool-cards",
        "target": "eval/tool-cards/ (HT-099)",
        "exit": 0 if ok else 1,
        "score": None,
        "note": (f"{len(cards)} card, tutte >=10 Q&A" if ok else
                 ("nessuna card" if not cards else "sotto soglia: " + ", ".join(thin))),
    }


MEMBERS = {
    "gold": member_gold,
    "calibrazione": member_calibration,
    "shadow": member_shadow,
    "skill-qa": member_skill_qa,
    "tool-cards": member_tool_cards,
    "mcp-tools": lambda: member_repo("hal_mcp_tools", "hal_mcp_tools", "check-evals"),
    "seo": lambda: member_repo("hal_seo", "hal_seo", "eval"),
}


def previous_results(history: Path) -> dict[str, dict]:
    if not history.exists():
        return {}
    last_run: dict[str, dict] = {}
    current = None
    for line in history.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        rid = row.get("run_id")
        if rid != current:
            current = rid
            last_run = {}
        if row.get("kind"):
            last_run[row["kind"]] = row
    return last_run


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        description="HT-097 EVAL spina dorsale: un solo gate sugli eval sparsi"
    )
    ap.add_argument("--json", action="store_true", help="solo righe JSON su stdout")
    ap.add_argument(
        "--members", default=",".join(MEMBERS), help="sottoinsieme separato da virgole"
    )
    ap.add_argument(
        "--history",
        default=str(HISTORY),
        help="file JSONL di history (default: benchmark/history/eval-suite.jsonl)",
    )
    args = ap.parse_args(argv)

    names = [n.strip() for n in args.members.split(",") if n.strip()]
    unknown = [n for n in names if n not in MEMBERS]
    if unknown:
        print(
            f"membri sconosciuti: {unknown} (validi: {list(MEMBERS)})", file=sys.stderr
        )
        return 2

    run_id = time.strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:6]
    rev = _git_rev()
    history = Path(args.history)
    prev = previous_results(history)

    rows, red = [], 0
    for name in names:
        started = time.monotonic()
        try:
            res = MEMBERS[name]()
        except Exception as error:  # noqa: BLE001 - un membro rotto è rosso, non un crash
            res = {
                "kind": name,
                "target": name,
                "exit": 1,
                "score": None,
                "note": f"errore: {error}",
            }
        res["verdict"] = "pass" if res["exit"] == 0 else "fail"
        if res["verdict"] == "fail":
            red += 1
        res["run_id"] = run_id
        res["rev"] = rev
        res["seconds"] = round(time.monotonic() - started, 1)
        p = prev.get(res["kind"])
        res["delta"] = (
            round(res["score"] - p["score"], 4)
            if res["score"] is not None and p and p.get("score") is not None
            else None
        )
        rows.append(res)

    history.parent.mkdir(parents=True, exist_ok=True)
    with history.open("a", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    if args.json:
        for r in rows:
            print(json.dumps(r, ensure_ascii=False))
    else:
        print(f"eval-suite run {run_id} rev {rev}")
        for r in rows:
            delta = f" Δ{r['delta']:+g}" if r.get("delta") is not None else ""
            score = f" score={r['score']}" if r["score"] is not None else ""
            mark = "✓" if r["verdict"] == "pass" else "✗"
            print(
                f"  {mark} {r['kind']:12s} {r['target']}{score}{delta}  {r['note'][:80]}"
            )
        verdict = "GREEN" if red == 0 else f"RED ({red} membri rossi)"
        print(f"esito: {verdict} · history: {history}")
    return 0 if red == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
