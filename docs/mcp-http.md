# HAL MCP over HTTP — installazione e connessione

> Documento-canone. Registro macchina-leggibile: [`docs/mcp-endpoints.json`](mcp-endpoints.json).
> Stato: 2026-12-04. Ogni MCP HAL parla **Streamable HTTP (modalità JSON)** su
> `POST /mcp` **e** continua a parlare stdio (gli entry-point originali `mcp_*.py` /
> `app.server` non sono cambiati: i client locali restano validi).

## 1. Mappa endpoint (porte locali di sviluppo)

| Servizio                 | Endpoint HTTP                                    | Porta    | Auth env                       | Tool esposti                                                                                                                                      |
| ------------------------ | ------------------------------------------------ | -------- | ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| hal_gateway              | `POST /mcp`                                      | **8084** | `MCP_API_KEY`                  | `skills_list`, `skill_read`, `hal_status`                                                                                                         |
| hal_mcp_tools            | `POST /mcp`                                      | **8085** | `MCP_API_KEY`                  | 14 tool (vedi §6 prima di esporre)                                                                                                                |
| hal_system1 (Laya)       | `POST /mcp`                                      | **8092** | `MCP_API_KEY` o `LAYA_API_KEY` | `laya_routing`, `laya_choice`, `laya_score`, `laya_confidence`, `laya_context`, `laya_noul`, `laya_health`, `laya_outcome`                        |
| hal_vegaml (Vega)        | `POST /mcp` + `POST /v1/decide` (REST, §13)      | **8094** | `MCP_API_KEY` o `VEGA_API_KEY` | `vega_decide`, `vega_risk`, `vega_policy`, `vega_health` — profilo compose `vega`                                                                 |
| hal_translate            | `POST /mcp`                                      | **8087** | `MCP_API_KEY`                  | `translate`, `probe`, `system1_intent`, `select_backend`                                                                                          |
| hal_seo                  | `POST /mcp`                                      | **8088** | `MCP_API_KEY`                  | `meta_check`, `readability_gate`, `keyterm_extract`, `dedup_check`, `seozoom_scripts`, `seozoom_import_check`, `grammar_check`                    |
| hal_memory               | `POST /mcp/<bank_id>/` (opt-in, §11)             | **8888** | opz. `HINDSIGHT_API_KEY`       | `retain`, `recall`, `reflect` — profilo compose `memory`                                                                                          |
| hal_sthiti               | `POST /mcp` (opt-in, §12)                        | **8096** | `MCP_API_KEY`                  | `sthiti_bake`, `sthiti_ask`, `sthiti_facts`, `sthiti_stats`, `sthiti_forget`, `sthiti_jobs`, `sthiti_health` — profili `sthiti` + `sthiti-worker` |
| hal_tts                  | `POST /mcp` (stesso processo del service)        | **8093** | `MCP_API_KEY`                  | `tts_synth` (audio via URL `/audio/<sha256>.wav`), `tts_status`                                                                                   |
| hal_system2              | `POST /mcp` (router su FastAPI)                  | **8910** | `SYSTEM2_API_KEY` (401 severo) | `system2_chat`, `system2_models`, `system2_health`                                                                                                |
| Laya inferenza (non-MCP) | `/predict`, `/systemone`, `/v1/chat/completions` | **8091** | `LAYA_API_KEY`                 | —                                                                                                                                                 |

Ogni servizio espone anche `GET /health` (hal_system2: `GET /mcp/health`).

## 2. Avvio locale (sviluppo)

```bash
make -C /var/www/hal_gateway   mcp-http   # 8084
make -C /var/www/hal_mcp_tools mcp-http   # 8085
make -C /var/www/hal_laya   mcp-http   # 8092
make -C /var/www/hal_translate mcp-http   # 8087
make -C /var/www/hal_seo       mcp-http   # 8088
make -C /var/www/hal_tts       mcp-http   # 8093 (server unico: /v1/audio/speech + /mcp)
# hal_system2: uvicorn app.main:app (il /mcp è già montato)
```

Default di sicurezza: `MCP_HOST=127.0.0.1`, `MCP_API_KEY=sk-local`. Per esporre:
`MCP_HOST=0.0.0.0` + token proprio (un WARNING a stderr se resti su `sk-local` fuori loopback).

### Smoke-test (valido per tutti)

```bash
P=8084; K=sk-test
curl -s -H "Authorization: Bearer $K" -X POST http://127.0.0.1:$P/mcp \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"curl","version":"1"}}}'
curl -s -H "Authorization: Bearer $K" -X POST http://127.0.0.1:$P/mcp \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
# senza token → 401 atteso
```

