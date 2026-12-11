"""P1.5 — skill-docs del registro MCP generata (pattern generate-docs-skill Hindsight).

Accetta:
- il render è deterministico (doppia render byte-identici → gate drift affidabile);
- ogni servizio del registro compare nella skill con when_to_use e tool;
- `--check` è 0 sul file committato (nessun drift in CI), 1 se manca/differisce;
- la skill è esposta dal gateway (UTILITY + discovery `_skill_dirs`).
"""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import scripts.generate_docs_skill as gds

REGISTRY = Path(_project_root) / "docs" / "mcp-endpoints.json"
SKILL = Path(_project_root) / "agents" / "project-skills" / "hal-docs" / "SKILL.md"


def _load_gateway():
    spec = importlib.util.spec_from_file_location(
        "mcp_hal_gateway", Path(_project_root) / "mcp_hal_gateway.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestDocsSkill(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
        self.rendered = gds.render(self.reg)

    def test_deterministic(self) -> None:
        self.assertEqual(
            self.rendered, gds.render(json.loads(REGISTRY.read_text(encoding="utf-8")))
        )

    def test_covers_registry(self) -> None:
        for s in self.reg["services"]:
            self.assertIn(f"`{s['id']}`", self.rendered)
            if s.get("when_to_use"):
                self.assertIn(s["when_to_use"][:60], self.rendered)
        self.assertIn("s1-hindsight", self.rendered)
        self.assertIn("/mcp/{bank_id}/", self.rendered)
        self.assertIn("purpose obbligatorio", self.rendered)

    def test_frontmatter(self) -> None:
        self.assertTrue(self.rendered.startswith("---\nname: hal-docs\n"))
        self.assertIn("version:", self.rendered.split("---")[1])

    def test_check_no_drift(self) -> None:
        self.assertEqual(gds.main(["--check"]), 0)

    def test_check_detects_drift(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            stale = Path(td) / "SKILL.md"
            stale.write_text("---\nname: hal-docs\n---\nvecchia\n", encoding="utf-8")
            self.assertEqual(gds.main(["--check", "--out", str(stale)]), 1)

    def test_write_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "sub" / "SKILL.md"
            self.assertEqual(gds.main(["--out", str(out)]), 0)
            self.assertEqual(out.read_text(encoding="utf-8"), self.rendered)

    def test_gateway_exposes_it(self) -> None:
        mod = _load_gateway()
        self.assertIn("project-skills/hal-docs", mod.UTILITY)
        self.assertIn("hal-docs", mod._skill_dirs())


if __name__ == "__main__":
    unittest.main()
