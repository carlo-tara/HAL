"""Tool MCP del gateway per l'ecosistema: mcp_catalog, mcp_call, mcp_report.

Acceptance:
- tools/list espone i sei tool del canone
- mcp_call: purpose obbligatorio, server/tool confinati al registro,
  proxy_deny rispettato senza toccare la rete
- policy di esposizione: proxy attivo su loopback, spento su host pubblico
  se non c'è MCP_PROXY_ENABLED=1
- telemetria entrante: ogni tools/call produce una riga direction=in con
  caller/purpose dagli header del richiedente
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import mcp_hal_gateway as g
import mcp_registry


def _call(name: str, arguments: dict, meta: dict | None = None) -> dict:
    reply = g.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        },
        meta=meta,
    )
    assert reply is not None
    return reply


def _text(reply: dict) -> str:
    return reply["result"]["content"][0]["text"]


class McpGatewayProxyTestCase(unittest.TestCase):
    def setUp(self) -> None:
        fd, self.log_path = tempfile.mkstemp(suffix=".jsonl")
        os.close(fd)
        os.unlink(self.log_path)
        patcher = mock.patch.object(mcp_registry, "TELEMETRY_PATH", Path(self.log_path))
        patcher.start()
        self.addCleanup(patcher.stop)
        env = mock.patch.dict(
            os.environ, {"MCP_HOST": "127.0.0.1", "MCP_PROXY_ENABLED": ""}
        )
        env.start()
        self.addCleanup(env.stop)

    def test_tools_list_completo(self) -> None:
        names = [t["name"] for t in g.TOOLS]
        self.assertEqual(
            names,
            [
                "skills_list",
                "skill_read",
                "hal_status",
                "mcp_catalog",
                "mcp_call",
                "mcp_report",
            ],
        )
        reply = _call("__nope__", {})
        # tool sconosciuto → errore JSON-RPC, nessun record
        self.assertEqual(reply["error"]["code"], -32602)
        self.assertEqual(len(mcp_registry.read_events()), 0)

    def test_mcp_catalog_via_handle(self) -> None:
        reply = _call("mcp_catalog", {})
        self.assertFalse(reply["result"]["isError"])
        cat = json.loads(_text(reply))
        self.assertGreaterEqual(len(cat["services"]), 8)
        self.assertTrue(all(s["when_to_use"] for s in cat["services"]))
        # senza check_health nessuna sonda (veloce), la chiave live è assente
        self.assertTrue(all("live" not in s for s in cat["services"]))

    def test_mcp_call_requires_purpose(self) -> None:
        reply = _call("mcp_call", {"server": "hal_system1", "tool": "laya_choice"})
        self.assertTrue(reply["result"]["isError"])
        self.assertIn("purpose", _text(reply))

    def test_mcp_call_deny_senza_rete(self) -> None:
        reply = _call(
            "mcp_call", {"server": "hal_mcp_tools", "tool": "test_run", "purpose": "x"}
        )
        self.assertTrue(reply["result"]["isError"])
        self.assertIn("escluso dal proxy", _text(reply))
        evs = mcp_registry.read_events()
        # blocked (out, dal registro) + error (in, dal gateway): nulla in rete
        self.assertEqual([e["status"] for e in evs], ["blocked", "error"])
        self.assertEqual({e["direction"] for e in evs}, {"out", "in"})

    def test_mcp_call_undeclared_server(self) -> None:
        reply = _call("mcp_call", {"server": "hal_luna", "tool": "x", "purpose": "p"})
        self.assertTrue(reply["result"]["isError"])
        self.assertIn("sconosciuto", _text(reply))

    def test_proxy_spento_su_host_pubblico(self) -> None:
        with mock.patch.dict(os.environ, {"MCP_HOST": "0.0.0.0"}):
            self.assertFalse(g._proxy_enabled())
            reply = _call(
                "mcp_call",
                {"server": "hal_system1", "tool": "laya_choice", "purpose": "p"},
            )
            self.assertIn("MCP_PROXY_ENABLED", _text(reply))
        with mock.patch.dict(
            os.environ, {"MCP_HOST": "0.0.0.0", "MCP_PROXY_ENABLED": "1"}
        ):
            self.assertTrue(g._proxy_enabled())
        with mock.patch.dict(
            os.environ, {"MCP_HOST": "127.0.0.1", "MCP_PROXY_ENABLED": "0"}
        ):
            self.assertFalse(g._proxy_enabled())

    def test_telemetria_entrante(self) -> None:
        reply = _call(
            "hal_status",
            {},
            meta={"caller": "zed:progetto-x", "purpose": "verifica canone"},
        )
        self.assertFalse(reply["result"]["isError"])
        ev = mcp_registry.read_events()[-1]
        self.assertEqual(
            (ev["server"], ev["direction"], ev["tool"], ev["status"]),
            ("hal_gateway", "in", "hal_status", "ok"),
        )
        self.assertEqual(ev["caller"], "zed:progetto-x")
        self.assertEqual(ev["purpose"], "verifica canone")
        self.assertIsInstance(ev["latency_ms"], float)

    def test_mcp_report_via_handle(self) -> None:
        _call("skills_list", {}, meta={"caller": "c1", "purpose": ""})
        reply = _call("mcp_report", {"last": 50})
        rep = json.loads(_text(reply))
        self.assertEqual(rep["status"], "OK")
        # il report si autocomputa prima di registrarsi: vede solo gli eventi precedenti
        self.assertGreaterEqual(rep["events"], 1)
        self.assertTrue(rep["by_tool"].get("hal_gateway:skills_list"))
        # purpose non dichiarato in entrata → marcato n/d, non vuoto
        self.assertIn("n/d", rep["by_purpose"])

    def test_inbound_non_altera_protocollo(self) -> None:
        # initialize non è telemetrato (solo tools/call)
        reply = g.handle_message(
            {"jsonrpc": "2.0", "id": 7, "method": "initialize", "params": {}}
        )
        assert reply is not None
        self.assertEqual(reply["result"]["serverInfo"]["name"], "hal_gateway")
        self.assertEqual(len(mcp_registry.read_events()), 0)


if __name__ == "__main__":
    unittest.main()
