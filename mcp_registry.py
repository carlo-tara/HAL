#!/usr/bin/env python3
"""mcp_registry.py — registro unico degli MCP HAL: scoperta, chiamata, telemetria.

Motivazione: ogni progetto hal_* espone il proprio MCP (Streamable HTTP su
`POST /mcp` + entry-point stdio), ma l'agente non ha un punto unico che risponda
a «quale MCP, con quale tool, quando serve» né traccia di «quando e con quale
scopo» è stato chiamato. Questo modulo è il client-canone:

- **scoperta**: legge `docs/mcp-endpoints.json` (registro macchina-leggibile) e
  risolve endpoint, auth e tool di ogni servizio; la guida `when_to_use` per
  servizio dice QUANDO chiamarlo (decisione System 2, dati System 0);
- **chiamata**: `call(server, tool, arguments, purpose=...)` — un solo punto di
  ingresso JSON-RPC per tutti gli MCP HAL, senza duplicare bearer/port per repo;
- **telemetria**: ogni chiamata uscente (e ogni tools/call entrante registrato
  dai chiamanti) finisce append-only in `events/mcp-calls.jsonl` con ts, server,
  tool, purpose, caller, esito e latenza; `report()` aggrega.

Il `purpose` è obbligatorio sulle chiamate uscenti: è il «con quale scopo» che la
telemetria deve poter rispondere tra sei mesi, non un ornamento.

Uso CLI (da qualsiasi cwd, path assoluto del canone):
    python3 /var/www/hal_gateway/mcp_registry.py catalog [--health]
    python3 /var/www/hal_gateway/mcp_registry.py health [server ...]
    python3 /var/www/hal_gateway/mcp_registry.py call <server> <tool> ['<json>'] --purpose "<scopo>"
    python3 /var/www/hal_gateway/mcp_registry.py report [--last N] [--since-days D] [--json]
    python3 /var/www/hal_gateway/mcp_registry.py recent [--n 10]

Env:
    HAL_MCP_REGISTRY   override path del registro JSON (default docs/mcp-endpoints.json)
    HAL_MCP_TELEMETRY  override path del JSONL di telemetria (default events/mcp-calls.jsonl)
    HAL_MCP_TRACE_ID   trace_id di default per `call`: esportato a inizio sessione,
                       aggrega le chiamate uscenti per thread (vista: latency_budget.py)
    HAL_MCP_URL_<ID>   override endpoint di un servizio (ID maiuscolo, non-alnum → _;
                       accette sia 'hal_system1' sia il nome Zed 'hal-system1')
    HAL_MCP_TOKEN      bearer unico per tutti i servizi (mcp-http.md §3)
    HAL_MCP_TIMEOUT    timeout seconds della chiamata (default 30)
    HAL_MCP_RETRIES    tentativi extra di `call()` (default 0; max MAX_RETRIES)
    HAL_MCP_BACKOFF_BASE / HAL_MCP_BACKOFF_CAP  secondi del backoff con jitter
    HAL_MCP_CALLER     identità del chiamante per la telemetria (default cwd)

Zero dipendenze esterne (stdlib-only, come gli altri MCP del canone).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent
REGISTRY_PATH = Path(
    os.environ.get("HAL_MCP_REGISTRY", REPO / "docs" / "mcp-endpoints.json")
)
TELEMETRY_PATH = Path(
    os.environ.get("HAL_MCP_TELEMETRY", REPO / "events" / "mcp-calls.jsonl")
)
DEFAULT_PORT_BASE = "http://127.0.0.1"
DEFAULT_TIMEOUT = float(os.environ.get("HAL_MCP_TIMEOUT", "30"))

# HT-090 — retry di solo trasporto (pattern Exception Handling: analisi cap. 14
# → PDF Ch. 12): opt-in per chiamate dichiarate idempotenti, clampa a
# MAX_RETRIES (mai raffiche); si ritentano solo connessione fallita e
# 502/503/504, mai 4xx/auth o risposte strutturate (il server ha già risposto).
MAX_RETRIES = 2
RETRYABLE_HTTP = frozenset({502, 503, 504})
DEFAULT_BACKOFF_BASE = 0.25
DEFAULT_BACKOFF_CAP = 2.0
PURPOSE_MAX = 200
ERROR_MAX = 300
# Tracing causale: id propagati client→server via header X-HAL-Trace-* e
# pass-through nei record di telemetria (assenti = chiamata non rintracciata).
TRACE_KEYS = ("trace_id", "span_id", "parent_span_id")
TOOLS_CALL_METHOD = "tools/call"
TOOLS_LIST_METHOD = "tools/list"


# ------------------------------------------------------------------ registry
def _norm(id_or_name: str) -> str:
    """Chiave di normalizzazione: 'hal-system1' e 'hal_system1' → stessa cosa."""
    return re.sub(r"[^a-z0-9]+", "_", id_or_name.strip().lower()).strip("_")


def load_registry(path: Path | None = None) -> dict[str, Any]:
    p = path or Path(
        os.environ.get("HAL_MCP_REGISTRY", REPO / "docs" / "mcp-endpoints.json")
    )
    if not p.is_file():
        raise FileNotFoundError(
            f"registro MCP assente: {p} (checkout del canone hal_gateway o HAL_MCP_REGISTRY)"
        )
    data = json.loads(p.read_text(encoding="utf-8"))
    if data.get("kind") != "mcp-endpoints.hal/v1":
        raise ValueError(f"registro MCP: kind inatteso: {data.get('kind')!r}")
    return data


def services(reg: dict[str, Any] | None = None) -> dict[str, dict[str, Any]]:
    reg = reg or load_registry()
    return {_norm(s["id"]): s for s in reg.get("services", []) if s.get("id")}


def get_service(server_id: str, reg: dict[str, Any] | None = None) -> dict[str, Any]:
    svcs = services(reg)
    key = _norm(server_id)
    if key not in svcs:
        raise ValueError(
            f"servizio MCP sconosciuto: {server_id!r}. Disponibili: {', '.join(sorted(svcs))}"
        )
    return svcs[key]


def _mcp_path(service: dict[str, Any]) -> str:
    """Path MCP del servizio: default `/mcp`; servizi per-bank (hindsight)
    dichiarano `mcp_path` con `{bank_id}` risolto da env `HAL_MCP_BANK`."""
    path = service.get("mcp_path") or "/mcp"
    if "{bank_id}" in path:
        bank = os.environ.get("HAL_MCP_BANK", "hal").strip("/") or "hal"
        path = path.replace("{bank_id}", bank)
    return "/" + path.strip("/")


def endpoint_for(service: dict[str, Any]) -> str:
    key = _norm(service["id"]).upper()
    override = os.environ.get(f"HAL_MCP_URL_{key}") or os.environ.get(
        f"HAL_MCP_URL_{service['id']}"
    )
    path = _mcp_path(service)
    if override:
        base = override.rstrip("/")
        # override già completo di path MCP (anche per-bank) → intatto
        if re.search(r"/mcp(/.*)?$", base):
            return base
        return base + path
    port = service.get("port_local")
    if not port:
        raise ValueError(
            f"servizio {service['id']}: nessun endpoint locale (porta non mappata)"
        )
    return f"{DEFAULT_PORT_BASE}:{port}{path}"


def auth_names(service: dict[str, Any]) -> list[str]:
    """Nomi env dall'etichetta auth_env ('MCP_API_KEY (fallback: LAYA_API_KEY)')."""
    return re.findall(r"\b[A-Z][A-Z0-9_]{2,}\b", str(service.get("auth_env", "")))


