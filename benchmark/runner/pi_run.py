#!/usr/bin/env python3
"""pi_run.py — wrapper headless delle braccia Pi del pilota Pi-Pilot.

Reason why: §8 del documento d'analisi prevede un pilota confrontabile a pari modello;
senza un wrapper che propaghi HAL_MCP_TRACE_ID / HAL_MCP_CALLER, scriva gli header
X-HAL-* nel `.pi/mcp.json` della worktree e catturi lo stream `pi --mode json`,
le metriche (costo token, prima passate, canone consultato, gap) restano a mano e
irripetibili. Stdlib only, nessuna scrittura nel canone.

Sottocomandi:
  run     esegue i task di un braccio Pi headless (worktree git staccata)
  record  registra una run manuale (braccio zed / pi_acp) nella stessa history
  doctor  verifica prerequisiti (binario pi, gateway, pytest, config, task)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def now_iso():
    return datetime.now(UTC).isoformat(timespec="seconds")


def load_json(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_tasks(path: Path):
    tasks = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                tasks.append(json.loads(line))
    return {t["task_id"]: t for t in tasks}


def load_env_file(path: Path) -> dict[str, str]:
    """Parser minimo di .env (stesso formato di run_orcarouter_comparison.py)."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def percentile(values, q):
    if not values:
        return 0.0
    vals = sorted(values)
    if len(vals) == 1:
        return float(vals[0])
    pos = (len(vals) - 1) * q / 100.0
    lo = int(pos)
    hi = min(lo + 1, len(vals) - 1)
    return float(vals[lo] + (vals[hi] - vals[lo]) * (pos - lo))


def parse_stream(path: Path):
    """Da `pi --mode json` (docs/json.md) a metriche aggregate.

    usage di message_update è cumulativa PER risposta assistant: si somma il
    valore cumulato alla chiusura di ogni assistant response (message_end).
    """
    acc = {
        "turns": 0,
        "tool_calls": 0,
        "tool_calls_mcp": 0,
        "tool_errors": 0,
        "unknown_tools": 0,
        "retries": 0,
        "compactions": 0,
        "aborted": False,
        "permission_requests": 0,
        "input": 0,
        "output": 0,
        "cache_read": 0,
        "cache_write": 0,
        "cost_total": 0.0,
    }
    observed_tools = set()
    tool_ms = []
    cur_usage = None
    bad_lines = 0
    if not path.is_file():
        acc.update(observed_tools=[], tool_ms_p50=0.0, tool_ms_p95=0.0, bad_lines=0)
        return acc
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            raw = raw.strip()
            if not raw.startswith("{"):
                continue
            try:
                ev = json.loads(raw)
            except json.JSONDecodeError:
                bad_lines += 1
                continue
            et = ev.get("type")
            if et == "turn_start":
                acc["turns"] += 1
            elif et == "message_start":
                msg = ev.get("message") or {}
                cur_usage = msg.get("usage") if msg.get("role") == "assistant" else None
            elif et == "message_update":
                u = ev.get("usage")
                if isinstance(u, dict):
                    cur_usage = u
            elif et == "message_end":
                msg = ev.get("message") or {}
                if msg.get("role") == "assistant":
                    u = msg.get("usage") or cur_usage or {}
                    c = u.get("cost") or {}
                    acc["input"] += int(u.get("input") or 0)
                    acc["output"] += int(u.get("output") or 0)
                    acc["cache_read"] += int(u.get("cacheRead") or 0)
                    acc["cache_write"] += int(u.get("cacheWrite") or 0)
                    acc["cost_total"] += float(c.get("total") or 0)
                    cur_usage = None
            elif et == "tool_execution_start":
                # il canone può essere consultato via bash (mcp_registry.py dal
                # container): nessun tool mcp__ nel flusso, ma gli argomenti lo
                # provano. Tag pseudo-tool per il canon_evidence del report.
                if (ev.get("toolName") or "") == "bash":
                    blob = json.dumps(ev.get("args") or {}, ensure_ascii=False).lower()
                    if "mcp_registry" in blob:
                        observed_tools.add("bash:mcp_registry")
                    if "laya" in blob:
                        observed_tools.add("bash:laya")
            elif et == "tool_execution_end":
                name = ev.get("toolName") or ""
                acc["tool_calls"] += 1
                if not name or name == "unknown":
                    acc["unknown_tools"] += 1
                else:
                    observed_tools.add(name)
                if name.startswith("mcp"):
                    acc["tool_calls_mcp"] += 1
                if ev.get("isError"):
                    acc["tool_errors"] += 1
                if isinstance(ev.get("durationMs"), (int, float)):
                    tool_ms.append(float(ev["durationMs"]))
            elif et == "auto_retry_start":
                acc["retries"] += 1
            elif et == "compaction_start":
                acc["compactions"] += 1
            elif et == "permission_requested":
                acc["permission_requests"] += 1
            elif et == "agent_settled":
                acc["aborted"] = bool(ev.get("aborted"))
    acc["observed_tools"] = sorted(observed_tools)
    acc["tool_ms_p50"] = round(percentile(tool_ms, 50), 1)
    acc["tool_ms_p95"] = round(percentile(tool_ms, 95), 1)
    acc["bad_lines"] = bad_lines
    return acc