## 3. Installazione lato utente (client MCP)

L'utente sceglie QUALI MCP installare: aggiungo al proprio client solo gli URL che servono.
Un solo token (`HAL_TOKEN`) vale per tutti i servizi se l'operatore imposta lo stesso
`MCP_API_KEY`/`SYSTEM2_API_KEY`/`LAYA_API_KEY`; il server lo accetta indifferente.

### Zed (`~/.config/zed/settings.json`)

```jsonc
{
  "context_servers": {
    // System 1 — routing/choice/score/confidenza (il più utile per tutti)
    "hal-system1": {
      "url": "https://hal-system1.up.railway.app/mcp",
      "headers": { "Authorization": "Bearer ${env:HAL_TOKEN}" },
    },
    // Conoscenza — documenti → chunk + routing capitolo
    "hal-mcp-docs": {
      "url": "https://hal-mcp-docs.up.railway.app/mcp",
      "headers": { "Authorization": "Bearer ${env:HAL_TOKEN}" },
    },
    // Traduzione a costo zero
    "hal-translate": {
      "url": "https://hal-translate.up.railway.app/mcp",
      "headers": { "Authorization": "Bearer ${env:HAL_TOKEN}" },
    },
    // TTS — l'audio arriva come URL nel JSON della risposta
    "hal-tts": {
      "url": "https://hal-tts.up.railway.app/mcp",
      "headers": { "Authorization": "Bearer ${env:HAL_TOKEN}" },
    },
    // QA SEO on-page
    "hal-seo": {
      "url": "https://hal-seo.up.railway.app/mcp",
      "headers": { "Authorization": "Bearer ${env:HAL_TOKEN}" },
    },
    // Canone HAL (catalogo agenti/skill)
    "hal-gateway": {
      "url": "https://hal-gateway.up.railway.app/mcp",
      "headers": { "Authorization": "Bearer ${env:HAL_TOKEN}" },
    },
  },
}
```

### Claude Code / altri client Streamable HTTP

```bash
claude mcp add --transport http hal-system1 https://hal-system1.up.railway.app/mcp \
  --header "Authorization: Bearer $HAL_TOKEN"
```

Nota: è supportata la modalità JSON request/response (una richiesta = una
risposta `application/json`). Non è (ancora) implementato lo streaming SSE né la
session-ID: il server è stateless, gli è consentito dalla spec 2025-03-26.

## 4. Deploy Railway — variabili per servizio

Piano: progetto Railway unico, 1 servizio per repo + 2 servizi privati
(Redis, LibreTranslate). I Dockerfile esistono già; per gli MCP stdio l'immagine
cambia solo nel **Start Command**.

### 4.1 Start Command per servizio (Railway)

| Servizio      | Start Command                                                        | Note build                                                                                   |
| ------------- | -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| hal_gateway   | `MCP_HOST=0.0.0.0 python3 mcp_hal_gateway.py`                        | `python:3.12-slim`, niente pip deps                                                          |
| hal_system1   | `MCP_HOST=0.0.0.0 python3 /app/server.py & python3 /app/mcp_http.py` | vedi §5 (GPU)                                                                                |
| hal_mcp_tools | `MCP_HOST=0.0.0.0 python3 -m app.http_server`                        | immagine con Chrome (playwright)                                                             |
| hal_mcp_docs  | `MCP_HOST=0.0.0.0 python3 -m app.http_server`                        | + Volume `/data/chunks`                                                                      |
| hal_translate | `MCP_HOST=0.0.0.0 python3 mcp_http.py`                               | + servizio privato `libretranslate/libretranslate` (`LT_LOAD_ONLY=en,it,es`, Volume modelli) |
| hal_tts       | `python3 -m app.server` (già 0.0.0.0)                                | + Voci/Cache Volume; ENTRYpoint scarica la voce piper                                        |
| hal_seo       | —                                                                    | tenere **privato** (SEOZOOM_COOKIE)                                                          |
| hal_system2   | `uvicorn app.main:app --host 0.0.0.0 --port $PORT`                   | + Redis privato, Volume `/data/events`                                                       |

`PORT` è iniettata da Railway; gli adattatori leggono `PORT` prima di `MCP_PORT`.

### 4.2 Tabella variabili d'ambiente

**Secrets (mai nel repo, solo Railway variables):**

