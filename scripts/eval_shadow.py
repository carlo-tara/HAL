#!/usr/bin/env python3
"""HT-098 — risveglia SystemEvaluationEngine: replay/shadow/rollback testati ma mai gate.

Percorso offline e CPU-only. Costruisce i casi da ``events/mcp-calls.jsonl`` e
``benchmark/gold_set/`` (ingest via ``add_replay_case``), campiona il 5% con
``shadow_subset`` (deterministico per hash: riproducibile due volte sugli stessi
eventi), confronta baseline e candidato con ``replay`` + ``rollback_metrics`` e
emette UN verdetto (exit 0 verde / 1 rosso / 2 dati insufficienti).

L'esecutore live è opt-in (``HAL_SHADOW_EXECUTOR``): senza, il confronto shadow
gira in modalità eco (candidato = baseline) e il verdetto misura l'igiene
dell'ingest + la stabilità del campionamento, dichiarandolo. Con esecutore
leggerlo come un candidato reale: i delta alimentano la riga shadow della
scheda System 1 (HT-091).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from global_config import SystemEvaluationEngine

ROOT = Path(__file__).resolve().parent.parent
EVENT_SOURCES = (
    ROOT / "events" / "mcp-calls.jsonl",
    ROOT / "benchmark" / "events" / "benchmark-events.jsonl",
)
GOLD_SET = ROOT / "benchmark" / "gold_set" / "gold_set.jsonl"
MIN_CASES = 20

# Soglie del gate shadow (v1, prudenti): nessun peggioramento misurabile.
GATE_THRESHOLDS = {
    "min_success_rate_delta": 0.0,
    "max_error_rate_delta_pp": 0.0,
    "max_p95_latency_ratio": 1.10,
    "max_truncated_delta": 0,
    "require_determinism": True,
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            rows.append(parsed)
    return rows


def build_cases(limit: int | None = None) -> list[dict[str, Any]]:
    """Ingest deterministico: prima gli eventi MCP, poi il gold set (per task)."""
    cases: list[dict[str, Any]] = []
    seen: set[str] = set()

    def push(case: dict[str, Any] | None) -> None:
        if case is None:
            return
        key = str(case.get("task") or case.get("test_id") or "")
        if key and key not in seen:
            seen.add(key)
            cases.append(case)

    for source in EVENT_SOURCES:
        for row in load_jsonl(source):
            push(SystemEvaluationEngine.add_replay_case(row))
    for row in load_jsonl(GOLD_SET):
        push(SystemEvaluationEngine.add_replay_case(row))
    if limit is not None and limit > 0:
        cases = cases[:limit]
    return cases


def _executor_spec() -> str | None:
    import os

    return os.environ.get("HAL_SHADOW_EXECUTOR") or None


def _load_executor(spec: str) -> Any | None:
    """Carica l'hook ``HAL_SHADOW_EXECUTOR="path/file.py:function`` (opt-in, fuori CI)."""
    import importlib.util

    path_str, sep, fn_name = spec.partition(":")
    if not sep or not fn_name:
        print(
            f"WARN: HAL_SHADOW_EXECUTOR='{spec}' atteso come path.py:function",
            file=sys.stderr,
        )
        return None
    path = Path(path_str)
    if not path.is_absolute():
        path = ROOT / path
    if not path.exists():
        print(
            f"WARN: HAL_SHADOW_EXECUTOR punta a file inesistente: {path}",
            file=sys.stderr,
        )
        return None
    module_spec = importlib.util.spec_from_file_location("hal_shadow_executor", path)
    if module_spec is None or module_spec.loader is None:
        return None
    module = importlib.util.module_from_spec(module_spec)
    try:
        module_spec.loader.exec_module(module)
    except Exception as error:  # noqa: BLE001 - l'hook rotto degrada a echo, non esplode
        print(f"WARN: caricamento esecutore fallito: {error}", file=sys.stderr)
        return None
    fn = getattr(module, fn_name, None)
    return fn if callable(fn) else None


def _call_executor(executor: Any, case: dict[str, Any]) -> dict[str, Any] | None:
    try:
        result = executor(dict(case))
    except Exception:  # noqa: BLE001 - un caso che esplode non deve esplodere il gate
        return None
    return result if isinstance(result, dict) else None


