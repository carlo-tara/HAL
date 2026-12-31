#!/usr/bin/env python3
"""HT-042 — fixture known-good/known-bad per le regole Agent Skills core di skill_qa.py.

Copre i cinque casi nominati dalla voce: name lungo, description >1024,
angle brackets (anche con waiver), name != directory, estensione (vendor) esclusa.
"""
from __future__ import annotations

import importlib.util
import pathlib
import tempfile

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "skill_qa", str(_ROOT / "agents" / "scripts" / "skill_qa.py")
)
skill_qa = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(skill_qa)


def _good(name: str = "good-skill") -> str:
    return (
        f"---\nname: {name}\nversion: 1.0.0\n"
        "description: >-\n"
        "  Reason why: una regola di canone serve a non reinventare il protocollo. "
        "Usa per verificare che il validatore lasci passare una skill ben formattata "
        "con descrizione oltre gli ottanta caratteri minimi HAL.\n---\n"
        "# Good\n\nCorpo breve.\n"
    )


def _check(name: str, front: str, dirname: str | None = None):
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        d = root / (dirname or name)
        d.mkdir()
        (d / "SKILL.md").write_text(front, encoding="utf-8")
        return skill_qa.check(d / "SKILL.md", root)


def test_known_good_passa():
    fails, _ = _check("good-skill", _good())
    assert fails == []


def test_name_troppo_lungo_fallisce():
    long_name = "a" * 61 + "-bbb"  # 65 char
    front = _good(long_name)
    fails, _ = _check(long_name, front)
    assert any("> 64" in f for f in fails), fails


def test_description_oltre_1024_fallisce():
    front = (
        "---\nname: over-desc\nversion: 1.0.0\ndescription: >-\n"
        "  " + ("parole " * 210) + "\n---\n# X\n\nCorpo.\n"
    )
    fails, _ = _check("over-desc", front)
    assert any("> 1024" in f for f in fails), fails


def test_angle_brackets_falliscono_e_il_waiver_lesenta():
    front = (
        "---\nname: angle-skill\nversion: 1.0.0\ndescription: >-\n"
        "  Reason why: la regola blocca i markup nel frontmatter, che il parser "
        "spec non tollera. Usa per verificare il gate su < e >.\n---\n"
        "# X\n\nCorpo.\n"
    )
    fails, _ = _check("angle-skill", front)
    assert any("angle" in f or "< o >" in f for f in fails), fails
    # waiver: directory registrata in ANGLE_WAIVED non produce il gap
    skill_qa.ANGLE_WAIVED.add("angle-skill")
    try:
        fails, _ = _check("angle-skill", front)
        assert not any("angle" in f or "< o >" in f for f in fails), fails
    finally:
        skill_qa.ANGLE_WAIVED.discard("angle-skill")


def test_name_non_coerente_con_directory_fallisce():
    front = _good("wrong-dir")
    fails, _ = _check("wrong-dir", front, dirname="real-dir")
    assert any("!= directory" in f for f in fails), fails


def test_vendor_escluso_dalle_stesse_regole():
    found = skill_qa.skill_files(_ROOT / "agents" / "vendor")
    assert found == [], f"vendor non escluso: {found}"
