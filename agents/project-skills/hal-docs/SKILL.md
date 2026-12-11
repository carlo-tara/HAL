---
name: hal-docs
version: 1.0.1
description: >-
  Reason why: endpoint, auth, tool e policy di esposizione degli MCP HAL vivono in docs/mcp-endpoints.json e docs/mcp-http.md, ma l'agente che non li conosce a memoria spreca turni a cercarli. Registro MCP del canone come skill interrogabile: servizi, when_to_use, tool, porte, auth env, proxy_deny, profilo, telemetria. Skill generata: mai editare a mano. Usare per: scoprire un MCP del canone, chiamarlo con purpose dichiarato, leggerne il report di telemetria.
---

# hal-docs — registro MCP HAL (skill generata)

> GENERATA da `scripts/generate_docs_skill.py` su `docs/mcp-endpoints.json` (`generated: 2026-12-10`) — NON editare a mano. Rigenerare: `make docs-skill`; gate drift: `make check-docs-skill` (specchio CI).

## Uso (client canone)

```bash
python3 /var/www/hal_gateway/mcp_registry.py call <server> <tool> '<json>' --purpose "<scopo>"
```

- Tool del gateway: `mcp_catalog`, `mcp_call`, `mcp_report`
- Telemetria: `events/mcp-calls.jsonl` — purpose obbligatorio su ogni chiamata uscente; i tools/call entranti del gateway sono tracciati con caller/purpose da header X-HAL-Caller / X-HAL-Purpose.
- Trasporto: Tutti gli MCP espongono Streamable HTTP (modalità JSON): POST /mcp, un messaggio JSON-RPC per richiesta, notifiche → HTTP 202. Auth: Authorization: Bearer. Entry-point stdio originali RESTANO invariati per l'uso locale (Zed command).

## Stack centrale

- Compose: `/var/www/hal_gateway/deploy/mcp-http.compose.yml` (rete `halnet (bridge)`)
- env esempio: `/var/www/hal_gateway/deploy/.env.example`
- Modello: tutti i container sulla STESSA macchina; porte pubblicate solo su 127.0.0.1 (il client di terzo livello è fuori docker); cross-call tra servizi per hostname/alias di rete: laya:8091, libretranslate:5000, redis:6379
- Profili System 1 (`LAYA_BACKEND`):
  - `s1-cpu` — laya-cpu (Dockerfile.cpu, torch CPU, LAYA_BACKEND=laya LAYA_DEVICE=cpu)
  - `s1-orcarouter` — laya-orcarouter (Dockerfile.remote, LAYA_BACKEND=orcarouter, LAYA_REMOTE_MODEL=Jev, secret ORCAROUTER_API_KEY)
  - `s1-cloudflare` — laya-cloudflare (Dockerfile.remote, LAYA_BACKEND=cloudflare, secrets CF_ACCOUNT_ID/CF_API_TOKEN)
  - `s1-hindsight` — laya-hindsight (Dockerfile.remote, LAYA_BACKEND=hindsight, modello decisionale hs-decide-1-flash su sidecar memory; secret HINDSIGHT_API_KEY opzionale, niente calibrazione — come gli altri remote)
  - Alias: il nome di servizio 'laya' è un alias di rete: i chiamanti non cambiano al variare del profilo

## Servizi

| id | porta | health | auth_env | status |
| -- | ----- | ------ | -------- | ------ |
| `hal_gateway` | 8084 | GET /health | MCP_API_KEY | attivo |
| `hal_system1` | 8092 | GET /health | MCP_API_KEY (fallback: LAYA_API_KEY) | attivo |
| `hal_system2` | 8910 | GET /health, GET /mcp/health | SYSTEM2_API_KEY (401 severo su /mcp E su tutte le route /v1 e /admin dal 2026-12-04; verify_bearer non è più fail-open) | attivo |
| `hal_mcp_tools` | 8085 | GET /health | MCP_API_KEY | attivo |
| `hal_mcp_docs` | 8086 | GET /health | MCP_API_KEY | attivo |
| `hal_translate` | 8087 | GET /health | MCP_API_KEY | attivo |
| `hal_tts` | 8093 | GET /health, GET /mcp/ via initialize | MCP_API_KEY (solo /mcp; /v1 e /audio sono capability-URL — vedi doc) | attivo |
| `hal_seo` | 8088 | GET /health | MCP_API_KEY | attivo |
| `hal_memory` | 8888 | GET /health | HINDSIGHT_API_KEY (opz. sul server; LLM key lato server: HINDSIGHT_API_LLM_API_KEY) | opt-in: profilo compose 'memory', NON attivo di default; mcp_call del gateway lo raggiunge solo con registro + proxy attivo |

