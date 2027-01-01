"""Telemetria e client del registro MCP (mcp_registry.py).

Acceptance:
- discovery: catalog espone ogni servizio con when_to_use ed endpoint locale
- chiamata: purpose obbligatorio, registro come confine (server/tool/deny),
  header auth/caller/purpose in uscita, esiti ok/error/down/blocked
- telemetria: ogni chiamata produce una riga JSONL con i campi canonici e
  report() aggrega per server, tool, scopo e latenza
- tracing causale: id X-HAL-Trace-* in uscita, pass-through nella riga JSONL
  e aggregazione by_trace/no_trace nel report
"""

from __future__ import annotations

import datetime
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, ClassVar, Self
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
        stub = getattr(self.server, "stub", None)
        if stub is not None:
            stub.requests += 1
        if mode.startswith("flaky-"):
            # HT-090: i primi N tentativi rispondono 503 (transiente di trasporto)
            k = int(mode.split("flaky-", 1)[1])
            if stub is not None and stub.requests <= k:
                self._reply(503, {"error": "transient"})
                return
            mode = "ok"
        if msg.get("method") == "tools/list":
            names = (
                mode.split("toolslist-")[-1].split(",")
                if mode.startswith("toolslist-")
                else []
            )
            self._reply(
                200,
                {
                    "jsonrpc": "2.0",
                    "id": msg.get("id"),
                    "result": {"tools": [{"name": n} for n in names if n]},
                },
            )
            return
        if mode == "toolerror":
            result = {"content": [{"type": "text", "text": "boom"}], "isError": True}
        elif mode == "jsonrpc":
            self._reply(
                200,
                {
                    "jsonrpc": "2.0",
                    "id": msg.get("id"),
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
        self._reply(200, {"jsonrpc": "2.0", "id": msg.get("id"), "result": result})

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


class _StubHTTPServer(ThreadingHTTPServer):
    """ThreadingHTTPServer con maniglia verso lo StubServer per gli handler."""

    stub: StubServer


class StubServer:
    last_headers: ClassVar[dict] = {}
    last_request: ClassVar[dict] = {}

    def __enter__(self) -> Self:
        self.requests = 0  # conteggio do_POST (HT-090: prova dei tentativi)
        self.httpd = _StubHTTPServer(("127.0.0.1", 0), _StubHandler)
        self.httpd.stub = self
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
        """Base da registry: hal_system1 = bridge MCP di control plane su :9090
        (migrazione c6f2fe3; 8092 e` la porta dev di hal_laya e laya-cpu).
        Normalizzazione forma E dell'override HAL_MCP_URL_* verso /mcp."""
        svc = mcp_registry.get_service("hal_system1")
        self.assertEqual(mcp_registry.endpoint_for(svc), "http://127.0.0.1:9090/mcp")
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
                mcp_registry.call("hal_vegaml", "vega_decide", {}, purpose="trigger")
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

    def test_report_sezione_vega(self) -> None:
        # HT-075 — "_vega_": contatore/latenze delle chiamate vega_* uscite dal
        # gateway; tool normali non entrano nella sezione.
        rows = [
            {
                "ts": "2026-12-18T10:00:00+01:00",
                "caller": "c1",
                "server": "hal_system1",
                "tool": "vega_decide",
                "purpose": "scala",
                "status": "ok",
                "latency_ms": 200,
            },
            {
                "ts": "2026-12-18T10:00:01+01:00",
                "caller": "c1",
                "server": "hal_system1",
                "tool": "vega_decide",
                "purpose": "scala",
                "status": "error",
                "latency_ms": 3000,
            },
            {
                "ts": "2026-12-18T10:00:02+01:00",
                "caller": "c1",
                "server": "hal_system1",
                "tool": "laya_choice",
                "purpose": "scelta",
                "status": "ok",
                "latency_ms": 50,
            },
        ]
        with open(self.log_path, "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(row) + "\n" for row in rows)
        v = mcp_registry.report()["_vega_"]
        self.assertEqual(v["calls"], 2)
        self.assertEqual(v["errors"], 1)
        self.assertEqual(v["by_tool"], {"hal_system1:vega_decide": 2})
        self.assertEqual(v["p50_ms"], 200.0)
        self.assertEqual(v["p95_ms"], 3000.0)
        self.assertNotIn("nullo", v)

    def test_report_sezione_vega_nulla(self) -> None:
        rows = [
            {
                "ts": "2026-12-18T10:00:00+01:00",
                "caller": "c1",
                "server": "hal_translate",
                "tool": "translate",
                "purpose": "traduco",
                "status": "ok",
                "latency_ms": 5,
            }
        ]
        with open(self.log_path, "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(row) + "\n" for row in rows)
        v = mcp_registry.report()["_vega_"]
        self.assertEqual(v["calls"], 0)
        self.assertIn("nullo", v)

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

    def test_record_trace_pass_through(self) -> None:
        mcp_registry.record(
            {
                "server": "hal_system1",
                "tool": "laya_health",
                "status": "ok",
                "purpose": "tracing",
                "caller": "zed",
                "trace_id": "a" * 16,
                "span_id": "b" * 8,
                "parent_span_id": "c" * 8,
            }
        )
        row = mcp_registry.read_events()[-1]
        self.assertEqual(row["trace_id"], "a" * 16)
        self.assertEqual(row["span_id"], "b" * 8)
        self.assertEqual(row["parent_span_id"], "c" * 8)
        # senza trace: i campi sono assenti, mai inventati
        mcp_registry.record(
            {
                "server": "hal_system1",
                "tool": "laya_health",
                "status": "ok",
                "purpose": "n/d",
                "caller": "zed",
            }
        )
        row = mcp_registry.read_events()[-1]
        for key in mcp_registry.TRACE_KEYS:
            self.assertNotIn(key, row)

    def test_normalize_trace(self) -> None:
        fresh = mcp_registry._normalize_trace(None)
        self.assertEqual(len(fresh["trace_id"]), 16)
        self.assertEqual(len(fresh["span_id"]), 8)
        self.assertNotIn("parent_span_id", fresh)
        # dict con id già risolti: invariato (idempotente), due volte di fila
        given = {"trace_id": "t" * 16, "span_id": "s" * 8}
        self.assertEqual(mcp_registry._normalize_trace(given), given)
        self.assertEqual(mcp_registry._normalize_trace(given), given)
        # stringa esadecimale: interpretata come trace_id
        from_str = mcp_registry._normalize_trace("deadbeefcafe0000")
        self.assertEqual(from_str["trace_id"], "deadbeefcafe0000")
        self.assertEqual(len(from_str["span_id"]), 8)
        # parent_span_id passa through, span_id mancante viene generato
        with_parent = mcp_registry._normalize_trace(
            {"trace_id": "e" * 16, "parent_span_id": "p" * 8}
        )
        self.assertEqual(with_parent["trace_id"], "e" * 16)
        self.assertEqual(with_parent["parent_span_id"], "p" * 8)
        self.assertEqual(len(with_parent["span_id"]), 8)

    def test_report_by_trace(self) -> None:
        trace = "fee1" * 4
        for tid in (trace, trace, None):
            mcp_registry.record(
                {
                    "server": "hal_system1",
                    "tool": "laya_health",
                    "status": "ok",
                    "purpose": "tracing",
                    "caller": "zed",
                    "trace_id": tid,
                }
            )
        rep = mcp_registry.report()
        self.assertEqual(rep["by_trace"][trace], 2)
        self.assertEqual(rep["no_trace"], 1)
        self.assertEqual(list(rep["by_trace"]), [trace])

    def test_call_trace_headers_and_row(self) -> None:
        self._use_stub("ok")
        res = mcp_registry.call(
            "hal_system1",
            "laya_choice",
            {"prompt": "x"},
            purpose="tracing uscente",
            caller="unit-test",
            trace={"trace_id": "f" * 16, "parent_span_id": "d" * 8},
        )
        self.assertEqual(res["status"], "ok")
        self.assertEqual(StubServer.last_headers.get("x-hal-trace-id"), "f" * 16)
        self.assertEqual(len(StubServer.last_headers["x-hal-span-id"]), 8)
        self.assertEqual(StubServer.last_headers.get("x-hal-parent-span-id"), "d" * 8)
        self.assertEqual(res["trace"]["trace_id"], "f" * 16)
        ev = mcp_registry.read_events()[-1]
        self.assertEqual(ev["trace_id"], "f" * 16)
        self.assertEqual(ev["parent_span_id"], "d" * 8)

    def test_call_senza_trace_genera_id(self) -> None:
        self._use_stub("ok")
        res = mcp_registry.call(
            "hal_system1", "laya_choice", {}, purpose="tracing implicito"
        )
        self.assertEqual(len(res["trace"]["trace_id"]), 16)
        self.assertEqual(len(res["trace"]["span_id"]), 8)
        # ogni chiamata uscente è rintracciabile: header e riga coerenti
        self.assertEqual(
            StubServer.last_headers.get("x-hal-trace-id"), res["trace"]["trace_id"]
        )
        self.assertEqual(len(StubServer.last_headers["x-hal-span-id"]), 8)
        self.assertNotIn("x-hal-parent-span-id", StubServer.last_headers)
        ev = mcp_registry.read_events()[-1]
        self.assertEqual(ev["trace_id"], res["trace"]["trace_id"])

    def test_health_probe(self) -> None:
        self._use_stub("ok")
        res = mcp_registry.health("hal_system1")
        self.assertTrue(res["live"])
        self.assertEqual(res["health"]["status"], "ok")
        # la sonda non è una chiamata MCP: nessuna riga di telemetria
        self.assertEqual(len(mcp_registry.read_events()), 0)



class TestHandshake(McpRegistryTestCase):
    """Handshake opt-in del proxy: i server che impongono initialize rispondono
    -32000 al tools/call single-shot (incidente hal_seo 2026-12-20)."""

    def test_default_un_solo_post(self) -> None:
        stub = self._use_stub("ok")
        res = mcp_registry.call(
            "hal_system1", "laya_choice", {"prompt": "x"},
            purpose="z39:handshake", caller="unit-test",
        )
        self.assertEqual(res["status"], "ok")
        self.assertEqual(stub.requests, 1)

    def test_opt_in_initialize_prima_del_call(self) -> None:
        stub = self._use_stub("ok")
        res = mcp_registry.call(
            "hal_system1", "laya_choice", {"prompt": "x"},
            purpose="z39:handshake", caller="unit-test", handshake=True,
        )
        self.assertEqual(res["status"], "ok")
        self.assertEqual(stub.requests, 3)  # initialize, notifica, tools/call
        self.assertEqual(StubServer.last_request["method"], "tools/call")

    def test_handshake_rotto_non_cambia_esito(self) -> None:
        stub = self._use_stub("jsonrpc")  # errore su ogni metodo
        res = mcp_registry.call(
            "hal_system1", "laya_choice", {"prompt": "x"},
            purpose="z39:handshake", caller="unit-test", handshake=True,
        )
        self.assertEqual(res["status"], "error")
        self.assertIn("unknown tool", str(res["error"]))
        self.assertEqual(stub.requests, 3)

    def test_handshake_con_auth_mancante_esito_auth(self) -> None:
        stub = self._use_stub("http401")
        res = mcp_registry.call(
            "hal_system1", "laya_choice", {"prompt": "x"},
            purpose="z39:handshake", caller="unit-test", handshake=True,
        )
        self.assertEqual(res["status"], "auth")
        self.assertEqual(stub.requests, 3)

    def test_handshake_una_sola_riga_di_telemetria(self) -> None:
        self._use_stub("ok")
        mcp_registry.call(
            "hal_system1", "laya_choice", {"prompt": "x"},
            purpose="z39:riga", caller="unit-test", handshake=True,
        )
        rows = mcp_registry.read_events()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "ok")

    def test_proxy_check_lascia_passare_il_protocollo(self) -> None:
        svc = mcp_registry.get_service("hal_system1")
        for method in ("initialize", "notifications/initialized", "ping"):
            ok, _ = mcp_registry.proxy_check(svc, method)
            self.assertTrue(ok, method)
        ok, _ = mcp_registry.proxy_check(svc, "laya_choice")
        self.assertTrue(ok)
        ok, _ = mcp_registry.proxy_check(svc, "tool-fantasma")
        self.assertFalse(ok)


class TestRetry(McpRegistryTestCase):
    """HT-090 — retry di solo trasporto, opt-in per chiamate dichiarate
    idempotenti (pattern Exception Handling: analisi cap. 14 → PDF Ch. 12).

    Contratto della graduatoria `docs/37`: `retry=N` esplicito (il default
    resta un solo tentativo, il proxy è invariato), clampa a 2, mai su 4xx
    o su risposta strutturata, backoff esponenziale con jitter dentro il cap,
    su esaurimento errore esplicito con suggerimento `laya_health` (ABSTAIN).
    """

    def _env_retry(self, extra: dict | None = None):
        # ambiente deterministico: via i settaggi ambientali, dentro i cap
        env = dict(os.environ)
        for key in ("HAL_MCP_RETRIES", "HAL_MCP_BACKOFF_BASE",
                    "HAL_MCP_BACKOFF_CAP"):
            env.pop(key, None)
        env.update(extra or {})
        return mock.patch.dict(os.environ, env, clear=True)

    def _call_retry(self, mode: str, retry, url_down: bool = False, **env):
        """Chiamata con stub `mode` e sleep catturato; ritorna (res, sleeps, stub)."""
        stub = self._use_stub(mode)
        if url_down:
            # stessa mecccnica dell'override HAL_MCP_URL_* usata da _use_stub,
            # ma su porta scartata: connessione rifiutata (URLError)
            env.setdefault("HAL_MCP_URL_hal_system1", "http://127.0.0.1:9")
        sleeps: list[float] = []
        sleeper = mock.patch.object(mcp_registry.time, "sleep", sleeps.append)
        sleeper.start()
        self.addCleanup(sleeper.stop)
        kwargs: dict[str, Any] = {"purpose": "test"}
        if retry is not None:
            kwargs["retry"] = retry
        with self._env_retry(env):
            res = mcp_registry.call("hal_system1", "laya_choice", {}, **kwargs)
        return res, sleeps, stub

    def test_retry_opt_in_verde_dopo_5xx(self) -> None:
        """503 transitoria: con `retry=2` la seconda chiamata va a buon fine."""
        res, sleeps, stub = self._call_retry(
            "flaky-1", 2, HAL_MCP_BACKOFF_BASE="0.01"
        )
        self.assertEqual(res["status"], "ok", res.get("error"))
        self.assertEqual(stub.requests, 2)
        self.assertEqual(res["retries"], 1)
        self.assertEqual(len(sleeps), 1)

    def test_default_nessun_retry(self) -> None:
        """Senza opt-in (e senza env) resta un solo tentativo: proxy invariato."""
        res, sleeps, stub = self._call_retry("flaky-99", None)
        self.assertEqual(res["status"], "error")
        self.assertEqual(stub.requests, 1)
        self.assertEqual(res.get("retries"), 0)
        self.assertEqual(len(sleeps), 0)

    def test_env_retries_abilita(self) -> None:
        """HAL_MCP_RETRIES è l'interruttore globale per i chiamanti non espliciti."""
        res, _sleeps, stub = self._call_retry(
            "flaky-1", None, HAL_MCP_RETRIES="1", HAL_MCP_BACKOFF_BASE="0.01"
        )
        self.assertEqual(res["status"], "ok", res.get("error"))
        self.assertEqual(stub.requests, 2)

    def test_4xx_non_ritentato(self) -> None:
        """401 non è transitorio: mai ritentare (esito auth, 1 richiesta)."""
        res, sleeps, stub = self._call_retry("http401", 2)
        self.assertEqual(res["status"], "auth")
        self.assertEqual(stub.requests, 1)
        self.assertEqual(len(sleeps), 0)

    def test_errore_strutturato_non_ritentato(self) -> None:
        """Risposta valida con `error` JSON-RPC: il server ha risposto, non retrya."""
        res, _sleeps, stub = self._call_retry("jsonrpc", 2)
        self.assertEqual(res["status"], "error")
        self.assertEqual(stub.requests, 1)
        self.assertEqual(res.get("retries"), 0)

    def test_esaurimento_ABSTAIN_con_laya_health(self) -> None:
        """Dopo i retry: errore esplicito + cap dichiarato + laya_health (ABSTAIN)."""
        res, _sleeps, stub = self._call_retry(
            "flaky-99", 2, HAL_MCP_BACKOFF_BASE="0.25", HAL_MCP_BACKOFF_CAP="2.0"
        )
        self.assertEqual(res["status"], "error")
        self.assertEqual(stub.requests, 3)  # 1 tentativo + 2 retry
        self.assertEqual(res["retries"], 2)
        msg = res["error"]
        for needle in ("retry esauriti", "ABSTAIN", "laya_health"):
            self.assertIn(needle, msg)

    def test_backoff_esp_jitter_cap(self) -> None:
        """Sleep crescente (esponenziale) e confinata in [0, min(cap, base·2^k)]."""
        _res, sleeps, _stub = self._call_retry(
            "flaky-99", 2, HAL_MCP_BACKOFF_BASE="0.25", HAL_MCP_BACKOFF_CAP="2.0"
        )
        self.assertEqual(len(sleeps), 2)
        self.assertGreaterEqual(sleeps[0], 0.0)
        self.assertLessEqual(sleeps[0], 0.25 + 1e-9)
        self.assertLessEqual(sleeps[1], 0.5 + 1e-9)

    def test_retry_clampato_a_massimo_2(self) -> None:
        """`retry>2` è abuso del chiamante: il clampa del canone tiene (niente raffiche)."""
        res, _sleeps, stub = self._call_retry(
            "flaky-99", 5, HAL_MCP_BACKOFF_BASE="0.01"
        )
        self.assertEqual(res["retries"], mcp_registry.MAX_RETRIES)
        self.assertEqual(stub.requests, 1 + mcp_registry.MAX_RETRIES)

    def test_connessione_rifiutata_ABSTAIN(self) -> None:
        """URLError (servizio giù) con opt-in: retry, poi down dichiarato ABSTAIN."""
        res, _sleeps, stub = self._call_retry(
            "ok", 1, url_down=True, HAL_MCP_BACKOFF_BASE="0.01"
        )
        self.assertEqual(res["status"], "down")
        self.assertEqual(stub.requests, 0)  # mai raggiunta la stub
        self.assertEqual(res["retries"], 1)
        for needle in ("retry esauriti", "ABSTAIN", "laya_health"):
            self.assertIn(needle, res["error"])

    def test_record_tiene_i_retry(self) -> None:
        """Telemetria: UNA riga per chiamata, con il conteggio dei retry."""
        _res, _sleeps, _stub = self._call_retry(
            "flaky-1", 2, HAL_MCP_BACKOFF_BASE="0.01"
        )
        evs = mcp_registry.read_events()
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0]["retries"], 1)


class TestGate(McpRegistryTestCase):
    """HT-029: `mcp_report` come gate — scope, drift registro↔tools/list,
    esiti non ok, opt-out --no-drift, CLI con exit code reale."""

    def _gate_ctx(self, mode: str, declared: list[str]):
        """Stub con modalità `mode` + registro con `declared`; ritorna lo stub."""
        reg = {
            "kind": "mcp-endpoints.hal/v1",
            "services": [
                {
                    "id": "hal_system1",
                    "label": "System 1 (stub)",
                    "tools": declared,
                    "auth": {"env": ["HAL_SYSTEM1_TOKEN"]},
                }
            ],
        }
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(reg, fh)
        self.addCleanup(os.unlink, path)
        stub = self._use_stub(mode)
        patcher = mock.patch.dict(os.environ, {"HAL_MCP_REGISTRY": path})
        patcher.start()
        self.addCleanup(patcher.stop)
        return stub

    def test_gate_verde_se_allineato(self):
        self._gate_ctx(
            "toolslist-laya_routing,laya_choice", ["laya_routing", "laya_choice"]
        )
        res = mcp_registry.gate()
        self.assertTrue(res["ok"], res["violations"])
        self.assertEqual(res["violations"], [])

    def test_gate_boccia_undeclared(self):
        # il registro sottodichiara: un tool reale non è nel registro
        self._gate_ctx("toolslist-laya_routing,rogue_tool", ["laya_routing"])
        res = mcp_registry.gate()
        self.assertFalse(res["ok"])
        blob = " ".join(res["violations"])
        self.assertIn("hal_system1", blob)
        self.assertIn("rogue_tool", blob)

    def test_gate_boccia_stale(self):
        # il registro mente: tool dichiarato che il server non espone più
        self._gate_ctx("toolslist-laya_routing", ["laya_routing", "fantasma"])
        res = mcp_registry.gate()
        self.assertFalse(res["ok"])
        self.assertIn("fantasma", " ".join(res["violations"]))

    def test_gate_boccia_esiti_non_ok(self):
        mcp_registry.record(
            {
                "server": "hal_system1",
                "tool": "laya_routing",
                "status": "error",
                "purpose": "test: guasto",
            }
        )
        res = mcp_registry.gate(check_drift=False)
        self.assertFalse(res["ok"])
        self.assertIn("non ok", " ".join(res["violations"]).lower())

    def test_gate_soglia_scopo(self):
        for _ in range(3):
            mcp_registry.record(
                {"server": "hal_system1", "tool": "x", "status": "ok", "purpose": ""}
            )
        self.assertFalse(mcp_registry.gate(check_drift=False, max_unscoped=2)["ok"])
        self.assertTrue(mcp_registry.gate(check_drift=False, max_unscoped=3)["ok"])

    def test_offline_skip_non_e_drift_e_fail_lo_e(self):
        # (c) un servizio non raggiungibile è un finding dichiarato, non drift
        reg = {
            "kind": "mcp-endpoints.hal/v1",
            "services": [
                {
                    "id": "hal_ghost",
                    "label": "Ghost",
                    "tools": ["whatever"],
                    "auth": {"env": []},
                }
            ],
        }
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(reg, fh)
        self.addCleanup(os.unlink, path)
        fd, tpath = tempfile.mkstemp(suffix=".jsonl")
        os.close(fd)
        self.addCleanup(os.unlink, tpath)
        # finestra di telemetria vuota: il gate deve giudicare solo la deriva
        patcher = mock.patch.dict(
            os.environ,
            {
                "HAL_MCP_REGISTRY": path,
                "HAL_MCP_URL_HAL_GHOST": "http://127.0.0.1:9/",
                "HAL_MCP_TELEMETRY": tpath,
            },
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        skip = mcp_registry.gate(offline="skip", timeout=1.0)
        self.assertTrue(skip["ok"], skip["violations"])
        self.assertIn("hal_ghost", skip["unchecked_offline"])
        fail = mcp_registry.gate(offline="fail", timeout=1.0)
        self.assertFalse(fail["ok"])
        self.assertTrue(
            any("hal_ghost" in v and "offline" in v for v in fail["violations"]),
            fail["violations"],
        )

    def test_no_drift_non_tocca_i_server(self):
        self._gate_ctx("toolslist-laya_routing", ["laya_routing"])
        StubServer.last_request = {}
        res = mcp_registry.gate(check_drift=False)
        self.assertTrue(res["ok"])
        self.assertNotEqual(StubServer.last_request.get("method"), "tools/list")

    def test_cli_report_gate_exit_code(self):
        """Il gate CLI esiste e restituisce exit code 1 su violazione, 0 se verde."""
        import subprocess

        fd, tpath = tempfile.mkstemp(suffix=".jsonl")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "ts": "2026-12-11T00:00:00.000+00:00",
                        "server": "hal_x",
                        "direction": "out",
                        "tool": "t",
                        "status": "error",
                        "purpose": "test",
                    }
                )
                + "\n"
            )
        self.addCleanup(os.unlink, tpath)
        env = {**os.environ, "HAL_MCP_TELEMETRY": tpath}
        bad = subprocess.run(
            [sys.executable, "mcp_registry.py", "report", "--gate", "--no-drift"],
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
            check=False,
        )
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        # verde: stesso file ma status ok con scopo dichiarato
        with open(tpath, "w", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "ts": "2026-12-11T00:00:00.000+00:00",
                        "server": "hal_x",
                        "direction": "out",
                        "tool": "t",
                        "status": "ok",
                        "purpose": "test",
                    }
                )
                + "\n"
            )
        good = subprocess.run(
            [sys.executable, "mcp_registry.py", "report", "--gate", "--no-drift"],
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
            check=False,
        )
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)