def token_for(service: dict[str, Any]) -> str:
    token = os.environ.get("HAL_MCP_TOKEN")
    if token:
        return token
    for name in auth_names(service):
        val = os.environ.get(name)
        if val:
            return val
    return os.environ.get("MCP_API_KEY", "sk-local")


# Metodi di protocollo JSON-RPC/MCP-lite: non sono tool e non stanno nel
# registro; handshake e ping devono passare attraverso il proxy (bug 2026-12:
# 'initialize' risultava "non dichiarato nel registro", blocco a specchio del
# gate -32000 dei server che impongono l'handshake).
PROTOCOL_METHODS = frozenset(
    {"initialize", "notifications/initialized", "notifications/cancelled", "ping"}
)


def proxy_check(service: dict[str, Any], tool: str) -> tuple[bool, str]:
    """Guardia del proxy: prima la policy esplicita `proxy_deny`, poi la
    dichiarazione nel registro. Il deny è vincolante anche se la lista `tools`
    è driftata (2026-12-31: con check invertito, rimuovere un tool dichiarato
    neutralizzava silenziosamente la sua riga in `proxy_deny`).
    HT-091/s1 (2027-01-01): il deny è consumato anche dal blocco `policy`
    (lista di servizio + dinieghi a livello singolo tool); il campo di servizio
    `proxy_deny` resta letto, retro-compatibile.
    """
    if tool in PROTOCOL_METHODS:
        return True, "metodo di protocollo MCP-lite: non è un tool, niente guard"
    denied = set(service.get("proxy_deny") or [])
    policy = service.get("policy") or {}
    denied |= set(policy.get("proxy_deny") or [])
    for _tname, _tpol in (policy.get("tools") or {}).items():
        if isinstance(_tpol, dict) and _tpol.get("proxy_deny"):
            denied.add(_tname)
    if tool in denied:
        return False, (
            f"tool {tool!r} escluso dal proxy per {service['id']} (esecuzione/privilegi; "
            "vedi public_policy nel registro)"
        )
    declared = service.get("tools") or []
    if declared and tool not in declared:
        return False, f"tool {tool!r} non dichiarato nel registro per {service['id']}"
    return True, ""


POLICY_KEYS = ("proxy_deny", "read_only", "path_guard", "external_mode", "redaction")
EXTERNAL_MODES = ("off", "on", "n/a")


def registry_check(data: dict | None = None) -> list[str]:
    """Integrità strutturale del registro MCP: lista di violazioni (vuota = ok).

    HT-091/s2: canone del blocco policy (5 chiavi; flag bool; external_mode in
    {off,on,n/a}); proxy_deny — top-level legacy e policy — lista di stringhe
    che referenzia solo tool dichiarati nel servizio, e le due sedi devono
    essere coerenti. Non tocca i server: è il guardiano statico del file, il
    confronto con tools/list vivo resta a registry_drift()/mcp-gate.
    """
    if data is None:
        data = load_registry()
    v: list[str] = []
    services = data.get("services") or []
    if not services:
        return ["registro: nessuna voce in services"]
    for svc in services:
        sid = str(svc.get("id") or "?")
        tools = {t for t in svc.get("tools") or [] if isinstance(t, str)}
        pol = svc.get("policy")
        if not isinstance(pol, dict):
            v.append(f"{sid}: blocco policy mancante o non-dict")
            continue
        missing = [k for k in POLICY_KEYS if k not in pol]
        if missing:
            v.append(f"{sid}: policy senza chiavi: {', '.join(missing)}")
        for flag in ("read_only", "path_guard", "redaction"):
            if flag in pol and not isinstance(pol[flag], bool):
                v.append(f"{sid}: policy.{flag} non booleano")
        if "external_mode" in pol and pol["external_mode"] not in EXTERNAL_MODES:
            v.append(
                f"{sid}: policy.external_mode fuori enum {EXTERNAL_MODES}: "
                f"{pol['external_mode']!r}"
            )
        declared_top = isinstance(svc.get("proxy_deny"), list) and all(
            isinstance(x, str) for x in svc["proxy_deny"]
        )
        for label, lst in (
            ("proxy_deny (top-level)", svc.get("proxy_deny")),
            ("proxy_deny (policy.proxy_deny)", pol.get("proxy_deny")),
        ):
            if lst is None:
                continue
            if not isinstance(lst, list) or not all(isinstance(x, str) for x in lst):
                v.append(f"{sid}: {label} non lista di stringhe")
                continue
            undeclared = sorted(set(lst) - tools)
            if undeclared:
                v.append(f"{sid}: {label} riferisce tool non dichiarati: {', '.join(undeclared)}")
        if (
            declared_top
            and isinstance(pol.get("proxy_deny"), list)
            and all(isinstance(x, str) for x in pol["proxy_deny"])
            and set(svc["proxy_deny"]) != set(pol["proxy_deny"])
        ):
            v.append(f"{sid}: proxy_deny top-level != policy.proxy_deny (due sedi in disaccordo)")
    return v


