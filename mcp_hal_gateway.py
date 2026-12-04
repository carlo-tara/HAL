#!/usr/bin/env python3
"""hal_gateway MCP over HTTP (Streamable HTTP, modalità JSON) — stdlib-only.

La superficie del canone (agenti L0/L1, skill embedded, comandi) esposta come
MCP di rete per l'ecosistema deployato (Railway): chiunque può interrogare il
catalogo senza montare `agents/` in locale. Solo lettura: nessun path assoluto,
nessun `..`, solo `.md` (stessa sandbox di hal_mcp_tools/app/skills.py).

Tool:
- `skills_list`  → catalogo {name, kind, version, path, description breve};
- `skill_read`   → SKILL.md integrale (+ elenco reference) o un reference `.md`;
- `hal_status`   → stato del canone: radice, agenti primari, comandi, contratti.

Auth: Bearer $MCP_API_KEY (default sk-local). Host MCP_HOST=127.0.0.1, porta 8084.
Uso: python3 mcp_hal_gateway.py
"""
from __future__ import annotations

import json
import os
import re
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

SERVER_NAME = "hal_gateway"
SERVER_VERSION = "1.0.0"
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
def tool_skills_list(_params: dict) -> dict:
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
            }
        )
    return {
        "status": "OK",
        "hal_root": str(HAL_ROOT),
        "count": len(skills),
        "skills": skills,
    }


def tool_skill_read(params: dict) -> dict:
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


def tool_hal_status(_params: dict) -> dict:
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
]

HANDLERS = {
    "skills_list": tool_skills_list,
    "skill_read": tool_skill_read,
    "hal_status": tool_hal_status,
}


# ------------------------------------------------------------------ JSON-RPC
def _result(msg_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def _error(msg_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def handle_message(msg: dict[str, Any]) -> dict[str, Any] | None:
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
        try:
            payload = handler(arguments)
            is_error = False
            text = json.dumps(payload, ensure_ascii=False)
        except Exception as error:  # noqa: BLE001 — confine MCP
            is_error = True
            text = f"{type(error).__name__}: {error}"
        return _result(
            msg_id, {"content": [{"type": "text", "text": text}], "isError": is_error}
        )
    return _error(msg_id, -32601, f"method not found: {method}")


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
        reply = handle_message(msg if isinstance(msg, dict) else {})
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
