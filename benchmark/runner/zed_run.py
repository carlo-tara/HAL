#!/usr/bin/env python3
"""zed_run.py — braccio `zed_direct`: pilota il servizio System 2 (:8910).

Reason why: la domanda del pilota e` "quanto vale l'AGENTE, non il modello".
Zed in questa workstation parla con l'app FastAPI di hal_system2 via
POST /v1/chat/completions (model "qwen/qwen3.8-flash", l'id del catalogo
:8910 per la stessa famiglia del canone orcarouter/qwen/qwen3.8-flash;
verificato 2027-01-02: il vecchio path /v1/services/<sid>/chat non esiste
piu` dopo il redeploy). Questo runner chiama QUELLA strada una
volta per task (single-shot: il tool no-op nel body serve solo alla
lane Token Plan, che accetta traffico "interattivo"; il loop agentico
non viene mai eseguito) e applica gli stessi oracoli
a exit code degli altri bracci: cosi` il confronto quantifica quanto del
valore del braccio `pi` viene dal loop agentico.

Stdlib only. history = stesso file/pi-runs.jsonl degli altri bracci (arm
"zed_direct"). I file che il modello restituisce come blocchi
```percorso ... ``` vengono materializzati nella worktree PRIMA della
verify (l'oracolo gira sull'host, fuori dal modello).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pi_run  # noqa: E402

REPO = pi_run.REPO

# fence ```path o ```lang path → (path, contenuto); il parser e` tollerante:
# la prima riga del fence puo` essere il path nudo, "lang /path", o mancare
# (in quel caso si cerca il path nel testo subito prima del fence).
FENCE = re.compile(r"```([^\n`]*)\n(.*?)```", re.DOTALL)
PATH_HINT = re.compile(
    r"(?:^|\n)\s*[:]?\s*((?:[\w./-]+/)?[\w.-]+\.(?:md|py|json|txt|csv))"
)


def parse_files(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in FENCE.finditer(text or ""):
        first, body = m.group(1).strip(), m.group(2)
        p = None
        tok = first.split()[-1] if first else ""
        if tok and "/" in tok or (tok and re.match(r"[\w.-]+\.\w+$", tok)):
            p = tok.strip("`\"'")
        if not p:
            pre = text[: m.start()].rstrip().splitlines()
            for line in reversed(pre[-4:]):
                hm = re.search(r"([\w./-]+\.(?:md|py|json|txt|csv))", line)
                if hm:
                    p = hm.group(1)
                    break
        if not p or len(body) < 8:
            continue
        out[p] = body
    return out


def norm_path(p: str, task_path: str) -> str:
    """Normalizza il path restituito dal modello a quello atteso dal task."""
    if not task_path or p == task_path:
        return p
    if p.endswith(task_path) or task_path.endswith(p) or p.lstrip("./") == task_path:
        return task_path
    bare = task_path.rsplit("/", 1)[-1]
    if p.rsplit("/", 1)[-1] == bare and "out/" in task_path:
        # "T01_faq.md" o "out/T01_faq.md" → il path completo atteso dal task
        return task_path
    return p


def service_token() -> str:
    """Bearer per :8910: env SYSTEM2_API_KEY o .env del servizio (auth strict 401)."""
    tok = os.environ.get("SYSTEM2_API_KEY", "").strip()
    if tok:
        return tok
    env_path = Path("/var/www/hal_system2/.env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if line.startswith("SYSTEM2_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def call_service(
    base: str, service_id: str, model: str, prompt: str, system: str, timeout: int
) -> tuple[int, dict]:
    body = json.dumps(
        {
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "model": model,
            "stream": False,
            "temperature": 0,
            # Gate lane Token Plan: le lane qwen sono raggiungibili solo da
            # traffico interattivo (tools nel body). Un solo tool no-op, mai
            # invocato: il braccio resta single-shot, non e` un loop agentico.
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": "noop",
                        "description": "Mai invocare: presente solo per la lane di routing.",
                        "parameters": {"type": "object", "properties": {}},
                    },
                }
            ],
        }
    ).encode()
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {service_token()}",
    }
    req = Request(
        f"{base}/v1/chat/completions",
        data=body,
        headers=headers,
        method="POST",
    )
    try:
        with urlopen(req, timeout=timeout) as r:
            return r.status, json.load(r)
    except HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8", "replace"))
        except Exception:  # noqa: BLE001
            return e.code, {"raw": str(e)}
    except (URLError, TimeoutError) as e:
        return -1, {"error": str(e)}


def run_one(cfg: dict, task: dict, args, svc_base: str, svc_id: str) -> dict:
    tid = task["task_id"]
    arm = "zed_direct"
    run_id = f"{tid}-{arm}-{time.strftime('%Y%m%d-%H%M%S', time.gmtime())}"
    trace_id = pi_run.make_trace(cfg, tid, arm)
    purpose = pi_run.make_purpose(cfg, tid, arm)
    tier = task.get("tier", "easy")
    max_s = int(task.get("max_s") or cfg["defaults"]["max_s"][tier])
    wt = None
    t0 = time.monotonic()
    try:
        wt = pi_run.snapshot_repo(REPO / cfg["runs_dir"], run_id, "HEAD")
        system = (
            "Sei HAL System 2. Rispondi SOLO con i file richiesti, ognuno come "
            "blocco fenced il cui primo rigo e` il percorso completo: "
            "```<percorso>\n<contenuto>\n```. Nessun commento fuori dai blocchi. "
            "Niente scuse, niente testo extra."
        )
        prompt = task["seed"]
        status, resp = call_service(
            svc_base,
            svc_id,
            cfg["defaults"].get("direct_model", "qwen/qwen3.8-flash"),
            prompt,
            system,
            min(max_s, 240),
        )
        wall = round(time.monotonic() - t0, 1)
        text = ""
        if isinstance(resp, dict):
            choices = resp.get("choices") or []
            if choices:
                text = ((choices[0] or {}).get("message") or {}).get("content") or ""
        decision = resp.get("decision") if isinstance(resp, dict) else None
        if decision == "block":
            text = ""
        files = parse_files(text)
        for p, content in files.items():
            p2 = norm_path(p, task_path_for(task))
            dest = wt / p2
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
        vexit, _ = pi_run.run_verify(
            wt,
            task["verify_cmd"],
            int(task.get("verify_max_s") or cfg["defaults"]["verify_max_s"]),
        )
        deliv = pi_run.collect_deliverables(wt, cfg, run_id)
        usage = resp.get("usage") if isinstance(resp, dict) else {}
        usage = usage or {}
        row = {
            "ts": pi_run.now_iso(),
            "run_id": run_id,
            "task_id": tid,
            "arm": arm,
            "tier": tier,
            "trace_id": trace_id,
            "purpose": purpose,
            "status": "ok"
            if status == 200 and decision != "block"
            else ("blocked" if decision == "block" else f"http{status}"),
            "wall_s": wall,
            "verify_exit": vexit,
            "verify_passed": vexit == 0,
            "first_pass": vexit == 0 and status == 200 and decision != "block",
            "http_status": status,
            "decision": decision,
            "files_written": sorted(files.keys()),
            "text_chars": len(text),
            "input": usage.get("prompt_tokens"),
            "output": usage.get("completion_tokens"),
            "cache_read": (
                (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
            ),
            "cost_total": None,
            "cost_plan": None,
            "deliverables": str(deliv.relative_to(REPO)) if deliv else None,
            "note": "arm zed_direct: single-shot HTTP sul servizio system2 (:8910), "
            "oracoli identici agli altri bracci",
        }
        return row
    finally:
        if wt is not None and not args.keep_ws:
            pi_run.drop_worktree(wt)


def task_path_for(task: dict) -> str:
    """Percorso atteso dal verify (primo file citato in `benchmark/pi/out/...`)."""
    m = re.search(r"(benchmark/pi/out/[\w./-]+\.\w+)", task["verify_cmd"])
    return m.group(1) if m else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--config",
        default=str(Path(__file__).resolve().parents[1] / "pi" / "config.json"),
    )
    ap.add_argument(
        "--tasks", default="", help="task_id separati da virgola (default tutti)"
    )
    ap.add_argument("--base", default="http://127.0.0.1:8910")
    ap.add_argument("--service", default="default")
    ap.add_argument("--keep-ws", action="store_true")
    ap.add_argument("--out", default=None, help="override history")
    args = ap.parse_args()

    cfg = pi_run.load_json(Path(args.config))
    tasks = pi_run.load_tasks(REPO / cfg["tasks_path"])
    hist = Path(args.out) if args.out else REPO / cfg["runs_path"]
    sel = [t.strip() for t in args.tasks.split(",") if t.strip()] or sorted(tasks)

    for tid in sel:
        if tid not in tasks:
            print(f"[skip] {tid} sconosciuto")
            continue
        row = run_one(cfg, tasks[tid], args, args.base.rstrip("/"), args.service)
        with open(hist, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(
            f"[zed] {row['task_id']}: {row['status']} wall={row['wall_s']}s "
            f"fp={row['first_pass']} files={row['files_written']}"
        )


if __name__ == "__main__":
    main()
