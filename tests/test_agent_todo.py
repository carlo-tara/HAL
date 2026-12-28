from __future__ import annotations

import fcntl
import importlib.util
import os
import re
import subprocess
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "agent_todo",
    Path(__file__).resolve().parents[1]
    / "agents"
    / "a-agentzero"
    / "scripts"
    / "agent-todo.py",
)
assert _spec is not None and _spec.loader is not None
agent_todo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(agent_todo)

CHANGELOG = """# Changelog

## [Unreleased]

### Fixed

- Già presente.

## [1.0.0] - 2026-01-01

### Added

- Prima release.
"""


def run(tmp_path, todo):
    (tmp_path / "ToDo.md").write_text(todo, encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    code = agent_todo.flush(tmp_path)
    return (
        code,
        (tmp_path / "ToDo.md").read_text(encoding="utf-8"),
        (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8"),
    )


def test_checked_item_is_removed_with_children_and_mapped_by_tag(tmp_path):
    todo = (
        "## P1\n\n"
        "- [ ] Aperta `#infra` · P1\n"
        "  - Perché utile: resta.\n"
        "- [x] Correggere il merge `#bug` · P1\n"
        "  - Perché utile: sparisce con il titolo.\n"
        "  - Esito: guardia su `--output`.\n"
        "- [ ] Altra aperta `#spike` · P2\n"
        "  - Acceptance: resta.\n"
    )
    code, new_todo, log = run(tmp_path, todo)
    assert code == 0
    assert "sparisce" not in new_todo and "Correggere" not in new_todo
    assert "Perché utile: resta." in new_todo and "Acceptance: resta." in new_todo
    assert "- Correggere il merge — guardia su `--output`." in log
    assert log.index("### Fixed") < log.index("Correggere") < log.index("## [1.0.0]")
    assert "#bug" not in log and "· P1" not in log


def test_done_section_headings_set_kac_section_and_buffer_is_emptied(tmp_path):
    todo = (
        "## P1\n\n- [ ] Aperta `#infra` · P1\n\n"
        "## Già fatto\n\n### Added\n\n- Nuova opzione `--x`.\n\n### Removed\n\n- Vecchio flag.\n"
    )
    code, new_todo, log = run(tmp_path, todo)
    assert code == 0
    assert "Nuova opzione" not in new_todo
    assert not [ln for ln in new_todo.split("\n") if ln.startswith("### ")]
    assert "## Già fatto" in new_todo
    assert log.index("### Added") < log.index("### Removed") < log.index("### Fixed")
    assert "- Nuova opzione `--x`." in log and "- Vecchio flag." in log


def test_flush_is_idempotent_and_deduplicates(tmp_path):
    todo = "## P1\n\n- [x] Già presente. `#bug` · P1\n"
    run(tmp_path, todo)
    (tmp_path / "ToDo.md").write_text(todo, encoding="utf-8")
    code = agent_todo.flush(tmp_path)
    log = (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8")
    assert code == 0
    assert log.count("Già presente.") == 1


def test_flush_dedups_formatting_variants(tmp_path):
    # HT-030: la stessa voce riscritta con backtick/spazi/casi diversi non va duplicata.
    (tmp_path / "ToDo.md").write_text(
        "## P1\n\n- [x] Integrazione hindsight `#infra` · P1\n", encoding="utf-8"
    )
    (tmp_path / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    assert agent_todo.flush(tmp_path) == 0
    (tmp_path / "ToDo.md").write_text(
        "## P1\n\n- [x] Integrazione  hindsight #infra · P1\n", encoding="utf-8"
    )
    code = agent_todo.flush(tmp_path)
    log = (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8")
    assert code == 0
    assert log.count("ntegrazione") == 1


def test_flush_skips_entry_already_in_a_release(tmp_path):
    # HT-030: voce presente in [1.0.0] (con punto finale) non va riaggiunta a [Unreleased].
    (tmp_path / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    (tmp_path / "ToDo.md").write_text(
        "## P1\n\n- [x] Guardia path assoluto verso l'esterno `#infra` · P1\n",
        encoding="utf-8",
    )
    code = agent_todo.flush(tmp_path)
    log = (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8")
    assert code == 0
    assert log.count("Guardia path assoluto") == 1
    assert (
        "## [Unreleased]" in log.split("Guardia path assoluto")[0]
    )  # l'unica occorrenza è la release


def test_flush_dedups_entries_already_in_released_sections(tmp_path):
    # HT-030: voce già finita in una release passata non va riaggiunta a [Unreleased].
    released = CHANGELOG.replace(
        "- Prima release.",
        "- Prima release.\n- Guardia path assoluto verso l'esterno.",
        1,
    )
    (tmp_path / "ToDo.md").write_text(
        "## P1\n\n- [x] Guardia path assoluto verso l'esterno `#human` · P1\n",
        encoding="utf-8",
    )
    (tmp_path / "CHANGELOG.md").write_text(released, encoding="utf-8")
    code = agent_todo.flush(tmp_path)
    body = (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8")
    unreleased = body.split("## [Unreleased]", 1)[1].split("## [1.0.0]", 1)[0]
    assert code == 0
    assert "Guardia path assoluto" not in unreleased


def _git(repo, *args):
    subprocess.run(
        ("git", *args),
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "GIT_AUTHOR_NAME": "t",
            "GIT_COMMITTER_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_EMAIL": "t@t",
        },
    )


def _repo(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "master")
    (tmp_path / "ToDo.md").write_text(
        "## P1\n\n- [x] Voce da consolidare `#infra` · P1\n  - Esito: ok.\n",
        encoding="utf-8",
    )
    (tmp_path / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "base")
    return tmp_path


def test_flush_refuses_on_slice_branch_and_force_overrides(tmp_path):
    """Regola di consolidamento: su slice le [x] restano nel ToDo; il flush è di master."""
    repo = _repo(tmp_path)
    _git(repo, "checkout", "-q", "-b", "slice/t104")
    assert agent_todo.flush(repo) != 0
    assert "- [x]" in (repo / "ToDo.md").read_text(encoding="utf-8")
    assert "consolidare" not in (repo / "CHANGELOG.md").read_text(encoding="utf-8")
    assert agent_todo.flush(repo, force=True) == 0
    assert "- [x]" not in (repo / "ToDo.md").read_text(encoding="utf-8")


def test_flush_serializes_on_agent_commit_lock(tmp_path):
    """Stesso flock cooperativo di agent-commit.sh/land: mai due scritture concorrenti."""
    repo = _repo(tmp_path)
    with open(repo / ".git" / "agent-commit.lock", "a+") as holder:
        fcntl.flock(holder, fcntl.LOCK_EX)
        try:
            assert agent_todo.flush(repo, lock_wait_s=0.2) != 0
        finally:
            fcntl.flock(holder, fcntl.LOCK_UN)
    assert agent_todo.flush(repo, lock_wait_s=2) == 0


def test_flush_still_works_outside_git(tmp_path):
    """Degrado grazioso: senza repo (guardia e lock saltati) il flush è quello storico."""
    code, _, log = run(tmp_path, "## P1\n\n- [x] Fuori repo `#infra` · P1\n")
    assert code == 0
    assert "Fuori repo" in log


def test_flush_preserves_free_lines_and_merges_duplicate_sections(tmp_path):
    """T-F4A10 (recidive 2026-11-30 e 2026-12-07): il merge non deve perdere
    niente. Righe libere prima della prima `###` e blocchi `###` duplicati con
    lo stesso nome erano swallowati dal body ricostruito per sezioni."""
    changelog = (
        "# Changelog\n\n"
        "## [Unreleased]\n\n"
        "- nota libera fuori sottosezione\n\n"
        "### Added\n\n"
        "- prima voce added\n\n"
        "### Fixed\n\n"
        "- un fix esistente\n\n"
        "### Added\n\n"
        "- seconda voce added duplicata\n\n"
        "## [1.0.0] - 2026-01-01\n\n"
        "### Added\n\n"
        "- release.\n"
    )
    todo = (
        "## P3\n\n- [x] Chiusura con priorità tre `#feature` · P3\n"
        "  - Esito: zero righe perse.\n"
    )
    (tmp_path / "ToDo.md").write_text(todo, encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
    code = agent_todo.flush(tmp_path)
    assert code == 0
    log = (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8")
    for needle in (
        "- nota libera fuori sottosezione",
        "- prima voce added",
        "- seconda voce added duplicata",
        "- un fix esistente",
        "- release.",
        "- Chiusura con priorità tre — zero righe perse.",
    ):
        assert needle in log, needle
    # [Unreleased]: Added fuso in un solo blocco; +1 in [1.0.0] = 2 totali
    assert log.count("### Added") == 2
    assert "· P3" not in log  # clean_title copre ogni priorità
    # tutte le righe originali dell'Unreleased sopravvivono nell'ordine? al
    # minimo nessuna è sparita:
    for ln in changelog.splitlines():
        if ln.strip() and not ln.startswith(("#", "##")):
            assert ln in log, ln


def test_flush_done_buffer_keeps_unchecked_cards(tmp_path):
    """HT-061: nel buffer «Già fatto» convivono [x] da flushare e [ ] di
    transito (chiusure di sessione non committate, carte in attesa di
    riesame). Il flush prende solo le [x]; le [ ] restano in ToDo e le
    loro righe figlie (proseguimenti, sub-bullet) non diventano voci."""
    todo = (
        "# Mappa\n\n## P1\n\n- [ ] `HT-900` — carta aperta in P1\n\n"
        "## Già fatto\n\n"
        "- [x] `HT-901` — chiusa e pronta · P1\n\n"
        "- [ ] `HT-902` [bug] transito: non flushare\n"
        "  - Esito: riga figlia da non portare nel changelog\n\n"
        "- [ ] `HT-903` — riesame dopo la sessione · P2\n"
    )
    code, out, log = run(tmp_path, todo)
    assert code == 0
    # Flushed: solo la [x].
    assert "`HT-901`" in log
    assert "`HT-901`" not in out
    # [ ] restano in ToDo, integre e non come voci di changelog.
    assert "- [ ] `HT-902`" in out
    assert "- [ ] `HT-903`" in out
    assert "Esito: riga figlia" in out
    assert "`HT-902`" not in log
    assert "`HT-903`" not in log
    assert "riga figlia da non portare" not in log
    # La carta aperta fuori buffer non è toccata.
    assert "- [ ] `HT-900`" in out
    # Né righe spurie '- [ ]' sono finite nel changelog (CHECKED bug).
    assert "- [ ]" not in log.split("## [1.0.0]")[0]


def _unreleased(changelog):
    return changelog.split("## [Unreleased]")[1].split("## [1.0.0]")[0]


def _section(changelog, name):
    block = _unreleased(changelog)
    m = re.search(rf"### {name}\n\n(.*?)(?=\n### |\Z)", block, re.DOTALL)
    return m.group(1) if m else ""


def test_ht062_tag_forms_equivalent(tmp_path):
    """HT-062: tag a squadrella [bug]/[feature] e `#tag` tra backtick sono
    equivalenti per parser, sezione KAC e dedup; il titolo resta pulito."""
    assert agent_todo.extract_tags("`HT-9` [bug] x `#docs` [sync:safe]") == [
        "bug",
        "docs",
        "sync:safe",
    ]
    assert agent_todo.kac_section(["bug"]) == "Fixed"
    assert agent_todo.kac_section(["feature"]) == "Added"
    assert agent_todo.kac_section(["docs"]) == "Changed"
    assert (
        agent_todo.clean_title("`HT-9` [bug] ripara il parser")
        == "`HT-9` ripara il parser"
    )
    # dedup: stessa carta nelle due forme collide
    assert agent_todo.dedup_key("- [x] `HT-9` [bug] fix flush") == agent_todo.dedup_key(
        "- [x] `HT-9` `#bug` fix flush"
    )


def test_ht062_bracket_tags_flush_to_right_sections(tmp_path):
    """HT-062: al flush una carta [bug] finisce in Fixed, [feature] in Added,
    `#docs` in Changed, senza briciole di tag nel titolo."""
    todo = (
        "## P1\n\n"
        "- [x] `HT-910` [bug] ripara il parser dei tag\n"
        "- [x] `HT-911` [feature] nuova mappa sezioni\n"
        "- [x] `HT-912` `#docs` documenta il flush\n"
    )
    code, remaining, log = run(tmp_path, todo)
    assert code == 0
    assert "- [x]" not in remaining
    assert "- `HT-910` ripara il parser dei tag" in _section(log, "Fixed")
    assert "- `HT-911` nuova mappa sezioni" in _section(log, "Added")
    assert "- `HT-912` documenta il flush" in _section(log, "Changed")
    assert "[bug]" not in log and "[feature]" not in log


def test_ht062_esito_child_merged_into_entry(tmp_path):
    """HT-062: il figlio «Esito: …» di una carta [bug] entra nella voce di
    changelog; i figli non restano orfani nel ToDo né svaniscono."""
    todo = (
        "## P1\n\n"
        "- [x] `HT-916` [bug] raccordo dei figli al flush\n"
        "  - Esito: gate verde, figli non persi\n"
        "  - nota interna\n"
    )
    code, remaining, log = run(tmp_path, todo)
    assert code == 0
    assert "Esito" not in remaining
    assert (
        "- `HT-916` raccordo dei figli al flush — gate verde, figli non persi"
        in _section(log, "Fixed")
    )


def test_risultato_label_accepted_alongside_esito(tmp_path):
    """/todo regen: il figlio «Risultato: …» (etichetta semplice) viene mergeato
    come l'antico «Esito: …»; i vecchi ToDo con Esito restano parsati."""
    todo = (
        "## P1\n\n"
        "- [x] `HT-917` [bug] nuova etichetta leggibile\n"
        "  - Risultato: flush ok\n"
        "- [x] `HT-918` [bug] etichetta storica ancora valida\n"
        "  - Esito: flush ok\n"
    )
    code, remaining, log = run(tmp_path, todo)
    assert code == 0
    assert "- `HT-917` nuova etichetta leggibile — flush ok" in _section(log, "Fixed")
    assert "- `HT-918` etichetta storica ancora valida — flush ok" in _section(
        log, "Fixed"
    )
    assert "Esito" not in remaining and "Risultato" not in remaining
