#!/usr/bin/env python3
"""hal_gateway MCP over HTTP (Streamable HTTP, modalità JSON) — stdlib-only.

La superficie del canone (agenti L0/L1, skill embedded, comandi) esposta come
MCP di rete per l'ecosistema deployato (Railway): chiunque può interrogare il
catalogo senza montare `agents/` in locale. Solo lettura: nessun path assoluto,
nessun `..`, solo `.md` (stessa sandbox di hal_mcp_tools/app/skills.py).

Tool:
- `skills_list`  → catalogo {name, kind, version, path, description breve};
- `skill_read`   → SKILL.md integrale (+ elenco reference) o un reference `.md`;
- `hal_status`   → stato del canone: radice, agenti primari, comandi, contratti;
- `mcp_catalog`  → registro degli MCP HAL: quale servizio chiamare quando (when_to_use,
  tool, endpoint, guardie proxy); con `check_health=true` sonda GET /health;
- `mcp_call`     → proxy verso gli altri MCP HAL via `mcp_registry.py` (purpose
  obbligatorio → telemetria; server/tool non nel registro o in `proxy_deny` → rifiuto);
- `mcp_report`   → aggregati di telemetria MCP: quando, quali server:tool, con quale scopo.

Telemetria: ogni `tools/call` entrante (inclusi i proxy uscenti, tracciati dal
registro) è appenduto in `events/mcp-calls.jsonl` (campo `direction`: in/out);
caller e scopo opzionali da header `X-HAL-Caller` / `X-HAL-Purpose`.
Il proxy è attivo solo su bind loopback, o con `MCP_PROXY_ENABLED=1` esplicito.

Auth: Bearer $MCP_API_KEY (default sk-local). Host MCP_HOST=127.0.0.1, porta 8084.
Uso: python3 mcp_hal_gateway.py
"""
from __future__ import annotations

import json
import os
import re
import secrets
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mcp_registry  # registro + telemetria (stdlib-only, stesso repo)

SERVER_NAME = "hal_gateway"
SERVER_VERSION = "1.0.3"
DEFAULT_PROTOCOL_VERSION = "2024-11-05"
SUPPORTED_PROTOCOLS = ("2024-11-05", "2025-03-26", "2025-06-18")
DEFAULT_PORT = 8084
MAX_BODY = 1 * 1024 * 1024

HAL_ROOT = Path(os.environ.get("HAL_ROOT", str(Path(__file__).resolve().parent)))

L1 = [
    "a-agentzero",
    "a-b2b",
    "a-copywriter",
    "a-design",
    "a-harness",
    "a-knowledge",
    "a-product",
    "a-seozoom",
    "a-wordpress",
]
BUNDLED = {
    "learn": "a-agentzero",
    "sync": "a-agentzero",
    "enrichment": "a-b2b",
    "personas": "a-product",
    "jtbd": "a-product",
    "gherkin": "a-product",
    "charts": "a-design",
    "illustrator": "a-design",
    "uiux": "a-design",
}
UTILITY = [
    "gdrive-sync-safe",
    "project-skills/laya",
    "project-skills/harness-agentfactory",
    "project-skills/harness-hal",
    "project-skills/hal-docs",
]
DESC_MAX = 180


# ------------------------------------------------------------------ canone
def _skill_dirs() -> dict[str, tuple[str, Path]]:
    out: dict[str, tuple[str, Path]] = {}
    agents = HAL_ROOT / "agents"
    for name in L1:
        d = agents / name
        if (d / "SKILL.md").is_file():
            out[name] = ("agent", d)
    for name, owner in BUNDLED.items():
        d = agents / owner / name
        if (d / "SKILL.md").is_file():
            out[name] = ("skill", d)
    for rel in UTILITY:
        d = agents / rel
        if (d / "SKILL.md").is_file():
            out[d.name] = ("utility", d)
    return out


def _frontmatter(text: str) -> str:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.RegexFlag.DOTALL)
    return m.group(1) if m else ""


def _fm_field(fm: str, field: str) -> str:
    m = re.search(rf"^{field}:\s*(.*)$", fm, re.RegexFlag.MULTILINE)
    if not m:
        return ""
    val = m.group(1).strip()
    if val in {">-", ">", "|", "|-"}:
        lines = fm.splitlines()
        i = next(j for j, l in enumerate(lines) if l.startswith(f"{field}:"))
        parts = []
        for cont in lines[i + 1 :]:
            if cont and not cont[0].isspace():
                break
            parts.append(cont.strip())
        return " ".join(p for p in parts if p)
    return val.strip("'\"")


