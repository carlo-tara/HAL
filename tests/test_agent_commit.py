"""Suite driver per `agent-commit.sh` (L0 /commit) — HT-024 e regressioni.

Evidenza hal_system2 `b0442d1` (2026-11-20): con un rename in allow-list
(`git mv a.txt b.txt`), il ri-allineamento finale
`env -u GIT_INDEX_FILE git add -A -- "${PATHS[@]}"` andava in fatal pathspec
(exit 128) sul path SORGENTE — dopo il commit il path non esiste più né nel
work-tree né nel nuovo HEAD. Con `set -e` lo script moriva DOPO il commit:
`--push` saltato, index condiviso stantio = rischio revert-fantasma per tutte
le sessioni successive. Caso simmetrico: path rimosso con `git rm`.

Stile unittest.TestCase: eseguito sia da
`python3 -m unittest tests.test_agent_commit` (Makefile `test-unit`) sia da
pytest. Nessuna rete: origine bare locale, push su path di file.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "agents" / "a-agentzero" / "scripts" / "agent-commit.sh"
CONTRACT = REPO / "product" / "contracts" / "check-harness-commit-index.sh"

# GIT_CONFIG_GLOBAL/SYSTEM = /dev/null: il gitconfig dell'utente (hooksPath,
# init.defaultBranch, firma) non deve toccare i repo usa-e-getti.
ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_TERMINAL_PROMPT": "0",
}


def _run(cmd, cwd=None):
    return subprocess.run(
        cmd, cwd=str(cwd) if cwd is not None else None, capture_output=True, text=True, env=ENV, timeout=90
    )


class AgentCommitSandbox(unittest.TestCase):
    """Repo usa-e-getti: origin bare + clone con un commit base pushato."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="agent-commit-")
        self.addCleanup(self._tmp.cleanup)
        root = Path(self._tmp.name)
        self.origin = root / "origin.git"
        self.work = root / "work"
        self.assertEqual(
            _run(
                ["git", "init", "--bare", "-b", "master", str(self.origin)]
            ).returncode,
            0,
        )
        self.assertEqual(
            _run(["git", "clone", str(self.origin), str(self.work)]).returncode, 0
        )
        self.git("config", "user.email", "t@t")
        self.git("config", "user.name", "t")
        (self.work / "a.txt").write_text("uno\n", encoding="utf-8")
        (self.work / "keep.txt").write_text("keep\n", encoding="utf-8")
        (self.work / "x").mkdir()
        (self.work / "x" / "old.md").write_text("vecchio\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.assertEqual(
            _run(["git", "push", "-q", "origin", "master"], cwd=self.work).returncode, 0
        )

    # -- helpers ----------------------------------------------------------
    def git(self, *args, check=True):
        r = _run(["git", *args], cwd=self.work)
        if check and r.returncode != 0:
            self.fail(f"git {' '.join(args)} => {r.returncode}: {r.stderr}")
        return r

    def commit(self, *paths, push=False, allow_extra=()):
        msg = Path(self._tmp.name) / "msg.txt"
        msg.write_text("feat: slice HT-024\n", encoding="utf-8")
        cmd = ["bash", str(SCRIPT), "-m", str(msg)]
        for extra in allow_extra:
            cmd += ["-a", extra]
        if push:
            cmd.append("--push")
        cmd += ["--", *paths]
        return _run(cmd, cwd=self.work)

    def remote_sha(self):
        return self.git("ls-remote", "origin", "refs/heads/master").stdout.split()[0]

    def local_sha(self):
        return self.git("rev-parse", "HEAD").stdout.strip()

    def index_diff_vs_head(self):
        """Path staged (qualsiasi stato) vs HEAD — '' se l'index è pari."""
        return self.git("diff", "--cached", "--name-only").stdout.split()

    # -- HT-024: rinomina in allow-list -----------------------------------
    def test_ht024_rename_exits_zero_and_push_lands(self):
        """`git mv a.txt b.txt` + allow-list su entrambi: exit 0 e push verificato."""
        self.git("mv", "a.txt", "b.txt")
        r = self.commit("a.txt", "b.txt", push=True)
        self.assertEqual(r.returncode, 0, f"stdout={r.stdout}\nstderr={r.stderr}")
        self.assertEqual(
            self.remote_sha(), self.local_sha(), "push non atterrato su origin"
        )

    def test_ht024_rename_index_aligned_to_head(self):
        """Dopo il ri-allineamento l'index condiviso è pari al nuovo HEAD."""
        self.git("mv", "a.txt", "b.txt")
        r = self.commit("a.txt", "b.txt")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.index_diff_vs_head(), [], "index condiviso non allineato")

    def test_ht024_rename_head_content(self):
        """HEAD contiene il path DESTINAZIONE e non più il SORGENTE."""
        self.git("mv", "a.txt", "b.txt")
        self.assertEqual(self.commit("a.txt", "b.txt").returncode, 0)
        self.assertEqual(
            self.git("ls-tree", "--name-only", "HEAD", "b.txt").stdout.strip(), "b.txt"
        )
        self.assertEqual(
            self.git("ls-tree", "--name-only", "HEAD", "a.txt").stdout.strip(), ""
        )

    def test_ht024_gitrm_exits_zero_and_aligned(self):
        """Path rimosso con `git rm` in allow-list: stesso fatal, stessa riparazione."""
        self.git("rm", "-q", "keep.txt")
        (self.work / "a.txt").write_text("due\n", encoding="utf-8")
        r = self.commit("keep.txt", "a.txt", push=True)
        self.assertEqual(r.returncode, 0, f"stdout={r.stdout}\nstderr={r.stderr}")
        self.assertEqual(self.remote_sha(), self.local_sha())
        self.assertEqual(self.index_diff_vs_head(), [], "index condiviso non allineato")

    def test_ht024_rename_subdir(self):
        """Rinomina in sottodirectory con entrambi i path espliciti in allow-list."""
        self.git("mv", "x/old.md", "x/new.md")
        r = self.commit("x/old.md", "x/new.md", push=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.index_diff_vs_head(), [])

    def test_ht024_directory_allowlist_rename(self):
        """Allow-list a DIRECTORY che copre la rinomina: lavoro già oggi, regressione."""
        self.git("mv", "x/old.md", "x/moved.md")
        r = self.commit("x", push=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.remote_sha(), self.local_sha())
        self.assertEqual(self.index_diff_vs_head(), [])

    def test_ht024_mixed_rename_and_modification(self):
        """Rinomina + modifica file separato nella stessa allow-list: tutto committato."""
        self.git("mv", "a.txt", "b.txt")
        (self.work / "keep.txt").write_text("cambiato\n", encoding="utf-8")
        r = self.commit("a.txt", "b.txt", "keep.txt", push=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        files = self.git("show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertIn("keep.txt", files)
        self.assertIn("b.txt", files)
        self.assertEqual(self.index_diff_vs_head(), [])

    # -- regressioni: comportamento senza rename ---------------------------
    def test_plain_change_regression(self):
        """Commit senza rename: invariato (contenuto, push, index)."""
        (self.work / "keep.txt").write_text("nuovo\n", encoding="utf-8")
        (self.work / "new.txt").write_text("nuovo file\n", encoding="utf-8")
        r = self.commit("keep.txt", "new.txt", push=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        files = self.git("show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertIn("keep.txt", files)
        self.assertIn("new.txt", files)
        self.assertEqual(self.remote_sha(), self.local_sha())

    def test_foreign_staged_preserved(self):
        """Il file stageato da una sessione parallela non entra nel commit e resta staged."""
        (self.work / "foreign.txt").write_text("alieno\n", encoding="utf-8")
        self.git("add", "foreign.txt")
        (self.work / "keep.txt").write_text("mio\n", encoding="utf-8")
        r = self.commit("keep.txt")
        self.assertEqual(r.returncode, 0, r.stderr)
        files = self.git("show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertNotIn("foreign.txt", files, "sweep: assorbito staged altrui")
        self.assertIn(
            "foreign.txt", self.index_diff_vs_head(), "index altrui manomesso"
        )

    def test_rename_does_not_absorb_foreign(self):
        """Rinomina + staged alieno: il fix non deve allargare lo sweep all'index."""
        self.git("mv", "a.txt", "b.txt")
        (self.work / "alieno.txt").write_text("no\n", encoding="utf-8")
        self.git("add", "alieno.txt")
        r = self.commit("a.txt", "b.txt")
        self.assertEqual(r.returncode, 0, r.stderr)
        files = self.git("show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertNotIn("alieno.txt", files)
        self.assertIn("alieno.txt", self.index_diff_vs_head())

    # -- guardie d'uso -------------------------------------------------------
    def test_empty_allowlist_fails(self):
        r = self.commit()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("nessun path", r.stderr)

    def test_missing_message_fails(self):
        r = _run(
            [
                "bash",
                str(SCRIPT),
                "-m",
                str(Path(self._tmp.name) / "assente.txt"),
                "--",
                "keep.txt",
            ],
            cwd=self.work,
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("inesistente", r.stderr)

    def test_help_exits_zero(self):
        self.assertEqual(_run(["bash", str(SCRIPT), "-h"]).returncode, 0)

    # -- contratto canonico ---------------------------------------------------
    def test_contract_commit_index_green(self):
        """Il contratto RGR del /commit (incl. caso rename HT-024) deve restare GREEN."""
        r = _run(["bash", str(CONTRACT)])
        self.assertEqual(r.returncode, 0, f"stdout={r.stdout}\nstderr={r.stderr}")


if __name__ == "__main__":
    unittest.main()