| env                                                 | Dove                                             | Perché                                  |
| --------------------------------------------------- | ------------------------------------------------ | --------------------------------------- |
| `MCP_API_KEY`                                       | gateway, tools, docs, translate, seo, tts        | token Bearer degli MCP                  |
| `LAYA_API_KEY`                                      | system1 (+ stesso valore su MCP_API_KEY di 9090) | auth inferenza 8091                     |
| `SYSTEM2_API_KEY`                                   | system2 (+ system1 per escalation)               | auth orchestratore                      |
| `ORCAROUTER_API_KEY`                                | system2                                          | provider LLM primario                   |
| `QWEN_API_KEY`, `QWEN_PAYG_API_KEY`                 | system2                                          | provider Qwen (piano token / PAYG)      |
| `GOOGLE_API_KEY` / `GEMINI_API_KEY`                 | system2, gateway                                 | modello System 2 attivo                 |
| `LLM_API_KEY`                                       | system2, gateway                                 | chiave generica provider                |
| `CF_ACCOUNT_ID` + `CF_API_TOKEN`                    | system1 (fallback granite), system2 (Workers AI) | remote S1/TTS                           |
| `SEOZOOM_COOKIE`                                    | seo                                              | import dati SeoZoom (cookie d'account!) |
| `LT_API_KEY`                                        | translate                                        | solo con provider LibreTranslate hosted |
| `VOXCPM_TTS_API_KEY`, `TTS_FALLBACK_API_KEY`        | system2                                          | provider TTS esterni                    |
| `CLOUDFLARE_ACCOUNT_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | system2                                          | Workers AI provider                     |

**Collegamenti (non-secret, valori Railway privati):**

| env                             | Dove                                 | Valore                                                 |
| ------------------------------- | ------------------------------------ | ------------------------------------------------------ |
| `LAYA_URL` / `LAYA_BASE_URL`    | tools, docs, translate, seo, system2 | `http://hal-system1:8091`                              |
| `HAL_ROOT` / `HAL_GATEWAY_ROOT` | tools, docs                          | `/opt/hal_gateway` (mount o COPY)                      |
| `HAL_CHUNKS_DIR`                | docs, seo                            | `/data/chunks` (Volume condiviso)                      |
| `LT_BASE_URL`                   | translate                            | `http://libretranslate:5000`                           |
| `HAL_LT_URL`                    | seo                                  | `http://hal-translate:8087`                            |
| `TTS_PUBLIC_URL`                | tts                                  | `https://hal-tts.up.railway.app` (URL audio assolute)  |
| `REDIS_URL`                     | system2                              | `redis://hal-redis:6379/0`                             |
| `MCP_HOST` / `MCP_PORT`         | tutti gli adattatori                 | `0.0.0.0` / lascia 808x (Railway sovrascrive con PORT) |
| `LAYA_DEVICE`                   | system1                              | `cpu` su Railway; `cuda` su host GPU                   |
| `HAL_S1_ENABLED`                | tools                                | `1` (gating System 1 interno)                          |

## 5. System 1 senza GPU: `LAYA_BACKEND` a 4 modalità (Railway-friendly)

Il servizio hal_system1 si configura con UNA variabile (segreta/di collegamento
a seconda della modalità), senza toccare codice:

| `LAYA_BACKEND`   | Motore                                                                                                                 | Immagine                                                    | Secrets richiesti               |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- | ------------------------------- |
| `laya` (default) | Router torch locale; `LAYA_DEVICE=cuda\|cpu`                                                                           | `Dockerfile.cpu` (torch CPU) per Railway; CUDA per host GPU | nessuno                         |
| `orcarouter`     | LLM economico via `POST {ORCAROUTER_API_URI}/chat/completions`, modello `LAYA_REMOTE_MODEL` (default `Jev`)            | `Dockerfile.remote` (niente torch)                          | `ORCAROUTER_API_KEY`            |
| `cloudflare`     | Cloudflare Workers AI `@cf/ibm-granite/granite-4.0-h-micro` (cf_fallback come primary)                                 | `Dockerfile.remote`                                         | `CF_ACCOUNT_ID`, `CF_API_TOKEN` |
| `hindsight`      | modello decisionale `hs-decide-1-flash` (0.8B, Apache 2.0) sull'OpenAI-compat del sidecar memory (`HINDSIGHT_API_URL`) | `Dockerfile.remote`                                         | `HINDSIGHT_API_KEY` (opz.)      |

Semantica dei backends remoti (`laya_remote.py`, verificata 2026-12-04):

- **strict-match only** (casefold+accenti, la funzione di `cf_fallback`): nessuna
  label inventata; se il verdetto non collassa su UNA label offerta → `choice:null`
  → ToolError a monte → escalation System 2 (comportamento onesto, non falso verde);
- **niente probabilità** → mcp_laya usa il ramo esistente «no probabilities
  returned: trusted raw System 1 choice» (margin None, recommendation
  system1_direct); `laya_score`/`laya_confidence`/`laya_context` degradano a
  expected/score None — trattare il verdetto come indizio, non misura;
- **calibrazione non inquinata**: `POST /outcome` risponde
  `{"rows_updated":0,"skipped":true}` (le righe restano telemetria; i voti
  valgono solo per i checkpoint Laya pinned da `LAYA_REVISION`);
- `/health` dichiara `device`/`backend` (via il tool `laya_health`).

Terza strada (fuori Railway): tenere Laya su host GPU e puntare `LAYA_URL`
a un tunnel (cloudflared/frp) — nessuna modifica richiesta.

## 6. Stack centrale docker sulla STESSA macchina (`deploy/mcp-http.compose.yml`)

Topologia a tre livelli (come richiesto):

1. **MCP HTTP** (gateway 8084, tools 8085, docs 8086, translate 8087, seo 8088,
   tts 8093, system2 8910, laya-mcp 9090) — rete bridge `halnet`, **porte pubblicate
   solo su 127.0.0.1** (chi espone al pubblico mette un reverse-proxy/tunnel suo).
2. **Motori privati** (nessuna porta pubblicata): l'host `laya` è un ALIAS di rete:
   si attiva UN profilo — `s1-cpu` (torch CPU), `s1-orcarouter` (Jev via OrcaRouter)
   o `s1-cloudflare` (granite) — e tutti i chiamanti (`LAYA_URL=http://laya:8091`)
   restano identici. Privati anche `redis` e `libretranslate`.
3. **Client di terzo livello** (Zed/Claude/LLM dell'utente, fuori dai container):
   entrano sulle porte loopback pubblicate con Bearer `$HAL_MCP_TOKEN`; da lì
   l'autenticazione e la scelta di QUALI MCP installare sono per-utente (§3).

```bash
cd /var/www/hal_gateway/deploy
cp .env.example .env      # compila i secrets
docker compose -f mcp-http.compose.yml --profile s1-orcarouter up -d --build
# o --profile s1-cpu / --profile s1-cloudflare
docker compose -f mcp-http.compose.yml ps   # healthcheck via /health
```

Cross-call risolti per hostname di servizio (`http://laya:8091`,
`http://libretranslate:5000`, `http://redis:6379`): niente IP, niente host.
Il canone HAL è bindato read-only (`/opt/hal_gateway`) a tools/docs; l'immagine
gateway lo include nel layer (`deploy/Dockerfile.gateway`).

## 7. Policy di esposizione (importante)

- **hal_mcp_tools** contiene tool che eseguono comandi sul server (`test_run`,
  `sync_deploy`, `todo_flush`, `l2_analyze`) e leggono filesystem (`events_*`,
  `skills_*` con `HAL_ROOT`). **Non pubblicarli**: avviare il servizio con
  `MCP_TOOL_ALLOWLIST=scrape,playwright_navigate,skills_list,skill_read,impersonate`
  (filtra `tools/list`; il dispatch rifiuta i tool fuori allowlist). Il set completo
  resta per uso privato/admin.
- **hal_mcp_docs**: `doc_extract(path=...)` legge file **del container**. Montare
  solo cartelle destinate; volume `/data/chunks` isolato.
- **hal_seo**: `SEOZOOM_COOKIE` è di un account → servizio privato o deploy per-utente.
- **hal_tts**: `/v1/audio/speech` e `/audio/*` non hanno auth (capability-URL
  irraggiungibile senza il testo). Se il dominio è pubblico, anteporre auth anche lì
  o tenere `TTS_CACHE` volatile.
- Token diversi per ambiente (dev/prod) e per utente appena possibile: ruotare =
  cambiare 1 variabile, niente redeploy.
- **hal_system2**: `verify_bearer` delle route `/v1/*`/`/admin/*` era fail-open
  (token errato → identità `"dev-token"`, non 401). **Corretto 2026-12-04**: token
  assente o errato ⇒ 401 con `WWW-Authenticate: Bearer` e confronto a tempo
  costante; il router `/mcp` condivide la stessa severità. I client che non
  mandavano header ora DEBONO mandare `Authorization: Bearer $SYSTEM2_API_KEY`
  (dev: `dev-token`).

## 8. Cosa resta invariato

Niente è stato rimosso: gli entry-point stdio (`mcp_laya.py`,
`python -m app.server`, `mcp_hal_translate.py`, `scripts/mcp_hal_tts.py`) funzionano
come prima per Zed locale. L'HTTP è un secondo trasporto che riusa lo STESSO
dispatch e gli STESSI schemi tool → comportamento identico, zero fork di logica.

## 9. Verifica fatta (2026-12-04)

Smoke-test locale su tutte le porte: `initialize` (protocolVersion eco),
`tools/list` (conteggi: tools=14, docs=6, translate=4, seo=7, gateway=3, laya=8,
tts=2, system2=3), `tools/call` reali (docs_list, select_backend, meta_check,
skills_list, tts_status, system2_models via self-call ASGI), `401` senza Bearer.
`make mcp-http` verde in tutti i repo. LAYA_BACKEND: cloudflare senza credenziali
→ predict onesto (`choice:null`, strict-match fallito), health dichiara il
backend, outcome `skipped`. Compose centrale validata (`config --quiet` OK, build

- up del servizio gateway verde). verify_bearer severo: suite 872 passed + 5 casi
  in `tests/test_auth_bearer.py` + verifica live uvicorn (senza token → 401;
  `dev-token` con chiave di produzione custom → 401, era il buco fail-open).

## 10. Chiamata efficace e telemetria (`mcp_registry.py`, 2026-12-10)

Unico punto di accesso agli MCP HAL per agenti e script: `mcp_registry.py`
(stdlib-only, letto da qualsiasi cwd con path assoluto del canone) e i tre tool
MCP del gateway `mcp_catalog` / `mcp_call` / `mcp_report`.

```bash
python3 /var/www/hal_gateway/mcp_registry.py catalog [--health]   # quale MCP quando serve
python3 /var/www/hal_gateway/mcp_registry.py health               # GET /health di tutti
python3 /var/www/hal_gateway/mcp_registry.py call hal_system1 laya_routing \
  '{"text":"...","routes":["a","b"]}' --purpose "triage richiesta" \
  [--trace-id <16hex>] [--parent-span <span del chiamante>]
python3 /var/www/hal_gateway/mcp_registry.py report [--last N] [--since-days D]
```

- **Registry** = `docs/mcp-endpoints.json` (chiave `client`, `purpose` e
  `when_to_use` per servizio, `proxy_deny` per i tool di esecuzione); endpoint
  sovrascrivibili con `HAL_MCP_URL_<ID>`, bearer con `HAL_MCP_TOKEN` o gli env
  dichiarati in `auth_env` (default `sk-local`).
- **Proxy con guardie**: solo server/tool presenti nel registro; `test_run`,
  `sync_deploy`, `todo_flush`, `l2_analyze` (hal_mcp_tools) rifiutati; attivo su
  bind loopback o con `MCP_PROXY_ENABLED=1` esplicito (il gateway pubblico su
  Railway lo ha disattivato da `MCP_HOST=0.0.0.0`).
- **Handshake (2026-12-30)**: `initialize`, `notifications/initialized` e
  `ping` sono metodi di protocollo, non tool: passano la guardia senza stare
  nel registro (`PROTOCOL_METHODS`). Per i server che impongono l'handshake
  prima di `tools/call` (`-32000` al single-shot) esiste l'opt-in
  `call(..., handshake=True)` / `--handshake`: initialize +
  notifications/initialized best-effort, un tentativo, senza telemetria ne
  retry. hal_seo nel frattempo serve HTTP stateless (ogni POST autonomo, gate
  `initialize` solo su stdio): lì il single-shot del proxy funziona anche
  senza handshake.
- **Telemetria**: append-only in `events/mcp-calls.jsonl` (gitignored), riga per
  evento con `ts`, `server`, `direction` (in/out), `tool`, `status`
  (ok/error/blocked/down/auth), `purpose`, `caller`, `latency_ms`, byte; con
  tracing risolto anche `trace_id`, `span_id` e, se propagata, `parent_span_id`
  (in uscita il client genera sempre gli id mancanti; in entrata il gateway
  registra solo gli header arrivati, senza inventare id).
  Uscente: `purpose` obbligatorio (gate nel client); entrante nel gateway: da
  header `X-HAL-Caller` / `X-HAL-Purpose` / `X-HAL-Trace-*`. `mcp_report` (o `make mcp-report`)
  aggrega per server, server:tool, purpose, caller, trace (`by_trace`, gli
  eventi senza id sono contati in `no_trace`), errori e latenze p50/p95.
- **Tracing causale**: ogni `tools/call` uscente propaga la catena client →
  gateway → MCP-proxy con tre header d'involucro; gli id sono normalizzati una
  sola volta per chiamata (`_normalize_trace`: genera ciò che manca, non
  rigenera gli id già dati; `--trace-id`/`--parent-span` da CLI).

  | Header                 | Direzione          | Contenuto                                    |
  | ---------------------- | ------------------ | -------------------------------------------- |
  | `X-HAL-Trace-Id`       | chiamante → server | catena causale (16 hex, generato se assente) |
  | `X-HAL-Span-Id`        | chiamante → server | passo corrente (8 hex, generato se assente)  |
  | `X-HAL-Parent-Span-Id` | chiamante → child  | span del chiamante, solo quando propagato    |

- **Gate (HT-029)**: `python3 mcp_registry.py report --gate` (o `make mcp-gate`)
  esce 1 se nella finestra ci sono chiamate senza `purpose` oltre la soglia
  (`--max-unscoped N`), eventi con `status` non `ok`, o deriva
  registro↔`tools/list` (tool `undeclared`/`stale` per servizio), o tentativi su
  tool negati dalla guardia proxy oltre `--max-bypass N` (sezione `bypass` del
  report, HT-091/s3). I servizi
  offline restano `unchecked` (`offline=fail` li rende violazioni): il gate ha
  senso a rete locale attiva, altrimenti copre solo la telemetria. Non è target
  CI (stub e servizi spenti lo renderebbero falso-positivo): è un gate umano o
  di sessione, come `check-secrets`.
- Gli entry-point stdio e gli URL diretti restano validi (§8): la registry è la
  via CONSIGLIATA, non l'unica — ma ciò che passa da lì è telemetrato.
- **Riferimenti canonici di progettazione tool** (HT-038): `agents/a-harness/references/mcp-tool-design.md`
  (naming, `when_to_use`, budget di contesto, errori azionabili) e
  `agents/a-harness/references/tool-eval.md` (accettazione via eval Q&A a disclosure progressiva,
  distillato da mcp-builder). Pin della fonte: `agents/a-agentzero/references/vendor-source-pins.md`.


## 11. `hal_memory` — sidecar di memoria opt-in (hindsight)

Servizio **esterno** (non stdlib-canone): `images.hindsight.ai/hindsight`
(MIT, github.com/hindsightai/hindsight) — memoria retain/recall/reflect su
bank isolati. Nel registro (`docs/mcp-endpoints.json`) con `status: opt-in` e
`mcp_path: /mcp/{bank_id}/`; l'endpoint locale si risolve con
`HAL_MCP_BANK` (default `hal`).

- Attivazione: `docker compose -f mcp-http.compose.yml --profile memory up -d`
  (serve un LLM provider attivo: `HINDSIGHT_API_LLM_*` in `.env`).
- Regola di canone: **prima di ogni `retain` passa `redact_text` di
  `hal_secrets.py`** (§05, 44 tipi redact|block) — in banca non vanno mai
  segreti grezzi; la Memory Defense interna del sidecar è ridondanza, non gate.
- Uso consigliato: `reflect` per domande che chiedono giudizio consolidato
  (preferenze, rischi), `recall` per fattualità cross-sessione, `retain` ai
  confini di sessione (`/learn !` osserva già in locale: il bank è il layer
  semantico, le osservazioni il layer deterministico).
- Telemetria: come ogni MCP, `mcp_registry.py call hal_memory <tool> ...
--purpose "..."`; mai esporre 8888/9999 fuori da 127.0.0.1 (§7).

---

## 12. hal_sthiti — memoria parametrica (opt-in)

Il livello che mancava: conoscenza che vive **nei pesi** invece che in un indice
esterno. Il pacchetto [`sthiti`](https://github.com/NandhaKishorM/sthiti)
(Apache-2.0, pin `2.1.1`) cuoce fatti `subject → question → answer` aggiungendo
due neuroni per soggetto a un layer feed-forward: nessun peso esistente viene
toccato (niente forgetting, niente retraining) e il risultato è un checkpoint HF
standard, ispezionabile (`sthiti_facts`) e annullabile (`sthiti_forget`).

- **Server**: `python3 server.py`, porta **8096** (profilo `sthiti`),
  stdlib-only: coda job (`spool/`), manifest e ledger (`facts.jsonl`,
  append-only con tombstone), journal (`events/sthiti-calls.jsonl`).
- **Worker**: `python3 worker.py` torch+sthiti, porta interna **8097**
  (profilo `sthiti-worker`): ON-DEMAND, solo nella finestra di bake (la GPU è
  già di Laya; su CPU il job è lento ma l'output è identico).

| Tool                                             | Worker           | Note                                |
| ------------------------------------------------ | ---------------- | ----------------------------------- |
| `sthiti_health` / `sthiti_jobs` / `sthiti_facts` | no               | letture dallo store                 |
| `sthiti_bake`                                    | per l'esecuzione | idempotente: `job_id = sha256(model | facts_sha)[:12]` |
| `sthiti_stats`                                   | degradato senza  | neuroni/width del modello cotto     |
| `sthiti_ask`                                     | sì               | generate ordinaria, zero retrieval  |
| `sthiti_forget`                                  | sì               | rigenera checkpoint + tombstone     |

Limiti di natura (dai test upstream, §1 PoC di docs/36): fatti brevi a soggetto
singolo, FFN **densa** (llama/qwen2 sì; MoE e linear-attention →
`NotImplementedError`), base model pinnato come `LAYA_MODEL`. Non è un runtime
alternativo (AGENTS.md del canone): il bake produce artefatti, non aggiunge
modelli d'inferenza ai subagent.

```bash
cd /var/www/hal_sthiti && python3 tests/test_smoke.py          # senza GPU
python3 mcp_registry.py call hal_sthiti sthiti_facts '{}' --purpose "audit memoria parametrica"
```

Piano completo (PoC verde, corsie su Laya, pipeline M4→bake, rischi e gate):
`docs/36_sthiti_memory_parametrica.md`.

## 13. hal_vegaml — System 1.5 (Vega, profilo `vega`)

Wrapper stdlib-only di [vegaml](https://github.com/NandhaKishorM/vegaml)
(Apache-2.0, pin `vegaml==0.20.8`), lo studente-successore di Laya nello
stesso laboratorio: un modello di decisione **non-autogressivo** che non
genera testo — date alternative discrete restituisce scelta, probabilità
calibrate, set conformal, **astensione**, rischio numerico e trace. È il
gradino tra Laya (System 1, economico ma margini piatti sulle famiglie
decisionali — telemetria 36-41%) e System 2 (generativo, caro).

| Pezzo         | Dove                                                                                                                                                                                                                                                           |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Repo/servizio | `/var/www/hal_vegaml` (porta locale **8094**, alias `hal-vegaml`/`vega` su halnet, bind ro di `hal_system1/data` e chiave policy `hal_vegaml/keys`)                                                                                                            |
| MCP           | `POST /mcp` — `vega_decide` (schema vegaml `questions` o grafia laya `options`+`criteria`), `vega_risk`, `vega_policy` (list/info), `vega_health` (mode, model_loaded, policy)                                                                                 |
| REST interno  | `POST /v1/decide` — stessa auth, usato **solo** dalla scala System 1.5 di `mcp_laya.py` (evita l'handshake MCP per hook)                                                                                                                                       |
| Scala         | `VEGA_LADDER=1` nel laya-mcp: su `escalate_system2` decisionale allega nel payload il campo `vega` (`selected/confidence/route/abstain/risk`) **senza toccare recommendation**; `abstain`/`route=review` = l'escalation a System 2 è confermata, ora informata |
| Apprendimento | batch, mai online (il pacchetto aperto non lo prevede): le vote `laya_outcome` → `fit_policy.py` (split 70/30, guard accuracy ≥ 0.60 su holdout) → policy-cartella in volume → `vega_decide` la matcha per firma delle domande                                 |
| Operatività   | `/update-vega` (skill L2 in `hal_system1/.agents/skills/`) e i suoi due script standalone in `hal_system1/scripts/` (`update-vega.sh`, `update-vega-policy.sh`), in **cron 06:00** (lock flock, log in `hal_system1/logs/update-vega/`)                        |
| Gate          | `make vega-up` / `vega-health` / `vega-smoke`; `mcp_registry.py health hal_vegaml`; pin PyPI mai bump da cron                                                                                                                                                  |

Regola di ingaggio: testo→label = `laya_*`; decisione tra opzioni enumerabili
con bisogno di astensione/rischio/trace = `vega_*`. Lo stato è testo: redigere
i segreti prima (alleanza hal_secrets), nessuna rete uscita dal container salvo
il download HF del cold-start (volume `vega_hf`, come `laya_hf`).

```bash
python3 mcp_registry.py call hal_vegaml vega_decide \
  '{"state":"commit tocca solo docs","options":["docs","fix","feat","chore"]}' \
  --purpose "verdetto calibrato commit type"
```

## 14. Diagnosi errori System 2 dal consumer (2026-12-30, HT-100)

- `"Could not reach upstream provider"` (502), `Upstream provider timed out` (504) e il dettaglio `{"error":"upstream_http","provider_status":N}` sono sollevati dall'orchestratore **hal_system2** (`app/main.py`, `chat_errors.py`) — non dal gateway né dal facade: grep della stringa su hal_gateway = zero riscontri. System 1 (laya, GPU locale) non li emette mai.
- Fonte di verità: gli eventi del container `hal_system2-orchestrator`, `/data/events/events-<YYYY-MM-DD>.jsonl` (`docker exec hal_system2-orchestrator grep '"kind": "error"' …`). `error_type=upstream_connection` = TCP mai stabilita; `upstream_http` = il provider ha risposto (`provider_status` nel payload; il corpo risposta non è persistito).
- `upstream_connection` su tutti i provider insieme = egress della macchina, non dei servizi. `ip route get 1.1.1.1`: se risponde `dev tun0`, la VPN detiene l'IPv4 di default. `curl -4 https://1.1.1.1/` → 000 mentre `curl --interface <scheda-fisica> -4 …` funziona ⇒ tunnel zombie (in `journalctl -t openvpn` il messaggio `write to TUN/TAP : Invalid argument`: tun0 resta UP con la rotta ma non incapsula). L'IPv6 dell'host non aiuta: i container non ce l'hanno. Firma: System 1 verde e System 2 KO. Rimedio: riavvio dell'unità del tunnel.
- `provider_status: 400` su una sola sessione, con lo stesso modello che altrove funziona = cronologia Zed fuori scala. Firma negli eventi: `laya_decision` con `n_messages`/`n_tokens_est` oltre la finestra, `tool_results_pruned` insufficiente, assenza di `context_trim` (il budget non era applicato alle richieste dirette senza provider preferito). Rimedio operativo: nuova conversazione. La patch T2-38 (hal_system2, preparata 2026-12-30) risponde a queste richieste con un 413 locale che riporta i numeri, prima di interpellare il provider.


## 15. Generazione media via System 2 — lane raster (2027-01-01)

Fatti verificati live su hal_system2 :8910 (porta canonica da `docs/mcp-endpoints.json`: 8910; assunzioni stantie tipo :9093 generano falsi «gateway giù»).

- **Modello su lane Token Plan**: `qwen-image-3.0-pro` (id in catalogo). Nessun «3.5» upstream: prima di toccare config o gate, sondare `GET /v1/models` per lane (2027-01-01: Token Plan 25 id, PAYG 107 id, OrcaRouter 223 id). PAYG espone la famiglia image e tollera l'automazione: se basta l'uso script, aggiungere l'entry a `qwen_payg` e non toccare il gate.
- **Body della richiesta**: forma OpenAI con `messages[].content` ad array di blocchi (`[{type:"text",text:…}]`). Content stringa nuda o campi extra (`modalities`, `extra_base64`) → 400 dalla lane → 502 `upstream_http`/`provider_status` (§14). Null'altro serve.
- **Risposta**: forma nativa DashScope, non OpenAI: `output.choices[].message.content[]` = `{type:"image", image:<URL OSS firmata>}` (niente base64). La URL va scaricata prima della scadenza della firma; il formato segue il prompt (anche verticale, es. 1792×2400).
- **Il tool MCP `system2_chat` è inutilizzabile per le immagini**: normalizza la risposta in `ok/content/model/usage` e perde l'URL nativo (`content:null` anche quando `usage` certifica l'immagine). Media → HTTP diretto `POST :8910/v1/chat/completions` con `SYSTEM2_API_KEY` (il tool richiama lo stesso endpoint internamente).
- **Gate lane (T1-01)**: la chiamata script passa solo se il token `model` richiesto è in `SYSTEM2_LANE_USE_CASES` (default `image-gen`). Il token deve esistere in catalogo come **id** di use case (chiave in `app/config.py`): un'allow-list dangling passa il gate e muore al routing. Use case `image-gen` → `qwen-image-3.0-pro` dal rv78. Il segnale interattivo (tools/tracce tool) non va mai fabbricato: la manopola umana è l'allow-list, non lo spoofing.