### `hal_gateway` — Canone HAL: agenti L0/L1, skill embedded, comandi, stato della registry.

- **quando:** Serve una skill/AGENTE del canone (catalogo o testo integrale), o lo stato della registry; è anche l'unico MCP da abilitare in Zed per raggiungere gli altri via mcp_call.
- **tool:** `skills_list`, `skill_read`, `hal_status`, `mcp_catalog`, `mcp_call`, `mcp_report`

### `hal_system1` — System 1 (Laya): routing/choice/score/confidence/noul a basso costo.

- **quando:** Prima di una decisione discrezionale (triage, scelta tra 2-5 opzioni, rischio, confidenza, chiarezza contesto). Regola di canone: mai System 2 su scelte System 1.
- **tool:** `laya_routing`, `laya_choice`, `laya_score`, `laya_confidence`, `laya_context`, `laya_noul`, `laya_health`, `laya_outcome`
- **dipende da:** inference HTTP 8091 (stesso container/rete; in Railway stesso servizio o alias laya)
- **secrets (env dichiarati):** LAYA_API_KEY, CF_ACCOUNT_ID (opz. fallback), CF_API_TOKEN (opz.)
- **env:** `LAYA_BACKEND=laya|orcarouter|cloudflare`; `LAYA_DB_PATH=su volume`; `LAYA_DEVICE=cpu per il profilo s1-cpu`; `LAYA_MODEL=multilingual`; `LAYA_REMOTE_MODEL=Jev (orcarouter)`; `LAYA_REMOTE_TIMEOUT=10`; `LAYA_REVISION=reviewed`; `LAYA_URL=http://laya:8091`

### `hal_system2` — Orchestratore System 2: chat con modelli esterni (costo crediti).

- **quando:** Generazione/ragionamento pesante delegato; NON per routing o verifiche deterministiche.
- **tool:** `system2_chat`, `system2_models`, `system2_health`
- **dipende da:** redis (cache), hal_system1 (LAYA_BASE_URL)
- **secrets (env dichiarati):** ORCAROUTER_API_KEY, ORCAROUTER_API_URI, QWEN_API_KEY, QWEN_PAYG_API_KEY, GOOGLE_API_KEY, GEMINI_API_KEY, LLM_API_KEY, CLOUDFLARE_ACCOUNT_TOKEN, SYSTEM2_API_KEY, VOXCPM_TTS_API_KEY, TTS_FALLBACK_API_KEY
- **env:** `LAYA_BASE_URL=privata → hal_system1:8091`; `REDIS_URL=privata → redis`; `TDD_DB_PATH=volume`

### `hal_mcp_tools` — Cassetta degli attrezzi QA/telemetria/out-of-context: test runner, scrape, playwright, sync/version/todo, impersonate.

- **quando:** Eseguire gate/test fuori contesto, scraping deterministico, lettura eventi sqlite/JSONL, report sync o version-pending, lente oracolo su codice.
- **tool:** `test_run`, `events_query`, `events_tail`, `events_parquet`, `scrape`, `playwright_navigate`, `skills_list`, `skill_read`, `sync_report`, `sync_deploy`, `version_pending`, `todo_flush`, `l2_analyze`, `impersonate`
- **proxy_deny:** `test_run`, `sync_deploy`, `todo_flush`, `l2_analyze`
- **policy:** NON pubblicare test_run/sync_deploy/todo_flush/events_*: esecuzione comandi sul server. Allowlist consigliata: scrape,playwright_navigate,skills_list,skill_read,impersonate
- **secrets (env dichiarati):** LAYA_API_KEY (outbound)
- **env:** `HAL_ROOT=repo hal_gateway montato/copiato`; `HAL_S1_ENABLED=1`; `LAYA_URL=privata → hal_system1`

### `hal_mcp_docs` — Knowledge base locale: PDF/EPUB → chunk su disco, routing al capitolo minimo, mental models a risposta materializzata, report corpus.

