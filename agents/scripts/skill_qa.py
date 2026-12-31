#!/usr/bin/env python3
"""skill_qa.py — QA deterministica dei bundle SKILL.md del canone HAL.

Distillato da anthropics/skills `skill-creator` (Apache 2.0, pin:
a-agentzero/references/anthropic-skills-source.md): la parte misurabile
senza LLM (struttura, description, legami) vive qui; la parte che richiede
ragionamento (eval del trigger con/senza skill) vive in
`a-agentzero/skill-creator/references/eval-protocol.md`.

Controlli (FAIL = canone violato, WARN = da rivedere):
  FAIL frontmatter: name mancante/non kebab/non == dir; version mancante;
       extends senza extends-version; description mancante.
  FAIL description degli agenti a-*: senza prefisso "Reason why:" (per le
       skill figlie/utility è WARN: il canone ammette learn/sync senza).
  FAIL voci `competencies:` che non risolvono come directory.
  FAIL link relativi in SKILL.md che non risolvono.
  WARN description > 1200 char (trigger meno precisi) o < 80.
  WARN corpo > 500 righe (serve un altro livello di gerarchia).
  WARN description senza indizi d'uso ("usa … per|Invocabile|Trigger") — solo
       per skill invocabili dal catalogo: le competency sono instradate dal
       padre (sezione «Competenze integrate»), il root L0 è ereditato non invocato,
       i comandi slash (learn/sync) hanno il trigger esplicito nel nome.

Uso: python3 skill_qa.py [--json] [path ...]   (default: tutti gli SKILL.md del canone)
Exit: 0 = nessun FAIL, 1 = FAIL, 2 = argomento/uso errato.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
SKIP_DIRS = {"vendor", ".git", "__pycache__", ".tools", "node_modules"}
DESC_MAX, DESC_MIN, BODY_MAX_LINES = 1200, 80, 500
# Regole core Agent Skills (HT-042): limite name 64, description 1024.
NAME_MAX = 64
DESC_SPEC_MAX = 1024
# Skill che usano intenzionalmente '<' '>' nella description (elenco); derogate.
ANGLE_WAIVED = {"learn", "sync"}
USAGE_RE = re.compile(
    r"(usa(?:re|ndo|ta|ti)?(?:\s+\w+){0,3}\s+per\b|usare\b|invocabile|invocare|trigger"
    r"|use for|when to use|usato per)",
    re.IGNORECASE,
)


def parse_frontmatter(text: str) -> dict:
    """Estrae il frontmatter YAML semplice (scalar + block scalars + lista `competencies:`)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fm: dict = {}
    i = 1
    current_key = None
    while i < len(lines):
        line = lines[i]
        if line.strip() == "---":
            break
        m = re.match(r"^([A-Za-z0-9_-]+):(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            current_key = key
            if val in (">-", ">", "|", "|-"):
                buf = []
                i += 1
                while i < len(lines):
                    nxt = lines[i]
                    if nxt.strip() == "---" or re.match(r"^[A-Za-z0-9_-]+:", nxt):
                        break
                    buf.append(nxt.strip())
                    i += 1
                fm[key] = " ".join(buf)
                current_key = None
                continue
            fm[key] = val.strip('"')
        elif current_key == "competencies" and line.strip().startswith("- "):
            fm.setdefault("competencies_list", []).append(line.strip()[2:].strip())
        i += 1
    return fm


def skill_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for pattern in (
        "a-*/SKILL.md",
        "a-*/*/SKILL.md",
        "a-*/competencies/*/SKILL.md",
        "project-skills/*/SKILL.md",
        "*/SKILL.md",
    ):
        for p in sorted(root.glob(pattern)):
            if SKIP_DIRS & set(p.parts):
                continue
            if p not in found:
                found.append(p)
    return found


def check(path: Path, root: Path) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    text = path.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    name = fm.get("name", "")
    version = fm.get("version", "")
    desc = fm.get("description", "")
    kind = fm.get("kind", "")
    is_competency = kind == "competency"

    if not name:
        fails.append("name mancante")
    elif not NAME_RE.match(name):
        fails.append(f"name non kebab-case: {name!r}")
    elif name != path.parent.name:
        fails.append(f"name {name!r} != directory {path.parent.name!r}")
    if name and len(name) > NAME_MAX:
        fails.append(f"name {len(name)} char > {NAME_MAX} (Agent Skills core)")
    if not version:
        fails.append("version mancante")
    if fm.get("extends") and not fm.get("extends-version"):
        fails.append("extends senza extends-version")
    if not desc:
        fails.append("description mancante")
    else:
        if len(desc) > DESC_SPEC_MAX:
            fails.append(
                f"description {len(desc)} char > {DESC_SPEC_MAX} (Agent Skills core)"
            )
        elif len(desc) > DESC_MAX:
            warns.append(
                f"description {len(desc)} char > {DESC_MAX} (trigger meno preciso)"
            )
        if ("<" in desc or ">" in desc) and name not in ANGLE_WAIVED:
            fails.append("description con < o > (Agent Skills core)")
        if not is_competency and len(desc) < DESC_MIN:
            warns.append(f"description {len(desc)} char < {DESC_MIN}")
        if not desc.startswith("Reason why:") and not is_competency:
            if name.startswith("a-"):
                fails.append(
                    "agente a-* senza prefisso 'Reason why:' nella description"
                )
            elif name not in ("learn", "sync"):
                # learn/sync: comandi L0 pubblicati, il canone li ammette senza
                warns.append(
                    "skill senza 'Reason why:' (obbligatorio solo per gli agenti a-*)"
                )
        if (
            not is_competency
            and name not in ("a-agentzero", "learn", "sync")
            and not USAGE_RE.search(desc)
        ):  # comandi slash = trigger esplicito
            warns.append("description senza indizi d'uso (Usa per/Invocabile/Trigger)")

    body = text.split("---", 2)[2] if text.count("---") >= 2 else text
    body_lines = len(body.splitlines())
    if body_lines > BODY_MAX_LINES:
        warns.append(
            f"corpo {body_lines} righe > {BODY_MAX_LINES}: serve un livello in più di references/"
        )

    for comp in fm.get("competencies_list", []):
        candidates = (
            path.parent / comp,
            path.parent / "competencies" / comp,
            root / comp,
            root / "project-skills" / comp,
        )
        if not any(c.is_dir() for c in candidates):
            fails.append(f"competenza dichiarata assente: {comp}")

    for m in LINK_RE.finditer(body):
        href = m.group(2)
        if href.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = (path.parent / href.split("#")[0]).resolve()
        if not target.exists():
            fails.append(f"link rotto: {href}")

    return fails, warns


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    paths = [a for a in argv if not a.startswith("--")]
    root = Path(__file__).resolve().parent.parent
    files = [Path(p) for p in paths] if paths else skill_files(root)
    results = []
    n_fail = n_warn = 0
    for f in files:
        if not f.exists():
            print(f"FAIL {f}: file assente")
            n_fail += 1
            continue
        if f.is_dir():
            print(f"FAIL {f}: directory, servire un file SKILL.md")
            n_fail += 1
            continue
        fails, warns = check(f, root)
        n_fail += len(fails)
        n_warn += len(warns)
        rel = str(f.relative_to(root)) if f.is_relative_to(root) else str(f)
        results.append(
            {
                "file": rel,
                "name": parse_frontmatter(f.read_text(encoding="utf-8")).get(
                    "name", ""
                ),
                "fails": fails,
                "warns": warns,
            }
        )
        if not as_json:
            status = "FAIL" if fails else ("WARN" if warns else "OK")
            print(f"{status:4} {rel}")
            for x in fails + warns:
                print(f"     - {x}")
    if as_json:
        print(
            json.dumps(
                {
                    "files": len(files),
                    "fails": n_fail,
                    "warns": n_warn,
                    "results": results,
                },
                ensure_ascii=False,
                indent=1,
            )
        )
    else:
        print(f"\nskill_qa: {len(files)} file, {n_fail} FAIL, {n_warn} WARN")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
