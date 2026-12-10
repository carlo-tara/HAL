#!/usr/bin/env python3
"""skill-draft.py — bozza SKILL.md deterministica da una CLI (stdlib-only, zero LLM).

Fase 6.5 distillata da HKUDS/CLI-Anything (Apache-2.0,
https://github.com/HKUDS/CLI-Anything): lì lo scheletro nasce dai metadati
Click dell'harness; qui l'input è l'OUTPUT di `--help` (Click o argparse),
quindi il generatore vale per qualsiasi CLI. Il draft è un punto di partenza
deterministico: description (contratto del trigger), prerequisiti ed esempi
restano lavoro umano/System 2 — le sezioni TODO nel body lo dichiarano.

Uso:
    skill-draft.py --out <SKILL.md> --command <cli> [args...]
    skill-draft.py --out <SKILL.md> --help-file <file>

Nota d'ordine: `--command` consuma tutto il resto di argv ⇒ DEVE essere
l'ultimo flag (il delegante MCP costruisce l'argv in quest'ordine).

Uscita (L1 «Output compatto»): riga sintetica su stdout + draft su file.
Exit: 0 OK · 2 errore d'uso · 3 target fallito (comando assente, `--help`
con exit≠0, help vuoto/irricevibile). Nessun timestamp nel draft: stesso
input ⇒ stessi byte (idempotente, gate-friendly).
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

NAME_MAX = 64
DETAIL_MAX = 1200
CMD_HEADERS = {"commands", "subcommands"}
OPT_HEADERS = {"options", "optional arguments"}
POS_HEADERS = {"positional arguments"}
_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _slug(text: str) -> str:
    """Nome skill a spec Agent Skills: [a-z0-9-], ≤64, deterministico."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:NAME_MAX].rstrip("-")


