"""Budget latenza per thread (latency_budget.py).

Acceptance:
- bucket: chiamate hal_system1/laya_*/vega_*/sthiti_* → s1; hal_system2/system2_* → s2;
  resto → tools; il tempo non coperto da latenze è gap
- grouping: eventi con stesso trace_id = thread reale; orfani di trace clusterizzati
  per caller, un buco > gap separa i cluster
- neutralità: un thread service-dominated è classificato s1/s2 (non gap); un thread
  a chiamata veloce e radi è classificato gap — il dominante emerge dai dati
- robustezza: righe JSON rotte ignorate; errori con status != ok contati
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import latency_budget as lb

T0 = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)


def ev(
    offset_s,
    server,
    tool,
    caller="zed",
    trace=None,
    latency_ms=50,
    status="ok",
    base=T0,
):
    return {
        "ts": (base + timedelta(seconds=offset_s)).isoformat(),
        "server": server,
        "tool": tool,
        "caller": caller,
        "trace_id": trace,
        "latency_ms": latency_ms,
        "direction": "out",
        "status": status,
    }


class TestBuckets(unittest.TestCase):
    def test_mapping_server_e_prefissi(self):
        self.assertEqual(
            lb.bucket_for({"server": "hal_system1", "tool": "laya_choice"}), "s1"
        )
        self.assertEqual(
            lb.bucket_for({"server": "hal_system1", "tool": "sthiti_ask"}), "s1"
        )
        self.assertEqual(
            lb.bucket_for({"server": "hal_vegaml", "tool": "vega_decide"}), "s1"
        )
        self.assertEqual(
            lb.bucket_for({"server": "hal_system2", "tool": "system2_chat"}), "s2"
        )
        self.assertEqual(
            lb.bucket_for({"server": "hal_seo", "tool": "meta_check"}), "tools"
        )
        self.assertEqual(
            lb.bucket_for({"server": "hal_gateway", "tool": "skill_read"}), "tools"
        )


class TestThreadStats(unittest.TestCase):
    def test_thread_s1_servizio_non_classificato_gap(self):
        # chiamate s1 pesanti e ravvicinate: la latenza copre tutto lo span → s1 domina
        evs = [
            ev(0.2 * i, "hal_system1", "laya_routing", trace="T1", latency_ms=900)
            for i in range(4)
        ]
        st = lb.thread_stats("trace", "T1", evs)
        self.assertEqual(st["dominant"], "s1")
        self.assertAlmostEqual(st["t_s1"], 3.6, places=2)
        self.assertEqual(st["t_gap"], 0.0)

    def test_thread_gap_dominato_chiamate_radi(self):
        # due chiamate veloci a 2 minuti di distanza: il tempo è tutto nel buco
        evs = [
            ev(0, "hal_system1", "laya_noul", trace="T2", latency_ms=10),
            ev(120, "hal_system2", "system2_chat", trace="T2", latency_ms=20),
        ]
        st = lb.thread_stats("trace", "T2", evs)
        self.assertEqual(st["dominant"], "gap")
        self.assertGreater(st["gap_share"], 0.9)

    def test_errori_contati(self):
        evs = [
            ev(0, "hal_system1", "laya_noul", trace="T4", status="timeout"),
            ev(5, "hal_system1", "laya_noul", trace="T4", status="ok"),
        ]
        st = lb.thread_stats("trace", "T4", evs)
        self.assertEqual(st["errors"], 1)


class TestGrouping(unittest.TestCase):
    def test_trace_reale_vs_cluster_proxy(self):
        real = [
            ev(0, "hal_system1", "laya_noul", trace="TR", latency_ms=10),
            ev(10, "hal_system1", "laya_noul", trace="TR", latency_ms=10),
        ]
        orphan = ev(5, "hal_mcp_tools", "test_run", caller="zed", trace=None)
        threads, covered = lb.build_threads(real + [orphan], gap_s=600)
        self.assertEqual(covered, 2)
        kinds = {(t["kind"], t["key"]) for t in threads}
        self.assertIn(("trace", "TR"), kinds)
        self.assertIn(("cluster", "zed"), kinds)

    def test_buco_separa_cluster_del_medesimo_caller(self):
        evs = [
            ev(0, "hal_mcp_tools", "test_run", caller="zed"),
            ev(60, "hal_mcp_tools", "scrape", caller="zed"),
            ev(5000, "hal_mcp_tools", "test_run", caller="zed"),
        ]
        threads, _ = lb.build_threads(evs, gap_s=600)
        clusters = [t for t in threads if t["kind"] == "cluster"]
        self.assertEqual(len(clusters), 2)


class TestSummarize(unittest.TestCase):
    def test_summarize_neutrale_e_storico(self):
        evs = [
            ev(2 * i, "hal_system2", "system2_chat", trace="T3", latency_ms=1500)
            for i in range(5)
        ]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "mcp-calls.jsonl"
            out = Path(d) / "history.jsonl"
            with p.open("w", encoding="utf-8") as fh:
                fh.write("\n".join(json.dumps(e) for e in evs) + "\nriga-rotta\n")
            loaded = lb.load_events(p, days=0)
            self.assertEqual(len(loaded), 5)  # riga rotta ignorata
            s = lb.summarize(loaded, gap_s=600, top=3)
            self.assertEqual(s["threads_trace"], 1)
            self.assertEqual(s["coverage_pct"], 100.0)
            self.assertEqual(s["dominant_hist"], {"s2": 1})
            self.assertGreater(s["share_pct"]["s2"], 90.0)
            rc = lb.main(["--path", str(p), "--days", "0", "--out", str(out), "--json"])
            self.assertEqual(rc, 0)
            self.assertEqual(
                len(out.read_text(encoding="utf-8").strip().splitlines()), 1
            )

    def test_finestra_filtra_eventi_vecchi(self):
        now = datetime.now(timezone.utc)
        old = ev(
            0, "hal_system1", "laya_noul", trace="OLD", base=now - timedelta(days=10)
        )
        fresh = ev(0, "hal_system1", "laya_noul", trace="NEW", base=now)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "mcp-calls.jsonl"
            p.write_text(
                "\n".join(json.dumps(e) for e in (old, fresh)), encoding="utf-8"
            )
            # la finestra a 7 giorni deve tenere solo l'evento recente
            self.assertEqual(lb.load_events(p, days=7), [fresh])


if __name__ == "__main__":
    unittest.main()
