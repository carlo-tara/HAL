---
name: sync
version: 1.3.1
description: >-
  Sincronizza agenti HAL L0/L1 (deploy) e comandi L0 ereditabili; verifica
  allineamento versioni; analizza L2 per generalizzazione (/sync <). Usa quando
  chiede /sync, /sync ?, /sync !, /sync < o promuovere pattern.
---

# /sync — sincronizzazione agenti (L0)

Skill utility di **a-agentzero**. Pubblica agenti e comandi in `~/.cursor`, riporta lo stato versioni, analizza le skill L2 per proporne la promozione.

**Reference:**

- [agent-versioning.md](../references/agent-versioning.md)
- [sync-guidelines.md](references/sync-guidelines.md) (workflow dettagliati, comandi CLI e format output)

---

## Invocazione

| Comando   | Modalità                                                                                    |
| --------- | ------------------------------------------------------------------------------------------- |
| `/sync ?` | **Report** — `--dry-run`, mostra STALE e stato comandi. Nessuna scrittura                   |
| `/sync !` | **Deploy** — esegue deploy-all, symlink comandi, e report finale                            |
| `/sync <` | **Generalizza** — analizza skill L2 e propone DUP/promozione (nessuna scrittura automatica) |
| `/sync`   | Mostra sintassi                                                                             |

---

## Workflow `?` e `!`

```
Task Progress:
- [ ] 1. Esegui `bash agents/a-agentzero/scripts/sync-agents.sh [--dry-run] [--only-stale] [--projects ...]`
- [ ] 2. Se STALE, chiedi all'utente per sync selettivo ([sync:safe] vs [sync:review]).
- [ ] 3. Emetti report tabellare.
```

---

### Regole di aggiornamento (sync!)

- `git branch -f main origin/main` fallisce se `main` è il branch corrente: pattern `HEAD==main ? git merge --ff-only origin/main : git branch -f main origin/main`; il report sync dichiara anche `worktree == origin/main?`. (hal_system1 OBS-131, 2026-12-13)
- Mai hardcodare «origin» nei flussi di update/deploy: usare `@{upstream}`. (hal_system1 OBS-138, 2026-12-13)
- Repo con ancore/symlink: prima di cambiare branch verificare che le ancore puntino a file esistenti sul branch di destinazione; dopo ogni re-ancoraggio di massa sweep obbligatorio `find <radice> -xtype l` (link rotti → `ln -sfn` sul canonico). (hal_system1 OBS-123/136, 2026-12-13)

## Workflow `<` (Generalizza)

```
Task Progress:
- [ ] 1. Identifica i progetti L2 (argomenti path o fallback su discovery `/var/www/`).
- [ ] 2. Esegui lo script `python3 agents/a-agentzero/scripts/l2-analyzer.py` per estrarre duplicati programmaticamente senza consumare token di lettura.
- [ ] 3. Identifica duplicati rispetto a padri (DUP) o pattern comuni (NEED-N).
- [ ] 4. Emetti report per l'umano; nessuna scrittura su file.
```

Per dettaglio logica e output, usa `sync-guidelines.md`.

## Notes

- **Specchi dei comandi L0**: gli specchi vivi sono la skill globale `~/.agents/skills/<cmd>/SKILL.md` (`publish-global-commands.sh`) e i file del workspace rigenerati da `link-workspace-skills.sh` (`.zed/prompts/<cmd>.md`, symlink `.agents/commands/<cmd>.md`, adapters): contenuto e `version` vivono nel canonico `agents/a-agentzero/commands/<cmd>.md`. Dal 2026-11-20 il mirror `.agents/skills/<cmd>/` non è più generato e viene potato: la regola storica per cui le modifiche al mirror sono annullate da `/sync !` (caso graph 1.0.3, 2026-10-30) è esattamente il motivo della dismissione. Se dopo il deploy uno specchio risulta sporco di contenuto vecchio, il canonico è indietro: bumpa il canonico e rilancia link+publish.
- `sync` è dal 2026-11-19 un comando L0 a tutti gli effetti: la superficie d'invocazione vive in `a-agentzero/commands/sync.md` (il wrapper generato nei globali); il canone operativo resta questa skill utility (`agents/a-agentzero/sync/`, con `references/` e CHANGELOG proprî — qui l'edit è diretto). `learn` segue lo stesso modello (`commands/learn.md`). La regola degli specchi (bump solo sul canonico) vale per i comandi L0 in `a-agentzero/commands/` (graph, todo, slice, cycle, version, document, commit, review, improve, sync, learn).
