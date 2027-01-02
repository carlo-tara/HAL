# Changelog — sync

## [1.3.1] - 2027-01-02

### Added

- §Workflow `?` e `!` — 3 regole di aggiornamento da hal_system1: OBS-131 `git branch -f main origin/main` fallisce su branch corrente (pattern `HEAD==main ? merge --ff-only : branch -f`); OBS-138 mai hardcodare «origin», usare `@{upstream}`; OBS-123/136 repo con ancore/symlink: verificare ancore prima di cambiare branch + sweep `find -xtype l` dopo re-ancoraggio. [promozione learn hal_system1]

## [1.3.0] - 2026-11-20

### Changed

- §Notes: i due bullet «Mirror dei comandi L0»/«wrapper generato nel mirror» riscritti sul contratto 2026-11-20 (sede unica delle skill-comando: globale `~/.agents/skills/`; il mirror `.agents/skills/<cmd>` non è più generato e viene potato). La regola storica «le modifiche al mirror sono annullate da `/sync !`» resta citata come origine della dismissione (pin del contratto `tests/test_l0_command_canonical.py`).

## [1.2.2] - 2026-11-19

### Changed

- Le modalita `?`/`!`/`<` sono ora esposte dal comando L0 canonico `a-agentzero/commands/sync.md` (v1.0.0): wrapper generato nel mirror di gateway e nelle skill globali, superficie d'invocazione + routing agli script con path assoluti. Il canone operativo resta questa skill (references e CHANGELOG proprî, edit diretto). Nota di pubblicazione §Notes aggiornata: la regola del mirror ora vale anche per sync/learn.

## [Unreleased]


## [1.2.1] - 2026-10-30

### Added

- Notes: regola «canonico vs mirror generato» per i comandi L0 (il bump su `.agents/skills/<cmd>/SKILL.md` viene annullato dal `/sync !`; caso graph 1.0.3, 2026-10-30). Versione: `sync` 1.2.1 [sync:safe]

## [1.1.3] - 2026-09-17

### Added
- Frontmatter `model: orcarouter/deepseek/deepseek-v4-flash` + `model-fallback: cursor-default` (/sync preferred model) [sync:safe]

## [1.1.2] - 2026-09-17

### Changed
- Appreso da sessione: `/sync <` su cwd AgentFactory → scan L2 in-repo + consumer noti `/var/www/*/./.cursor/skills/` (discovery) [sync:safe]

## [1.1.1] - 2026-09-15

### Changed
- Appreso da sessione: dopo `/sync ?`/`!`, verificare L2 meta-repo (`harness-agentfactory` / `make version-chains`) anche se lo script senza `--projects` non segnala STALE L1 [sync:safe]

## [1.1.0] - 2026-09-12

### Added
- Baseline changelog co-located (utility nested); `/sync <` generalizzazione L2 — vedi `a-agentzero` CHANGELOG / sync skill 1.1.0
