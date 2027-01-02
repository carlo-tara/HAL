#!/usr/bin/env python3
r"""P1.3 — `/learn !` osserva: consolidate append-only → osservazioni con evidenza.

Motivazione (promossa dal modello Observations di Hindsight, MIT): il registro
`session-learnings.md` è append-only e non interrogato — lo stesso apprendimento
ricomparisce come voce nuova a ogni sessione. Qui i bullets diventano
**osservazioni**: credenze deduplicate con `proof_count` e fonti, *raffinate non
sovrascritte* (rifinitura: la credenza corrente è l'ultima, la precedente resta
in `history`).

Deterministica e pura (stdlib): parsing del markdown del registro, similarità
Jaccard sui token foldati (case/accenti) ≥ soglia → stessa osservazione.
Zero LLM, zero rete, zero scritture oltre ai due output.

Uso:
    python3 learn_consolidate.py --log agents/session-learnings.md \
        --out agents/observations.jsonl --render agents/OBSERVATIONS.md [--stats]

Formato input (canone /learn !): sezioni `## [AAAA-MM-GG] sessione — /learn !`,
sottosezioni `### <area>`, bullet `- testo · Pn · \`#tag\`` (priorità/tag
opzionali; `(nessuno)` ignorato).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from datetime import UTC, datetime
from pathlib import Path

_SECTION_RE = re.compile(r"^##\s+\[(\d{4}-\d{2}-\d{2})\]\s+(.+?)\s*[—-]\s*/learn", re.MULTILINE)
_AREA_RE = re.compile(r"^###\s+(.+)$", re.MULTILINE)
_BULLET_RE = re.compile(r"^-\s+(.+)$", re.MULTILINE)
_STRUCT_LINE_RE = re.compile(r"^(?:#{1,6}\s|-\s)")
_META_RE = re.compile(r"·\s*(P\d)\b")
_TAG_RE = re.compile(r"`#([\w:.-]+)`|(?<!\w)#([\w:.-]+)")
_STOP = {
    "a", "ad", "al", "alla", "alle", "dei", "del", "della", "delle", "di", "e",
    "ed", "in", "il", "la", "le", "lo", "nei", "nel", "nella", "o", "od", "per",
    "su", "tra", "un", "una", "uno", "the", "of", "and", "to", "is", "è",
}
_DEFAULT_SIM = 0.55
_HISTORY_KEEP = 2


def _fold(text: str) -> str:
    norm = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in norm if unicodedata.category(c) != "Mn")


def _tokens(text: str) -> frozenset[str]:
    return frozenset(
        t for t in re.findall(r"\w+", _fold(text)) if len(t) > 1 and t not in _STOP
    )


def parse_log(path: Path) -> list[dict]:
    """ bullets → entry {date, session, area, text, priority, tags} """
    raw = path.read_text(encoding="utf-8", errors="replace")
    entries: list[dict] = []
    sections = list(_SECTION_RE.finditer(raw))
    for i, m in enumerate(sections):
        start = m.end()
        end = sections[i + 1].start() if i + 1 < len(sections) else len(raw)
        block = raw[start:end]
        date, session = m.group(1), m.group(2).strip(" —-")
        area = "HAL"
        area_pos = [(x.start(), x.group(1).strip()) for x in _AREA_RE.finditer(block)]
        for b in _BULLET_RE.finditer(block):
            pos = b.start()
            for apos, name in area_pos:
                if apos < pos:
                    area = name
            text = b.group(1).strip()
            # HT-104: aggrega le continuation lines (non blank, non header, non
            # bullet nuovo); i bullet multi-riga venivano troncati alla 1a riga.
            cpos = block.find("\n", b.end())
            cpos = len(block) if cpos == -1 else cpos + 1
            while cpos < len(block):
                nl = block.find("\n", cpos)
                line = block[cpos:] if nl == -1 else block[cpos:nl]
                cpos = len(block) if nl == -1 else nl + 1
                stripped = line.strip()
                if not stripped or _STRUCT_LINE_RE.match(line):
                    break
                text = f"{text} {stripped}"
            if not text or text.startswith("(nessuno"):
                continue
            pm = _META_RE.search(text)
            tags = [g1 or g2 for g1, g2 in _TAG_RE.findall(text)]
            body = _META_RE.sub("", text)
            body = re.sub(r"·?\s*`?#[\w:.-]+`?\s*", "", body).strip(" ·")
            entries.append(
                {
                    "date": date,
                    "session": session,
                    "area": area,
                    "text": body,
                    "priority": pm.group(1) if pm else "",
                    "tags": tags,
                }
            )
    return entries


def _similarity(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def consolidate(
    entries: list[dict], sim: float = _DEFAULT_SIM
) -> list[dict]:
    """entries cronologici → osservazioni correnti (refined, not overwritten)."""
    obs: list[dict] = []
    for e in entries:
        best = None
        best_sim = 0.0
        for o in obs:
            if o["area"] != e["area"]:
                continue
            s = _similarity(o["belief"], e["text"])
            if s > best_sim:
                best, best_sim = o, s
        if best is not None and best_sim >= sim:
            if best["belief"] != e["text"]:
                hist = best["history"][-(_HISTORY_KEEP - 1):]
                hist.append({"belief": best["belief"], "date": best["last_seen"]})
                best["history"] = hist[-_HISTORY_KEEP:]
                best["belief"] = e["text"]
                best["revisions"] += 1
            best["proof_count"] += 1
            best["last_seen"] = max(best["last_seen"], e["date"])
            best["first_seen"] = min(best["first_seen"], e["date"])
            best["sources"].append(e["session"])
            if e["priority"]:
                cur = int(best["priority"][1:]) if best["priority"] else 99
                new = int(e["priority"][1:])
                if new < cur:
                    best["priority"] = e["priority"]
            best["tags"] = sorted(set(best["tags"]) | set(e["tags"]))
        else:
            obs.append(
                {
                    "id": f"OBS-{len(obs) + 1:03d}",
                    "area": e["area"],
                    "belief": e["text"],
                    "priority": e["priority"],
                    "tags": sorted(set(e["tags"])),
                    "first_seen": e["date"],
                    "last_seen": e["date"],
                    "proof_count": 1,
                    "revisions": 0,
                    "sources": [e["session"]],
                    "history": [],
                }
            )
    obs.sort(key=lambda o: (-o["proof_count"], o["last_seen"], o["belief"]))
    for n, o in enumerate(obs, 1):
        o["id"] = f"OBS-{n:03d}"
    return obs


def render_markdown(obs: list[dict], log_name: str) -> str:
    stamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Osservazioni consolidate — HAL",
        "",
        f"> GENERATA da `learn_consolidate.py` su `{log_name}` · {stamp} — non editare a",
        "> mano: la fonte è il registro; rigenerare con `/learn !` o CLI.",
        "",
        "| id | credenza | prove | P | ultimo |",
        "| -- | -------- | ----- | - | ------ |",
    ]
    for o in obs:
        belief = o["belief"].replace("|", "\\|")
        lines.append(
            f"| {o['id']} | {belief} | {o['proof_count']} | "
            f"{o['priority'] or '—'} | {o['last_seen']} |"
        )
    for o in obs:
        lines += [
            "",
            f"## {o['id']} · {o['area']}",
            "",
            f"- **Credenza:** {o['belief']}",
            f"- **Prove:** {o['proof_count']}"
            + (f" · revisioni: {o['revisions']}" if o["revisions"] else ""),
            f"- **Fonti:** {', '.join(o['sources'])}",
            f"- **Tag:** {', '.join('#' + t for t in o['tags']) or '—'}",
            f"- **Cycle:** prima {o['first_seen']} · ultimo {o['last_seen']}",
        ]
        for h in o["history"]:
            lines.append(f"- _precedente:_ {h['belief']} ({h['date']})")
    return "\n".join(lines) + "\n"


def _write_atomic(path: Path, content: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    root_default = Path(__file__).resolve().parents[2]
    ap.add_argument("--log", default=str(root_default / "session-learnings.md"))
    ap.add_argument("--out", default=str(root_default / "observations.jsonl"))
    ap.add_argument("--render", default=str(root_default / "OBSERVATIONS.md"))
    ap.add_argument("--sim", type=float, default=_DEFAULT_SIM)
    ap.add_argument("--stats", action="store_true", help="solo contatori, nessuna scrittura")
    args = ap.parse_args(argv)

    log = Path(args.log)
    if not log.is_file():
        print(f"registro assente: {log} (nessuna osservazione)", file=sys.stderr)
        return 2
    entries = parse_log(log)
    obs = consolidate(entries, sim=args.sim)
    if args.stats:
        print(
            json.dumps(
                {
                    "log": str(log),
                    "entries": len(entries),
                    "observations": len(obs),
                    "multi_proof": sum(1 for o in obs if o["proof_count"] > 1),
                },
                ensure_ascii=False,
            )
        )
        return 0
    _write_atomic(Path(args.out), "".join(
        json.dumps(o, ensure_ascii=False, sort_keys=True) + "\n" for o in obs
    ))
    _write_atomic(Path(args.render), render_markdown(obs, log.name))
    print(
        f"consolidate: {len(entries)} voci → {len(obs)} osservazioni "
        f"({sum(1 for o in obs if o['proof_count'] > 1)} con prove ≥2)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
