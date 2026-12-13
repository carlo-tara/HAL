# 36 — Sthiti: memoria parametrica nell'ecosistema HAL

> Fonte: <https://github.com/NandhaKishorM/sthiti> — v2.1.1 (PyPI, 5/dic/2026),
> commit PoC `3bdf24c`, Apache-2.0, Python ≥3.10, deps `torch≥2.4`,
> `transformers≥5.8`, `safetensors`, `datasets`.
> Stato: **proposta in corso d'opera** — PoC fase 0 **verde** (2026-12-13),
> servizio registrato opt-in nel registro, repo fratello **attivo** in
> `/var/www/hal_sthiti` (migrazione + `git init` + probe registro 2026-12-13;
> commit e build immagine a cura del repo).
> Scopo: definire _dove_ e _come_ il continual learning per neuroni si innesta
> nei livelli di memoria HAL senza violare i vincoli del canone (niente runtime
> alternativo, System 2 fisso, telemetria obbligatoria).

---

## 0. Che cos'è (codice verificato, non il pitch)

Sthiti cuoce un fatto — `(subject, question, answer)` — **nei pesi** di un LLM
causale aggiungendo **due neuroni per soggetto** in un layer feed-forward
occupando slot inutilizzati, e aggiunge un gate che a domanda chiusa instrada
chiave→valore. Non modifica nessun peso esistente: nessuna gradient step sulle
matrici originali, quindi nessun _catastrophic forgetting_ delle capacità
native. L'output è un **normale checkpoint HF** (`save_pretrained`): i metadati
del store vivono nel `config.json` del modello, quindi ogni fatto è
ispezionabile e rimosvibile.

API verificata sulle firme reali (container `laya-gpu`):

| Funzione        | Firma                                                                                                                                    |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `sthiti.learn`  | `(model, tokenizer, item: dict\|str, **opts) -> List[Learned]` — `Learned(written, switched_off, loss_before, loss_after, seconds, ...)` |
| `sthiti.facts`  | `(model) -> List[Dict]`                                                                                                                  |
| `sthiti.forget` | `(model, tokenizer, subject: str) -> bool` — **un soggetto per call**                                                                    |
| `sthiti.stats`  | `(model) -> Dict`                                                                                                                        |

Non esiste `sthiti.ask` al top-level: la domanda è una **normale
`model.generate()`** — il routing è nei pesi. I fatti sono _replayabili_ su un
modello diverso (test upstream: same facts → new base).

Limiti di natura (dai test del repo, non dal marketing):

- FFN **densa**: llama/qwen2 ok; `mixtral`, `qwen2_moe`, LFM2 → `NotImplementedError`.
- Fatti brevi a soggetto singolo; soggetti con parole comuni rifiutati.
- **Invariante operativa (scoperta al pilot)**: il `subject` deve comparire
  alla lettera nella `question` (il pacchetto valida a runtime; il server
  `hal_sthiti` ora la verifica in enqueue, evitando bake sprecati) e
  l'ask va fatto in **formato chat** (il gate si attiva sul prompt che
  `learn` ha visto, non sul testo nudo).
- Scala testata: ~1000 soggetti; collisioni e saturazione crescono oltre
  (`Learned.switched_off` segnala i soggetti in collisione → restano nel
  layer testuale).
- I fatti cotti non si comportano come fatti nativi sotto riformulazione forte.
- Stato del pacchetto: Alpha (`Development Status :: 3`).

## 1. PoC fase 0 — ESEGUITO, verde (2026-12-13)

- Ambiente: repo clonato in `hal_gateway/.scratch/sthiti`; runner = immagine
  **`laya-gpu`** (py 3.10.12, **torch 2.6.0+cu124**, **transformers 5.20.2** —
  i vincoli `≥2.4`/`≥5.8` sono già soddisfatti dai wheel presenti, zero
  download). `pip install -e . --no-deps` + pytest.
