"""Telemetria e client del registro MCP (mcp_registry.py).

Acceptance:
- discovery: catalog espone ogni servizio con when_to_use ed endpoint locale
- chiamata: purpose obbligatorio, registro come confine (server/tool/deny),
  header auth/caller/purpose in uscita, esiti ok/error/down/blocked
- telemetria: ogni chiamata produce una riga JSONL con i campi canonici e
  report() aggrega per server, tool, scopo e latenza
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar, Self
from unittest import mock

_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import mcp_registry


class _StubHandler(BaseHTTPRequestHandler):
    """Uno stub: modalità risposta dal prefisso path (endpoint_for aggiunge /mcp)."""

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        msg = json.loads(self.rfile.read(n))
        parts = [p for p in self.path.split("/") if p]
        mode = parts[0] if parts and parts[0] != "mcp" else "ok"
        StubServer.last_headers = {k.lower(): v for k, v in self.headers.items()}
        StubServer.last_request = msg
        if mode == "toolerror":
            result = {"content": [{"type": "text", "text": "boom"}], "isError": True}
        elif mode == "jsonrpc":
            self._reply(
                200,
                {
                    "jsonrpc": "2.0",
                    "id": msg["id"],
                    "error": {"code": -32602, "message": "unknown tool"},
                },
            )
            return
        elif mode == "http401":
            self._reply(401, {"error": "unauthorized"})
            return
        else:
            result = {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps({"selected": "a", "margin": 0.42}),
                    }
                ],
                "isError": False,
            }
        self._reply(200, {"jsonrpc": "2.0", "id": msg["id"], "result": result})

    def do_GET(self):
        if self.path == "/health":
            self._reply(200, {"status": "ok", "server": "stub"})
        else:
            self._reply(404, {"error": "no"})

    def _reply(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        pass


class StubServer:
    last_headers: ClassVar[dict] = {}
    last_request: ClassVar[dict] = {}

    def __enter__(self) -> Self:
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), _StubHandler)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()


class McpRegistryTestCase(unittest.TestCase):
    def setUp(self) -> None:
        fd, self.log_path = tempfile.mkstemp(suffix=".jsonl")
        os.close(fd)
        os.unlink(self.log_path)  # il modulo crea il file alla prima record()
        self._patch = mock.patch.object(
            mcp_registry, "TELEMETRY_PATH", Path(self.log_path)
        )
        self._patch.start()
        self.addCleanup(self._patch.stop)
        self.stub = None

    def _use_stub(self, mode: str = "ok") -> StubServer:
        self.stub = StubServer().__enter__()
        self.addCleanup(self.stub.__exit__, None, None, None)
        base = f"http://127.0.0.1:{self.stub.port}"
        if mode != "ok":
            base += f"/{mode}"
        patcher = mock.patch.dict(
            os.environ, {"HAL_MCP_URL_hal_system1": base, "HAL_MCP_TOKEN": "tok-test"}
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        return self.stub

    # ------------------------------------------------------------ discovery
    def test_catalog_completezza(self) -> None:
        cat = mcp_registry.catalog()
        self.assertEqual(cat["status"], "OK")
        ids = {s["id"] for s in cat["services"]}
        self.assertLessEqual(
            {
                "hal_gateway",
                "hal_system1",
                "hal_system2",
                "hal_mcp_tools",
                "hal_mcp_docs",
                "hal_translate",
                "hal_tts",
                "hal_seo",
            },
            ids,
        )
        for svc in cat["services"]:
            self.assertTrue(svc["when_to_use"], f"{svc['id']}: when_to_use mancante")
            self.assertTrue(svc["purpose"], f"{svc['id']}: purpose mancante")
            self.assertTrue(svc["tools"], f"{svc['id']}: tools mancanti")
        gateway = next(s for s in cat["services"] if s["id"] == "hal_gateway")
        for tool in ("mcp_catalog", "mcp_call", "mcp_report"):
            self.assertIn(tool, gateway["tools"])

    def test_endpoint_norm_e_override(self) -> None:
        svc = mcp_registry.get_service("hal_system1")
        self.assertEqual(mcp_registry.endpoint_for(svc), "http://127.0.0.1:8092/mcp")
        with mock.patch.dict(
            os.environ, {"HAL_MCP_URL_HAL_SYSTEM1": "http://laya.local:9000"}
        ):
            self.assertEqual(
                mcp_registry.endpoint_for(svc), "http://laya.local:9000/mcp"
            )
        # nome con trattino (stile Zed) = stessa cosa
        self.assertEqual(mcp_registry.get_service("hal-system1")["id"], "hal_system1")

    def test_token_priority(self) -> None:
        svc = mcp_registry.get_service("hal_translate")
        with mock.patch.dict(
            os.environ, {"HAL_MCP_TOKEN": "uno", "MCP_API_KEY": "due"}, clear=True
        ):
            self.assertEqual(mcp_registry.token_for(svc), "uno")
        with mock.patch.dict(os.environ, {"MCP_API_KEY": "due"}, clear=True):
            self.assertEqual(mcp_registry.token_for(svc), "due")
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(mcp_registry.token_for(svc), "sk-local")

    # ------------------------------------------------------------ guardie
    def test_purpose_obbligatorio(self) -> None:
        with self.assertRaises(ValueError):
            mcp_registry.call("hal_system1", "laya_choice", {}, purpose="  ")
        self.assertFalse(
            Path(self.log_path).exists(), "rifiuto senza rete né record spurio"
        )

    def test_server_sconosciuto(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            mcp_registry.call("hal_luna", "dany", {}, purpose="test")
        self.assertIn("Disponibili", str(ctx.exception))

    def test_proxy_deny_e_undeclared(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError) as ctx:
                mcp_registry.call("hal_mcp_tools", "test_run", {}, purpose="trigger")
            self.assertIn("escluso dal proxy", str(ctx.exception))
            with self.assertRaises(ValueError) as ctx:
                mcp_registry.call("hal_seo", "not_in_registry", {}, purpose="trigger")
            self.assertIn("non dichiarato", str(ctx.exception))
        evs = mcp_registry.read_events()
        self.assertEqual([e["status"] for e in evs], ["blocked", "blocked"])

    # ------------------------------------------------------------ chiamata
    def test_call_ok_telemetria_completa(self) -> None:
        self._use_stub("ok")
        res = mcp_registry.call(
            "hal_system1",
            "laya_choice",
            {"prompt": "x"},
            purpose="scelta gate",
            caller="unit-test",
        )
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["payload"], {"selected": "a", "margin": 0.42})
        self.assertEqual(StubServer.last_request["method"], "tools/call")
        self.assertEqual(
            StubServer.last_headers.get("authorization"), "Bearer tok-test"
        )
        self.assertEqual(StubServer.last_headers.get("x-hal-caller"), "unit-test")
        self.assertEqual(StubServer.last_headers.get("x-hal-purpose"), "scelta gate")
        ev = mcp_registry.read_events()[-1]
        for field in (
            "ts",
            "server",
            "direction",
            "tool",
            "status",
            "purpose",
            "caller",
            "latency_ms",
            "req_bytes",
            "resp_bytes",
        ):
            self.assertIn(field, ev)
        self.assertEqual(
            (ev["server"], ev["direction"], ev["tool"], ev["status"]),
            ("hal_system1", "out", "laya_choice", "ok"),
        )

    def test_call_esiti_degradati(self) -> None:
        self._use_stub("toolerror")
        res = mcp_registry.call("hal_system1", "laya_choice", {}, purpose="p")
        self.assertEqual(res["status"], "error")
        self.assertIn("boom", res["error"])

        self._use_stub("jsonrpc")
        res = mcp_registry.call("hal_system1", "laya_choice", {}, purpose="p")
        self.assertEqual(res["status"], "error")
        self.assertIn("unknown tool", res["error"])

        self._use_stub("http401")
        res = mcp_registry.call("hal_system1", "laya_choice", {}, purpose="p")
        self.assertEqual(res["status"], "auth")

        with mock.patch.dict(
            os.environ, {"HAL_MCP_URL_hal_system1": "http://127.0.0.1:9"}
        ):
            res = mcp_registry.call("hal_system1", "laya_choice", {}, purpose="p")
        self.assertEqual(res["status"], "down")
        statuses = [e["status"] for e in mcp_registry.read_events()]
        self.assertEqual(statuses, ["error", "error", "auth", "down"])

    def test_report_aggregati(self) -> None:
        rows = [
            {
                "server": "hal_system1",
                "tool": "laya_routing",
                "status": "ok",
                "purpose": "triage",
                "caller": "zed",
                "latency_ms": 10,
            },
            {
                "server": "hal_system1",
                "tool": "laya_routing",
                "status": "error",
                "purpose": "triage",
                "caller": "zed",
                "latency_ms": 90,
            },
            {
                "server": "hal_gateway",
                "direction": "in",
                "tool": "mcp_call",
                "status": "ok",
                "purpose": "n/d",
                "caller": "script",
                "latency_ms": 50,
            },
        ]
        for r in rows:
            mcp_registry.record(r)
        rep = mcp_registry.report()
        self.assertEqual(rep["events"], 3)
        self.assertEqual(rep["by_server"]["hal_system1"], 2)
        self.assertEqual(rep["by_tool"]["hal_system1:laya_routing"], 2)
        self.assertEqual(rep["errors"], {"hal_system1:laya_routing": 1})
        self.assertEqual(rep["by_purpose"]["triage"], 2)
        self.assertEqual(rep["latency_ms_p50"]["hal_system1:laya_routing"], 10.0)
        self.assertEqual(rep["latency_ms_p95"]["hal_system1:laya_routing"], 90.0)
        self.assertIsNotNone(rep["window"])

    def test_report_finestra_last(self) -> None:
        for i in range(5):
            mcp_registry.record(
                {
                    "server": "hal_seo",
                    "tool": "meta_check",
                    "status": "ok",
                    "purpose": f"p{i}",
                    "caller": "c",
                    "latency_ms": i,
                }
            )
        rep = mcp_registry.report(last=2)
        self.assertEqual(rep["events"], 2)
        self.assertEqual(list(rep["by_purpose"]), ["p3", "p4"])

    def test_health_probe(self) -> None:
        self._use_stub("ok")
        res = mcp_registry.health("hal_system1")
        self.assertTrue(res["live"])
        self.assertEqual(res["health"]["status"], "ok")
        # la sonda non è una chiamata MCP: nessuna riga di telemetria
        self.assertEqual(len(mcp_registry.read_events()), 0)


if __name__ == "__main__":
    unittest.main()
