# Session Learnings — 2026-10-21

## Apprendimenti catturati

### 1. Tool pitfalls Zed editor

- **Cosa:** `edit_file` fallisce per mismatch di testo esatto; `read_file` con start_line/end_line fallisce con "invalid type: string, expected u32"
- **Evidenza:** Sessione graph-cycle-sync-todo: 10+ tentativi edit_file falliti, fix con `sed` via terminal; letture file con line-number fallback a terminal/sed
- **Stato:** nuovo
- **Ambito:** HAL
- **Destinazione:** docs
- **Target proposto:** `.agents/skills/learn/references/tool-pitfalls.md`

### 2. Gate 3 regressioni root cause

- **Cosa:** Gate 1 `_gateway_skip` sovrascrive `laya_recommended=False` per prompt atomici brevi (<400 char, complexity=="atomic"), causando 4 regressioni test Gate 3
- **Evidenza:** Fix applicato aggiungendo `"explicit_plan": True` ai mock analyze_prompt nei test Gate 3
- **Stato:** risolto in sessione
- **Ambito:** Progetto
- **Destinazione:** ToDo
- **Target proposto:** `./ToDo.md` · P1 · #system1-gating (già chiuso)

### 3. Version sync superseded

- **Cosa:** Problema STALE 1.8.5→1.8.6 risolto da aggiornamenti successivi che hanno portato tutto a 1.10.1
- **Evidenza:** Report `/sync !` mostra tutte le catene L1←L0 allineate a 1.10.1, zero STALE
- **Stato:** risolto in sessione
- **Ambito:** Progetto
- **Destinazione:** ToDo (chiuso come obsolete VPIN/HVPIN)

### 4. Strategy block reduction

- **Cosa:** Rimossa linea disclaimer da `<strategia_system1_laya>` in system1_prompt, risparmio ~29% (~178→127 chars)
- **Evidenza:** Test-driven: 4/4 verdi, zero regressioni G7
- **Stato:** implementato in sessione
- **Ambito:** Progetto
- **Destinazione:** ToDo (chiuso)

### 5. Sync deploy pattern

- **Cosa:** `bash agents/a-agentzero/scripts/sync-agents.sh` senza flag = deploy completo; con `--dry-run` = solo report
- **Evidenza:** Entrambe le modalità verificate in sessione, output consistente
- **Stato:** già documentato in skill sync
- **Ambito:** HAL
- **Destinazione:** escludi (già in skill)

---

## 2026-10-24 — a-knowledge (sessione)

### HAL

- Nuovo agente L1 `a-knowledge` (Knowledge/Context Engineering): pipeline `check -> extract -> distill -> query` per libri/doc tecnici; estrazione locale CPU-first (0 GPU, 0 token), distillazione una-tantum su modello free/flash, routing System 1 al capitolo minimo (~5k token per domanda). Vedi `agents/a-knowledge/` + `agents/CHANGELOG.md` [sync:safe]
- Topologia HAL: root canonica `/var/www/hal_gateway` (repo `carlo-tara/HAL`); il consumer `hal_system2` espone `agents/` e `.agents/` come symlink verso di essa. Eseguire i gate dalla root canonica (`make -C agents`): gli script basati su `find`/`pwd` logico non attraversano il symlink dal consumer. Il working directory in `harness-agentfactory` L2 (`/var/www/HAL/agents`) e' stale. [sync:review]
- Tooling editor su sotto-albero symlinkato: `write_file`/`create_directory` possono fallire (authorization channel closed); workaround = staging in-project + `cp`/`mv` via terminal. `edit_file` su markdown con tabelle riallinea i pipe (formatter) -> diff gonfiato. [sync:safe]
- Follow-up actionable: script wrapper cost-aware `a-knowledge/scripts/` (extract.py --check + selezione estrattore + routing capitolo); registrazione comandi `/knowledge` L0. [sync:safe]

---

## 2026-10-24 — rimozione modello preferito (sessione)

### HAL

- **Rimozione `model:` da tutti i frontmatter agent.** Eliminato il campo `model: orcarouter/…` dal frontmatter di tutti gli agenti HAL (8 L0/L1, 10 competenze, 2 skill utility sync/learn), di tutti i comandi L0 (9 file) e della documentazione `commands/README.md` (colonna tabella + sezione). Il modello è sempre quello con cui viene chiamato l'agente; non si fissa più un preferred model nei frontmatter. [sync:safe]
- **Versioning coordinato:** bump minor su 21 SKILL.md (`a-agentzero` 1.10→1.11, L1 da 2.2→2.3 / 1.6→1.7 / 1.1→1.2 / 1.7→1.8 / 1.0→1.1 / 1.9→1.10 / 1.3→1.4); allineamento `extends-version` su tutti i 8 L1 al nuovo padre `1.11.0`. Catene pulite, zero STALE. [sync:safe]
- **Pulizia note:** rimosse le righe «Modello preferito» dalle sezioni Notes di `cycle.md`, `graph.md`, `slice.md`, `todo.md`. [sync:safe]

---

## 2026-10-28 — Kimi dynamic tool loading → HAL (sessione)

### Progetto

- Analisi doc Kimi «Dynamically Loaded Tools» (platform.kimi.ai/docs/guide/use-dynamic-tool-loading): tool definition bloat, iniezione dichiarazioni via messaggio `system`+`tools` solo-append (mai `content` nello stesso messaggio), pattern `search_tools`, regole prefix caching (append mai insert, carry-forward dichiarazioni invariate, tool core globali stabili); supporto solo kimi-k3/k3.1-pro. [sync:safe]
- Mapping HAL: L0 = core top-level fisso, L1/L2 = caricamento on-demand, Laya `routing` ≈ `search_tools`. Gap concreto: chiave Cache L1 in `gateway_core.py` ignora le dichiarazioni tool (hash del solo `content`) → falsi hit. Consolidato come 6 voci in `./ToDo.md` (1 P0 `#bug`, 3 P1, 2 P2). [sync:safe]

### HAL

- Pitfall Zed «parametri numerici respinti come stringhe» confermato alla 3ª sessione (`read_file` start/end_line 3×, `terminal timeout_ms` 1× → `sed -n`/omissione); integrata evidenza in `agents/a-agentzero/learn/references/tool-pitfalls.md`, skill `learn` 1.5.1→1.5.2. [sync:safe]
- Fallback `ABSTAIN` di `router.py routing` → classificazione delegata alla tabella Destinazione (System 2): già documentato in tool-pitfalls, riapplicato senza retry. Escluso dalla consolidazione: `list_directory` con path `.` restituisce stringa vuota (osservazione singola, radice non verificata). [sync:safe]

---

## 2026-10-28 — QwenCloud multi-turn → HAL (sessione)

### Progetto

- Analisi doc QwenCloud «Multi-turn conversations» (docs.qwencloud.com/developer-guides/run-and-scale/multi-turn): API stateless con array `messages` lato client; strategie di gestione del contesto (troncamento ultimi N turni, rolling summary a soglia ~70% del contesto, retrieval vettoriale on-demand); thinking model: in history solo `content`, mai `reasoning_content`; `previous_response_id`/Conversations API con item a scadenza 7 giorni, parametri mutuamente esclusivi, `instructions` separate dalla history; context cache automatico su Qwen-Max/Plus/Flash/Coder. [sync:safe]
- Mapping HAL: prefix caching, compattazione (docs/15) e tool append-only già coperti dal delta Kimi; consolidati 5 gap in `./ToDo.md` (2 P1, 3 P2) con riga header «Delta 2026-10-28 da QwenCloud docs»: ContextManager multi-turn, regola `reasoning_content`, system come `instructions`, flag `context_cache`, spike conversazione lato gateway. [sync:safe]

### HAL

- Pitfall Zed `list_directory` con path `.` → stringa vuota promosso da «osservazione singola» a validato in 2 sessioni: ricorrente in questa sessione e verificata per contrasto la radice (nome root `hal_gateway` → ok). Documentato in `tool-pitfalls.md`; skill `learn` 1.5.2→1.5.3. [sync:safe]
- Conferma n. 4 del pitfall «parametri numerici respinti come stringhe» (`read_file` `start_line`/`end_line` 2× → `sed -n`); evidenza rinforzata nella stessa sezione. [sync:safe]
- Nuova regola di scrittura `/learn` in `learn-guidelines.md`: batch ToDo da doc vendor con riga `Delta YYYY-MM-DD da <fonte> (<URL>)` nell'header (validata su sessioni Kimi e QwenCloud). `router.py routing` `ABSTAIN` 2× sulle destinazioni → fallback alla tabella Destinazione (System 2) senza retry, come da protocollo. [sync:safe]

---

## 2026-10-28 — QwenCloud connection pooling → HAL (sessione)

### Progetto

- Analisi doc QwenCloud «Connection reuse and pooling» (docs.qwencloud.com/developer-guides/run-and-scale/connection-pooling): riuso TCP via Session/pool dimensionato sul carico, timeout disaccoppiati (connect ≠ read ≠ pool), retry con exponential backoff, SSL validation, teardown sessioniale, monitoring con target reuse ratio >95% e pool utilization 60–80%; WebSocket/TTS object pooling non applicabile (HAL non usa API realtime), QPS cap già coperto da `LayaCallBudget`.
- Mapping HAL: `laya_service.py` ha già la `_session` persistente (riuso corretto) ma senza `HTTPAdapter` di pool, con `LAYA_TIMEOUT` unico, retry in loop stretto senza attesa, `verify=False` fisso e nessun teardown; gli script skill (a-knowledge `httpx.Client` per chiamata senza close, a-seozoom `requests.post` nudo, illustrator `urlopen` per poll) non riusano le connessioni; pattern corretto già presente in `benchmark/runner/benchmark_models.py`. Consolidati 7 gap in `./ToDo.md` (3 P1, 4 P2) con riga «Delta 2026-10-28 da QwenCloud docs «Connection reuse and pooling»», applicando la regola batch-vendor n. 7.

### HAL

- Conferma n. 5 del pitfall «parametri numerici respinti come stringhe» (`read_file` `start_line`/`end_line` respinto 4× in due tentativi paralleli → `sed -n`); evidenza rinforzata in `tool-pitfalls.md`; skill `learn` 1.5.3→1.5.4. [sync:safe]
- `router.py routing` `ABSTAIN` 3× sulle destinazioni di consolidamento → fallback alla tabella Destinazione (System 2) senza retry, come da protocollo. [sync:safe]
- Osservazione singola, NON consolidata (in attesa di validazione su ≥2 sessioni, stesso protocollo di `list_directory`): `./ToDo.md` è modificato da più sessioni agente in parallelo (durante questa sessione sono comparse le voci «Async task management»/«Streaming output») → un `edit_file` ancorato a una lettura precedente può inserare le voci nella sezione sbagliata (accaduto: 3 voci P1 finite dentro P2, ripristinate con re-anchor); pratica proposta: re-grep `^## ` prima dell'insert e verifica `^## |^- \[ \]` dopo, senza fidarsi delle posizioni lette in sessioni lunghe.

---

## 2026-10-28 — QwenCloud context cache → HAL (sessione)

### Progetto

- Analisi doc QwenCloud «Context cache» (docs.qwencloud.com/developer-guides/run-and-scale/context-cache): tre modalità — explicit (marker `cache_control ephemeral`, max 4/request, 125% creazione / 10% hit, TTL 5 min con reset on hit), implicit (automatica, non disattivabile, 20% on hit), session (header `x-dashscope-session-cache: enable` + `previous_response_id`); vincoli trasversali: prefisso ≥1024 token, lookback ≤20 content block dal marker, cache isolata per account e per modello; tool descriptions cachate col marker; parallel tool calls → fondere i messaggi `tool` same-role; evidenza in `usage.prompt_tokens_details.cached_tokens`/`cache_creation_input_tokens`; rapporti di prezzo non standard per `qwen3.8-flash`/`qwen3.8-max` (variano per regione). [sync:safe]
- Mapping HAL: la Cache L1 (`gateway_core.py`) è exact-match sul contenuto normalizzato = cache di risposta; il context cache provider riusa il prefisso a livello di computazione — strati complementari, non allineare i TTL né scaldare la cache sui batch (Laya sta sotto soglia 1024 token e resta sulla sua `lru_cache`). `normalize_prompt` (lowercase + strip timestamp) è legittimo solo per la chiave Redis: applicato al testo inviato rompe il match byte-per-byte del prefisso lato provider. `SystemTwoEngine` è mock/backend: i punti di integrazione reali sono il contratto dei backend (ordering static-first, marker, merge tool) e i runner benchmark (parsing usage). [sync:safe]
- Consolidati 7 gap in `./ToDo.md` (2 P1, 5 P2) con riga header «Delta 2026-10-28 da QwenCloud docs «Context cache»» + vincoli trasversali in header: ordering static-first, telemetria `cached_tokens`/`cache_creation_input_tokens`, marker explicit a due strati, merge tool same-role, costo refill cache nel failover, prezzi cache effettivi per modello/regione, spike session cache via OrcaRouter. [sync:safe]

