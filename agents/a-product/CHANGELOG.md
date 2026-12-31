# Changelog — a-product

## [2.3.6] - 2026-12-31

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.24.0->1.24.1 (delta del padre 1.24.1: `/commit` 1.4.3 forza il passo 1 sulla CLI Laya con path assoluto, unica che emette l'eco `request_hash` per l'auto-voto; nessun figlio ridefinisce `/commit` e nessun body partecipa all'auto-voto — voce su `commands/`, agent-versioning.md §L0-infrastructure, body invariato). Bump patch.

## [2.3.5] - 2026-12-29

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.23.4->1.24.0 (delta del padre 1.24.0: uscita in italiano comprensibile come vincolo di canone — contenuto ereditato, nessun contrasto nel body del figlio e nessun percorso di mount citato; body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [2.3.4] - 2026-12-18

### Changed

- - Sync selettivo [sync:safe]: re-pin `extends-version` 1.22.0->1.23.4 (delta del padre L0 1.23.0-1.23.4: contenuti reference/command ereditati senza contrasto — ghost-file tool-pitfalls (HT-057), fix flush tag a squadrella (HT-062), glossa feat in /commit 1.4.2 (HT-033), learn 1.11.10-1.11.11; nessun [sync:breaking] nel range, nessun percorso di mount citato nel figlio -> body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [2.3.3] - 2026-12-13

### Changed

- Allineato a a-agentzero 1.22.0: re-pin `extends-version` (1.20.0 → 1.22.0). Voci pendenti 1.21.0 (cintura toth HT-066 su `agent-commit.sh`, tooling) e 1.22.0 (pin corpus `google/skills`, reference additive) — nessun cambio al body ([sync:safe]).

## [2.3.2] - 2026-12-11

### Changed

- Sync L0 a-agentzero `extends-version` 1.19.0 → 1.20.0: nessuna voce pending che tocchi questo bundle; re-pin [sync:safe].

## [2.3.1] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.18.0→1.19.0 (delta del padre a-agentzero 1.19.0: nuova skill `skill-creator` + `scripts/skill_qa.py` + §Discernimento + §co-autoria in `/document` 1.1.0 + pin `references/anthropic-skills-source.md` (corpus anthropic-skills) — body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [2.3.0] - 2026-12-10

### Added

- Nuove competenze `deck-authoring` (1.0.0) e `docx-authoring` (1.0.0): deliverable pptx/Marp e Word con narrazione one-message-per-slide, speaker notes, QA triple e verifica di riapertura. Distillate da `anthropics/skills` `pptx`/`docx` (Apache 2.0, pin `a-agentzero/references/anthropic-skills-source.md`); non adottati pptxgenjs/html2pptx/docx-js, unpack/XML/repack e redlining nativo.

### Changed

- `gherkin` 1.1.17→1.1.18: nuova reference `references/e2e-playwright-harness.md` per l'esecuzione E2E su app locali (decision tree, reconnaissance-then-action, prove su file) distillata da `anthropics/skills/webapp-testing`; usa il ponte playwright del canone, non gli script upstream.

## [2.2.13] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.3→1.18.0 (delta del padre a-agentzero 1.18.0: MCP a punto unico — registry `mcp-endpoints.json` + client `mcp_registry.py` + tool gateway mcp_catalog/mcp_call/mcp_report; body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [2.2.12] - 2026-12-04

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.2→1.17.3 (delta del padre: solo testo della descrizione skill utility `sync`, body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [2.2.11] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.17.1→1.17.2 (HT-025 batch: tag `[sync:*]` retro-apposti sulle voci 1.15.0–1.17.1, mitigazione della race sul work-tree in `commands/commit.md` §Isolamento index 1.4.0, `L2_HARNESS` del Makefile riallineato a `harness-hal`): delta interamente infrastruttura e annotazioni L0, `commands/` e `competencies/` del bundle L1 non toccati → body invariato, solo `extends-version` + bump patch (regola 4 di `agent-versioning.md`).

## [2.2.10] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.14.0→1.17.1: delta interamente infrastrutturale L0 nel range 1.14.0→1.17.1: slice v0-toth-index (`scripts/toth_index.py` + artefatto `references/toth-index.json`), gate `check-toth-index` nel Makefile, `COMMAND_SOURCE_OVERRIDES` (HT-017), §Manutenzione di `references/toth-routing-rules.md`, terzo tier SSH di `scripts/git-push-auth.sh` (HT-019), sotto-sezione pin SHA per corpus esterni in `references/l1-from-proto.md` (HT-015). `git diff --name-only 37215df..HEAD` su `commands/` e `competencies/` è vuoto → nessuna modifica al body (regola 4 di `agent-versioning.md`): solo `extends-version` + bump patch. Policy additiva, zero collisioni.

## [2.2.9] - 2026-11-20

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.13.11→1.14.0 (chiusura catena STALE post-HT-014 sul canone `a-agentzero`), bump patch.

## [2.2.8] - 2026-11-19

### Changed

- Sync selettivo [sync:safe] con a-agentzero 1.13.11: assorbite le regole di governance 1.13.9 (regola 14 flush→commit+push nello stesso turno; regole 15-16 worktree-land e § «Layout canonico» AGENT-PROTOCOL), la guardia 1.13.10 di `link-workspace-skills.sh` (rigenerazione ammessa solo da hal_gateway) e la rimozione 1.13.11 delle L2 di progetto dal mirror (ora nei repo proprietari). Policy additiva: collisione assente per grep, nessun passaggio del testo L1 toccato.

## [2.2.7] - 2026-11-18

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.5→1.13.9 (`/sync !`, conferma umana): voci pending solo infrastruttura L0 — regola 14 flush-transazione (commit+push dei soli file toccati su master), `.wt-extra` e fix registry-symlink in `agent-worktree.sh new`, builder test `wt_scratch` con self-test, regole 15-16 e § «Layout canonico» in AGENT-PROTOCOL. Nessun impatto sul body di a-product: `extends-version` allineata, bump patch, nessuna ricetta locale.

## [2.2.6] - 2026-11-18

### Changed

- Sync con L0 (`/sync !`): `extends-version` allineata 1.13.3→1.13.5; le voci pending del padre sono solo tooling (comando L0 `commit` 1.1.1/1.1.2, telemetria `token_budget` session_id) — nessun delta sul body di `a-product`, ricetta `[sync:safe]` §Versionamento (comandi/deploy non toccano il body L1). Bump patch via `agent-version.sh`; entry integrata a mano con dichiarazione (lo script non scrive il CHANGELOG).

## [2.2.5] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.3 (commit L0: passo 7 auto-voto post-commit T-33B98, gate steward risolto con ok esplicito): `extends-version` allineato, bump patch, nessun cambio al body.

## [2.2.4] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.2 (voci solo infrastruttura L0: nota Tool `graph` 1.0.4 — builder handoff da consumer in `agents/scripts/harness-prompt-builder.sh`, e tool-pitfalls learn 1.6.4): `extends-version` allineato, bump patch, nessun cambio al body.

## [2.2.3] - 2026-11-01

### Changed

- Sync L0 a-agentzero `extends-version` 1.13.0 → 1.13.1: voce pending = sola aggiunta documentale `references/extension-scaffold.md` §4–5 (contratto naming loader per skill L2: `name` kebab-case pari alla directory; nessun delta di protocollo) [sync:safe]; body L1 invariato

## [2.2.2] - 2026-10-30

### Changed

- Sync L0 a-agentzero `extends-version` 1.12.0 → 1.13.0: voci pending = quattro regole di protocollo in `AGENT-PROTOCOL.md` (§ contesto, dichiarazioni, cache: append-only dichiarazioni iniettate, mai reinserire `reasoning_content`, ordering static-first, retention provider) e fix infrastrutturale `scripts/sync-agents.sh` § `report_workspace_links` [sync:safe]; body L1 invariato

## [2.2.1] - 2026-10-28

### Changed

- Sync L0 a-agentzero `extends-version` 1.11.0 → 1.12.0: voci pending solo infrastruttura L0 (comandi canonici cycle/graph, agent-todo.py flush, utility learn 1.5.0) [sync:safe]; body L1 invariato

## [Unreleased] - 2026-10-20

### Changed

- Rimossi riferimenti a Cursor nei percorsi: `.cursor/skills/` → `.agents/skills/`, `.cursor/product/` → `product/`, `.cursor/brands/` → `brands/`. Versioni: `market-public-data` 1.0.1, `gherkin` 1.1.17, `jtbd` 1.1.11, `personas` 1.0.21, `personas.template.md` 0.1.1 [sync:safe]

## [Unreleased]

### Changed

- Allineato a a-agentzero 1.8.0; body L1 invariato [sync:safe]
- Allineato a a-agentzero 1.8.5; body L1 invariato [sync:safe]

## [2.1.0] - 2026-10-02

### Added

- System 1 (Laya) Gating in Product Discovery: pre-filtro di intake (`router.py routing`), scoring euristico di backlog (`router.py score`) e categorizzazione rapida JTBD/ODI prima di attivare le analisi approfondite System 2 [sync:safe]

## [1.2.2] - 2026-09-18

### Changed

- Sync padre: extends-version a-agentzero → 1.6.15 (lean L0 cmds) [sync:safe]

## [1.2.1] - 2026-09-17

### Added

- Frontmatter `model: orcarouter/deepseek/deepseek-v4-flash-free` + `model-fallback: cursor-default` (OrcaRouter preferred; Cursor default se non raggiungibile) [sync:safe]
- Sync L0 a-agentzero `extends-version: 1.6.14` (preferred model frontmatter) [sync:safe]

## [1.2.0] - 2026-09-15

### Added

- Anti–**Build Trap** intake (Outcome vs Output, Success signal, reframe/`a-po` `/triage`) [sync:review]
- **Product Kata** light nello operating flow (Direction → Current state → Obstacles → Experiment path) [sync:review]
- Reference [references/escaping-build-trap-map.md](references/escaping-build-trap-map.md) [sync:safe]

### Changed

- Output contract outcome-first + learning / next Kata step; agents allineati [sync:review]

## [1.1.1] - 2026-09-15

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.13` (/learn ! ToDo+docs pointer) [sync:safe]

## [1.1.0] - 2026-09-15

### Added

- § **Profilo B2B** (flow, Cascata post-strategia GTM, Pilot fit check) — canone da fold `a-b2b` [sync:review]

### Changed

- Pin `extends-version` a-agentzero → 1.6.12; `a-b2b` = facade ingresso, non orchestra peer separata [sync:review]

## [1.0.0] - 2026-09-15

### Changed

- Pin `extends-version` a-agentzero → 1.6.11 (registry birth) [sync:safe]

### Added

- L1 peer orchestrator: intake + delegation matrix (a-po, personas, jtbd, gherkin, enrichment; B2B → a-b2b)
- Non-goals freeze: no PRD authoring, no enrichment/BDD execution
- `deploy.sh`, `agents/a-product.md`, `extension-template.md` [sync:review]