def _read_help(args: argparse.Namespace) -> tuple[str, str]:
    """(testo help, stringa sorgente) da `--command` (subprocess) o `--help-file`."""
    if args.help_file:
        path = Path(args.help_file)
        if not path.is_file():
            raise SystemExit(f"skill-draft: help-file assente: {path}")
        return path.read_text(encoding="utf-8", errors="replace"), str(path)
    argv = list(args.command or [])
    if not argv:
        raise SystemExit(
            "skill-draft: richiesto --command <cli...> oppure --help-file <file>"
        )
    if shutil.which(argv[0]) is None and not Path(argv[0]).exists():
        raise SystemExit(f"skill-draft: comando non trovato: {argv[0]}")
    try:
        # argv senza shell: fiducia nel chiamante (canone CLI HAL, come test_run)
        proc = subprocess.run(
            [*argv, "--help"],
            capture_output=True,
            text=True,
            timeout=args.timeout,
            cwd=args.cwd or None,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise SystemExit(
            f"skill-draft: timeout ({args.timeout}s) su `{' '.join(argv)} --help`"
        ) from None
    except OSError as exc:
        raise SystemExit(f"skill-draft: esecuzione fallita: {exc}") from None
    text = (proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")
    if proc.returncode != 0 or not text.strip():
        raise SystemExit(
            f"skill-draft: `{' '.join(argv)} --help` exit={proc.returncode}, "
            f"chars={len(text)} — la CLI non è agent-native (help mancante)"
        )
    return text, " ".join(argv)


def _header(line: str) -> str | None:
    m = re.fullmatch(r"([A-Za-z][A-Za-z ()/,-]*):\s*", line.strip())
    return m.group(1).lower() if m else None


def parse_help(text: str) -> dict:
    """Estrazione deterministica di prog/description/comandi/opzioni da `--help`.

    Formati coperti: Click (`Commands:` / `Options:`), argparse con subparsers
    (`positional arguments:` + riga `{a, b, c}`) e opzioni `--flag`. Nessuna
    inferenza: sezioni sconosciute → ignorate.
    """
    lines = text.splitlines()
    prog = ""
    usage = ""
    for line in lines:
        if re.match(r"^\s*[Uu]sage:", line):
            usage = line.strip()
            for tok in usage.split()[1:]:
                if not tok.startswith(("[", "<", "-")):
                    prog = tok
                    break
            break

    commands: dict[str, str] = {}
    options: dict[str, str] = {}
    desc_lines: list[str] = []
    section = "intro"
    for line in lines:
        stripped = line.strip()
        header = _header(line) if line[:1] not in (" ", "\t") else None
        if header is not None:
            if header in CMD_HEADERS:
                section = "commands"
            elif header in POS_HEADERS:
                section = "positional"
            elif header in OPT_HEADERS:
                section = "options"
            else:
                section = "other"
            continue
        if section == "intro":
            if stripped and not stripped.lower().startswith("usage:"):
                desc_lines.append(stripped)
            continue
        m_brace = re.match(r"^\s{2,}\{([^{}]+)\}(\s\s+(.*))?$", line)
        if m_brace and section in ("positional", "commands"):
            # argparse con subparsers: l'elenco `{a, b, c}` elenca i comandi
            for n in (x.strip() for x in m_brace.group(1).split(",")):
                if n:
                    commands.setdefault(n, (m_brace.group(3) or "").strip())
            if section == "positional":
                section = "commands"
            continue
        m_row = re.match(r"^\s{2,}(.+?)\s\s+(.+)$", line)
        if not m_row:
            continue
        token, help_text = m_row.group(1).strip(), m_row.group(2).strip()
        if section == "commands":
            if " " not in token and not token.startswith(("-", "{")):
                if token in commands:
                    if not commands[token]:
                        commands[token] = help_text
                else:
                    commands[token] = help_text
        elif section == "options":
            if token.startswith("-"):
                flags = re.findall(r"--[A-Za-z0-9][A-Za-z0-9-]*", token)
                if flags:
                    options.setdefault(f"--{flags[0].lstrip('-')}", help_text)
            # righe senza `-` sotto "options:" non sono flag: ignora
    description = desc_lines[0] if desc_lines else ""
    return {
        "prog": prog,
        "usage": usage,
        "description": description,
        "commands": list(commands.items()),
        "options": list(options.items()),
    }


def render_draft(
    parsed: dict, *, name: str, title: str, description: str, version: str, source: str
) -> str:
    """SKILL.md (frontmatter Agent-Skills + tabelle) — nessun timestamp."""
    out: list[str] = [
        "---",
        f"name: {name}",
        "description: >-",
        f"  {description}",
        f"version: {version}",
        "---",
        "",
        f"# {title}",
        "",
        f"> Bozza generata da `skill-draft.py` da `{source}`. Da rifinire: "
        "description (contratto del trigger), prerequisiti, esempi reali, "
        "guidance per agenti. Non promuovere senza QA (skill-creator).",
        "",
        "## Scopo",
        "",
        parsed["description"] or description,
        "",
        "## Uso base",
        "",
        "```",
        parsed["usage"] or f"TODO: riga d'uso di `{parsed['prog'] or name}`",
        "```",
        "",
    ]
    if parsed["commands"]:
        out += ["## Comandi", "", "| comando | descrizione |", "| --- | --- |"]
        out += [f"| `{n}` | {h} |" for n, h in parsed["commands"]]
        out.append("")
    else:
        out += [
            "## Comandi",
            "",
            "Nessun gruppo di sottocomandi rilevato nel `--help`: CLI a "
            "opzioni piatte o help non standard — documentare la sintassi "
            "reale qui.",
            "",
        ]
    if parsed["options"]:
        out += ["## Flag principali", "", "| flag | descrizione |", "| --- | --- |"]
        out += [f"| `{f}` | {h} |" for f, h in parsed["options"]]
        out.append("")
    out += [
        "## TODO (prima della promozione)",
        "",
        "- [ ] Prerequisiti/installazione e backend richiesti "
        "(la CLI è un'interfaccia al software, non un rimpiazzo)",
        "- [ ] Modalità macchina: documentare `--json` (o equivalente) e il formato di output",
        "- [ ] 2-3 esempi end-to-end con output VERIFICATO "
        "(magic bytes/struttura, non solo exit 0)",
        "- [ ] Gestione errori: exit code e come l'agente deve auto-correggersi",
        "- [ ] QA statica della skill + eval del trigger",
        "",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="skill-draft")
    parser.add_argument(
        "--command",
        nargs=argparse.REMAINDER,
        help="argv della CLI target (deve essere l'ultimo flag: consuma il resto)",
    )
    parser.add_argument(
        "--help-file", help="file con output di --help già catturato (offline)"
    )
    parser.add_argument(
        "--out", required=True, help="file SKILL.md del draft (sovrascritto)"
    )
    parser.add_argument(
        "--name", help="override nome skill (default: programma sanificato)"
    )
    parser.add_argument("--description", help="override description del frontmatter")
    parser.add_argument("--title", help="override titolo H1 (default: nome)")
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--cwd", help="directory di lavoro per l'esecuzione della CLI")
    parser.add_argument("--timeout", type=int, default=30)
    # split manuale di --command: REMAINDER di argparse è position-sensitive e
    # il delegante MCP mette le opzioni prima del target ⇒ tutto ciò che segue
    # il primo --command è argv della CLI target (--command per ultimo)
    raw = list(sys.argv[1:] if argv is None else argv)
    cmd_args: list[str] = []
    if "--command" in raw:
        i = raw.index("--command")
        cmd_args = raw[i + 1 :]
        raw = raw[:i]
    try:
        args = parser.parse_args(raw)
    except SystemExit:
        return 2  # argparse usa exit 2: coerente con la nostra semantica d'uso
    args.command = cmd_args or None

    if args.command and args.help_file:
        print("skill-draft: --command e --help-file sono alternativi", file=sys.stderr)
        return 2
    if not args.command and not args.help_file:
        print(
            "skill-draft: richiesto --command <cli...> oppure --help-file <file>",
            file=sys.stderr,
        )
        return 2
    if not args.out.strip():
        print("skill-draft: --out vuoto", file=sys.stderr)
        return 2

    try:
        text, source = _read_help(args)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 3

    parsed = parse_help(text)
    if not parsed["prog"] and not parsed["commands"] and not parsed["options"]:
        print(
            f"skill-draft: help irricevibile da {source} "
            "(nessun prog/comando/opzione)",
            file=sys.stderr,
        )
        return 3

    name = (args.name or _slug(parsed["prog"] or Path(source).stem)).strip()
    if not name or not _NAME_RE.match(name):
        print(f"skill-draft: nome non valido/sanificabile: {name!r}", file=sys.stderr)
        return 2
    description = (
        args.description
        or parsed["description"]
        or (
            f"TODO: {name} — CLI per agenti (bozza skill-draft: descrivere quando usarla)"
        )
    )
    draft = render_draft(
        parsed,
        name=name,
        title=args.title or name,
        description=description,
        version=args.version,
        source=source,
    )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(draft, encoding="utf-8")

    print(
        f"SKILL-DRAFT name={name} prog={parsed['prog'] or '—'} "
        f"commands={len(parsed['commands'])} options={len(parsed['options'])} "
        f"out={out_path} bytes={len(draft)}"
    )
    names = ", ".join(n for n, _ in parsed["commands"]) if parsed["commands"] else "—"
    print(f"commands: {names}"[:DETAIL_MAX])
    return 0


if __name__ == "__main__":
    sys.exit(main())