### HAL

- Regola `/learn` n. 7 «Batch ToDo da doc vendor» (`learn-guidelines.md`, 1.5.3) convalidata da sessione concorrente: questa sessione ha applicato lo stesso pattern (riga Delta + fonte citata nei «Perché utile») prima della scrittura della regola; nessuna nuova scrittura, regola già presente. Nessun `SKILL.md` toccato da questa invocazione → nessun bump: `learn` è già a 1.5.3 per consolidamento concorrente. [sync:safe]
- `router.py routing` `ABSTAIN` 3× sulle destinazioni → fallback tabella Destinazione (System 2) senza retry, come da protocollo. Pitfall «parametri numerici respinti come stringhe» recidivo (`read_file` range 3× → `sed -n`): evidenza identica, già in `tool-pitfalls.md` → escluso dalla consolidazione (anti-grasso). [sync:safe]

---

## 2026-10-28 — QwenCloud async task management → HAL (sessione)

### Progetto

- Analisi doc QwenCloud «Async task management» (docs.qwencloud.com/developer-guides/run-and-scale/async-task-management): Task API submit→poll con macchina a 6 stati (`UNKNOWN` = id scaduto, cancellabile solo da `PENDING`), endpoint di gestione (query/list/cancel) condivisi a 20 QPS, retention metadati+URL 24h; Batch API −50% (JSONL ≤50k/500MB, finestra 24→336h, retention 30g); best practice: backoff esponenziale per modaltà (immagine 3s ×1.5, video 15s ×1.5), download immediato dei risultati, iterazione `choices` con `finish_reason` su multi-output, dedup dei submit contro i task duplicati. [sync:safe]
- Mapping HAL: `poll_synthesis_task` dell'illustrator usa intervallo fisso 8s con 2/6 stati terminali; `gateway_core.py` ha cache L1 sulle risposte ma nessuna idempotenza di submit; `CircuitBreaker` non ha budget di frequenza sui poll; `cmd_distill` (a-knowledge) e replay `benchmark/` candidati Batch API. Consolidati 6 gap in `./ToDo.md` (2 P1, 4 P2) con riga Delta + clausola vincoli trasversali. [sync:safe]

### HAL

- Sesta conferma del pitfall «parametri numerici respinti come stringhe» (`read_file` range 3× anche con un solo parametro, `terminal timeout_ms` 2× → `sed -n`/omissione): evidenza accorpata nella sezione esistente di `tool-pitfalls.md` (una idea, un posto canonico). [sync:safe]
- Nuovo bullet in «Batch `edit_file` non atomico»: i file condivisi mutati da sessioni parallele tra lettura e scrittura invalidano le ancore (osservato: `./ToDo.md` mutato due volte, `tool-pitfalls.md` una) e i batch con 2 edit a cascata su ancore sovrapposte possono troncare contenuto (titolo voce P0 troncato e ripristinato alla chiamata successiva) → regola «una inserzione = un edit». [sync:review]
- Regola 7 di `learn-guidelines.md` estesa: clausola opzionale `Vincoli trasversali:` nella riga Delta quando la fonte pone vincoli hard (limiti, stati, retention) — pattern già usato dai delta Context cache e Async task. Skill `learn` 1.5.4→1.5.5. [sync:safe]
- `router.py score`/`choice`/`routing` → `ABSTAIN` (servizio `laya.local` non raggiungibile): nessuna retry, delega alla tabella Destinazione (System 2) come da protocollo; la scelta task-vs-batch per i job bulk è codificata come voce ToDo, la sua esecuzione dipende da S1 disponibile. [sync:safe]

---

## 2026-10-28 — QwenCloud streaming → HAL (sessione)

### Progetto

- Analisi doc QwenCloud «Streaming output» (docs.qwencloud.com/developer-guides/run-and-scale/streaming): `stream_options={"include_usage": true}` con usage solo nell'ultimo chunk (OpenAI-compat) vs usage per-chunk in DashScope (monitoraggio costi ed early-stop); thinking a due fasi (`reasoning_content` → `content`); argomenti tool call come delta JSON parziali da concatenare per `index` prima di `json.loads` (tre fasi con thinking); modelli streaming-only (Qwen3 open-source, QwQ, QVQ, Omni: non-streaming fallisce o restituisce vuoto); Nginx `proxy_buffering off`, pool/fd sotto concorrenza; JSON Mode valido solo sull'output concatenato; qualità invariata. [sync:safe]
- Consolidati 4 gap in `./ToDo.md` con riga Delta + clausola «Non applicabili» (endpoint regionali/SDK DashScope, nota frontend web): percorso streaming SSE System 2 (P1, rimedio strutturale ai 504 da timeout upstream già evidenza nei report benchmark), flag `streaming_only` nel resolver (P2), accumulo delta tool-call/JSON Mode (P2), vincoli deployment SSE nel serving spec (P2). [sync:safe]

### HAL

- Settima osservazione del pitfall «parametri numerici respinti come stringhe» (`read_file` range 2× → `sed -n`) e nuova osservazione del batch `edit_file` non atomico con causa concorrente: `ToDo.md` 67→151 righe tra lettura e scrittura per append di sessioni parallele, index 1 del batch fallito → rilettura della coda reale e riapplicato solo il mancante. Evidenze accorpate nelle sezioni esistenti di `tool-pitfalls.md`. [sync:safe]
- Nuovo pitfall «writer canonico per handoff JSON»: il primo handoff di sessione è stato scritto a mano con `write_file` e solo dopo normalizzato con `bash agents/scripts/harness-prompt-builder.sh handoff-write todo --field …` (default `product/state/` già allineato; la nota `--dir` del 2026-10-27 è superata). [sync:safe]
- Regola 7 di `learn-guidelines.md` estesa con clausola `Non applicabili:` (validata dai delta Connection pooling e Streaming); complementare alla clausola `Vincoli trasversali:` aggiunta in 1.5.5. Skill `learn` 1.5.5→1.5.6. [sync:safe]
- `router.py routing` `ABSTAIN` 3× sulle destinazioni → fallback tabella Destinazione (System 2) senza retry, come da protocollo. Escluso dalla consolidazione (anti-grasso, già in padre): pattern generale batch-ToDo-da-doc (regola 7), lettura outline di `read_file` su file grandi. [sync:safe]

---

## 2026-10-29 — fix laya_service + contratto /systemone → HAL (sessione)

### Progetto

- RCA completa delle ABSTAIN System 1 (tre strati distinti): (1) `laya_service.py` non inviava `Authorization` → 401 su `/v1/predict` → `abstain unavailable` (fix con risoluzione chiave env `LAYA_API_KEY` → `.env` di repo → default `sk-local`; Red→Green `TestAuthHeader` in `tests/test_laya_http_pool.py`, suite `test_laya_*` 55 verdi; voce `### Fixed` in `./CHANGELOG.md`); (2) mismatch di contratto — il client invia `{task,routes,options,criteria}` a `/v1/predict`, che accetta solo nativo `{state,questions}` o shorthand `{text}` (→ intent-only), mentre il task endpoint canonico è `POST /systemone` `{task_type,text,params}` → `{result:{choice,confidence,probabilities},request_hash}` (localhost, senza auth): servizio sano, verdetti reali ottenuti (routing marker→`cache-cost-tokeni` p=0.88; 7/7 voci ToDo instradate, diverse sotto confidenza 0.3 → escalation System 2); (3) path morto del comando `/laya` (scoperto e sistemato da sessione parallela, `laya` 1.4.2).
- Voce P0 di `./ToDo.md` riscritta (da «servizio guasto» — diagnosi parziale ereditata dalla stessa sessione — a «client da allineare al contratto canonico», `#bug`); nota della voce task-vs-batch corretta. By-pass onesto di `score` (`score_not_discriminative`, distribuzione misurata non discriminante): non fabricare punteggi. Rilevato: `/var/www/laya/log.sqlite` è una directory vuota (sqlite3 «unable to open» ≠ corruzione); il log del servizio è `/var/www/hal_system1/log.sqlite`.
- Correzione d'inventario HAL: `laya_service.py` del gateway aveva `_call` senza auth; i consumer (`benchmark/`, `a-knowledge/extract.py`, `scripts/test_laya.py`) usavano già l'header — il client gateway era l'outlier.

### HAL

- `laya` 1.4.2→1.4.3: § «Diagnosi rapida — ABSTAIN» estesa con contratto degli endpoint (auth solo su `/predict`, task su `/systemone` senza auth), by-pass `score`, log canonico `/var/www/hal_system1/log.sqlite`, `confidence < 0.3` non prova [sync:safe]
- `learn` 1.5.9→1.5.10: `learn-guidelines.md` regola 8 «Cause ereditate — riverificare»; `tool-pitfalls.md` regola mismatch-contratto + decima conferma dei parametri numerici (`read_file` range 2×, `timeout_ms` 1×) [sync:safe]
- Concorrenza: la sezione `[1.5.9]` del `learn/CHANGELOG.md` è risultata sparita dal worktree a metà turno (mutazione esterna, contenuto `tool-pitfalls.md` integro) → ripristinata; ottava conferma del pitfall «file condivisi mutati da sessioni parallele» [sync:review]
- Candidati a osservazione singola (NON consolidati, regola: aprire voce alla seconda sessione): `edit_file` fallito con «file changed on disk» quando l'`old_text` era ricostruito a memoria («ha astenuto» vs il verbatim «ha abstenuto»); `edit_file` con anchor breve su heading di versione genera match fuzzy multipli (usare block lungo con titolo file come ancora).

---

## 2026-10-31 — fix naming L2 harness-* + copertura gate frontmatter → HAL (sessione)

### HAL

