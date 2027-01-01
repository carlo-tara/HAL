---
name: harness-hal
extends: a-harness
version: 1.1.15
extends-version: 1.12.5
description: >-
  Reason why: senza specchio CI e bootstrap, ogni sessione sul gateway re-inventa i gate.
  Delta harness per HAL Gateway: Platform API root (Makefile specchio CI), path
  artefatti, profile bootstrap standard, N/A documentati (int/e2e/parity),
  freeze config modelli, mirror bundle agents/. Usare per: manutenzione del Makefile specchio CI, freeze dei profili modello, rigenerazione del mirror agents/.
---

# Harness — estensione progetto (L2) — HAL Gateway

Skill figlia (L2). Eredita da `a-harness`. All'avvio: L0 → L1 → **questo file**.

**Fonte canonica (famiglia harness — `/sync <` 2026-12-18)**: template sezioni
`agents/a-harness/extension-template.md`; bootstrap
`agents/a-harness/references/harness-scaffold.md`; Platform API
`agents/a-harness/references/makefile-template.mk`; igiene consumer
`agents/a-harness/references/consumer-platform-hygiene.md`. Questo file è il
capofamiglia: le skill figlie `harness-*` dei consumer puntano qui e al template.

**Plugin** = override/path. **Preset** = `standard` (bootstrap 2026-10-25).

## Progetto

| Campo             | Valore                                                                |
| ----------------- | --------------------------------------------------------------------- |
| Nome              | HAL Gateway                                                           |
| Working directory | `/var/www/hal_gateway`                                                |
| Stack             | Python 3.12 · unittest · requests/urllib3 (dev: httpx, python-dotenv) |
| Bootstrap profile | standard                                                              |
| Effort default    | thorough                                                              |

**Confine chiave:** la root è l'**app gateway** (Platform API = `Makefile` root). Il bundle
agenti in `agents/` è un meta-repo con **propria Platform API** (`agents/Makefile`,
version-chains/sync). `/steward` root non tocca `agents/Makefile` e viceversa.

## Path locali

| Artefatto                       | Path                                                                        |
| ------------------------------- | --------------------------------------------------------------------------- |
| Platform API                    | `Makefile` (root) — rispecchia `.github/workflows/ready-for-review.yml`     |
| Glossario                       | `docs/glossary.md`                                                          |
| Bounded contexts                | `docs/bounded-contexts.md`                                                  |
| Progress (append-only)          | `product/state/agent-progress.md` (convenzione del repo, non docs/)         |
| Learnings (journal `/learn`)    | `product/state/session-learnings.md`                                        |
| Freeze                          | `product/state/harness-freeze.md`                                           |
| Work graph / handoff            | `product/state/work-graph.md`, `product/state/handoff-*.json`               |
| Harness changelog               | `docs/harness-CHANGELOG.md`                                                 |
| Residui                         | `ToDo.md` (root, Mappa residui)                                             |
| Bundle L2 canonica              | `agents/project-skills/harness-hal/` (symlink `.agents/skills/harness-hal`) |
| Log test (quiet, rotazione ISO) | `logs/test-YYYY-WW.log` (gitignored)                                        |

## Target Makefile

| Target                | Comando effettivo                                                                                                                                                                                                                                                     |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `check-secrets`       | `python3 scripts/check_secrets.py`                                                                                                                                                                                                                                    |
| `check-deps`          | `python3 scripts/check_deps.py`                                                                                                                                                                                                                                       |
| `check-sast`          | `python3 scripts/check_sast.py`                                                                                                                                                                                                                                       |
| `test-unit`           | `python3 -m unittest discover -s tests` (QUIET=1: summary unico se GREEN, solo FAIL/ERROR se RED; full log → `logs/`)                                                                                                                                                 |
| `test-int`            | **N/A** — CI non separa un tier di integrazione; `@true`                                                                                                                                                                                                              |
| `test-e2e`            | **N/A** — nessuna suite browser/E2E → throttle 1h e mutex PID **non applicabili**; `@true`                                                                                                                                                                            |
| `pre-commit`          | `check-secrets check-deps check-sast` + `compileall -q *.py scripts`                                                                                                                                                                                                  |
| `check-standards`     | alias di `pre-commit`                                                                                                                                                                                                                                                 |
| `eval-suite`          | alias `test-unit` + `make -C agents check-toth-index` + 6 eval sparsi (gold, calibrazione, shadow, skill-qa, mcp-tools, seo) aggregati in un verdetto via `benchmark/runner/eval_suite.py`; storico Δ su `benchmark/history/eval-suite.jsonl` · **gate #eval HT-097** |
| `eval-shadow`         | `python3 scripts/eval_shadow.py` — replay/shadow/rollback di `SystemEvaluationEngine` su `events/mcp-calls.jsonl`; exit≠0 se regressione · **gate #eval HT-098** (obbligatorio prima di bump di profilo/temperatura/max_tokens in `global_config.py`)                 |
| `check-parity`        | **N/A** dual-canon — i mirror del bundle (`.agents/skills`, `.zed/prompts`) sono governati da `agents/Makefile` (`sync-agents --dry-run`) e `agents/scripts/link-workspace-skills.sh`; dopo modifiche al bundle eseguire lo script di link                            |
| `sync-assets`         | **N/A** — nessun artefatto canone→runtime nel gateway                                                                                                                                                                                                                 |
| `ready-for-review`    | `pre-commit` + `test-unit` (+ tier N/A dichiarati) — parity con il workflow CI omonimo                                                                                                                                                                                |
| `mcp-gate`            | gate telemetria (`mcp_registry.py report --gate --offline skip`): purpose mancanti + drift registro↔tools/list. Rosso spesso PREESISTENTE: aggrega `events/mcp-calls.jsonl` condiviso tra sessioni — prima di attribuirlo al diff, controllare i `ts` degli eventi non-ok (2027-01-01: 135 non-ok dal 2026-12-10, 1 della sessione in corso) |
| `db-up` / `seed-data` | **N/A** — nessun DB effimero in CI; `system2_metrics.sqlite3` è locale                                                                                                                                                                                                |