def _short(desc: str) -> str:
    desc = re.sub(r"^Reason why:\s*.*?\.\s*", "", desc)
    return (desc[: DESC_MAX - 1] + "…") if len(desc) > DESC_MAX else desc


# ------------------------------------------------------------------ tool
# Conformità (read-only, deterministica) al formato Agent Skills.
# Speculo a hal_mcp_tools app/skills.py:_spec_gaps (MT-12, N68): il caller
# legge i gap senza dover scaricare e rianalizzare i frontmatter. Elenco
# vuoto = la fonte rispetta il formato (nome, descrizione presente, <= 1024,
# senza puntelli XML).
# Deroghe HT-042c registrate (canone, non silenzi): le due skill learn e sync
# portano `<>` nella description per motivi documentati e restano ammesse.
SPEC_WAIVERS: dict[str, list[str]] = {
    "learn": ["description-xml-angle-brackets"],
    "sync": ["description-xml-angle-brackets"],
}


def _spec_gaps(fm: str, dir_name: str) -> list[str]:
    gaps: list[str] = []
    if "name:" not in fm:
        gaps.append("no-name")
    elif f"name: {dir_name}" not in fm:
        gaps.append("name-mismatch")
    if "description:" not in fm:
        gaps.append("no-description")
    else:
        desc = _fm_field(fm, "description")
        if len(desc) > 1024:
            gaps.append("description-too-long")
        if "<" in desc or ">" in desc:
            gaps.append("description-xml-angle-brackets")
    waiver = SPEC_WAIVERS.get(dir_name, [])
    return [g for g in gaps if g not in waiver]


def tool_skills_list(_params: dict, _meta: dict[str, Any] | None = None) -> dict:
    dirs = _skill_dirs()
    if not dirs:
        raise ValueError(f"skills_list: nessun canone sotto {HAL_ROOT}/agents")
    skills = []
    for name, (kind, d) in sorted(dirs.items()):
        text = (d / "SKILL.md").read_text(encoding="utf-8")
        fm = _frontmatter(text)
        skills.append(
            {
                "name": name,
                "kind": kind,
                "version": _fm_field(fm, "version") or "?",
                "path": str(d.relative_to(HAL_ROOT)),
                "description": _short(_fm_field(fm, "description")),
                "spec_gaps": _spec_gaps(fm, name),
            }
        )
    return {
        "status": "OK",
        "hal_root": str(HAL_ROOT),
        "count": len(skills),
        "spec_clean": sum(1 for s in skills if not s["spec_gaps"]),
        "skills": skills,
    }


def tool_skill_read(params: dict, _meta: dict[str, Any] | None = None) -> dict:
    name = params.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", name):
        raise ValueError(f"skill_read: nome skill non valido: {name!r}")
    dirs = _skill_dirs()
    if name not in dirs:
        raise ValueError(
            f"skill_read: skill sconosciuta: {name!r} (usa skills_list per il catalogo)"
        )
    kind, d = dirs[name]
    rel = params.get("file") or "SKILL.md"
    if not isinstance(rel, str) or Path(rel).is_absolute() or ".." in Path(rel).parts:
        raise ValueError(f"skill_read: path non ammesso: {rel!r}")
    target = (d / rel).resolve()
    if not str(target).startswith(str(d.resolve()) + os.sep):
        raise ValueError(f"skill_read: fuori sandbox: {rel!r}")
    if target.suffix != ".md":
        raise ValueError(f"skill_read: consentiti solo file .md, non {rel!r}")
    if not target.is_file():
        refs = sorted(
            str(p.relative_to(d)) for p in d.rglob("*.md") if p.name != "SKILL.md"
        )
        raise ValueError(f"skill_read: {rel!r} assente per {name}. Referimenti: {refs}")
    content = target.read_text(encoding="utf-8")
    out: dict[str, Any] = {
        "status": "OK",
        "name": name,
        "kind": kind,
        "path": str(target.relative_to(HAL_ROOT)),
        "size": len(content),
        "content": content,
    }
    if rel == "SKILL.md":
        out["references"] = sorted(
            str(p.relative_to(d)) for p in d.rglob("*.md") if p.name != "SKILL.md"
        )
    return out