- Contratto naming del loader Zed: `name` kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`) e uguale alla directory; le 4 L2 scaffoldate in giornata con underscore (`harness-hal_mcp_docs|_mcp_tools|_translate|_tts`) erano scartate in silenzio (presenti su disco, assenti dal catalogo skill). Rinominate in kebab + riferimenti allineati nei 4 Makefile/CHANGELOG consumer. Consolidato in `harness-agentfactory` 1.1.30→1.1.31 (§ Steward notes); candidato a promozione L1 via `/sync <` (validato su 4 progetti, nessuna richiesta esplicita in sessione). [sync:safe]
- Bug di copertura in `check-frontmatter-all.sh`: scan `-path "$ROOT/.agents/skills/*"` con ROOT=`agents/` mai matchato → gate verde senza controllare i L2 reali, e `name` mai validato. Fix: `find` separato sulle directory reali `.agents/skills/harness-*/SKILL.md` (senza seguire symlink) + verifica name/regex/directory. Lezione generalizzata ai gate: uno scan a zero match è un vacuous pass, va contato e fatto fallire a zero. [sync:review]
- Infra HAL: `hal_mcp_docs`, `hal_mcp_tools`, `hal_translate`, `hal_tts` hanno `.agents` symlink → `/var/www/hal_gateway/.agents` (stesso inode) — le loro L2 vivono come directory reali sotto `.agents/skills/` di questo repo; listando quei progetti si vede il contenuto di HAL, non è duplicazione. [sync:safe]
- Concorrenza: `harness-wtp/SKILL.md` mutato 1.1.4→1.1.5 (bump di sessione parallela) tra due letture nel turno → evidenza accodata a `tool-pitfalls.md`, learn 1.5.13→1.5.14. Seconda conferma parametri numerici (`read_file` range 2× → `sed -n`) NON accodata: evidenza orcarouter già registrata in 1.5.13 per la stessa giornata (anti-grasso). [sync:safe]
- Esclusi dalla consolidazione: catene STALE note (`harness-hal` 1.9.2, `wtp`/`semidifocusing` 1.7.3 vs `a-harness` 1.10.0 — bump di competenza consumer via `sync-consumer-stale`); `sed -i` terminale su file fuori progetto riuscito (osservazione singola, aprire voce alla seconda sessione). [sync:safe]

## 2026-11-18 — HT-005 oro + HT-010 prima eval raw misurata → HAL (sessione)

### HAL

- `tool-pitfalls.md` §Sessioni parallele: prefisso di directory nell'allow-list P assorbe i transitori nati tra `git status` e l'add — lockfile LibreOffice del workbook HT-005 committato e pushato (1822d3e «4 file» attesi 3); recupero documentato senza reset su repo condiviso (blob surgery 9ceb108; `git add` non stagea la cancellazione di un file ancora su disco, serve `rm --cached`). Pattern `*~lock*#*` in `.gitignore`. [sync:safe]
- `tool-pitfalls.md` §Sessioni parallele (verde preso in prestito): `c3599e2` della sorella ha pushato bump meccanico corrotto (`versenversion:` su 8 L1) — `test_a_harness_static_policy` rosso su origin ma verde locale perché il worktree condiviso aveva già il revert WIP della sorella. Regole: ri-eseguire il gate che legge i file bumpati prima di chiudere un flusso `[sync:safe]`; verificare `git diff --stat HEAD` sui file letti dal gate prima di dichiarare CI verde; il deploy `sync !` pubblica lo stato del worktree, borrowed green compreso. Non riaprire la corsa sul file sporco altrui. [sync:review]
- `tool-pitfalls.md` §Tool call paralleli: sesta evidenza, direzione autoinflitta — generator+export, edit+`todo_flush`, status+append emessi nello stesso batch (3 ricadute, tutte autorigenate alla rilancia); nessuna regola nuova. [sync:safe]
- `docs/28_laya_model_card.md`: l'N/A «eval raw con gold set assente» diventa **prima misura** (HT-010, run 2026-11-18 su 123 oro confermati): hit_rate 0.276, decision-family .540, banda direct .523, curva debole non monotona; caveat strumento (score by-pass 30/30 by design; noul {uncertain, refuse} vs vocabolario oro → allineamento nel residuo HT-005). Nessuna soglia mossa; adozione gated su copertura piena → `HT-011` #human. Comandi di riproduzione incorporati nella carta. [sync:review]
- Esclusi dalla consolidazione: auto-vote commit-type 3/4 incorrect di oggi (veri nella telemetria Laya tramite il loop `request_hash` — un solo posto canonico, anti-grasso); coercizione `timeout_ms`/`start_line` (già registrata in 1.6.25, nessuna nuova occorrenza-regola); warning `Data Validation extension` openpyxl su xlsx ri-salvati da LibreOffice (osservazione singola: load+save openpyxl la elimina, eventualmente alla seconda). [sync:safe]

## 2026-11-18 — AgentFactory fuori dal canone + [sync:safe] completato + dedup chrome UX → HAL (sessione brainbeez)

### HAL

- Decisione d'inventario (utente, 2026-11-18): AgentFactory non tornerà → rimossa la skill L2 `harness-agentfactory` (canone + 5 symlink consumer), `MIGRATION.md`, i 15 symlink rotti in `~/.cursor/agents` (bersaglio `/var/www/AgentFactory/` inesistente); wording di dismissione ritirato da AGENTS/README/docs/routing learn; docstring `seozoom_lib` allineata. I riferimenti nei registri storici (CHANGELOG, session-learnings) restano: sono record, non istruzioni. [sync:safe]
- Chiusura [sync:safe] 8 L1←a-agentzero 1.13.9: dopo il fix 516146c (decodifica `versenversion:` in 7 skill) `a-harness` era rimasta indietro — riallineata 1.11.2/1.13.9 in questo flusso. Regola già registrata in tool-pitfalls §Sessioni parallele («rieseguire il gate che legge i file bumpati») — qui rispettata in chiusura, non ri-appresa. [sync:review]
- `uiux` L1 1.2.0 assorbe 3 canoni chrome dalle L2 `wtp-ux-ui`/`b2b-explorer-ui-ux` (puntatori + override restanti): prima promozione L1 con trigger esplicito dell'utente su report `/sync <` (regola ≥2 progetti soddisfatta da due superfici dello stesso DS WTP). [sync:safe]

## 2026-11-18 — pipeline /learn ! + /sync + /version minor + /document → HAL (sessione)

### HAL

- Consolidamento: voce `tool-pitfalls.md` §Sessioni parallele su `pull --rebase --autostash` in worktree condiviso (ricetta reset+checkout-sullo-stash-altrui) + terza evidenza CJK → `learn` 1.6.27→1.7.0 (bump minor via `agent-version.sh bump minor`). [sync:safe]
- Chiuso il debito 2026-11-09 «Promozione L1 uiux delle parti generiche rinviata»: `a-design/uiux` 1.2.0 con i 3 canoni chrome (slot brand/meta, output nel menu File, copy da origine i18n) e L2 ridotte a puntatore+override; registrato in `docs/harness-CHANGELOG.md` §Changed. [sync:safe]
- Esclusi (anti-grasso): brace-expansion sh (candidato già in ToDo HAL, unica sessione), `versenversion:`/verde preso in prestito (già voce sorella in tool-pitfalls §Sessioni parallele).

### HAL (addenda unificazione copy WTP)

- NEED-N risolto per via 1-bis della regola (richiesta esplicita): unificazione `a-copywriter-wtp`→`wtp-brand-voice` con **inversione del verso dell'alias** (la tana vuota diventa fonte, il corpo diventa guscio) per non rompere i 12 symlink consumer; catena L2 dichiarata solo sul vero sorgente. Ricetta riutilizzabile ogni qualvolta il canone di naming vorrebbe il nome X ma i link vivi puntano Y. [sync:safe]
- Auto-evidenza CJK: il mio stesso writer ha generato `逆流` dentro il body (classe Frammenti CJK, rimedio sweep pre-commit). Il canone si autoverifica: lo sweep post-scrittura resta il gate di chiusura di ogni `/learn !`. [sync:safe]

---

## 2026-11-18 — fix pyright HT-010 runner + consolidazione /learn ! → HAL (sessione)

### HAL

- **Convenzione pyright per import dinamici in test (2° progetto → pattern cross-progetto consolidato):** `importlib.util.spec_from_file_location` restituisce `ModuleSpec | None`; il guard canonico è `assert _spec is not None and _spec.loader is not None` prima di `spec.loader.exec_module(mod)` (non `cast`). Analogo per l'argomento `spec=` di `ModuleType`: o `ModuleSpec` valido o non passarlo. In questo repo il pattern era già in `tests/compare_tokens.py`; la sessione brainbeez 2026-11-04 (#16) lo aveva applicato su `main.py`. Non serve documentarlo in a-harness: è pratica da codice esistente + questi appunti; se emergono altre due occasioni valutare riferimenti L1 dedicati.
- **Guard `__doc__` under strict:** `description=__doc__.splitlines()[0]` è `str | None` → `Optional` non ammesso; canone del repo: `(__doc__ or "")`, es. `compare_tokens.py:190`, `benchmark/scripts/gold_set_pred_runner.py:195`.
- **Acceptance gate statico:** dopo fix typing, rieseguire test di destinazione (`pytest tests/test_gold_set_pred_runner.py -q`, 13/13 PASS) + smoke `--help` dello script toccato; i diagnostics pyright vanno riletti post-edit, non fidarsi dello stato pre-rinfresco.
- **Punto ricorrenza pitfall tool (già documentato, nessuna nuova voce):** `read_file` con `start_line`/`end_line` respinto 4–5 volte anche passando interi (`invalid type: string, expected u32`) — coerente con §Parametri numerici respinti come stringhe in `learn/references/tool-pitfalls.md`; fallback canone terminal/lettura integrale, già in atto.
- **Nuovo pitfall consolidato (1ª occorrenza, registrato in `learn/references/tool-pitfalls.md`):** citare path come «evidenza documentata» senza verifica fresca — in sessione ho attestato `agents/a-harness/references/pyright-conventions.md` come fonte della convenzione importlib: file inesistente (verificato con `find`), l'attestazione era un'inferenza da output di comandi troncati.

## 2026-11-20 — Dismissione wrapper locali comandi L0 + /learn ! → HAL (sessione)

### HAL

- **Cosa:** la sede delle skill-comando L0 diventa unica (globale `~/.agents/skills/`): `link-workspace-skills.sh` non genera più i mirror `.agents/skills/<cmd>/` e li pota, `check-editor-links.sh` inverte l'invariante (assenza wrapper), `sync-agents.sh` non pretende più i symlink learn/sync. Chiusa anche la catena STALE preesistente con sync selettivo [sync:safe]: 8 figli L1 re-pinnati 1.13.11→1.14.0 (per a-design/a-knowledge solo pin — bump in transazione parallela), harness-hal 1.0.8 su a-harness 1.11.4, padre a-agentzero 1.14.0.
- **Evidenza:** 26 test verdi (moduli guard/l0/canonical/rerun + `test_link_workspace_skills` riscritto sul contratto prune — era CI-red per funzione dismessa; due RED preesistenti emersi: pin graph 1.0.4≠mirror 1.0.5, fixture COMMANDS 9/11); `make -C agents pre-commit` + `test-unit` OK; tool `skill` risolve `commit` dal globale (`<source>global</source>`); i CHANGELOG unici nei mirror (graph/cycle/version) trasferiti al canone `agents/a-agentzero/commands/CHANGELOG.md`.
- **Stato:** consolidato — bullet datato in `learn/references/tool-pitfalls.md` §Path dei comandi L0 (learn 1.7.2), canoni doc allineati (sync/SKILL.md 1.2.3, extended-rules, commands/README), comandi sync 1.0.1 / version 1.3.3 / learn 1.0.1 ripubblicati.
- **Ambito:** HAL. **Destinazione:** skill (learn deep) + `commands/CHANGELOG.md`.

---

## 2026-11-21 — HT-012: riversamento canoni de-racing nei target canonici (sessione `/graph -y`)

### HAL

- 2026-11-19/20 — de-racing completo hal_gateway↔consumer: guardia realpath su rigenerazione (1.13.10), L2 nei repo proprietari (1.13.11), contratto - catalogo fence `hal-contract.py` (1.13.12), comandi L0 globali `~/.agents/skills` + sync/learn promossi a comandi (67f365f), delega MCP `skills_list`/`skill_read` per L1/embedded (hal_mcp_tools 1.10.0). Appresi i canoni 1–5 di questa nota. - 2026-11-20 (step B) — fonte unica consumer: `agents/consumers.list` + loader `consumers_list.py`; hal-contract/prune/sync-consumer-stale de-hardcodati (21 consumer, includeva pickwaise e gDrive_ops invisibili alle tre liste); gate `make -C agents consumers-list` (`STRICT=1`); guardia canone aggiunta a hal-contract.py. Consolidati: §6 (AGENTS.md + `agents/docs/operativo.md`), nati §7-§9 (riversamento §7-§9 → tool-pitfalls vincolato a HT-012); residue applicativo → HT-014.
- **Dove:** `agents/a-agentzero/learn/references/tool-pitfalls.md` (§1 nuova sezione; estensioni §2/§3/§4/§5/§7/§8/§9), `agents/a-agentzero/learn/references/learn-guidelines.md` (regola 9), learn 1.8.0→1.8.1 (`SKILL.md` + `CHANGELOG.md`), `ToDo.md` (voce brace + `HT-012` chiuse con Esito; convenzione ID uniformata in L5), `product/work-graph.md` (rv 2026-11-21, nodi N35/N36).

## 2026-11-21 — /learn ! chiusura sessione comandi L0 (voto recuperato + anchor grep) → HAL (sessione)

### HAL