def _cmd_check(_args) -> int:
    """Sottocomando `check`: exit 0 = registro integro, 1 = violazioni."""
    v = registry_check()
    if v:
        print(f"check-registry: {len(v)} violazioni")
        for line in v:
            print("  ✗", line)
        return 1
    n = len((load_registry()).get("services") or [])
    print(f"check-registry OK ({n} servizi)")
    return 0


def caller_default() -> str:
    env = os.environ.get("HAL_MCP_CALLER")
    if env:
        return env
    try:
        return Path.cwd().name or "unknown"
    except OSError:
        return "unknown"


# ------------------------------------------------------------------ telemetry
def record(event: dict[str, Any]) -> dict[str, Any]:
    """Append-only su JSONL; mai sollevare per guasti di telemetria (best effort)."""
    row: dict[str, Any] = {
        "ts": datetime.now(UTC).isoformat(timespec="milliseconds"),
        "server": str(event.get("server", "?")),
        "direction": str(event.get("direction", "out")),
        "tool": str(event.get("tool", "?")),
        "status": str(event.get("status", "?")),
        "purpose": str(event.get("purpose") or "n/d")[:PURPOSE_MAX],
        "caller": str(event.get("caller") or caller_default())[:80],
    }
    for key in ("latency_ms", "req_bytes", "resp_bytes", "retries"):
        if key in event and event[key] is not None:
            row[key] = event[key]
    for key in TRACE_KEYS:
        if event.get(key):
            row[key] = str(event[key])[:64]
    if event.get("error"):
        row["error"] = str(event["error"])[:ERROR_MAX]
    try:
        TELEMETRY_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(TELEMETRY_PATH, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass  # telemetria mai blocca il flusso operativo
    return row


def _tail_lines(path: Path, n: int, chunk: int = 8192) -> list[str]:
    """Ultime n righe non vuote lette a ritroso (seek), senza caricare il file."""
    out: list[str] = []
    with open(path, "rb") as fh:
        fh.seek(0, os.SEEK_END)
        pos = fh.tell()
        buf = b""
        while pos > 0 and len(out) < n:
            step = min(chunk, pos)
            pos -= step
            fh.seek(pos)
            buf = fh.read(step) + buf
            lines = buf.split(b"\n")
            buf = lines.pop(0) if pos > 0 else b""
            out[0:0] = [x.decode("utf-8", "replace") for x in lines if x.strip()]
        if len(out) < n and buf.strip():
            out.insert(0, buf.decode("utf-8", "replace"))
    return out[-n:]


def read_events(
    last: int | None = None, since_days: float | None = None
) -> list[dict[str, Any]]:
    """Legge il JSONL. Ordine temporale ascendente.

    Finestra efficiente: con solo `last` (il caso comune di report/recent) legge
    a ritroso dal fine-file, senza caricare l'intero JSONL; con `since_days`
    serve una scansione completa (cutoff sul timestamp, non sulla posizione).
    """
    if not TELEMETRY_PATH.is_file():
        return []
    rows: list[dict[str, Any]] = []
    if last is not None and last > 0 and since_days is None:
        raw = _tail_lines(TELEMETRY_PATH, last)
    else:
        cutoff = None
        if since_days is not None:
            cutoff = datetime.now(UTC) - timedelta(days=since_days)
        raw = []
        with open(TELEMETRY_PATH, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if cutoff is not None:
                    try:
                        ts = datetime.fromisoformat(str(ev.get("ts")))
                    except ValueError:
                        continue
                    if ts < cutoff:
                        continue
                raw.append(line)
    for line in raw:
        try:
            rows.append(json.loads(line.strip()))
        except json.JSONDecodeError:
            continue
    if last is not None and last > 0:
        rows = rows[-last:]
    return rows


def _percentile(values: list[float], q: float) -> float | None:
    """Nearest-rank: p50 di [10,90] → 10, p95 → 90 (nessuna interpolazione)."""
    if not values:
        return None
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))
    return ordered[idx]


