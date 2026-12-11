#!/usr/bin/env python3
"""P1.5 — generate_docs_skill.py: la registry MCP come skill generata.

Pattern Hindsight (MIT, `scripts/generate-docs-skill.sh` → `skills/hindsight-docs`):
la documentazione vive dove nasce (qui `docs/mcp-endpoints.json` +
`docs/mcp-http.md`) e una skill generata la espone agli agenti — drift 0, come
già vale per i wrapper dei comandi L0.

Output: `agents/project-skills/hal-docs/SKILL.md` (frontmatter incluso). Il
render è DETERMINISTICO (nessun timestamp): due rigenerazioni a registro
invariato producono lo stesso byte, quindi `--check` è un gate CI affidabile.

Uso:
    python3 scripts/generate_docs_skill.py            # scrive
    python3 scripts/generate_docs_skill.py --check    # drift → exit 1
    python3 scripts/generate_docs_skill.py --out F    # render di prova
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_REGISTRY = REPO / "docs" / "mcp-endpoints.json"
DEFAULT_OUT = REPO / "agents" / "project-skills" / "hal-docs" / "SKILL.md"

_VERSION = "1.0.1"
_DESC = (
    "Reason why: endpoint, auth, tool e policy di esposizione degli MCP HAL "
    "vivono in docs/mcp-endpoints.json e docs/mcp-http.md, ma l'agente che non "
    "li conosce a memoria spreca turni a cercarli. Registro MCP del canone come "
    "skill interrogabile: servizi, when_to_use, tool, porte, auth env, "
    "proxy_deny, profilo, telemetria. Skill generata: mai editare a mano. "
    "Usare per: scoprire un MCP del canone, chiamarlo con purpose dichiarato, "
    "leggerne il report di telemetria."
)


def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def render(reg: dict) -> str:
    client = reg.get("client") or {}
    stack = reg.get("stack") or {}
    services = reg.get("services") or []
    lines: list[str] = [
        "---",
        "name: hal-docs",
        f"version: {_VERSION}",
        "description: >-",
        f"  {_DESC}",
        "---",
        "",
        "# hal-docs — registro MCP HAL (skill generata)",
        "",
        "> GENERATA da `scripts/generate_docs_skill.py` su "
        "`docs/mcp-endpoints.json` (`generated: %s`) — NON editare a mano. "
        "Rigenerare: `make docs-skill`; gate drift: `make check-docs-skill` "
        "(specchio CI)." % reg.get("generated", "?"),
        "",
        "## Uso (client canone)",
        "",
        "```bash",
        str(client.get("usage", "")).strip(),
        "```",
        "",
        f"- Tool del gateway: {', '.join(f'`{t}`' for t in client.get('gateway_tools') or [])}",
        f"- Telemetria: `{client.get('telemetry', '?')}` — {client.get('note', '')}",
        f"- Trasporto: {reg.get('transport_note', '')}",
        "",
        "## Stack centrale",
        "",
        f"- Compose: `{stack.get('compose', '—')}` (rete `{stack.get('network', '—')}`)",
        f"- env esempio: `{stack.get('env_example', '—')}`",
        f"- Modello: {stack.get('modello', '')}",
        "- Profili System 1 (`LAYA_BACKEND`):",
    ]
    for name, note in (stack.get("laya_profiles") or {}).items():
        lines.append(f"  - `{name}` — {note}")
    lines.append(f"  - Alias: {stack.get('laya_alias', '')}")

    lines += [
        "",
        "## Servizi",
        "",
        "| id | porta | health | auth_env | status |",
        "| -- | ----- | ------ | -------- | ------ |",
    ]
    for s in services:
        lines.append(
            f"| `{_cell(s.get('id'))}` | {_cell(s.get('port_local', '—'))} "
            f"| {_cell(s.get('health', '—'))} | {_cell(s.get('auth_env', '—'))} "
            f"| {_cell(s.get('status', 'attivo'))} |"
        )

    for s in services:
        lines += [
            "",
            f"### `{s.get('id')}` — {_cell(s.get('purpose', ''))}",
            "",
            f"- **quando:** {s.get('when_to_use', '—')}",
            f"- **tool:** {', '.join(f'`{t}`' for t in s.get('tools') or []) or '—'}",
        ]
        if s.get("mcp_path"):
            lines.append(
                f"- **path MCP:** `{s['mcp_path']}` (bank via env `HAL_MCP_BANK`)"
            )
        if s.get("proxy_deny"):
            lines.append(
                f"- **proxy_deny:** {', '.join(f'`{t}`' for t in s['proxy_deny'])}"
            )
        if s.get("public_policy"):
            lines.append(f"- **policy:** {s['public_policy']}")
        if s.get("depends_on"):
            lines.append(f"- **dipende da:** {', '.join(s['depends_on'])}")
        if s.get("secrets"):
            lines.append(f"- **secrets (env dichiarati):** {', '.join(s['secrets'])}")
        if s.get("env"):
            envs = "; ".join(f"`{k}={v}`" for k, v in sorted(s["env"].items()))
            lines.append(f"- **env:** {envs}")
        if s.get("status"):
            lines.append(f"- **stato:** {s['status']}")

    lines += [
        "",
        "## Riferimenti (sola lettura, nel canone)",
        "",
        "- `docs/mcp-http.md` — protocollo HTTP, deploy Railway, policy, telemetria (§1-11)",
        "- `docs/mcp-endpoints.json` — il registro macchina-leggibile (fonte di questa skill)",
        "- `mcp_registry.py` — client/CLI stdlib (catalog/health/call/report/recent)",
        "- `AGENTS.md` §Ecosistema MCP — regola di canone: una chiamata, uno scopo",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--registry", default=str(DEFAULT_REGISTRY))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument(
        "--check", action="store_true", help="confronto drift, nessuna scrittura"
    )
    args = ap.parse_args(argv)

    reg = json.loads(Path(args.registry).read_text(encoding="utf-8"))
    rendered = render(reg)
    target = Path(args.out)
    if args.check:
        if not target.is_file():
            print(
                f"docs-skill: assente ({target}) — eseguire `make docs-skill`",
                file=sys.stderr,
            )
            return 1
        if target.read_text(encoding="utf-8") != rendered:
            print(
                "docs-skill: DRIFT — la skill generata non corrisponde al registro; "
                "eseguire `make docs-skill` e committare",
                file=sys.stderr,
            )
            return 1
        print(f"docs-skill: nessun drift ({target})")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text(rendered, encoding="utf-8")
    tmp.replace(target)
    n = len(reg.get("services") or [])
    print(f"docs-skill: generata {target} ({n} servizi)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
