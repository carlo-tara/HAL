"""test_status_all.py — guardia HT-035: stato git aggregato consumer+servizi.

RED-first 2026-12-10 (HT-035). Contratto (ToDo):
- per repo: n. sporchi, n. ahead su upstream, flag AGENTS.md;
- exit ≠0 (fence pendente) se un CONSUMER ha AGENTS.md sporco senza altri file;
- read-only (mai scrivere nei repo), canonico escluso dal gate fence.
Pattern import: tests/test_agent_todo.py; repo git reali in tmp_path.
"""
from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "status_all.py"

_spec = importlib.util.spec_from_file_location("status_all", SCRIPT)
assert _spec is not None and _spec.loader is not None
status_all = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(status_all)

GIT = ["git", "-c", "user.name=test", "-c", "user.email=t@t"]


def git(cwd: Path, *args: str) -> str:
    r = subprocess.run(
        [*GIT, *args], cwd=str(cwd), capture_output=True, text=True, check=True
    )
    return r.stdout


def make_repo(tmp: Path, name: str = "repo") -> Path:
    p = tmp / name
    p.mkdir()
    git(p, "init", "-q", "-b", "main")
    (p / "README.md").write_text("ciao\n", encoding="utf-8")
    git(p, "add", "README.md")
    git(p, "commit", "-qm", "init")
    return p


def add_upstream(tmp: Path, repo: Path) -> None:
    up = tmp / "up.git"
    git(tmp, "clone", "--bare", "-q", str(repo), str(up))
    git(repo, "remote", "add", "origin", str(up))
    git(repo, "push", "-q", "-u", "origin", "main")


class TestPorcelain(unittest.TestCase):
    def test_parse_paths_and_renames(self):
        raw = " M AGENTS.md\nR  old.md -> new.md\n?? scratch/\n"
        self.assertEqual(
            status_all.porcelain_paths(raw),
            {"AGENTS.md", "old.md", "new.md", "scratch/"},
        )

    def test_quoted_path(self):
        raw = ' M "con spazio.md"\n'
        self.assertEqual(status_all.porcelain_paths(raw), {"con spazio.md"})


class TestRepoRow(unittest.TestCase):
    def test_clean_repo(self):
        with tempfile.TemporaryDirectory() as td:
            r = make_repo(Path(td))
            row = status_all.repo_row(r, "consumer")
            self.assertEqual(row["sporchi"], 0)
            self.assertFalse(row["agents"])
            self.assertFalse(row["fence_pendente"])
            self.assertIsNone(row["ahead"])  # nessun upstream

    def test_only_agents_dirty_is_fence(self):
        with tempfile.TemporaryDirectory() as td:
            r = make_repo(Path(td))
            (r / "AGENTS.md").write_text("fence\n", encoding="utf-8")
            git(r, "add", "AGENTS.md")
            git(r, "commit", "-qm", "fence")
            (r / "AGENTS.md").write_text("fence v2\n", encoding="utf-8")
            row = status_all.repo_row(r, "consumer")
            self.assertEqual(row["sporchi"], 1)
            self.assertTrue(row["agents"])
            self.assertTrue(row["fence_pendente"])

    def test_agents_dirty_with_others_not_fence(self):
        with tempfile.TemporaryDirectory() as td:
            r = make_repo(Path(td))
            (r / "AGENTS.md").write_text("fence\n", encoding="utf-8")
            git(r, "add", "AGENTS.md")
            git(r, "commit", "-qm", "fence")
            (r / "AGENTS.md").write_text("fence v2\n", encoding="utf-8")
            (r / "README.md").write_text("altro\n", encoding="utf-8")
            row = status_all.repo_row(r, "consumer")
            self.assertEqual(row["sporchi"], 2)
            self.assertTrue(row["agents"])
            self.assertFalse(row["fence_pendente"])

    def test_untracked_agents_is_fence(self):
        with tempfile.TemporaryDirectory() as td:
            r = make_repo(Path(td))
            (r / "AGENTS.md").write_text("mai committato\n", encoding="utf-8")
            row = status_all.repo_row(r, "consumer")
            self.assertTrue(row["fence_pendente"])

    def test_ahead_count(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            r = make_repo(tmp)
            add_upstream(tmp, r)
            for i in range(2):
                (r / f"f{i}.md").write_text("x\n", encoding="utf-8")
                git(r, "add", ".")
                git(r, "commit", "-qm", f"c{i}")
            row = status_all.repo_row(r, "consumer")
            self.assertEqual(row["ahead"], 2)
            self.assertEqual(row["sporchi"], 0)

    def test_missing_path(self):
        row = status_all.repo_row(Path("/nonexistent/repo/xyz"), "consumer")
        self.assertFalse(row["exists"])
        self.assertIsNone(row["sporchi"])
        self.assertFalse(row["fence_pendente"])

    def test_canonico_agents_dirty_non_blocca(self):
        with tempfile.TemporaryDirectory() as td:
            r = make_repo(Path(td))
            (r / "AGENTS.md").write_text("x\n", encoding="utf-8")
            row = status_all.repo_row(r, "canonico")
            self.assertTrue(row["agents"])
            # il gate fence è solo per i consumer: canonico non blocca mai
            self.assertFalse(row["fence_pendente"])


class TestGate(unittest.TestCase):
    def test_evaluate_returns_offenders(self):
        rows = [
            {
                "name": "canone",
                "kind": "canonico",
                "exists": True,
                "sporchi": 0,
                "ahead": None,
                "agents": False,
                "fence_pendente": False,
            },
            {
                "name": "hal_seo",
                "kind": "servizio",
                "exists": True,
                "sporchi": 1,
                "ahead": 0,
                "agents": True,
                "fence_pendente": True,
            },
            {
                "name": "brainbeez",
                "kind": "consumer",
                "exists": True,
                "sporchi": 2,
                "ahead": 3,
                "agents": False,
                "fence_pendente": False,
            },
        ]
        self.assertEqual(status_all.evaluate(rows), ["hal_seo"])

    def test_evaluate_all_ok(self):
        rows = [
            {
                "name": "x",
                "kind": "consumer",
                "exists": True,
                "sporchi": 3,
                "ahead": None,
                "agents": False,
                "fence_pendente": False,
            }
        ]
        self.assertEqual(status_all.evaluate(rows), [])

    def test_format_marks_fence(self):
        rows = [
            {
                "name": "hal_seo",
                "kind": "servizio",
                "exists": True,
                "sporchi": 1,
                "ahead": None,
                "agents": True,
                "fence_pendente": True,
            }
        ]
        out = status_all.format_rows(rows)
        self.assertIn("FENCE", out)
        self.assertIn("hal_seo", out)


if __name__ == "__main__":
    unittest.main()
