#!/usr/bin/env python3
"""Flush di ToDo.md verso CHANGELOG.md nel formato Keep a Changelog.

Uso (dalla root del repo): python3 agents/a-agentzero/scripts/agent-todo.py flush

Sposta in `## [Unreleased]` del CHANGELOG le voci `- [x]` (con le loro
sotto-voci) e quelle della sezione `## Già fatto`, mappando il tag nella
sezione KaC (bug → Fixed, feature → Added, altri → Changed). Le sezioni
`### ...` dentro «Già fatto» fissano la sezione KaC delle voci che contengono.

Contratto di consolidamento (protocollo multi-sessione, worktree-land regola 14):
il flush è una transazione di master/main — su branch slice rifiuta (le voci
`[x]` restano nel ToDo di branch e le porta il merge; `--force` per eccezioni
umane) e scrive sotto il flock cooperativo `agent-commit.lock`, lo stesso di
`agent-commit.sh` e di `agent-worktree.sh land`. Fuori da una repo git le
guardie degradano a no-op (comportamento storico).
"""

from __future__ import annotations

import fcntl
import re
import subprocess
import sys
import time
from pathlib import Path

MAIN_BRANCHES = {"master", "main"}
LOCK_TIMEOUT_DEFAULT_S = 60.0

SECTION_ORDER = ["Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"]
DONE_HEADING = "## Già fatto"
DONE_NOTE = (
    "_(Buffer pre-flush in formato Keep a Changelog: sotto `### Added`, "
    "`### Changed`, `### Fixed` o `### Removed`; `/todo` lo svuota nel CHANGELOG.)_"
)
CHECKED = re.compile(r"^- \[[xX]\] ")
UNCHECKED = re.compile(r"^- \[ \] ")


# HT-062: i tag delle carte stanno sia in forma `#tag` tra backtick sia a
# squadrella [tag] (`[bug]`, `[feature]`, `[docs]`, `[sync:safe]`…). La terza
# alternativa consuma per intero lo span di codice inline, così una menzione
# "[bug]" citata tra backtick resta testo: non è un tag e non va ripulito.
TAG_MARK = re.compile(r"\s*`#(\w+)`|\s*\[([A-Za-z][\w:-]*)\]|`([^`]+)`")


def extract_tags(text: str) -> list[str]:
    """Tag da una riga-cartuccia, in entrambe le forme; ordine di prima
    comparsa, senza duplicati."""
    tags: list[str] = []
    for m in TAG_MARK.finditer(text):
        tag = m.group(1) or m.group(2)
        if tag and tag.lower() not in tags:
            tags.append(tag.lower())
    return tags


def kac_section(tags: list[str]) -> str:
    if "bug" in tags:
        return "Fixed"
    if "feature" in tags:
        return "Added"
    return "Changed"


def clean_title(text: str) -> str:
    """Titolo senza marcatori di tag: `#tag` e [tag] a squadrella; lo span di
    codice inline è una citazione e resta intatto."""
    parts: list[str] = []
    pos = 0
    for m in TAG_MARK.finditer(text):
        if m.group(3) is not None:
            continue  # codice inline: non è un tag, non si tocca
        parts.append(text[pos : m.start()])
        pos = m.end()
    parts.append(text[pos:])
    text = re.sub(r"\s*·\s*P\d+\b", "", "".join(parts))
    return re.sub(r" {2,}", " ", text).strip()


def dedup_key(text: str) -> str:
    """Chiave canonica per il dedup di flush (HT-030).

    Stessa voce riscritta con backtick, spazi, tag senza backtick o puntature
    diverse deve collidere: si normalizza tutto ciò che è formato, non contenuto.
    """
    t = re.sub(r"^-+\s*", "", text.strip())
    t = t.replace("`", "")
    t = re.sub(r"#\w+", "", t)  # tag con o senza backtick
    t = re.sub(r"\[[A-Za-z][\w:-]*\]", "", t)  # tag a squadrella (HT-062)
    t = re.sub(r"·\s*P\d+\b", "", t, flags=re.IGNORECASE)  # priorità
    t = re.sub(r"\s+", " ", t).strip(" .:;,")  # spazi multipli e punteggiatura finale
    return t.casefold()