## Regole L2 (delta su L1)

1. **CI-first:** ogni nuovo gate locale DEVE avere corrispondenza in
   `.github/workflows/ready-for-review.yml` (o il workflow va aggiornato nello stesso slice).
2. **Niente pytest nel gate:** CI installa solo `requirements-dev.txt` (senza pytest);
   `test-unit` usa `unittest discover` per non divergere. pytest resta ammesso interattivo.
3. **Modelli:** `SystemTwoEngine.ACTIVE_MODEL_NAME` in `global_config.py` è la fonte;
   non assegnare modelli diversi ai subagent (AGENTS.md root). Feature flag OrcaRouter:
   numeric `LLM_EXTERNAL_MODE` (`0/1`) — flag booleani sempre numerici, mai truthy-string.
4. **System 1 (Laya) pre-filtro:** prima di Act su routing/triage/choice usare
   `python3 router.py ...` (routing/score/choice/noul) come da L1.
5. **Doppio CHANGELOG:** `CHANGELOG.md` root = storia prodotto; `docs/harness-CHANGELOG.md`
   = solo fabbrica (Makefile, gate, regole). Non mescolare.
6. **Config & modelli (split 2026-10-28):** `.env` trattiene solo secret reali;
   la config non-secret vive in `config/runtime.env` con default allineati in
   `config/providers.yaml`/`docker-compose.yml` (il container non legge
   runtime.env). I cataloghi `./models/*.json` (un file per lane; header
   `active` = master switch famiglia condiviso con `app/providers/registry.py`)
   sono il riferimento per rigenerare il blocco `System2.available_models` di
   Zed via `/update-models`
   (`/var/www/hal_system2/scripts/update_models.py --check/--apply` — cataloghi e
   script vivono in hal_system2, non qui; evidenza sessione selettore Qwen4
   2026-12-12). Regole del flusso: l'entry entra nel blocco solo con
   `gateway_config.zed.enabled: true`; capacità e `max_tokens` si leggono dal
   `gateway_config` del **catalogo** — flag assente ⇒ entry generata
   `tools:false` (modello inerte per gli agenti); `--apply` riscrive tutto
   `settings.json` perdendo i commenti JSONC (backup
   `settings.json.bak-update-models-*`; bug → ToDo HT-064); `providers.yaml` è
   montato ro e caricato all'avvio ⇒ dopo edit degli ids
   `docker restart hal_system2-orchestrator` (health ~2 s); mai esporre un id non
   armato o non servito: lane dormiente risponde `404 provider_not_armed` e Zed
   la mostra come «unexpected error» (pulsante morto). Probe prima del flag:
   `/v1/models` + chat reale sull'id, nudo e prefissato (token plan nudi, PAYG
   `[FT]`, orcarouter `qwen/...`).
   Default cambiati → aggiornare i test contratto (`test_compose_ollama`,
   `test_models_catalog`). Dettagli: `docs/operativo.md` § «.env = soli secret»
   e § «Cataloghi modelli».
7. **Rebuild Laya/orchestrator (il runtime è in container, non in questo repo):** `laya-gpu` è
   built da `/var/www/hal_system1` (Dockerfile `COPY *.py .`: include il mirror gateway
   `global_config.py`/`router.py`), l'orchestratore uvicorn:8910 da `/var/www/hal_system2`. Modificare
   un `.py` in `hal_gateway` **non** raggiunge il container vivo: `cd /var/www/<repo-build> &&
docker compose up -d --build`, poi verifica `GET /health` (`laya_health`: `ok`, `device=cuda`,
   VRAM). `providers.yaml`/`docker-compose.yml` vivono nell'immagine; `runtime.env` host non è letto
   (coerente con la regola 6). Evidenza: sessione `/version patch`→`/learn` 2026-11-18.

## Effort

