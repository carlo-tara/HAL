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
