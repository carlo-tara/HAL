# Changelog — a-copywriter

## [1.7.19] - 2026-12-31

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.24.0->1.24.1 (delta del padre 1.24.1: `/commit` 1.4.3 forza il passo 1 sulla CLI Laya con path assoluto, unica che emette l'eco `request_hash` per l'auto-voto; nessun figlio ridefinisce `/commit` e nessun body partecipa all'auto-voto — voce su `commands/`, agent-versioning.md §L0-infrastructure, body invariato). Bump patch.

## [1.7.18] - 2026-12-29

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.23.4->1.24.0 (delta del padre 1.24.0: uscita in italiano comprensibile come vincolo di canone — contenuto ereditato, nessun contrasto nel body del figlio e nessun percorso di mount citato; body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [1.7.17] - 2026-12-18

### Changed

- - Sync selettivo [sync:safe]: re-pin `extends-version` 1.22.0->1.23.4 (delta del padre L0 1.23.0-1.23.4: contenuti reference/command ereditati senza contrasto — ghost-file tool-pitfalls (HT-057), fix flush tag a squadrella (HT-062), glossa feat in /commit 1.4.2 (HT-033), learn 1.11.10-1.11.11; nessun [sync:breaking] nel range, nessun percorso di mount citato nel figlio -> body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [1.7.16] - 2026-12-13

### Changed

- Allineato a a-agentzero 1.22.0: re-pin `extends-version` (1.20.0 → 1.22.0). Voci pendenti 1.21.0 (cintura toth HT-066 su `agent-commit.sh`, tooling) e 1.22.0 (pin corpus `google/skills`, reference additive) — nessun cambio al body ([sync:safe]).

## [1.7.15] - 2026-12-11

### Changed

- Sync L0 a-agentzero `extends-version` 1.19.0 → 1.20.0: nessuna voce pending che tocchi questo bundle; re-pin [sync:safe].

## [1.7.14] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.18.0→1.19.0 (delta del padre a-agentzero 1.19.0: nuova skill `skill-creator` + `scripts/skill_qa.py` + §Discernimento + §co-autoria in `/document` 1.1.0 + pin `references/anthropic-skills-source.md` (corpus anthropic-skills) — body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.7.13] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.3→1.18.0 (delta del padre a-agentzero 1.18.0: MCP a punto unico — registry `mcp-endpoints.json` + client `mcp_registry.py` + tool gateway mcp_catalog/mcp_call/mcp_report; body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.7.12] - 2026-12-04

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.2→1.17.3 (delta del padre: solo testo della descrizione skill utility `sync`, body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.7.11] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.17.1→1.17.2 (HT-025 batch: tag `[sync:*]` retro-apposti sulle voci 1.15.0–1.17.1, mitigazione della race sul work-tree in `commands/commit.md` §Isolamento index 1.4.0, `L2_HARNESS` del Makefile riallineato a `harness-hal`): delta interamente infrastruttura e annotazioni L0, `commands/` e `competencies/` del bundle L1 non toccati → body invariato, solo `extends-version` + bump patch (regola 4 di `agent-versioning.md`).

## [1.7.10] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.14.0→1.17.1: delta interamente infrastrutturale L0 nel range 1.14.0→1.17.1: slice v0-toth-index (`scripts/toth_index.py` + artefatto `references/toth-index.json`), gate `check-toth-index` nel Makefile, `COMMAND_SOURCE_OVERRIDES` (HT-017), §Manutenzione di `references/toth-routing-rules.md`, terzo tier SSH di `scripts/git-push-auth.sh` (HT-019), sotto-sezione pin SHA per corpus esterni in `references/l1-from-proto.md` (HT-015). `git diff --name-only 37215df..HEAD` su `commands/` e `competencies/` è vuoto → nessuna modifica al body (regola 4 di `agent-versioning.md`): solo `extends-version` + bump patch. Policy additiva, zero collisioni.

## [1.7.9] - 2026-11-20

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.13.11→1.14.0 (chiusura catena STALE post-HT-014 sul canone `a-agentzero`), bump patch.

## [1.7.8] - 2026-11-19

### Changed

- Sync selettivo [sync:safe] con a-agentzero 1.13.11: assorbite le regole di governance 1.13.9 (regola 14 flush→commit+push nello stesso turno; regole 15-16 worktree-land e § «Layout canonico» AGENT-PROTOCOL), la guardia 1.13.10 di `link-workspace-skills.sh` (rigenerazione ammessa solo da hal_gateway) e la rimozione 1.13.11 delle L2 di progetto dal mirror (ora nei repo proprietari). Policy additiva: collisione assente per grep, nessun passaggio del testo L1 toccato.

## [1.7.7] - 2026-11-18

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.5→1.13.9 (`/sync !`, conferma umana): voci pending solo infrastruttura L0 — regola 14 flush-transazione (commit+push dei soli file toccati su master), `.wt-extra` e fix registry-symlink in `agent-worktree.sh new`, builder test `wt_scratch` con self-test, regole 15-16 e § «Layout canonico» in AGENT-PROTOCOL. Nessun impatto sul body di a-copywriter: `extends-version` allineata, bump patch, nessuna ricetta locale.

## [1.7.6] - 2026-11-18

### Changed

- Sync con L0 (`/sync !`): `extends-version` allineata 1.13.3→1.13.5; le voci pending del padre sono solo tooling (comando L0 `commit` 1.1.1/1.1.2, telemetria `token_budget` session_id) — nessun delta sul body di `a-copywriter`, ricetta `[sync:safe]` §Versionamento (comandi/deploy non toccano il body L1). Bump patch via `agent-version.sh`; entry integrata a mano con dichiarazione (lo script non scrive il CHANGELOG).

## [1.7.5] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.3 (commit L0: passo 7 auto-voto post-commit T-33B98, gate steward risolto con ok esplicito): `extends-version` allineato, bump patch, nessun cambio al body.

## [1.7.4] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.2 (voci solo infrastruttura L0: nota Tool `graph` 1.0.4 — builder handoff da consumer in `agents/scripts/harness-prompt-builder.sh`, e tool-pitfalls learn 1.6.4): `extends-version` allineato, bump patch, nessun cambio al body.

## [1.7.3] - 2026-11-01

### Changed

- Sync L0 a-agentzero `extends-version` 1.13.0 → 1.13.1: voce pending = sola aggiunta documentale `references/extension-scaffold.md` §4–5 (contratto naming loader per skill L2: `name` kebab-case pari alla directory; nessun delta di protocollo) [sync:safe]; body L1 invariato

## [1.7.2] - 2026-10-30

### Changed

- Sync L0 a-agentzero `extends-version` 1.12.0 → 1.13.0: voci pending = quattro regole di protocollo in `AGENT-PROTOCOL.md` (§ contesto, dichiarazioni, cache: append-only dichiarazioni iniettate, mai reinserire `reasoning_content`, ordering static-first, retention provider) e fix infrastrutturale `scripts/sync-agents.sh` § `report_workspace_links` [sync:safe]; body L1 invariato

## [1.7.1] - 2026-10-28

### Changed

- Sync L0 a-agentzero `extends-version` 1.11.0 → 1.12.0: voci pending solo infrastruttura L0 (comandi canonici cycle/graph, agent-todo.py flush, utility learn 1.5.0) [sync:safe]; body L1 invariato

## [Unreleased]

### Changed

- Allineato a a-agentzero 1.8.0; body L1 invariato [sync:safe]
- Allineato a a-agentzero 1.8.5; body L1 invariato [sync:safe]

## [1.6.0] - 2026-10-02

### Added

- System 1 (Laya) Gating in Copywriting: routing rapido dei formati di copy (`router.py routing`), scoring anti-AI per il rilevamento di cliché (`router.py score`) e selezione del registro prima di attivare i loop di humanization System 2 [sync:safe]

## [1.5.7] - 2026-09-18

### Changed

- Sync padre: extends-version a-agentzero → 1.6.15 (lean L0 cmds) [sync:safe]

## [1.5.6] - 2026-09-17

### Added

- Frontmatter `model: orcarouter/openai/gpt-4o-mini` + `model-fallback: cursor-default` (OrcaRouter preferred; Cursor default se non raggiungibile) [sync:safe]
- Sync L0 a-agentzero `extends-version: 1.6.14` (preferred model frontmatter) [sync:safe]

## [1.5.5] - 2026-09-15

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.13` (/learn ! ToDo+docs pointer) [sync:safe]

## [1.5.4] - 2026-09-15

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.12` (a-product § Profilo B2B / a-b2b facade) [sync:safe]

## [1.5.3] - 2026-09-15

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.11` (registry a-product) [sync:safe]

## [1.5.2] - 2026-09-15

### Changed

- Appreso da sessione: Reason why in description + regole di ingaggio subagent [sync:safe]

## [1.5.1] - 2026-09-08

### Changed

- Sync L0 a-agentzero `extends-version: 1.6.4` (scaffold commit staged-only) [sync:safe]

## [1.5.0] - 2026-09-07

### Added

- `references/five-copy-blocks.md`: Pain → Promise → Proof per lettore impulsivo; landing breve; no invent proof; stub Constraints/Curiosity [sync:review]
- Ispirazione: Substack Gargiulo ep.1 (5 Copy Blocks) — distillata, non mega-prompt vendor

### Changed

- `publication-types.md` § Landing allineata ai 3 blocchi + max 5 bullet
- Brief minimo + lettura selettiva + tabella output per landing persuasiva

## [1.4.3] - 2026-08-20

### Added

- Sezione microcopy UI/dashboard (frasi corte, verbi d’azione, no formule verbose; Never inject → humanizer) [sync:review]

## [1.4.2] - 2026-08-15

### Changed

- Sync L0 1.6.3 (`extends-version: 1.6.3`): git-track L2 sotto `.gitignore` [sync:safe]

## [1.4.1] - 2026-08-15

### Changed

- Sync L0 1.6.2 (`extends-version: 1.6.2`): registry a-po/a-enrichment + l1-from-proto CC BY-NC-SA distill-only [sync:safe]

## [1.4.0] - 2026-08-13

### Added

- `publication-types.md`: workflow JSON-first (+ render) per contenuti strutturati newsletter/promo/carousel [sync:review]
- `extension-template.md`: guida skill voice dedicata (`*-voice` / voice-as-brand) [sync:review]

### Changed

- `tono-di-voce` 1.0.2: voice-as-brand, gerarchia brand vs voice skill [sync:review]
- Sync L0 1.5.7–1.6.0 (`extends-version: 1.6.0`): l1-from-proto, humanizer Never inject, registry `a-b2b` [sync:safe]

## [1.3.0] - 2026-08-13

### Added

- Humanizer 1.2.0 + italiano-locale 1.2.0: grammatica LLM, leak conversazionale, Trova, voce misurata/osservata, registri/canali, segnali misurabili (da italiano-scrittura-anti-ai; senza iniezione anima) [sync:review]

### Changed

- Workflow/checklist: radar stesura, Trova, grammatica LLM, canali lettore opzionali [sync:review]

## [1.2.0] - 2026-08-13

### Added

- Humanizer 1.1.0: Never inject, tier A/B/C, P0–P2, mode detect/edit, patch vs rewrite, tolerance per tipo, second-pass obbligatorio [sync:review]

### Changed

- Workflow e checklist orchestratore allineati a humanizer 1.1.0; companion `agents/a-copywriter.md` aggiornato [sync:review]

## [1.1.10] - 2026-08-07

### Changed

- Sync L0 1.5.6: L1 `a-charts` registry/discovery → solo extends-version [sync:safe]

## [1.1.9] - 2026-08-03

### Changed

- Sync L0 1.5.5; `tono-di-voce` L1 1.0.2 (voice-as-brand) [sync:review]

## [1.1.8] - 2026-08-03

### Changed

- Sync L0 1.5.4: `/sync <` generalizzazione L2 → solo extends-version [sync:safe]

## [1.1.7] - 2026-08-03

### Added

- publication-types: contenuto strutturato JSON-first (+ render) [sync:review]

### Changed

- Sync L0 1.5.3; `tono-di-voce` L1 1.0.1 (brand vs voice skill) [sync:review]

## [1.1.6] - 2026-07-28

### Changed

- Sync L0 1.5.2: `l1-from-proto` corpus skill esterni (vendor+pin) → solo extends-version [sync:safe]

## [1.1.5] - 2026-07-27

### Changed

- Sync L0 1.5.1: `[sync:safe]` comandi/deploy → solo extends-version [sync:safe]

## [1.1.4] - 2026-07-27

### Changed

- Sync L0 1.5.0: comandi Cursor L0 ereditabili (`commands/`) [sync:safe]

## [1.1.3] - 2026-07-27

### Changed

- Sync L0 1.4.1: `po-interviewer`/discovery opt-in (non adottato); regola authorship proto [sync:safe]

## [1.1.2] - 2026-07-27

### Changed

- Sync L0 1.3.1: file dati ≠ competenze [sync:safe]

## [1.1.1] - 2026-07-27

### Changed

- Sync L0 1.3.0: protocollo competenze (L0 opzionale, asset fuori, cross-dominio) [sync:safe]

## [1.1.0] - 2026-07-27

### Added

- Competenze modulari L1: `tono-di-voce`, `humanizer`, `italiano-locale` sotto `competencies/` [sync:review]
- Orchestratore SKILL.md: workflow brief → tono → draft → humanizer → italiano-locale → checklist [sync:review]
- Template L2: sezione/directory `competencies/{id}/` per override [sync:review]

### Changed

- Sync L0 1.2.0: protocollo competenze path-based; `extends-version: 1.2.0` [sync:review]
- Reference spostati da `references/` alle competenze (vedi mapping sotto) [sync:breaking]

### Removed

- Directory `a-copywriter/references/` (contenuti migrati in `competencies/*/references/`) [sync:breaking]

**Mapping reference → competenza:**

| Ex path                             | Nuovo path                                 |
| ----------------------------------- | ------------------------------------------ |
| `references/scrittura-inclusiva.md` | `competencies/tono-di-voce/references/`    |
| `references/anti-ai-it.md`          | `competencies/humanizer/references/`       |
| `references/humanizer-loop.md`      | `competencies/humanizer/references/`       |
| `references/scrittura-umana.md`     | `competencies/humanizer/references/`       |
| `references/editing-avanzato.md`    | `competencies/humanizer/references/`       |
| `references/purismo-italiano.md`    | `competencies/italiano-locale/references/` |
| `references/italiano-vivo.md`       | `competencies/italiano-locale/references/` |

Restano in root: `publication-types.md`, `brand-brief-template.md`, `extension-template.md`.

## [1.0.2] - 2026-07-16

### Changed

- Sync L0 1.1.2: skill `/sync` (deploy + report versioni) [sync:safe]

## [1.0.1] - 2026-07-13

### Changed

- Sync L0 1.1.1: sezione Apprendimento da sessione; rimosso riferimento a `GuideStile/` assente nel repo [sync:safe]

## [1.0.0] - 2026-07-13

### Added

- Baseline iniziale — workflow Humanizer, anti-AI, purismo, scrittura inclusiva
- Campi `version` e `extends-version: 1.0.0` (allineato a a-agentzero 1.0.0) [sync:safe]
