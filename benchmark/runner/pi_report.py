#!/usr/bin/env python3
"""pi_report.py — legge la history delle run e stampa il verdetto del pilota.

Reason why: §9 del documento fende criteri numerici che restano opinabili se nessuno
li calcola. Qui le soglie sono pre-registrate in config.json e il verdetto è
riproducibile: run → metriche → GREEN/RED, con append della decisione su history.
Stdlib only.

Uso:
  python3 benchmark/runner/pi_report.py
  python3 benchmark/runner/pi_report.py --arms pi --baseline zed --json
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_CFG = Path(__file__).resolve().parents[1] / "pi" / "config.json"
DEGRADED = {"error", "offline", "timeout", "http_error", "rate_limited"}


def load_cfg(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_runs(path, arms, tasks=None):
    out = []
    if not path or not Path(path).is_file():
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("arm") in arms and (not tasks or r.get("task_id") in tasks):
                out.append(r)
    return out


def ts_of(v):
    if isinstance(v, (int, float)):
        return v if v > 1e12 else v * 1000.0
    if isinstance(v, str):
        try:
            return datetime.fromisoformat(v).timestamp() * 1000.0
        except ValueError:
            return None
    return None


def load_events(path, purpose_prefix, arms):
    """Eventi del registro del pilota, indicizzati per (task, arm).

    Chiave dal purpose «pi-eval:<task>:<arm>» o, in fallback, dalla trace
    «pp-<task>-<arm>» ereditata dall'ambiente: le chiamate partite da bash
    dentro il container (mcp_registry.py senza --purpose) restano attribuite.
    """
    idx = {}
    total = 0
    if not Path(path).is_file():
        return idx, 0
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            total += 1
            key = None
            p = ev.get("purpose") or ""
            if p.startswith(purpose_prefix + ":"):
                parts = p.split(":")
                if len(parts) >= 3:
                    key = (parts[1], parts[2])
            if key is None:
                tr = ev.get("trace_id") or ""
                if tr.startswith("pp-"):
                    tid_, _, arm_ = tr[3:].partition("-")
                    if tid_ and arm_:
                        key = (tid_, arm_)
            if key is None:
                continue
            if arms and key[1] not in arms:
                continue
            idx.setdefault(key, []).append(ev)
    return idx, total


def mcp_stats(events):
    """Conti per le chiamate MCP di una run, dalla sola telemetria del registro."""
    st = {
        "calls": 0,
        "errors": 0,
        "lat_p95_ms": None,
        "servers": set(),
        "tools": set(),
        "statuses": {},
    }
    for ev in events or []:
        st["calls"] += 1
        status = ev.get("status") or "unknown"
        st["statuses"][status] = st["statuses"].get(status, 0) + 1
        if status in DEGRADED:
            st["errors"] += 1
        if ev.get("server"):
            st["servers"].add(ev["server"])
        if ev.get("tool"):
            st["tools"].add(ev["tool"])
    if events:
        lat = sorted(
            ev.get("latency_ms")
            for ev in events
            if isinstance(ev.get("latency_ms"), (int, float))
        )
        if lat:
            st["lat_p95_ms"] = round(lat[min(len(lat) - 1, int(len(lat) * 0.95))], 1)
    st["servers"] = sorted(st["servers"])
    st["tools"] = sorted(st["tools"])
    return st


def gap_share(events):
    """Quota di tempo non coperta da chiamate MCP registrate (proxy del gap)."""
    if not events:
        return None
    stamps = [ts_of(ev.get("ts")) for ev in events]
    stamps = [s for s in stamps if s]
    if len(stamps) < 2:
        return None
    span = max(stamps) - min(stamps)
    if span <= 0:
        return 0.0
    tool = sum(ev.get("latency_ms") or 0 for ev in events)
    return round(max(0.0, span - tool) / span, 3)


def med(vals, key, default=None):
    xs = [v.get(key) for v in vals if isinstance(v.get(key), (int, float))]
    return round(statistics.median(xs), 4) if xs else default


def mean(vals, key, default=None):
    xs = [v.get(key) for v in vals if isinstance(v.get(key), (int, float))]
    return round(statistics.fmean(xs), 4) if xs else default


def first_pass_rate(vals):
    if not vals:
        return None
    hits = sum(1 for v in vals if v.get("first_pass"))
    return round(100.0 * hits / len(vals), 1)


def canon_consulted(run, task, events):
    """True se la run ha davvero letto il canone: tool MCP o evidenze nel testo."""
    evidence = task.get("canon_evidence") or []
    tools = {str(t) for t in (run.get("observed_tools") or [])}
    for ev in events or []:
        if ev.get("tool"):
            tools.add(str(ev["tool"]))
        if ev.get("server"):
            tools.add(str(ev["server"]))
    if any(any(e in t for e in evidence) for t in tools):
        return True
    return None  # non osservabile dalla sola run: lascia al giudizio umano


def build_report(cfg, runs, purpose_idx, tasks_by_id):
    thresholds = cfg["thresholds"]
    base = cfg["defaults"]["model"]
    # le history è append-only e le re-run sostituiscono le precedenti:
    # per ogni (task, arm) conta solo l'ultima riga
    latest: dict = {}
    for r in runs:
        latest[(r.get("task_id"), r.get("arm"))] = r
    runs = list(latest.values())
    by_task = {}
    for r in runs:
        by_task.setdefault(r.get("task_id"), {})[r.get("arm")] = r

    rows = []
    for tid in sorted(by_task):
        arms_here = by_task[tid]
        row = {
            "task_id": tid,
            "tier": (tasks_by_id.get(tid) or {}).get("tier"),
            "arms": {},
        }
        for arm, r in arms_here.items():
            ev = purpose_idx.get((tid, arm), [])
            ms = mcp_stats(ev)
            ins, outs, crd, cwr = (
                r.get("input"),
                r.get("output"),
                r.get("cache_read"),
                r.get("cache_write"),
            )
            toks = (
                None
                if all(v is None for v in (ins, outs, crd, cwr))
                else (ins or 0) + (outs or 0) + (crd or 0) + (cwr or 0)
            )
            row["arms"][arm] = {
                "status": r.get("status"),
                "wall_s": r.get("wall_s"),
                "cost_total": r.get("cost_total"),
                "cost_plan": r.get("cost_plan"),
                "tokens": toks,
                "first_pass": r.get("first_pass"),
                "verify_passed": r.get("verify_passed"),
                "tool_calls": r.get("tool_calls"),
                "retries": r.get("retries"),
                "compactions": r.get("compactions"),
                "aborted": r.get("aborted"),
                "mcp_calls": ms["calls"] or r.get("tool_calls_mcp"),
                "mcp_errors": ms["errors"],
                "mcp_lat_p95_ms": ms["lat_p95_ms"],
                "gap_share": gap_share(ev),
                "canon": canon_consulted(r, tasks_by_id.get(tid) or {}, ev),
                "model": r.get("model"),
                "note": r.get("note"),
            }
        # confronto contro baseline, solo se la coppia esiste
        pi_arm = next((a for a in arms_here if a != cfg.get("baseline", "zed")), None)
        if pi_arm:
            b = arms_here.get("zed", {})
            p = arms_here[pi_arm]

            def lane(d):  # confronto a pari lane: plan normalizzato se presente
                v = d.get("cost_plan")
                return v if v is not None else d.get("cost_total")

            bc, pc = lane(b), lane(p)
            cost_delta = (
                round(100.0 * (pc - bc) / bc, 1)
                if isinstance(bc, (int, float)) and bc and isinstance(pc, (int, float))
                else None
            )
            row["compare"] = {
                "arm": pi_arm,
                "cost_delta_pct": cost_delta,
                "first_pass_pi": p["first_pass"],
                "first_pass_base": b.get("first_pass"),
            }
        rows.append(row)

    # aggregati di braccio
    agg = {}
    for arm in sorted({r.get("arm") for r in runs}):
        vals = [r for r in runs if r.get("arm") == arm]
        vp = [v for v in vals if isinstance(v.get("verify_passed"), bool)]
        agg[arm] = {
            "n": len(vals),
            "wall_s_median": med(vals, "wall_s"),
            "cost_median": med(vals, "cost_total"),
            "tokens_median": med(vals, "tokens"),
            "first_pass_pct": first_pass_rate(vals),
            "verify_pct": round(
                100.0 * sum(1 for v in vp if v["verify_passed"]) / len(vp), 1
            )
            if vp
            else None,
            "retries_total": sum(v.get("retries") or 0 for v in vals),
            "container_runs": sum(1 for v in vals if v.get("container")),
            "aborted": sum(1 for v in vals if v.get("aborted")),
            "timeouts": sum(1 for v in vals if v.get("status") == "timeout"),
        }

    # guardie di canone: nessuna chiamata diretta ai backend vietati
    bad = set(cfg.get("forbidden_servers") or [])
    viol = []
    for (vtid, varm), evs in purpose_idx.items():
        for ev in evs:
            if ev.get("direction") == "out" and ev.get("server") in bad:
                viol.append(
                    {
                        "run": f"{vtid}:{varm}",
                        "server": ev["server"],
                        "tool": ev.get("tool"),
                    }
                )

    # verdetti
    checks = []
    pi_arms = [a for a in agg if a != "zed"]
    for a in pi_arms:

        def _lane(d):
            v = d.get("cost_plan")
            return v if v is not None else d.get("cost_total")

        pair = [
            (r["task_id"], _lane(r["arms"].get("zed", {})), _lane(r["arms"][a]))
            for r in rows
            if a in r["arms"] and "zed" in r["arms"]
        ]
        pair = [
            (t, b, p)
            for t, b, p in pair
            if isinstance(b, (int, float)) and isinstance(p, (int, float))
        ]
        if pair:
            savings = [100.0 * (b - p) / b for t, b, p in pair if b]
            avg = round(statistics.fmean(savings), 1)
            checks.append(
                {
                    "criterion": "cost_reduction",
                    "arm": a,
                    "value_pct": avg,
                    "threshold_pct": thresholds["cost_reduction_pct"],
                    "verdict": "GREEN"
                    if avg >= thresholds["cost_reduction_pct"]
                    else "RED",
                    "n": len(pair),
                }
            )
        fpr = agg[a]["first_pass_pct"]
        if fpr is not None and agg.get("zed", {}).get("first_pass_pct") is not None:
            delta = round(fpr - agg["zed"]["first_pass_pct"], 1)
            checks.append(
                {
                    "criterion": "first_pass_vs_base",
                    "arm": a,
                    "value_pct": delta,
                    "threshold_pct": -thresholds["pass_rate_tolerance_pp"],
                    "verdict": "GREEN"
                    if delta >= -thresholds["pass_rate_tolerance_pp"]
                    else "RED",
                }
            )
    degraded_runs = sum(
        1
        for r in rows
        for a, d in r["arms"].items()
        if a != "zed" and (d.get("mcp_errors") or 0) > 0
    )
    considered = sum(1 for r in rows for a in r["arms"] if a != "zed")
    if considered:
        share = round(100.0 * degraded_runs / considered, 1)
        checks.append(
            {
                "criterion": "mcp_degraded_share",
                "value_pct": share,
                "threshold_pct": thresholds["mcp_degraded_share_pct"],
                "verdict": "GREEN"
                if share <= thresholds["mcp_degraded_share_pct"]
                else "RED",
            }
        )
    if bad and runs:
        checks.append(
            {
                "criterion": "forbidden_backend_calls",
                "value": len(viol),
                "threshold": thresholds["forbidden_backend_hits_max"],
                "verdict": "GREEN"
                if len(viol) <= thresholds["forbidden_backend_hits_max"]
                else "RED",
            }
        )
    canon_rows = [r for r in rows if (r.get("tier") == "canon")]
    if canon_rows:
        obs = [
            d.get("canon")
            for r in canon_rows
            for a, d in r["arms"].items()
            if a != "zed"
        ]
        obs = [o for o in obs if o is not None]
        if obs:
            pct = round(100.0 * sum(1 for o in obs if o) / len(obs), 1)
            checks.append(
                {
                    "criterion": "canon_consulted",
                    "value_pct": pct,
                    "threshold_pct": thresholds["canon_evidence_min_pct"],
                    "verdict": "GREEN"
                    if pct >= thresholds["canon_evidence_min_pct"]
                    else "AMBER",
                    "n": len(obs),
                }
            )
        else:
            checks.append(
                {
                    "criterion": "canon_consulted",
                    "verdict": "AMBER",
                    "note": "nessuna evidenza meccanica: giudicare dai deliverable",
                }
            )
    red = [c for c in checks if c.get("verdict") == "RED"]
    return {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "model_default": base,
        "thresholds": thresholds,
        "arms": agg,
        "rows": rows,
        "checks": checks,
        "violations": viol,
        "verdict": "RED" if red else ("GREEN" if checks else "NO-DATA"),
    }


def text_table(rep):
    out = [
        "# Pi-Pilot — report",
        "",
        f"verdetto: **{rep['verdict']}**  ({len(rep['rows'])} task)",
        "",
    ]
    out.append("## bracci")
    out.append(
        "| braccio | n | wall_s med | cost med | prima passate % | retry | abort | timeout | container |"
    )
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for arm, a in rep["arms"].items():
        out.append(
            f"| {arm} | {a['n']} | {a['wall_s_median']} | {a['cost_median']} | "
            f"{a['first_pass_pct']} | {a['retries_total']} | {a['aborted']} | "
            f"{a['timeouts']} | {a['container_runs']}/{a['n']} |"
        )
    out += [
        "",
        "## task",
        "",
        "| task | tier | braccio | wall_s | cost | tok | 1ª | verify | tool | mcp | mcp_err | gap | canone |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rep["rows"]:
        for arm, d in r["arms"].items():
            out.append(
                "| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                    r["task_id"],
                    r["tier"],
                    arm,
                    d["wall_s"],
                    d["cost_total"],
                    d["tokens"],
                    "Sì" if d["first_pass"] else "No",
                    "Sì" if d["verify_passed"] else "No",
                    d["tool_calls"],
                    d["mcp_calls"],
                    d["mcp_errors"],
                    d["gap_share"],
                    {True: "letto", False: "no", None: "?"}[d["canon"]],
                )
            )
        c = r.get("compare")
        if c:
            out.append(
                f"| ↳ | | {c['arm']} vs zed | Δcosto (pi−zed)/zed {c['cost_delta_pct']}% "
                f"| 1ª {c['first_pass_pi']} vs {c['first_pass_base']} |"
            )
    out += ["", "## criteri (§9)", ""]
    for c in rep["checks"]:
        val = c.get("value_pct", c.get("value", "-"))
        thr = c.get("threshold_pct", c.get("threshold", ""))
        out.append(
            f"- **{c['criterion']}** [{c['verdict']}] {c.get('arm', '')} = {val}"
            + (f" (soglia {thr})" if thr != "" else "")
            + (f" su n={c['n']}" if c.get("n") else "")
            + (f" — {c['note']}" if c.get("note") else "")
        )
    if rep["violations"]:
        out += ["", "## violazioni di canone", ""]
        for v in rep["violations"]:
            out.append(
                f"- {v.get('run') or v.get('purpose')}: chiamata diretta a {v['server']} ({v['tool']})"
            )
    out += [
        "",
        (
            "_Il documento fissa soglie e criteri (§8.3/§9); i numeri che non esistono ancora "
            "non vanno interpretati: la history è `benchmark/history/pi-runs.jsonl`._"
        ),
        "",
    ]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--config", default=str(DEFAULT_CFG))
    ap.add_argument("--runs", default=None, help="override path history run")
    ap.add_argument("--events", default=None, help="override path telemetria MCP")
    ap.add_argument(
        "--arms", default="", help="filtra braccia (virgole); default: da config"
    )
    ap.add_argument("--tasks", default="", help="filtra task_id (virgole)")
    ap.add_argument("--json", action="store_true", help="stdout come JSON")
    ap.add_argument(
        "--append", action="store_true", help="accoda il verdetto a verdicts_path"
    )
    args = ap.parse_args()

    cfg = load_cfg(Path(args.config))
    arms = {a.strip() for a in args.arms.split(",") if a.strip()} or set(cfg["arms"])
    tasks = {t.strip() for t in args.tasks.split(",") if t.strip()}
    tasks_by_id = {}
    tp = REPO / cfg["tasks_path"]
    if tp.is_file():
        for line in tp.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                t = json.loads(line)
                tasks_by_id[t["task_id"]] = t
    runs_path = Path(args.runs) if args.runs else REPO / cfg["runs_path"]
    runs = load_runs(runs_path, arms, tasks or None)
    purpose_idx, total = load_events(
        REPO / cfg["events_path"] if not args.events else Path(args.events),
        cfg["purpose_prefix"],
        arms,
    )
    rep = build_report(cfg, runs, purpose_idx, tasks_by_id)
    rep["sources"] = {
        "runs": str(runs_path),
        "runs_n": len(runs),
        "events": str(cfg["events_path"]),
        "events_total": total,
        "events_pilot": sum(len(v) for v in purpose_idx.values()),
    }

    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(text_table(rep))
    if args.append:
        out = REPO / cfg["verdicts_path"]
        out.parent.mkdir(parents=True, exist_ok=True)
        slim = {
            k: rep[k] for k in ("generated_at", "verdict", "checks", "arms", "sources")
        }
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(slim, ensure_ascii=False) + "\n")
        print(f"[ok] verdetto accodato a {out}", file=sys.stderr)
    if not runs:
        print(
            f"[warn] nessuna run in {runs_path}: usare prima `pi_run.py run` / `record`",
            file=sys.stderr,
        )
        return 0
    return 0 if rep["verdict"] != "RED" else 1


if __name__ == "__main__":
    sys.exit(main())
