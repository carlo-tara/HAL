"""HT-043 — gate spec ↔ pytest: il subset vendorizzato di claude-api/shared.

La spec vive in agents/a-agentzero/references/vendor-source-pins.md (riga
anthropics/skills, pin c82f95b) e nella carta ToDo HT-043. Qui si verifica che
il sottoinsieme LLM-ops sia presente sotto agents/a-harness/references/llm-ops/
con intestazione di provenienza (Apache-2.0 + URL upstream), che l'index mappi
le quattro carte consumer, che il pointer del canone esista e che nulla del
dominio SDK/managed-agents (escluso dalla carta) sia stato trascinato dentro.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "c82f95b"
SRC = f"https://github.com/anthropics/skills/blob/{PIN}/skills/claude-api/shared"
DEST = ROOT / "agents" / "a-harness" / "references" / "llm-ops"

# subset dichiarato nella carta HT-043
VEND = [
    "evals/build-eval.md",
    "evals/eval-hillclimb.md",
    "evals/eval-audit.md",
    "evals/cost-hillclimb.md",
    "harness-audit.md",
    "prompt-audit.md",
    "latency-optimization/latency_probe.py",
    "latency-optimization/levers.md",
    "latency-optimization/measuring.md",
    "latency-optimization/search.md",
    "cost-optimization.md",
    "prompt-caching.md",
    "token-counting.md",
    "agent-design.md",
    "message-threads.md",
]

# da NON vendorizzare (carta): parte {lang}/, obsoleti-by-size, SKILL.md,
# dominio managed-agents/SDK
FORBIDDEN = [
    "SKILL.md",
    "model-migration.md",
    "preserved-thinking-migration.md",
    "claude-platform-on-aws.md",
    "managed-agents-core.md",
]

CONSUMER_CARDS = ["T-9A4F7", "T-2E8D4", "T-B83F6", "T-DF7D2"]


def _header(rel: str) -> str:
    return f"{SRC}/{rel}"


def test_subset_present():
    missing = [rel for rel in VEND if not (DEST / rel).is_file()]
    assert not missing, f"file vendorizzati mancanti: {missing}"


def test_provenance_headers():
    for rel in VEND:
        f = DEST / rel
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8")
        assert "Apache-2.0" in text[:600], rel
        assert _header(rel) in text, f"URL upstream assente in {rel}"


def test_no_excluded_content():
    for bad in FORBIDDEN:
        assert not (
            DEST / bad
        ).exists(), f"file escluso dalla carta vendorizzato: {bad}"
    assert not any(p.name.startswith("managed-agents") for p in DEST.glob("**/*"))
    # nessun codice SDK Anthropic (parte {lang}/)
    assert not list(DEST.glob("**/*.ts")) and not list(DEST.glob("**/*.go"))


def test_index_maps_consumer_cards():
    idx = DEST / "index.md"
    assert idx.is_file(), "index.md assente"
    text = idx.read_text(encoding="utf-8")
    for card in CONSUMER_CARDS:
        assert card in text, f"carta consumer {card} non mappata nell'index"
    # ogni reference citata nell'index esiste davvero
    for ref in re.findall(r"`([A-Za-z0-9_./-]+\.md)`", text):
        if ref.startswith(("evals/", "latency-")) or "/" in ref or ref in VEND:
            assert (DEST / ref).is_file(), f"index cita file inesistente: {ref}"


def test_canon_pointer_exists():
    ah = (ROOT / "agents" / "a-harness" / "SKILL.md").read_text(encoding="utf-8")
    pins = (
        ROOT / "agents" / "a-agentzero" / "references" / "vendor-source-pins.md"
    ).read_text(encoding="utf-8")
    assert "llm-ops" in ah, "pointer a-harness SKILL.md mancante"
    assert "llm-ops" in pins, "riga pin anthropics/skills non aggiornata col destino"