class TestPolicyAsCode(unittest.TestCase):
    """HT-091/s1 (2027-01-01): registro MCP policy-as-code.

    Chiede: ogni servizio dichiara il blocco policy (proxy_deny, read_only,
    path_guard, external_mode, redaction) e proxy_check consuma il deny anche
    a livello tool, restando retro-compatibile con proxy_deny di servizio.
    Slice 1/2: enforcement reale solo su proxy_deny; le altre dimensioni sono
    dichiarate e verranno verificate dal gate di slice 2 (check-registry).
    """

    REGISTRY = os.path.join(
        os.path.dirname(os.path.abspath(mcp_registry.__file__)),
        "docs",
        "mcp-endpoints.json",
    )

    @classmethod
    def setUpClass(cls):
        with open(cls.REGISTRY, encoding="utf-8") as fh:
            cls.data = json.load(fh)
        cls.services = cls.data["services"]

    def test_ogni_servizio_dichiara_blocco_policy(self):
        for svc in self.services:
            pol = svc.get("policy")
            self.assertIsInstance(pol, dict, svc["id"] + ": manca il blocco policy")
            for key in (
                "proxy_deny",
                "read_only",
                "path_guard",
                "external_mode",
                "redaction",
            ):
                self.assertIn(key, pol, svc["id"] + ": policy senza " + key)
            self.assertIsInstance(pol["proxy_deny"], list, svc["id"])
            for flag in ("read_only", "path_guard", "redaction"):
                self.assertIsInstance(pol[flag], bool, svc["id"] + ": " + flag)
            self.assertIn(pol["external_mode"], ("off", "n/a"), svc["id"])

    def test_migrazione_proxy_deny_lossless(self):
        # Insieme dal git baseline pre-migrazione (HEAD 70853ae): la policy
        # replica il livello di servizio senza inventare nulla.
        expected = {
            "hal_vegaml": {"vega_decide", "vega_risk", "vega_policy", "vega_health"},
            "hal_mcp_tools": {"test_run", "sync_deploy", "todo_flush", "l2_analyze"},
            "hal_sthiti": {
                "sthiti_health",
                "sthiti_bake",
                "sthiti_jobs",
                "sthiti_facts",
                "sthiti_stats",
                "sthiti_ask",
                "sthiti_forget",
            },
        }
        for svc in self.services:
            legacy = set(svc.get("proxy_deny") or [])
            pol = svc.get("policy") or {}
            declared = set(pol.get("proxy_deny") or [])
            self.assertEqual(
                declared, legacy, svc["id"] + ": policy.proxy_deny != livello servizio"
            )
            if svc["id"] in expected:
                self.assertEqual(legacy, expected[svc["id"]], svc["id"])
            else:
                self.assertEqual(legacy, set(), svc["id"] + ": deny inatteso")

    def test_proxy_check_deny_livello_tool(self):
        svc = {
            "id": "hal_fake",
            "tools": ["leggi", "scrivi"],
            "policy": {
                "proxy_deny": [],
                "read_only": False,
                "path_guard": False,
                "external_mode": "n/a",
                "redaction": False,
                "tools": {"scrivi": {"proxy_deny": True}},
            },
        }
        ok, _ = mcp_registry.proxy_check(svc, "scrivi")
        self.assertFalse(ok, "deny a livello tool in policy non consumato")
        ok2, _ = mcp_registry.proxy_check(svc, "leggi")
        self.assertTrue(ok2, "tool non negato in policy deve passare")

    def test_proxy_check_policy_servizio_e_legacy(self):
        legacy = {"id": "hal_fake", "tools": ["a"], "proxy_deny": ["a"]}
        ok, _ = mcp_registry.proxy_check(legacy, "a")
        self.assertFalse(ok, "retro-compat: proxy_deny di servizio senza blocco policy")
        pol = {"id": "hal_fake", "tools": ["a"], "policy": {"proxy_deny": ["a"]}}
        ok2, why2 = mcp_registry.proxy_check(pol, "a")
        self.assertFalse(
            ok2, "proxy_deny nel blocco policy non consumato: " + str(why2)
        )

    def test_allowlist_comportamento_invariato(self):
        for svc in self.services:
            pol = svc.get("policy") or {}
            deny = set(svc.get("proxy_deny") or []) | set(pol.get("proxy_deny") or [])
            for tool in svc.get("tools") or []:
                if tool in deny:
                    continue
                ok, why = mcp_registry.proxy_check(svc, tool)
                self.assertTrue(
                    ok, svc["id"] + "/" + tool + ": diniego inatteso " + repr(why)
                )
            ok, _ = mcp_registry.proxy_check(svc, "tool_non_dichiarato")
            self.assertFalse(
                ok, svc["id"] + ": tool fuori registro deve restare negato"
            )
        for method in mcp_registry.PROTOCOL_METHODS:
            ok, _ = mcp_registry.proxy_check({"id": "hal_fake", "tools": []}, method)
            self.assertTrue(ok, "metodo protocollo " + method + " deve passare")