def tool_hal_status(_params: dict, _meta: dict[str, Any] | None = None) -> dict:
    commands_dir = HAL_ROOT / "agents" / "a-agentzero" / "commands"
    commands = (
        sorted(p.stem for p in commands_dir.glob("*.md"))
        if commands_dir.is_dir()
        else []
    )
    changelog = HAL_ROOT / "CHANGELOG.md"
    latest = ""
    if changelog.is_file():
        m = re.search(
            r"^## \[(v?[0-9][^\]]*)\]",
            changelog.read_text(encoding="utf-8"),
            re.RegexFlag.MULTILINE,
        )
        latest = m.group(1) if m else ""
    return {
        "status": "OK",
        "hal_root": str(HAL_ROOT),
        "server": {"name": SERVER_NAME, "version": SERVER_VERSION},
        "agents_primary": [
            n for n in L1 if (HAL_ROOT / "agents" / n / "SKILL.md").is_file()
        ],
        "skills_total": len(_skill_dirs()),
        "commands_l0": commands,
        "changelog_latest": latest,
        "contract_fence": bool(
            (HAL_ROOT / "AGENTS.md").is_file()
            and "hal-contract"
            in (HAL_ROOT / "AGENTS.md").read_text(encoding="utf-8")[:8000]
        ),
    }


# ------------------------------------------------------ MCP ecosistema (proxy + telemetria)
def _proxy_enabled() -> bool:
    """Il proxy verso gli altri MCP è attivo su loopback; altrove solo se esplicito.

    Su host pubblici (Railway con MCP_HOST=0.0.0.0) l'opt-in protegge da chiamata
    non autenticata di servizi altrui tramite questo server.
    """
    flag = os.environ.get("MCP_PROXY_ENABLED", "").strip()
    if flag in ("1", "true", "yes"):
        return True
    if flag in ("0", "false", "no"):
        return False
    return os.environ.get("MCP_HOST", "127.0.0.1") in ("127.0.0.1", "localhost")


def tool_mcp_catalog(params: dict, _meta: dict[str, Any] | None = None) -> dict:
    # Un solo punto: shape e probe paralleli sono in mcp_registry.catalog.
    return mcp_registry.catalog(check_health=bool(params.get("check_health")))


def tool_mcp_call(params: dict, meta: dict[str, Any] | None = None) -> dict:
    if not _proxy_enabled():
        raise ValueError(
            "mcp_call disabilitato: proxy attivo solo su bind loopback o con "
            "MCP_PROXY_ENABLED=1 (policy di esposizione, docs/mcp-http.md §7)"
        )
    server = params.get("server")
    tool = params.get("tool")
    purpose = str(params.get("purpose") or "").strip()
    if not isinstance(server, str) or not server:
        raise ValueError("mcp_call: 'server' richiesto (vedi mcp_catalog)")
    if not isinstance(tool, str) or not tool:
        raise ValueError("mcp_call: 'tool' richiesto")
    if not purpose:
        raise ValueError(
            "mcp_call: 'purpose' obbligatorio — è il «con quale scopo» della telemetria"
        )
    raw_args = params.get("arguments")
    arguments: dict[str, Any] = raw_args if isinstance(raw_args, dict) else {}
    caller = str(params.get("caller") or "mcp_hal_gateway")
    res = mcp_registry.call(
        server,
        tool,
        arguments,
        purpose=purpose,
        caller=caller,
        trace=(meta or {}).get("trace"),
    )
    if res["status"] != "ok":
        raise ValueError(
            f"mcp_call {server}:{tool} → {res['status']}: {res.get('error')}"
        )
    return res


def tool_mcp_report(params: dict, _meta: dict[str, Any] | None = None) -> dict:
    last = params.get("last")
    since = params.get("since_days")
    return mcp_registry.report(
        last=int(last) if isinstance(last, (int, float)) else None,
        since_days=float(since) if isinstance(since, (int, float)) else None,
    )