- **quando:** Domande su libri/documentazione tecnica già estratti (o da estrarre): doc_extract → doc_search (RRF)/mental_model_recall → chapter_route → lettura finestra; zero LLM in estrazione e in lettura dei model.
- **tool:** `doc_extract`, `doc_search`, `docs_list`, `docs_report`, `chapter_route`, `chapter_outcome`, `mental_model_store`, `mental_model_recall`, `mental_model_list`
- **policy:** doc_extract accetta path SOLO dentro il container: montare una cartella documenti dedicata; niente path utente remoti
- **env:** `HAL_CHUNKS_DIR=/data/chunks (volume Railway)`; `HAL_GATEWAY_ROOT=canone (lettura)`; `HAL_LAYA=privata → hal_system1 (routing capitoli)`

### `hal_translate` — Traduzione a costo zero (LibreTranslate) + intent System 1 sul testo.

- **quando:** Tradurre contenuti in blocco senza crediti generativi; probe backend; selezione backend.
- **tool:** `translate`, `probe`, `system1_intent`, `select_backend`
- **dipende da:** LibreTranslate engine (servizio privato Railway o hosted)
- **secrets (env dichiarati):** LT_API_KEY (solo provider hosted)
- **env:** `LAYA_URL=privata → hal_system1`; `LT_BASE_URL=privata → libretranslate:5000`; `LT_TIMEOUT_S=60`

### `hal_tts` — Sintesi vocale locale (piper): testo → audio WAV via URL.

- **quando:** Serve audio di un testo (voiceover, accessibilità); risposta = URL, non bytes.
- **tool:** `tts_synth`, `tts_status`
- **env:** `PIPER_MODELS=/voices (volume)`; `PIPER_VOICE=it_IT-paola-medium`; `TTS_CACHE=/data/cache (volume)`; `TTS_PUBLIC_URL=dominio Railway (per URL audio assolute)`

### `hal_seo` — QA SEO/GEO on-page a regole (CPU): meta, readability, keyterm, dedup, grammar, import SeoZoom.

- **quando:** Gate di qualità su testi/pagine e validazione import SeoZoom; output solo verdict+metriche compatti (≤4000 char, mai corpus).
- **tool:** `meta_check`, `readability_gate`, `keyterm_extract`, `dedup_check`, `seozoom_scripts`, `seozoom_import_check`, `grammar_check`
- **secrets (env dichiarati):** SEOZOOM_COOKIE — NON pubblicare: cookie di account; tenere il servizio privato o per-utente
- **env:** `HAL_CHUNKS_DIR=condiviso con hal_mcp_docs`; `HAL_LT_URL=privata → hal_translate/libretranslate`

### `hal_memory` — Memoria cross-sessione che apprende: retain/recall/reflect su bank isolati (osservazioni con prove, mental models, defense opt-in).

- **quando:** Il progetto deve ricordare credenze/apprendimenti TRA sessioni con retrieval semantico; mai per documenti (hal_mcp_docs) né per telemetria (hal_mcp_tools). Pattern redact|block già replicati nel canone §05 (hal_secrets.py): la defense del sidecar è ridondanza in profondità, non il gate.
- **tool:** `retain`, `recall`, `reflect`
- **path MCP:** `/mcp/{bank_id}/` (bank via env `HAL_MCP_BANK`)
- **policy:** NON pubblicare: i bank contengono la memoria del progetto; tenere su loopback. Prima di ogni retain passa redact_text di hal_secrets (mai mandare in banca segreti grezzi)
- **dipende da:** un LLM provider attivo (HINDSIGHT_API_LLM_*)
- **secrets (env dichiarati):** HINDSIGHT_API_LLM_API_KEY, HINDSIGHT_DB_PASSWORD (compose locale)
- **env:** `HAL_MCP_BANK=bank MCP richiesto da mcp_path (default hal)`; `HINDSIGHT_API_LLM_MODEL=modello System 2 locale`; `HINDSIGHT_API_LLM_PROVIDER=ollama|openai|...`
- **stato:** opt-in: profilo compose 'memory', NON attivo di default; mcp_call del gateway lo raggiunge solo con registro + proxy attivo

## Riferimenti (sola lettura, nel canone)

- `docs/mcp-http.md` — protocollo HTTP, deploy Railway, policy, telemetria (§1-11)
- `docs/mcp-endpoints.json` — il registro macchina-leggibile (fonte di questa skill)
- `mcp_registry.py` — client/CLI stdlib (catalog/health/call/report/recent)
- `AGENTS.md` §Ecosistema MCP — regola di canone: una chiamata, uno scopo
