# Changelog — a-design

## [1.2.20] - 2026-12-31

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.24.0->1.24.1 (delta del padre 1.24.1: `/commit` 1.4.3 forza il passo 1 sulla CLI Laya con path assoluto, unica che emette l'eco `request_hash` per l'auto-voto; nessun figlio ridefinisce `/commit` e nessun body partecipa all'auto-voto — voce su `commands/`, agent-versioning.md §L0-infrastructure, body invariato). Bump patch.

## [1.2.19] - 2026-12-29

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.23.4->1.24.0 (delta del padre 1.24.0: uscita in italiano comprensibile come vincolo di canone — contenuto ereditato, nessun contrasto nel body del figlio e nessun percorso di mount citato; body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [1.2.18] - 2026-12-18

### Changed

- - Sync selettivo [sync:safe]: re-pin `extends-version` 1.22.0->1.23.4 (delta del padre L0 1.23.0-1.23.4: contenuti reference/command ereditati senza contrasto — ghost-file tool-pitfalls (HT-057), fix flush tag a squadrella (HT-062), glossa feat in /commit 1.4.2 (HT-033), learn 1.11.10-1.11.11; nessun [sync:breaking] nel range, nessun percorso di mount citato nel figlio -> body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [1.2.17] - 2026-12-13

### Changed

- Allineato a a-agentzero 1.22.0: re-pin `extends-version` (1.20.0 → 1.22.0). Voci pendenti 1.21.0 (cintura toth HT-066 su `agent-commit.sh`, tooling) e 1.22.0 (pin corpus `google/skills`, reference additive) — nessun cambio al body ([sync:safe]).

## [1.2.16] - 2026-12-11

### Changed

- Sync L0 a-agentzero `extends-version` 1.19.0 → 1.20.0: nessuna voce pending che tocchi questo bundle; re-pin [sync:safe].

## [1.2.15] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.18.0→1.19.0 (delta del padre a-agentzero 1.19.0: nuova skill `skill-creator` + `scripts/skill_qa.py` + §Discernimento + §co-autoria in `/document` 1.1.0 + pin `references/anthropic-skills-source.md` (corpus anthropic-skills) — body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.2.14] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.3→1.18.0 (delta del padre a-agentzero 1.18.0: MCP a punto unico — registry `mcp-endpoints.json` + client `mcp_registry.py` + tool gateway mcp_catalog/mcp_call/mcp_report; body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.2.13] - 2026-12-04

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.2→1.17.3 (delta del padre: solo testo della descrizione skill utility `sync`, body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.2.12] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.17.1→1.17.2 (HT-025 batch: tag `[sync:*]` retro-apposti sulle voci 1.15.0–1.17.1, mitigazione della race sul work-tree in `commands/commit.md` §Isolamento index 1.4.0, `L2_HARNESS` del Makefile riallineato a `harness-hal`): delta interamente infrastruttura e annotazioni L0, `commands/` e `competencies/` del bundle L1 non toccati → body invariato, solo `extends-version` + bump patch (regola 4 di `agent-versioning.md`).

## [1.2.11] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.14.0→1.17.1: delta interamente infrastrutturale L0 nel range 1.14.0→1.17.1: slice v0-toth-index (`scripts/toth_index.py` + artefatto `references/toth-index.json`), gate `check-toth-index` nel Makefile, `COMMAND_SOURCE_OVERRIDES` (HT-017), §Manutenzione di `references/toth-routing-rules.md`, terzo tier SSH di `scripts/git-push-auth.sh` (HT-019), sotto-sezione pin SHA per corpus esterni in `references/l1-from-proto.md` (HT-015). `git diff --name-only 37215df..HEAD` su `commands/` e `competencies/` è vuoto → nessuna modifica al body (regola 4 di `agent-versioning.md`): solo `extends-version` + bump patch. Policy additiva, zero collisioni.

## [1.2.10] - 2026-11-20

### Added

- Appreso da sessione (/learn ! 2026-11-20, autorizzazione esplicita dell'utente dal consumer `hal_mcp_docs`): riga «Delega consumer» nel blocco skill — `charts` è canone on-demand (catalogo MCP o terminale, niente mount globale) per il tool `docs_report` del consumer: report HTML con grafici d3.js v7 generati dal chunk-store. Bump patch frontmatter già applicato via `agent-version.sh` (1.2.9 → 1.2.10).

## [1.2.9] - 2026-11-19

### Changed

- Sync selettivo [sync:safe] con a-agentzero 1.13.11: assorbite le regole di governance 1.13.9 (regola 14 flush→commit+push nello stesso turno; regole 15-16 worktree-land e § «Layout canonico» AGENT-PROTOCOL), la guardia 1.13.10 di `link-workspace-skills.sh` (rigenerazione ammessa solo da hal_gateway) e la rimozione 1.13.11 delle L2 di progetto dal mirror (ora nei repo proprietari). Policy additiva: collisione assente per grep, nessun passaggio del testo L1 toccato.

## [1.2.8] - 2026-11-18

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.5→1.13.9 (`/sync !`, conferma umana): voci pending solo infrastruttura L0 — regola 14 flush-transazione (commit+push dei soli file toccati su master), `.wt-extra` e fix registry-symlink in `agent-worktree.sh new`, builder test `wt_scratch` con self-test, regole 15-16 e § «Layout canonico» in AGENT-PROTOCOL. Nessun impatto sul body di a-design: `extends-version` allineata, bump patch, nessuna ricetta locale.

Tutte le modifiche rilevanti a questo agente sono documentate in questo file.

Formato: [Keep a Changelog](https://keepachangelog.com/it/1.1.0/).
Versionamento: [Semantic Versioning](https://semver.org/lang/it/).

## [1.2.7] - 2026-11-18

### Changed

- Sync con L0 (`/sync !`): `extends-version` allineata 1.13.3→1.13.5; le voci pending del padre sono solo tooling (comando L0 `commit` 1.1.1/1.1.2, telemetria `token_budget` session_id) — nessun delta sul body di `a-design`, ricetta `[sync:safe]` §Versionamento (comandi/deploy non toccano il body L1). Bump patch via `agent-version.sh`; entry integrata a mano con dichiarazione (lo script non scrive il CHANGELOG).

## [1.2.6] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.3 (commit L0: passo 7 auto-voto post-commit T-33B98, gate steward risolto con ok esplicito): `extends-version` allineato, bump patch, nessun cambio al body.

## [1.2.5] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.2 (voci solo infrastruttura L0: nota Tool `graph` 1.0.4 — builder handoff da consumer in `agents/scripts/harness-prompt-builder.sh`, e tool-pitfalls learn 1.6.4): `extends-version` allineato, bump patch, nessun cambio al body.

## [1.2.4] - 2026-11-01

### Changed

- Sync L0 a-agentzero `extends-version` 1.13.0 → 1.13.1: voce pending = sola aggiunta documentale `references/extension-scaffold.md` §4–5 (contratto naming loader per skill L2: `name` kebab-case pari alla directory; nessun delta di protocollo) [sync:safe]; body L1 invariato

## [1.2.3] - 2026-10-30

### Changed

- Sync L0 a-agentzero `extends-version` 1.12.0 → 1.13.0: voci pending = quattro regole di protocollo in `AGENT-PROTOCOL.md` (§ contesto, dichiarazioni, cache: append-only dichiarazioni iniettate, mai reinserire `reasoning_content`, ordering static-first, retention provider) e fix infrastrutturale `scripts/sync-agents.sh` § `report_workspace_links` [sync:safe]; body L1 invariato

## [Unreleased]

### Changed

- illustrator 1.6.1 → 1.6.2: `scripts/generate-image.py` (ToDo N24, doc QwenCloud §connection reuse) — `http_json` riusa una connessione keep-alive `http.client` per host (`_CONNECTIONS`): il loop di `poll_synthesis_task` non apre più una TCP+TLS a ogni poll; retry con connessione nuova solo su drop keep-alive (RemoteDisconnected/BadStatusLine), timeout e altri errori di rete restano `URLError` senza retry (niente duplicazione di POST); `RuntimeError` su HTTP ≥ 400 preservato; rimossa frazione CJK residua nel messaggio di task terminale (sostituita con «non retryabile"); contratto in `tests/test_bundle_http_reuse.py` [sync:safe]

- illustrator 1.6.0 → 1.6.1: fix diagnostici in `scripts/generate-image.py` senza cambio di comportamento funzionale — if annidato multi-modal error combinato (SIM102), `seed` normalizzato con `cast("int | None", ...)` (nessun valore alterato), clausola `except urllib.error.URLError` portata prima di `OSError` nel blocco download (URLError è subclass: prima era irraggiungibile e i fallimenti di download venivano etichettati come "write output")

## [1.2.2] - 2026-10-28

### Fixed

- illustrator 1.5.9 → 1.6.0 (ToDo 2026-10-28, T12/T26): `poll_synthesis_task` passa a backoff esponenziale con intervalli per modalità (tabella doc QwenCloud: image 3s×1.5 cap 15s, video 15s×1.5 cap 60s, asr 5s×1.5), stati terminali completi (`CANCELED`/`UNKNOWN` sollevano subito invece di girare fino al timeout contro il limite 20 QPS) e raccolta multi-output con `finish_reason == "stop"`: output saltati segnalati su stderr e campo `partial` nel JSON dello script; contratto in `tests/test_illustrator_polling.py`

## [1.2.1] - 2026-10-28

### Changed

- Sync L0 a-agentzero `extends-version` 1.11.0 → 1.12.0: voci pending solo infrastruttura L0 (comandi canonici cycle/graph, agent-todo.py flush, utility learn 1.5.0) [sync:safe]; body L1 invariato

## [Unreleased]

### Changed

- Allineato a a-agentzero 1.8.0; body L1 invariato [sync:safe]
- Allineato a a-agentzero 1.8.5; body L1 invariato [sync:safe]

## [1.1.0] - 2026-10-02

### Added

- System 1 (Laya) Gating in Visual Design: routing rapido delle richieste visive (`router.py routing`), selezione automatica del tipo di grafico (`router.py choice`) e scoring di accessibilità WCAG prima di attivare le elaborazioni System 2 [sync:safe]

## [1.0.0] - 2026-10-01

### Added

- Creazione agente unificato a-design (L1).
- Unificazione di charts, illustrator e uiux come skill interne.
- Estensione da a-agentzero @ 1.6.15.
