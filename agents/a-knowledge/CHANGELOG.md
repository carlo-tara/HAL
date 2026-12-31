# Changelog — a-knowledge

## [1.3.8] - 2026-12-31

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.24.0->1.24.1 (delta del padre 1.24.1: `/commit` 1.4.3 forza il passo 1 sulla CLI Laya con path assoluto, unica che emette l'eco `request_hash` per l'auto-voto; nessun figlio ridefinisce `/commit` e nessun body partecipa all'auto-voto — voce su `commands/`, agent-versioning.md §L0-infrastructure, body invariato). Bump patch.

## [1.3.7] - 2026-12-29

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.23.4->1.24.0 (delta del padre 1.24.0: uscita in italiano comprensibile come vincolo di canone — contenuto ereditato, nessun contrasto nel body del figlio e nessun percorso di mount citato; body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [1.3.6] - 2026-12-18

### Changed

- - Sync selettivo [sync:safe]: re-pin `extends-version` 1.22.0->1.23.4 (delta del padre L0 1.23.0-1.23.4: contenuti reference/command ereditati senza contrasto — ghost-file tool-pitfalls (HT-057), fix flush tag a squadrella (HT-062), glossa feat in /commit 1.4.2 (HT-033), learn 1.11.10-1.11.11; nessun [sync:breaking] nel range, nessun percorso di mount citato nel figlio -> body invariato, regola 4 di `agent-versioning.md`). Bump patch.

## [1.3.5] - 2026-12-17

### Added

- Reference `references/office-pack.md`: i 4 bundle vendor anthropics/skills
  (pdf, docx, xlsx, pptx + doc-coauthoring) mappati su `a-knowledge`/`pdf-ops`:
  cosa distillare on-demand, path locali, licenza Apache-2.0 citata.
- `references/extraction-matrix.md`: righe XLSX e PPTX nella matrice formato→tool.

## [1.3.4] - 2026-12-17

### Fixed

- Dispatch di `scripts/extract.py`: `run_extraction` passava la kwarg `mode=mode` a
  tutti gli estrattori, ma solo `extract_pdf_text` la accetta → `TypeError` su
  txt/md/rst, html, docx, epub. Ora la call-site ispega la firma (`inspect.signature`)
  e passa `mode` solo dove esiste.
- Fallback html: `check_python_package("beautifulsoup4")` importava il nome della
  distribution, non del modulo → senza trafilatura il ramo bs4 era irraggiungibile
  ("ERRORE: estrazione fallita" anche con bs4 installato). Corretto in `"bs4"`.

### Added

- Estrattori OOXML: `extract_xlsx` (openpyxl primario, fallback `zipfile`+XML
  sharedStrings/sheet) e `extract_pptx` (`zipfile`+XML, testo da elemento `a:t`),
  cablati in `EXTENSION_MAP` e `FORMAT_TOOLS`. Test di regressione nel consumer:
  `tests/test_extract_dispatch_n45.py` (6 casi, green).

## [1.3.3] - 2026-12-13

### Changed

- Allineato a a-agentzero 1.22.0: re-pin `extends-version` (1.20.0 → 1.22.0). Voci pendenti 1.21.0 (cintura toth HT-066 su `agent-commit.sh`, tooling) e 1.22.0 (pin corpus `google/skills`, reference additive) — nessun cambio al body ([sync:safe]).

## [1.3.2] - 2026-12-11

### Changed

- Sync L0 a-agentzero `extends-version` 1.19.0 → 1.20.0: nessuna voce pending che tocchi questo bundle; re-pin [sync:safe].

## [1.3.1] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.18.0→1.19.0 (delta del padre a-agentzero 1.19.0: nuova skill `skill-creator` + `scripts/skill_qa.py` + §Discernimento + §co-autoria in `/document` 1.1.0 + pin `references/anthropic-skills-source.md` (corpus anthropic-skills) — body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.3.0] - 2026-12-10

### Added

- Nuova skill `pdf-ops` (1.0.0) + `scripts/pdf_ops.py`: produzione/manipolazione PDF lato output (info/merge/split/extract/stamp/meta/encrypt/forms; pypdf + reportlab già nel gateway; CPU-first zero token). QA obbligatoria: riapertura del file generato. Distillato da `anthropics/skills/pdf` (Apache 2.0, pin `a-agentzero/references/anthropic-skills-source.md`); non adottati OCR (via `doc_extract needs_ocr`), pdfplumber, pdftk. Riga pdf-ops nella tabella Riferimenti. Bump minor.

## [1.2.5] - 2026-12-10

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.3→1.18.0 (delta del padre a-agentzero 1.18.0: MCP a punto unico — registry `mcp-endpoints.json` + client `mcp_registry.py` + tool gateway mcp_catalog/mcp_call/mcp_report; body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.2.4] - 2026-12-04

### Changed

- Sync selettivo [sync:safe]: re-pin `extends-version` 1.17.2→1.17.3 (delta del padre: solo testo della descrizione skill utility `sync`, body del figlio invariato — regola 4 di `agent-versioning.md`). Bump patch.

## [1.2.3] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.17.1→1.17.2 (HT-025 batch: tag `[sync:*]` retro-apposti sulle voci 1.15.0–1.17.1, mitigazione della race sul work-tree in `commands/commit.md` §Isolamento index 1.4.0, `L2_HARNESS` del Makefile riallineato a `harness-hal`): delta interamente infrastruttura e annotazioni L0, `commands/` e `competencies/` del bundle L1 non toccati → body invariato, solo `extends-version` + bump patch (regola 4 di `agent-versioning.md`).

## [1.2.2] - 2026-11-22

### Changed

- Sync selettivo `[sync:safe]` con a-agentzero 1.14.0→1.17.1: delta interamente infrastrutturale L0 nel range 1.14.0→1.17.1: slice v0-toth-index (`scripts/toth_index.py` + artefatto `references/toth-index.json`), gate `check-toth-index` nel Makefile, `COMMAND_SOURCE_OVERRIDES` (HT-017), §Manutenzione di `references/toth-routing-rules.md`, terzo tier SSH di `scripts/git-push-auth.sh` (HT-019), sotto-sezione pin SHA per corpus esterni in `references/l1-from-proto.md` (HT-015). `git diff --name-only 37215df..HEAD` su `commands/` e `competencies/` è vuoto → nessuna modifica al body (regola 4 di `agent-versioning.md`): solo `extends-version` + bump patch. Policy additiva, zero collisioni. Nota di merito: 1.17.1 introduce la regola di authorship per corpus esterni senza tag né release (pin SHA + script di aggiornamento), nata dalla catena Auto Ontology; questa skill la soddisfa già con il pin file `references/auto-ontology-source.md` e il passo 0 `product/contracts/ao-pin-drift.sh` (1.2.1, 2026-11-22) — nessun adattamento richiesto.

## [1.2.1] - 2026-11-22

### Changed

- Rituali AO-2.1 (passo 0, `references/auto-ontology-source.md`): il rilevamento del drift del pin è codificato in `product/contracts/ao-pin-drift.sh` invece di essere affidato alla memoria. Lo script confronta `version` al pin e a `origin/main` e distingue `IN-SYNC` / `DRIFT-NO-RELEASE` / `RELEASE-AVAILABLE` (`--strict` → exit 2 su release). Motivo: upstream non pubblica tag né release (le release sono i commit che bump-ano `version`, CONTRIBUTING reg. 5), quindi i 3 commit oltre il pin `0fb5ecf` del 2026-11-22 non erano una release e il pin restava valido. Policy additiva: nessun altro passo del rituale, nessuna delega e nessun mapping HAL modificati.

## [1.2.0] - 2026-11-20

### Added

- Delega al side-car **Knowledge & Ontology** (`auto-ontology-mcp`, MCP stdio) in §Deleghe: quando la domanda richiede fatti tipizzati/SQL con provenienza citabile, il destinatario è il side-car secondo il canone `docs/bounded-contexts.md` §«Routing delle domande» — **link, non copia**. Policy additiva: nessun passaggio esistente toccato; capitoli/documenti restano in carico alla pipeline CPU-first di questa skill. Contesto: `HT-013`, slice `docs/slices/AO1-sidecar-boundary.md` (AO-1.1). Laya choice sul bump rispondeva «major» — override System 2 (modifica additiva = minor, precedent commit.md 1.0.1→1.1.0).
- Pin file `references/auto-ontology-source.md` (AO-2, 2026-11-20): registra il runtime side-car pinnato (`0fb5ecf`/0.6.1), il baseline KPI-1 misurato (13 tool / 15.782 char), il rituale di aggiornamento AO-2.1 e il mapping HAL; il clone vive **fuori** dal bundle (`~/auto-ontology-mcp`), nel bundle resta solo questo riferimento — nessuna distillazione di `guidance.py` (derivato da prompt NVIDIA).

## [1.1.10] - 2026-11-19

### Changed

- Sync selettivo [sync:safe] con a-agentzero 1.13.11: assorbite le regole di governance 1.13.9 (regola 14 flush→commit+push nello stesso turno; regole 15-16 worktree-land e § «Layout canonico» AGENT-PROTOCOL), la guardia 1.13.10 di `link-workspace-skills.sh` (rigenerazione ammessa solo da hal_gateway) e la rimozione 1.13.11 delle L2 di progetto dal mirror (ora nei repo proprietari). Policy additiva: collisione assente per grep, nessun passaggio del testo L1 toccato.

## [1.1.9] - 2026-11-18

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.5→1.13.9 (`/sync !`, conferma umana): voci pending solo infrastruttura L0 — regola 14 flush-transazione (commit+push dei soli file toccati su master), `.wt-extra` e fix registry-symlink in `agent-worktree.sh new`, builder test `wt_scratch` con self-test, regole 15-16 e § «Layout canonico» in AGENT-PROTOCOL. Nessun impatto sul body di a-knowledge: `extends-version` allineata, bump patch, nessuna ricetta locale.

## [1.1.8] - 2026-11-18

### Changed

- Sync con L0 (`/sync !`): `extends-version` allineata 1.13.3→1.13.5; le voci pending del padre sono solo tooling (comando L0 `commit` 1.1.1/1.1.2, telemetria `token_budget` session_id) — nessun delta sul body di `a-knowledge`, ricetta `[sync:safe]` §Versionamento (comandi/deploy non toccano il body L1). Bump patch via `agent-version.sh`; entry integrata a mano con dichiarazione (lo script non scrive il CHANGELOG).

## [1.1.7] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.3 (commit L0: passo 7 auto-voto post-commit T-33B98, gate steward risolto con ok esplicito): `extends-version` allineato, bump patch, nessun cambio al body.

## [1.1.6] - 2026-11-09

### Changed

- Sync selettivo [sync:safe] da a-agentzero 1.13.2 (voci solo infrastruttura L0: nota Tool `graph` 1.0.4 — builder handoff da consumer in `agents/scripts/harness-prompt-builder.sh`, e tool-pitfalls learn 1.6.4): `extends-version` allineato, bump patch, nessun cambio al body.

## [1.1.5] - 2026-11-01

### Changed

- Sync L0 a-agentzero `extends-version` 1.13.0 → 1.13.1: voce pending = sola aggiunta documentale `references/extension-scaffold.md` §4–5 (contratto naming loader per skill L2: `name` kebab-case pari alla directory; nessun delta di protocollo) [sync:safe]; body L1 invariato

Formato [Keep a Changelog](https://keepachangelog.com/it/1.1.0/). Versionamento semver, ownership di `/version`.

## [1.1.4] - 2026-10-30

### Changed

- Sync L0 a-agentzero `extends-version` 1.12.0 → 1.13.0: voci pending = quattro regole di protocollo in `AGENT-PROTOCOL.md` (§ contesto, dichiarazioni, cache: append-only dichiarazioni iniettate, mai reinserire `reasoning_content`, ordering static-first, retention provider) e fix infrastrutturale `scripts/sync-agents.sh` § `report_workspace_links` [sync:safe]; body L1 invariato

## [1.1.3] - 2026-10-29

### Changed

- `scripts/extract.py` (ToDo N24, doc QwenCloud §connection reuse): factory `laya_client(timeout)` con singolo `httpx.Client` per run riusato da `cmd_check` e `route_chapter_laya` (prima: due istanze `httpx.Client` dentro funzioni invocate in loop, nessuna `close()` → leak); chiusura registrata via `atexit`; contratto in `tests/test_bundle_http_reuse.py` [sync:safe]

## [1.1.2] - 2026-10-29

### Added

- Nota Batch API (-50% oltre soglia di volume) nello stub `cmd_distill` di `scripts/extract.py`, con rimando alla regola task-vs-batch in `docs/25_task_vs_batch.md` (ToDo N23, grafo 2026-10-28) [sync:safe]

## [1.1.1] - 2026-10-28

### Changed

- Sync L0 a-agentzero `extends-version` 1.11.0 → 1.12.0: voci pending solo infrastruttura L0 (comandi canonici cycle/graph, agent-todo.py flush, utility learn 1.5.0) [sync:safe]; body L1 invariato

## [1.0.0] - 2026-10-24

### Added

- Baseline agente L1 Knowledge / Context Engineering: pipeline a tre fasi `check → extract → distill → query` con separazione deterministico-locale / generativo.
- `references/pipeline.md` — modello di costo CPU/GPU/token e delta "o migliori" rispetto a book-to-skill.
- `references/extraction-matrix.md` — formato → tool → costo, install, `--check`, politica OCR e cache.
- `references/context-budget.md` — disclosure progressiva, discovery-loop tax, routing System 1, cache HAL.
- `references/modes.md` — modalità operative e mappa sui modi book-to-skill.
- Estrazione **CPU-first, zero GPU, zero token**; distillazione una-tantum su modello free/flash; query con routing Laya + un capitolo (~5k token).
- Campi `version` e `extends-version: 1.10.1` (allineato a a-agentzero 1.10.1) [sync:safe]