- **Suite upstream: 30/30 passati in 21,2 s su CPU** (`CUDA_VISIBLE_DEVICES=`,
  `HF_HUB_OFFLINE=1`). I test usano modelli tiny random-init: nessuna rete,
  nessuna GPU.
- Hardware locale da considerare: la GPU del stack (Quadro M2200, 4 GB) è già
  impegnata da Laya (~1.23 GB): **il bake è un job batch offline o CPU**, mai
  un servizio hot concorrente.
- Porte libere verificate (`ss -tln` + registro): 8094/8095 già prese da
  hal_vegaml/infer → **hal_sthiti server 8096, worker interno 8097**.
- Smoke test del servizio scaffold: `python3 tests/test_smoke.py` → **OK**
  (7 tool, idempotenza bake, validazioni, journal, health GET — stdlib-only).
- **Pilot E2A (stessa giornata, dopo la migrazione)**: ciclo completo
  enqueue → spool → worker → checkpoint → manifest → ledger → ask su base
  llama tiny random-init (14 fatti dal `registro_learnings_202611`):
  **8 written, 6 switched_off (collisioni su vocabolario sintetico), 0 failed**,
  bake ~30 s su CPU; risposte token-soup _attese_ su modello random → la
  semantica richiede il base model reale pinnato (gate §5/4). Scoperte cablate:
  invariante `subject ∈ question` (validata in enqueue) e ask in formato chat.

## 2. Posizionamento: la memoria HAL a quattro livelli

> **Drift rilevato al pilot (2026-12-13)**: `mental_model_list` restituisce 0
> su tutti i 22 documenti del chunk-store e nessun db M4 esiste nel data dir:
> la catena M4→bake è il design target, ma il primo alimentatore reale è la
> distillazione diretta dai chunk (fonte usata: `registro_learnings_202611`).

| Livello         | Servizio                  | Dove vive la conoscenza   | Lettura                                |
| --------------- | ------------------------- | ------------------------- | -------------------------------------- |
| Documentale     | `hal_mcp_docs`            | chunk su disco            | `chapter_route` (System 1, zero token) |
| Materializzata  | M4 (`mental_model_store`) | SQLite, risposta testuale | DB read, zero retrieval/LLM            |
| Semantica       | `hal_memory` (hindsight)  | bank esterno, embedding   | retrieval cross-sessione               |
| **Parametrica** | **`hal_sthiti`**          | **pesi del modello**      | **`generate()` ordinaria**             |

Sthiti non sostituisce nessuno dei tre: riempie il buco tra il _registrare_
apprendimenti (M4, outcome votes, learnings) e il _materializzarli_ in una forma
che non richiede più alcun retrieval. Regola di routing tra livelli: fatto
stabile, breve, a soggetto singolo e ≤~1000 per dominio → bake; altrimenti
resta testuale/semantico.

## 3. Il servizio `hal_sthiti` (registrato, in review)

Repo in `/var/www/hal_sthiti` (migrato il 2026-12-13 dal review in
`.scratch/`, pattern dei fratelli):

- `server.py` — MCP HTTP **stdlib-only** :8096 (trasporto identico ai
  fratelli: `POST /mcp`, bearer `MCP_API_KEY`, `GET /health`, journal
  append-only con `X-HAL-Caller`/`X-HAL-Purpose`). Zero torch: coda, manifest,
  ledger, letture degradate funzionano anche a worker spento.
- `worker.py` — l'unico processo torch+sthiti (profilo `sthiti-worker`,
  :8097 interno non pubblicato): consuma lo spool, `learn()` fattor per fatto,
  checkpoint nuovi a ogni bake, `/ask` `/stats` `/forget`.
- Contratto store: `spool/{inbox,done,failed}/<job_id>.json`,
  `manifest.json` (bakes + `current`), `facts.jsonl` (ledger contabile con
  tombstone `op:"forget"`), `checkpoints/<job_id>/` (mai sovrascritti).
- Bake idempotente: `job_id = sha256(model|facts_sha)[:12]`; call ripetuto =
  nessuna ri-coda.

Registrazione già applicata nel canone (diff verificabili):

