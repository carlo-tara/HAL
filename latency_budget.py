#!/usr/bin/env python3
"""latency_budget.py — budget di latenza per thread: dove finisce il tempo di una richiesta.

Motivazione: `mcp-report` risponde a «quanto è lento un servizio»; non risponde a
«perché un thread è lento». Un thread può essere lento con latenze di servizio
bassissime: il tempo si distribuisce tra molte chiamate e soprattutto nei BUCHI tra
una chiamata e l'altra (thinking del modello + tool locali non loggati dal gateway:
grep/sed/read). Questo script scompone il wall-clock di ogni thread in 4 bucket:

    s1     chiamate alla famiglia System 1 (facade hal_system1: laya_*/vega_*/sthiti_*)
    s2     chiamate a hal_system2 (system2_*)
    tools  altri MCP di lavoro (hal_seo, hal_mcp_tools, hal_translate, gateway stesso...)
    gap    tempo tra eventi consecutivi dello stesso thread: thinking + tool locali

Neutrale per costruzione: il report riporta la distribuzione OSSERVATA dei bucket e
la copertura della telemetria; non assume che sia `gap` (o qualunque altro bucket) a
dominare. Serve a falsificare le ipotesi di chi ottimizza, non a confermarle.

Raggruppamento thread:
  1. reale — per `trace_id`, se il chiamante propaga lo stesso id per tutta la
     sessione (`--trace-id` CLI o env `HAL_MCP_TRACE_ID`);
  2. proxy — per `caller`, clusterizzando gli eventi orfani di trace con buco di
     inattività ≤ `--gap-min` minuti.
La copertura (% eventi dentro trace reali multi-evento) è sempre dichiarata: sotto
copertura alta i numeri restano una proxy e il report lo dice.

Uso (da qualsiasi cwd):
    python3 /var/www/hal_gateway/latency_budget.py [--days 7] [--top 12]
    python3 /var/www/hal_gateway/latency_budget.py --json --out logs/latency-budget.jsonl
Stdlib only. `--out` accoda un record macchina (uno per esecuzione) per lo storico.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_LOG = HERE / "events" / "mcp-calls.jsonl"

S1_SERVERS = {"hal_system1", "hal_laya", "hal_vegaml", "hal_sthiti"}
S1_TOOL_PREFIXES = ("laya_", "vega_", "sthiti_")
S2_SERVERS = {"hal_system2"}
S2_TOOL_PREFIXES = ("system2_",)

BUCKETS = ("s1", "s2", "tools")


def bucket_for(ev: dict) -> str:
    server = str(ev.get("server") or "")
    tool = str(ev.get("tool") or "")
    if server in S1_SERVERS or tool.startswith(S1_TOOL_PREFIXES):
        return "s1"
    if server in S2_SERVERS or tool.startswith(S2_TOOL_PREFIXES):
        return "s2"
    return "tools"


def _ts(ev: dict) -> float:
    raw = str(ev.get("ts") or "")
    try:
        return datetime.fromisoformat(raw).timestamp()
    except ValueError:
        return 0.0


def load_events(path: Path, days: int) -> list[dict]:
    """Legge il JSONL, ignora righe rotte, filtra alla finestra (days=0 → tutto)."""
    out: list[dict] = []
    if not path.exists():
        return out
    floor = None
    if days > 0:
        floor = (datetime.now(timezone.utc) - timedelta(days=days)).timestamp()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict) or not ev.get("ts"):
            continue
        if floor is not None and _ts(ev) < floor:
            continue
        out.append(ev)
    out.sort(key=_ts)
    return out


def build_threads(events: list[dict], gap_s: float) -> tuple[list[dict], int]:
    """Trace reali (≥2 eventi con stesso trace_id) + cluster-proxy per caller.

    Ritorna (thread, n_eventi_in_trace_reale).
    """
    by_trace: dict[str, list[dict]] = defaultdict(list)
    orphans: list[dict] = []
    for ev in events:
        tid = str(ev.get("trace_id") or "")
        if tid:
            by_trace[tid].append(ev)
        else:
            orphans.append(ev)

    threads: list[dict] = []
    covered = 0
    for tid, evs in by_trace.items():
        if len(evs) >= 2:
            covered += len(evs)
            threads.append({"kind": "trace", "key": tid, "events": evs})
        else:
            orphans.extend(evs)

    by_caller: dict[str, list[dict]] = defaultdict(list)
    for ev in orphans:
        by_caller[str(ev.get("caller") or "?")].append(ev)
    for caller, evs in by_caller.items():
        evs = sorted(evs, key=_ts)
        cur = [evs[0]]
        for ev in evs[1:]:
            if _ts(ev) - _ts(cur[-1]) <= gap_s:
                cur.append(ev)
            else:
                threads.append({"kind": "cluster", "key": caller, "events": cur})
                cur = [ev]
        threads.append({"kind": "cluster", "key": caller, "events": cur})
    return threads, covered


def thread_stats(kind: str, key: str, evs: list[dict]) -> dict:
    evs = sorted(evs, key=_ts)
    span = max(0.0, _ts(evs[-1]) - _ts(evs[0]))
    lat = {b: 0.0 for b in BUCKETS}
    errors = 0
    callers = set()
    for ev in evs:
        lm = ev.get("latency_ms")
        if isinstance(lm, (int, float)) and str(ev.get("direction", "out")) == "out":
            lat[bucket_for(ev)] += float(lm) / 1000.0
        if str(ev.get("status") or "") not in ("ok", "2xx", ""):
            errors += 1
        callers.add(str(ev.get("caller") or "?"))
    tool_time = sum(lat.values())
    gap = max(0.0, span - tool_time)
    shares = {
        **{b: (lat[b] / span if span > 0 else 0.0) for b in BUCKETS},
        "gap": (gap / span if span > 0 else 0.0),
    }
    dominant = max(shares, key=shares.get) if span > 0 else "n/a"
    return {
        "kind": kind,
        "key": key,
        "caller": ",".join(sorted(callers)),
        "n": len(evs),
        "span_s": round(span, 2),
        "t_s1": round(lat["s1"], 2),
        "t_s2": round(lat["s2"], 2),
        "t_tools": round(lat["tools"], 2),
        "t_gap": round(gap, 2),
        "gap_share": round(shares["gap"], 3),
        "errors": errors,
        "dominant": dominant,
    }


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, math.ceil(q * len(ordered)) - 1)
    return ordered[idx]


def summarize(events: list[dict], gap_s: float, top: int) -> dict:
    threads_raw, covered = build_threads(events, gap_s)
    threads = [thread_stats(t["kind"], t["key"], t["events"]) for t in threads_raw]
    real = [t for t in threads if t["kind"] == "trace" and t["span_s"] > 0]
    proxy = [t for t in threads if t["kind"] == "cluster" and t["span_s"] > 0]
    pool = real or []  # gli aggregati «reali» usano SOLO le trace vere

    tot_span = sum(t["span_s"] for t in pool)
    share = {
        b: (sum(t[f"t_{b}"] for t in pool) / tot_span if tot_span else 0.0)
        for b in (*BUCKETS,)
    }
    share["gap"] = sum(t["t_gap"] for t in pool) / tot_span if tot_span else 0.0

    dominant_hist: dict[str, int] = defaultdict(int)
    for t in pool:
        dominant_hist[t["dominant"]] += 1

    spans = [t["span_s"] for t in pool]
    return {
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "events": len(events),
        "coverage_pct": round(100.0 * covered / len(events), 1) if events else 0.0,
        "threads_trace": len(real),
        "threads_cluster": len(proxy),
        "share_pct": {
            b: round(100.0 * share[b], 1) for b in ("s1", "s2", "tools", "gap")
        },
        "dominant_hist": dict(dominant_hist),
        "span_p50_s": round(percentile(spans, 0.50), 1),
        "span_p95_s": round(percentile(spans, 0.95), 1),
        "calls_p50": percentile([float(t["n"]) for t in pool], 0.50),
        "calls_p95": percentile([float(t["n"]) for t in pool], 0.95),
        "errors": sum(t["errors"] for t in threads),
        "top": sorted(pool, key=lambda t: -t["span_s"])[:top],
        "top_cluster": sorted(proxy, key=lambda t: -t["span_s"])[:3],
    }


def print_report(s: dict, days: int, path: Path) -> None:
    print(f"Budget latenza per thread — finestra {days or 'totale'} giorni")
    print(f"log: {path}")
    print(
        f"eventi: {s['events']} · copertura trace reali: {s['coverage_pct']}% "
        f"(thread reali {s['threads_trace']}, cluster-proxy {s['threads_cluster']})"
    )
    if s["threads_trace"] == 0:
        print(
            "⚠ nessuna trace reale multi-evento: sotto i numeri sono PROXY per caller. "
            "Propaga un trace_id per sessione (--trace-id o HAL_MCP_TRACE_ID)."
        )
    else:
        sp = s["share_pct"]
        print(
            "condivisione wall-clock osservata (thread reali): "
            f"s1 {sp['s1']}% · s2 {sp['s2']}% · tools {sp['tools']}% · gap {sp['gap']}%"
        )
        print(f"dominanti per thread: {s['dominant_hist']}")
        print(
            f"span thread: p50 {s['span_p50_s']}s p95 {s['span_p95_s']}s · "
            f"chiamate/thread p50 {s['calls_p50']:.0f} p95 {s['calls_p95']:.0f} · "
            f"errori {s['errors']}"
        )
    if s["top"]:
        print(
            f"\n{'kind':8} {'caller/key':30} {'n':>3} {'span':>7} "
            f"{'s1':>6} {'s2':>6} {'tools':>6} {'gap':>7} {'dom':>5}"
        )
        for t in s["top"]:
            print(
                f"{t['kind']:8} {t['caller'][:30] or t['key'][:30]:30} {t['n']:3} "
                f"{t['span_s']:7.1f} {t['t_s1']:6.2f} {t['t_s2']:6.2f} "
                f"{t['t_tools']:6.2f} {t['t_gap']:7.1f} {t['dominant']:>5}"
            )
    if s["top_cluster"]:
        print(
            "(cluster-proxy, solo indicativo: "
            + ", ".join(
                f"{t['caller'][:20]} {t['span_s']:.0f}s/{t['n']}ch"
                for t in s["top_cluster"]
            )
            + ")"
        )
    print(
        "\nLettura: 'gap' = tempo tra chiamate della stessa sessione (thinking + tool "
        "locali non loggati). Nessuna bucket è data per scontata: decidi dove "
        "ottimizzare sul dominante osservato, a copertura dichiarata."
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Budget di latenza per thread (S1/S2/tools/gap)."
    )
    ap.add_argument("--path", default=str(DEFAULT_LOG), help="JSONL di telemetria MCP")
    ap.add_argument("--days", type=int, default=7, help="finestra giorni (0 = tutte)")
    ap.add_argument(
        "--gap-min",
        type=float,
        default=30.0,
        help="buco d'inattività per clusterizzare gli orfani di trace (minuti)",
    )
    ap.add_argument("--top", type=int, default=12, help="thread mostrati")
    ap.add_argument(
        "--json", action="store_true", help="solo record macchina su stdout"
    )
    ap.add_argument(
        "--out",
        default=None,
        help="accoda il record macchina a questo JSONL (storico cron)",
    )
    args = ap.parse_args(argv)

    path = Path(args.path)
    events = load_events(path, args.days)
    if not events:
        print(f"nessun evento in {path} (finestra {args.days} giorni)")
        return 1
    s = summarize(events, gap_s=args.gap_min * 60.0, top=args.top)

    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        record = {k: v for k, v in s.items() if k not in ("top", "top_cluster")}
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    if args.json:
        print(json.dumps(s, ensure_ascii=False))
    else:
        print_report(s, args.days, path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