- **Cosa:** consolidati i residui non ancora canonici della sessione de-racing (chiusa con commit 37215df + push): nuovo bullet §grep «grep non ancorato = falso positivo» (1ª occorrenza: `grep -m1 version` legge `name: version`, canone `^version:` o guardia `check-version-changelog.sh`); estensione §Parametri numerici «auto_vote post-commit saltato: recupero in sessione» (rc=0, «registrato (correct)», stesso hash); bullet §Sessioni parallele «`--all` delegato = inclusione dichiarata» (allow-list esplicita + gate verdi + messaggio, la gara sullo shared tree si chiude). Bump learn 1.8.1→1.8.2 + voce changelog.
- **Esclusi (anti-grasso):** riverifica dei fatti con comando read-only (regola 9/§7 — già riversata da HT-012 in 1.8.1 oggi); drift HEAD e output replay (§Strumenti: risultati replay/stale — già copre il «37215df credeva HEAD, poi 01613f0/f07af07»; il ri-assetto del turno non ha fabbricato claim); canoni (a)(b)(c) della transazione wrapper-dismissione (già in 1.8.0); provenienza alias `laya-cmd` (già documentata in `publish-global-commands.sh`); ricorrenza `timeout_ms` 300000/600000 registrata senza regola nuova.
- **Evidenza:** auto_vote_commit rc=0 «registrato (correct)» (hash 83298bbf…, commit 37215df); `make -C agents pre-commit` OK, check-registry/check-lines OK, 26 test verdi (moduli l0/canonical/rerun/guard).
- **Ambito:** HAL. **Destinazione:** skill (learn deep, `tool-pitfalls.md`) + questo registro. Nessuna voce ToDo (niente actionable residuo).

## 2026-11-22 — /learn ! chiusura HT-014: contratto consumer applicato, push SSH, fix git-push-auth → HAL (sessione)

### HAL

- **Cosa:** HT-014 chiuso e deployato: `hal-contract.py --apply` sui 21 repo di `agents/consumers.list` (61 mount residui rimossi — pickwaise 41, liberating.it 18, gDrive_ops 2; fence a a-agentzero 1.13.15: refresh ×11, append ×2, create ×8; dry-run post-apply 0 mount + current ×21; `consumers-list STRICT=1` verde); commit nei 16 repo git con allow-list stretta (AGENTS.md + mount tracciati, zero WIP altrui assorbito) e **12/16 pushati via SSH** con verifica `ls-remote` (guardie: HEAD==sha-fence, ahead==1 — mai pubblicare commit altrui). Bugfix `git-push-auth.sh`: esecuzione diretta usciva 0 in silenzio senza spingere (falso successo) → guardia `BASH_SOURCE`, push effettiva con rc propagato, exit 2 su detached HEAD, 3 test di regressione (4af90d3). Consolidati in `tool-pitfalls.md`: §Push HTTPS estensione (no-op silenzioso + lezione «modulo sourcato = guardia di esecuzione»; fallback SSH BatchMode a URL esplicito; push a URL esplicito non aggiorna i tracking ref → verità = ls-remote), §Parametri numerici ricorrenza (read_file range 2× `expected u32`), §Replay/stale ricorrenza (collasso a singola riga su tutti i canali, sanificazione+probe negative → non filtro di contenuto; workaround: marker nuovi + chunk con esclusione della riga sopravvissuta). Aperto `HT-016` (push dei 4 consumer rimasti + remote gDrive_ops da correggere). learn 1.8.2→1.8.3.
- **Esclusi (anti-grasso):** ricetta blob surgery per registri misti (già in commit skill §Isolamento index p.6 — riusata 3× senza delta); guardie push su commit altrui (già in §Sessioni parallele); voti Laya feat/fix/docs (calibrazione nel loop `laya_outcome`, non regola da file); fonte unica consumers.list (già canone 1.13.14/1.13.15 + AGENTS.md); esito push consumer (già ESITO HT-014 nel CHANGELOG root, 702aeb6).
- **Evidenza:** HAL `174c5e0`→`4af90d3`→`702aeb6` (remoto verificato via MCP GitHub); 12 push `ls-remote`==HEAD locale; gDrive_ops `Repository not found` (remote `carlo/gDrive_ops` inesistente); brainbeez HEAD mosso (44069e7≠23b286c), InnerCircle ahead=7, liberating.it ahead=2 → skip corretti; probe `printf` negativa; test push-auth 6/6.
- **Dove:** `agents/a-agentzero/learn/references/tool-pitfalls.md` (§Push HTTPS, §Parametri numerici, §Replay/stale), `ToDo.md` (HT-016), learn 1.8.2→1.8.3 (`SKILL.md` + `CHANGELOG.md`).

## 2026-11-22 — /learn ! #2 consolidamento residui sessione HT-014 (calibrazione prefissi, fence ×21 stale, autostash writer canonico) → HAL (sessione)

### HAL