- `docs/mcp-endpoints.json` — entry `hal_sthiti` (port 8096, status opt-in,
  `generated` → 2026-12-13);
- `deploy/mcp-http.compose.yml` — servizi `sthiti` (profili `sthiti`+`full`) e
  `sthiti-worker` (profilo solo-on-demand), volume `sthiti_store`, commento
  proxy gateway `HAL_MCP_URL_HAL_STHITI`;
- `docs/mcp-http.md` — riga in §1 + §nuovo «hal_sthiti»;
- `AGENTS.md` — riga «Fatti che vivono nei pesi» nella tabella MCP.

## 4. Le corsie nell'ecosistema

### 4.1 `a-knowledge` / `hal_mcp_docs` — fit primario (M4 → M5)

I mental model M4 sono **già** coppie `(domanda fissa → risposta materializzata)`
per documento: il feed del bake è pronto senza pipeline nuove. Proposta:

1. System 2 distilla dal documento ≤1000 triplice `(subject, question, answer)`
   (entità definite, soglie, formule corte — il tipo di fatto che Sthiti tiene);
2. `sthiti_bake` li cuoce su un piccolo modello HF denso (classe Qwen2 0.5–0.8B,
   ~1–1.7 GB fp32; base model pinnato per rev come `LAYA_MODEL`);
3. `chapter_route`/`mental_model_recall` restano autoritativi per fedeltà alla
   fonte; il modello cotto risponde alle **sintesi cross-capitolo** e regge
   riformulazioni che il retrieval testuale non fa;
4. fatti in collisione o troppo lunghi → restano nel layer M4 (ibrido pulito,
   deciso da `Learned.switched_off` e dalle validazioni del server);
5. **gate di qualita' misurato (E2B+E2C, 2026-12-13)**: `written=40/40` NON significa
   recall — l'eval su domande verbatim da' OK 17 / PARTIAL 11 / MISS 5+12 (E2C,
   soggetti tutti distinti). Promuovere SOLO gli OK (`facts/parametric-ok-202612.jsonl`),
   `sthiti_forget` del resto (verificato: dimenticato → domanda degrada a
   allucinazione base, promosso → risposta esatta 1.00). Classi di fallimento:
   valori numerici/percentuali, risposte brevissime, soggetti con token
   in comune, risposte contenenti codice. Regola operativa: soggetti
   lessicalmente distanti + `eval_recall.py` obbligatorio prima di considerare
   un bake "servibile"; il resto resta nel layer testuale.

### 4.2 `hal_system1` (Laya) — corsia sperimentale con gate, mai default

Oggi `/outcome` registra i voti di calibrazione ma il miglioramento del
checkpoint dipende solo dalle revision upstream. Sthiti chiude il loop, con
due corsie ordinate per realismo:

- **1a — vocabolario di dominio** (realistica): cuocere in una _copia ombra_
  del checkpoint i nomi propri di HAL (servizi, progetti, brand) → decision
  family corretta, per ridurre i miss di routing/noul su entità proprie.
- **1b — correzioni outcome** (sperimentale): `(prompt normalizzato, famiglia,
correzione)` → fatti. Attenzione: i prompt decisionali sono parametrici
  nell'opzione-set, non fatti a soggetto stabile → fragile.

Gate non negoziabili: (i) verificare che l'architettura del checkpoint
servito sia FFN densa supportata; (ii) bake solo su shadow checkpoint, mai
sul modello servito; (iii) swap della rev pinnata consentito solo dopo che
la **telemetria esistente** (accuracy by band, blind-vote, `make telemetry`)
è migliore sulla copia; (iv) rollback = pin precedente, sempre disponibile.

### 4.3 `hal_system2` — nessun cambio di runtime (vincolo AGENTS.md)

Il canone vieta runtime alternativi e modelli diversi ai subagent: Sthiti
**non** entra come modello servito né come opzione di routing. Entra come
**toolchain offline del System 2**: è l'agente System 2 che distilla i fatti,
li valida (passata «fresh eyes», pattern di skill-creator) e ne approva il
bake. Il checkpoint cotto è un artefatto con provenienza, come un bundle.

