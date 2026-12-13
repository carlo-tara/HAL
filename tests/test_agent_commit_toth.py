"""test_agent_commit_toth.py — cintura toth su agent-commit.sh (slice ht-066).

RED-first 2026-12-13: se un commit diretto tocca una FONTE dell'indice
(SKILL.md di bundle/agent, comandi, hal-contract.py, toth_index.py) senza
il toth-index.json rigenerato, agent-commit deve abortire PRIMA del commit
(stessa invarianta del gate make check-toth-index, HT-021/24/66).

Pattern fixture: mini repo git temporaneo (test_agent_worktree) + albero
canone minimale con hc stub (test_toth_index). Lo script sotto test e' la
copia reale di agent-commit.sh; il generatore e' quello reale.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

REAL_ROOT = Path(__file__).resolve().parents[1]
COMMIT_SH = REAL_ROOT / "agents/a-agentzero/scripts/agent-commit.sh"
TOTH_PY = REAL_ROOT / "agents/a-agentzero/scripts/toth_index.py"

HC_STUB = '''#!/usr/bin/env python3
"""hal-contract stub per fixture toth."""
import re
from pathlib import Path
L1 = ["a-agentzero"]
BUNDLED = {}
PROJECT_SKILLS = []
COMMANDS = []


def fm_field(path, field):
    try:
        t = Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""
    m = re.search(rf"^{field}:\\s*(.+)$", t, re.M)
    return m.group(1).strip() if m else ""


def shorten(d, n=60):
    return (d or "")[:n]
'''


def _git(repo, *args, check=True):
    return subprocess.run(["git", *args], cwd=repo, check=check,
                          capture_output=True, text=True)


def _mkrepo(tmp: Path):
    repo = tmp / "repo"
    ag = repo / "agents/a-agentzero"
    (ag / "scripts").mkdir(parents=True)
    (ag / "references").mkdir(parents=True)
    (repo / "agents/scripts").mkdir(parents=True)
    shutil.copyfile(COMMIT_SH, ag / "scripts/agent-commit.sh")
    shutil.copyfile(TOTH_PY, ag / "scripts/toth_index.py")
    (repo / "agents/scripts/hal-contract.py").write_text(HC_STUB, encoding="utf-8")
    (ag / "SKILL.md").write_text(
        "---\nname: a-agentzero\nversion: 1.0.0\ndescription: stub.\n---\n# a-agentzero\n",
        encoding="utf-8")
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "test")
    _git(repo, "config", "commit.gpgsign", "false")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "base")
    _run_toth(repo)
    _git(repo, "add", "agents/a-agentzero/references/toth-index.json")
    _git(repo, "commit", "-qm", "indice iniziale")
    return repo


def _run_toth(repo: Path):
    r = subprocess.run(["python3",
                        str(repo / "agents/a-agentzero/scripts/toth_index.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def _commit(repo: Path, *paths: str):
    msg = repo / ".msg"
    msg.write_text("chore: test\n", encoding="utf-8")
    env = dict(os.environ)
    env.pop("GIT_INDEX_FILE", None)
    return subprocess.run(
        ["bash", str(repo / "agents/a-agentzero/scripts/agent-commit.sh"),
         "-m", str(msg), *paths],
        cwd=repo, capture_output=True, text=True, env=env)


def _bump_skill(repo: Path, v="2.0.0"):
    (repo / "agents/a-agentzero/SKILL.md").write_text(
        f"---\nname: a-agentzero\nversion: {v}\ndescription: stub.\n---\n# a-agentzero\n",
        encoding="utf-8")


def _head(repo: Path):
    return _git(repo, "rev-parse", "HEAD").stdout.strip()


def test_belt_aborts_stale_source(tmp_path):
    repo = _mkrepo(tmp_path)
    _bump_skill(repo)  # json ora stale rispetto alla fonte
    before = _head(repo)
    r = _commit(repo, "agents/a-agentzero/SKILL.md")
    assert r.returncode != 0, f"cintura assente: commit passato:\n{r.stdout}\n{r.stderr}"
    assert ("DRIFT" in (r.stderr + r.stdout)) or ("CINTURA" in (r.stderr + r.stdout))
    assert _head(repo) == before, "il commit deve essere abortito, non creato"
    staged = _git(repo, "diff", "--cached", "--name-only").stdout.strip()
    assert staged == "", f"index condiviso sporco di staging residuo: {staged}"


def test_belt_passes_with_regenerated_index(tmp_path):
    repo = _mkrepo(tmp_path)
    _bump_skill(repo)
    _run_toth(repo)  # json rigenerato: la cintura deve lasciar passare
    before = _head(repo)
    r = _commit(repo, "agents/a-agentzero/SKILL.md",
                "agents/a-agentzero/references/toth-index.json")
    assert r.returncode == 0, f"falso positivo della cintura:\n{r.stdout}\n{r.stderr}"
    assert _head(repo) != before


def test_belt_silent_on_non_sources(tmp_path):
    repo = _mkrepo(tmp_path)
    _bump_skill(repo)  # lavoro altrui sporco in work tree, NON staged
    (repo / "README.md").write_text("readme nuovo\n", encoding="utf-8")
    before = _head(repo)
    r = _commit(repo, "README.md")
    assert r.returncode == 0, (f"trigger su non-fonte (falso positivo):\n"
                               f"{r.stdout}\n{r.stderr}")
    assert _head(repo) != before
    files = _git(repo, "show", "--name-only", "--format=", "HEAD").stdout.split()
    assert files == ["README.md"]
