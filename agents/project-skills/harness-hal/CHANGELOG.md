# Changelog — harness-hal

## [1.1.19] - 2027-01-02

### Changed

- Sync selettivo: re-pin `extends-version` 1.13.2→1.13.3 (a-harness 1.13.3). Bump patch. [allineamento catena L0←L1]

## [1.1.18] - 2027-01-02

### Changed

- Re-pin `extends-version` 1.13.1 → 1.13.2 (padre `a-harness`: corollario OBS-018 «genera vs dichiara»(promosso in L1)). Il principio generico vive ora solo in L1; qui resta solo lo specchio concreto del gateway.

## [1.1.17] - 2027-01-02

### Changed

- Re-pin `extends-version` 1.13.0 → 1.13.1 (padre `a-harness`: due policy L1 promosse da OBS-018/OBS-041 — specchi derivati → gate di drift, integrità dell'oracolo — fuse con la §Container del brief carlogandolfo_it nel merge 15f11f2×0e1c096). Bump patch.

## [1.1.16] - 2027-01-02

### Fixed

- Re-pin `extends-version` → a-harness **1.13.0** (era 1.12.5, STALE: a-harness era salito a 1.12.6 senza re-pin; ora 1.13.0 con la nuova §Container & artefatti runtime del brief di promozione carlogandolfo_it 2027-01-02). Cintura `version-chains` verde.

## [1.1.15] - 2027-01-01

### Fixed/Documented

- Tabella `Target Makefile`: aggiunta la riga `mcp-gate` mancante nello specchio CI. Nota operativa da /cycle HT-091/s1: il gate aggrega `events/mcp-calls.jsonl` condiviso tra sessioni e può essere rosso per telemetria preesistente (135 eventi non-ok dal 2026-12-10 alla run del 2027-01-01) — attribuire ai `ts` degli eventi prima di incolpare il diff.

## [1.1.14] - 2026-12-30

### Added

- Gate EVAL #eval (HT-097/HT-098) nella tabella Platform API: `make eval-suite` (6 eval aggregati in un verdetto con storico Δ su `benchmark/history/eval-suite.jsonl`) e `make eval-shadow` (replay/shadow/rollback di `SystemEvaluationEngine` su `events/mcp-calls.jsonl`). Regola in `AGENTS.md`: modifica a un profilo modello senza `eval-shadow` verde nello stesso commit = violazione di gate.

## [1.1.13] - 2026-12-29

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version: 1.12.5` (a-harness: uscita in italiano comprensibile come vincolo di canone, nessuna istruzione operativa delta). Registro: `product/session-learnings.md` [2026-12-29].

Formato Keep a Changelog + Semantic Versioning. Tag figli: `[sync:safe]`, `[sync:review]`, `[sync:breaking]`.

## [1.1.12] - 2026-12-18

### Added

- Blocco `Fonte canonica (famiglia harness — `/sync <` 2026-12-18)` come
  capofamiglia; pin `extends-version` 1.12.1 → 1.12.4.

## [1.1.11] - 2026-12-13

### Changed

- Allineato a a-harness 1.12.1 (catena → a-agentzero 1.22.0): re-pin `extends-version` (1.12.0 → 1.12.1). Nessun cambio al body ([sync:safe]).

## [1.1.10] - 2026-12-13

### Changed

- §Regola 6: il flusso canonico del selettore Zed (cataloghi `models/*.json` +
  `update_models.py`) è esplicitato come residente in hal_system2; gate
  `gateway_config.zed.enabled`; capacità/`max_tokens` lette dal `gateway_config`
  del catalogo (flag assente ⇒ `tools:false` misurato); `--apply` riscrive tutto
  `settings.json` perdendo i commenti JSONC (→ ToDo HT-064); `providers.yaml`
  montato ro e caricato all'avvio ⇒ restart orchestrator dopo edit ids; vieta
  l'esposizione di id non armati/serviti (`provider_not_armed` 404 = «unexpected
  error» in Zed) con probe obbligatorio (lista + chat reale, id nudo e prefissato).
  Fonte: `/learn !` sessione selettore Qwen4 2026-12-12/13.

## [1.1.9] - 2026-12-11

### Changed

- Description: aggiunto «Reason why:» e indizio d'uso «Usare per:» secondo il canone (gate `skill_qa`: WARN a zero). Nessun comportamento modificato.

## [1.1.8] - 2026-12-11

### Changed

- Sync L1 a-harness `extends-version` 1.11.12 → 1.12.0: re-pin [sync:safe] (riferimento `mcp-tool-design.md` nel padre).

## [1.1.7] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.11.10→1.11.12 (delta del padre a-harness: policy «Design dei tool MCP» + reference `mcp-tool-design.md`; re-pin padre anche a a-agentzero 1.19.0 — body invariato, regola 4 `agent-versioning.md`). Bump patch.

## [1.1.6] - 2026-12-10

### Changed

- Sync selettivo [sync:pin-only]: re-pin `extends-version` 1.11.9→1.11.10 (delta del padre a-harness: nuova policy L1, body del figlio invariato). Bump patch.

## [1.1.5] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.11.8→1.11.9 (delta del padre a-harness: solo re-pin verso L0 1.18.0, body invariato). Bump patch.

## [1.1.4] - 2026-12-04

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.11.7→1.11.8 (delta del padre a-harness: solo re-pin verso L0 1.17.3, body invariato). Bump patch.

## [1.1.3] - 2026-11-30

### Changed

- Sync selettivo `[sync:safe]` con a-harness 1.11.6→1.11.7: il delta del padre è puramente documentale e additivo (`references/harness-extended.md` §Quiet test execution — troncamento log test con `head_lines`/`tail_lines` nei cicli RED/GREEN), nessuna modifica agli obblighi del profilo; il delta L2 (Platform API root, path artefatti, profilo bootstrap, N/A documentati) resta valido senza riscrittura — solo `extends-version` + bump patch (regola 4 di `agent-versioning.md`).

## [1.1.2] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-harness 1.11.5→1.11.6 (a sua volta re-pinnato ad a-agentzero 1.17.2, HT-025): il delta del padre è infrastruttura/annotazione L0, quindi il delta L2 di questo profilo harness (Platform API root, path artefatti, profilo bootstrap, N/A documentati) resta valido senza modifiche — solo `extends-version` + bump patch (regola 4 di `agent-versioning.md`).

## [1.1.1] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-harness 1.11.4→1.11.5 (a sua volta allineato ad a-agentzero 1.17.1): il delta del padre è interamente infrastrutturale L0, quindi il delta L2 di questo profilo harness (Platform API root, path artefatti, profilo bootstrap, N/A documentati) resta valido senza modifiche — solo `extends-version` + bump patch (regola 4 di `agent-versioning.md`).

## [1.1.0] - 2026-11-22

### Added

- § «Bootstrap — Ontology sidecar (auto-ontology-mcp)»: il profilo `standard` di `/bootstrap` installa il side-car da ricetta codificata (pin file come fonte unica, gate sync→pytest→KPI-1, permessi 700/600, iscrizione Zed con backup e re-read sequenziale, cadenza mining `suggest_sql_attributes`/`save_example_query` con certificazione umana, rituale bump AO-2.1). Nasce dalla correzione dell'owner 2026-11-22: l'installazione era avvenuta a mano in chat; la procedura ora vive qui. Nessuno script: `/bootstrap` è una procedura L0 e il runtime resta fuori dal bundle.

## [1.0.8] - 2026-11-20

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` a-harness 1.11.1→1.11.4 (catena L2←L1 allineata al re-pin dei padri L1), bump patch.

## [1.0.7] - 2026-11-18

### Added

- Regola L2 7 «Rebuild Laya/orchestrator»: runtime in container built dai repo fratelli (`laya-gpu` da `/var/www/hal_system1`, orchestratore da `/var/www/hal_system2`); le modifiche a `hal_gateway` non raggiungono il servizio vivo senza `docker compose up -d --build` nel repo di build e verifica `/health`. Da `/learn !` sessione 2026-11-18.

## [1.0.6] - 2026-11-18

### Changed

- Sync selettivo [sync:safe] da a-harness 1.11.1 (`/sync !`): `extends-version` allineata 1.10.3→1.11.1; voci pending 1.10.4 (sync L0 tooling), 1.10.5 (policy «Costo del gate» + corollario «stdout=file»: eredità dal body L1, target N/A del L2 già allineati alla §Verità del gate), 1.11.0 (policy «Chiusura outcome-driven»: eredità pulita) e 1.11.1 (allineamento L0 tooling) — nessun cambio al body L2. Bump patch via `agent-version.sh`; entry integrata a mano con dichiarazione (lo script non scrive il CHANGELOG).

## [1.0.5] - 2026-11-09

### Added

- Tabella path artefatti, contesto Benchmark: aggiunti `scripts/gold_set_scoring.py` e `benchmark/config/gold_set.schema.json` (infra gold set HT-008: validazione item per famiglia, hit-rate + accuracy per fascia con soglie da `laya_gate`, CLI); nota «scoring gold set (HT-008)». Realineato al genitore committed: `extends-version` 1.10.2 → 1.10.3 (`a-harness` su origin; il 1.10.4 in working tree è di sessione parallela in corso, non referenziato) [sync:safe]

## [1.0.4] - 2026-11-09 (voce aggiunta postuma al bump del 2026-11-08)

### Changed

- Allineato a a-harness 1.10.2 (`extends-version` 1.10.1 → 1.10.2) nella passata di realineo catena del bundle; body L2 non impattato. Voce inserita il 2026-11-09: il bump era arrivato senza changelog (stesso pattern del mirror graph, corretto ora) [sync:safe]

## [1.0.3] - 2026-10-31

### Changed

- Allineato a a-harness 1.10.1 (`extends-version` 1.9.2 → 1.10.1; voci intermedie 1.10.0 (regole `/sync <` brainbeez) e 1.10.1 (policy «Copertura gate»), tutte `[sync:safe]`; body L2 non impattato, nessun delta da adattare) [sync:safe]

## [1.0.2] - 2026-10-25

### Added

- Bootstrap L2 HAL Gateway (profile standard): Platform API root mirror, path artefatti, N/A documentati, freeze config, mirror bundle `agents/`. _(voce retroattiva: CHANGELOG creato il 2026-10-31)_