class TestRegistryCheck(unittest.TestCase):
    """HT-091/s2: check-registry sostanziale (gate di integrità).

    registry_check(data) restituisce la lista delle violazioni;
    main(["check"]) esce 0 sul registro reale del canone. Canone: blocco
    policy a 5 chiavi; proxy_deny lista di stringhe su tool dichiarati;
    top-level legacy coerente con policy.proxy_deny; external_mode in
    {off,on,n/a}; flag booleani.
    """

    def mksvc(self, **over):
        svc = {
            "id": "hal_ok",
            "tools": ["alfa", "bravo"],
            "proxy_deny": ["bravo"],
            "policy": {
                "proxy_deny": ["bravo"],
                "read_only": False,
                "path_guard": False,
                "external_mode": "off",
                "redaction": False,
            },
        }
        for key, val in over.items():
            if val is None:
                svc.pop(key, None)
            elif key == "policy":
                svc["policy"] = val
            else:
                svc[key] = val
        return svc

    def mkreg(self, *svcs):
        return {"kind": "mcp-endpoints.hal/v1", "services": list(svcs)}

    def viol(self, svcs):
        return mcp_registry.registry_check(self.mkreg(*svcs))

    def test_registry_pulito_zero_violazioni(self):
        self.assertEqual(self.viol([self.mksvc(), self.mksvc(id="hal_b")]), [])

    def test_blocco_policy_mancante(self):
        v = self.viol([self.mksvc(policy=None)])
        self.assertTrue(any("hal_ok" in x and "policy" in x for x in v), v)

    def test_chiavi_policy_incomplete(self):
        pol = self.mksvc()["policy"]
        pol.pop("redaction")
        v = self.viol([self.mksvc(policy=pol)])
        self.assertTrue(any("redaction" in x for x in v), v)

    def test_deny_non_lista_di_stringhe(self):
        pol = self.mksvc()["policy"]
        pol["proxy_deny"] = "bravo"
        v = self.viol([self.mksvc(policy=pol)])
        self.assertTrue(any("proxy_deny" in x for x in v), v)

    def test_deny_tool_non_dichiarato(self):
        pol = self.mksvc()["policy"]
        pol["proxy_deny"] = ["fantasma"]
        v = self.viol([self.mksvc(proxy_deny=None, policy=pol)])
        self.assertTrue(any("fantasma" in x for x in v), v)

    def test_legacy_top_level_incoerente(self):
        v = self.viol([self.mksvc(proxy_deny=["alfa", "bravo"])])
        self.assertTrue(any("hal_ok" in x and "proxy_deny" in x for x in v), v)

    def test_external_mode_fuori_enum(self):
        pol = self.mksvc()["policy"]
        pol["external_mode"] = "forse"
        v = self.viol([self.mksvc(policy=pol)])
        self.assertTrue(any("external_mode" in x for x in v), v)

    def test_flag_non_booleano(self):
        pol = self.mksvc()["policy"]
        pol["read_only"] = "sì"
        v = self.viol([self.mksvc(policy=pol)])
        self.assertTrue(any("read_only" in x for x in v), v)

    def test_check_cli_su_registro_reale(self):
        self.assertEqual(mcp_registry.main(["check"]), 0)


