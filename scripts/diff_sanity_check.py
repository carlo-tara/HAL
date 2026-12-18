#!/usr/bin/env python3
"""Gate diff-sanity (HT-049): il diff non deve trascinare artefatti di cache.

Regola: `.pyc`, `__pycache__/` e cache directory di tooling (.ruff_cache/,
.pytest_cache/) non entrano mai in un commit — il canone li ignora alla fonte
(`.gitignore`); questo è il gate meccanico che fallisce se il working tree o
l'index li aggirano (force-add, .gitignore rotto, residui pre-regola).

Uso:
    python3 scripts/diff_sanity_check.py            # staged + untracked
    python3 scripts/diff_sanity_check.py --all      # tutto il diff worktree vs HEAD
    python3 scripts/diff_sanity_check.py --files a b c   # lista esplicita (test)

Exit: 0 pulito, 1 artefatti trovati, 2 errore git.
"""
from __future__ import annotations

import subprocess
import sys

BAD_MARKERS = ("__pycache__/", ".pyc", ".ruff_cache/", ".pytest_cache/")


def _git(*args: str) -> str:
    proc = subprocess.run(
        ("git", *args),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        sys.stderr.write(f"git error: {proc.stderr.strip()}\n")
        raise SystemExit(2)
    return proc.stdout


def tracked_paths(all_mode: bool) -> list[str]:
    paths = _git("diff", "--cached", "--name-only").splitlines()
    if all_mode:
        paths += _git("diff", "--name-only").splitlines()
    else:
        paths += _git("ls-files", "--others", "--exclude-standard").splitlines()
    return sorted(set(p for p in paths if p))


def offenders(paths: list[str]) -> list[str]:
    return [p for p in paths if any(m in p or p.endswith(m) for m in BAD_MARKERS)]


def main(argv: list[str]) -> int:
    if "--help" in argv:
        print(__doc__)
        return 0
    if "--files" in argv:
        paths = argv[argv.index("--files") + 1 :]
    else:
        paths = tracked_paths(all_mode="--all" in argv)
    bad = offenders(paths)
    if bad:
        print(f"DIFF-SANITY FAIL: {len(bad)} artefatti di cache nel diff:")
        for p in bad:
            print(f"  - {p}")
        print("Rimedi: git rm --cached <path> + voci in .gitignore (HT-049).")
        return 1
    scope = "files espliciti" if "--files" in argv else "staged+untracked"
    print(
        f"DIFF-SANITY OK: nessun .pyc/__pycache__/cache dir in {scope} ({len(paths)} path)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