def report(last: int | None = None, since_days: float | None = None) -> dict[str, Any]:
    """Aggregati di telemetria: quando (finestra), quali server/tool, con quale scopo."""
    rows = read_events(last=last, since_days=since_days)
    by_server: dict[str, int] = {}
    by_tool: dict[str, int] = {}
    by_purpose: dict[str, int] = {}
    by_caller: dict[str, int] = {}
    by_trace: dict[str, int] = {}
    no_trace = 0
    errors: dict[str, int] = {}
    latencies: dict[str, list[float]] = {}
    for ev in rows:
        server = str(ev.get("server", "?"))
        tool = str(ev.get("tool", "?"))
        status = str(ev.get("status", "?"))
        key = f"{server}:{tool}"
        by_server[server] = by_server.get(server, 0) + 1
        by_tool[key] = by_tool.get(key, 0) + 1
        by_purpose[str(ev.get("purpose") or "n/d")] = (
            by_purpose.get(str(ev.get("purpose") or "n/d"), 0) + 1
        )
        by_caller[str(ev.get("caller") or "?")] = (
            by_caller.get(str(ev.get("caller") or "?"), 0) + 1
        )
        trace_id = str(ev.get("trace_id") or "")
        if trace_id:
            by_trace[trace_id] = by_trace.get(trace_id, 0) + 1
        else:
            no_trace += 1
        if status not in ("ok",):
            errors[key] = errors.get(key, 0) + 1
        lat = ev.get("latency_ms")
        if isinstance(lat, (int, float)):
            latencies.setdefault(key, []).append(float(lat))
    lat_p50 = {k: _percentile(v, 0.50) for k, v in latencies.items()}
    lat_p95 = {k: _percentile(v, 0.95) for k, v in latencies.items()}
    # HT-075 — la scala System 1.5 (vega_*) ha sezione propria: contatore, errori
    # e latenze delle chiamate vega_* uscite dal gateway (il facade è l'unico
    # ingresso, i backend sono in proxy_deny). Gli hop interni della scala non
    # passano di qui: la quota route/auto vive in make telemetry-report.
    vega_keys = sorted(
        k
        for k in set(by_tool) | set(errors) | set(latencies)
        if k.split(":", 1)[0] == "hal_vegaml" or k.split(":", 1)[-1].startswith("vega_")
    )
    vega_lat = [ms for k in vega_keys for ms in latencies.get(k, [])]
    _vega: dict[str, Any] = {
        "calls": sum(by_tool.get(k, 0) for k in vega_keys),
        "errors": sum(errors.get(k, 0) for k in vega_keys),
        "p50_ms": _percentile(vega_lat, 0.50) if vega_lat else None,
        "p95_ms": _percentile(vega_lat, 0.95) if vega_lat else None,
        "by_tool": {k: by_tool[k] for k in vega_keys if k in by_tool},
    }
    if not _vega["calls"]:
        _vega["nullo"] = (
            "scala opt-in (VEGA_LADDER): nessuna chiamata vega_* nel gateway; la "
            "quota route/auto degli hop è in make telemetry-report (HT-075)"
        )
    # HT-091/s3: tentativi negati dalla guardia proxy = bypass della policy.
    bypass = [
        {
            "ts": str(ev.get("ts") or "?"),
            "server": str(ev.get("server") or "?"),
            "tool": str(ev.get("tool") or "?"),
            "caller": str(ev.get("caller") or "n/d"),
            "reason": str(ev.get("error") or "n/d")[:160],
        }
        for ev in rows
        if str(ev.get("status")) == "blocked"
    ]
    window = {"from": rows[0]["ts"], "to": rows[-1]["ts"]} if rows else None
    return {
        "status": "OK",
        "events": len(rows),
        "window": window,
        "by_server": dict(sorted(by_server.items(), key=lambda kv: -kv[1])),
        "by_tool": dict(sorted(by_tool.items(), key=lambda kv: -kv[1])),
        "by_purpose": dict(sorted(by_purpose.items(), key=lambda kv: -kv[1])),
        "by_caller": dict(sorted(by_caller.items(), key=lambda kv: -kv[1])),
        "by_trace": dict(sorted(by_trace.items(), key=lambda kv: -kv[1])),
        "no_trace": no_trace,
        "errors": dict(sorted(errors.items(), key=lambda kv: -kv[1])),
        "bypass": {"count": len(bypass), "sample": bypass[:5]},
        "latency_ms_p50": lat_p50,
        "latency_ms_p95": lat_p95,
        "_vega_": _vega,
        "log_file": str(TELEMETRY_PATH),
    }


# ------------------------------------------------------------------ calls
def _unwrap_tools_result(payload: dict[str, Any]) -> tuple[bool, Any, str]:
    """result {content:[{text}], isError} → (ok, testo/payload, errore)."""
    result = payload.get("result")
    if isinstance(result, dict):
        is_err = bool(result.get("isError"))
        content = result.get("content") or []
        texts = [
            c.get("text", "")
            for c in content
            if isinstance(c, dict) and c.get("type") == "text"
        ]
        joined = "\n".join(t for t in texts if t)
        try:
            parsed = json.loads(joined)
        except json.JSONDecodeError:
            parsed = joined
        if is_err:
            return False, parsed, str(joined)[:ERROR_MAX]
        return True, parsed, ""
    if "error" in payload:
        err = payload["error"]
        return False, None, str(err.get("message", err))[:ERROR_MAX]
    return True, result, ""


def _normalize_trace(trace: dict[str, Any] | str | None) -> dict[str, str]:
    """Idempotente: genera ciò che manca, non rigenera gli id già presenti.

    None → nuova trace (trace_id 16 hex, span_id 8 hex); dict → completa gli
    id mancanti e passa through parent_span_id se dato; stringa esadecimale →
    interpretata come trace_id. Ritorna solo le chiavi di TRACE_KEYS presenti.
    """
    if isinstance(trace, str):
        trace = {"trace_id": trace}
    out: dict[str, str] = {}
    for key in TRACE_KEYS:
        value = (trace or {}).get(key) if isinstance(trace, dict) else None
        if value:
            out[key] = str(value)[:64]
    out.setdefault("trace_id", uuid.uuid4().hex[:16])
    out.setdefault("span_id", uuid.uuid4().hex[:8])
    return out


def _hal_headers(
    purpose: str, caller: str | None = None, trace: dict[str, str] | None = None
) -> dict[str, str]:
    """Header uscenti di tracciabilità: caller/scopo + id causali (solo se presenti)."""
    headers = {
        "X-HAL-Caller": (caller or caller_default())[:80],
        "X-HAL-Purpose": purpose[:PURPOSE_MAX],
    }
    if trace:
        for header, key in (
            ("X-HAL-Trace-Id", "trace_id"),
            ("X-HAL-Span-Id", "span_id"),
            ("X-HAL-Parent-Span-Id", "parent_span_id"),
        ):
            if trace.get(key):
                headers[header] = trace[key]
    return headers


def _env_num(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, ""))
    except ValueError:
        return default