def make_entry(
    first_line: str, children: list[str], forced: str | None
) -> tuple[str, str]:
    text = CHECKED.sub("", first_line)
    text = re.sub(r"^- ", "", text)
    tags = extract_tags(text)
    title = clean_title(text)
    for child in children:
        # «Esito» è l'etichetta storica; «Risultato» quella semplice (regen 2026-12-19).
        match = re.match(r"^\s+- (?:Esito|Risultato): (.*)$", child)
        if match:
            title = f"{title.rstrip('.')} — {match.group(1).strip()}"
    return forced or kac_section(tags), f"- {title}"


def split_todo(todo: str) -> tuple[str, list[tuple[str, str]]]:
    lines = todo.split("\n")
    kept: list[str] = []
    entries: list[tuple[str, str]] = []
    in_done = False
    forced: str | None = None
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip() == DONE_HEADING:
            in_done, forced = True, None
            kept.extend([line, "", DONE_NOTE])
            i += 1
            continue
        if line.startswith("## ") and in_done:
            in_done = False
            kept.extend(["", line])
            i += 1
            continue
        if in_done:
            if line.startswith("### "):
                name = line[4:].strip()
                forced = name if name in SECTION_ORDER else None
                i += 1
                continue
            if line.startswith("- "):
                children, i = _take_children(lines, i + 1)
                if UNCHECKED.match(line):
                    # HT-061: una carta NON chiusa ([ ]) nel buffer è transito,
                    # non una voce di changelog: resta verbatim coi figli.
                    # make_entry rimuove solo il marker CHECKED, quindi
                    # flushare una [ ] significherebbe portarle "- [ ]" in
                    # CHANGELOG (corruzione). I bullet semplici senza checkbox
                    # (formato Keep a Changelog) restano invece flushabili.
                    kept.append(line)
                    kept.extend(children)
                else:
                    entries.append(make_entry(line, children, forced))
                continue
            i += 1  # righe vuote e nota: rigenerate sopra
            continue
        if CHECKED.match(line):
            children, i = _take_children(lines, i + 1)
            entries.append(make_entry(line, children, None))
            continue
        kept.append(line)
        i += 1
    return "\n".join(kept), entries


def _take_children(lines: list[str], start: int) -> tuple[list[str], int]:
    end = start
    while (
        end < len(lines) and lines[end].startswith((" ", "\t")) and lines[end].strip()
    ):
        end += 1
    return lines[start:end], end


def merge_unreleased(changelog: str, entries: list[tuple[str, str]]) -> str:
    """Merge flushed entries under '## [Unreleased]'.

    Il body della sezione si ferma al prossimo heading di livello 2 DI QUALSIASI
    stile: i repo che usano `## 1.7.0 (data)` (senza parentesi) non devono essere
    swallowati fino a EOF con perdita delle heading di versione (regressione
    2026-10-25). Se la sezione manca, è creata prima della prima release.

    T-F4A10 (recidive 2026-11-30 e 2026-12-07): la ricostruzione è LOSSLESS —
    le righe libere prima della prima `###` restano in testa al body, i blocchi
    duplicati con lo stesso nome vengono FUSI (non sovrascritti da dict), e
    SECTION_ORDER riordina solo le sottosezioni, non il contenuto.
    """
    match = re.search(r"(?m)^## \[Unreleased\][^\n]*\n", changelog)
    if not match:
        block = "## [Unreleased]\n\n"
        first_version = re.search(r"(?m)^## \[?\d", changelog)
        if first_version:
            changelog = (
                changelog[: first_version.start()]
                + block
                + changelog[first_version.start() :]
            )
        else:
            changelog = changelog.rstrip("\n") + "\n\n" + block
        match = re.search(r"(?m)^## \[Unreleased\][^\n]*\n", changelog)
    if match is None:  # non può accadere: il blocco è appena stato inserito
        raise RuntimeError("sezione [Unreleased] non trovata dopo l'inserimento")
    nxt = re.search(r"(?m)^## ", changelog[match.end() :])
    end = match.end() + nxt.start() if nxt else len(changelog)
    body = changelog[match.end() : end]

    parts = re.split(r"(?m)^(### .*)$", body)
    free_head = parts[0]
    order: list[str] = []
    sections: dict[str, list[str]] = {}
    for i in range(1, len(parts), 2):
        name = parts[i][4:].strip()
        content = parts[i + 1] if i + 1 < len(parts) else ""
        if name not in sections:
            order.append(name)
            sections[name] = []
        sections[name].extend(ln for ln in content.split("\n") if ln.strip())

    # Dedup a chiave normalizzata sull'INTERO changelog: una voce già finita in
    # una release o riscritta con formattazione diversa non va riaggiunta (HT-030).
    existing = {dedup_key(ln) for ln in changelog.split("\n") if ln.strip()}
    for section, line in entries:
        if dedup_key(line) in existing:
            continue
        if section not in sections:
            order.append(section)
            sections[section] = []
        sections[section].append(line)
        existing.add(dedup_key(line))

    names = [n for n in SECTION_ORDER if n in sections]
    names += [n for n in order if n not in SECTION_ORDER]
    rebuilt = free_head if free_head.strip() else ""
    for n in names:
        rebuilt += "\n### " + n + "\n\n" + "\n".join(sections[n]) + "\n"
    tail = changelog[end:]
    return changelog[: match.end()] + rebuilt + ("\n" + tail if tail else "")


