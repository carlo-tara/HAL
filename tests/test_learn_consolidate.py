"""P1.3 — /learn ! osservazioni: consolidate → credenze con prove (0-LLM).

Canone: `agents/a-agentzero/learn/SKILL.md` §Osservazioni. Il consolidatore è
puro e deterministico: stesso registro → stesse osservazioni (id e ordine); la
somiglianza è Jaccard sui token foldati; refine-not-overwrite come il modello
Observations di Hindsight (MIT).
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

_project_root = str(Path(__file__).resolve().parents[1])
_SCRIPT = (
    Path(_project_root) / "agents" / "a-agentzero" / "scripts" / "learn_consolidate.py"
)


def _load_lc():
    spec = importlib.util.spec_from_file_location("learn_consolidate", _SCRIPT)
    assert spec is not None and spec.loader is not None
    lc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lc)
    return lc


LC = _load_lc()

LOG = """# Changelog apprendimenti — sessioni

## [2026-12-01] sessione-alfa — /learn !

### HAL
- Il gate ready-for-review richiede i mirror symlink validi · P1 · `#sync`
- Aggiunto fallback cloudflare al routing System 1 · P2 · `#routing`

## [2026-12-08] sessione-beta — /learn !

### HAL
- Il gate ready-for-review richiede i mirror symlink funzionanti · P1 · `#sync`
- (nessuno)

### Progetto
- Nuovo consumer registrato in consumers.list · P2 · `#consumers`
"""


class TestLearnConsolidate(unittest.TestCase):
    def test_parse_log(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "session-learnings.md"
            log.write_text(LOG, encoding="utf-8")
            entries = LC.parse_log(log)
            self.assertEqual(len(entries), 4)
            self.assertEqual(entries[0]["date"], "2026-12-01")
            self.assertEqual(entries[0]["session"], "sessione-alfa")
            self.assertEqual(entries[0]["priority"], "P1")
            self.assertIn("sync", entries[0]["tags"])
            self.assertNotIn("#", entries[0]["text"])
            self.assertTrue(all(e["area"] in ("HAL", "Progetto") for e in entries))

    def test_consolidate_dedups_with_proofs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "session-learnings.md"
            log.write_text(LOG, encoding="utf-8")
            obs = LC.consolidate(LC.parse_log(log))
            self.assertEqual(len(obs), 3)
            gate = next(o for o in obs if "gate" in o["belief"].lower())
            self.assertEqual(gate["proof_count"], 2)
            self.assertEqual(gate["sources"], ["sessione-alfa", "sessione-beta"])
            self.assertEqual(gate["tags"], ["sync"])
            self.assertNotEqual(
                gate["belief"],
                "Il gate ready-for-review richiede i mirror symlink validi",
            )
            self.assertEqual(len(gate["history"]), 1)
            self.assertEqual(gate["revisions"], 1)

    def test_area_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "session-learnings.md"
            log.write_text(LOG, encoding="utf-8")
            obs = LC.consolidate(LC.parse_log(log))
            consumer = next(o for o in obs if "consumers.list" in o["belief"])
            self.assertEqual(consumer["area"], "Progetto")
            self.assertEqual(consumer["proof_count"], 1)

    def test_determinism(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "session-learnings.md"
            log.write_text(LOG, encoding="utf-8")
            a = LC.consolidate(LC.parse_log(log))
            b = LC.consolidate(LC.parse_log(log))
            self.assertEqual(
                json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True)
            )

    def test_cli_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "log.md"
            log.write_text(LOG, encoding="utf-8")
            out = Path(td) / "observations.jsonl"
            render = Path(td) / "OBSERVATIONS.md"
            rc = LC.main(
                ["--log", str(log), "--out", str(out), "--render", str(render)]
            )
            self.assertEqual(rc, 0)
            rows = [
                json.loads(x)
                for x in out.read_text(encoding="utf-8").splitlines()
                if x.strip()
            ]
            self.assertEqual(len(rows), 3)
            self.assertTrue(all(r["id"].startswith("OBS-") for r in rows))
            md = render.read_text(encoding="utf-8")
            self.assertIn("GENERATA da", md)
            self.assertIn("| OBS-001 |", md)

    def test_missing_log_exit2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rc = LC.main(
                [
                    "--log",
                    str(Path(td) / "assente.md"),
                    "--out",
                    str(Path(td) / "o.jsonl"),
                    "--render",
                    str(Path(td) / "o.md"),
                ]
            )
            self.assertEqual(rc, 2)

    def test_priority_min_wins(self) -> None:
        entries = [
            {
                "date": "2026-01-01",
                "session": "s1",
                "area": "HAL",
                "text": "credo X stabile",
                "priority": "P3",
                "tags": [],
            },
            {
                "date": "2026-01-02",
                "session": "s2",
                "area": "HAL",
                "text": "credo X stabile",
                "priority": "P1",
                "tags": [],
            },
        ]
        obs = LC.consolidate(entries)
        self.assertEqual(len(obs), 1)
        self.assertEqual(obs[0]["priority"], "P1")


class TestCanonicalArtifacts(unittest.TestCase):
    def test_artifacts_present(self) -> None:
        agents = Path(_project_root) / "agents"
        self.assertTrue((agents / "observations.jsonl").is_file())
        md = (agents / "OBSERVATIONS.md").read_text(encoding="utf-8")
        self.assertIn("GENERATA da `learn_consolidate.py`", md)


class TestMultilineBulletHT104(unittest.TestCase):
    """HT-104: bullet multi-riga → belief integrale (continuation aggregate)."""

    def test_continuation_aggregated(self) -> None:
        log_content = (
            "# Changelog apprendimenti\n\n"
            "## [2026-12-20] sessione-gamma — /learn !\n\n"
            "### HAL\n"
            "- **Suite verde ≠ percorso servito**: il gateway rispondeva 500\n"
            "  perché il mirror era stale · P1 · `#gate`\n"
            "- Bullet semplice · P2 · `#altro`\n"
        )
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "session-learnings.md"
            log.write_text(log_content, encoding="utf-8")
            entries = LC.parse_log(log)
        self.assertEqual(len(entries), 2)
        first = entries[0]
        self.assertIn("gateway rispondeva 500", first["text"])
        self.assertIn("perché il mirror era stale", first["text"])
        self.assertEqual(first["priority"], "P1")
        self.assertEqual(first["tags"], ["gate"])
        self.assertEqual(entries[1]["priority"], "P2")

    def test_blank_line_ends_continuation(self) -> None:
        log_content = (
            "# Changelog apprendimenti\n\n"
            "## [2026-12-21] sessione-delta — /learn !\n\n"
            "### HAL\n"
            "- Prima riga del bullet\n"
            "\n"
            "Prosa non correlata al bullet.\n"
            "\n"
            "- Secondo bullet · P3\n"
        )
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "session-learnings.md"
            log.write_text(log_content, encoding="utf-8")
            entries = LC.parse_log(log)
        self.assertEqual(len(entries), 2)
        self.assertNotIn("Prosa non correlata", entries[0]["text"])
        self.assertNotIn("Prosa non correlata", entries[1]["text"])


if __name__ == "__main__":
    unittest.main()