| Task type                                            | Effort                          |
| ---------------------------------------------------- | ------------------------------- |
| Igiene / edit banale                                 | fast                            |
| Gate 1–7 / router / cache slice                      | thorough                        |
| Refactor cross-modulo (gateway_core ↔ global_config) | thorough (spezza slice ≤4 file) |
| Bootstrap / steward                                  | thorough                        |

## Bounded context attivi

| Context                   | Path modulo                                                                                                         | Note                                                  |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- |
| Gateway Core              | `gateway_core.py`, `global_config.py`                                                                               | orchestrazione System 2, cache L1, provider           |
| System 1 / Laya           | `laya_service.py`, `router.py`, `system1_preflight.py`                                                              | gating Gate 1–7, triage/routing                       |
| Benchmark                 | `benchmark/`, `scripts/bench_hot_paths.py`, `scripts/gold_set_scoring.py` + `benchmark/config/gold_set.schema.json` | token gating, run baseline, scoring gold set (HT-008) |
| Observability & Retention | docs `05`, `system2_metrics.sqlite3`                                                                                | eventi, redaction, encryption                         |
| DevSecOps Tooling         | `scripts/check_*.py` + test validatori                                                                              | CI-first, low-noise                                   |
| Agent Platform (bundle)   | `agents/`                                                                                                           | Platform API separata (`agents/Makefile`)             |

Dettagli e regole di import: `docs/bounded-contexts.md`.

## Bootstrap — Ontology sidecar (auto-ontology-mcp)

Il profilo `standard` (passo 3 della procedura L0 `/bootstrap`: «Makefile→glossary→BC→harness delta→…», `a-agentzero/SKILL.md`) legge questo delta: il side-car **si installa da `/bootstrap`**, non a mano. Nessuno script: la procedura è questa sezione, idempotente, dry-run by default, zero sudo silente:

1. **Pin (fonte unica)**: `agents/a-knowledge/references/auto-ontology-source.md` → SHA, `version`, baseline KPI-1. Mai hardcodare altrove.
2. **Prerequisiti**: `python3` ≥3.12, `uv` (`~/.local/bin/uv`).
3. **Clone**: `/opt/auto-ontology-mcp` se `sudo` interattivo; altrimenti `~/auto-ontology-mcp` (deviazione registrata nel pin file con procedura di ripristino). `git checkout <sha-del-pin>`.
4. **Gate** (tutti verdi prima di iscrivere): `uv sync` (lock a monte) → `uv run pytest` → misura KPI-1 `tools/list` con `AUTO_ONTOLOGY_TOOLSETS=answer` (pattern `build_server`+Client di `tests/test_context.py`) → `logs/ao-sidecar/kpi1-<sha>.txt`, **insieme nomi tool prima, char dopo** vs baseline del pin. `demo` opzionale al primo insediamento; rehearsal migrazione su copia (`AUTO_ONTOLOGY_HOME`) obbligatoria ai bump.
5. **Permessi store**: `chmod 700 ~/.auto-ontology-mcp`, `600` su `ontology.db`/`knowledge.sqlite`/`*.sqlite`; datasource solo da CLI (`AUTO_ONTOLOGY_ALLOW_DATASOURCE_TOOLS=0`).
6. **Zed**: voce `context_servers.auto-ontology` con env `TOOLSETS=answer`, `ALLOW_DATASOURCE_TOOLS=0`, `MAX_ROWS=100` (ceiling), `VAULT` unset (default interno), `enabled: true`, `timeout: 60`; backup `settings.json.bak-<slug>-<data>` prima della scrittura, validazione JSON dopo, re-read **sequenziale** (mai nella stessa finestra di un batch parallelo — classe tool-pitfalls §Tool call paralleli).
7. **Cadenza mining (query ricorrenti → ottimizzazione)**: a soglia (`query_log` ≥10 righe) o a ogni bump → `suggest_sql_attributes` (mina da `query_log`+`example_query`; il server collauda prima di salvare), consolidare le Q verificate con `save_example_query`. La **certificazione** di Terms/misure resta umana (l'agente non certifica). Nota governance: `check_answerable` non indicizza i nomi degli SQL attribute — la frase metrica si rende coverata con colonna/sinonimo ratificati da una persona.
8. **Aggiornamenti**: rituale AO-2.1 del PRD `docs/29` (release-anchor = commit di bump `version`, niente tag a monte; snapshot export; re-misura; riga pin; revert-to-pin su regressione).

Il runtime **non** entra nel bundle `agents/` (FastMCP/SQLAlchemy/sqlglot restano confinati nel clone); confine di routing: `docs/bounded-contexts.md` §«Routing delle domande».

## Override workflow

Nessun override TDD/DDD — segui L1 (`a-harness` 1.8.1). Unici delta: tabella N/A sopra
(e2e/int/parity/db) e confine §"Confine chiave" con il bundle `agents/`.

Deleghe e slash: eredità L1 (`a-gherkin` / `a-po` / `/steward` / `/learn` / `/sync`).