### 4.4 `hal_memory` / `/learn` — politica tra livelli

- `/learn` (L0) guadagna un sink opzionale: apprendimento confermato →
  triplice candidata → `sthiti_bake` previa approvazione umana.
- `reflect` di hindsight può emettere _bake candidates_ (credenze
  high-confidence e brevi) invece di restare solo testuali.

## 5. Rischi e gate

| #   | Rischio                                        | Mitigazione                                                                                                |
| --- | ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| 1   | Pacchetto Alpha, scala >1000 fatti non testata | cap `STHITI_MAX_FACTS=1000` nel server; ledger ispezionabile; forget sempre disponibile                    |
| 2   | GPU M2200 4 GB contesa con Laya                | worker solo profilo on-demand; default CPU per il bake; serving del modello cotto NON previsto nello stack |
| 3   | Fatti cotti < nativi sotto riformulazione      | il layer testuale resta autoritativo; bake è additivo                                                      |
| 4   | Architettura Laya ignota per la corsia 4.2     | gate di verifica su config del checkpoint + eval telemetry prima di ogni swap                              |
| 5   | Supply chain (deps pesanti, download HF)       | pin `sthiti==2.1.1` + commit PoC; `STHITI_BASE_MODEL` pinnato per rev; cache HF su volume                  |
| 6   | Deriva del registro/compose                    | `make mcp-gate` + `make mcp-health`; entry marcata `status: opt-in`                                        |

## 6. Fasi

| Fase | Contenuto                                                                                              | Stato                                                                                                                                                                                                                                                                                                                                                                                        |
| ---- | ------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0    | PoC upstream (clone + suite CPU nell'immagine del stack)                                               | **fatta, 30/30**                                                                                                                                                                                                                                                                                                                                                                             |
| 1    | Scaffold servizio + smoke + registrazione canone                                                       | **fatta (in review)**                                                                                                                                                                                                                                                                                                                                                                        |
| 2    | Migrazione `/var/www/hal_sthiti`, `git init`, build immagine, `make mcp-gate` verde con profilo attivo | **migrato 2026-12-13** (probe health/bake via `mcp_registry call`, journal e idempotenza verificati; commit e up del profilo restantes)                                                                                                                                                                                                                                                      |
| 3    | Pilot M5 su un documento reale con M4 già popolato (≤200 fatti), report recall vs retrieval            | **completo 2026-12-13 (E2B+E2C)**: E2B 14 fatti Qwen2-0.5B fp16 (14/14 written) → eval OK 6/PARTIAL 3/MISS 5; E2C 40 fatti a soggetti distinti → **OK 17 / PARTIAL 11 / MISS 12**, gate applicato: `sthiti_forget` dei 23 non promossi → **17 fatti fidati nel modello**, sanity: promossi = risposta esatta, dimenticati = degradati a base. Promossi in `facts/parametric-ok-202612.jsonl` |
| 4    | Corsia 1a su shadow checkpoint Laya + gate telemetria; 1b solo se 1a verde                             | sperimentale                                                                                                                                                                                                                                                                                                                                                                                 |
| 5    | Sink `/learn` + bake-candidates da `reflect`                                                           | futuro                                                                                                                                                                                                                                                                                                                                                                                       |

## 7. Follow-up di canone (quando si esce dalla review)

- La migrazione crea il repo fratello: aggiungere una riga a
  `agents/consumers.list`? **No** — è un _servizio_, non un consumer di
  skill; la lista resta per i repo che montano il canone.
- Se nascerà una skill `sthiti` (protocollo di bake per gli agenti), la sua
  creazione **deve** rigenerare `toth-index.json` nello stesso commit e
  aggiornare il fence `hal-contract` nei consumer (regola Toth).
- `make mcp-report` includerà hal_sthiti appena il traffico passa dal
  gateway (`mcp_call` + purpose): il report deve rispondere a
  «quando, quale, perché» anche per i bake.
