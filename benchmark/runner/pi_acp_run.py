#!/usr/bin/env python3
"""pi_acp_run.py — braccio `pi_acp`: guida pi-acp (adapter ACP↔pi --mode rpc) da client headless.

Reason why: l'analisi (§10) rimandava l'ACP «finché qualcuno scriverà l'adapter»;
l'adapter esiste (svkozak/pi-acp, nel registry ACP di Zed) quindi il braccio è
misurabile OGGI. Questo client parla ACP (JSON-RPC NDJSON su stdio) verso
`pi-acp`, che avvia `pi --mode rpc`: misura lo stesso motore del braccio `pi`
attraverso la superficie di integrazione reale (quella che userebbe Zed), e ne
quantifica l'overhead. Stdlib only, reuse di pi_run (snapshot, verify, schema
history). CANONE: il config MCP globale di pi (home/.pi/agent/mcp.json) è
caricato sempre — lo scriviamo nella HOME isolata della run con header
X-HAL-* espansi per run.

Uso:
  python3 benchmark/runner/pi_acp_run.py --tasks T01            # smoke
  python3 benchmark/runner/pi_acp_run.py                        # tutti (seriali)
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pi_run

REPO = pi_run.REPO


def acp_version(bin_: str):
    try:
        p = subprocess.run(
            ["npm", "ls", "-g", "pi-acp", "--depth=0"],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        for tok in (p.stdout or "").split():
            if tok.startswith("pi-acp@"):
                return tok
    except Exception:  # noqa: BLE001, S110
        pass
    return "pi-acp?"


class AcpClient:
    """Client ACP minimale su un processo figlio (stdout NDJSON)."""

    def __init__(self, argv, cwd, env, deadline):
        self.p = subprocess.Popen(
            argv,
            cwd=str(cwd),
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self.deadline = deadline
        self.next_id = 1
        self.pending = (
            {}
        )  # id -> evento atteso ("initialize"|"session/new"|"session/prompt")
        self.result = {}  # id -> response result
        # raccolta
        self.session_id = None
        self.stop_reason = None
        self.tool_calls = 0
        self.tool_errors = 0
        self.observed_tools = set()
        self.usage = None  # ultimo usage_update
        self.text_chars = 0
        self.thought_chars = 0
        self.server_requests = 0

    # ---- framing ----
    def send(self, obj):
        stdin = self.p.stdin
        assert stdin is not None  # PIPE garantito dal costruttore
        stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        stdin.flush()

    def request(self, method, params, event):
        rid = self.next_id
        self.next_id += 1
        self.pending[rid] = event
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        return rid

    def _respond(self, rid, result=None, error=None):
        msg = {"jsonrpc": "2.0", "id": rid}
        if error:
            msg["error"] = error
        else:
            msg["result"] = result if result is not None else {}
        self.send(msg)

    def _handle_update(self, update):
        kind = update.get("sessionUpdate") or update.get("type") or ""
        if kind == "agent_message_chunk":
            c = update.get("content") or {}
            self.text_chars += len(c.get("text") or "")
        elif kind == "agent_thought_chunk":
            c = update.get("content") or {}
            self.thought_chars += len(c.get("text") or "")
        elif kind in ("tool_call", "tool_call_update"):
            title = update.get("title") or update.get("kind") or "tool"
            status = update.get("status")
            if kind == "tool_call":
                self.tool_calls += 1
                self.observed_tools.add(str(title))
            if status in ("failed", "error"):
                self.tool_errors += 1
            elif status == "completed" and update.get("title"):
                self.observed_tools.add(str(update["title"]))
        elif kind == "usage_update":
            self.usage = update

    def _handle_server_request(self, msg):
        self.server_requests += 1
        method, rid = msg.get("method"), msg.get("id")
        params = msg.get("params") or {}
        if method == "session/request_permission":
            opts = params.get("options") or []
            chosen = None
            for pref in ("allow_once", "allow_always"):
                for o in opts:
                    if (
                        o.get("kind") == pref
                        or o.get("optionId") == pref
                        or o.get("id") == pref
                    ):
                        chosen = o
                        break
                if chosen:
                    break
            chosen = chosen or (opts[0] if opts else {"optionId": "allow_once"})
            oid = chosen.get("optionId") or chosen.get("id") or "allow_once"
            self._respond(rid, {"outcome": {"outcome": "selected", "optionId": oid}})
        else:
            self._respond(
                rid,
                error={"code": -32601, "message": "client unsupported: " + str(method)},
            )

    def pump_until(self, event, rid=None):
        """Leggi stdout finché la risposta per (event, rid) non arriva o scadenz."""
        stdout = self.p.stdout
        assert stdout is not None  # PIPE garantito dal costruttore
        while time.monotonic() < self.deadline:
            if rid is not None and self.result.get(rid) is not None:
                return self.result[rid]
            if rid is None and event in self.result:
                return self.result[event]
            line = stdout.readline()
            if not line:
                return None
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "method" in msg and "id" in msg:
                self._handle_server_request(msg)
            elif "method" in msg:  # notifica
                if msg["method"] == "session/update":
                    # params ACP = {sessionId, update:{sessionUpdate,...}}: il payload annidato
                    upd = (msg.get("params") or {}).get("update") or {}
                    self._handle_update(upd)
            elif "id" in msg:  # risposta
                self.result[msg["id"]] = msg.get("result") or {}
        return None

    def close(self):
        stdin = self.p.stdin
        assert stdin is not None  # PIPE garantito dal costruttore
        try:
            stdin.close()
        except Exception:  # noqa: BLE001, S110
            pass
        try:
            self.p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.wait(timeout=5)


def session_usage_from_files(pihome: Path):
    """Fallback token/cost dal file di sessione di pi (HOME isolata)."""
    files = glob.glob(
        str(pihome / ".pi" / "agent" / "sessions" / "**" / "*.jsonl"), recursive=True
    )
    if not files:
        return None
    latest = max(files, key=lambda f: os.path.getmtime(f))
    acc = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0, "cost": 0.0}
    seen = False
    with open(latest, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            raw = raw.strip()
            if not raw.startswith("{"):
                continue
            try:
                e = json.loads(raw)
            except json.JSONDecodeError:
                continue
            msg = e.get("message") if isinstance(e.get("message"), dict) else e
            if msg.get("role") != "assistant":
                continue
            u = msg.get("usage") or {}
            if not isinstance(u, dict) or not u:
                continue
            seen = True
            acc["input"] += int(u.get("input") or 0)
            acc["output"] += int(u.get("output") or 0)
            acc["cache_read"] += int(u.get("cacheRead") or 0)
            acc["cache_write"] += int(u.get("cacheWrite") or 0)
            acc["cost"] += float((u.get("cost") or {}).get("total") or 0)
    if not seen:
        return None
    acc["session_file"] = (
        str(Path(latest).relative_to(pihome))
        if latest.startswith(str(pihome))
        else latest
    )
    return acc


def prepare_pihome(wt: Path, mcp_file, cfg):
    pihome = wt.parent / "pihome"
    (pihome / ".pi" / "agent").mkdir(parents=True, exist_ok=True)
    models_src = Path.home() / ".pi" / "agent" / "models.json"
    if not models_src.is_file():
        models_src = REPO / cfg.get("models_template", "benchmark/pi/models.json")
    shutil.copyfile(models_src, pihome / ".pi" / "agent" / "models.json")
    if mcp_file:
        shutil.copyfile(mcp_file, pihome / ".pi" / "agent" / "mcp.json")
    return pihome


def run_one(cfg, task, args, adapter_ver):
    tid = task["task_id"]
    arm = "pi_acp"
    run_id = f"{tid}-pi_acp-{datetime.now(UTC):%Y%m%d-%H%M%S}"
    trace_id = pi_run.make_trace(cfg, tid, arm)
    purpose = pi_run.make_purpose(cfg, tid, arm)
    tier = task.get("tier", "easy")
    max_s = int(task.get("max_s") or cfg["defaults"]["max_s"][tier])
    wt = None
    try:
        wt = pi_run.snapshot_repo(REPO / cfg["runs_dir"], run_id, args.ref or "HEAD")
        mcp_file = pi_run.write_pi_mcp_json(
            wt, cfg, tid, arm
        )  # canon via config globale pi
        pihome = prepare_pihome(wt, mcp_file, cfg)
        env = dict(os.environ)
        env.update(
            {
                "HOME": str(pihome),
                "HAL_MCP_TRACE_ID": trace_id,
                "HAL_MCP_CALLER": cfg["arms"][arm].get("caller", arm),
                "PI_SKIP_VERSION_CHECK": "1",
                "PI_ACP_PI_ARGS": cfg["acp"]["pi_args"]
                + f" --model {cfg['defaults']['model']}",
            }
        )
        if args.dry_run:
            print(f"[dry] {run_id}: {cfg['acp']['bin']} cwd={wt} HOME={pihome}")
            return
        cli = AcpClient([cfg["acp"]["bin"]], wt, env, time.monotonic() + max_s)
        t0 = time.monotonic()
        timed_out = False
        try:
            rid = cli.request(
                "initialize",
                {
                    "protocolVersion": cfg["acp"].get("protocol_version", 1),
                    "clientCapabilities": {
                        "fs": {"readTextFile": False, "writeTextFile": False}
                    },
                },
                "initialize",
            )
            init = cli.pump_until("initialize", rid)
            if init is None:
                timed_out = True
            else:
                rid = cli.request(
                    "session/new", {"cwd": str(wt), "mcpServers": []}, "session/new"
                )
                sess = cli.pump_until("session/new", rid)
                if not sess or not sess.get("sessionId"):
                    timed_out = True
                else:
                    cli.session_id = sess["sessionId"]
                    rid = cli.request(
                        "session/prompt",
                        {
                            "sessionId": cli.session_id,
                            "prompt": [{"type": "text", "text": task["seed"]}],
                        },
                        "session/prompt",
                    )
                    resp = cli.pump_until("session/prompt", rid)
                    if resp is None:
                        timed_out = True
                    else:
                        cli.stop_reason = resp.get("stopReason")
                        time.sleep(0.6)  # trailing usage_update
        finally:
            wall_s = round(time.monotonic() - t0, 1)
            cli.close()

        # costi: usage_update (USD cumulato) → fallback file di sessione
        cost_total, tokens = None, None
        if cli.usage:
            c = cli.usage.get("cost")
            if isinstance(c, dict):
                cost_total = c.get("amount")
            elif isinstance(c, (int, float)):
                cost_total = c
        file_usage = session_usage_from_files(pihome)
        if file_usage:
            tokens = (
                file_usage["input"],
                file_usage["output"],
                file_usage["cache_read"],
                file_usage["cache_write"],
            )
            if not cost_total:
                cost_total = file_usage.get("cost") or None
        if cost_total == 0:
            cost_total = None

        verify_exit, _ = pi_run.run_verify(
            wt,
            task["verify_cmd"],
            int(task.get("verify_max_s") or cfg["defaults"]["verify_max_s"]),
        )
        deliv = pi_run.collect_deliverables(wt, cfg, run_id)
        row = {
            "ts": pi_run.now_iso(),
            "run_id": run_id,
            "task_id": tid,
            "arm": arm,
            "tier": tier,
            "trace_id": trace_id,
            "purpose": purpose,
            "git_ref": args.ref or "HEAD",
            "pi_version": pi_run.pi_version("pi"),
            "adapter": adapter_ver,
            "model": cfg["defaults"]["model"],
            "thinking": "off",
            "container": False,
            "status": "timeout"
            if timed_out
            else (
                "ok"
                if cli.stop_reason in ("end_turn", "stop", "completed")
                else f"stop:{cli.stop_reason}"
            ),
            "stop_reason": cli.stop_reason,
            "wall_s": wall_s,
            "verify_exit": verify_exit,
            "verify_passed": verify_exit == 0,
            "first_pass": verify_exit == 0 and not timed_out,
            "tool_calls": cli.tool_calls,
            "tool_errors": cli.tool_errors,
            "observed_tools": sorted(cli.observed_tools)[:24],
            "text_chars": cli.text_chars,
            "thought_chars": cli.thought_chars,
            "server_requests": cli.server_requests,
            "input": tokens[0] if tokens else None,
            "output": tokens[1] if tokens else None,
            "cache_read": tokens[2] if tokens else None,
            "cache_write": tokens[3] if tokens else None,
            "cost_total": round(float(cost_total), 5) if cost_total else None,
            "session_file": file_usage.get("session_file") if file_usage else None,
            "deliverables": str(deliv.relative_to(REPO)) if deliv else None,
            "note": "braccio ACP headless (pi-acp adapter ↔ pi --mode rpc, canone via mcp.json globale)",
        }
        hist = REPO / cfg["runs_path"]
        with open(hist, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(
            f"[acp] {run_id} status={row['status']} wall={wall_s}s fp={row['first_pass']} "
            f"cost={row['cost_total']} tools={cli.tool_calls} txt={cli.text_chars}ch"
        )
    finally:
        if wt is not None and not args.keep_ws:
            pi_run.drop_worktree(wt)


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--config",
        default=str(Path(__file__).resolve().parents[1] / "pi" / "config.json"),
    )
    ap.add_argument(
        "--tasks", default="", help="task_id separati da virgola (default: tutti)"
    )
    ap.add_argument("--ref", default=None)
    ap.add_argument("--keep-ws", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = pi_run.load_json(Path(args.config))
    if not shutil.which(cfg["acp"]["bin"]):
        sys.exit(f"pi-acp non installato: npm install -g {cfg['acp']['bin']}")
    orca = os.environ.get("ORCAROUTER_API_KEY") or pi_run.load_env_file(
        Path((cfg.get("container") or {}).get("env_file", "/var/www/hal_system2/.env"))
    ).get("ORCAROUTER_API_KEY", "")
    if orca:
        os.environ.setdefault("ORCAROUTER_API_KEY", orca)
    else:
        sys.exit(
            "ORCAROUTER_API_KEY non disponibile: il braccio ACP non avrebbe provider"
        )

    tasks = pi_run.load_tasks(REPO / cfg["tasks_path"])
    sel = (
        [t.strip() for t in args.tasks.split(",") if t.strip()]
        if args.tasks
        else sorted(tasks)
    )
    adapter_ver = acp_version(cfg["acp"]["bin"])
    print(
        f"[acp] adapter {adapter_ver}, pi {pi_run.pi_version('pi')}, seriali: {len(sel)} task"
    )
    for tid in sel:
        if tid not in tasks:
            sys.exit(f"task sconosciuto: {tid}")
        run_one(cfg, tasks[tid], args, adapter_ver)


if __name__ == "__main__":
    main()
