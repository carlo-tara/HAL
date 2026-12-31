"""HT-038 (N56): la policy «eval come deliverable» dei tool deve essere una carta
del canone a-harness, non restare solo nei reference di upstream.

Fissa il pattern distillato da anthropics/skills mcp-builder (pin:
agents/a-agentzero/references/vendor-source-pins.md → riga mcp-builder):
l'elenco di valutazione è il vero deliverable, non il wrapper.
"""
from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
CARD = ROOT / "agents" / "a-harness" / "references" / "tool-eval.md"
PINS = ROOT / "agents" / "a-agentzero" / "references" / "vendor-source-pins.md"


def test_carta_presente():
    assert CARD.is_file(), "manca la carta a-harness/references/tool-eval.md"


def test_valutazione_vero_deliverable():
    body = CARD.read_text(encoding="utf-8")
    assert "vero deliverable" in body.lower()


def test_gepp_regola_esplicita():
    body = CARD.read_text(encoding="utf-8")
    assert re.search(
        r"\bGEPP\b", body
    ), "manca la regola GEPP (Good Enough Prompting Protocol)"


def test_pin_mcp_builder_referenziato():
    body = CARD.read_text(encoding="utf-8")
    assert "mcp-builder" in body, "la carta non rimanda alla fonte pinata mcp-builder"
    pins = PINS.read_text(encoding="utf-8")
    assert (
        "tool-eval" in pins
    ), "la riga mcp-builder del pin non cita la carta del canone"


# ── HT-099 (2026-12-31): card per-tool dei tool del gateway ────────────────
GATEWAY_DIR = pathlib.Path(__file__).resolve().parent.parent
GATEWAY_TOOLS = (
    "skills_list",
    "skill_read",
    "mcp_catalog",
    "mcp_call",
    "mcp_report",
    "hal_status",
)
GATEWAY_REQUIRED_FIELDS = (
    "**Server**",
    "**What it does**",
    "**When the agent should call it**",
    "**Expected answer",
)


def test_gateway_tool_cards_exist_with_ten_qa():
    for tool in GATEWAY_TOOLS:
        card = GATEWAY_DIR / "eval" / "tool-cards" / f"{tool}.md"
        assert card.is_file(), f"card assente: {tool}"
        txt = card.read_text(encoding="utf-8")
        assert txt.count("### Q") >= 10, f"{tool}: servono ≥10 coppie Q&A"
        for field in GATEWAY_REQUIRED_FIELDS:
            assert field in txt, f"{tool}: campo mancante {field}"


def test_gateway_cards_wired_in_eval_suite():
    src = (GATEWAY_DIR / "benchmark" / "runner" / "eval_suite.py").read_text(
        encoding="utf-8"
    )
    assert "def member_tool_cards()" in src
    assert '"tool-cards": member_tool_cards' in src