TOOLS: list[dict[str, Any]] = [
    {
        "name": "skills_list",
        "description": "Catalogo del canone HAL: agenti L1, skill embedded, utility (nome, kind, versione, path, descrizione breve).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "skill_read",
        "description": "SKILL.md integrale di una skill del canone (+ elenco reference) o un reference .md con `file`. Solo lettura, sandbox nella dir della skill.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Nome skill (da skills_list)",
                },
                "file": {
                    "type": "string",
                    "description": "Reference .md dentro la skill (default SKILL.md)",
                },
            },
            "required": ["name"],
        },
    },
    {
        "name": "hal_status",
        "description": "Stato del canone: radice, agenti primari presenti, comandi L0, ultima versione CHANGELOG.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "mcp_catalog",
        "description": "Registro degli MCP HAL (hal_system1, hal_mcp_tools, hal_mcp_docs, hal_translate, hal_tts, hal_seo, hal_system2): purpose, when_to_use, tool, endpoint, guardie proxy. Con check_health=true sonda anche GET /health.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "check_health": {
                    "type": "boolean",
                    "description": "Sonda live di ogni servizio (default false)",
                }
            },
        },
    },
    {
        "name": "mcp_call",
        "description": "Chiama un tool di un altro MCP HAL via registro (mcp_registry.py): server+tool devono essere nel registro, proxy_deny rispettato, purpose obbligatorio (telemetria in/out in events/mcp-calls.jsonl).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "server": {
                    "type": "string",
                    "description": "id servizio (da mcp_catalog)",
                },
                "tool": {
                    "type": "string",
                    "description": "nome tool dichiarato nel registro",
                },
                "arguments": {"type": "object", "description": "argomenti del tool"},
                "purpose": {
                    "type": "string",
                    "description": "scopo della chiamata (obbligatorio, telemetria)",
                },
                "caller": {
                    "type": "string",
                    "description": "identità chiamante (default mcp_hal_gateway)",
                },
            },
            "required": ["server", "tool", "purpose"],
        },
    },
    {
        "name": "mcp_report",
        "description": "Aggregati telemetria MCP: eventi per server, server:tool, purpose, caller, errori e latenze p50/p95 su finestra opzionale.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "last": {"type": "integer", "description": "ultimi N eventi"},
                "since_days": {"type": "number", "description": "finestra in giorni"},
            },
        },
    },
]

HANDLERS = {
    "skills_list": tool_skills_list,
    "skill_read": tool_skill_read,
    "hal_status": tool_hal_status,
    "mcp_catalog": tool_mcp_catalog,
    "mcp_call": tool_mcp_call,
    "mcp_report": tool_mcp_report,
}