class TestBypassDetection(unittest.TestCase):
    """HT-091/s3: mcp_report è il bypass — tentativi negati dalla guardia proxy
    visibili come conteggio e campione, e gate() che li boccia."""

    def _ev(self, ts, *, status="ok", server="hal_system1", tool="laya_routing",
            purpose="canone: test", caller="pytest", error=None):
        ev = {
            "ts": ts,
            "server": server,
            "direction": "out",
            "tool": tool,
            "status": status,
            "purpose": purpose,
            "caller": caller,
        }
        if error is not None:
            ev["error"] = error
        return ev

    def _seed(self, evs):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "calls.jsonl"
        path.write_text(
            "\n".join(json.dumps(e, ensure_ascii=False) for e in evs) + "\n",
            encoding="utf-8",
        )
        return path

    def _with_log(self, path):
        patch = mock.patch.object(mcp_registry, "TELEMETRY_PATH", path)
        patch.start()
        self.addCleanup(patch.stop)

    def test_report_sezione_bypass_con_sample(self):
        now = datetime.datetime.now(datetime.UTC)
        evs = [
            self._ev(now.isoformat()),
            self._ev(
                now.isoformat(),
                status="blocked",
                server="hal_sthiti",
                tool="sthiti_stats",
                error="Proxy negato: tool 'sthiti_stats' in proxy_deny (regola facade)",
            ),
            self._ev(
                (now - datetime.timedelta(hours=1)).isoformat(),
                status="blocked",
                server="hal_mcp_tools",
                tool="rogue",
                error="Proxy negato: tool non dichiarato nel registro",
            ),
            self._ev(now.isoformat(), status="down", tool="tools/list"),
        ]
        self._with_log(self._seed(evs))
        rep = mcp_registry.report()
        self.assertIn("bypass", rep, "report() deve esporre la sezione bypass")
        byp = rep["bypass"]
        self.assertEqual(byp["count"], 2, "solo gli eventi status=blocked")
        self.assertEqual(len(byp["sample"]), 2)
        sample = {
            (s["server"], s["tool"]): s for s in byp["sample"]
        }
        self.assertIn(("hal_sthiti", "sthiti_stats"), sample)
        self.assertIn(("hal_mcp_tools", "rogue"), sample)
        for s in byp["sample"]:
            self.assertIn("ts", s)
            self.assertIn("reason", s)
            self.assertTrue(s["reason"])

    def test_gate_violazione_dedicata_bypass(self):
        now = datetime.datetime.now(datetime.UTC)
        evs = [
            self._ev(now.isoformat()),
            self._ev(
                now.isoformat(),
                status="blocked",
                server="hal_vegaml",
                tool="vega_decide",
                error="Proxy negato: tool 'vega_decide' in proxy_deny (regola facade)",
            ),
        ]
        self._with_log(self._seed(evs))
        g = mcp_registry.gate(check_drift=False)
        self.assertIn("bypass", g)
        self.assertEqual(g["bypass"]["count"], 1)
        self.assertFalse(g["ok"])
        self.assertTrue(
            any("bypass" in v for v in g["violations"]),
            f"violazione bypass dedicata mancante: {g['violations']}",
        )

    def test_gate_max_bypass_tollera_fino_a_soglia(self):
        now = datetime.datetime.now(datetime.UTC)
        evs = [
            self._ev(now.isoformat()),
            self._ev(
                now.isoformat(),
                status="blocked",
                server="hal_vegaml",
                tool="vega_decide",
                error="Proxy negato",
            ),
            self._ev(
                now.isoformat(),
                status="blocked",
                server="hal_vegaml",
                tool="vega_health",
                error="Proxy negato",
            ),
        ]
        self._with_log(self._seed(evs))
        g = mcp_registry.gate(check_drift=False, max_bypass=2)
        self.assertEqual(g["bypass"]["count"], 2)
        self.assertEqual(g["bypass"]["max"], 2)
        self.assertFalse(any("bypass" in v for v in g["violations"]),
                         f"sotto soglia non deve violare il criterio bypass: {g['violations']}")

    def test_cli_flag_max_bypass_accettato(self):
        now = datetime.datetime.now(datetime.UTC)
        self._with_log(self._seed([self._ev(now.isoformat())]))
        rc = mcp_registry.main(
            ["report", "--gate", "--no-drift", "--offline", "skip", "--max-bypass", "3"]
        )
        self.assertIn(rc, (0, 1), "argparse non deve morire sul flag (--max-bypass)")

    def test_report_vuoto_bypass_zero(self):
        self._with_log(self._seed([]))
        rep = mcp_registry.report()
        self.assertEqual(rep["bypass"], {"count": 0, "sample": []})


if __name__ == "__main__":
    unittest.main()