def _git_out(root: Path, *args: str) -> str | None:
    """Output di un comando git in root, o None se root non è una repo (degrado)."""
    try:
        r = subprocess.run(
            ("git", "-C", str(root), *args),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def _branch(root: Path) -> str | None:
    return _git_out(root, "rev-parse", "--abbrev-ref", "HEAD")


def _common_dir(root: Path) -> Path | None:
    out = _git_out(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(out) if out else None


def flush(
    root: Path = Path("."),
    force: bool = False,
    lock_wait_s: float = LOCK_TIMEOUT_DEFAULT_S,
) -> int:
    branch = _branch(root)
    if branch is not None and branch not in MAIN_BRANCHES and not force:
        print(
            f"agent-todo: flush rifiutato su branch '{branch}' — il consolidamento "
            "[x]→CHANGELOG è transazione di master/main post-land: lascia le voci "
            "chiuse nel ToDo di branch (le porta il merge) e rilancia il flush su "
            "master (--force solo se sai cosa fai)."
        )
        return 2
    if branch is not None:
        cdir = _common_dir(root)
        if cdir is not None:
            with open(cdir / "agent-commit.lock", "a+") as lock_fh:
                deadline = time.monotonic() + max(lock_wait_s, 0.0)
                while True:
                    try:
                        fcntl.flock(lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except OSError:
                        if time.monotonic() >= deadline:
                            print(
                                "agent-todo: agent-commit.lock occupato "
                                "(commit/land di altra sessione in corso) — riprova."
                            )
                            return 3
                        time.sleep(0.1)
                return _flush_body(root)
    return _flush_body(root)


def _flush_body(root: Path) -> int:
    todo_path, log_path = root / "ToDo.md", root / "CHANGELOG.md"
    if not todo_path.exists():
        print("Nessun ToDo.md trovato.")
        return 0
    new_todo, entries = split_todo(todo_path.read_text(encoding="utf-8"))
    if not entries:
        print("Nessun elemento da flushare in CHANGELOG.md.")
        return 0
    if log_path.exists():
        changelog = log_path.read_text(encoding="utf-8")
    else:
        changelog = "# Changelog\n\n## [Unreleased]\n\n"
    merged = merge_unreleased(changelog, entries)
    log_path.write_text(merged, encoding="utf-8")
    todo_path.write_text(new_todo.rstrip("\n") + "\n", encoding="utf-8")
    print(f"Flushate {len(entries)} voci in CHANGELOG.md.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "flush":
        sys.exit(flush(force="--force" in sys.argv))
    print("Usage: python3 agents/a-agentzero/scripts/agent-todo.py flush [--force]")
    sys.exit(2)