def call(
    server_id: str,
    tool: str,
    arguments: dict[str, Any] | None = None,
    *,
    purpose: str,
    caller: str | None = None,
    trace: dict[str, Any] | str | None = None,
    timeout: float | None = None,
    retry: int | None = None,
    handshake: bool = False,
) -> dict[str, Any]:
    """JSON-RPC tools/call verso un MCP HAL via il registro. Telemetria SEMPRE.

    `retry` (HT-090): tentativi extra SOLO per il chiamante che dichiara la
    chiamata idempotente; None → env `HAL_MCP_RETRIES` (default 0, un solo
    tentativo). Clampa a `MAX_RETRIES`; backoff esponenziale con full jitter.
    Si ritentano solo connessione fallita e 502/503/504, mai 4xx/auth o
    risposte strutturate. Su esaurimento: `error` dichiara ABSTAIN + laya_health.

    opt-in `handshake`: initialize + notifications/initialized best-effort prima
    di tools/call, per i server che impongono l'handshake (-32000 al single-shot).
    Non conta come tentativo e non va in telemetria: l'esito resta quello della
    chiamata.
    """
    purpose = str(purpose or "").strip()
    if not purpose:
        raise ValueError(
            "purpose obbligatorio: la telemetria MCP deve rispondere a «con quale scopo» "
            "(vedi report: python3 mcp_registry.py report)"
        )
    service = get_service(server_id)
    trace = _normalize_trace(trace)
    ok_guard, why = proxy_check(service, tool)
    if not ok_guard:
        record(
            {
                "server": service["id"],
                "direction": "out",
                "tool": tool,
                "status": "blocked",
                "purpose": purpose,
                "caller": caller,
                "error": why,
                **trace,
            }
        )
        raise ValueError(why)
    url = endpoint_for(service)
    body = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": int(time.time() * 1000) % 1_000_000,
            "method": TOOLS_CALL_METHOD,
            "params": {"name": tool, "arguments": arguments or {}},
        },
        ensure_ascii=False,
    ).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {token_for(service)}",
        **_hal_headers(purpose, caller, trace),
    }
    req = urllib.request.Request(url, data=body, method="POST", headers=headers)
    if handshake:
        # Un POST per metodo, un tentativo, errori inghiottiti di proposito: se
        # il server non parla il protocollo lo dichiara la chiamata sotto, con
        # esito e telemetria suoi. Notificazione senza id, come da JSON-RPC.
        for note in (
            {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
        ):
            try:
                urllib.request.urlopen(
                    urllib.request.Request(
                        url,
                        data=json.dumps(note).encode("utf-8"),
                        method="POST",
                        headers=headers,
                    ),
                    timeout=timeout or DEFAULT_TIMEOUT,
                ).read()
            except Exception:  # noqa: BLE001, S110 — handshake best-effort:
                pass  # è la chiamata sotto a dichiarare l'esito reale
    if retry is None:
        retry = int(_env_num("HAL_MCP_RETRIES", 0))
    retry = max(0, min(int(retry), MAX_RETRIES))
    backoff_base = _env_num("HAL_MCP_BACKOFF_BASE", DEFAULT_BACKOFF_BASE)
    backoff_cap = _env_num("HAL_MCP_BACKOFF_CAP", DEFAULT_BACKOFF_CAP)
    started = time.monotonic()
    attempts = 0
    while True:
        status = "ok"
        error = ""
        retryable = False
        resp_bytes = 0
        payload: Any = None
        try:
            with urllib.request.urlopen(
                req, timeout=timeout or DEFAULT_TIMEOUT
            ) as resp:
                raw = resp.read()
                resp_bytes = len(raw)
            payload = json.loads(raw.decode("utf-8"))
            ok, result, err = _unwrap_tools_result(payload)
            status = "ok" if ok else "error"
            error = err
            payload = result
        except urllib.error.HTTPError as exc:
            status = "error" if exc.code not in (401, 403) else "auth"
            error = f"HTTP {exc.code}"
            # Il corpo dell'errore porta il messaggio JSON-RPC del server: senza
            # questo la diagnosi è il solo codice di stato.
            try:
                body_err = exc.read().decode("utf-8", "replace").strip()
                if body_err:
                    error = f"{error} — {body_err[:ERROR_MAX]}"
            except OSError:
                pass
            if status == "auth":
                error += f" (token da env {auth_names(service)} / HAL_MCP_TOKEN)"
            retryable = status == "error" and exc.code in RETRYABLE_HTTP
        except urllib.error.URLError as exc:
            status = "down"
            reason = getattr(exc, "reason", exc)
            error = f"connessione fallita a {url}: {reason}"
            retryable = True
        except json.JSONDecodeError as exc:
            status = "error"
            error = f"{type(exc).__name__}: {exc}"
        except (TimeoutError, OSError) as exc:
            status = "error"
            error = f"{type(exc).__name__}: {exc}"
            retryable = True
        if retryable and attempts < retry:
            # HT-090: full jitter dentro min(cap, base · 2^tentativo) — crescita
            # esponenziale, mai raffiche sincrone verso un servizio in difficoltà.
            time.sleep(
                random.uniform(0, min(backoff_cap, backoff_base * 2**attempts))
            )
            attempts += 1
            continue
        if retryable and retry:
            error = (
                f"{error} — retry esauriti ({attempts}/{retry}): ABSTAIN "
                "dichiarato, verificare il servizio con laya_health"
            )
        break
    latency_ms = round((time.monotonic() - started) * 1000, 1)
    record(
        {
            "server": service["id"],
            "direction": "out",
            "tool": tool,
            "status": status,
            "purpose": purpose,
            "caller": caller,
            "latency_ms": latency_ms,
            "req_bytes": len(body),
            "resp_bytes": resp_bytes,
            "retries": attempts,
            **trace,
            "error": error or None,
        }
    )
    return {
        "server": service["id"],
        "tool": tool,
        "status": status,
        "purpose": purpose,
        "latency_ms": latency_ms,
        "payload": payload if status == "ok" else None,
        "error": error or None,
        "retries": attempts,
        "trace": trace,
    }


def health(server_id: str, timeout: float = 3.0) -> dict[str, Any]:
    """GET /health di un servizio (sonda, non conteggiata come chiamata MCP)."""
    service = get_service(server_id)
    url = endpoint_for(service)
    probe = url[: -len("/mcp")] + "/health" if url.endswith("/mcp") else url + "/health"
    req = urllib.request.Request(probe, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {"text": raw[:200]}
        return {
            "server": service["id"],
            "endpoint": probe,
            "live": True,
            "health": body,
        }
    except Exception as exc:  # noqa: BLE001 — sonda: esito leggibile, mai raise
        return {
            "server": service["id"],
            "endpoint": probe,
            "live": False,
            "error": str(exc)[:ERROR_MAX],
        }


def catalog(check_health: bool = False, probe_timeout: float = 1.5) -> dict[str, Any]:
    """Vista compatta per la scelta «quale MCP quando serve» (tool mcp_catalog).

    I probe di health (check_health=True) sono in parallelo: serialmente un
    catalogo con servizi irraggiungibili costerebbe N x timeout a chi chiama.
    """
    reg = load_registry()
    out = []
    for service in reg.get("services", []):
        row: dict[str, Any] = {
            "id": service["id"],
            "endpoint": None,
            "transport": "streamable-http + stdio",
            "purpose": service.get("purpose", ""),
            "when_to_use": service.get("when_to_use", ""),
            "tools": service.get("tools", []),
            "proxy_deny": service.get("proxy_deny", []),
            "public_policy": service.get("public_policy", ""),
        }
        try:
            row["endpoint"] = endpoint_for(service)
        except ValueError as exc:
            row["endpoint_error"] = str(exc)
        out.append(row)
    if check_health:
        from concurrent.futures import ThreadPoolExecutor

        targets = [
            (i, svc)
            for i, (row, svc) in enumerate(zip(out, reg.get("services", [])))
            if row["endpoint"]
        ]
        if targets:
            with ThreadPoolExecutor(max_workers=min(8, len(targets))) as pool:
                probes = list(
                    pool.map(
                        lambda svc: health(svc["id"], timeout=probe_timeout),
                        [svc for _, svc in targets],
                    )
                )
            for (i, _), probe in zip(targets, probes):
                out[i]["live"] = probe["live"]
    return {
        "status": "OK",
        "registry": str(REGISTRY_PATH),
        "generated": reg.get("generated"),
        "telemetry_log": str(TELEMETRY_PATH),
        "client_cli": "python3 /var/www/hal_gateway/mcp_registry.py call <server> <tool> '<json>' --purpose \"<scopo>\"",
        "services": out,
    }


# ------------------------------------------------------------------ CLI
def _cmd_catalog(args: argparse.Namespace) -> int:
    print(json.dumps(catalog(check_health=args.health), ensure_ascii=False, indent=2))
    return 0


def _cmd_health(args: argparse.Namespace) -> int:
    ids = args.server or list(services())
    rc = 0
    for sid in ids:
        res = health(sid)
        print(
            f"{res['server']:<15} {'LIVE' if res['live'] else 'down ':<5} {res.get('endpoint')}"
            + (f" — {res.get('error')}" if not res["live"] else "")
        )
        rc = rc or (0 if res["live"] else 1)
    return rc


def _cmd_call(args: argparse.Namespace) -> int:
    arguments: dict[str, Any] = {}
    if args.json:
        try:
            arguments = json.loads(args.json)
        except json.JSONDecodeError as exc:
            print(f"argomento JSON non valido: {exc}", file=sys.stderr)
            return 2
        if not isinstance(arguments, dict):
            print("l'argomento JSON deve essere un oggetto", file=sys.stderr)
            return 2
    try:
        res = call(
            args.server,
            args.tool,
            arguments,
            purpose=args.purpose,
            caller=args.caller,
            trace={"trace_id": args.trace_id, "parent_span_id": args.parent_span},
            handshake=args.handshake,
        )
    except ValueError as exc:
        print(f"rifutato: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["status"] == "ok" else 1


def tools_list(
    server_id: str,
    timeout: float | None = None,
    purpose: str = "gate: scoperta tools/list per deriva registro (HT-029)",
) -> dict:
    """JSON-RPC `tools/list` reale di un servizio: la verità del server, non la
    dichiarazione nel registro. Telemetria come una chiamata normale (purpose
    di gate). Esito: {"status": ok|offline|auth|error, "tools": [name...], "error": ...}.
    """
    service = get_service(server_id)
    url = endpoint_for(service)
    body = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": int(time.time() * 1000) % 1_000_000,
            "method": TOOLS_LIST_METHOD,
            "params": {},
        },
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {token_for(service)}",
            "X-HAL-Caller": caller_default()[:80],
            "X-HAL-Purpose": purpose[:PURPOSE_MAX],
        },
    )
    status, error, names = "ok", "", []
    try:
        with urllib.request.urlopen(req, timeout=timeout or DEFAULT_TIMEOUT) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if isinstance(payload, dict) and payload.get("error"):
            status, error = "error", str(payload["error"])[:ERROR_MAX]
        else:
            result = payload.get("result") if isinstance(payload, dict) else None
            names = [
                t["name"] for t in (result or {}).get("tools", []) if t.get("name")
            ]
    except urllib.error.HTTPError as exc:
        status = "auth" if exc.code in (401, 403) else "error"
        error = f"HTTP {exc.code}"
    except urllib.error.URLError as exc:
        status = "offline"
        error = f"{getattr(exc, 'reason', exc)}"
    except (json.JSONDecodeError, TimeoutError, OSError) as exc:
        status, error = "error", f"{type(exc).__name__}: {exc}"
    record(
        {
            "server": service["id"],
            "direction": "out",
            "tool": TOOLS_LIST_METHOD,
            "status": status,
            "purpose": purpose,
            "error": error or None,
        }
    )
    return {"status": status, "tools": names, "error": error or None}