def pi_version(pi_bin: str):
    try:
        p = subprocess.run(
            [pi_bin, "--version"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        out = (p.stdout or p.stderr).strip()
        return out.splitlines()[0] if out else None
    except Exception:  # noqa: BLE001
        return None


def make_trace(cfg, task_id, arm):
    return f"{cfg.get('trace_prefix', 'pp')}-{task_id}-{arm}"


def make_purpose(cfg, task_id, arm):
    return f"{cfg.get('purpose_prefix', 'pi-eval')}:{task_id}:{arm}"


def expand_headers(cfg, task_id, arm):
    out = {}
    for k, v in (cfg.get("mcp_headers") or {}).items():
        out[k] = (
            str(v)
            .replace("{task}", task_id)
            .replace("{arm}", arm)
            .replace("{purpose}", make_purpose(cfg, task_id, arm))
        )
    return out


def write_pi_mcp_json(worktree: Path, cfg, task_id, arm):
    """Configurazione MCP di canone della run: hal_gateway + facade hal_system1.

    Va nella posizione GLOBALE di Pi, non nel progetto: il `.pi/mcp.json` di
    progetto NON risulta letto nemmeno con -a (osservato su pi 1.12.0: mcp=0
    anche con auth e trust; il config globale home/.pi/agent/mcp.json è invece
    sempre caricato — verificato: `pi mcp list` connected, errors []). Il file
    vive accanto alla worktree (runs/<id>/mcp.json, gitignored): container lo
    monta ro su $HOME/.pi/agent/mcp.json, su host la run usa una HOME isolata
    (pihome) con i file copiati. Header già espansi per-run (trace/purpose);
    bearer con fallback sk-local identico a mcp_registry.token_for (senza
    Authorization gateway e facade rispondono 401). Mai segrete nel repo.
    Ritorna il path scritto (None se disabilitato).
    """
    hdr = expand_headers(cfg, task_id, arm)
    key = (
        os.environ.get("MCP_API_KEY") or "sk-local"
    )  # fallback identico a mcp_registry.token_for
    servers = {}
    for name in ("hal_gateway", "hal_system1"):
        url = cfg["gateway_url"] if name == "hal_gateway" else cfg["system1_facade_url"]
        if cfg.get("gateway_url") and not url:
            continue
        servers[name] = {"url": url, "headers": dict(hdr)}
    if key:
        for s in servers.values():
            s["headers"]["Authorization"] = f"Bearer {key}"
    out = worktree.parent / "mcp.json"
    out.write_text(
        json.dumps({"mcpServers": servers}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return out


def git(worktree_or_repo: Path, *args, check=True):
    return subprocess.run(
        ["git", "-C", str(worktree_or_repo), *args],
        capture_output=True,
        text=True,
        check=check,
    )


def snapshot_repo(worktree_root: Path, run_id: str, git_ref: str):
    wt = worktree_root / run_id / "ws"
    wt.parent.mkdir(parents=True, exist_ok=True)
    git(REPO, "worktree", "add", "--detach", str(wt), git_ref)
    return wt


def drop_worktree(wt: Path):
    try:
        git(REPO, "worktree", "remove", "--force", str(wt), check=False)
        git(REPO, "worktree", "prune", check=False)
        # rimuove anche i fratelli della run (mcp.json, pihome): senza, runs/
        # accumula decine di MB per sessione
        shutil.rmtree(wt.parent, ignore_errors=True)
    except Exception as exc:  # noqa: BLE001
        print(f"[warn] worktree non rimossa: {wt} ({exc})", file=sys.stderr)


def build_invocation(
    cfg,
    arm,
    task,
    model,
    thinking,
    run_id,
    wt,
    sessions,
    trace_id,
    caller,
    mcp_file=None,
):
    """Costruisce (argv, cwd, env, session_file, in_container) per il braccio.

    Con config.container.enabled (o flag --container) l'argv di pi resta lo
    stesso, wrapped in `docker run`: worktree montata rw nel workdir, sessioni
    montate sul path container, HOME su tmpfs, gateway raggiungibile via
    --network host (loopback dell'host), models.json di Pi montato ro se
    esiste. La verify gira SEMPRE sull'host: il sandbox isola il modello,
    non l'oracolo.
    """
    flags = list(cfg["arms"][arm].get("flags", [])) + list(task.get("extra_flags", []))

    def pi_argv(session_dir):
        return [
            cfg["pi_bin"],
            "--mode",
            "json",
            "--model",
            model,
            "--thinking",
            thinking,
            "--session-dir",
            session_dir,
            "--session-id",
            run_id,
            *flags,
            task["seed"],
        ]

    env = dict(os.environ)
    env["HAL_MCP_TRACE_ID"] = trace_id
    env["HAL_MCP_CALLER"] = caller
    stream = sessions / f"{run_id}.jsonl"

    cont = cfg.get("container") or {}
    if not cont.get("enabled"):
        if mcp_file:
            home_dir = wt.parent / "pihome"
            (home_dir / ".pi" / "agent").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(mcp_file, home_dir / ".pi" / "agent" / "mcp.json")
            _models = Path.home() / ".pi" / "agent" / "models.json"
            if _models.is_file():
                shutil.copyfile(_models, home_dir / ".pi" / "agent" / "models.json")
            env["HOME"] = str(home_dir)
        return pi_argv(str(sessions)), str(wt), env, stream, False

    runtime = cont.get("runtime", "docker")
    wd = cont.get("workdir", "/work")
    smnt = cont.get("sessions_mount", "/pi-sessions")
    home = cont.get("home", "/tmp/pihome")
    # HOME: dir dell'host montata rw, NON tmpfs: docker crea i padri dei bind
    # mount come root, e come utente non-root pi non potrebbe scrivere
    # trust.json.lock (EACCES, osservato 2027-01-02 con user 1000:1000).
    home_dir = wt.parent / "pihome"
    (home_dir / ".pi" / "agent").mkdir(parents=True, exist_ok=True)
    models = Path.home() / ".pi" / "agent" / "models.json"
    if cont.get("mount_models", True) and models.is_file():
        dst = home_dir / ".pi" / "agent" / "models.json"
        if not dst.exists():
            shutil.copyfile(models, dst)
    if mcp_file:
        shutil.copyfile(mcp_file, home_dir / ".pi" / "agent" / "mcp.json")
    dargv = [
        runtime,
        "run",
        "--rm",
        "--name",
        f"pi-pilot-{run_id}",
        "--network",
        cont.get("network", "host"),
        "-w",
        wd,
        "-v",
        f"{wt}:{wd}",
        "-v",
        f"{sessions}:{smnt}",
        "-v",
        f"{home_dir}:{home}",
        "-e",
        f"HOME={home}",
    ]
    if cont.get("user"):
        dargv += ["--user", str(cont["user"])]
    lim = cont.get("limits") or {}
    for flag, key in (
        ("--cpus", "cpus"),
        ("--memory", "memory"),
        ("--pids-limit", "pids_limit"),
    ):
        if lim.get(key) is not None:
            dargv += [flag, str(lim[key])]
    for var in cont.get("env_pass", []):
        dargv += ["-e", var]
    dargv += ["-e", f"HAL_MCP_TRACE_ID={trace_id}", "-e", f"HAL_MCP_CALLER={caller}"]
    dargv += cont.get("extra_args", [])
    dargv += [cont["image"]] + pi_argv(smnt)
    return dargv, None, env, stream, True


def kill_container(cfg, run_id):
    cont = cfg.get("container") or {}
    runtime = cont.get("runtime", "docker")
    try:
        subprocess.run(
            [runtime, "kill", f"pi-pilot-{run_id}"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except Exception:  # noqa: BLE001, S110
        pass


def run_verify(worktree: Path, verify_cmd: str, max_s: int):
    """L'oracolo gira SEMPRE sull'host, anche col braccio in container: il
    sandbox isola il modello, non la valutazione del suo lavoro."""
    t0 = time.monotonic()
    try:
        p = subprocess.run(
            ["sh", "-c", verify_cmd],
            cwd=str(worktree),
            capture_output=True,
            text=True,
            timeout=max_s,
            check=False,
        )
        return p.returncode, time.monotonic() - t0
    except subprocess.TimeoutExpired:
        return 124, time.monotonic() - t0


def collect_deliverables(worktree: Path, cfg, run_id: str):
    src = worktree / "benchmark" / "pi" / "out"
    if not src.is_dir():
        return None
    dst = REPO / cfg["deliverables_dir"] / run_id
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copytree(str(src), str(dst / "out"), dirs_exist_ok=True)
    return dst


def cmd_run(args):
    cfg = load_json(Path(args.config))
    if args.container:
        cfg.setdefault("container", {})["enabled"] = True
    if args.no_container:
        cfg.setdefault("container", {})["enabled"] = False
    if (cfg.get("container") or {}).get("enabled"):
        if not shutil.which(cfg["container"].get("runtime") or "docker"):
            sys.exit("container abilitato ma runtime non nel PATH")
        if not cfg["container"].get("image"):
            sys.exit("container abilitato ma config.container.image mancante")

    tasks = load_tasks(Path(args.queue) if args.queue else REPO / cfg["tasks_path"])
    sel = (
        [t.strip() for t in args.tasks.split(",") if t.strip()]
        if args.tasks
        else list(tasks)
    )
    for tid in sel:
        if tid not in tasks:
            sys.exit(f"task sconosciuto: {tid}")
    arms = [a.strip() for a in args.arms.split(",") if a.strip()]
    history = Path(args.out) if args.out else REPO / cfg["runs_path"]
    history.parent.mkdir(parents=True, exist_ok=True)
    cont = cfg.get("container") or {}
    orca = os.environ.get("ORCAROUTER_API_KEY") or load_env_file(
        Path(cont.get("env_file", "/var/www/hal_system2/.env"))
    ).get("ORCAROUTER_API_KEY", "")
    if orca:
        os.environ.setdefault("ORCAROUTER_API_KEY", orca)
    else:
        print(
            "[warn] ORCAROUTER_API_KEY non disponibile: il braccio Pi non avrà "
            "credenziali provider (models.json deve farne a meno o la run fallirà)",
            file=sys.stderr,
        )

    for tid in sel:
        task = tasks[tid]
        for arm in arms:
            acfg = cfg["arms"].get(arm)
            if not acfg:
                print(f"[skip] braccio sconosciuto: {arm}", file=sys.stderr)
                continue
            if not acfg.get("spawn") or not acfg.get("enabled", True):
                print(f"[skip] {arm}: braccio non automatizzabile (usare record)")
                continue
            run_id = f"{tid}-{arm}-{datetime.now(UTC):%Y%m%d-%H%M%S}"
            trace_id = make_trace(cfg, tid, arm)
            purpose = make_purpose(cfg, tid, arm)
            tier = task.get("tier", "easy")
            max_s = int(task.get("max_s") or cfg["defaults"]["max_s"][tier])
            wt = None
            try:
                wt = snapshot_repo(
                    REPO / cfg["runs_dir"],
                    run_id,
                    args.ref or task.get("git_ref") or "HEAD",
                )
                mcp_file = None
                if acfg.get("canon_mcp"):
                    mcp_file = write_pi_mcp_json(wt, cfg, tid, arm)
                sessions = REPO / cfg["sessions_dir"] / arm
                sessions.mkdir(parents=True, exist_ok=True)
                model = args.model or task.get("model") or cfg["defaults"]["model"]
                thinking = task.get("thinking") or cfg["defaults"]["thinking"]
                argv, cwd, env, stream, in_container = build_invocation(
                    cfg,
                    arm,
                    task,
                    model,
                    thinking,
                    run_id,
                    wt,
                    sessions,
                    trace_id,
                    acfg.get("caller", arm),
                    mcp_file,
                )
                if args.dry_run:
                    print(
                        f"[dry] {run_id}\n      argv: {' '.join(argv)}"
                        f"\n      cwd: {cwd or 'container:' + cfg['container']['workdir']}"
                    )
                    continue
                t0 = time.monotonic()
                timeout_hit = False
                with open(stream, "w", encoding="utf-8") as fh:
                    try:
                        p = subprocess.run(
                            argv,
                            cwd=cwd,
                            env=env,
                            stdout=fh,
                            stderr=subprocess.PIPE,
                            text=True,
                            timeout=max_s,
                            check=False,
                        )
                        exit_code = p.returncode
                    except subprocess.TimeoutExpired:
                        timeout_hit = True
                        exit_code = None
                        if in_container:
                            kill_container(cfg, run_id)
                wall_s = round(time.monotonic() - t0, 1)
                acc = parse_stream(stream)
                verify_exit, verify_s = run_verify(
                    wt,
                    task["verify_cmd"],
                    int(task.get("verify_max_s") or cfg["defaults"]["verify_max_s"]),
                )
                deliv = collect_deliverables(wt, cfg, run_id)
                row = {
                    "ts": now_iso(),
                    "run_id": run_id,
                    "task_id": tid,
                    "arm": arm,
                    "tier": tier,
                    "trace_id": trace_id,
                    "purpose": purpose,
                    "git_ref": args.ref or task.get("git_ref") or "HEAD",
                    "pi_version": pi_version(cfg["pi_bin"]),
                    "model": model,
                    "thinking": thinking,
                    "container": in_container,
                    "status": "timeout"
                    if timeout_hit
                    else ("ok" if exit_code == 0 else "error"),
                    "exit_code": exit_code,
                    "wall_s": wall_s,
                    "verify_exit": verify_exit,
                    "verify_passed": verify_exit == 0,
                    "verify_s": round(verify_s, 1),
                    "first_pass": (
                        verify_exit == 0 and not timeout_hit and not acc["aborted"]
                    ),
                    "turns": acc["turns"],
                    "tool_calls": acc["tool_calls"],
                    "tool_calls_mcp": acc["tool_calls_mcp"],
                    "tool_errors": acc["tool_errors"],
                    "tool_ms_p50": acc["tool_ms_p50"],
                    "tool_ms_p95": acc["tool_ms_p95"],
                    "retries": acc["retries"],
                    "compactions": acc["compactions"],
                    "aborted": acc["aborted"],
                    "permission_requests": acc["permission_requests"],
                    "input": acc["input"],
                    "output": acc["output"],
                    "cache_read": acc["cache_read"],
                    "cache_write": acc["cache_write"],
                    "cost_total": round(acc["cost_total"], 4),
                    "observed_tools": acc["observed_tools"],
                    "session_file": str(stream.relative_to(REPO)),
                    "deliverables": str(deliv.relative_to(REPO)) if deliv else None,
                }
                with open(history, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                print(
                    f"[run] {run_id} status={row['status']} wall={wall_s}s "
                    f"first_pass={row['first_pass']} cost={row['cost_total']} "
                    f"tools={row['tool_calls']} mcp={row['tool_calls_mcp']} "
                    f"container={in_container}"
                )
            finally:
                if wt is not None and not args.keep_ws:
                    drop_worktree(wt)
    print(f"[ok] history: {history}")


def cmd_setup(args):
    """Installa il template models.json del pilota in ~/.pi/agent/models.json.

    È la sede che Pi legge a runtime e che build_invocation monta ro nel
    container (mount_models). Idempotente: contenuto identico → skip; contenuto
    diverso → rifiuta senza --force (con .bak). La chiave non è mai nel file:
    interpolazione ${ORCAROUTER_API_KEY} upstream.
    """
    cfg = load_json(Path(args.config))
    template = REPO / cfg.get("models_template", "benchmark/pi/models.json")
    src = json.loads(template.read_text(encoding="utf-8"))
    dest = Path.home() / ".pi" / "agent" / "models.json"
    if dest.is_file():
        try:
            cur = json.loads(dest.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            cur = None
        if cur == src:
            print(f"[ok] {dest} già allineato al template ({template})")
        elif args.force:
            backup = dest.with_name("models.json.bak")
            shutil.copyfile(dest, backup)
            dest.write_text(
                json.dumps(src, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(f"[ok] {dest} sovrascritto dal template (backup: {backup})")
        else:
            sys.exit(
                f"[FAIL] {dest} esiste ed è diverso dal template {template}: "
                "rileggilo, poi riprova con --force"
            )
    else:
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(
                json.dumps(src, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
        except OSError as exc:
            sys.exit(f"[FAIL] scrittura {dest} fallita: {exc}")
        print(f"[ok] installato {dest}")
    cont = cfg.get("container") or {}
    key = os.environ.get("ORCAROUTER_API_KEY") or load_env_file(
        Path(cont.get("env_file", "/var/www/hal_system2/.env"))
    ).get("ORCAROUTER_API_KEY")
    if key:
        print("[ok] ORCAROUTER_API_KEY risolvibile (ambiente o env_file del config)")
    else:
        print(
            "[warn] ORCAROUTER_API_KEY non risolvibile: l'interpolazione "
            "${ORCAROUTER_API_KEY} nel models.json resterebbe vuota",
            file=sys.stderr,
        )
    print(
        f"[next] verifica: pi --list-models deve elencare "
        f"{cfg.get('expected_model', 'orcarouter/qwen/qwen3.8-flash')}"
    )


def cmd_recalc_cost(args):
    """Ricalcola cost_total con il modello di prezzo dichiarato nel config.

    cfg.pricing.model == "flat" (piano reale Qwen Cloud, $17/80.000 tok):
    costo = somma(input+output+cache_read+cache_write) × rate, su TUTTI i
    bracci — è il numero che confronta Zed e Pi con la spesa effettiva,
    inclusa la cache letta (assunzione dichiarata nel config). Con --all
    sovrascrive anche righe già prezzate; senza, tocca solo costo 0/assente.
    Fallback per-classe (listino models.json) per righe Pi a costo 0 quando
    il config non ha flat.
    """
    cfg = load_json(Path(args.config))
    hist = Path(args.runs) if args.runs else REPO / cfg["runs_path"]
    if not hist.is_file():
        sys.exit(f"history assente: {hist}")
    rows = [
        json.loads(l)
        for l in hist.read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]

    pricing = cfg.get("pricing") or {}
    if pricing.get("model") == "flat":
        rate = float(pricing["usd"]) / float(pricing["per_tokens"])
        n = 0
        for r in rows:
            vals = [r.get(k) for k in ("input", "output", "cache_read", "cache_write")]
            if all(v is None for v in vals):
                continue
            if not args.all and (r.get("cost_total") or 0):
                continue
            tot = sum(v or 0 for v in vals)
            r["cost_total"] = round(tot * rate, 5)
            r[
                "cost_source"
            ] = f"plan Qwen Cloud ${pricing['usd']}/{pricing['per_tokens']} tok (cache incl.)"
            n += 1
        hist.write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
            encoding="utf-8",
        )
        print(
            f"[recalc flat] {n} righe a ${rate * 1e6:.1f}/Mtok su somma(in+out+cache)"
        )
        return

    mj = json.loads(
        (REPO / cfg.get("models_template", "benchmark/pi/models.json")).read_text(
            encoding="utf-8"
        )
    )
    prov = mj["providers"]["orcarouter"]
    cost = (prov["models"][0] or {}).get("cost") or {}
    need = ("input", "output", "cacheRead", "cacheWrite")
    if not all(k in cost for k in need):
        sys.exit(f"prezzi incompleti nel template ({need}): costo non ricalcolabile")
    out, touched = [], 0
    for r in rows:
        if r.get("arm") in ("pi", "pi_nomcp") and not (r.get("cost_total") or 0):
            c = (
                (r.get("input") or 0) * cost["input"]
                + (r.get("output") or 0) * cost["output"]
                + (r.get("cache_read") or 0) * cost["cacheRead"]
                + (r.get("cache_write") or 0) * cost["cacheWrite"]
            ) / 1_000_000
            if c > 0:
                r["cost_total"] = round(c, 5)
                r["cost_source"] = "recalc:tokens x pricing template"
                touched += 1
        out.append(json.dumps(r, ensure_ascii=False))
    hist.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"[recalc] {touched} righe aggiornate (prezzi/Mtok {cost})")


def iso_ts(s):
    """ISO con nanosecondi (threads.db) -> datetime."""
    return datetime.fromisoformat(re.sub(r"(\.\d{6})\d*", r"\1", s))


def cmd_zed_durations(args):
    """Wall reali dei thread 'zed-baseline Txx' da threads.db (read-only).

    Seriali->creato/distrutto = durata vera. Con --apply riscrive wall_s
    nelle righe zed della history (ultima per task) con la nota di origine.
    """
    db = Path.home() / ".local/share/zed/threads/threads.db"
    if not db.is_file():
        sys.exit(f"threads.db non trovato: {db}")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.execute("PRAGMA busy_timeout=3000")
    q = "SELECT summary, created_at, updated_at FROM threads WHERE summary LIKE 'zed-baseline%'"
    params = ()
    if args.since:
        q += " AND created_at >= ?"
        params = (args.since,)
    out = {}
    for summary, created, updated in con.execute(q, params):
        m = re.search(r"T\d{2}", summary)
        if not m:
            continue
        w = round((iso_ts(updated) - iso_ts(created)).total_seconds(), 1)
        if w > 0:
            out[m.group(0)] = w
    print(json.dumps(out, ensure_ascii=False, sort_keys=True))
    if not args.apply:
        return
    cfg = load_json(Path(args.config))
    hist = REPO / cfg["runs_path"]
    rows = [
        json.loads(l)
        for l in hist.read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]
    last = {}
    for i, r in enumerate(rows):
        if r.get("arm") == "zed":
            last[r["task_id"]] = i
    touched = 0
    for tid, i in last.items():
        if tid in out:
            rows[i]["wall_s"] = out[tid]
            rows[i]["note"] = (rows[i].get("note") or "") + " | wall=threads.db"
            touched += 1
    hist.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
        encoding="utf-8",
    )
    print(f"[apply] {touched} righe zed aggiornate con wall da threads.db")


def cmd_record(args):
    cfg = load_json(Path(args.config))
    history = Path(args.runs) if args.runs else REPO / cfg["runs_path"]
    history.parent.mkdir(parents=True, exist_ok=True)
    interventions = int(args.interventions)
    passed = not args.no_pass
    row = {
        "ts": now_iso(),
        "run_id": args.run_id or f"{args.task}-{args.arm}-manual",
        "task_id": args.task,
        "arm": args.arm,
        "tier": args.tier,
        "status": "recorded",
        "model": args.model,
        "thinking": args.thinking,
        "wall_s": args.wall_s,
        "input": args.input,
        "output": args.output,
        "cache_read": args.cache_read,
        "cache_write": args.cache_write,
        "cost_total": args.cost,
        "tool_calls": args.tool_calls,
        "tool_calls_mcp": args.mcp_calls,
        "retries": None,
        "compactions": None,
        "aborted": None,
        "verify_passed": passed,
        "first_pass": passed and interventions == 0,
        "interventions": interventions,
        "note": args.note,
    }
    with open(history, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"[record] {row['run_id']} → {history}")


def cmd_doctor(args):
    cfg = load_json(Path(args.config))
    fails, warns = [], []
    binp = shutil.which(cfg["pi_bin"])
    if not binp:
        warns.append(
            f"pi non installato ({cfg['pi_bin']}): curl -fsSL https://pi.dev/install.sh | sh"
        )
    else:
        print(f"[ok] pi {pi_version(cfg['pi_bin'])} @ {binp}")
        try:
            h = subprocess.run(
                [cfg["pi_bin"], "--help"],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            ).stdout
            for flag in (
                "--mode",
                "--session-id",
                "--session-dir",
                "--offline",
                "--no-context-files",
                "--no-extensions",
            ):
                if flag not in h:
                    warns.append(
                        f"flag {flag} non documentato in `pi --help` (versione?)"
                    )
        except Exception as exc:  # noqa: BLE001
            warns.append(f"`pi --help` fallito: {exc}")
    model = cfg["defaults"]["model"]
    if "SET-ME" in model:
        fails.append("config.defaults.model = SET-ME")
    else:
        expected = cfg.get("expected_model", "orcarouter/qwen/qwen3.8-flash")
        if model == expected:
            print(f"[ok] modello braccia = modello dichiarato: {model}")
        else:
            warns.append(
                f"modello '{model}' ≠ expected_model '{expected}': il confronto a pari "
                "modello regge solo se Zed e Pi usano lo stesso modello del canone "
                "(ACTIVE_MODEL_NAME in global_config.py, format Pi orcarouter/...); "
                "allineare le tre sedi nella stessa transazione"
            )
    key = os.environ.get("ORCAROUTER_API_KEY") or load_env_file(
        Path((cfg.get("container") or {}).get("env_file", "/var/www/hal_system2/.env"))
    ).get("ORCAROUTER_API_KEY")
    print(
        "[ok] ORCAROUTER_API_KEY presente"
        if key
        else "[warn] ORCAROUTER_API_KEY assente"
    )
    models_installed = Path.home() / ".pi" / "agent" / "models.json"
    expected_mid = (cfg.get("expected_model") or "").split("/", 1)[
        -1
    ] or "qwen/qwen3.8-flash"
    if models_installed.is_file():
        try:
            mj = json.loads(models_installed.read_text(encoding="utf-8"))
            prov = (mj.get("providers") or {}).get("orcarouter") or {}
            ids = [m.get("id") for m in prov.get("models", [])]
            if prov.get("baseUrl") and expected_mid in ids:
                print(
                    "[ok] ~/.pi/agent/models.json: provider orcarouter con "
                    f"{expected_mid}"
                )
                ment = next(
                    (m for m in prov.get("models", []) if m.get("id") == expected_mid),
                    {},
                )
                if not (ment.get("cost") or {}).get("input"):
                    warns.append(
                        f"models.json: blocco cost assente per {expected_mid}: "
                        "il braccio Pi registrerebbe costo 0 "
                        "(totalFromProvider=false) — prezzi OrcaRouter + "
                        "setup --force, poi recalc-cost per le righe vecchie"
                    )
            else:
                warns.append(
                    "~/.pi/agent/models.json presente ma senza "
                    f"orcarouter/{expected_mid}: "
                    "`pi_run.py setup --force`"
                )
        except json.JSONDecodeError as exc:
            warns.append(f"~/.pi/agent/models.json illeggibile: {exc}")
    else:
        warns.append(
            "~/.pi/agent/models.json assente: "
            "`python3 benchmark/runner/pi_run.py setup`"
        )
    try:
        p = subprocess.run(
            ["sh", "-c", "python3 -m pytest --version"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        print(
            f"[ok] {p.stdout.splitlines()[0]}"
            if p.returncode == 0
            else "[FAIL] pytest non disponibile"
        )
        if p.returncode != 0:
            fails.append("pytest non disponibile")
    except Exception as exc:  # noqa: BLE001
        fails.append(f"pytest non verificabile: {exc}")
    url = cfg["gateway_url"]
    probe = url[: -len("/mcp")] + "/health" if url.endswith("/mcp") else url
    try:
        import urllib.request

        with urllib.request.urlopen(probe, timeout=3) as resp:
            print(f"[ok] gateway {probe} → HTTP {resp.status}")
    except Exception:  # noqa: BLE001
        warns.append(f"gateway non raggiungibile ({probe}): avviare `make mcp-http`")
    cont = cfg.get("container") or {}
    if cont.get("enabled"):
        rt = cont.get("runtime", "docker")
        if not shutil.which(rt):
            fails.append(f"container abilitato ma runtime {rt} non nel PATH")
        else:
            try:
                img = subprocess.run(
                    [rt, "image", "inspect", cont["image"]],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=False,
                )
                if img.returncode == 0:
                    print(f"[ok] immagine container {cont['image']}")
                else:
                    fails.append(
                        f"immagine container {cont['image']} non trovata: "
                        "costruirla (vedi benchmark/pi/container/Containerfile)"
                    )
            except Exception as exc:  # noqa: BLE001
                fails.append(f"runtime {rt} non risponde: {exc}")
        if cont.get("network", "host") == "host":
            print(
                "[note] --network host: da dentro il container 127.0.0.1 è il "
                "loopback dell'host (gateway :8084 e facade :9090 raggiungibili)"
            )
    tasks = load_tasks(REPO / cfg["tasks_path"])
    for tid, task in tasks.items():
        if "verify_cmd" not in task or "seed" not in task:
            fails.append(f"{tid}: seed/verify_cmd mancante")
    print(f"[ok] {len(tasks)} task in {cfg['tasks_path']}")
    for w in warns:
        print(f"[warn] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    sys.exit(1 if fails else 0)


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--config",
        default=str(Path(__file__).resolve().parents[1] / "pi" / "config.json"),
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="esegui braccia Pi headless")
    r.add_argument(
        "--tasks", default="", help="task_id separati da virgola (default: tutti)"
    )
    r.add_argument(
        "--queue",
        default=None,
        help="coda JSONL di produzione (stesso schema di tasks.jsonl): "
        "separa i job reali dal pilota",
    )
    r.add_argument(
        "--out",
        default=None,
        help="history di destinazione (default: pilota; produzione: "
        "es. benchmark/history/pi-jobs.jsonl)",
    )
    r.add_argument("--arms", default="pi", help="braccia spawnabili, es. pi,pi_nomcp")
    r.add_argument("--model", default=None, help="override modello (default: config)")
    r.add_argument("--ref", default=None, help="ref git dello snapshot (default: HEAD)")
    r.add_argument("--keep-ws", action="store_true", help="non rimuovere le worktree")
    r.add_argument(
        "--container", action="store_true", help="forza esecuzione in container"
    )
    r.add_argument(
        "--no-container",
        action="store_true",
        help="forza esecuzione su host (override config)",
    )
    r.add_argument(
        "--dry-run", action="store_true", help="stampa gli argv senza eseguire"
    )
    r.set_defaults(func=cmd_run)

    rec = sub.add_parser("record", help="registra una run manuale (zed/pi_acp)")
    rec.add_argument("--task", required=True)
    rec.add_argument("--arm", required=True)
    rec.add_argument("--tier", default="")
    rec.add_argument("--run-id", default=None)
    rec.add_argument("--model", default=None)
    rec.add_argument("--thinking", default=None)
    rec.add_argument("--wall-s", type=float, required=True)
    rec.add_argument("--input", type=int, default=None)
    rec.add_argument("--output", type=int, default=None)
    rec.add_argument("--cache-read", type=int, default=None)
    rec.add_argument("--cache-write", type=int, default=None)
    rec.add_argument("--cost", type=float, default=None)
    rec.add_argument("--tool-calls", type=int, default=None)
    rec.add_argument("--mcp-calls", type=int, default=None)
    rec.add_argument("--interventions", type=int, default=0)
    rec.add_argument("--no-pass", action="store_true", help="esito fallito")
    rec.add_argument("--note", default="")
    rec.add_argument("--runs", default=None, help="override path history")
    rec.set_defaults(func=cmd_record)

    d = sub.add_parser("doctor", help="controlla prerequisiti")
    d.set_defaults(func=cmd_doctor)

    s = sub.add_parser("setup", help="installa ~/.pi/agent/models.json dal template")
    s.add_argument(
        "--force",
        action="store_true",
        help="sovrascrive un models.json esistente diverso (con .bak)",
    )
    s.set_defaults(func=cmd_setup)

    zd = sub.add_parser(
        "zed-durations", help="wall reali dei thread zed-baseline da threads.db"
    )
    zd.add_argument(
        "--since",
        default=None,
        help="filtra thread creati dopo ISO-UTC (es. 2027-01-02T06:00)",
    )
    zd.add_argument(
        "--apply",
        action="store_true",
        help="riscrive wall_s nelle righe zed della history (ultima per task)",
    )
    zd.set_defaults(func=cmd_zed_durations)

    rcj = sub.add_parser(
        "recalc-cost", help="ricalcola cost_total col modello cfg.pricing"
    )
    rcj.add_argument("--runs", default=None, help="override path history")
    rcj.add_argument(
        "--all",
        action="store_true",
        help="ricalcola anche righe già con costo (default: solo 0/assente)",
    )
    rcj.set_defaults(func=cmd_recalc_cost)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
