#!/usr/bin/env python3
"""HT-025 — /learn > preflight: trasforma il registro apprendimenti in checklist.

Il registro (schema `SL-MMDD-NN` con campi `stato:`/`sev:`, interiorizzato da
InnerCircle 2026-11-30 e promosso nel canone il 2026-12-09 per decisione owner)
è un log a posteriori: le regole arrivano nel changelog, dopo i pitfall. Questo
generatore lo converte in filtro System 1 pre-sessione — lettura deterministica,
zero rete, zero scritture.

Sezioni generate:
- «Loop aperti»      → voci stato:aperta (con sev, bridge al ToDo del consumer)
- «Recidive»         → stato:canone con tag harness/sync:safe (pitfall tool)
- «Canone per track» → stato:canone grouped by primo tag, data più recente prima
- «Archivi»          → contatori di stato:superato/volatile (ponte alle § del
  registro; i record archiviati veri stanno in fondo al file)

Path del registro, in ordine di risoluzione: --registry, env
HAL_SESSION_LEARNINGS, `product/session-learnings.md` relativo alla cwd
(default consumer). Registro mancante o senza voci SL: exit 2, mai green
silenzioso.

Uso:
    python3 learn_preflight.py [--registry PATH] [--max N]
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

DEFAULT_REGISTRY = Path("product") / "session-learnings.md"
REGISTRY_ENV = "HAL_SESSION_LEARNINGS"
HARNESS_TAGS = ("harness", "sync:safe")

ENTRY = re.compile(r"^- \*\*(SL-\d{4}-\d{2}) · (.*?)\*\*(.*)$")
STATO = re.compile(r"stato:(\w+)")
SEV = re.compile(r"sev:(\S+)")
# Tag minuscoli senza parentesi tonda dopo (esclude i link markdown [x](url)
# e le prove maiuscole come `[E]`).
TAG = re.compile(r"\[([a-z0-9][a-z0-9:_-]*)\](?!\()")
BODY = re.compile(r"sev:\S+\s+—\s+(.*)")


def _date_key(entry_id: str) -> tuple[int, int]:
    _, mmdd = entry_id.split("-", 1)
    month, day = mmdd.split("-")
    return int(month), int(day)


def _first_sentence(body: str, limit: int = 140) -> str:
    body = body.strip()
    for sep in (". ", "; "):
        idx = body.find(sep)
        if 0 < idx:
            body = body[: idx + 1]
            break
    body = TAG.sub("", body).strip()
    return body[: limit - 1] + "…" if len(body) > limit else body


def parse_entries(text: str) -> list[dict]:
    """Voci `SL-MMDD-NN` del registro: id, title, stato, sev, tags, summary."""
    entries: list[dict] = []
    for line in text.splitlines():
        m = ENTRY.match(line)
        if not m:
            continue
        entry_id, title, rest = m.groups()
        corpo = BODY.search(rest)
        stato_m = STATO.search(rest)
        sev_m = SEV.search(rest)
        entries.append(
            {
                "id": entry_id,
                "title": title.strip(),
                "stato": stato_m.group(1) if stato_m else "",
                "sev": sev_m.group(1) if sev_m else "",
                "tags": TAG.findall(rest),
                "summary": _first_sentence(corpo.group(1) if corpo else rest),
            }
        )
    return entries


def _render_item(entry: dict, *, with_summary: bool = True) -> str:
    meta = (
        f"({entry['id']} · sev:{entry['sev']})" if entry["sev"] else f"({entry['id']})"
    )
    line = f"- [ ] {entry['title']} {meta}"
    if with_summary and entry["summary"]:
        line += f" — {entry['summary']}"
    return line


def build_preflight(entries: list[dict], source: str, *, max_items: int = 0) -> str:
    """Checklist markdown; `max_items` limita le righe `- [ ]` complessive."""
    budget = max_items if max_items > 0 else float("inf")
    count = 0

    def take(items: list[str]) -> list[str]:
        nonlocal count
        kept = []
        for line in items:
            if count >= budget:
                break
            kept.append(line)
            count += 1
        return kept

    aperti = [e for e in entries if e["stato"] == "aperta"]
    canone = [e for e in entries if e["stato"] == "canone"]
    recidive = [e for e in canone if set(e["tags"]) & set(HARNESS_TAGS)]
    tracks: dict[str, list[dict]] = {}
    for entry in canone:
        if entry in recidive:
            continue
        track = next((t for t in entry["tags"] if t), "general")
        tracks.setdefault(track, []).append(entry)
    for group in tracks.values():
        group.sort(key=lambda e: _date_key(e["id"]), reverse=True)
    ordered_tracks = sorted(
        tracks.items(),
        key=lambda kv: max(_date_key(e["id"]) for e in kv[1]),
        reverse=True,
    )

    out: list[str] = [
        "# Preflight sessione — registro apprendimenti",
        "",
        f"Registro: `{source}` ({len(entries)} voci SL). Da scorrere PRIMA di",
        "lavorare; ogni voce rimanda al registro per il corpo. Generato da",
        "`agents/a-agentzero/scripts/learn_preflight.py` (`/learn >`).",
        "",
        "## Loop aperti",
        "",
    ]
    if aperti:
        out += take(
            [
                _render_item(e)
                for e in sorted(aperti, key=lambda e: _date_key(e["id"]), reverse=True)
            ]
        )
    else:
        out.append("- (nessun loop aperto nel registro)")

    if recidive:
        out += [
            "",
            "## Recidive tool/ambiente",
            "",
        ]
        out += take(
            [
                _render_item(e)
                for e in sorted(
                    recidive, key=lambda e: _date_key(e["id"]), reverse=True
                )
            ]
        )

    if ordered_tracks:
        out += ["", "## Canone per track", ""]
        for track, group in ordered_tracks:
            if count >= budget:
                break
            out.append(f"### {track}")
            out.append("")
            out += take([_render_item(e, with_summary=False) for e in group])
            out.append("")

    superati = sum(1 for e in entries if e["stato"] == "superato")
    volatili = sum(1 for e in entries if e["stato"] == "volatile")
    out += [
        "## Archivi",
        "",
        f"- {superati} Superati · {volatili} Fatti volatili — valori sostituiti:",
        "  non riapplicarli; i record stanno nelle § omonime in fondo al registro.",
        "",
    ]
    return "\n".join(out)


def resolve_registry(argv_registry: str | None) -> Path:
    if argv_registry:
        return Path(argv_registry)
    env = os.environ.get(REGISTRY_ENV, "").strip()
    if env:
        return Path(env)
    return Path.cwd() / DEFAULT_REGISTRY


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--registry", default=None, help="path del registro SL-MMDD-NN")
    parser.add_argument(
        "--max", type=int, default=0, help="max righe checklist (0 = tutte)"
    )
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    path = resolve_registry(args.registry)
    if not path.is_file():
        print(
            f"registro mancante: {path} (--registry o env {REGISTRY_ENV})",
            file=sys.stderr,
        )
        return 2
    entries = parse_entries(path.read_text(encoding="utf-8"))
    if not entries:
        print(
            f"nessuna voce SL-MMDD-NN in {path}: schema non riconosciuto",
            file=sys.stderr,
        )
        return 2
    print(build_preflight(entries, str(path), max_items=args.max))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