def registry_drift(
    registry: dict | None = None,
    timeout: float = 5.0,
    offline: str = "skip",
    only: list[str] | None = None,
) -> dict:
    """Guardia registro↔realtà: per ogni servizio, `tools/list` reale contro i
    tool dichiarati in docs/mcp-endpoints.json.

    Esito per servizio: status ok | drift | offline | auth | error; `undeclared`
    = tool esposti ma non nel registro (il registro SOTTODICHIARA — i client
    non li scoprono), `stale` = dichiarati ma non più presenti (il registro
    MENTISCE — `mcp_call` li lascerebbe passare). `offline="skip"` (default):
    servizio non raggiungibile ⇒ avvertenza, non violazione; `"fail"` ⇒ il
    servizio deve rispondere (uso: gate sulla macchina che ospita gli MCP).
    """
    reg = registry or load_registry()
    out: dict[str, dict] = {}
    for svc in reg["services"]:
        sid = svc["id"]
        if only and sid not in only:
            continue
        declared = [
            t["name"] if isinstance(t, dict) else str(t)
            for t in (svc.get("tools") or [])
        ]
        res = tools_list(sid, timeout=timeout)
        if res["status"] != "ok":
            out[sid] = {
                "status": res["status"],
                "error": res["error"],
                "declared": declared,
            }
            continue
        actual = res["tools"]
        undeclared = sorted(set(actual) - set(declared))
        stale = sorted(set(declared) - set(actual))
        out[sid] = {
            "status": "drift" if (undeclared or stale) else "ok",
            "declared": declared,
            "actual": actual,
            "undeclared": undeclared,
            "stale": stale,
        }
    return out