- **Cosa:** consolidati i 5 residui del `/learn ?` di sessione: (1) `docs/28_laya_model_card.md` §Limiti misurati — bullet calibrazione prefissi conventional-commit (1/5 correct su 5 voti `laya_outcome`; `feat` scelto 3/5 e corretto solo su transazione infra reale; regola operativa: su diff di soli registri escalation S2 = norma, quasi a priori `docs`); (2) `tool-pitfalls.md` §Sessioni parallele — estensione writer canonico: autostash-pop conflittato su `handoff-slice.json` → `restore --source=HEAD` (mai mergiare JSON altrui), variante WIP conservata nello stash per la sessione proprietaria; variante controllata per log append-only = stash single-file → ff → pop (auto-merge, evidenza ff 737d776→a11571c); (3) §Replay/stale canone item 4 — letture di contenuto ri-emesse con marker nuovi finché torna il conteggio righe (riga singola sopravvissuta = firma di replay; chunk con esclusione della riga ostile); (4) `HT-018` a registro — refresh fence ×21 post a-agentzero 1.16.0 (`a236779`/`a11571c` hanno ribumpato dopo l'apply HT-014 a 1.13.15: dry-run → 21 `fence refresh`) + commit/push consumer; (5) `HT-019` a registro — remediation credenziali push (`gh auth refresh` #human) + valutazione fallback SSH in `git-push-auth.sh` (tutta la sessione ha pushato via URL SSH esplicito con helper HTTPS scaduto). learn 1.8.3→1.8.4.
- **Esclusi (anti-grasso):** HT-016/HT-017 già a registro (HT-017 chiuso da `a11571c` durante la sessione); ricetta blob surgery (commit skill §Isolamento p.6 — riusata altre 2× senza delta: surgery #6 e la presente); sequenza ff/stash generica (già §Sessioni parallele, estesa solo la variante writer-canonico); voti Laya come dati grezzi (nel loop di calibrazione via `laya_outcome`, in docs/28 solo la sintesi misurata).
- **Evidenza:** 5 hash voto (09868699/91c419b0/ee11e6f2/130db61c/01c15afe); dry-run `hal-contract.py` → `grep -c "fence refresh"` = 21 su canone 1.16.0; ff 737d776→a11571c con stash single-file su agent-progress.md (auto-merge senza conflitti, stash droppato); replay canale ~8 chiamate in sessione con workaround marker/chunk sempre convergente.
- **Dove:** `docs/28_laya_model_card.md` (§Limiti misurati), `agents/a-agentzero/learn/references/tool-pitfalls.md` (§Sessioni parallele, §Replay/stale), `ToDo.md` (HT-018, HT-019 via blob surgery — WIP HT-015/HT-017 delle sessioni parallele resta unstaged), learn 1.8.3→1.8.4 (`SKILL.md` + `CHANGELOG.md`).

## 2026-11-20 — /learn ! catena side-car Auto Ontology (HT-013 · AO-1/1.1/2) → HAL

### HAL

- **Cosa:** consolidati 6 apprendimenti della catena `auto-ontology-mcp`: (1) `todo_flush` appiattisce le voci chiuse multi-bullet sul solo titolo → Esito in riga (formato HT-010); (2) una guardia non deve asserire sul backlog volatile (assert 4 di `check-ontology-bc-boundary.sh` tornato RED dopo il flush → inasprito su sede slice); (3) lo smoke di boot MCP va fatto con comando **e** env esatti della entry (senza env: 35 tool di default; con: 13 `answer` — match baseline KPI-1); (4) `router.py choice --json` non emette `request_hash` → voti di calibrazione esprimibili solo via tool MCP (2ª occorrenza, famiglia `auto_vote_routing` learn 1.6.19); (5) deviazione di path per sudo non interattivo: registrarla con procedura di ripristino (→ pin file), non subirla; (6) pin di runtime side-car (clone fuori bundle, `references/*-source.md` con blocco PIN) ≠ corpus vendor da distillare (`agents/vendor/`) — da precisare in `l1-from-proto.md`. Escluso (anti-grasso): la race del batch parallelo — già §Tool call paralleli in tool-pitfalls; conferma, non voce nuova.
- **Evidenza:** CHANGELOG riga 108 spogliata dei 4 sub-bullet dal flush (Esito re-inlineato a mano); guardia RED post-flush → GREEN con assert 5 su slice; doppio handshake stdio 35 vs 13 tool (righe `ao-2-boot-smoke`/`ao-2-env-verify` di agent-progress); `routing` S1 → ABSTAIN su tutte e 6 le voci (gate k=4: classificazione a System 2 — esito onesto, non sostituito).
- **Stato:** registro interino in `docs/apprendimenti-auto-ontology-2026-11-20.md`; riversamento nei target canonici (tool-pitfalls §nuova «Registri condivisi», estensione del bullet `auto_vote_routing` di learn 1.6.19 per la 4, l1-from-proto per la 6) **rinviato a `HT-015`** — i target canonici sono sporchi di WIP parallelo (stessa causa di HT-012) e il gate «≥2 sessioni» di tool-pitfalls è soddisfatto solo per la famiglia (4). Nessun bump learn deep (non toccato in questo giro).
- **Ambito:** HAL. **Destinazione:** docs (fatto) + `./ToDo.md` `HT-015` (fatto) + skill learn deep (via HT-015).

## 2026-11-22 — /learn ! sessione Toth v0 / HT-017 → HAL

### HAL

- **Cosa:** consolidati 4 apprendimenti: (1) §«Manutenzione» in `toth-routing-rules.md` — artefatto derivato committato va rigenerato nella STESSA transazione che tocca liste/versioni (marcescenza osservata in ore: `737d776`), invarianti cross-file come test che legge il gemello (`test_override_tied_to_publisher`), e un drift segnalato può essere difetto della guardia (laya = falso negativo su path); (2) laya 2.0.1 ❌: scelte marcate `#human` vincono su `system1_direct` a qualsiasi margine, voto `/outcome` sempre; (3-4) tool-pitfalls: `cd` del terminale rifiuta il worktree fuori root (regime heredoc) + flag sconosciuto handoff-write consumato come KIND (file fantasma). Esclusi anti-grasso: «parametri numerici» e `<(...)`/sh già in skill, zero informazione nuova.
- **Evidenza:** `a236779`→`737d776` (staleness riga 151)→`a11571c` (drift=[], binding); `laya_outcome` updated=1 su `732433c1` (A@0.868 direct → umano C); `read_file` range respinto 3× e `timeout_ms` 1× (classi note); `cd /var/www/.wt/... not in any root directory` in 2 slice; `handoff---help.json` fantasma creato e rimosso.
- **Stato:** consolidato diretto — i target (tool-pitfalls, session-learnings) erano staged nel commit della sessione gemella a inizio /learn; il differimento (HT-020 + registro docs) è stato revocato quando `5644b40` li ha liberati. Apprendimenti già scritti prima di quel via: toth-rules §Manutenzione (a-agentzero 1.16.1) e laya 2.0.1. Residuo aperto: `HT-021` (--check → gate pre-commit).
- **Ambito:** HAL. **Destinazione:** skill (`toth-routing-rules` 1.16.1, `laya` 2.0.1, `learn` 1.8.5) + `./ToDo.md` (`HT-021`).

## 2026-11-22 — /sync [sync:safe] 8 catene L1 + voci L2 nei consumer → HAL

### HAL

- **Cosa:** (1) **Race sul work-tree, non sull'index:** `agent-commit.sh` garantisce `staged ⊆ allow-list` e `committed ⊆ allow-list`, ma legge il **work-tree** del path consentito — se un'altra sessione modifica quello stesso file tra il censimento e il commit, le sue righe entrano nel mio commit. Mitigazione operativa: ricontrollare `git status --porcelain -- <file>` **immediatamente prima** del commit, non all'inizio della ricognizione; con più sessioni attive sullo stesso file, passare a `agent-worktree.sh`. (2) **Classificazione `[sync:safe]` dai file, non dalla prosa:** il verdetto safe/review si fonda su `git diff --name-only <commit-che-porta-L0-alla-versione-pinnata>..HEAD -- <bundle>/commands <bundle>/competencies` vuoto + natura del delta, non sui tag CHANGELOG (che nel range 1.15.0–1.17.1 mancavano). (3) **Un bump L1 non tocca i fence consumer:** il marker del fence porta la versione di `a-agentzero` e il catalogo embedda le description, non le versioni → 21 fence `current`, 0 refresh. (4) **Artefatto derivato nella stessa transazione:** ogni bump di versione L1 va con la rigenerazione di `references/toth-index.json`, altrimenti `check-toth-index` va in DRIFT (regola §Manutenzione di `toth-routing-rules.md`).
- **Evidenza:** `hal_mcp_docs` `5d04050` — audit post-commit corretto (`1 file, ToDo.md ∈ allow-list`) ma il diff contiene 3 righe estranee (voce «Benchmark con PDF reali» girata `[ ]`→`[x]` + nota «Chiuso (2026-11-22, sera)»): al censimento `MK84` quel repo era `dirty_tot=0`, la sessione parallela ha scritto dopo. Contenuto benigno e già pushato → nessun revert (riscrivere storia condivisa è peggio); i loro `docs/benchmark-m1.md` e `docs/product/agent-progress.md` restano nel loro worktree. Sync: `3ce3c3a` (19 file, 9 skill: 8 L1 → `extends-version 1.17.1` + patch, `harness-hal` 1.1.1 → a-harness 1.11.5); `version-chains` da FAIL(STALE×8) a OK; `pre-commit` + `test-unit` verdi; `hal-contract.py` dry-run 21 `fence current`/0 refresh. Voci L2 in 7 repo (6 pushati: `1152495`, `5d04050`, `d8f481f`, `ebadece`, `7a56d5d`, `98492ae`; pickwaise non-git) con audit `committed ⊆ {ToDo.md}` e righe estranee = 0 ovunque tranne il caso (1).
- **Stato:** nuovo per (1) — il limite era già dichiarato in `commands/commit.md` §Isolamento index («l'isolamento protegge l'index, non il work-tree»), mancava la mitigazione pre-commit: promossa a `HT-025(b)`. Duplicati non riscritti: il quirk degli argomenti numerici serializzati come stringa (`read_file` con `start_line`/`end_line` → `invalid type: string "20", expected u32`) è già in `a-agentzero/learn/references/tool-pitfalls.md` con 5 sessioni di evidenza e in questo stesso file (voce 1 del 2026-10-21) → `escludi`, nessun target toccato; voto di calibrazione registrato su `laya_routing` (`9695b961…`, System 1 `escludi` @0.462 → confermato System 2, `updated=1`).
- **Ambito:** HAL. **Destinazione:** `./ToDo.md` (`HT-024` 12 L2 in 4 consumer con ToDo occupato; `HT-025` batch col prossimo bump L0: tag `[sync:*]`, mitigazione race in `commands/commit.md`, `L2_HARNESS` morto in `agents/Makefile:38`). Nessun bump di `a-agentzero` in questa sessione: avrebbe riaperto la cascata dei 21 fence appena chiusa da `HT-018`.

## 2026-11-23 — /learn ! confronto modelli su qwencloud.com (listino, snapshot, letture fuori root) → HAL

### HAL

- **Cosa:** (1) **Ricetta listino Qwen Cloud (verificata):** il marketplace `/models?region=X` mostra solo le card descrittive, senza prezzi (404 su `/pricing` e `/docs/pricing`); il listino pay-as-you-go vive in `/pricing/api?region=X` (USD / 1M token, per regione; «selected models only», il resto nelle model card `/models/<slug>?region=X`, che portano anche «Rate Limits & Context»: TPM/RPM/context/max input-output) e `/pricing/token-plan` per l'abbonato. Pagine low-code React: `fetch` porta la prosa statica, le tabelle richiedono rendering (`playwright_navigate` `extract=text|html` + `save_text_path`). I terzi (DeepSeek) hanno listino peak/off-peak UTC+8. (2) **Snapshot prezzi 2026-11-23, ap-southeast-1:** baseline `qwen3.8-flash` $0.15 in / $0.47 out / cache $0.016; `qwen3.7-flash` a scaglioni $0.03/$0.13 (≤32k) → −80%/−72%, $0.10/$0.40 (≤256k) → −33%/−15%, $0.20/$0.80 (≤1M) → **+33%/+70%**, quindi il pareggio di mercato sta intorno ai 256k di input; `deepseek-v4.1-flash` $0.15/$0.60 off-peak e $0.30/$1.20 peak, ma cache implicita $0.003 ≈ 1/5 di 3.8-flash → favorevole solo su workload input-heavy con prefissi riuscite in fascia off-peak; `qwen3.8-omni-flash` a parità di prezzo; tutte le altre text più care (qwen4-max $1.5/$4.5, qwen3.8-max e 3.7-plus scontato $0.32/$1.28, glm-5.3 $1.4/$4.4, kimi-k3 $3/$15). Dati vendor datati, non benchmark: da rimisurare, ricetta al punto 1. (3) **Pitfall tool (1ª occorrenza):** `read_file` rifiuta i path fuori dai root del progetto — il dump `/tmp/qwencloud_pricing_api.txt` di `playwright_navigate` risponde «Path … is not in the project» → leggerlo con `terminal cat/grep`; e l'excerpt in risposta mostra «… N righe omesse …» anche con `content_truncated:false` (l'evidenza intera è solo nel file). Candidato `tool-pitfalls.md` (famiglia path, §list_directory/§grep) alla 2ª occorrenza — non scritto ora: gate ≥2 sessioni + regola 5 (L1 solo su richiesta esplicita).
- **Esclusi (anti-grasso):** nessun nuovo file in `docs/` (la ricetta è ri-ottenibile con un grep degli `href` sulla pagina renderizzata — gap non reale); nessuna voce `ToDo.md` (il confronto era la richiesta, chiusa in sessione; nessun residuo confermato); snapshot prezzi non promosso a regola (listini variabili).
- **Evidenza:** numeri verbatim dal dump `/tmp/qwencloud_pricing_api.txt` (cat in sessione) + tab Pricing delle card `qwen3.7-flash`/`deepseek-v4.1-flash`; URL reali estratti via `grep -oE 'href="[^"]*pricing[^"]*"` sull'HTML renderizzato. Routing S1 (`laya_routing`) sulle 3 voci → tutte `escalate_system2` (margini 0.10-0.21); blind vote `laya_outcome`: A atteso `docs` vs scelto `skill`, B atteso `escludi` vs scelto `docs`, C atteso `skill` vs scelto `docs` → **3/3 incorrect**: il vocabolario destinazione (skill|ToDo|docs|escludi) è confuso per Laya su voci ibride vendor/howto/pitfall — misurato, non corretto a mano. A atterra comunque solo nel changelog (vedi Esclusi).
- **Dove:** `product/session-learnings.md` (questa voce). Nessun file skill toccato → nessun bump learn (1.8.6 invariato), nessun delta nel CHANGELOG root (nessun codice).
- **Ambito:** HAL (conoscenza vendor + registro pitfall).

## 2026-12-10 — /learn ! ecosistema MCP a punto unico → HAL (sessione)

1. **Telemetria, non perdita** — primo smoke `mcp_report` con `by_purpose` vuoto su righe senza `purpose`: gate sbagliato (droppava la riga). Fix: `purpose` obbligatorio per il chiamante (messaggio d'errore che prescrive `--purpose`), ma la riga si scrive sempre con `purpose: "n/d"` e `warning: purpose_missing`. Principio: un record difettoso va marcato, non scartato — un log che perde eventi quando fallisce il suo stesso gate di qualità è autolesionista.
2. **Dipendenza d'immagine rotta silente** — `deploy/Dockerfile.gateway` copiava solo `mcp_hal_gateway.py`; il nuovo `import mcp_registry` avrebbe fatto crashare il container Railway al boot (mai successo nei test locali, che importano dal repo). Ricetta: quando un modulo del canone guadagna un fratello importato, controllare ogni Dockerfile che lo COPYa (pattern già in harness-hal 1.1.2 per `tool_contract.py`); `docs/` aggiunto allaCOPY perché `mcp_catalog` legge il registro da lì.

## 2026-12-10 — /learn ! kentbeck: «Contabilità ≠ gate» promossa a policy L1 → HAL

- **Cosa:** (1) consolidata in `a-harness` 1.11.10 la policy L1 **«Contabilità ≠ gate»** — ogni report/aggregazione nasce con verdetto dichiarato (`--gate`) o documenta perché non può esserlo; il pattern ha soddisfatto il gate ≥2: `/impersonate kentbeck` 2026-11-08 su `token_budget report` (chiuso con `report --gate`, a-agentzero 1.18.0) e recidiva 2026-12-10 su `mcp_report` del gateway (aperta come HT-029). Cascade: `harness-hal` re-pinnata 1.1.6 [sync:pin-only]; le L2 consumer di a-harness restano su pin vecchi — STALE atteso, si chiude con /sync nei rispettivi repo (casella HT-024). (2) Aperta **HT-030**: `agent-todo.py flush` non deduplica — osservata riga `T-F4A10` doppia in `[Unreleased]` dopo il flush delle 03:4x (grep count 2 → rimossa a mano). (3) **Pitfall tool (1ª occorrenza, qui non promosso):** `python3 -m pytest` nudo dalla root raccoglie `scripts/test_laya.py` (script live con `sys.exit` in collection) → INTERNALERROR «no tests collected»: sembra un green ma è vuoto. Workaround: target esplicito `tests/` o `make test-unit`. Candidato tool-pitfalls §collezionamento alla 2ª occorrenza. (4) **Variante di classe nota** — `edit_file` con `old_text` = blocco intero (titolo + sottovoci) e `new_text` = solo il titolo inghiotte le sottovoci senza errore: sorella dell«Àncora caposaldo consumata» (#22, 2026-11-07), qui con vettore invertito (blocco→titolo). Colta e ri-pristinata da HEAD nella stessa sessione; conferma la classe, nessuna regola nuova.
- **Esclusi (anti-grasso):** recidive T-D314A (`timeout_ms` stringa, 3× in sessione — canone già formalizzato 2026-12-01); rewrite concorrente di file di canone tra lettura e scrittura (già §File condivisi tool-pitfalls); flusso impersonate→voce ToDo (già nel canone a-harness/commands).
- **Evidenza:** `grep -c 'report --gate' agents/a-agentzero/scripts/token_budget.py` = 2 (canon del pattern); HT-029 in `ToDo.md` P2; a-harness/harness-hal CHANGELOG aggiornati; `toth-index.json` rigenerato dopo il bump (drift 0); sweep CJK/mojibake pulito sui file toccati.
- **Ambito:** HAL. **Destinazione:** skill L1 (`a-harness` 1.11.10) + `harness-hal` 1.1.6 [sync:pin-only] + `ToDo.md` (HT-030) + questo registro.

## 2026-12-10 — /learn ! sessione status-all + triage stash verbatim → HAL

- **Cosa:** (1) riversamento VERBATIM delle 3 lezioni stash in `tool-pitfalls.md` (sesta evidenza, Transitori prefisso directory, Verde preso in prestito) — il primo tentativo (928181f) era una parafrasi con dettagli inventati nata da letture troncate a 160 char: la riga di un canone si copia integrale o non si scrive; (2) 4 nuovi bullet tool-pitfalls (§grep pattern con `-` iniziale → falso negativo; §Processi `test_run` summary vuoto → ponte su file; §Strumenti `git diff` vuoto via subprocess ≠ assenza → asserire rc e byte; §Chiusura turno: `edit_file` «No edits were made» che però sovrascrive con snapshot stale → oracle `git diff --stat HEAD -- <file>`, ripristino via checkout); (3) HT-035 consegnato: `make status-all` (sporchi/ahead/AGENTS.md per repo, exit 1 su fence non committato) — il disordine di fine sessione ora è un numero.
- **Esclusi (anti-grasso):** recidive T-D314A (`timeout_ms` stringa, «missing field `cd`» a ciclo su tutto il terminale per metà turno — canone 2026-12-01, qui solo l'ennesima conferma); drop duplicate in parallelo (ricorrenza §Tool call paralleli, non regola nuova); il gate fence di status-all è feature documentata, non apprendimento.
- **Evidenza:** suite 513 OK via test_run con summary vuoto; loop «missing field cd» 4+ terminalini falliti → ponte file; confronto stash: git-diff vuoto vs set-logic 4 righe (2026-12-10, stessa sessione, due canali che si contraddicono — ha ragione quello con rc asserito); `edit_file` no-op che perse 3 bullet verbatim da TP già committato (ripristino `git checkout HEAD --`, riapplicazione python bridge, verifica +5/−0).
- **Ambito:** HAL. **Destinazione:** `learn` 1.9.1→1.10.0 (minor: 4 bullet pattern nuovi + riversamento verbatim; bump `/version minor`) e questo registro.

## 2026-12-11 — /learn ! flush +graph: `todo_flush` MCP vs script diretto, recidiva dedup output → HAL

- **Cosa:** (1) il tool MCP `todo_flush` (repo `/var/www/hal_gateway`) risponde `todo_missing: true` anche se `ToDo.md` esiste in root; eseguito dalla root del repo con `python3 agents/a-agentzero/scripts/agent-todo.py flush` risponde correttamente («Nessun elemento da flushare», rc 0 — nessun `[x]` aperto). (2) Recidiva grave del pattern «display collapses/echo stale on multi-line reads»: in una sessione intera i ritorni tool hanno mostrato righe singole ripetute, portando a claims non veritiere (un flush da 4 voci, 4 blocchi Done con ID inesistenti HT-042/045/046/050) poi smontate solo con verifiche contatore (`grep -c`, diff file-vs-file).
- **Perché utile:** il flush `/todo` da MCP non è affidabile come fonte di verità sull'esito — usare l'exit code asserito dello script diretto; ogni claim di verifica in-sessione va ri-letto da file/contatore, non dall'eco del tool.
- **Evidenza:** `{"status":"PASS","todo_missing":true}` dal tool vs `rc=0` diretto; `grep -c '^HT-042'` = 0 su HEAD e worktree; `diff <(ids ToDo) <(ids work-graph rv)` vuoto (17 = 17).
- **Ambito:** HAL. **Destinazione:** registro di sessione; candidata in `a-agentzero/learn/references/tool-pitfalls.md` alla prossima promozione (variante: «MCP tool dice assente ciò che lo script diretto trova»).

## 2026-12-13 — /learn ! selettore Zed Qwen4 + calcolo crediti token plan (HAL) → HAL

- **Cosa:** (1) Il flusso canonico del selettore Zed (`models/*.json` + `scripts/update_models.py`) vive in **hal_system2**, non nel repo: `gateway_config.zed.enabled` è il gate dell'entry; capacità/`max_tokens` si leggono dal `gateway_config` del **catalogo** — flag assente ⇒ entry generata `tools:false` (misurato 2026-12-12, rigenerato dopo fix); `providers.yaml` è montato ro nel container e caricato all'avvio ⇒ edit ids richiede `docker restart hal_system2-orchestrator` (~2s health); modello esposto con lane non armata = pulsante morto: `404 provider_not_armed` che Zed rende come «System2's API returned an unexpected error». (2) I crediti del Token Plan non hanno tariffe pubblicate (docs: «subject to Model usage in the console»); regola derivata e verificata: **1 credito ≈ $0,0025 di valore PAYG** (rapporti input:output 6,02 vs 6,0 e cache nell'esempio ufficiale qwen3.6-plus), misura empirica dai due screenshot console (inbox/tmp-billing, reset 25-nov): 9.520 crediti / ~700M token ≈ **13,6 cr/1M** blended → flash su token plan ≈ 1/28 di qwen4 PAYG a parità di workload. (3) Promossa la famiglia «path fuori radice» (promessa il 2026-11-23, 2ª occorrenza): `read_file` rifiuta PNG esterni → copia in `inbox/` e lettura nativa; `terminal` rifiuta `cd` su hal_system2 → path assoluti; edit esterni → `python3 - <<'EOF'` con **`assert raw.count(anchor)==1`** pre-sostituzione (2 anchor su 3 non matchavano per stili inline vs multiline: la ricognizione `grep -n`+`cat -A` è parte del protocollo).
- **Perché utile:** senza questi fatti ogni sessione che tocca il selettore re-inventa il flusso (e pubblica pulsanti morti in Zed); il metodo crediti rende il confronto costi/token riproducibile senza attendere le tariffe vendor; i due bump cristallizzano il gate «probe prima del flag».
- **Evidenza:** chat reale `qwen4-35b-a3b` via lane: 200, 1,7s, finish=tool_calls; token plan: `model_not_found` su 5 id (probe non deduzioni); check_models.py exit 0 dopo lo switch; screenshot console 18/30-nov con Remaining% e grafico token.
- **Voto routing (Laya System 1):** 4 item via `laya_noul` (etichette corte skill/ToDo/docs/escludi, lezione 2026-11-23): item 1 **skill** ✓, item 2 **docs** ✓, item 3 docs (S2: skill — `tool-pitfalls.md`) ✗, item 4 ToDo escludi (S2: ToDo) ✗ — 2/4, +1 `escalate_system2` su `laya_routing` k=4 (famiglia mcp_routing confermata). Outcome registrati con `laya_outcome` (4 hash).
- **Ambito:** HAL (gateway — flusso selettore; vendor Qwen; pitfall tool).
- **Destinazione:** `harness-hal` 1.1.9→**1.1.10** (§Regola 6, delta completo + `extends-version` invariato); `learn` 1.11.1→**1.11.2** (`tool-pitfalls.md` §Path dei comandi L0, estensione 2026-12-13); **docs** nuovo `docs/apprendimenti-token-plan-qwen-2026-12-13.md` (metodo + snapshot datati 2026-12-12/13); **ToDo**: HT-063 (switch token plan quando arriva, P1), HT-064 (bug perdita commenti in update_models.py, P2), HT-065 (armare lane vllm, P2 #human).
- **Esclusi (effimeri):** snapshot listino qwen4/flash e lettura ±10% del grafico (dati datati nella doc, non regole); `llms.txt` via fetch → invalid-utf-8 → `curl --compressed` (1ª occorrenza, candidata); risposte SSE della lane da non parsare come JSON singolo (1ª occorrenza); file `.playwright-mcp/page-*.yml` effimeri tra sessioni — estrarre subito con `browser_find` mirato (1ª occorrenza; variante del filone HT-057).

## 2026-12-13 — /learn ! slice ht-066 (cintura toth) → HAL

### HAL

- **Cosa:** consolidata la lezione di placement delle guardie di artefatto derivato: un gate solo sulla catena make (land) non protegge i commit diretti — `check-toth-index` esisteva e l'indice marciva; la guardia va su ogni percorso di scrittura (`agent-commit.sh`) e si dichiara viva solo con abort testato live. Tre classi verificate GIÀ in skill (blob surgery §Taglio di release, `$?`-after-pipe §push REJECTED, verde-ereditato §Test e gate): nessuna riga nuova.
- **Evidenza:** `8bae441` cintura + test live (bump 1.21.1 finto → CINTURA TOTH, HEAD fermo); drift reale SKILL 1.20.1/json 1.20.0 osservato mentre il chain era verde. Nota di metodo: durante questo /learn il canale tool ha restituito blocchi di risultati REPLAY (transazione-sorella fantasma 1.22.x, §inesistenti, card mai create) — disinnescati solo con probe fresco `ls-remote` + `git show HEAD:`; la §replay/stale del canale è viva e va ri-applicata a ogni claim.
- **Stato:** consolidato diretto: tool-pitfalls (learn 1.11.2→1.11.3), CHANGELOG learn, questa voce, json rigenerato nella stessa transazione (cintura live che dogfooda sé stessa).
- **Ambito:** HAL. **Destinazione:** skill `learn` §Registri + questa voce.

## 2026-12-13 — /learn ! ciclo 3 (sync + ghost-cycle) → HAL

### HAL

- **Cosa:** consolidato il caso-fantasma nel bullet §replay «Chiusura di turno» (la classe era già in canone: l'estensione aggiunge che commit, push, ls-remote e fsck possono essere fabbricati INSIEME, quindi la verifica va emessa in chiamata successiva e isolata, marker anti-replay incluso); e nuova bullet §Path comandi L0 su `/sync <`: dal canonico l2-analyzer conta i 9 mount symlinkati come «L2 trovate» (glob + pattern hardcoded: l2-analyzer.py:66) — esito corretto, conteggio fuorviante, comando utile nei consumer.
- **Evidenza:** assert anti-duplicazione ha bloccato il mio stesso tentativo di bullet nuovo (la classe esisteva già a riga 243): dedup onesto, non memoria; `git cat-file -t a53e0f6` → inesistente contro il «commit» del ciclo precedente; `ls -la .agents/skills/` → symlink verso `agents/`; sync_deploy reale PASS (0 stale, catene @1.22.0).
- **Stato:** consolidato (learn 1.11.3→1.11.4, CHANGELOG, json rigenerato).
- **Ambito:** HAL. **Destinazione:** skill `learn` (§replay, §Path comandi L0) + questa voce.

## [2026-12-14] sessione-graph-learn-refresh-2 — /learn !

### HAL

- **Cosa:** (1) lezione «index git disallineato»: grep negativo su HEAD ≠ transazione persa — riseminare read-tree prima di concludere (promossa in tool-pitfalls §replay/stale, variante nova); (2) le lezioni di canale di questa catena (replay/stale, ghost-file, asserzioni post-compattazione, multibyte/mojibake, sh process substitution, parametri numerici stringificati) risultano TUTTE già recepite in 1.11.5-1.11.7 — consolidamento senza nuovo gap, check di copertura prima di aggiungere bullet.
- **Ambito:** trasversale (stato git su repo condiviso + processo /learn ! di dedup).
- **Destinazione:** tool-pitfalls (1); registro (2, anti-duplicazione).
- **Stato:** promossa 1.11.8.

## [2026-12-29] sessione-ht090-mcp-retry

### HAL

- **Cosa:** chiuso lo slice HT-090 (retry/backoff di `mcp_registry.call`, `#designpattern` 19) test-first nel worktree `slice/mcp-retry`: 10 RED con ragione giusta (`unexpected keyword argument 'retry'`, chiave `retries` assente nella telemetria), passaggio Driver su `mcp_registry.py`, suite completa verde (607 test, skipped=1, exit 0). Due fatti nuovi: dopo `agent-worktree.sh new` gli anchor dei patch vanno riletti dal worktree — nel main checkout sporco l'anchor letto lì era stale e l'assert è fallito a riga 10 (nessuna scrittura parziale grazie alla pre-validazione dei count); e `skill_read` sul comando L0 `slice` risponde «skill sconosciuta», mentre il tool `skill` risolve la globale.
- **Ambito:** hal_gateway canone (`mcp_registry.py`, `tests/test_mcp_registry.py`); lato test: `mock.patch.dict(os.environ, {VAR: None})` non rimuove una variabile assente — KeyError al ripristino, usare `os.environ.pop` + `addCleanup`.
- **Destinazione:** tool-pitfalls (2 — §Sessioni parallele, §Path dei comandi L0); registro (1).
- **Stato:** promossa learn 1.11.13. Segnalato drift (non risolto qui): `learn/SKILL.md` §Registri impone `product/session-learnings.md`, ma lo script a riga 78 usa `--log agents/session-learnings.md` e le registrazioni 1.11.9–1.11.12 del CHANGELOG stanno lì — i due file divergono. Da comporre in slice dedicato.

## [2026-12-29] sessione-sync-figli-harness-hal

### HAL

- **Cosa:** consolidate le tre lezioni della transazione di re-pin [sync:safe] degli 8 L1 su `a-agentzero` 1.24.0 (e chiusure): (1) `agent-commit.sh -m` accetta solo il PATH del file messaggio — la stringa inline produce «file messaggio inesistente», nessun commit, uscita morbida: in catena con push a valle il risultato sembra un successo («Everything up-to-date»); regole: messaggio sempre via file con path assoluto e verifica HEAD prima della push; (2) `--ff-only` non è un'opzione di `git push` (vive in pull/merge): «opzione sconosciuta» + usage troncati nel tail che mascherano il fallimento — la verità è `status -sb` dopo la catena, e la cintura del canone è il confronto ls-remote; (3) il pin di un figlio è artefatto derivato dal bump del padre: il patch-bump di `a-harness` 1.12.4→1.12.5 ha reso STALE la project-skill `harness-hal` (pinnata 1.12.4), preso solo da `make -C agents version-chains` (il root Makefile non ha quella regola; la cintura pre-commit del root da sola non basta). Risolto nello stesso commit: re-pin 1.12.5 + bump 1.1.13 + changelog + rigenerazione toth. (4) Aftermath di land parallelo: il land del worktree ha pushato `fee36be` mentre il master locale aveva commit non pushati → divergenza 1/1; recupero lineare con `git rebase origin/master` (mai merge di riconciliazione su catene master) e push successivo.
- **Ambito:** canone `hal_gateway` (`tool-pitfalls.md`, `harness-hal` 1.1.13, catene L1, stato master ffdf71a→d9314ea pushato); allucinazione auto-inflitta esclusa dal consolidamento: gli path `agents/a-agentzero/scripts/` vs `agents/scripts/` (AGENTS.md) e il target inesistente `test-contract` sono fatti già nel canone, non nuove lezioni.
- **Destinazione:** tool-pitfalls (3 — variante §Sessioni parallele msg-file, nuovo bullet §Push HTTPS `--ff-only`, nuovo bullet §Registri condivisi cascata pin); registro (2).
- **Stato:** promossa learn 1.11.14.

## [2026-12-29] sessione-todo-regen-clean-flush — /learn !

### HAL

- **Cosa**: `/todo regen+clean+flush` con sessioni parallele sullo stesso file: rigenerazione/pulizia di ToDo.md a più mani. Due lezioni: (1) un `sha256sum` multi-path può riportare una riga replay per un file inesistente — `/var/www/hal_laya/ToDo.md` non esiste, eppure l'uscita mostrava lo stesso hash del ToDo radice («mirror cross-repo» era una lettura falsa); (2) due `git checkout HEAD -- ToDo.md` per annullare i miei edit hanno azzerato due volte contenuti altrui in gara (HT-073/088, poi HT-097/098 appena aggiunti dalla sorella) — 2ª occorrenza del caso rv1213.
- **Ambito**: repository: hal_gateway.
- **Destinazione**: tool-pitfalls — nuovo bullet in §Strumenti (`[tool: bash]` — hash per path inesistente = replay, mai claim) ed estensione del bullet §Sessioni parallele (`[repo: hal_gateway]` — 2ª occorrenza checkout distruttivo; regola: ripristina solo la tua fetta se il diff vs HEAD contiene ID non tuoi).
- **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.15.

## [2027-01-01] sessione-copertine-raster-lane — /learn !

### HAL

- **Cosa**: consolidate le lezioni media-lane della transazione copertine raster (carlogandolfo): (1) rifiutata la «simulazione di non automazione» — il segnale del gate (tools/tracce) non si fabbrica, la manopola umana è l'allow-list `SYSTEM2_LANE_USE_CASES`; (2) modello inesistente upstream — qwen-image-3.5 assente da ogni lane sondato live, abilitazione impossibile alla radice; (3) il gate confronta il token `model`, le use case sono chiavate per id: allow-list dangling passa il gate e muore al routing (rv78: id `image-gen` → `qwen-image-3.0-pro`); (4) MCP `system2_chat` perde l'URL nativo lane (OSS firmata, non b64) → media via HTTP diretto :8910, body a blocchi; (5) porta da registro (8910, non la 9093 a memoria); (6) taglio silenzioso `mcp_registry` a 30s sulle chiamate lunghe. Canonizzato in docs/mcp-http.md §15.
- **Ambito**: repository: hal_gateway (`docs/mcp-http.md` §15; registry 6 voci).
- **Destinazione**: docs §15; registry (6 voci: 4 P1, 2 P2). Nessuna SKILL toccata → nessun bump.
- **Stato**: consolidata qui; osservazioni rigenerate con learn_consolidate.

### Progetto

- **Cosa**: chiusa anche la parte consumer: hal_system2 rv78 (`61fc3b3`, use case `lane-image-gen.yaml`) già committato e pushato da sessione parallela; carlogandolfo_it `ac0b115` (pushato, deploy Railway `success`): `gen_article_panels.py` default `image-gen`, HTTP diretto, parser doppio (URL OSS + `data:`), retry 3x, fallback `PANEL_MODEL=harness-image`; 17 pannelli 860×1179 generati e agganciati a `og.image`/`art.image`. Il repo non ha ToDo/.agents/docs: lo script (docstring + commenti) è il canone, nessun file creato (anti-rigonfiamento).
- **Ambito**: repository: hal_system2, carlogandolfo_it.
- **Destinazione**: solo changelog (nessun target di progetto nel consumer).
- **Stato**: consolidata qui; follow-up compressione PNG (~1.3 MB cad.) proposto ma non confermato → non in ToDo.

## [2027-01-01] sessione-ht091-s1-policy — /learn !

### HAL

- **Cosa**: un `edit_file` riporta successo ma il diff porta 25 righe di riformattazione del formatter dell'editor in zone non toccate; rimedio checkout+script con assert àncora (diff finale +96/−0). Seconda: `${PIPESTATUS[0]}` non esiste in sh (exit finto). Terza: frammento CJK nel file-messaggio di commit generato — colto dallo sweep di chiusura prima della proposta. Quarta: claim ereditato da un riepilogo compattato con citazioni fabbricate («2 test che chiedono l'apertura di HT-091» con path:line e hash di commit inesistenti: grep storico vuoto, cat-file fallito) — la classe si aggrava: dal compattato ri-derivare ogni coordinata concreta.
- **Ambito**: repository: hal_gateway.
- **Destinazione**: tool-pitfalls — nuovi bullet §Batch edit_file, variante §sh/dash (PIPESTATUS), ricorrenza §Frammenti CJK, estensione §Asserzioni ereditate (3ª occorrenza, citazioni fabbricate dal compattato).
- **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.17.

### Progetto

- **Cosa**: `mcp-gate` rosso su run verde: il gate aggrega `events/mcp-calls.jsonl` condiviso (135 non-ok dal 2026-12-10, 1 della sessione) — il rosso era storia, non regressione; la riga mancava dalla tabella mirror CI. Tecnica: prima di backfill su JSON generato, check che `json.dumps(indent=2)` riproduca il file byte-a-byte (diff −0 garantito). Corsa: /learn di sorella (copertine-raster-lane) sugli stessi registri durante il ciclo — append-only, mai checkout, àncore rilette subito prima di scrivere.
- **Ambito**: repository: hal_gateway (target: skill harness-hal + righe tabella Target Makefile).
- **Destinazione**: harness-hal (riga `mcp-gate` in tabella + nota), promossa 1.1.14→1.1.15; JSON-check e append-sicuro restano nel registro (una sessione; candidate tool-pitfalls alla seconda occorrenza).
- **Stato**: consolidate qui; nessuna ToDo nuova (residuali già su HT-091 open e HT-101 finestra).

## [2027-01-01] sessione-ht101-fix-commit — /learn !

### HAL

- **Cosa**: (1) il canale dei risultati tool ha dichiarato successi mai avvenuti (patch scritto, due commit hash inesistenti, «clean» dedotto da output vuoto) durante il ciclo fix err/warn → commit di `latency_budget.py`; smentiti da re-read indipendenti. (2) Laya CLI: clausola di canone «choice --json non emette request_hash» superata — 5 voti auto_vote registrati dall'eco CLI; e ripetere il flag `--options` non è append (argparse store: ultima vince, k=1 margin 1.0). (3) violata 3× la regola producer→consumer già in canone (write_file+terminal stesso blocco → «can't open file»).
- **Ambito**: repository: hal_gateway.
- **Destinazione**: tool-pitfalls — rev. bullet `router.py choice` (hash superato + forma argv canonica), ricorrenza «successo fabbricato» in §canale replay/stale, evidenza sulla regola producer→consumer. Nessuna regola nuova: classi esistenti rafforzate.
- **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.18.

### Progetto

- **Cosa**: shebang warning risolta col modo file (`chmod +x`), non col contenuto; fix di tipo su `max(key=shares.get)` (accesso diretto alla chiave) e `datetime.UTC`. Le 12 warning residue del riepilogo progetto vivono in file untracked della sorella HT-101 (`benchmark/pi/`, `benchmark/runner/pi_run.py`): non toccate.
- **Ambito**: repository: hal_gateway.
- **Destinazione**: registro-only (chmod: singola occorrenza; «non toccare untracked altrui» è già in §Sessioni parallele).
- **Stato**: registrata.

## [2027-01-02] sessione-pi-pilot-qwen — /learn !

### HAL

- **Cosa**: canone allineato al modello reale di Zed per il pilota Pi: `ACTIVE_MODEL_NAME` → «Qwen 3.8 Flash» + display key in `MODEL_CAPABILITIES` (pattern Gemini: display+path; senza, il lookup capacità ricade sui default). 664 unit OK; `eval-shadow` verde (155 casi, 89.68%) prima del commit; `eval-suite` GREEN 7/7 (gold 0.3496, shadow keep); `check-calibration` N/A documentato (artefatto assente in ROOT). Guardie: `pi_run.py doctor` confronta la triade `ACTIVE_MODEL_NAME`/`defaults.model`/`expected_model` — vanno mosse nella stessa transazione.
- **Ambito**: repository: hal_gateway (`global_config.py`, `docs/38` §Allineamento).
- **Destinazione**: registro + docs/38 (bullet «modello di interfaccia = voce di registro/policy»); nessuna SKILL toccata → nessun bump.
- **Stato**: consolidata qui.

### Progetto

- **Cosa**: misura System 1 sui 10 item gold via `laya_routing` (facade, purpose dichiarato): match grezzo 4/10, 5 miss in `escalate_system2` (astensione onesta, decide S2), 1 solo silent miss (c010 gold=forzare_scelta, sel=astensione con rec=system1_direct). Nessuna riqualifica sui dati d'oro: il silent miss torna in calibrazione tramite voti outcome, non coi gold.
- **Ambito**: repository: hal_gateway (`benchmark/gold_set/`, facade hal_system1).
- **Destinazione**: registro-only (prima occorrenza della classe «raw match vs silent miss» come metrica di abstention).
- **Stato**: registrata.

- **Cosa**: il «documento GEO» creduto esistente in `docs/` non esisteva (ls/grep: nessun corpo; l'indice non elenca i numerati). Due `edit_file` su docs/38/docs/20 dichiarati «success» non erano a terra (docs/20 è inesistente); riscritti e verificati con grep post-scrittura. Metodo GEO scritto ex novo in `docs/40_geo_misura.md`: 4 metriche con fonte e soglia «da pre-registrare dopo il baseline», zero numeri di memoria. Il registro stesso si è rivelato più recente del tail letto (sessioni sorelle appendono): àncora riletta subito prima di scrivere.
- **Ambito**: repository: hal_gateway (`docs/40`, `docs/38`, registro).
- **Destinazione**: docs/40 (metodo); registro (classe «success senza rilettura» — ricaduta in tool-pitfalls §canale replay/stale già registrata dalla sorella ht101 qui sopra, quindi non duplicata in skill).
- **Stato**: consolidata qui e in docs/40.

- **Cosa**: fatti upstream Pi consolidati dal pilota: usage cumulativa per risposta assistant (somma ai `message_end`), nessun permission system (container = confine, verify resta sull'host: il braccio sandboxato non può rendersi verde l'oracolo), `models.json` con interpolazione `${ENV}` (nessuna chiave su disco), qwen3.8-flash senza thinking → `defaults.thinking=off` (`pi --list-models` in container: 128K ctx, 16.4K max-out), kill del client `docker run` non ferma il container (al timeout serve `docker kill`).
- **Ambito**: repository: hal_gateway (`benchmark/pi/`, `benchmark/runner/pi_*.py` — primo commit di questi file).
- **Destinazione**: registro-only (fatti di fornitore, candidati tool-pitfalls alla seconda occorrenza).
- **Stato**: registrata.

## [2027-01-02] sessione-pi-bench-chiusura — /learn !

### Progetto

- **Cosa**: specchio finale a 12 task × 4 bracci (stesso modello, worktree pulite, oracoli a exit code): zed 12/12 prima-passate a 111s mediana; pi 12/12 a 41s; pi_nomcp 11/12 (perde T03, −8pp); pi_acp 9/12 per path-escape (contenuti 12/12 corretti). Costo a pari lane (Token Plan): mediana di parità (0,000342 vs 0,000359 $/task), media credituale pi +28,6% (context più pesante: Σ 25,45 vs 19,79 cr). Consiglio: abilitare Pi come esecutore headless di batch (arm `pi`, container), NON come sostituto ACP di Zed (attrito di percorso + costo). Interfaccia utente resta Zed; Pi è secondo motore verificabile.
- **Ambito**: repository: hal_gateway (`benchmark/pi/RISULTATI.md`).
- **Destinazione**: RISULTATI.md (specchio persistente + riproduzione); consiglio in questo registro.
- **Stato**: consolidata in RISULTATI.md.

### HAL

- **Cosa**: bug d'oracolo con sintomo ingannevole: T04 rosso in TUTTI i bracci con «Extra data: char 2» — la fixture leggeva `argv[0]` (il proprio percorso) come JSON. Regola: se bracci indipendenti falliscono lo stesso task, prima ispeziona l'oracolo, poi i modelli. Fixata la working copy (commit 257b3f), ri-verificati i deliverable (contenuti sempre corretti): i falsi rossi sono archiviati in history con nota di recheck.
- **Ambito**: repository: hal_gateway (`benchmark/pi/fixtures/verify_services.py`).
- **Destinazione**: registro (classe «oracolo buggato finge fallimento dei modelli» — candidata tool-pitfalls alla seconda occorrenza) + history già annotata.
- **Stato**: consolidata qui.

- **Cosa**: telemetria token di Zed recuperata senza dashboard: `~/.local/share/zed/logs/telemetry.log` ha eventi «Agent Thread … Usage Updated» con `thread_id` (= `session_id` dello spawn = id in threads.db), `prompt_id`, input/output/cache; gli snapshot sono cumulativi per prompt → max per `prompt_id` e somma tra prompt; il filtro deve essere substring (la stringa quotata non matcha mai). Wall seriali: created→updated in threads.db (ro, busy_timeout); batch paralleli gonfiano il wall di coda → rifarli seriali.
- **Ambito**: repository: hal_gateway (`pi_run.py zed-durations`, record).
- **Destinazione**: metodo già in ZED_BASELINE; qui il fatto tool (candidata tool-pitfalls: seconda occorrenza del filtro substring dopo il caso grep/argv di ht101).
- **Stato**: consolidata qui.

- **Cosa**: ACP misurato per davvero: adapter di terze parti `svkozak/pi-acp` 0.0.36 (nel registry ACP di Zed, npm) — il mio «Pi non espone ACP» era vero solo sul monorepo upstream. Headless (`pi_acp_run.py`): payload notifiche annidato in `params.update`; auto-allow su `session/request_permission`; lane TP verificata (`token-plan.maas.qwencloudapi.com/compatible-mode/v1`, 25 modelli incl. flash, ping 31× sotto listino); attrito: `session/new` non vincola il cwd → path-escape dei deliverable. Lesson di canone: la domanda «esiste lintegrazione X» va posta a registry/ecosistema, non solo al repo upstream.
- **Ambito**: repository: hal_gateway (`pi_acp_run.py`, `~/.config/zed/settings.json` esterno).
- **Destinazione**: ZED_BASELINE (sezione pi ACP aggiornata) + registro.
- **Stato**: consolidata qui.

- **Cosa**: Token Plan validato su export console 270102: Individual Standard 80.000 crediti ($17), notte «40% Discount Nights» (i docs 2026-12-13 dicevano 60% → obsoleto, corretto nei note), tariffa diurna 60/188/12 cr/1M confermata; Credit Pack 20.000 quasi esaurito (27,59 residui); l'intera suite 4×12 vale ~92 crediti ≈ $0,02 (0,19% del ciclo) — il benchmark non incide sul piano, ma la verifica per-braccio richiede il filtro «Group by Model» del console che l'export statico non contiene.
- **Ambito**: repository: hal_gateway (`config.pricing`, README §4); il docs token-plan vive in hal_system2 (non toccato qui).
- **Destinazione**: config/README (già applicati, commit f3e13ed) + registro.
- **Stato**: consolidata qui.

## [2027-01-02] sessione-learn-promote-s1 — /learn !

### HAL

- **Cosa**: il canale tool può collassare output multiriga in una riga sola (troncando il resto), soprattutto su grep/log lunghi — workaround: `fold -s -w 110`, chunk da ~15-40 righe, dump su `.tmp-*.txt` + `read_file` con `start_line/end_line`, base64 per code ostinate. Variante nuova della famiglia OBS-028 (collasso, non stale/replay).
- **Ambito**: repository: hal_gateway (canale tool dell'agente).
- **Destinazione**: `tool-pitfalls.md` §«Canale tool: collasso di output multiriga» (promozione diretta, estende famiglia OBS-028).
- **Stato**: consolidata in tool-pitfalls.md.

- **Cosa**: àncore di edit automatici sull'header di sezione integrale: un header troncato dal grep non matcha l'header reale con backtick/sottotitolo; verificare l'header (`cat -A` o grep non troncato) prima di ancorare, altrimenti l'edit fallisce in silenzio o scrive nel punto errato.
- **Ambito**: repository: hal_gateway (edit automatici via script/pattern).
- **Destinazione**: `tool-pitfalls.md` §«Àncore di edit: header di sezione esatti, non troncati».
- **Stato**: consolidata in tool-pitfalls.md.

- **Cosa**: lock git — un `flock -n` fallito non prova che sia stuck (holder transiente); cross-checkare `/proc/locks` (inode da `stat -c %i`) e `/proc/*/fd` prima di attendere o forzare; land/agent-commit usano già `flock -w 120`.
- **Ambito**: repository: hal_gateway (lock cooperativi agent-commit/land).
- **Destinazione**: `tool-pitfalls.md` §«Lock git: cross-check /proc/locks prima di dichiarare stuck».
- **Stato**: consolidata in tool-pitfalls.md.

## [2027-01-02] sessione-fix-pi-lint — /learn !

### HAL

- **Cosa**: `edit_file`/`read_file` sono scoped al project root e rifiutano i path fuori dal progetto («not in the project»): i worktree di `agent-worktree.sh` (sotto `/var/www/.wt/`) non sono modificabili con i file tool da una sessione con root sul main. Workaround: lavorare nel checkout main (file committed/puliti, `agent-commit.sh` isola l'index), editare via terminal, o aprire una sessione Zed con root nel worktree.
- **Ambito**: repository: hal_gateway (file tool + protocollo worktree multi-sessione).
- **Destinazione**: `tool-pitfalls.md` §«File tool e worktree fuori dal progetto».
- **Stato**: consolidata in tool-pitfalls.md.

## [2027-01-02] sessione-promo-l0-hal_system2 — /learn !

### HAL

- **Cosa**: promozione L0 di 6 osservazioni da `hal_system2` (brief `inbox/learn-promote-L0-2027-01-02.md`, ok utente esplicito 2027-01-02 — condizione (b) consolidation-targets) in `tool-pitfalls.md`: OBS-014 (quoting `python3 -c`/`bash -c` → heredoc `<<'PY'`), OBS-017 (parser free-form: aggregare continuation lines), OBS-019 (identità JSONL su contenuto semantico, non ID sequenziali), OBS-020 (orchestratore multi-backend: una source of truth + merge), OBS-023 (pipeline multi-backend: facade unico ingresso), OBS-026 (promozione cross-progetto via brief). OBS-028 NON promosso (già coperto da §«Canale tool: collasso di output multiriga»). Il bug di troncamento parser (OBS-017) è presente anche nel canone hal_gateway `learn_consolidate.py`: fix tracciato in attività dedicata (cfr. HT-103 drift renderer).
- **Ambito**: repository: hal_gateway (canone learn) ← hal_system2 (origine osservazioni).
- **Destinazione**: `tool-pitfalls.md` (6 nuove sezioni) + bump learn 1.11.23 → 1.11.24.
- **Stato**: (promossa) — 6 OBS in tool-pitfalls.md; OBS-028 dedup-skipped.

## [2027-01-02] sessione-pi-telemetria-queue — /learn !

### HAL

- **Cosa**: land di `agent-worktree.sh` non funziona sui repo consumer: `origin/master` hard-coded (hal_system1 ha `main` → «no commits to land» falso), guardie `agents/scripts/` invocate sempre e morte se assenti (hal_system2: `check-version-changelog.sh` non c'è), check «sporco» che conta anche `__pycache__` ignorati. Ricetta manuale: merge-base --is-ancestor sul default reale, suite del repo, push con refspec dalla main checkout, ls-remote == sha, cleanup solo dopo. Recidiva evitata per un pelo: `branch -D` eseguito con push fallito (errore opaco da worktree in cancellazione) ha lasciato b51d545 raggiungibile solo per object id.
- **Ambito**: repository: hal_gateway (protocollo) ← hal_system1, hal_system2 (evidenza).
- **Destinazione**: `agents/a-agentzero/references/worktree-land.md` §«Land su repo esterni» + bump a-agentzero 1.24.2.
- **Stato**: consolidata in worktree-land.md.

- **Cosa**: obbligo telemetria «quando, quale, perché» non copriva il traffico HTTP diretto ai service: 6.5k+ chat/giorno su :8910 non lasciano nessuna riga request-level (events.jsonl fermo a ottobre, middleware registra solo Prometheus in memoria). Chiuso sul service: riga JSON per richiesta con caller/purpose/trace dagli header X-HAL-* (letti nel middleware: sopravvivono ai 401/403 pre-route), model/stream/tools dallo state post-parse, sink fail-safe.
- **Ambito**: repository: hal_system2 (hal_system2 `b51d545` su master; attivo post-rebuild → HT-105).
- **Destinazione**: hal_system2 `app/metrics.py`+`app/main.py`+test contratto; `docs/41` §Stato.
- **Stato**: scritta a code+test (cross-repo, non qui).

### Progetto

- **Cosa**: API :8910 post-redeploy 2027-01-02: vecchio `POST /v1/services/<sid>/chat` rimosso (404), superficie reale `POST /v1/chat/completions` + Bearer `SYSTEM2_API_KEY`; lane Token Plan serve `qwen/qwen3.8-flash` (id catalogo; prefisso `orcarouter/` → 400 a monte) solo a traffico interattivo = tools nel body, il non-interactive cade sulla payg dove il modello non c'è → 404 upstream. Un tool no-op sblocca il braccio single-shot senza riaprire il loop.
- **Ambito**: Progetto (pilota Pi / consumo System 2 da runner).
- **Destinazione**: `benchmark/runner/zed_run.py` (docstring), `benchmark/pi/config.json` (`zed_direct._doc`), `benchmark/pi/queue/2027-01.jsonl` Q01.
- **Stato**: consolidata nei file del pilota.

- **Cosa**: la coda di produzione con oracolo ha funzionato al primo colpo: 3 job estratti dai cluster telemetrici hal_system2 (canary quota, gate raster, triage TDD) → 3/3 first-pass green in container; `--queue` riusa `load_tasks` di tasks.jsonl (campi extra tipo `_why` tollerati, same schema seed/verify_cmd).
- **Ambito**: Progetto (benchmark/pi).
- **Destinazione**: `benchmark/pi/queue/2027-01.jsonl` + `docs/41` §Stato; righe history `Q0*-pi-*`.
- **Stato**: consolidata.
