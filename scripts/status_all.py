#!/usr/bin/env python3
"""HT-035 — stato git aggregato di tutti i repo HAL, osservabile dal gateway.

Un colpo d'occhio a inizio sessione: per ogni repo (canonico + consumer +
servizi, in ordine da `agents/consumers.list`) quanti file sporchi, quanti
commit ahead sull'upstream, se AGENTS.md è sporco. Read-only: esegue solo
`git -C <repo> status/rev-list`, nessuna scrittura, nessun fetch.

Guardia (exit ≠0): un consumer con AGENTS.md sporco SENZA altri file è un
fence rigenerato e non committato (`hal-contract.py --apply` a metà) —
l'allarme è esattamente questo stato, non lo sporco generico. Il canonico
non blocca mai: lì AGENTS.md è una fonte scritta a mano.

Uso:
  make status-all
  python3 scripts/status_all.py [--json] [--root DIR]

Exit: 0 tutti ok · 1 fence pendente · 2 ambiente rotto (lista assente).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _load_consumers(root: Path) -> list[str]:
    """Lista canonica via loader condiviso (agents/scripts/consumers_list.py)."""
    loader = root / "agents" / "scripts" / "consumers_list.py"
    spec = importlib.util.spec_from_file_location("consumers_list", loader)
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"loader consumer assente: {loader}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.load_consumers(root)


def porcelain_paths(raw: str) -> set[str]:
    """Path toccati da `git status --porcelain` (rinomine: entrambi i lati)."""
    out: set[str] = set()
    for line in raw.splitlines():
        if not line.strip():
            continue
        body = line[3:]
        if " -> " in body:
            a, b = body.split(" -> ", 1)
            out.add(a.strip('"'))
            out.add(b.strip('"'))
        else:
            out.add(body.strip('"'))
    return out


def _git(path: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(path), *args],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def repo_row(path: Path, kind: str = "consumer") -> dict:
    row = {
        "name": Path(path).name,
        "kind": kind,
        "exists": Path(path).is_dir(),
        "sporchi": None,
        "ahead": None,
        "agents": False,
        "fence_pendente": False,
        "git": True,
    }
    if not row["exists"]:
        return row
    st = _git(path, "status", "--porcelain")
    if st.returncode != 0:
        row["git"] = False  # esiste ma non è repo: non blocca, mai green silenzioso
        return row
    paths = porcelain_paths(st.stdout)
    row["sporchi"] = len(paths)
    row["agents"] = "AGENTS.md" in paths
    row["fence_pendente"] = row["agents"] and len(paths) == 1 and kind != "canonico"
    a = _git(path, "rev-list", "--count", "@{u}..HEAD")
    if a.returncode == 0 and a.stdout.strip().isdigit():
        row["ahead"] = int(a.stdout.strip())
    return row


def collect(root: Path, consumers: list[str]) -> list[dict]:
    rows = [repo_row(root, "canonico")]
    for c in consumers:
        p = Path(c)
        kind = "servizio" if p.name.startswith("hal") else "consumer"
        rows.append(repo_row(p, kind))
    return rows


def evaluate(rows: list[dict]) -> list[str]:
    """Nomi dei repo con fence pendente (la condizione che fa exit ≠0)."""
    return [r["name"] for r in rows if r["fence_pendente"]]


def format_rows(rows: list[dict]) -> str:
    head = f"{'repo':<22} {'tipo':<9} {'sporchi':>7} {'ahead':>5}  AGENTS  note"
    lines = [head, "-" * len(head)]
    for r in rows:
        if not r["exists"]:
            lines.append(
                f"{r['name']:<22} {r['kind']:<9} {'-':>7} {'-':>5}  {'-':^6}  MANCANTE"
            )
            continue
        note = (
            "FENCE!"
            if r["fence_pendente"]
            else ("" if r.get("git", True) else "NO-GIT")
        )
        ahead = "-" if r["ahead"] is None else str(r["ahead"])
        sporchi = "-" if r["sporchi"] is None else str(r["sporchi"])
        agents = "S" if r["agents"] else "."
        lines.append(
            f"{r['name']:<22} {r['kind']:<9} {sporchi:>7} {ahead:>5}  {agents:^6}  {note}"
        )
    return "\n".join(lines)


def bake_section() -> list[str]:
    """Sezione bake-HT-077: la riga corrente del manifest (report, mai bloccante).

    Il gate vive in scripts/check_laya_bake.py; qui solo la vista riassuntiva per
    `make status-all`. Manifest assente = riga dichiarata, exit invariato.
    """
    try:
        spec = importlib.util.spec_from_file_location(
            "check_laya_bake", Path(__file__).resolve().parent / "check_laya_bake.py"
        )
        if spec is None or spec.loader is None:
            raise RuntimeError("impossibile caricare check_laya_bake.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        manifest = None
        mp = Path(mod.DEFAULT_MANIFEST)
        if mp.is_file():
            manifest = json.loads(mp.read_text(encoding="utf-8"))
        entry, findings = mod.evaluate(manifest, strict=False)
        report = mod.format_report(entry, findings, strict=False)
        return ["| " + line for line in report.splitlines()]
    except Exception as exc:  # noqa: BLE001 — la sezione non deve rompere lo status
        return [f"| bake: sezione non disponibile ({type(exc).__name__})"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Stato git aggregato repo HAL (read-only)")
    ap.add_argument(
        "--json", action="store_true", help="output JSON (macchine, non umani)"
    )
    ap.add_argument(
        "--root", default=None, help="radice HAL (default: genitore di scripts/)"
    )
    args = ap.parse_args(argv)
    root = Path(args.root).resolve() if args.root else PROJECT_ROOT
    try:
        consumers = _load_consumers(root)
    except (FileNotFoundError, SystemExit) as exc:
        msg = exc if isinstance(exc, str) else getattr(exc, "message", None) or str(exc)
        print(f"ERRORE: lista consumer non caricabile: {msg}", file=sys.stderr)
        return 2
    rows = collect(root, consumers)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False))
    else:
        print(format_rows(rows))
        for line in bake_section():
            print(line)
    offenders = evaluate(rows)
    if offenders:
        print(
            "FENCE PENDENTE (AGENTS.md sporco senza altri file, mai committare il giro a metà): "
            + ", ".join(offenders),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