def gate(
    last: int | None = None,
    since_days: float | None = None,
    max_unscoped: int = 0,
    max_bypass: int = 0,
    check_drift: bool = True,
    offline: str = "skip",
    timeout: float = 5.0,
) -> dict:
    """`mcp_report` come gate, non contabilità (HT-029): verdi solo se
    (a) le chiamate senza purpose dichiarato sono ≤ `max_unscoped` e
    (b) nessun drift registro↔`tools/list` sui servizi raggiungibili,
    (c) i tentativi su tool negati dalla guardia proxy (status blocked) sono
    ≤ `max_bypass` (HT-091/s3: sezione `bypass` dedicata, non mescolata al
    generico `failed`).
    Ritorna {ok, violations, unscoped{count, sample}, failed{count, sample},
    bypass{count, max, sample}, drift, report}. Violazione anche per chiamate
    con status != ok (error, blocked, down) nella finestra."""
    rep = report(last=last, since_days=since_days)
    events = read_events(last=last, since_days=since_days)
    unscoped = [
        ev
        for ev in events
        if str(ev.get("purpose") or "n/d").strip().lower() in ("", "n/d")
        and ev.get("tool") not in (None, "?")
    ]
    failed = [
        ev for ev in events if str(ev.get("status")) in ("error", "blocked", "down")
    ]
    # HT-091/s3: sottoinsieme dedicato dei negati dalla guardia (bypass policy)
    bypassed = [ev for ev in events if str(ev.get("status")) == "blocked"]
    violations: list[str] = []
    if failed:
        esempi = ", ".join(
            f"{ev.get('server','?')}:{ev.get('tool','?')}={ev.get('status')}"
            for ev in failed[:5]
        )
        violations.append(f"{len(failed)} chiamate non ok nella finestra: {esempi}")
    if len(unscoped) > max_unscoped:
        esempi = ", ".join(
            f"{ev.get('server','?')}:{ev.get('tool','?')}" for ev in unscoped[:5]
        )
        violations.append(
            f"{len(unscoped)} chiamate senza purpose dichiarato (soglia "
            f"{max_unscoped}): {esempi}"
        )
    if len(bypassed) > max_bypass:
        esempi = ", ".join(
            f"{ev.get('server', '?')}:{ev.get('tool', '?')}" for ev in bypassed[:5]
        )
        violations.append(
            f"bypass: {len(bypassed)} tentativi su tool negati dalla guardia proxy "
            f"(soglia {max_bypass}): {esempi}"
        )
    drift = registry_drift(timeout=timeout, offline=offline) if check_drift else None
    unchecked: list[str] = []
    for sid, d in (drift or {}).items():
        if d["status"] == "drift":
            parti = []
            if d["undeclared"]:
                parti.append(f"non dichiarati {d['undeclared']}")
            if d["stale"]:
                parti.append(f"dichiarati ma assenti {d['stale']}")
            violations.append(f"drift {sid}: {'; '.join(parti)}")
        elif d["status"] == "offline":
            if offline == "fail":
                violations.append(f"{sid} non raggiungibile (offline=fail)")
            else:
                unchecked.append(sid)
        elif d["status"] in ("auth", "error"):
            violations.append(f"{sid}: tools/list {d['status']} — {d.get('error')}")
    return {
        "ok": not violations,
        "violations": violations,
        "unscoped": {
            "count": len(unscoped),
            "max": max_unscoped,
            "sample": [
                {
                    "ts": ev.get("ts"),
                    "server": ev.get("server"),
                    "tool": ev.get("tool"),
                    "caller": ev.get("caller"),
                }
                for ev in unscoped[:5]
            ],
        },
        "failed": {"count": len(failed)},
        "bypass": {
            "count": len(bypassed),
            "max": max_bypass,
            "sample": rep["bypass"]["sample"] if rep.get("bypass") else [],
        },
        "unchecked_offline": unchecked,
        "drift": drift,
        "report": rep,
    }


