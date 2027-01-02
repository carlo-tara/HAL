# Changelog

## [1.13.3] - 2027-01-02

### Added

- 4 policy L1 da hal_system1: OBS-166 `harness-prompt-builder.sh` l'exit non è il gate (verifica `json.load` obbligatoria); OBS-181 suite pytest in parallelo su `DATA_DIR` condiviso → falsi FAILED (isolare tmp o serializzare); OBS-184 type-checker opaco attraverso callback `key=` (non refinza `max(..., key=...)`); OBS-185 test insensibile all'ordine di import non-alfabetico. [promozione learn hal_system1]

## [1.13.2] - 2027-01-02

### Added

- Corollario OBS-018 (policy «genera vs dichiara» promossa da `harness-hal` L2): un check che genera o confronta lo specchio dalla fonte è un check di drift; un check che dichiara lo specchio aggiornato è teatro. Spostamento L2→L1 del principio generico (dedup a favore della gerarchia).

### Changed

- Amplite le due policy promosse (OBS-018: corollario genera-vs-dichiara; OBS-041: fatti vendor nell'evidenza) e riscritta la §Container & artefatti runtime in forma estesa con riferimenti evidenza `[SL-*]` (fusione della versione compatta del brief `0e1c096` con la versione-promozione). Bump patch.

## [1.13.1] - 2027-01-02

### Added

- Due policy L1 promosse da osservazioni locali (scope `Progetto`, 1 prova ciascuna, su conferma esplicita dell'utente): **Specchi derivati → gate di drift** (OBS-018: lo specchio CI si staffila dal Makefile radice — 7 dichiarati, 8 esistenti; aggiornamento nella stessa transazione + specchio generato o gate di confronto) e **Integrità dell'oracolo** (OBS-041: il braccio sandboxato non può certificarsi verde — il voto deve provenire dall'esecuzione reale; i fatti vendor Pi restano nel registro locale fino alla 2ª occorrenza).

## [1.13.0] - 2027-01-02

### Added

- Nuova sezione §Container & artefatti runtime (deploy read-only) — tre policy dal brief di promozione carlogandolfo_it 2027-01-02: artefatto SQLite committato e servito in sola lettura → `journal_mode` DELETE, mai WAL (i sidecar `-wal`/`-shm` su mount read-only producono «attempt to write a readonly database» → 500 su ogni pagina, verde in dev; guardia nel gate di build: header byte 18-19 del db == 1); gunicorn in container con utente non-root (niente PID 1 senza init che propaghi i segnali; gunicorn ≥26 crea la directory `.gunicorn/` di control socket nella cwd → `--no-control-socket` se la WORKDIR non è scrivibile dall'utente di runtime); rebuild che rigenera artefatti → ferma prima i processi dev che li hanno aperti (smoke canonico: start+test+kill nella STESSA chiamata, `ss -ltnp` per attribuire la porta). Evidenze: hub `product/session-learnings.md` SL-0102-01/02/03 + SL-1230-05/09 (famiglie SL-1230 già con 2 progetti). Bump minor (nuova sezione policy). Cintura re-pin: `harness-hal` 1.1.16 → `extends-version` 1.13.0 (il pin 1.12.5 era STALE anche rispetto al 1.12.6).

## [1.12.6] - 2026-12-31

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.24.0->1.24.1 (delta del padre 1.24.1: `/commit` 1.4.3 forza il passo 1 sulla CLI Laya con path assoluto, unica che emette l'eco `request_hash` per l'auto-voto; nessun figlio ridefinisce `/commit` e nessun body partecipa all'auto-voto — voce su `commands/`, agent-versioning.md §L0-infrastructure, body invariato). Bump patch.

## [1.12.5] - 2026-12-29

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.23.4->1.24.0 (delta del padre 1.24.0: uscita in italiano comprensibile come vincolo di canone — contenuto ereditato, nessun contrasto nel body del figlio e nessun percorso di mount citato; body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [1.12.4] - 2026-12-18

### Changed

- - Sync selettivo [sync:safe]: re-pin `extends-version` 1.22.0->1.23.4 (delta del padre L0 1.23.0-1.23.4: contenuti reference/command ereditati senza contrasto — ghost-file tool-pitfalls (HT-057), fix flush tag a squadrella (HT-062), glossa feat in /commit 1.4.2 (HT-033), learn 1.11.10-1.11.11; nessun [sync:breaking] nel range, nessun percorso di mount citato nel figlio -> body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [1.12.3] - 2026-12-16

### Added

- (HT-038/N56) carta `references/tool-eval.md`: pattern di accettazione dei tool MCP — suite eval Q&A a disclosure progressiva (letture mirate della guida, mai il corpus intero), read-only + indipendenti, `eval_review_process.md` come deliverable, `eval_review_results.md` allegato, soglie di qualità. Distillato da anthropics/skills `skills/mcp-builder/reference/evaluation.md` (Apache-2.0, pin c82f95b); l'acronimo GEPP è etichetta HAL, dichiarata nella carta. Puntatore dal bullet «Design dei tool MCP» di SKILL.md e riga in `vendor-source-pins.md`; gate `tests/test_tool_eval_card.py`.

### Added

- HT-043: vendorizzate 15 reference LLM-ops da `claude-api/shared/` (anthropics/skills, pin `c82f95b`, Apache-2.0) in `references/llm-ops/` — evals (build/audit/hillclimb/cost), prompt-audit, harness-audit, latency-optimization (probe+levette+misure+search), cost-optimization, prompt-caching, token-counting, agent-design, message-threads; `index.md` mappa reference → carte consumer `T-9A4F7`/`T-2E8D4`/`T-B83F6`/`T-DF7D2`; gate `tests/test_llm_ops_vendor.py` (RED-first). Esclusi per carta: `{lang}/`, obsoleti-by-size, `SKILL.md`, `managed-agents-*`.

## [1.12.1] - 2026-12-13

### Changed

- Allineato a a-agentzero 1.22.0: re-pin `extends-version` (1.20.0 → 1.22.0). Voci pendenti 1.21.0 (cintura toth HT-066 su `agent-commit.sh`, tooling) e 1.22.0 (pin corpus `google/skills`, reference additive) — nessun cambio al body ([sync:safe]).

## [1.12.0] - 2026-12-11

### Added

- Policy L1 «Verifica dell'output dei gate» + reference `references/output-verification.md`: exit 0 non è prova — verifica programmatica degli artefatti (magic bytes, ZIP/OOXML, pixel/RMS, durate), TEST.md two-phase, E2E contro comando installato (force-installed), reconciliazione a layer: gate fail-loud vs degrado leggibile runtime, skip dichiarati e contati. Distillato da HKUDS/CLI-Anything `HARNESS.md` (Apache-2.0).
- Policy L1 «Bozze SKILL.md da CLI»: `scripts/skill-draft.py` di a-agentzero (1.20.0) come canone del draft deterministico della skill di ogni nuovo tool/CLI, poi raffinamento umano + QA.

### Changed

- Description: indizio d'uso esplicito «Usare per:» (WARN skill_qa a zero: trigger per le skill invocabili dal catalogo).

- Re-pin `extends-version` → 1.20.0 (delta del padre: script `skill-draft.py`; anche il body di questo L1 cambia → bump minor). [sync:safe]

## [1.11.12] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.18.0→1.19.0 (delta del padre a-agentzero 1.19.0: nuova skill `skill-creator` + `scripts/skill_qa.py` + §Discernimento + §co-autoria in `/document` 1.1.0 + pin `references/anthropic-skills-source.md` (corpus anthropic-skills) — body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.11.11] - 2026-12-10

### Added

- Nuova policy L1 «Design dei tool MCP» + reference `references/mcp-tool-design.md`: filtro su nomi/descrizioni, granularità, ritorno compatto con artefatti su file, read-only default, errori azionabili, ≥3 eval di domanda (read-only, verificabili, stabili), telemetria purpose come contabilità. Distillato da `anthropics/skills/mcp-builder` (Apache 2.0, pin `a-agentzero/references/anthropic-skills-source.md`). Bump patch.

## [1.11.10] - 2026-12-10

### Added

- Policy L1 «Contabilità ≠ gate»: ogni report/aggregazione nasce con verdetto dichiarato (`--gate`) o documenta l'impossibilità. Appreso da sessione `/impersonate kentbeck`: recidiva del finding 2026-11-08 (`token_budget report`) su `mcp_report` (gateway, HT-029) [sync:safe]

## [1.11.9] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.3→1.18.0 (delta del padre a-agentzero 1.18.0: MCP a punto unico — registry `mcp-endpoints.json` + client `mcp_registry.py` + tool gateway mcp_catalog/mcp_call/mcp_report; body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.11.8] - 2026-12-04

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.2→1.17.3 (delta del padre: solo testo della descrizione skill utility `sync`, body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.11.7] - 2026-11-28

### Added

- `references/harness-extended.md` §Quiet test execution, punto 5 — anti hollow-green nei mount-test jsdom: le eccezioni delle custom element reaction non si propagano (falso GREEN se l'handler window `error` non è intercettato) e `hashchange` va atteso reale, non a timer. Da brainbeez rv16 (N98a–N98c, mutazioni RED→GREEN), regola già in L2 `harness-brainbeez` §Test web; **evidenza singola — soglia ≥2 forzata su indicazione owner (AGG-06)**. Body SKILL invariato, delta solo in reference additiva [sync:safe].

## [1.11.6] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.17.1→1.17.2 (HT-025 batch: tag `[sync:*]` retro-apposti sulle voci 1.15.0–1.17.1, mitigazione della race sul work-tree in `commands/commit.md` §Isolamento index 1.4.0, `L2_HARNESS` del Makefile riallineato a `harness-hal`): delta interamente infrastruttura e annotazioni L0, `commands/` e `competencies/` del bundle L1 non toccati → body invariato, solo `extends-version` + bump patch (regola 4 di `agent-versioning.md`).

## [1.11.5] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.14.0→1.17.1: delta interamente infrastrutturale L0 nel range 1.14.0→1.17.1: slice v0-toth-index (`scripts/toth_index.py` + artefatto `references/toth-index.json`), gate `check-toth-index` nel Makefile, `COMMAND_SOURCE_OVERRIDES` (HT-017), §Manutenzione di `references/toth-routing-rules.md`, terzo tier SSH di `scripts/git-push-auth.sh` (HT-019), sotto-sezione pin SHA per corpus esterni in `references/l1-from-proto.md` (HT-015). `git diff --name-only 37215df..HEAD` su `commands/` e `competencies/` è vuoto → nessuna modifica al body (regola 4 di `agent-versioning.md`): solo `extends-version` + bump patch. Policy additiva, zero collisioni.

## [1.11.4] - 2026-11-20

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.13.11→1.14.0 (chiusura catena STALE post-HT-014 sul canone `a-agentzero`), bump patch.

## [1.11.3] - 2026-11-19

### Changed

- Sync selettivo [sync:safe] con a-agentzero 1.13.11: assorbite le regole di governance 1.13.9 (regola 14 flush→commit+push nello stesso turno; regole 15-16 worktree-land e § «Layout canonico» AGENT-PROTOCOL), la guardia 1.13.10 di `link-workspace-skills.sh` (rigenerazione ammessa solo da hal_gateway) e la rimozione 1.13.11 delle L2 di progetto dal mirror (ora nei repo proprietari). Policy additiva: collisione assente per grep, nessun passaggio del testo L1 toccato.

## [1.11.2] - 2026-11-18

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.5→1.13.9 (`/sync !`, conferma umana): voci pending solo infrastruttura L0 — regola 14 flush-transazione (commit+push dei soli file toccati su master), `.wt-extra` e fix registry-symlink in `agent-worktree.sh new`, builder test `wt_scratch` con self-test, regole 15-16 e § «Layout canonico» in AGENT-PROTOCOL. Nessun impatto sul body di a-harness: `extends-version` allineata, bump patch, nessuna ricetta locale.

Tutte le modifiche rilevanti a **a-harness** sono documentate in questo file.

Formato basato su Keep a Changelog e Semantic Versioning.
Tag figli: `[sync:safe]`, `[sync:review]`, `[sync:breaking]`.

## [1.11.1] - 2026-11-18

### Changed

- Sync con L0 (`/sync !`): `extends-version` allineata 1.13.3→1.13.5; le voci pending del padre sono solo tooling (comando L0 `commit` 1.1.1/1.1.2, telemetria `token_budget` session_id) — nessun delta sul body di `a-harness`, ricetta `[sync:safe]` §Versionamento (comandi/deploy non toccano il body L1). Bump patch via `agent-version.sh`; entry integrata a mano con dichiarazione (lo script non scrive il CHANGELOG).

## [1.11.0] - 2026-11-18

### Added

- Policy L1 **«Chiusura outcome-driven»**: il sistema premia ciò che registra — prima dell'Act dichiarare l'outcome (per chi, con quale metrica, baseline se misurabile gratis); alla chiusura registrare l'apprendimento misurato (mosso / non mosso / ignoto con motivo: la dichiarazione onesta di «ignoto» è parte del rituale, non una falla); ogni taglio release porta una riga sotto il tag del CHANGELOG «cosa è cambiato per chi, quale metrica muove, quando la leggiamo». Promozione da L2 consumer brainbeez al /sync < 2026-11-17 (Perri ③/AGG-01, righe Outcome native su tutte le release dalla 0.10.4, contatore saturato).

Nota di trasparenza (recupero 2026-11-18, `/sync !`): voce mai scritta — il commit 6c817e5 aveva applicato la policy nel body e il bump 1.10.5→1.11.0 del frontmatter, registrando solo il CHANGELOG radice; entry ripristinata fedelmente dal body §policy.

## [1.10.5] - 2026-11-16

### Added

- Promozione `/sync <` [sync:safe] da L2 harness-brainbeez 1.5.33 (catena brainbeez S131-bis/S132, 2026-11-16, su ordine owner «porta 1 2 3 4 5 a L1»): policy **«Costo del gate (policy L1)»** in SKILL.md (sync implicito nei container effimeri, `make sync` sul container persistente, build pinnata al lockfile, fixture template+clone per worker, lane parallele con exit `.ec`, loop TDD mirato senza runner parallelo); corollario **«stdout=file»** alla policy Verità del gate (runner TTY-adaptive: pytest `-qq` sopprime il riepilogo, reporter `dot` di node senza totali su non-TTY → `spec`; discriminare runner da pipeline con redirect dentro il container); §Quiet test execution punti 3–4 in `harness-extended.md`; quattro Note in `makefile-template.mk` (container persistente, lockfile in build, lane `.ec`, test-file). Contratto RGR: `product/contracts/check-gate-hygiene.sh` (RED 8/8 assenze → GREEN, coverage dichiarata 8 asserzioni, guard anti vacuous-pass sui file). Misure d'evidenza: `uv run` 11,0s→2,6s; suite api 5'15"→76"; `make test-unit` ≈7'→1'18" (brainbeez 0.13.3, commit 0eb9217).

## [1.10.4] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.3 (commit L0: passo 7 auto-voto post-commit T-33B98, gate steward risolto con ok esplicito): `extends-version` allineato, bump patch, nessun cambio al body.

## [1.10.3] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.2 (voci solo infrastruttura L0: nota Tool `graph` 1.0.4 — builder handoff da consumer in `agents/scripts/harness-prompt-builder.sh`, e tool-pitfalls learn 1.6.4): `extends-version` allineato, bump patch, nessun cambio al body.

## [1.10.2] - 2026-11-01

### Added

- `makefile-template.mk` § Static analysis gate: nota «GUARD obbligatoria» con forma canonica shell-var (`@R="$(RUFF)"; if [ -z "$$R" ] ...`) per i target `lint`/`types` — make espande le variabili prima del parse di sh, quindi `@$(TOOL) ... || {...}` con tool assente produce SyntaxError (types) o comando fantasma (lint). Validato 2026-11-01 su hal_seo, hal_mcp_docs, hal_mcp_tools (stesso bootstrap, stesso bug; fix applicato ai due Makefile consumer) [sync:safe]

## [1.10.1] - 2026-10-31

### Added

- Policy L1 «Copertura gate»: uno scan a zero match è un vacuous pass; il gate conta i file controllati e fallisce a zero (evidenza: `check-frontmatter-all.sh` verde con `.agents/skills/harness-*` reali mai scansionati, sessione 2026-10-31) [sync:safe]
- Allineato a a-agentzero 1.13.1 (`extends-version` 1.13.0 → 1.13.1; regola naming promossa in `extension-scaffold.md` §4–5, body non impattato) [sync:safe]

## [1.10.0] - 2026-10-30

### Added

- Quattro regole promosse via `/sync <` con evidenza brainbeez (+ WTP): ① «Verità del gate» nel body — exit reale sempre, mai green da output troncato [sync:safe]; ② dead-rule guard meccanica L2↔`Makefile` nello steward-audit-checklist [sync:safe]; ③ §Pitfall rendezvous dei test realtime in `tdd-green` 1.2.0 (starlette TestClient buffer-0; un solo client + ping) [sync:safe]; ④ §Claim dei numeri decision-log alla RED in `tdd-red` 1.2.0 [sync:safe]. HOLD: «tool-pitfalls §terminal» (compose run orfani, probe `timeout -s ABRT`) non promosso — evidenza singola, resta in brainbeez fino alla seconda validazione.

## [1.9.2] - 2026-10-30

### Changed

- Sync L0 a-agentzero `extends-version` 1.12.0 → 1.13.0: voci pending = quattro regole di protocollo in `AGENT-PROTOCOL.md` (§ contesto, dichiarazioni, cache: append-only dichiarazioni iniettate, mai reinserire `reasoning_content`, ordering static-first, retention provider) e fix infrastrutturale `scripts/sync-agents.sh` § `report_workspace_links` [sync:safe]; body L1 invariato

## [1.9.1] - 2026-10-28

### Changed

- Sync L0 a-agentzero `extends-version` 1.11.0 → 1.12.0: voci pending solo infrastruttura L0 (comandi canonici cycle/graph, agent-todo.py flush, utility learn 1.5.0) [sync:safe]; body L1 invariato

## [1.9.0] - 2026-10-25

### Added

- Static analysis gate come policy L1 nel body: stack standardizzato (`ruff`, `pyright`|`mypy`, `shellcheck`), target Platform API `lint`/`types`/`check-static`/`check-static-diff` nel template Makefile, uscita nodo act = diff-gate 0 + baseline non peggiorata; contratto in `tests/test_a_harness_static_policy.py` [sync:safe]

## [1.8.1] - 2026-10-25

### Added

- Post-deploy gate funzionale nel body L1: dopo deploy/`make up` verificare una chiamata reale sul contratto primario (200 + log di successo); `health` verde non è prova [sync:safe]

## [Unreleased] - 2026-10-20

### Changed

- Rimossi riferimenti a Cursor nei percorsi: `.cursor/skills/` → `.agents/skills/`, `.cursor/product/` → `product/`, `.cursor/brands/` → `brands/`. Versioni: `session-progress` 1.1.5 [sync:safe]

## [Unreleased]

### Added

- Quiet test execution & anti context-bloat: default per tutti i progetti gestiti da `a-harness`. Output full GREEN a singola riga o selettivo sui soli test falliti (RED), log esteso settimanale su `logs/test-YYYY-WW.log`, rate limiting orario (1h) e concurrency guard (lockfile basato su PID) per test E2E/BDD [sync:safe]

### Changed

- Allineato a a-agentzero 1.8.0; body L1 invariato [sync:safe]
- Allineato a a-agentzero 1.8.5; body L1 invariato [sync:safe]

## [1.7.2] - 2026-10-02

### Added

- System 1 (Laya) potenziato per `a-harness`: integrazione specifica per le fasi **Red** (classificazione firma errore test), **Refactor** (batch scoring di pulizia e coerenza glossary), e **Approccio DDD** (routing architetturale per aggregate root, bounded context, ACL e functional core) [sync:safe]

## [1.7.1] - 2026-10-02

### Added

- System 1 (Laya) Gating in Harness: pre-filtro rapido per il routing dei test falliti (`router.py routing`) e scoring del rischio di blocco (`router.py score`) prima di attivare il ragionamento profondo System 2 [sync:safe]

### Changed

- Appreso da sessione: when-stuck 1.0.1 — anti-pattern `pkill -f` self-match su shell Cursor

## [1.7.0] - 2026-09-18

### Added

- Lean cmd protocol: `scripts/harness-prompt-builder.sh` (≤200 token) + `handoff-*.json` per `/graph` `/slice` `/cycle` `/todo`; competenze graph 1.3.0, todo 1.2.0, context-budget 1.2.0 [sync:safe]

## [1.6.0] - 2026-09-17

### Added

- Coding model ladder (tier + cascata) su 5 modelli OrcaRouter; default `model: orcarouter/deepseek/deepseek-v4.1-flash` [sync:safe]

## [1.5.11] - 2026-09-17

### Added

- Frontmatter `model: orcarouter/deepseek/deepseek-v4-flash` + `model-fallback: cursor-default` (OrcaRouter preferred; Cursor default se non raggiungibile) [sync:safe]
- Sync L0 a-agentzero `extends-version: 1.6.14` (preferred model frontmatter) [sync:safe]

## [1.5.10] - 2026-09-15

### Added

- HFDP Fase 4: [references/gof-meta-patterns.md](references/gof-meta-patterns.md) [sync:safe]

## [1.5.9] - 2026-09-15

### Added

- HFDP Fase 3: stati Plan\|Act\|Stuck\|Ready + Strategy=fase in permission-modes [sync:safe]

## [1.5.8] - 2026-09-15

### Added

- HFDP Fase 2 UL: Adapter↔ACL, Facade↔Make/L1 (anti NEW competency GoF) [sync:safe]

## [1.5.7] - 2026-09-15

### Added

- `/cycle`: Template Method / Hollywood Principle (skeleton RGR + Make/hook) — HFDP Fase 1 [sync:safe]

## [1.5.6] - 2026-09-15

### Changed

- `graph` 1.2.0: `-y` = auto-accept + **multi-cycle** sequenziale fino a fine backlog (hard stop stuck/freeze/Make) [sync:review]

## [1.5.5] - 2026-09-15

### Changed

- `todo` 1.1.0: flush «Già fatto» → `./CHANGELOG.md` (Keep a Changelog / Unreleased, mapping tag→sezione, dedup, prune) [sync:safe]

## [1.5.4] - 2026-09-15

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.13` (/learn ! ToDo+docs pointer) [sync:safe]

## [1.5.3] - 2026-09-15

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.12` (a-product § Profilo B2B / a-b2b facade) [sync:safe]

## [1.5.2] - 2026-09-15

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.11` (registry a-product) [sync:safe]

## [1.5.1] - 2026-09-15

### Changed

- `graph` 1.1.0: flag `-y` auto-accept / skip accept su tutte le modalità input; avvio immediato nodo `next` [sync:safe]

## [1.5.0] - 2026-09-15

### Added

- Competenza `graph` 1.0.0 + slash `/graph`: Loop / Work Graph da context|file|request → `.cursor/product/work-graph.md` (Plan-only, anti graph-trap); pin [graph-loop-source.md](references/graph-loop-source.md) [sync:safe]

### Changed

- `session-progress` 1.1.4: pointer Work Graph → `/graph` [sync:safe]

## [1.4.0] - 2026-09-15

### Added

- Competenza `todo` 1.0.0 + slash `/todo`: igiene Mappa residui `./ToDo.md` (scrivere, priorità, prune, chiarire con UL/BC, ambiguità/dup/conflitti, tag) — trigger su edit file [sync:safe]

### Changed

- `session-progress` 1.1.3: Mappa residui punta a `/todo` (no doppia ownership ops) [sync:safe]

## [1.3.1] - 2026-09-15

### Added

- Track concurrent esplicito: non patchare track altrui; wait+retry (`steward` + anti-pattern `sustainable-pace`) — promosso da harness-wtp [sync:safe]

## [1.3.0] - 2026-09-15

### Added

- Promosso da harness-wtp (alto/medio): proof gate fresco (`MAKE_EXIT`, no `| tail`, no Gate OK stale) in `pr-proof-checklist` + `sustainable-pace` + `session-progress` [sync:safe]
- Gate esclusivo multi-agente (astratto; path lock L2) in `steward` [sync:safe]
- Diff-tab / staged-only + Act ready≠commit in `consumer-platform-hygiene` [sync:safe]
- Accept range ⊆ grafo `require` loadable (ladder FCIS) in `functional-core` [sync:safe]

## [1.2.9] - 2026-09-15

### Changed

- Appreso da sessione: Reason why in description + regole di ingaggio subagent [sync:safe]

## [1.2.8] - 2026-09-15

### Added

- Appreso da sessione: mappa residui permanente `./ToDo.md` (session-progress + tabella artefatti); L0 pointer [sync:safe]

## [1.2.7] - 2026-09-15

### Added

- Appreso da sessione: `/cycle` ≠ accept (Plan aperto → ripeti scelte); `accept A+B` = ibrido se compatibile [sync:safe]

## [1.2.6] - 2026-09-15

### Added

- Appreso da sessione: `/accept` senza risposte clarify → lock default consigliati del Plan e Act (permission-modes) [sync:safe]

## [1.2.5] - 2026-09-12

### Added

- SAST / source-code-analysis + **find-and-fix** validato (principi SourceForge SCA + Strix, no runtime) [sync:safe]
- `steward` 1.2.0 → 1.2.1: SAST in CI, find-and-fix, authorized-only [sync:safe]
- `consumer-platform-hygiene.md`: `check-sast`, validated findings, PR/diff scope [sync:safe]

## [1.2.4] - 2026-09-12

### Added

- DevSecOps baseline (findarepo/security): secrets + deps CI-first, **low-noise**, non-goal offensive scanners [sync:safe]
- `steward` 1.1.1 → 1.2.0: mandato CI-first security [sync:safe]
- `consumer-platform-hygiene.md`: sezione DevSecOps opzionale (`check-secrets`, deps/SBOM) [sync:safe]

## [1.2.3] - 2026-09-12

### Added

- Plan **workflow context** (principi suite Scribe): evidence-first, maturity Discover→Agents, Sidekick/Guide Me mapping [sync:safe]
- `session-progress` 1.0.0 → 1.1.0: Capture/Evidence — progress = lavoro reale; stuck → priorità [sync:safe]

### Changed

- `/cycle` Plan: cita evidence-first e workflow context prima di Act [sync:safe]

## [1.2.2] - 2026-09-12

### Added

- Plan semantic layer: **capability-first** + **70/20/10** + pin glossario/BC vivi (Haara / enterprise semantic layer) [sync:safe]
- `ubiquitous-language` 1.0.0 → 1.1.0: glossario = ontologia operativa (entità, relazioni, regole) [sync:safe]
- `bounded-context` 1.0.0 → 1.1.0: Fit-to-whole / anti-silo sul backbone BC [sync:safe]

### Changed

- `/cycle` Plan: cita capability-first e 70/20/10 prima di Act [sync:safe]

## [1.2.1] - 2026-09-12

### Added

- Pin [github-spec-kit-source.md](references/github-spec-kit-source.md): mappa Spec-Driven Development (constitution→converge) → slash a-harness; adopt/non-adopt espliciti [sync:safe]
- `sustainable-pace` 1.1.0 → 1.1.1: passo converge post-`/ready` [sync:safe]

### Changed

- `/cycle` Plan: clarify + analyze cross-artefatto; `/ready` + slice residuo = converge (no silent expand) [sync:safe]
- `sustainable-pace`, `harness-architecture`, agent, handoff-from-gherkin: puntatori Spec Kit [sync:safe]

## [1.2.0] - 2026-09-12

### Added

- `tdd-red` 1.1.0: sezione obbligatoria **Pre-ottimizzazioni** (Prompt lean, Anti context-bloat, Delega per competenza) prima di scrivere i test [sync:review]
- `tdd-green` 1.1.0: pre-ottimizzazioni ereditate/riaffermate da RED (no re-espansione prompt/context; mappa deleghe) [sync:review]

### Changed

- Slash `/red` `/green` `/cycle` + Deleghe: citano pre-ottimizzazioni e Steward [sync:review]

## [1.1.8] - 2026-09-12

### Changed

- `cursor-hooks-recipe.md`: esempio leggero `stop` → whitelist (no `afterFileEdit` → full pre-commit); punta a `consumer-platform-hygiene.md` [sync:safe]

## [1.1.7] - 2026-09-12

### Added

- Reference `consumer-platform-hygiene.md`: whitelist `.cursor`, commit-scope, `test-coverage` / `check-dead-code`, hooks leggeri [sync:safe]
- `platform-api` 1.1.1 → 1.1.2: tabella target opzionali + puntatore hygiene [sync:safe]

## [1.1.6] - 2026-09-08

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.4` (scaffold commit staged-only) [sync:safe]

### Changed

- Export pack Claude (`scripts/export-discovery-claude.sh`) include `a-harness`

## [1.1.5] - 2026-09-08

### Added

- `platform-api`: regole env-flag (`envFlagEnabled`, no `Boolean(process.env)`) e dual-canon asset (`check-parity` / `sync-assets`) [sync:safe]
- `makefile-template.mk`: stub opzionali `check-parity` / `sync-assets`; `pre-commit` dipende da parity [sync:safe]

## [1.1.4] - 2026-09-04

### Changed

- Appreso da sessione: ownership docs (SKILL/meta/manuale) + razionalizzazione per dedup senza togliere gate/competenze; `/slice`/`/cycle` solo in SKILL `[sync:safe]`
- Docs `harness-engineering.md` § Evoluzione e manutenzione (punti 5–6)

## [1.1.3] - 2026-09-04

### Changed

- Razionalizzazione senza perdita di gate: canone ownership docs (SKILL operativo, harness-engineering meta, manuale umano)
- Merge `five-layer` + `seven-stack` → `references/harness-architecture.md`
- Merge pin explainx/thetoolnerd/claudeskills → `references/pin-curated-lists.md`
- Policy evaluation points → `permission-modes.md`; effort map → `extension-template.md`
- Checklist steward → `references/steward-audit-checklist.md`; slim `steward` competency
- SKILL / agent / extension snelliti (no duplicazione principi/deleghe/indici) `[sync:safe]`

### Removed

- `five-layer-harness.md`, `seven-stack-harness.md`, `policy-evaluation-points.md`, `effort-map-template.md`
- `explainx-harness-source.md`, `thetoolnerd-harness-source.md`, `claudeskills-harness-source.md` (contenuto in pin-curated-lists)

## [1.1.2] - 2026-09-02

### Added

- Manuale utente sviluppatori: `docs/a-harness-manuale-utente.md` (§13 riferimento comandi stile man)

### Changed

- Appreso da sessione: canone man §13; chiarire perimetro prima di documentare «tutti» i comandi `[sync:safe]`
- SKILL: puntatore man + regola scope documentazione comandi
- Docs `harness-engineering.md` § Evoluzione punto 4 (documentazione comandi)

## [1.1.1] - 2026-09-02

### Changed

- Appreso da sessione: processo fonti → pin/piano → execute (no edit `.plan.md` in implementazione) `[sync:safe]`
- Docs `harness-engineering.md` § Evoluzione da fonti esterne

## [1.1.0] - 2026-09-02

### Added

- Competenze: `session-progress`, `when-stuck`, `functional-core`
- Slash `/progress`; Plan→Act; bootstrap profiles minimal|standard
- Reference: five-layer, seven-stack, component-decision, permission-modes, policy points, pr-proof, hooks recipe, effort/freeze/progress/learnings/changelog templates
- Pin 9 fonti esterne (`*-source.md`)
- Docs: omonimi Harness, maturity L3, Agent=Model+Harness
- Appreso da sessione: skill-layer positioning, Skills/MCP/Hooks mnemonic, non-goals runtime esterni `[sync:safe]`

### Changed

- `sustainable-pace` — medium slice, PR budget, anti-lazy-delete, PR-as-proof
- `steward` — CI-first, scorecard, freeze, promote→hook/Make
- `platform-api` — bootstrap profiles, no autonomy without make test
- `context-budget` — offload FS, progressive disclosure
- SKILL/agents/extension-template/scaffold → 1.1.0

## [1.0.0] - 2026-09-01

### Added

- L1 Meta-Harness: ciclo TDD XP (Red/Green/Refactor), Steward infra, guardrail DDD
- Competenze: `context-budget`, `sustainable-pace`, `platform-api`, `tdd-red`, `tdd-green`, `tdd-refactor`, `steward`, `ubiquitous-language`, `bounded-context`, `anti-corruption-layer`, `aggregate-root`
- Slash: `/slice`, `/red`, `/green`, `/refactor`, `/cycle`, `/ready`, `/steward`, `/bootstrap`
- Reference: makefile-template, harness-scaffold, glossary-template, bounded-context-map, handoff-from-gherkin
- Guida operativa: `docs/harness-engineering.md`