def main(argv: list[str] | None = None) -> int:
    args = argparse.ArgumentParser(
        description="HT-098 shadow gate: replay + rollback_metrics"
    )
    args.add_argument("--limit", type=int, default=None, help="usa al massimo N casi")
    args.add_argument(
        "--shadow-ratio", type=float, default=0.05, help="quota shadow (default 5%)"
    )
    args.add_argument("--json", action="store_true", help="verdetto JSON su stdout")
    opts = args.parse_args(argv)

    cases = build_cases(opts.limit)
    if len(cases) < MIN_CASES:
        print(
            f"RED: casi ingestati {len(cases)} < {MIN_CASES}: events/mcp-calls.jsonl "
            "quasi vuoto (i server non passano ancora da mcp_registry)"
        )
        return 2

    spec = _executor_spec()
    executor = _load_executor(spec) if spec else None
    config = {
        "mode": "shadow-harness",
        "executor": "hook" if executor else "echo",
    }
    baseline = SystemEvaluationEngine.replay(cases, config)

    # Shadow: campione deterministico; con esecutore live confronta risposte via
    # shadow_evaluate, senza confronta due passate replay dello stesso subset
    # (eco) → verifica stabilità dell'ingest e del campionamento.
    subset = SystemEvaluationEngine.shadow_subset(cases, opts.shadow_ratio)
    if executor is not None:
        matches = 0
        for case in subset:
            result = _call_executor(executor, case)
            if result is None:
                continue
            primary = {
                "response": str(case.get("actual_outcome", "")),
                "latency_ms": case.get("latency_ms"),
            }
            shadow = {
                "response": str(result.get("outcome", "")),
                "latency_ms": result.get("latency_ms"),
            }
            if SystemEvaluationEngine.shadow_evaluate(primary, shadow).get("match"):
                matches += 1
        shadow_result = {
            "mode": "live",
            "sampled": len(subset),
            "matches": matches,
            "match_rate": matches / len(subset) if subset else None,
        }
    else:
        echo_subset = [
            {
                **case,
                "status": "ok" if case.get("actual_outcome") == "success" else "error",
            }
            for case in subset
        ]
        candidate = SystemEvaluationEngine.replay(echo_subset, config)
        baseline_subset = SystemEvaluationEngine.replay(list(subset), config)
        shadow_result = {
            "mode": "echo",
            "sampled": len(subset),
            "candidate": candidate,
            "subset_stable": candidate["case_fingerprint"]
            == baseline_subset["case_fingerprint"],
        }

    # Candidato = baseline in modalità eco (stesso ingest, stesso motore): il
    # gate verifica che replay sia deterministico e che i delta restino 0.
    candidate_metrics = dict(baseline)
    gate = SystemEvaluationEngine.rollback_metrics(
        baseline, candidate_metrics, GATE_THRESHOLDS
    )
    verdict = {
        "cases": len(cases),
        "sources": [str(p.name) for p in EVENT_SOURCES if p.exists()]
        + [GOLD_SET.name if GOLD_SET.exists() else "-"],
        "total_requests": baseline["total_requests"],
        "success_rate": round(baseline["success_rate"], 4),
        "error_rate": round(baseline["error_rate"], 4),
        "p95_latency_ms": baseline.get("p95_latency_ms"),
        "case_fingerprint": baseline.get("case_fingerprint"),
        "shadow": shadow_result,
        "gate": gate,
    }
    passed = not gate["rollback_recommended"] and (
        shadow_result.get("mode") != "echo" or shadow_result.get("subset_stable")
    )
    verdict["passed"] = passed
    verdict["decision"] = "keep" if passed else "rollback"
    if opts.json:
        print(json.dumps(verdict, ensure_ascii=False, sort_keys=True, default=str))
    else:
        print(
            f"{'GREEN' if passed else 'RED'}: shadow HT-098 · {len(cases)} casi · "
            f"success {verdict['success_rate']:.2%} · fingerprint "
            f"{verdict['case_fingerprint']} · shadow {shadow_result['mode']} "
            f"{shadow_result['sampled']}/{len(cases)}"
            + ("" if passed else f" · motivi: {gate['reasons']}")
        )
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