# ------------------------------------------------------------------ JSON-RPC
def _result(msg_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def _error(msg_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def handle_message(
    msg: dict[str, Any], meta: dict[str, Any] | None = None
) -> dict[str, Any] | None:
    method = msg.get("method")
    msg_id = msg.get("id")
    if not isinstance(method, str):
        return (
            _error(msg_id, -32600, "invalid request: missing method")
            if msg_id is not None
            else None
        )
    if msg_id is None:  # notifica
        return None
    raw_params = msg.get("params")
    params: dict[str, Any] = raw_params if isinstance(raw_params, dict) else {}
    if method == "initialize":
        requested = params.get("protocolVersion")
        version = (
            requested
            if isinstance(requested, str) and requested
            else DEFAULT_PROTOCOL_VERSION
        )
        return _result(
            msg_id,
            {
                "protocolVersion": version,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        )
    if method == "ping":
        return _result(msg_id, {})
    if method == "tools/list":
        return _result(msg_id, {"tools": TOOLS})
    if method == "tools/call":
        name = str(params.get("name") or "")
        handler = HANDLERS.get(name)
        if handler is None:
            return _error(msg_id, -32602, f"unknown tool: {name!r}")
        raw_args = params.get("arguments")
        arguments: dict[str, Any] = raw_args if isinstance(raw_args, dict) else {}
        started = time.monotonic()
        try:
            payload = handler(arguments, meta)
            is_error = False
            text = json.dumps(payload, ensure_ascii=False)
        except Exception as error:  # noqa: BLE001 — confine MCP
            is_error = True
            text = f"{type(error).__name__}: {error}"
        _log_inbound(name, arguments, is_error, started, meta)
        return _result(
            msg_id, {"content": [{"type": "text", "text": text}], "isError": is_error}
        )
    return _error(msg_id, -32601, f"method not found: {method}")


def _log_inbound(
    tool: str,
    arguments: dict[str, Any],
    is_error: bool,
    started: float,
    meta: dict[str, Any] | None,
) -> None:
    """Telemetria dei tools/call entranti nel gateway (quando/quale/con quale scopo)."""
    meta = meta or {}
    purpose = str(meta.get("purpose") or arguments.get("purpose") or "")
    row = {
        "server": SERVER_NAME,
        "direction": "in",
        "tool": tool,
        "status": "error" if is_error else "ok",
        "purpose": purpose or "n/d",
        "caller": str(meta.get("caller") or "unknown"),
        "latency_ms": round((time.monotonic() - started) * 1000, 1),
    }
    trace = meta.get("trace")
    if isinstance(trace, dict):
        # Solo gli id arrivati dagli header: assenza = rintraccio non disponibile.
        for key in mcp_registry.TRACE_KEYS:
            if trace.get(key):
                row[key] = str(trace[key])[:64]
    mcp_registry.record(row)


# ------------------------------------------------------------------ HTTP
def _authorized(auth_header: str) -> bool:
    key = os.environ.get("MCP_API_KEY", "sk-local")
    provided = auth_header[7:] if auth_header.lower().startswith("bearer ") else ""
    return bool(provided) and secrets.compare_digest(provided, key)


def _json_bytes(payload: object) -> bytes:
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def _reply(self, status: int, body: bytes) -> None:
        self.send_response(status)
        origin = os.environ.get("MCP_CORS_ORIGIN", "*")
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
        self.send_header("Access-Control-Max-Age", "600")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):  # preflight CORS
        self._reply(204, b"")

    def do_GET(self):
        if self.path == "/health":
            self._reply(
                200,
                _json_bytes(
                    {
                        "status": "ok",
                        "server": SERVER_NAME,
                        "version": SERVER_VERSION,
                        "transport": "streamable-http",
                        "tools": len(TOOLS),
                        "hal_root": str(HAL_ROOT),
                    }
                ),
            )
        else:
            self._reply(405, _json_bytes({"error": "GET supporta solo /health"}))

    def do_POST(self):
        if self.path != "/mcp":
            self._reply(404, _json_bytes({"error": "endpoint: POST /mcp"}))
            return
        if not _authorized(self.headers.get("Authorization", "")):
            self._reply(
                401,
                _json_bytes(
                    {
                        "error": "unauthorized",
                        "hint": "Authorization: Bearer $MCP_API_KEY",
                    }
                ),
            )
            return
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length > MAX_BODY:
            self._reply(413, _json_bytes({"error": f"body > {MAX_BODY} byte"}))
            return
        if length <= 0:
            self._reply(400, _json_bytes({"error": "body JSON-RPC richiesto"}))
            return
        try:
            msg = json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError as error:
            self._reply(200, _json_bytes(_error(None, -32700, f"parse error: {error}")))
            return
        meta: dict[str, object] = {
            "caller": self.headers.get("X-HAL-Caller", "")
            or os.environ.get("HAL_CALLER", "unknown"),
            "purpose": self.headers.get("X-HAL-Purpose", ""),
        }
        # Tracing causale: solo gli header effettivamente presenti, mai id inventati.
        trace = {
            key: value
            for key, value in (
                ("trace_id", self.headers.get("X-HAL-Trace-Id")),
                ("span_id", self.headers.get("X-HAL-Span-Id")),
                ("parent_span_id", self.headers.get("X-HAL-Parent-Span-Id")),
            )
            if value
        }
        if trace:
            meta["trace"] = trace
        reply = handle_message(
            msg if isinstance(msg, dict) else {},
            meta=meta,
        )
        if reply is None:
            self._reply(202, b"")
            return
        self._reply(200, _json_bytes(reply))

    def log_message(self, format: str, *args: object) -> None:
        pass  # quiet default (regola harness)


def main() -> None:
    port = int(os.environ.get("PORT", os.environ.get("MCP_PORT", str(DEFAULT_PORT))))
    host = os.environ.get("MCP_HOST", "127.0.0.1")
    if host != "127.0.0.1" and os.environ.get("MCP_API_KEY", "sk-local") == "sk-local":
        print(f"AVVISO: {SERVER_NAME} su {host} con MCP_API_KEY di default", flush=True)
    print(
        f"hal_gateway MCP HTTP su http://{host}:{port}/mcp (HAL_ROOT={HAL_ROOT})",
        flush=True,
    )
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