def _cmd_report(args: argparse.Namespace) -> int:
    if getattr(args, "gate", False):
        g = gate(
            last=args.last,
            since_days=args.since_days,
            max_unscoped=args.max_unscoped,
            max_bypass=args.max_bypass,
            check_drift=not args.no_drift,
            offline=args.offline,
        )
        if args.json:
            print(json.dumps(g, ensure_ascii=False, indent=2))
        else:
            print(f"mcp-gate: {'OK' if g['ok'] else 'FAIL'}")
            print(
                f"  chiamate senza scopo: {g['unscoped']['count']} (soglia {g['unscoped']['max']})"
            )
            print(
                f"  bypass (tool negati tentati): {g['bypass']['count']} "
                f"(soglia {g['bypass']['max']})"
            )
            for v in g["violations"]:
                print(f"  ✗ {v}")
            if g["unchecked_offline"]:
                print(
                    f"  · offline non verificati: {', '.join(g['unchecked_offline'])}"
                )
        return 0 if g["ok"] else 1
    rep = report(last=args.last, since_days=args.since_days)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0
    print(f"Telemetria MCP — {rep['events']} eventi")
    if rep["window"]:
        print(f"finestra: {rep['window']['from']} → {rep['window']['to']}")
    print(f"log: {rep['log_file']}")
    v = rep.get("_vega_") or {}
    if v.get("calls"):
        print(
            f"scala vega (HT-075): {v['calls']} chiamate vega_* "
            f"({v['errors']} errori), p50={v['p50_ms']}ms p95={v['p95_ms']}ms"
        )
    elif v.get("nullo"):
        print(f"scala vega (HT-075): {v['nullo']}")
    for title, data in (
        ("per server", rep["by_server"]),
        ("per server:tool", rep["by_tool"]),
        ("per scopo", rep["by_purpose"]),
        ("per caller", rep["by_caller"]),
        ("errori/bloccati", rep["errors"]),
    ):
        if not data:
            continue
        print(f"\n{title}:")
        for key, n in data.items():
            print(f"  {n:>4}  {key}")
    if rep["latency_ms_p50"]:
        print("\nlatenza ms (p50/p95):")
        for key in rep["latency_ms_p50"]:
            print(
                f"  {key}: {rep['latency_ms_p50'][key]} / {rep['latency_ms_p95'][key]}"
            )
    return 0


def _cmd_recent(args: argparse.Namespace) -> int:
    for ev in read_events(last=args.n):
        print(json.dumps(ev, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=(__doc__ or "mcp_registry").splitlines()[0]
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cat = sub.add_parser(
        "catalog", help="registro: servizi, endpoint, when_to_use, tool"
    )
    p_cat.add_argument(
        "--health", action="store_true", help="sonda GET /health per servizio"
    )
    p_cat.set_defaults(fn=_cmd_catalog)

    p_health = sub.add_parser("health", help="GET /health di uno o tutti i servizi")
    p_health.add_argument("server", nargs="*")
    p_health.set_defaults(fn=_cmd_health)

    p_call = sub.add_parser(
        "call", help="tools/call via registro (telemetria obbligatoria)"
    )
    p_call.add_argument("server")
    p_call.add_argument("tool")
    p_call.add_argument(
        "json", nargs="?", default="{}", help="argomenti JSON dell'tool"
    )
    p_call.add_argument(
        "--purpose", required=True, help="scopo della chiamata (telemetria)"
    )
    p_call.add_argument(
        "--handshake",
        action="store_true",
        help="initialize + notifications/initialized prima di tools/call "
        "(server che impongono l'handshake)",
    )
    p_call.add_argument("--caller", default=None)
    p_call.add_argument(
        "--trace-id",
        dest="trace_id",
        default=os.environ.get("HAL_MCP_TRACE_ID") or None,
        help="trace_id da propagare (X-HAL-Trace-Id); default env HAL_MCP_TRACE_ID, generato se assente",
    )
    p_call.add_argument(
        "--parent-span",
        dest="parent_span",
        default=None,
        help="span_id del chiamante (X-HAL-Parent-Span-Id), per annidare la catena",
    )
    p_call.set_defaults(fn=_cmd_call)

    p_rep = sub.add_parser(
        "report", help="aggregati di telemetria (quando/quali/scopo)"
    )
    p_rep.add_argument("--last", type=int, default=None)
    p_rep.add_argument("--since-days", type=float, default=None)
    p_rep.add_argument("--json", action="store_true")
    p_rep.add_argument(
        "--gate",
        action="store_true",
        help="exit 1 se ci sono chiamate senza scopo oltre la soglia o deriva registro↔tools/list",
    )
    p_rep.add_argument(
        "--max-bypass",
        type=int,
        default=0,
        help="gate: tentativi su tool negati dalla guardia proxy tollerati (0 = rigido)",
    )
    p_rep.add_argument(
        "--max-unscoped",
        type=int,
        default=0,
        help="tolleranza chiamate uscenti senza purpose dichiarato per --gate",
    )
    p_rep.add_argument(
        "--no-drift",
        action="store_true",
        help="con --gate, salta la verifica registro↔tools/list (solo telemetria)",
    )
    p_rep.add_argument(
        "--offline",
        choices=["skip", "fail"],
        default="skip",
        help="con --gate: servizio non raggiungibile ⇒ avvertenza (skip) o violazione (fail)",
    )
    p_rep.set_defaults(fn=_cmd_report)

    p_check = sub.add_parser(
        "check",
        help="integrità strutturale del registro (gate pre-commit; HT-091/s2)",
    )
    p_check.set_defaults(fn=_cmd_check)

    p_rec = sub.add_parser("recent", help="ultime N righe del JSONL di telemetria")
    p_rec.add_argument("--n", type=int, default=10)
    p_rec.set_defaults(fn=_cmd_recent)

    args = ap.parse_args(argv)
    return int(args.fn(args))


if __name__ == "__main__":
    sys.exit(main())
