# Work Graph — Mappa residui 2026-10-28 (Kimi dynamic tools + QwenCloud multi-turn / cache / pooling / async / streaming)

- source: file (ToDo.md + CHANGELOG.md; re-run /graph -y 2026-12-29: 20 voci aperte (7 agent + 13 human) = carry rv1218 16/16 + 4 nuovi del cluster #eval (HT-091→N77, HT-097→N78, HT-098→N79, HT-099→N80; HT-036 già N47, HT-081 già N70), 0 chiuse, 0 riaperture; storico re-run 2026-12-11: 17 voci; albeggiato 2026-10-28, rv 2026-11-09/11-21/12-18)
- auto_accept: true (-y)
- multi_cycle: true
- mode: graph
- why_mode: rv 2026-11-09 — non è Loop: 3 BC con owner e write-set distinti (Benchmark, Observability & Retention, System 1 Laya), dipendenza interna (N30 prerequisito di N31) e fan-out indipendente con gate umani multi-ora da rendicontare; grafo = orchestrazione deterministica, non runtime (pin graph-loop-source: reference non risolta nel bundle 2026-11-09, segnalare a /sync). Storicizzato rv 2026-10-28/29: 5 BC, motivazione originaria nelle tabelle.
- goal: rv 2026-12-30 — chiudere i nodi agent: N81 (HT-101 budget finestra per thread, in corso in sessione parallela), N80 (HT-099 scheda tool-eval, non più bloccata dalla spine), N49 (HT-039), N44 (HT-037), N53 (HT-054), N70 (HT-081 registro `laya_bake_*`), N82 (HT-082 approvazione bozza docs/38); umani: N32/N51 (HT-005), N35/N52 (HT-011), N41 (HT-023), N50 (HT-042), N66 (HT-072 scelta opzione), N83 (HT-083 ricalibrazione post-bake). Gate `make test-unit` a 0, un nodo = uno slice ≤4 file o WAIVER, voce ToDo [x] a nodo concluso. Storicizzato rv 2026-12-11/12-18/12-29.
- bc: Eval (spina eval-suite, shadow, hook CI, contract, skill, gold set), System 1 (Laya discernment, guardrail as code, retention, calibrazione), CI guardie e route, Osservabilità MCP, Benchmark e parità, Igiene repo e worktree, Docs e canone.
- next: N81 — rv 2026-12-30: HT-101 (window budget) in corso in sessione parallela (`latency_budget.py` + test untracked, note in AGENTS.md/Makefile); poi N80 (HT-099 scheda tool-eval, spine eval-suite chiusa → non più bloccata) e N82 (HT-082: bozza docs/38 già committata in b138176, manca approvazione); N58/HT-063 e N61/HT-065 chiuse oggi (probe TP 200 + switch lane, lane vLLM armata); residuo umano invariato

Catene di esecuzione (vincolo = condivisione file oltre che dipendenza funzionale; si corre in ordine N0→N28):

```mermaid
flowchart TD
  N0([N0 gate: contratto versione 1.9.1]) --> N1[N1 P0: chiave cache L1 include tool e skill]
  N1 --> N2[N2 chiave due livelli prefix e suffix]
  N2 --> N3[N3 system prompt come instructions e contratto ordine blocchi]
  N3 --> N4[N4 registry tool session-scoped append-only]
  N4 --> N5[N5 ContextManager multi-turn]
  N5 --> N6[N6 filtro reasoning_content]
  N6 --> N7[N7 merge messaggi tool same-role]
  N7 --> N8[N8 retry Laya con backoff e jitter]
  N8 --> N9[N9 HTTPAdapter pool e timeout disaccoppiati]
  N9 --> N10[N10 teardown session e CA bundle]
  N10 --> N11[N11 illustrator: poll backoff, stati terminali, multi-output]
  N11 --> N12[N12 idempotenza submit task_id]
  N12 --> N13[N13 budget polling task 20 QPS]
  N13 --> N14[N14 capability flag dynamic_tools, prefix_caching, context_cache, streaming_only]
  N14 --> N15[N15 backend streaming SSE System 2]
  N15 --> N16[N16 accumulo delta tool_calls e JSON mode]
  N16 --> N17[N17 docs vincoli serving SSE]
  N17 --> N18[N18 telemetria cached_tokens]
  N18 --> N19[N19 prezzi cache effettivi per modello e regione]
  N19 --> N20[N20 costo refill cache nel failover]
  N20 --> N21[N21 catalogo skill compatto tool-search Laya]
  N21 --> N22[N22 regole protocollo bundle: append-only, reasoning, ordering, retention]
  N22 --> N23[N23 regola task-vs-batch System 1]
  N23 --> N24[N24 client riusato negli script skill]
  N24 --> N26[N26 spike metrica connection reuse]
  N26 --> N27[N27 spike token per richiesta vs catalogo]
  N27 --> N28[N28 spike session cache header via OrcaRouter]
  N28 --> N25[N25 spike astrazione conversation]
  N25 --> N29[N29 marker cache_control a due strati]
  N29 --> DONE([make ready-for-review verde])
```

## Nodi

| id  | tipo   | owner  | bc                        | files (perimetro)                                                                                                                             | acceptance (sintesi, body completo in ToDo.md)                                                                                                                                                                                                                                                                     | stop                                                            | next |
| --- | ------ | ------ | ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------- | ---- |
| N0  | act    | /cycle | DevSecOps Tooling         | tests/test_a_harness_static_policy.py                                                                                                         | contratto accetta a-harness 1.9.1 senza rimpiazzare il pin con assenza di check                                                                                                                                                                                                                                    | test ancora RED                                                 | N1   |
| N1  | act    | /cycle | Gateway Core              | gateway_core.py, tests/ (chiave L1)                                                                                                           | T01: dichiarazioni tool e skill nella chiave; due richieste stesso testo tool diversi => chiavi diverse                                                                                                                                                                                                            | falso hit residuo                                               | N2   |
| N2  | act    | /cycle | Gateway Core              | gateway_core.py, docs/07_cache_l1.md, tests/                                                                                                  | T02: prefix stabile riusato, append non invalida il prefix                                                                                                                                                                                                                                                         | invalidazione totale                                            | N3   |
| N3  | act    | /cycle | Gateway Core              | gateway_core.py, tests/                                                                                                                       | T17: system fuori dal transcript, stesso transcript system diverso => chiavi diverse; contratto ordine blocchi (lato code di T07)                                                                                                                                                                                  | ruoli persi in flatten                                          | N4   |
| N4  | act    | /cycle | Gateway Core              | gateway_core.py, tests/                                                                                                                       | T15: registry session-scoped stabile, solo append tra turni                                                                                                                                                                                                                                                        | ricomposizione per-request                                      | N5   |
| N5  | act    | /cycle | Gateway Core              | context_manager.py (nuovo), gateway_core.py, tests/                                                                                           | T05: troncamento, rolling summary a soglia, retrieval entro max_context_tokens                                                                                                                                                                                                                                     | una strategia assente                                           | N6   |
| N6  | act    | /cycle | Gateway Core              | context_manager.py, tests/                                                                                                                    | T06: ricostruzione history elimina reasoning_content, tieni solo content                                                                                                                                                                                                                                           | leak reasoning in prompt                                        | N7   |
| N7  | act    | /cycle | Gateway Core              | context_manager.py, tests/                                                                                                                    | T21: N risultati tool stesso turno in un messaggio con N block                                                                                                                                                                                                                                                     | overflow lookback 20 block                                      | N8   |
| N8  | act    | /cycle | System 1 (Laya)           | laya_service.py, tests/                                                                                                                       | T09: attesa esponenziale base 0.2-0.5 s con jitter entro LayaCallBudget                                                                                                                                                                                                                                            | retry senza attesa                                              | N9   |
| N9  | act    | /cycle | System 1 (Laya)           | laya_service.py, config/runtime.env, tests/                                                                                                   | T10 e T11: HTTPAdapter con pool config env, tuple connect e read timeout, pool_timeout esplicito, retry urllib3 allineato al budget                                                                                                                                                                                | default 10 conn non calibrato                                   | N10  |
| N10 | act    | /cycle | System 1 (Laya)           | laya_service.py, docs/, tests/                                                                                                                | T29 e T30: close o context manager invocato dai runner batch nel finally, LAYA_CA_BUNDLE o LAYA_TLS_VERIFY, verify False solo fallback con nota                                                                                                                                                                    | session mai chiusa                                              | N11  |
| N11 | act    | /cycle | Skill illustrator         | agents/a-design/illustrator/scripts/generate-image.py, tests/                                                                                 | T12 e T26: intervalli per modalita x1.5 con cap, CANCELED e UNKNOWN terminali subito, finish_reason stop su ogni choice, campo partial e warning stderr                                                                                                                                                            | polling fisso 8s                                                | N12  |
| N12 | act    | /cycle | Gateway Core              | gateway_core.py, tests/                                                                                                                       | T13: registro richiesta in-flight a task_id, submit identico entro finestra restituisce id esistente                                                                                                                                                                                                               | double cost su retry                                            | N13  |
| N13 | act    | /cycle | Gateway Core              | gateway_core.py, system1_preflight.py (pattern), tests/                                                                                       | T27: token bucket 20 QPS su status check, batching e incremento intervallo su 429 e Throttling.RateQuota                                                                                                                                                                                                           | saturazione limite condiviso                                    | N14  |
| N14 | act    | /cycle | Gateway Core              | global_config.py (sezioni non freeze, freeze_note), gateway_core.py, tests/                                                                   | T14, T18, T34: flag nei profili, validazione frontiera rifiuta system con tools e content, streaming_only forza stream True o errore esplicito                                                                                                                                                                     | payload rotto 400                                               | N15  |
| N15 | act    | /cycle | Gateway Core              | streaming_backend.py (nuovo), tests/                                                                                                          | T33: backend registrato via register_backend, accumulo delta, usage dal chunk finale, sentinella DONE, unit test con SSE mock                                                                                                                                                                                      | timeout strutturale 504                                         | N16  |
| N16 | act    | /cycle | Gateway Core              | streaming_backend.py, tests/                                                                                                                  | T35: accumulo per index di tool_calls, json.loads solo a stream terminato, cache L1 su risposta completa                                                                                                                                                                                                           | parsing su chunk singolo                                        | N17  |
| N17 | review | /cycle | Gateway Core (docs)       | docs/ (serving spec)                                                                                                                          | T36: nota proxy_buffering off, pool e fd, DONE come contratto di terminazione, referenziata dalla voce streaming                                                                                                                                                                                                   | —                                                               | N18  |
| N18 | act    | /cycle | Benchmark                 | benchmark/runner/system2_metrics.py, benchmark/report/generate_orcarouter_report.py, tests/                                                   | T08: cached_tokens e cache_creation_input_tokens su tutti i path, KPI hit-rate e costo effettivo nei gate                                                                                                                                                                                                          | campi letti solo in eccezione                                   | N19  |
| N19 | act    | /cycle | Benchmark                 | benchmark/, tests/                                                                                                                            | T23: tabella prezzi cache_hit_ratio e cache_creation_ratio per modello e regione con default, costi da cached_tokens misurati                                                                                                                                                                                      | rapporti fissi 10 e 20 percento                                 | N20  |
| N20 | act    | /cycle | Gateway Core              | gateway_core.py, docs/19 (o equivalente), tests/                                                                                              | T22: evento o metrica cambio modello a sessione invariata con costo creazione atteso, unit test sul percorso fallback                                                                                                                                                                                              | cache burn invisibile                                           | N21  |
| N21 | act    | /cycle | System 1 + Agent Platform | router.py, .agents/skills (indicizzazione), benchmark/                                                                                        | T03: routing o noul restituisce sottoinsieme da keyword, catalogo ridotto a riga keywords, riduzione token misurata; governance bundle con relink script                                                                                                                                                           | bloat non misurato                                              | N22  |
| N22 | review | /cycle | Agent Platform (bundle)   | agents/a-agentzero/AGENT-PROTOCOL.md, docs/05_retention_redaction.md, docs/07_cache_l1.md                                                     | T04, T06-regola, T07-regola, T28: quattro regole in protocollo con bump versione e changelog bundle, relink, divieto normalizzazione sul body inviato                                                                                                                                                              | regole non codificate                                           | N23  |
| N23 | act    | /cycle | System 1 (Laya)           | docs/, agents/a-knowledge/scripts/extract.py                                                                                                  | T25: regola scelta task-vs-batch (n richieste, latency budget, retention) documentata e collegata ai job bulk, nota Batch API -50 percento nello stub cmd_distill                                                                                                                                                  | Laya assente: regola codificata, esecuzione rinviata            | N24  |
| N24 | act    | /cycle | Agent Platform (bundle)   | agents/a-knowledge/scripts/extract.py, agents/a-seozoom/scripts/cf_analytics_export.py, agents/a-design/illustrator/scripts/generate-image.py | T31: un client per run passato tra funzioni o with attorno al poll, nessun httpx.Client in funzioni invocate in loop                                                                                                                                                                                               | una handshake per riga esportata                                | N25  |
| N25 | review | /cycle | Gateway Core (spike)      | docs/                                                                                                                                         | T19: decisione adotta o rifiuta con mappatura tre lezioni (param mutuamente esclusivi, scadenza item, instructions separate); eventuale apertura feature con acceptance                                                                                                                                            | spike senza esito                                               | N29  |
| N26 | review | /cycle | Benchmark (spike)         | scripts/bench_hot_paths.py                                                                                                                    | T32: conteggio richieste vs connessioni nuove dai pool stats, soglia attenzione, decisione sui gate                                                                                                                                                                                                                | nessuna misura locale                                           | N27  |
| N27 | review | /cycle | Benchmark (spike)         | benchmark/, scripts/system2_metrics (registrazione)                                                                                           | T16: run registra prompt_tokens e conteggio dichiarazioni, report con curva token vs dimensione catalogo                                                                                                                                                                                                           | —                                                               | N28  |
| N28 | tool   | /cycle | Gateway Core (spike)      | docs/                                                                                                                                         | T24: esito forwarding header e marker via OrcaRouter, scelta ingresso implicit vs explicit vs session; se rete non raggiungibile: N/A documentato (hard stop external)                                                                                                                                             | provider non interrogabile                                      | N25  |
| N29 | act    | /cycle | Gateway Core              | gateway_core.py, tests/                                                                                                                       | T-marker: builder applica marker ephemeral a due strati sui blocchi stabili solo con prefisso sopra 1024 token stimati e lookback entro 20 block, max 4 marker, omette sotto soglia; backend con flag context_cache accetta i marker; verifica hit su cached_tokens; unit test; ingresso confermato dall'esito N28 | N28 rifiuta explicit senza alternativa locale: skip documentato | DONE |

Regole per il multi-cycle (-y, deterministico):

- Ogni nodo: leggi solo `handoff-graph.json` + riga nodo qui sopra; body e acceptance complete della voce ToDo restano in `ToDo.md` (letto dal nodo solo per la sua voce, mai dump integrale in chat).
- Nodo = slice: TDD Red→Green→Refactor, gate `make test-unit` a 0 entro il perimetro; voce ToDo marcata `[x]` a nodo concluso.
- Nodi su `agents/` (N11, N22, N23, N24, N21 se tocca bundle): dopo l'edit eseguire `bash agents/scripts/link-workspace-skills.sh` e i gate del bundle; bump versione e changelog dove il contratto lo richiede.
- N14 tocca `global_config.py`: freeze solo su `ACTIVE_MODEL_NAME` e flag `LLM_EXTERNAL_*` (invariati), freeze_note nel nodo.
- Hard stop (-y non bypassa): stuck@3 stesso approccio, freeze violato, gate Make del nodo non recuperabile, blocco umano (auth/PO). N28 prevede N/A documentato se OrcaRouter non raggiungibile.
- Fine backlog: `next` = DONE dopo N28, oppure lista esaurita.

## Esecuzione

| Nodo | Stato | Esito                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ---- | ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| —    | done  | baseline iniziale: 225 test, 1 RED preesistente (contratto versione a-harness) → N0                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| N0   | done  | contratto dinamico: versione da frontmatter, minimo 1.9.0 e voce CHANGELOG; make test-unit 225 GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| N1   | done  | P0 chiuso: dichiarazioni tool/skill e tool_calls nella chiave L1; tests/test_cache_key_declarations 7/7; suite 232 GREEN, pre-commit 0                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| N2   | done  | chiave layered prefix/suffix/full con set/get_layered; append non invalida prefix; docs/07 aggiornata; suite 238 GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| N3   | done  | split_instructions e normalize con ruoli espliciti; instr_hash separato nella chiave; assemble_static_first_blocks per contratto ordine blocchi; suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| N4   | done  | ToolSessionRegistry append-only carry-forward; 5/5; suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| N5   | done  | context_manager.py: troncamento, rolling summary a soglia 70 percento, retrieval on-demand; system sempre in testa; 7/7; suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| N6   | done  | filtro reasoning_content in compact e stima token; la parte regola in AGENT-PROTOCOL e' rinviata a N22; 9/9 suite GREEN, pre-commit 0                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| N7   | done  | merge tool consecutivi in un messaggio con N content block (lookback 20); 12/12 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| N8   | done  | compute_backoff_delay esponenziale con jitter e cap, _sleep hook nel retry loop; tentativi distanziati, nessun retry oltre budget; 4/4 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| N9   | done  | HTTPAdapter pool env-configurabili (10/32 default), retry trasporto a 0, tupla (connect, read) e pool_timeout esplicito con parsing difensivo; config/runtime.env assente, default documentati nel modulo; 9/9 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| N10  | done  | close() + context manager run + finally nei batch_score/batch_routing; get_tls_verify con LAYA_CA_BUNDLE e LAYA_TLS_VERIFY, fallback False documentato in docs/24 nuovo; 43 test Laya GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| N11  | done  | generate-image.py: poll per modalità con x1.5 e cap, CANCELED/UNKNOWN terminali subito, finish_reason stop + partial nei multi-output; illustrator 1.6.0, a-design 1.2.2, relink; 9/9 suite GREEN; STALE preesistente harness-agentfactory segnalato (fuori perimetro)                                                                                                                                                                                                                                                                                                                                                                                                        |
| N12  | done  | SubmitIdempotencyRegistry con chiave cache:v1 anti-duplicato in finestra; 5/5 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| N13  | done  | TaskPollBudget token bucket 20 QPS con refill, wait_time e intervallo adattivo su throttle; 6/6 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| N14  | done  | MODEL_CAPABILITIES (dynamic_tools, prefix_caching, context_cache, streaming_only) + resolver capability-driven + validate_chat_payload; freeze ACTIVE_MODEL_NAME/LLM_EXTERNAL_* intatti; 10/10 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| N15  | done  | streaming_backend.py: accumulate_stream con delta content, usage chunk finale senza choices, sentinella DONE, payload include_usage via register_backend; 9/9 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| N16  | done  | ToolCallAccumulator per index, parsing unico a fine stream (parse_count), response.tool_calls dal backend streaming; 3+3 test, suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| N17  | done  | docs/23: sezione vincoli serving SSE (proxy_buffering off, DONE come contratto, pool/fd, timeout inter-chunk)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| N18  | done  | cached_tokens e cache_creation_input_tokens su tutti i path parse_response, colonna DB migra idempotente, cache_kpis hit-rate e costo effettivo, report con colonne uniformate                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| N19  | done  | benchmark/runner/cache_pricing.py tabella per modello-regione con default, effective_input_tokens da token misurati, report colonna equiv; 7/7 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| N20  | done  | record_failover_cache_burn: evento cache_refill con costo atteso, ratio da tabella pricing, nota docs/19; 4/4 suite GREEN                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| N21  | done  | router.py: load_skill_catalog + search_skills (subset da keyword tag, fallback locale su ABSTAIN) + CLI catalog/search; misura benchmark 39 skill: 2332->449 token (-80.7%, events/skill_catalog_tokens.json); RESIDUO: sfoltimento frontmatter reali dei 39 SKILL.md rinviato a /sync (governance bundle); 7/7 suite GREEN                                                                                                                                                                                                                                                                                                                                                   |
| N22  | done  | chiuso fuori grafo da sessioni parallele e flush /todo: quattro regole protocollo (append-only, reasoning, ordering, retention provider) in AGENT-PROTOCOL.md con bump e changelog bundle; relink ok                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| N23  | done  | docs/25_task_vs_batch.md (criteri n richieste e latency e retention, mappatura cmd_distill e replay, invocazione choice S1 con fallback System 2); nota Batch -50 percento nello stub cmd_distill di extract.py (compile ok); a-knowledge 1.1.1->1.1.2 + changelog; relink ok; voce ToDo marcata                                                                                                                                                                                                                                                                                                                                                                              |
| N24  | done  | reuse client nei 3 script: extract.py factory laya_client (un httpx.Client per timeout, atexit close; cmd_check e route_chapter_laya riusano), cf_analytics_export.py Session per run passata a fetch_http_requests (niente requests.post nudo), generate-image.py http_json con keep-alive http.client riusato dal loop di poll (retry solo su drop; timeout resta URLError, niente doppio POST); rimossa frazione CJK nel messaggio task terminale; bump a-knowledge 1.1.3, a-seozoom 1.10.2, illustrator 1.6.2 (changelog a-design Unreleased), relink ok; contratto Red→Green in tests/test_bundle_http_reuse.py (8 verdi) + polling esistente 9 verdi; voce ToDo marcata |
| N26  | done  | spike reuse ratio: scripts/bench_hot_paths.py --reuse conta richieste vs connessioni nuove dai pool stats urllib3 (dedup adapter http/https, container interno RUC); misura 24 req / 1 conn = 0.958 sopra soglia 0.95; docs/24 nuova sezione con soglia e decisione gate (NON in SystemEvaluationEngine: rapporto non significativo fuori batch); voce ToDo marcata                                                                                                                                                                                                                                                                                                           |
| N27  | done  | curva token/richiesta vs skill dichiarate: scripts/bench_catalog_curve.py misura con tokenizer laya proxy (System 2 mock senza backend OrcaRouter registrato), 6 punti 0-39 skill => 140-732 input token, run_id catalog-curve-20261030T121220 registrato in system2_metrics; report benchmark/report/catalog_tokens_curve.md; voce ToDo marcata                                                                                                                                                                                                                                                                                                                              |
| N28  | done  | spike OrcaRouter forwarding: 4 probe su orcarouter/free (prefisso 1092 token sopra soglia) — session-header e marker cache_control tollerati ma INERTI, cached_tokens=0 anche a caldo; pre-probe qwen3-vl-8b 503 upstream; esito e decisione in docs/26 + script riproducibile scripts/spike_orcarouter_cache.py; Laya choice conferma (rifiuta); voce ToDo marcata                                                                                                                                                                                                                                                                                                           |
| N25  | done  | spike astrazione conversation: 3 lezioni mappate (validazione frontiera N14 consegnata; ZDR vieta fonte di verità provider; instructions separate N3 consegnata) => RIFIUTATO conversation_id server-side, resta derive_session_id + ContextManager + ToolSessionRegistry; docs/27 + Laya choice conferma (skip); voce ToDo marcata                                                                                                                                                                                                                                                                                                                                           |
| N29  | skip  | decisione N28: marker explicit non adottati via OrcaRouter (inerti, nessuna hit misurabile) -> builder guardrail rinviato a backend con cache esplicita; contratto già tollera i marker (flag context_cache N14); voce ToDo convertita in spike risoluto e flushata (Changed); Laya choice = rifiuta                                                                                                                                                                                                                                                                                                                                                                          |

## rv 2026-11-09 — Delta /impersonate karpathy (HT-003…HT-007)

- next: N31 — N30 risolto 2026-11-09: opzione A (reverse port autorizzato) eseguita come /cycle in hal_system2 (cached_tokens + cache_kpis + ciclo 2 finally/failed, suite hs2 679 verdi), deflusso gateway (sync 13 PAIRS, guardia dinamica, 21 casi gate adattati, make test-unit 389 OK); restano gated umani N31 (run multi-ora), N32, N34.

```mermaid
flowchart TD
  MER[gate umano risolto: reverse port A in hal_system2] -.-> N30
  N30[N30 done: telemetria token stage falliti HT-004] --> N31[N31 P1: A/B gated vs baseline + kill criterion HT-003]
  N31 --> DONEV([esito: gate System 1 vale o si dismette])
  N32[N32 P2: gold set Laya HT-005] --> DONEV
  N33[N33 done: laya_model_card HT-006] --> DONEV
  N34[N34 P2: misura assemblaggio locale HT-007] --> DONEV
```

| id  | tipo  | owner     | bc                        | files (perimetro)                                                                                                                                                                                                                   | acceptance (sintesi, body in ToDo.md)                                                                                                                                          | stop                                                                                                           | next |
| --- | ----- | --------- | ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- | ---- |
| N30 | act   | /cycle    | Benchmark + Observability | canonical hal_system2 (app/benchmark_system2.py, app/system2_metrics.py, app/benchmark_calls.py, tests/test_benchmark_models.py), mirror benchmark/runner via sync, guardia gateway test_runner_token_gating.py — WAIVER cross-repo | HT-004: stage in timeout registra token o char con status failed, unit test fixture, riga retry-cost rigenerata su run storica                                                 | RISOLTO 2026-11-09 con opzione A: /cycle in hal_system2; drift specchio chiuso (sync 13 PAIRS, check 13/13 ok) | N31  |
| N31 | human | operatore | Benchmark                 | run reali gateway (Ollama, setsid, cooldown 180-300s)                                                                                                                                                                               | HT-003: A/B appaiato gated vs baseline 20261017_all, kill criterion scritto nel report history                                                                                 | sessioni reali multi-ora; prerequisito N30                                                                     | N32  |
| N32 | human | operatore | System 1 (Laya)           | gold set versionato + scoring in benchmark                                                                                                                                                                                          | HT-005: ~200 casi etichettati per famiglia, gate ricalibrato, regressione su make target                                                                                       | etichettatura dati umana; vincoli misurati già in carta N33                                                    | N33  |
| N33 | act   | /cycle    | System 1 (Laya) docs      | docs/28_laya_model_card.md (nuovo), benchmark/README.md (link §Telemetria), laya_gate.py (sync mirror da canonico)                                                                                                                  | HT-006: carta con funzione, limiti misurati (rv7 n=94 decision-family ~37 anche a margin≥0,6; eccezione top1≥0,8 revocata), N/A documentati, link e nota ROI ancorata a HT-003 | —                                                                                                              | N34  |
| N34 | human | operatore | Benchmark                 | run dedicata estrazione_json_semplificato a bracci appaiati (locale vs modello) su 2+ modelli                                                                                                                                       | HT-007: delta nel history; se delta ≈0 chiudere N/A con esito dichiarato                                                                                                       | run reali                                                                                                      | DONE |

| Nodo | Stato | Esito                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| ---- | ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| N30  | done  | 2026-11-09: gate risolto con opzione A dell'utente — /cycle in hal_system2 (reverse port cached_tokens + cache_kpis, test metrics_cache_kpis; ciclo 2 finally/failed con proxy input_chars e input_collapsed senza inventare token, +4 test; suite hs2 679 passed MAKE_EXIT=0), deflusso gateway (sync 13 PAIRS, check 13/13 ok, guardia sync dinamica, 21 casi gate adattati al contratto rv7 via subagent, make test-unit 389 OK), riga retry-cost in README §Telemetria con numero misurato (6 failed storici, token NULL) — HT-004 marcata [x]                                                |
| N31  | done  | 2026-11-10 (rv /graph 2026-11-16): A/B 20261109b_gated / 20261109b_baseline (run in `hal_system2`, 4 storici pinnati × 5 prompt = 20 coppie per braccio); esito NEGATIVO ex kill criterion: 2.059 vs 1.112 token/pair medi (+85%), gate vince solo 4/16 coppie ok-ok, rubrica tie 0,625 vs 0,625, 4 non-ok gated vs 1 baseline; causa ereditata riverificata: sintesi_traduzione è traduzione locale by design, zero token LLM su entrambi i bracci; riga run in `benchmark/README.md` §Storico; follow-up HT-009: decisione (a) dismissione completa defluita 2026-11-11, laya 1.11.0 2026-11-15 |
| N32  | open  | gold set non etichettato                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| N33  | done  | 2026-11-09: docs/28_laya_model_card.md + link §Telemetria; drift laya_gate riparato via cp dal canonico (rv7 revoca eccezione top1≥0,8 + rv8 family_forced_escalation, consumer già compatibili: 55 verdi su gate1/service/mirror, suite completa 389 OK); HT-006 marcata [x]                                                                                                                                                                                                                                                                                                                     |
| N34  | open  | run a bracci appaiati non lanciata                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |

## rv 2026-11-16 — Chiusura N31, residuo solo nodi umani (N32, N34)

- next: — — hard stop multi-cycle su blocco umano (`-y` non bypassa): nessuna voce agent-eseguibile nel backlog ToDo.md (2 voci aperte, entrambe `#human`); nessuna catena `/cycle` da correre, nessun nodo nuovo (HT-005→N32, HT-007→N34 già mappati).
- Verdetto N31 (dettaglio nella riga Esecuzione rv 2026-11-09): A/B `20261109b_gated` vs `20261109b_baseline` (20 coppie/braccio, run in `hal_system2`) = NEGATIVO ex kill criterion → dismissione preflight System 1 nel benchmark con decisione (a) (HT-009), deflusso mirror 2026-11-11, release `laya` 1.11.0 2026-11-15; HT-003 e HT-009 chiuse e flushate.
- Gate passivi riverificati con misura diretta (regola 6 graph-extended), NON sbloccati: N34 — `ls /var/www/hal_system2/events/benchmarks/` non contiene `20261109_h07A` né `20261109_h07B` (run bracci appaiati non lanciata; `20261109b_smokeB` presente, smoke ok); N32 — infrastruttura HT-008 consegnata (`scripts/gold_set_scoring.py`, `benchmark/config/gold_set.schema.json`, suite 401 OK), ma nessun file dati oro etichettato presente; l'etichettatura ~200 casi/famiglia resta lavoro umano (non generabile senza risposta nota reale).
- why_mode rv 2026-11-16: resta graph, non si Compact-a-Loop a artifact storicizzato — il residuo è fan-out indipendente a 2 BC distincti (System 1 Laya, Benchmark) con owner umani diversi e gate rendicontabili; un eventuale re-run con entrambe le voci chiuse porterebbe a backlog esaurito senza riscrittura.

```mermaid
flowchart TD
  N31v[N31 done 2026-11-10: esito negativo ex kill criterion] --> DONEV2([gate System 1 dismesso nel benchmark via HT-009 a])
  N32[N32 open human: HT-005 oro etichettato] --> DONEV2
  N34[N34 open human: HT-007 bracci h07A h07B] --> DONEV2
```

## rv 2026-11-21 — HT-012 eseguita in-sessione; N35 (HT-011, human) aggiunto; residuo tutto umano

- next: — — hard stop multi-cycle su blocco umano (`-y` non bypassa): unica voce agent-executable (HT-012) eseguita e chiusa in sessione; residuo = N32, N34, N35 tutti #human (nessuna catena `/cycle` avviabile, nessun nodo agent-eseguibile in ToDo.md).

**Delta ToDo.md** (vs rv 2026-11-16): 2→3 voci aperte — HT-005 e HT-007 invariate (#human); nuova HT-011 (adozione soglie System 1, #human, dati A/B 20261109b già acquisiti, gold ancora mancante → dipende da N32); HT-012 (riversamento canoni de-racing) era l'unica agent-executable: eseguita in-sessione, voce marcata [x] con Exit; marcato [x] anche l'item brace L17 (criteri di promozione maturati 2026-11-20, §4 della nota canonizzato in tool-pitfalls).

**Esecuzione HT-012** (pour deterministico nota §1–§5 + §7–§9 → target canonici):

- `agents/a-agentzero/learn/references/tool-pitfalls.md` (+35 righe): §1→nuova classe "Strumenti: risultati replay/stale del canale tool"; §2→estensione "Path dei comandi L0" (through-write dei symlink verso il canone); §3→variante "Push respinto dal gate pre-push su WIP altrui"; §4→estensione brace su "Shell di lavoro sh/dash" (2º incontro, promozione matura); §5→nuova classe "Chiavi di idempotenza: devono coprire tutto ciò che è generato"; §7→estensione "Assenze da verificare" + regola 9 in learn-guidelines.md (evidenza numerica — verbatim o rimisurata); §8→canone quoting `--include` su "Shell di lavoro sh/dash"; §9→variante stato condiviso /tmp su "Tool call paralleli" + "Sessioni parallele".
- `product/session-learnings.md`: +3 voci Changelog HAL (de-racing 2026-11-19/20, consumers.list fonte unica, hal-contract fence su 9 consumer).
- learn: SKILL.md 1.8.0→1.8.1 + voce CHANGELOG (patch: consolidamento references, nessuna modifica di interfaccia). Acceptance rispettata: "learn 1.7.2 con voce CHANGELOG" soddisfatta da 1.8.1 ≥ 1.7.2.
- Gate: check-md-links, check-version-changelog, check-line-length, check-frontmatter-all — tutti exit 0.

**Nodi**: N32 (HT-005, etichettatura oro ~200 casi/famiglia) e N34 (HT-007, bracci h07A/h07B) restano open-human. Nuovo **N35** (HT-011) open-human: decisione adozione soglie System 1 — A/B chiuso con esito negativo ex kill criterion, follow-up HT-009 deflato; adozione rinviata al gold set (dipendenza funzionale da N32). Nessun nodo agent-executable residuo: hard stop `-y` legittimo, non bypassato.

**Handoff**: `product/state/handoff-graph.json` aggiornato (ts 2026-11-21, node_id N35, next —).

```mermaid
graph TD
  N32[N32 open human: HT-005 oro etichettato] --> DONEV2
  N34[N34 open human: HT-007 bracci h07A/h07B] --> DONEV2
  N35[N35 open human: HT-011 adozione soglie] --> DONEV2
```

---

## rv 2026-12-11 — 19 voci aperte (12 agent + 7 human): adozione Anthropic in working tree (gate C0)

- next: C0 — `/commit` + push dell'working tree (5 item adottati: sheets, deck/docx-authoring, pdf-ops, mcp-tool-design, skill-creator+eval-protocol, discernment, distinctive-aesthetics, e2e-playwright-harness, pin vendor, toth/fence rigenerati; gate 2026-12-11 post-fix: `skill_qa` 0 FAIL/0 WARN su 72 file, version-chains pulite, toth 36 voci drift 0, `make -C agents pre-commit` e `test-unit` rc=0, flush: nulla pendente). Non è una voce ToDo: è il prerequisito che rende HT-038/039 chiuse e fissa i delta di HT-036/040/041.

**Delta ToDo.md** (vs rv 2026-11-21): 3→19 voci aperte. HT-029 (`mcp_report` gate) chiusa dal session-work parallelo (74bd7da) e flushata in CHANGELOG. Blocco adozione Anthropic HT-036…HT-043, System 1 HT-032/033, igiene HT-049/052, ricerca HT-005/011/023/027/042; poi HT-053 (promo tool-pitfalls), HT-054 (pool audio + pattern cookbook, origine analisi hal_tts) e HT-055 (flush merge-by-type in agent-todo.py) aggiunte dal lavoro parallelo.

**Nodi nuovi** (id precedenti conservati; HT-005=N32, HT-011=N35 restano; tabelle precedenti non toccate):

| id  | tipo  | owner          | HT     | bc                | files (≤4)                                                             | acceptance (sintesi; body in ToDo.md)                                | stato                                      |
| --- | ----- | -------------- | ------ | ----------------- | ---------------------------------------------------------------------- | -------------------------------------------------------------------- | ------------------------------------------ |
| N36 | human | learn/canone   | HT-027 | Igiene repo       | `a-agentzero/learn/references/tool-pitfalls.md`                        | variante UI stateful promossa con evidenza SL                        | open #human P1                             |
| N37 | agent | gateway        | HT-032 | System 1          | `agents/project-skills/laya/SKILL.md`                                  | sezione Environment con knob                                         | open — /document                           |
| N38 | agent | gateway        | HT-052 | Igiene repo       | `agents/a-agentzero/scripts/agent-worktree.sh`                         | stash/pop + snap senza rumore git                                    | open — /cycle                              |
| N39 | agent | a-agentzero    | HT-053 | `learn` promotion | `agents/a-agentzero/learn/references/tool-pitfalls.md`                 | variante «display collapses/stale output + todo_flush cwd» promossa  | open — /document                           |
| N40 | agent | hal_system1    | HT-033 | System 1          | `laya_gate` + canone commit                                            | glossa feat estesa + bound                                           | open — /cycle                              |
| N41 | human | knowledge      | HT-023 | Docs              | Terms ontology                                                         | certificati o potati                                                 | open #human                                |
| N42 | human | gateway        | HT-049 | Igiene repo       | `.gitignore`                                                           | cache rigettata                                                      | open #human — banale, candidabile a delega |
| N43 | agent | gateway        | HT-043 | Docs              | `a-agentzero/references/claude-api.md` + pin                           | vendoring con LICENSE per-skill                                      | open — /document                           |
| N44 | agent | a-copywriter   | HT-037 | Adozione          | `a-copywriter/SKILL.md` + references                                   | workflow doc-coauthoring + guard-rail anti-slop                      | open — distillazione upstream              |
| N45 | agent | a-knowledge    | HT-040 | Adozione          | `doc_extract`, `a-knowledge/SKILL.md`                                  | ingest OOXML (docx/xlsx/pptx) nell'estrazione                        | open — residuo consegna parziale           |
| N46 | agent | a-design       | HT-041 | Adozione          | `a-design` references                                                  | temi brand (theme-factory)                                           | open — residuo (b) non fatto               |
| N47 | human | gateway        | HT-036 | Adozione          | skill trigger                                                          | accuratezza trigger skill-creator su L1/L2                           | open dopo C0                               |
| N48 | agent | gateway        | HT-038 | Adozione          | — (consegna in tree)                                                   | reference MCP distillata                                             | done-con-C0                                |
| N49 | agent | gateway        | HT-039 | Adozione          | — (consegna in tree)                                                   | discernment-nudge in canone                                          | done-con-C0                                |
| N50 | human | harness        | HT-042 | Canone            | frontmatter canone                                                     | conformità agentskills.io                                            | open #human                                |
| N51 | human | System 1       | HT-005 | System 1          | gold set                                                               | ≥150 decision-family, curva margin→accuracy                          | open (=N32)                                |
| N52 | human | System 1       | HT-011 | System 1          | soglie                                                                 | adozione dopo N51                                                    | open (=N35, dipende N51)                   |
| N53 | agent | hal_tts/canone | HT-054 | Audio/cookbook    | perimetro hal_tts + pattern canone                                     | (a)/(b) decise e cookbook nel canone o WAIVER                        | open — /slice                              |
| N54 | agent | L0 tool        | HT-055 | Igiene repo       | `agents/a-agentzero/scripts/agent-todo.py`, `tests/test_agent_todo.py` | flush fonde per tipo (Added→Changed→Deprecated→Removed), idempotente | open — /cycle                              |

**Catene**: C0 → (N48, N49 chiuse) → /cycle gateway N37→N38→N54→N40 (write-set disgiunti: laya, worktree, agent-todo, hal_system1) → N43→N44→N45→N46; ramo N39→N53 (promotion + audio); DONE `make ready-for-review`. Umani N36/N41/N42/N47/N50/N51→N52 fuori catena.

```mermaid
graph TD
  C0[C0 commit+push working tree] --> N48[N48 HT-038 chiusa]
  C0 --> N49[N49 HT-039 chiusa]
  C0 --> N37[N37 HT-032 laya env]
  N37 --> N38[N38 HT-052 worktree]
  N38 --> N54[N54 HT-055 flush merge]
  N54 --> N40[N40 HT-033 glossa commit]
  N40 --> N43[N43 HT-043 claude-api]
  N43 --> N44[N44 HT-037 co-authoring]
  N44 --> N45[N45 HT-040res ingest OOXML]
  N45 --> N46[N46 HT-041res temi brand]
  C0 --> N39[N39 HT-053 learn promotion]
  N39 --> N53[N53 HT-054 audio cookbook]
  N46 --> DONE([ready-for-review verde])
  N53 --> DONE
  N51[N51 HT-005 gold human] --> N52[N52 HT-011 soglie human]
  N36[N36 HT-027 human] -.-> DONE
  N41[N41 HT-023 human] -.-> DONE
  N42[N42 HT-049 human] -.-> DONE
  N47[N47 HT-036res eval trigger] -.-> DONE
  N50[N50 HT-042 human] -.-> DONE
```

**Termination**: i 12 nodi `agent` chiusi con gate verde e ToDo [x] (C0→N37→N38→N54→N40→N43→N44→N45→N46→N39→N53) o marcati skip/WAIVER; i 7 `human` sono hard stop usuali (pattern rv 2026-11-21) e non contano per la chiusura.

**Error triage**: recuperabile = gate rosso post-nodo (fix nello slice); hard blocker = working tree non committato nasconde la linea di base (C0 prima di tutto) e la presenza di una seconda sessione attiva sullo stesso checkout (allowlist rigorosa nei commit, mai `git checkout` su file non propri).

**Handoff**: `product/state/handoff-graph.json` rigenerato (ts 2026-12-11, next C0, 19 nodi); gate di consegna verificati post-fix err/warn.

---

## rv 2026-12-12 — 21 voci aperte (15 agent + 6 human): eredità HT-059 + sblocco HT-038; adozione in 0366ae0, carte in 805cc7c (HEAD, pushato)

- Sorgente: `ToDo.md` (checkbox aperti P1/P2 = 21; + HT-057/HT-058 in «Già fatto» da flush).
- Delta vs rv 2026-12-11: **+HT-059** (eredità dal cycle hal_seo 2026-12-12: classificatore System 1 mai `writing`, evidenza 127/127 eventi `corrections=0` → nodo N55, P1); **+HT-056** (recupero: era in ToDo P2 dal 2026-12-10 ma non adottata in rv 2026-12-11 — 19 voci; ora nodo N48, spec MCP hal_mcp_tools); **HT-053 riaperta come N39** (la carta è ancora checkbox aperto P2 nel working tree: la promozione in `tool-pitfalls.md` non è mai stata committata — in `805cc7c` solo la carta HT-060); **HT-060 eseguita (indicazione umana 2026-12-12)**: Strategy E codificata nella skill laya (`SKILL.md` 2.4.0 + CHANGELOG); la carta `805cc7c` — rimossa staged e non consegnata — è stata riapposta come `- [x]` in «Già fatto» in attesa di flush `/todo`; nessuna modifica al server (ref hal_system1 `T-2C7D5`); **HT-039 consegnata in `0366ae0`** (discernment-nudge presente in `agents/a-agentzero/SKILL.md:70`, già su `origin/master`) → N49 resta solo verifica/chiusura; **`992d068` non esiste**: l'hash `992d068` citato nella prima stesura di questa sezione non esiste in git (rv 2026-12-11 non lo nomina) — l'adozione Anthropic è entrata con `0366ae0` (tracing + pattern dai repo Anthropic/vendor), le carte `805cc7c`; nel working tree restano solo ToDo.md (card HT-059, righe Verifica/Consegna, rimozione HT-060) e work-graph.md.
- Rigenerato: `python3 agents/a-agentzero/scripts/graph_work_graph.py --json -o product/state/_work-graph.json` → exit 1 (no `## Loop`/`## Nodi` plan; coerente con rv precedenti, la tabella nodi qui è la fonte).

| id  | tipo  | owner             | HT     | bc                   | files (≤4)                                                                      | acceptance (sintesi; body in ToDo.md)                                                                                                   | stato                                                                                                                    |
| --- | ----- | ----------------- | ------ | -------------------- | ------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| N36 | human | learn/canone      | HT-027 | Igiene apprendimenti | `a-agentzero/learn/references/tool-pitfalls.md`, `product/session-learnings.md` | promozione pitfall con variante rv17                                                                                                    | closed 2026-12-12 /cycle: variante in §Tool call paralleli, learn 1.11.1, contratto verde                                |
| N37 | agent | gateway           | HT-032 | Env Laya             | `agents/project-skills/laya/SKILL.md`                                           | riga Environment (verificato: assente)                                                                                                  | open                                                                                                                     |
| N38 | agent | gateway           | HT-052 | Igiene repo          | `agents/scripts/agent-worktree.sh`                                              | stash/pop + snap (verificato: 0 occorrenze stash)                                                                                       | open                                                                                                                     |
| N39 | human | a-agentzero       | HT-053 | Igiene apprendimenti | `agents/a-agentzero/learn/references/tool-pitfalls.md`                          | variante «troncamento multibyte + asserzioni ereditate post-compattazione» promossa: ricetta anti-troncamento + regola di riderivazione | open — /document                                                                                                         |
| N40 | agent | hal_system1       | HT-033 | Gateway Core         | `global_config.py`, `gateway_core.py`, `tests/`                                 | soglia/kill criterion n≥150                                                                                                             | open, human gate                                                                                                         |
| N41 | human | a-knowledge       | HT-023 | Conoscenza/Office    | `a-knowledge/deck-authoring/SKILL.md`                                           | decisione import pptx                                                                                                                   | open                                                                                                                     |
| N42 | human | gateway           | HT-049 | Guardia /commit      | `inbound_commit_guard.py`, `config/`, `tests/`                                  | cache guards                                                                                                                            | open                                                                                                                     |
| N43 | agent | gateway           | HT-043 | Igiene               | `Makefile`, `.github/workflows/ci.yml`                                          | gate spec ↔ pytest allineati                                                                                                            | open                                                                                                                     |
| N44 | agent | gateway           | HT-037 | Skill-creator        | `a-agentzero/skill-creator/SKILL.md`, `scripts/skill_qa.py`                     | package_skill (+.zip versionato), gate 7                                                                                                | open                                                                                                                     |
| N45 | agent | a-knowledge       | HT-040 | Adozione             | `doc_extract`, `a-knowledge/SKILL.md`                                           | ingest OOXML                                                                                                                            | open                                                                                                                     |
| N46 | agent | gateway           | HT-041 | Valutazione skill    | `scripts/eval-protocol.md`, `skill-creator/`                                    | soglie + 1 eval scenario                                                                                                                | open                                                                                                                     |
| N47 | agent | a-knowledge       | HT-036 | Conoscenza/PDF       | `pdf-ops/SKILL.md`, `scripts/pdf_ops.py`                                        | coverage PDF → gate 4                                                                                                                   | open                                                                                                                     |
| N48 | agent | hal_mcp_tools     | HT-056 | Igiene consumer      | `docs/architecture.md`, `docs/features.md`                                      | spec MCP: scope tool, purpose, subprocess (gate human /cycle)                                                                           | open                                                                                                                     |
| N49 | agent | gateway           | HT-039 | Discipline output    | `agents/a-agentzero/SKILL.md` (discernment-nudge)                               | consegna in `0366ae0`; resta verifica/chiusura con `/todo`                                                                              | done-con-0366ae0 (verifica)                                                                                              |
| N50 | agent | gateway           | HT-042 | Contract test        | `tests/`, `docs/`                                                               | contract test MCP                                                                                                                       | open                                                                                                                     |
| N51 | human | gateway           | HT-005 | System 1             | `laya_intake_class` (consumer)                                                  | gold set                                                                                                                                | open, human                                                                                                              |
| N52 | human | gateway           | HT-011 | System 1             | `config/modelli/*.json`                                                         | binding soglie + changelog                                                                                                              | open                                                                                                                     |
| N53 | agent | L0 tool           | HT-054 | Skill lifecycle      | `scripts/skill_lifecycle.py`                                                    | lock/rollback/reconcile op2                                                                                                             | open                                                                                                                     |
| N54 | agent | L0 tool           | HT-055 | Igiene repo          | `agent-todo.py`, `tests/test_agent_todo.py`                                     | flush merge `### Changed` (occorrenze presenti, test mancante)                                                                          | open-verifica                                                                                                            |
| N55 | agent | gateway + hal_seo | HT-059 | System 1 intake      | `laya_intake_class` (consumer hal_seo), prompt/taxonomy gateway                 | ≥1/127 `writing` o esito documentato; allineare classificazione a `qwen3-30b` (già in test)                                             | closed 2026-12-12 /cycle esito documentato: T1-03 fissato a monte (0ec2fcc); residuo tupla events handoffato hal_system2 |
| N56 | agent | gateway           | HT-038 | Adozione vendor      | `a-agentzero/references/mcp_best_practices.md`, `evaluation.md`                 | reference Anthropic vendorate + licenza + puntatore da `docs/mcp-http.md`                                                               | open (gate HT-029 risolto in 74bd7da)                                                                                    |

```mermaid
flowchart TD
  C0v[0366ae0 adozioni+tracing · 805cc7c carte in origin; working tree: ToDo+wg] --> G1
  subgraph G1[commit del working tree ToDo — gate duro]
    N55[N55 HT-059 intake writing — P1]
    N56[N56 HT-038 mcp-builder]
    N37[N37 HT-032 laya env]
    N38[N38 HT-052 worktree stash]
    N54[N54 HT-055 flush merge]
  end
  G1 --> N53[N53 HT-054 skill lifecycle] --> N44[N44 HT-037 package_skill] --> N46[N46 HT-041 eval]
  G1 --> N49v[N49 HT-039 done-con-0366ae0 → verifica + close /todo]
  G1 --> N43[N43 HT-043 gate CI]
  G1 --> N50[N50 HT-042 contract test]
  G1 --> N45[N45 HT-040 OOXML] --> N47[N47 HT-036 PDF]
  N48[N48 HT-056 spec hal_mcp_tools] -. gate human /cycle .-> H2
  subgraph H2[nodi umani]
    N36[N36 HT-027 pitfall variante]
    N41[N41 HT-023 import pptx]
    N42[N42 HT-049 cache guards]
    N51[N51 HT-005 gold set]
    N52[N52 HT-011 binding soglie]
    N40[N40 HT-033 kill criterion n≥150]
    N39[N39 HT-053 promo tool-pitfalls]
  end
```

- next: **C0-bis** — `/commit` + push del working tree (ToDo.md: +card HT-059 in P1, righe `**Verifica:**`/`**Consegna:**`, chiusura HT-060 `- [x]` in «Già fatto» (sostituisce la carta aperta di `805cc7c`); work-graph.md: questa sezione rv 2026-12-12 con correzioni dei claim `992d068`). Hard blocker: niente commit = niente ground truth per i nodi N39/N55.
- poi: `/cycle` multi-slice — N55 (P1, l'unico bug attivo con evidenza 127/127), N56, N37, N38, N54; N49 solo verifica/chiusura con `/todo` (flush HT-057/HT-058 in «Già fatto»).
- Exit criteria: 15 nodi agent chiusi o esplicitamente rinviati a rv successiva (N49 solo verifica); 6 human (N36/N39/N41/N42/N51/N52) restano aperti per costruzione (decisione umana); N54 verificato in tree dopo C0-bis.
- **Error triage**: recuperabile = gate rosso post-nodo (fix nello slice); hard blocker = working tree non committato nasce di nuovo dopo C0-bis (nuovo ciclo /commit).

---

## rv 2026-12-13 — 35 voci aperte (17 agent + 18 human): refresh da ToDo.md; 19 carry rv1212, 16 nuovi, chiusi da rv1212: HT-027, HT-059 — HT-055/HT-057 chiuse in-cycle 2026-12-13 (33 aperte)

- **Sorgente**: `ToDo.md` (md5 07c88c2f) — 33 card `- [ ]` aperte + HT-055/HT-057 chiuse in-cycle dopo le flush [Unreleased] 2026-12-13
- **Metodo**: `/graph -y` — rigenerato da `.gen_rv1213.py`; nomenclatura H/M/T invariata
- **Delta vs rv 2026-12-12**: −2 chiusi (HT-027, HT-059), +16 nuovi (HT-062/063/077/064/065/070/071/072/075/076/078/081/082/083 e riaperte HT-057/058)
- **Blocchi**: HT-062, HT-063, HT-077 (G1) = prerequisiti del ciclo; HT-065 ha dipendenza esterna (host GPU ≥40GB)
- **Rischio**: basso—medio; le carte umane (18) non sono schedulabili dall'agente
- **Prossimo**: `/cycle` su G1, poi `/slice` per Nodi chain
- **Acceptance**: righe tabella = 35; `handoff-graph.json` `next = N57`; `make -C agents pre-commit` verde

| id  | tipo  | owner         | HT     | titolo                                                       | files (≤3)                                                                                               | acceptance (sintesi; body in ToDo.md)                                  | stato                                                 |
| --- | ----- | ------------- | ------ | ------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | ----------------------------------------------------- |
| N57 | agent | L0 tool       | HT-062 | `agent-todo.py` (L0) non conosce i tag a squadrella delle ca | `agent-todo.py`, `make_entry`, `re.findall(r"`                                                           | `agent-todo                                                            | open, new                                             |
| N58 | agent | hal_system1   | HT-063 | Riesaminare disponibilità `qwen4-35b-a3b` su token plan e or | `qwen4-35b-a3b`, `model_not_found`, `model-prices.md`                                                    | Riesaminare disponibilità `qwen4-35b-a3b` su token plan e orcarouter e | open, new                                             |
| N59 | agent | hal_system1   | HT-077 | Gate della bake nei pesi (articolo embedding.in 2026-11-10 « | `T-B4C0D`, `make check-laya-bake`, `LAYA_BAKE_TRUSTED_KEYS`                                              | Gate della bake nei pesi (articolo embedding                           | open, new                                             |
| N38 | agent | gateway       | HT-052 | Presa worktree a zero rumore: autostash da recuperare/purge, | `.wt/snap`                                                                                               | stash/pop + snap (verificato: 0 occorrenze stash)                      | carry rv1212                                          |
| N40 | agent | hal_system1   | HT-033 | System 1 giudica male i commit di skill: glossa `feat` da es | `feat`, `.agents/skills/**`, `#cycle`                                                                    | soglia/kill criterion n≥150                                            | carry rv1212                                          |
| N43 | agent | gateway       | HT-043 | Vendorizzare la libreria reference `claude-api/shared/` (ant | `claude-api/shared/`, `#docs`                                                                            | gate spec ↔ pytest allineati                                           | carry rv1212                                          |
| N45 | agent | a-knowledge   | HT-040 | pack documenti ufficio (pdf/docx/xlsx/pptx di anthropics/ski | `#cycle`                                                                                                 | ingest OOXML                                                           | carry rv1212                                          |
| N46 | agent | gateway       | HT-041 | frontend-design + theme-factory in a-design: (a) regole anti | `agents/a-design/uiux`, `.cursor/chart-styles/`, `#docs`                                                 | soglie + 1 eval scenario                                               | carry rv1212                                          |
| N48 | agent | hal_mcp_tools | HT-056 | Residui umani dell’integrazione CLI-Anything spostati dal co | `hal_mcp_tools`, `MT-09`, `a-agentzero-1.20.0`                                                           | spec MCP: scope tool, purpose, subprocess (gate human /cycle)          | carry rv1212                                          |
| N54 | agent | L0 tool       | HT-055 | Flush del ToDo (agent-todo.py): le sezioni chiuse vanno **fu | `### Added`, `### Changed`, `### Added`                                                                  | flush merge `### Changed` (occorrenze presenti, test mancante)         | closed 2026-12-13 (0606f6c, test + check-changelog)   |
| N56 | agent | gateway       | HT-038 | mcp-builder nel canone: portare `reference/mcp_best_practice | `reference/mcp_best_practices.md`, `reference/evaluation.md`, `mcp_registry`                             | reference Anthropic vendorate + licenza + puntatore da `docs/mcp-http. | carry rv1212                                          |
| N60 | agent | gateway       | HT-064 | `/var/www/hal_system2/scripts/update_models.py --apply` risc | `/var/www/hal_system2/scripts/update_models.py --apply`, `~/.config/zed/settings.json`, `json.dumps`     | `/var/www/hal_system2/scripts/update_models                            | open, new                                             |
| N62 | agent | a-agentzero   | HT-057 | Riversare in `a-agentzero/learn/references/tool-pitfalls.md` | `a-agentzero/learn/references/tool-pitfalls.md`, `T2-23`, `grep -c`                                      | Riversare in `a-agentzero/learn/references/tool-pitfalls               | closed 2026-12-13 (HT-057 → §246, a-agentzero 1.23.0) |
| N63 | agent | a-agentzero   | HT-058 | Appendere in `a-agentzero/learn/references/tool-pitfalls.md` | `a-agentzero/learn/references/tool-pitfalls.md`, `/learn #29`, `T-8D3B1`                                 | Appendere in `a-agentzero/learn/references/tool-pitfalls               | open, new                                             |
| N67 | agent | hal_system1   | HT-075 | Osservazione continua della scala System 1.5 (integrazione v | `make mcp-report`, `telemetry-report`, `hal_vegaml`                                                      | Osservazione continua della scala System 1                             | open, new                                             |
| N69 | agent | hal_system1   | HT-078 | Allineare il contratto dell'artefatto di calibrazione tra ge | `fit_calibrate.py`, `sha256`, `laya_gate.calibration_sha`                                                | Allineare il contratto dell'artefatto di calibrazione tra generatore e | open, new                                             |
| N70 | agent | hal_system1   | HT-081 | Registrare i tool `laya_bake_*` (hal_system1 `T-7C15E`: `lay | `laya_bake_*`, `T-7C15E`, `laya_bake_status`                                                             | Registrare i tool `laya_bake_*` (hal_system1 `T-7C15E`                 | open, new                                             |
| N37 | human | gateway       | HT-032 | Sezione Environment nella skill laya canonica: documentare i | `agents/project-skills/laya/SKILL.md`, `LAYA_CACHE_HIT_SLIM`, `LAYA_SINGLE_FLIGHT`                       | riga Environment (verificato: assente)                                 | carry rv1212                                          |
| N39 | human | a-agentzero   | HT-053 | Promuovere in `a-agentzero/learn/references/tool-pitfalls.md | `a-agentzero/learn/references/tool-pitfalls.md`, `product/session-learnings.md`, `harness-hal-translate` | variante «troncamento multibyte + asserzioni ereditate post-compattazi | carry rv1212                                          |
| N41 | human | a-knowledge   | HT-023 | Certificare (o potare) i Terms non certificati dei datasourc | `demo`, `knowledge`, `#human`                                                                            | decisione import pptx                                                  | carry rv1212                                          |
| N42 | human | gateway       | HT-049 | `/commit` senza guardia cache: `.gitignore` del gateway non  | `/commit`, `.gitignore`, `logs/`                                                                         | cache guards                                                           | carry rv1212                                          |
| N44 | human | gateway       | HT-037 | Adattare il workflow `doc-coauthoring` (Anthropic: Context → | `doc-coauthoring`, `a-copywriter`, `#human`                                                              | package_skill (+.zip versionato), gate 7                               | carry rv1212                                          |
| N47 | human | a-knowledge   | HT-036 | Integrare la metodologia di `skill-creator` (Anthropic skill | `skill-creator`, `quick_validate`, `#human`                                                              | coverage PDF → gate 4                                                  | carry rv1212                                          |
| N49 | human | gateway       | HT-039 | discernment-nudge: adattare il pattern di riesame (2-3 doman | `T2-24`, `nudge_candidate`, `#human`                                                                     | consegna in `0366ae0`; resta verifica/chiusura con `/todo`             | carry rv1212                                          |
| N50 | human | gateway       | HT-042 | Conformità al formato Agent Skills (agentskills.io): regole  | `#human`                                                                                                 | contract test MCP                                                      | carry rv1212                                          |
| N51 | human | gateway       | HT-005 | Gold set etichettato per l'eval raw di Laya (~200 casi/famig | `#human`                                                                                                 | gold set                                                               | carry rv1212                                          |
| N52 | human | gateway       | HT-011 | Adozione delle soglie System 1 proposte da `HT-010` (ricalib | `laya_gate`, `#human`                                                                                    | binding soglie + changelog                                             | carry rv1212                                          |
| N53 | human | L0 tool       | HT-054 | Pool audio-avanzato + pattern "cookbook" per il canone (orig | `SL-1207-05`, `SL-1209-05`, `llms.txt`                                                                   | lock/rollback/reconcile op2                                            | carry rv1212                                          |
| N61 | human | hal_system1   | HT-065 | Armare la lane vLLM self-hosted (`Qwen/Qwen4-35B-A3B-FP8`):  | `Qwen/Qwen4-35B-A3B-FP8`, `docs/28_lane_vllm.md`, `VLLM_BASE_URL`                                        | Armare la lane vLLM self-hosted (`Qwen/Qwen4-35B-A3B-FP8`)             | open, new                                             |
| N64 | human | hal_system1   | HT-070 | [docs] Canone: sezione «Fit + Calibrate» nella skill `laya`  | `laya`, `calibrated_set`, `noul`                                                                         | [docs] Canone                                                          | open, new                                             |
| N65 | human | a-b2b         | HT-071 | a-b2b enrichment — testa ICP fitata (docs/35 §3.5): PCA+logr | `#human`, `#continuos-fit`                                                                               | a-b2b enrichment — testa ICP fitata (docs/35 §3                        | open, new                                             |
| N66 | human | hal_memory    | HT-072 | hal_memory — calibrazione recall lato caller (docs/35 §3.6): | `hindsightai/hindsight`, `docs/mcp-endpoints.json`, `retain`                                             | hal_memory — calibrazione recall lato caller (docs/35 §3               | open, new                                             |
| N68 | human | hal_vegaml    | HT-076 | Fence consumer dopo la skill canonica `vegaml` 1.0.0: il dry | `vegaml`, `python3 agents/scripts/hal-contract.py`, `fence refresh`                                      | Fence consumer dopo la skill canonica `vegaml` 1                       | open, new                                             |
| N71 | human | hal_system1   | HT-082 | [docs] `docs/37` + tassonomia canonica «dove scrivere una sk | `docs/37`, `laya`, `/version`                                                                            | [docs] `docs/37` + tassonomia canonica «dove scrivere una skill»       | open, new                                             |
| N72 | human | hal_system1   | HT-083 | [human] Ricalibrazione T-73140 post-bake (`laya_gate.py`): r | `laya_gate.py`, `T-C4B17`                                                                                | [human] Ricalibrazione T-73140 post-bake (`laya_gate                   | open, new                                             |

```mermaid
flowchart TD
  ROOT[rv 2026-12-13 · 35 nodi · sorgente ToDo.md c4c4f229] --> G1
  subgraph G1[P0/P1 — 3 nodi, primo gate]
    N57[HT-062 `agent-todo.py` (L0) non conos]
    N58[HT-063 Riesaminare disponibilità `qwe]
    N59[HT-077 Gate della bake nei pesi (arti]
  end
  G1 --> G2
  subgraph G2[agent P2 — 14 nodi]
    N38[HT-052]
    N40[HT-033]
    N43[HT-043]
    N45[HT-040]
    N46[HT-041]
    N48[HT-056]
    N54[HT-055]
    N56[HT-038]
    N60[HT-064]
    N62[HT-057]
    N63[HT-058]
    N67[HT-075]
    N69[HT-078]
    N70[HT-081]
  end
  G2 -. gate umano .-> G3
  subgraph G3[human P2 — 18 nodi]
    N37[HT-032]
    N39[HT-053]
    N41[HT-023]
    N42[HT-049]
    N44[HT-037]
    N47[HT-036]
    N49[HT-039]
    N50[HT-042]
    N51[HT-005]
    N52[HT-011]
    N53[HT-054]
    N61[HT-065]
    N64[HT-070]
    N65[HT-071]
    N66[HT-072]
    N68[HT-076]
    N71[HT-082]
    N72[HT-083]
  end
```

- **next**: **N57** — `/cycle` su G1 (HT-062, HT-063, HT-077)
- **poi**: chain agent P2 in G2 (bake→gate HT-077, allineamento HT-078, registro laya_bake HT-081, osservabilità HT-075, fence HT-076…)
- **Termination**: rigenerare il graph a ogni flush di ToDo.md o chiusura di ≥3 nodi; stop quando G1 vuoto
- **Error triage**: recuperabile = gate rosso post-nodo (fix nello slice); hard blocker = working tree sporco non committato na il graph (→ `/commit` prima)

---

## rv 2026-12-14 — 31 voci aperte (14 agent + 17 human): refresh da ToDo.md; 31 carry rv1213, 0 nuovi, chiusi da rv1213: HT-053, HT-055, HT-057, HT-058

- **Sorgente**: `ToDo.md` (md5 f7231f0c)
- **Metodo**: `/graph -y ToDo.md` — rigenerato da `.gen_rv1214.py`, idempotente
- **Delta vs rv 2026-12-13**: −4 chiusi (HT-053, HT-055, HT-057, HT-058), +0 nuovi
- **P1**: HT-062, HT-063, HT-077
- **Carry**: ID rv1213 stabili per hash; i nodi rv1212 restano storici
- **Umano**: nodi `#human` fuori lane agent (bake, infrastrutture, tag)
- **Gate di consegna**: rigenerazione sola di `product/state/*` senza toccare codice → gate: `make -C agents pre-commit`

| id  | tipo  | owner         | HT     | bc                                         | files (≤4)                                                   | acceptance (sintesi; body in ToDo.md)                                  | stato              |
| --- | ----- | ------------- | ------ | ------------------------------------------ | ------------------------------------------------------------ | ---------------------------------------------------------------------- | ------------------ |
| N37 | human | gateway       | HT-032 | Sezione Environment nella skill laya canon | `agents/project-skills/laya/SKILL.md`, `LAYA_CACHE_HIT_SLIM` | riga Environment (verificato: assente)                                 | open, carry rv1213 |
| N38 | agent | gateway       | HT-052 | Presa worktree a zero rumore: autostash da | `.wt/snap`                                                   | stash/pop + snap (verificato: 0 occorrenze stash)                      | open, carry rv1213 |
| N40 | agent | hal_system1   | HT-033 | System 1 giudica male i commit di skill: g | `feat`, `.agents/skills/**`, `#cycle`                        | soglia/kill criterion n≥150                                            | open, carry rv1213 |
| N41 | human | a-knowledge   | HT-023 | Certificare (o potare) i Terms non certifi | `demo`, `knowledge`, `#human`                                | decisione import pptx                                                  | open, carry rv1213 |
| N42 | human | gateway       | HT-049 | `/commit` senza guardia cache: `.gitignore | `/commit`, `.gitignore`, `logs/`                             | cache guards                                                           | open, carry rv1213 |
| N43 | agent | gateway       | HT-043 | Vendorizzare la libreria reference `claude | `claude-api/shared/`, `#docs`                                | gate spec ↔ pytest allineati                                           | open, carry rv1213 |
| N44 | human | gateway       | HT-037 | Adattare il workflow `doc-coauthoring` (An | `doc-coauthoring`, `a-copywriter`, `#human`                  | package_skill (+.zip versionato), gate 7                               | open, carry rv1213 |
| N45 | agent | a-knowledge   | HT-040 | pack documenti ufficio (pdf/docx/xlsx/pptx | `#cycle`                                                     | ingest OOXML                                                           | open, carry rv1213 |
| N46 | agent | gateway       | HT-041 | frontend-design + theme-factory in a-desig | `agents/a-design/uiux`, `.cursor/chart-styles/`, `#docs`     | soglie + 1 eval scenario                                               | open, carry rv1213 |
| N47 | human | a-knowledge   | HT-036 | Integrare la metodologia di `skill-creator | `skill-creator`, `quick_validate`, `#human`                  | coverage PDF → gate 4                                                  | open, carry rv1213 |
| N48 | agent | hal_mcp_tools | HT-056 | Residui umani dell’integrazione CLI-Anythi | `hal_mcp_tools`, `MT-09`, `a-agentzero-1.20.0`               | spec MCP: scope tool, purpose, subprocess (gate human /cycle)          | open, carry rv1213 |
| N49 | human | gateway       | HT-039 | discernment-nudge: adattare il pattern di  | `T2-24`, `nudge_candidate`, `#human`                         | consegna in `0366ae0`; resta verifica/chiusura con `/todo`             | open, carry rv1213 |
| N50 | human | gateway       | HT-042 | Conformità al formato Agent Skills (agents | `#human`                                                     | contract test MCP                                                      | open, carry rv1213 |
| N51 | human | gateway       | HT-005 | Gold set etichettato per l'eval raw di Lay | `#human`                                                     | gold set                                                               | open, carry rv1213 |
| N52 | human | gateway       | HT-011 | Adozione delle soglie System 1 proposte da | `laya_gate`, `#human`                                        | binding soglie + changelog                                             | open, carry rv1213 |
| N53 | human | L0 tool       | HT-054 | Pool audio-avanzato + pattern "cookbook" p | `SL-1207-05`, `SL-1209-05`, `llms.txt`                       | lock/rollback/reconcile op2                                            | open, carry rv1213 |
| N56 | agent | gateway       | HT-038 | mcp-builder nel canone: portare `reference | `reference/mcp_best_practices.md`, `reference/evaluation.md` | reference Anthropic vendorate + licenza + puntatore da `docs/mcp-http. | open, carry rv1213 |
| N57 | agent | L0 tool       | HT-062 | `agent-todo.py` (L0) non conosce i tag a s | `agent-todo.py`, `make_entry`, `re.findall(r"`               | `agent-todo                                                            | open, carry rv1213 |
| N58 | agent | hal_system1   | HT-063 | Riesaminare disponibilità `qwen4-35b-a3b`  | `qwen4-35b-a3b`, `model_not_found`, `model-prices.md`        | Riesaminare disponibilità `qwen4-35b-a3b` su token plan e orcarouter e | open, carry rv1213 |
| N59 | agent | hal_system1   | HT-077 | Gate della bake nei pesi (articolo embeddi | `T-B4C0D`, `make check-laya-bake`, `LAYA_BAKE_TRUSTED_KEYS`  | Gate della bake nei pesi (articolo embedding                           | open, carry rv1213 |
| N60 | agent | gateway       | HT-064 | `/var/www/hal_system2/scripts/update_model | `/var/www/hal_system2/scripts/update_models.py --apply`, `~/ | `/var/www/hal_system2/scripts/update_models                            | open, carry rv1213 |
| N61 | human | hal_system1   | HT-065 | Armare la lane vLLM self-hosted (`Qwen/Qwe | `Qwen/Qwen4-35B-A3B-FP8`, `docs/28_lane_vllm.md`, `VLLM_BASE | Armare la lane vLLM self-hosted (`Qwen/Qwen4-35B-A3B-FP8`)             | open, carry rv1213 |
| N64 | human | hal_system1   | HT-070 | [docs] Canone: sezione «Fit + Calibrate» n | `laya`, `calibrated_set`, `noul`                             | [docs] Canone                                                          | open, carry rv1213 |
| N65 | human | a-b2b         | HT-071 | a-b2b enrichment — testa ICP fitata (docs/ | `#human`, `#continuos-fit`                                   | a-b2b enrichment — testa ICP fitata (docs/35 §3                        | open, carry rv1213 |
| N66 | human | hal_memory    | HT-072 | hal_memory — calibrazione recall lato call | `hindsightai/hindsight`, `docs/mcp-endpoints.json`, `retain` | hal_memory — calibrazione recall lato caller (docs/35 §3               | open, carry rv1213 |
| N67 | agent | hal_system1   | HT-075 | Osservazione continua della scala System 1 | `make mcp-report`, `telemetry-report`, `hal_vegaml`          | Osservazione continua della scala System 1                             | open, carry rv1213 |
| N68 | human | hal_vegaml    | HT-076 | Fence consumer dopo la skill canonica `veg | `vegaml`, `python3 agents/scripts/hal-contract.py`, `fence r | Fence consumer dopo la skill canonica `vegaml` 1                       | open, carry rv1213 |
| N69 | agent | hal_system1   | HT-078 | Allineare il contratto dell'artefatto di c | `fit_calibrate.py`, `sha256`, `laya_gate.calibration_sha`    | Allineare il contratto dell'artefatto di calibrazione tra generatore e | open, carry rv1213 |
| N70 | agent | hal_system1   | HT-081 | Registrare i tool `laya_bake_*` (hal_syste | `laya_bake_*`, `T-7C15E`, `laya_bake_status`                 | Registrare i tool `laya_bake_*` (hal_system1 `T-7C15E`                 | open, carry rv1213 |
| N71 | human | hal_system1   | HT-082 | [docs] `docs/37` + tassonomia canonica «do | `docs/37`, `laya`, `/version`                                | [docs] `docs/37` + tassonomia canonica «dove scrivere una skill»       | open, carry rv1213 |
| N72 | human | hal_system1   | HT-083 | [human] Ricalibrazione T-73140 post-bake ( | `laya_gate.py`, `T-C4B17`                                    | [human] Ricalibrazione T-73140 post-bake (`laya_gate                   | open, carry rv1213 |

```mermaid
flowchart TD
    ROOT["rv 2026-12-14 — 31 nodi aperti (md5 ToDo f7231f0c)"] --> G1
    subgraph G1["P1 — gate del ciclo"]
        N57["HT-062 · `agent-todo.py` (L0) non conosce"]
        N58["HT-063 · Riesaminare disponibilità `qwen4"]
        N59["HT-077 · Gate della bake nei pesi (artico"]
    end
    subgraph G2["P2 agent"]
        N38["HT-052"]
        N40["HT-033"]
        N43["HT-043"]
        N45["HT-040"]
        N46["HT-041"]
        N48["HT-056"]
        N56["HT-038"]
        N60["HT-064"]
        N67["HT-075"]
        N69["HT-078"]
        N70["HT-081"]
    end
    subgraph G3["P2 human"]
        N37["HT-032"]
        N41["HT-023"]
        N42["HT-049"]
        N44["HT-037"]
        N47["HT-036"]
        N49["HT-039"]
        N50["HT-042"]
        N51["HT-005"]
        N52["HT-011"]
        N53["HT-054"]
        N61["HT-065"]
        N64["HT-070"]
        N65["HT-071"]
        N66["HT-072"]
        N68["HT-076"]
        N71["HT-082"]
        N72["HT-083"]
    end
    G1 --> G2
    G2 -.-> G3
```

- **next**: N57 — HT-062
- **Termination**: tutte le chiuse al prossimo refresh, o `next` assente
- **Error triage**: recuperabile = gate rosso post-nodo (fix nello slice); hard blocker = working tree non committato prima di /graph (nuovo ciclo)

## rv 2026-12-16 — 31 voci aperte (14 agent + 17 human): refresh da ToDo.md; 30 carry rv1214, 1 nuovo (HT-086), chiusi da rv1214: HT-062

- **Sorgente**: `ToDo.md` (md5 3daa94b5, 31 `- [ ]` HT) + `CHANGELOG.md` (chiusure post-rv1214: HT-062 fix tag/Esito `0108ce7`; HT-084/HT-085 facade System 1 chiuse senza carta in rv, tracciate in CHANGELOG `aa25b4c`/`b3a0761`)
- **Metodo**: parsing riga-per-riga delle carte aperte, script `.gen_rv1216.py` (idempotente); append-only, rv precedenti intatte; celle senza pipe grezzi, 9 pipe per riga verificati in generazione
- **P1**: HT-063 (riesame qwen4-35b-a3b), HT-077 (gate bake nei pesi) — 2 carte

| id  | tipo  | owner         | HT     | bc                                                                                            | files (≤4)                                                   | acceptance (sintesi; body in ToDo.md)                                                          | stato                                                                        |
| --- | ----- | ------------- | ------ | --------------------------------------------------------------------------------------------- | ------------------------------------------------------------ | ---------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| N37 | human | gateway       | HT-032 | Sezione Environment nella skill laya canon                                                    | `agents/project-skills/laya/SKILL.md`, `LAYA_CACHE_HIT_SLIM` | riga Environment (verificato: assente)                                                         | open, carry rv1214                                                           |
| N38 | agent | gateway       | HT-052 | Presa worktree a zero rumore: autostash da                                                    | `.wt/snap`                                                   | stash/pop + snap (verificato: 0 occorrenze stash)                                              | closed 2026-12-16 /cycle N38 (drop stash PATCH-EQ, `.wt` rimossa)            |
| N40 | agent | hal_system1   | HT-033 | System 1 giudica male i commit di skill: g                                                    | `feat`, `.agents/skills/**`, `#cycle`                        | soglia/kill criterion n≥150                                                                    | carry — (a)(b)(c) fatte 2026-12-16; n=76<150, (d) attende ~74 voti           |
| N41 | human | a-knowledge   | HT-023 | Certificare (o potare) i Terms non certifi                                                    | `demo`, `knowledge`, `#human`                                | decisione import pptx                                                                          | open, carry rv1214                                                           |
| N42 | human | gateway       | HT-049 | `/commit` senza guardia cache: `.gitignore                                                    | `/commit`, `.gitignore`, `logs/`                             | cache guards                                                                                   | open, carry rv1214                                                           |
| N43 | agent | gateway       | HT-043 | Vendorizzare la libreria reference `claude                                                    | `claude-api/shared/`, `#docs`                                | gate spec ↔ pytest allineati                                                                   | open, closed 2026-12-16 /cycle N43 (llm-ops vendor, gate 5/5)                |
| N44 | human | gateway       | HT-037 | Adattare il workflow `doc-coauthoring` (An                                                    | `doc-coauthoring`, `a-copywriter`, `#human`                  | package_skill (+.zip versionato), gate 7                                                       | open, carry rv1214                                                           |
| N45 | agent | a-knowledge   | HT-040 | pack documenti ufficio (pdf/docx/xlsx/pptx                                                    | `#cycle`                                                     | ingest OOXML                                                                                   | open, carry rv1214                                                           |
| N46 | agent | gateway       | HT-041 | frontend-design + theme-factory in a-desig                                                    | `agents/a-design/uiux`, `.cursor/chart-styles/`, `#docs`     | soglie + 1 eval scenario                                                                       | open, carry rv1214                                                           |
| N47 | human | a-knowledge   | HT-036 | Integrare la metodologia di `skill-creator                                                    | `skill-creator`, `quick_validate`, `#human`                  | coverage PDF → gate 4                                                                          | open, carry rv1214                                                           |
| N48 | agent | hal_mcp_tools | HT-056 | Residui umani dell’integrazione CLI-Anythi                                                    | `hal_mcp_tools`, `MT-09`, `a-agentzero-1.20.0`               | spec MCP: scope tool, purpose, subprocess (gate human /cycle)                                  | open, carry rv1214                                                           |
| N49 | human | gateway       | HT-039 | discernment-nudge: adattare il pattern di                                                     | `T2-24`, `nudge_candidate`, `#human`                         | consegna in `0366ae0`; resta verifica/chiusura con `/todo`                                     | open, carry rv1214                                                           |
| N50 | human | gateway       | HT-042 | Conformità al formato Agent Skills (agents                                                    | `#human`                                                     | contract test MCP                                                                              | open, carry rv1214                                                           |
| N51 | human | gateway       | HT-005 | Gold set etichettato per l'eval raw di Lay                                                    | `#human`                                                     | gold set                                                                                       | open, carry rv1214                                                           |
| N52 | human | gateway       | HT-011 | Adozione delle soglie System 1 proposte da                                                    | `laya_gate`, `#human`                                        | binding soglie + changelog                                                                     | open, carry rv1214                                                           |
| N53 | human | L0 tool       | HT-054 | Pool audio-avanzato + pattern "cookbook" p                                                    | `SL-1207-05`, `SL-1209-05`, `llms.txt`                       | lock/rollback/reconcile op2                                                                    | open, carry rv1214                                                           |
| N56 | agent | gateway       | HT-038 | mcp-builder nel canone: portare `reference                                                    | `reference/mcp_best_practices.md`, `reference/evaluation.md` | reference Anthropic vendorate + licenza + puntatore da `docs/mcp-http.                         | closed 2026-12-16 /cycle N56 (tool-eval card mcp-builder, pin, pointer, §10) |
| N58 | agent | hal_system1   | HT-063 | Riesaminare disponibilità `qwen4-35b-a3b`                                                     | `qwen4-35b-a3b`, `model_not_found`, `model-prices.md`        | Riesaminare disponibilità `qwen4-35b-a3b` su token plan e orcarouter e                         | open, carry rv1214                                                           |
| N59 | agent | hal_system1   | HT-077 | Gate della bake nei pesi (articolo embeddi                                                    | `T-B4C0D`, `make check-laya-bake`, `LAYA_BAKE_TRUSTED_KEYS`  | Gate della bake nei pesi (articolo embedding                                                   | open, carry rv1214                                                           |
| N60 | agent | gateway       | HT-064 | `/var/www/hal_system2/scripts/update_model                                                    | `/var/www/hal_system2/scripts/update_models.py --apply`, `~/ | `/var/www/hal_system2/scripts/update_models                                                    | open, carry rv1214                                                           |
| N61 | human | hal_system1   | HT-065 | Armare la lane vLLM self-hosted (`Qwen/Qwe                                                    | `Qwen/Qwen4-35B-A3B-FP8`, `docs/28_lane_vllm.md`, `VLLM_BASE | Armare la lane vLLM self-hosted (`Qwen/Qwen4-35B-A3B-FP8`)                                     | open, carry rv1214                                                           |
| N64 | human | hal_system1   | HT-070 | [docs] Canone: sezione «Fit + Calibrate» n                                                    | `laya`, `calibrated_set`, `noul`                             | [docs] Canone                                                                                  | open, carry rv1214                                                           |
| N65 | human | a-b2b         | HT-071 | a-b2b enrichment — testa ICP fitata (docs/                                                    | `#human`, `#continuos-fit`                                   | a-b2b enrichment — testa ICP fitata (docs/35 §3                                                | open, carry rv1214                                                           |
| N66 | human | hal_memory    | HT-072 | hal_memory — calibrazione recall lato call                                                    | `hindsightai/hindsight`, `docs/mcp-endpoints.json`, `retain` | hal_memory — calibrazione recall lato caller (docs/35 §3                                       | open, carry rv1214                                                           |
| N67 | agent | hal_system1   | HT-075 | Osservazione continua della scala System 1                                                    | `make mcp-report`, `telemetry-report`, `hal_vegaml`          | Osservazione continua della scala System 1                                                     | open, carry rv1214                                                           |
| N68 | human | hal_vegaml    | HT-076 | Fence consumer dopo la skill canonica `veg                                                    | `vegaml`, `python3 agents/scripts/hal-contract.py`, `fence r | Fence consumer dopo la skill canonica `vegaml` 1                                               | open, carry rv1214                                                           |
| N69 | agent | hal_system1   | HT-078 | Allineare il contratto dell'artefatto di c                                                    | `fit_calibrate.py`, `sha256`, `laya_gate.calibration_sha`    | Allineare il contratto dell'artefatto di calibrazione tra generatore e                         | open, carry rv1214                                                           |
| N70 | agent | hal_system1   | HT-081 | Registrare i tool `laya_bake_*` (hal_syste                                                    | `laya_bake_*`, `T-7C15E`, `laya_bake_status`                 | Registrare i tool `laya_bake_*` (hal_system1 `T-7C15E`                                         | open, carry rv1214                                                           |
| N71 | human | hal_system1   | HT-082 | [docs] `docs/37` + tassonomia canonica «do                                                    | `docs/37`, `laya`, `/version`                                | [docs] `docs/37` + tassonomia canonica «dove scrivere una skill»                               | open, carry rv1214                                                           |
| N72 | human | hal_system1   | HT-083 | [human] Ricalibrazione T-73140 post-bake (                                                    | `laya_gate.py`, `T-C4B17`                                    | [human] Ricalibrazione T-73140 post-bake (`laya_gate                                           | open, carry rv1214                                                           |
| N73 | agent | hal_system1   | HT-086 | vega_policy admin sul facade: auth/rate-limit sul percorso amministrativo (hidden ≠ protetto) | `docs/mcp-http.md`, `mcp_registry.py`, FACADE_BACKENDS       | auth/rate-limit effettivo + test 401/429 + nota in docs/mcp-http.md (sintesi; body in ToDo.md) | open, nuovo rv1216                                                           |

```mermaid
flowchart TD
    ROOT["rv 2026-12-16 — 31 nodi aperti (md5 ToDo 3daa94b5)"] --> G1
    subgraph G1["P1 — gate del ciclo"]
        N58["HT-063 · Riesaminare disponibilità `qwen4-3"]
        N59["HT-077 · Gate della bake nei pesi (articolo"]
    end
    subgraph G2["P2 agent"]
        N38["HT-052"]
        N40["HT-033"]
        N43["HT-043"]
        N45["HT-040"]
        N46["HT-041"]
        N48["HT-056"]
        N56["HT-038"]
        N60["HT-064"]
        N67["HT-075"]
        N69["HT-078"]
        N70["HT-081"]
        N73["HT-086"]
    end
    subgraph G3["P2 human"]
        N37["HT-032"]
        N41["HT-023"]
        N42["HT-049"]
        N44["HT-037"]
        N47["HT-036"]
        N49["HT-039"]
        N50["HT-042"]
        N51["HT-005"]
        N52["HT-011"]
        N53["HT-054"]
        N61["HT-065"]
        N64["HT-070"]
        N65["HT-071"]
        N66["HT-072"]
        N68["HT-076"]
        N71["HT-082"]
        N72["HT-083"]
    end
    G1 --> G2
    G2 -.-> G3
```

- **next**: N58 — HT-063 (P1; gate = riesame disponibilità esterno)
- **Termination**: tutte le chiuse al prossimo refresh, o `next` assente
- **Error triage**: recuperabile = gate rosso post-nodo (fix nello slice); hard blocker = working tree non committato prima di /graph (nuovo ciclo)

## rv 2026-12-17 — 28 voci aperte (11 agent + 17 human): refresh da ToDo.md; 28 carry rv1216, 2 nuovi (HT-087, HT-088), chiusi da rv1216: HT-052, HT-038, HT-043 — chiusa in-cycle 2026-12-17: N48/HT-056 (tag 1.20.0/1.12.0 pushati).

- **Sorgente**: `ToDo.md` (md5 8c17107a, 30 `- [ ]` HT; HT-087 aggiunta da sessione parallela `3be77d6`, HT-088 da /cycle N56 in-sessione) + chiusure rv1216: HT-052 `1c8089f`, HT-043 `e0db22f`, HT-038 `519f6fd`
- **Metodo**: parsing riga-per-riga delle carte aperte, append-only (rv precedenti intatte); celle senza pipe grezzi, 9 pipe per riga verificati in generazione
- **P1**: HT-063 (riesame qwen4-35b-a3b, gate esterno), HT-077 (gate bake nei pesi, worktree contention - ri-proba), HT-088 (test check_calibration rossi - azionabile ora) - 3 carte

| id  | tipo  | owner         | HT     | bc                                         | files (<=4)                                                  | acceptance (sintesi; body in ToDo.md)                                  | stato                                                                                                                                                                                                                                                                                                                                       |
| --- | ----- | ------------- | ------ | ------------------------------------------ | ------------------------------------------------------------ | ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| N37 | human | gateway       | HT-032 | Sezione Environment nella skill laya canon | `agents/project-skills/laya/SKILL.md`, `LAYA_CACHE_HIT_SLIM` | riga Environment (verificato: assente)                                 | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N40 | agent | hal_system1   | HT-033 | System 1 giudica male i commit di skill: g | `feat`, `.agents/skills/**`, `#cycle`                        | soglia/kill criterion n≥150                                            | carry — (a)(b)(c) fatte 2026-12-16; n=76<150, (d) attende ~74 voti                                                                                                                                                                                                                                                                          |
| N41 | human | a-knowledge   | HT-023 | Certificare (o potare) i Terms non certifi | `demo`, `knowledge`, `#human`                                | decisione import pptx                                                  | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N42 | human | gateway       | HT-049 | `/commit` senza guardia cache: `.gitignore | `/commit`, `.gitignore`, `logs/`                             | cache guards                                                           | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N44 | human | gateway       | HT-037 | Adattare il workflow `doc-coauthoring` (An | `doc-coauthoring`, `a-copywriter`, `#human`                  | package_skill (+.zip versionato), gate 7                               | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N45 | agent | a-knowledge   | HT-040 | pack documenti ufficio (pdf/docx/xlsx/pptx | `#cycle`                                                     | ingest OOXML                                                           | closed 2026-12-17 /graph -y da n45 (slice 1 dispatch fix `mode=`+bs4 in `scripts/extract.py`; slice 2 estrattori OOXML xlsx/pptx + reference `office-pack.md`, a-knowledge 1.3.5, test `test_extract_dispatch_n45` 6/6)                                                                                                                     |
| N46 | agent | gateway       | HT-041 | frontend-design + theme-factory in a-desig | `agents/a-design/uiux`, `.cursor/chart-styles/`, `#docs`     | soglie + 1 eval scenario                                               | closed 2026-12-17 /graph -y da n45: anti-slop in `uiux/references/distinctive-aesthetics.md` +24 (uiux 1.3.0), «temi come dati»+showcase in charts 1.4.0, illustrator 1.7.0 (cicala via `build_prompt`, prompt 1141 char, solo colori da file); showcase svg offline 7 colori/0 fuori stile; immagine bloccata da `LLM_MODEL_IMAGE` assente |
| N47 | human | a-knowledge   | HT-036 | Integrare la metodologia di `skill-creator | `skill-creator`, `quick_validate`, `#human`                  | coverage PDF → gate 4                                                  | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N48 | agent | hal_mcp_tools | HT-056 | Residui umani dell’integrazione CLI-Anythi | `hal_mcp_tools`, `MT-09`, `a-agentzero-1.20.0`               | spec MCP: scope tool, purpose, subprocess (gate human /cycle)          | done 2026-12-17 (tag pushati)                                                                                                                                                                                                                                                                                                               |
| N49 | human | gateway       | HT-039 | discernment-nudge: adattare il pattern di  | `T2-24`, `nudge_candidate`, `#human`                         | consegna in `0366ae0`; resta verifica/chiusura con `/todo`             | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N50 | human | gateway       | HT-042 | Conformità al formato Agent Skills (agents | `#human`                                                     | contract test MCP                                                      | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N51 | human | gateway       | HT-005 | Gold set etichettato per l'eval raw di Lay | `#human`                                                     | gold set                                                               | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N52 | human | gateway       | HT-011 | Adozione delle soglie System 1 proposte da | `laya_gate`, `#human`                                        | binding soglie + changelog                                             | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N53 | human | L0 tool       | HT-054 | Pool audio-avanzato + pattern "cookbook" p | `SL-1207-05`, `SL-1209-05`, `llms.txt`                       | lock/rollback/reconcile op2                                            | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N58 | agent | hal_system1   | HT-063 | Riesaminare disponibilità `qwen4-35b-a3b`  | `qwen4-35b-a3b`, `model_not_found`, `model-prices.md`        | Riesaminare disponibilità `qwen4-35b-a3b` su token plan e orcarouter e | open, carry rv1216                                                                                                                                                                                                                                                                                                                          |
| N59 | agent | hal_system1   | HT-077 | Gate della bake nei pesi (articolo embeddi | `T-B4C0D`, `make check-laya-bake`, `LAYA_BAKE_TRUSTED_KEYS`  | Gate della bake nei pesi (articolo embedding                           | open, gate-only (shadow) — strict dopo N76                                                                                                                                                                                                                                                                                                  |

| N60 | agent | gateway | HT-064 | `/var/www/hal_system2/scripts/update_model | `/var/www/hal_system2/scripts/update_models.py --apply`, `~/ | `/var/www/hal_system2/scripts/update_models | closed 2026-12-17 /graph -y (anchor patch del blocco System2 in update_models.py, commenti JSONC preservati; hal_system2 730adb5, test 4/4 + suite 1148 pass; e2e su copia settings reale: byte-identici i blocchi fuori anchor) |
| N61 | human | hal_system1 | HT-065 | Armare la lane vLLM self-hosted (`Qwen/Qwe | `Qwen/Qwen4-35B-A3B-FP8`, `docs/28_lane_vllm.md`, `VLLM_BASE | Armare la lane vLLM self-hosted (`Qwen/Qwen4-35B-A3B-FP8`) | open, carry rv1216 |
| N64 | human | hal_system1 | HT-070 | [docs] Canone: sezione «Fit + Calibrate» n | `laya`, `calibrated_set`, `noul`| [docs] Canone | open, carry rv1216 |
| N65 | human | a-b2b | HT-071 | a-b2b enrichment — testa ICP fitata (docs/ |`#human`, `#continuos-fit`| a-b2b enrichment — testa ICP fitata (docs/35 §3 | open, carry rv1216 |
| N66 | human | hal_memory | HT-072 | hal_memory — calibrazione recall lato call |`hindsightai/hindsight`, `docs/mcp-endpoints.json`, `retain`| hal_memory — calibrazione recall lato caller (docs/35 §3 | open, carry rv1216 |
| N67 | agent | hal_system1 | HT-075 | Osservazione continua della scala System 1 |`make mcp-report`, `telemetry-report`, `hal_vegaml`| Osservazione continua della scala System 1 | open, carry rv1216 |
| N68 | human | hal_vegaml | HT-076 | Fence consumer dopo la skill canonica`veg | `vegaml`, `python3 agents/scripts/hal-contract.py`, `fence r | Fence consumer dopo la skill canonica `vegaml`1 | open, carry rv1216 |
| N69 | agent | hal_system1 | HT-078 | Allineare il contratto dell'artefatto di c |`fit_calibrate.py`, `sha256`, `laya_gate.calibration_sha`| Allineare il contratto dell'artefatto di calibrazione tra generatore e | open, carry rv1216 |
| N70 | agent | hal_system1 | HT-081 | Registrare i tool`laya_bake__`(hal_syste |`laya_bake__`, `T-7C15E`, `laya_bake_status`| Registrare i tool`laya_bake_*`(hal_system1`T-7C15E`| open, carry rv1216 |
| N71 | human | hal_system1 | HT-082 | [docs]`docs/37`+ tassonomia canonica «do |`docs/37`, `laya`, `/version`| [docs]`docs/37`+ tassonomia canonica «dove scrivere una skill» | open, carry rv1216 |
| N72 | human | hal_system1 | HT-083 | [human] Ricalibrazione T-73140 post-bake ( |`laya_gate.py`, `T-C4B17` | [human] Ricalibrazione T-73140 post-bake (`laya_gate | open, carry rv1216 |
| N73 | agent | hal_system1 | HT-086 | vega_policy admin sul facade: auth/rate-limit sul percorso amministrativo (hidden ≠ protetto) | `docs/mcp-http.md`, `mcp_registry.py`, FACADE_BACKENDS | auth/rate-limit effettivo + test 401/429 + nota in docs/mcp-http.md (sintesi; body in ToDo.md) | open, carry rv1216 |
| N74 | agent | hal_system1 | HT-087 | Producer del campo offbank nel blocco vega | `mcp_laya.py`, `VEGA_LADDER`, `decision.block` | offbank:true sulle decisioni fuori bank + test (sintesi; body in ToDo.md) | closed 2026-12-17 /graph -y (offbank in laya_bank.py/router.py + test_laya_bank 3/3, hal_system1 293de41) |
| N75 | agent | gateway | HT-088 | Test check_calibration rossi dopo esclusione META_KEYS nel | `tests/test_check_calibration.py`, `laya_gate.py`, `fit_calibrate.py` | 4 test verdi senza indebolire il gate (sintesi; body in ToDo.md) | closed 2026-12-17 /cycle N75 (fixture allineata al contratto sha canonico; 574 OK, gate reale rc=0) |
| N76 | agent | hal_system1 | HT-089 | Producer manifest bake: signature ed25519 + `template_hash/kl/ece/n_decision` nella voce bake | `worker.py`, `LAYA_BAKE_TRUSTED_KEYS`, `services/sthiti/tests/` | gate strict verde su fixture firmata; entry storica tollerata in shadow (sintesi; body in ToDo.md) | open, nuovo rv1217 |

```mermaid
flowchart TD
    ROOT["rv 2026-12-17 - 30 nodi aperti (md5 ToDo 8c17107a)"] --> G1
    subgraph G1["P1 - gate del ciclo"]
        N58["HT-063"]
        N59["HT-077"]
        N75["HT-088"]
    end
    subgraph G2["P2 agent"]
        N40["HT-033"]
        N45["HT-040"]
        N46["HT-041"]
        N48["HT-056"]
        N60["HT-064"]
        N67["HT-075"]
        N69["HT-078"]
        N70["HT-081"]
        N73["HT-086"]
        N74["HT-087"]
        N76["HT-089"]
    end
    subgraph G3["P2 human"]
        N37["HT-032"]
        N41["HT-023"]
        N42["HT-049"]
        N44["HT-037"]
        N47["HT-036"]
        N49["HT-039"]
        N50["HT-042"]
        N51["HT-005"]
        N52["HT-011"]
        N53["HT-054"]
        N61["HT-065"]
        N64["HT-070"]
        N65["HT-071"]
        N66["HT-072"]
        N68["HT-076"]
        N71["HT-082"]
        N72["HT-083"]
    end
    G1 --> G2
    G2 -.-> G3
```

- **next**: N60 — HT-064 fix `update_models.py` (hal_system2); HT-077 (gate-only) e N76/HT-089
  (producer) restano aperti in hal_system1; N58 blocked (trigger), N73 aperto
  un fantasma di canale — l'hash non esiste in hal_gateway né in hal_system1
- **Termination**: tutte le chiuse al prossimo refresh, o `next` assente
- **Error triage**: recuperabile = gate rosso post-nodo (fix nello slice); hard blocker = working tree non committato prima di /graph (nuovo ciclo)

## rv 2026-12-18 — 16 voci aperte (3 agent + 13 human): refresh da ToDo.md; carry rv1217, 0 nuovi, chiuse da rv1217: HT-032, HT-040, HT-041, HT-049, HT-056, HT-064, HT-070, HT-075, HT-076, HT-077, HT-078, HT-086, HT-087, HT-088, HT-089

| id  | tipo  | owner       | HT     | bc                                         | files (<=4)                                                  | acceptance (sintesi; body in ToDo.md)                                  | stato                                                                                                                                                                                    |
| --- | ----- | ----------- | ------ | ------------------------------------------ | ------------------------------------------------------------ | ---------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| N58 | agent | hal_system1 | HT-063 | Riesaminare disponibilità `qwen4-35b-a3b`  | `qwen4-35b-a3b`, `model_not_found`, `model-prices.md`        | Riesaminare disponibilità `qwen4-35b-a3b` su token plan e orcarouter e | blocked (trigger esterno: disponibilità qwen4-35b-a3b)                                                                                                                                   |
| N61 | human | hal_system1 | HT-065 | Armare la lane vLLM self-hosted (`Qwen/Qwe | `Qwen/Qwen4-35B-A3B-FP8`, `docs/28_lane_vllm.md`, `VLLM_BASE | Armare la lane vLLM self-hosted (`Qwen/Qwen4-35B-A3B-FP8`)             | blocked (host GPU esterno ≥40GB)                                                                                                                                                         |
| N51 | human | gateway     | HT-005 | Gold set etichettato per l'eval raw di Lay | `#human`                                                     | gold set                                                               | blocked (~200 casi/famiglia da etichettare a mano)                                                                                                                                       |
| N52 | human | gateway     | HT-011 | Adozione delle soglie System 1 proposte da | `laya_gate`, `#human`                                        | binding soglie + changelog                                             | carry — dipende da HT-010; soglie calibrate ora nell'artefatto v1 (HT-078)                                                                                                               |
| N41 | human | a-knowledge | HT-023 | Certificare (o potare) i Terms non certifi | `demo`, `knowledge`, `#human`                                | decisione import pptx                                                  | decisione human: import potati vs integrazione demo                                                                                                                                      |
| N40 | agent | hal_system1 | HT-033 | System 1 giudica male i commit di skill: g | `feat`, `.agents/skills/**`, `#cycle`                        | soglia/kill criterion n≥150                                            | carry — (a)(b)(c) fatte, n=76<150; bande calibrate in `calibration-v1.json`                                                                                                              |
| N47 | human | a-knowledge | HT-036 | Integrare la metodologia di `skill-creator | `skill-creator`, `quick_validate`, `#human`                  | coverage PDF → gate 4                                                  | carry rv1217 (3 carte P1)                                                                                                                                                                |
| N44 | human | gateway     | HT-037 | Adattare il workflow `doc-coauthoring` (An | `doc-coauthoring`, `a-copywriter`, `#human`                  | package_skill (+.zip versionato), gate 7                               | carry rv1217                                                                                                                                                                             |
| N49 | human | gateway     | HT-039 | discernment-nudge: adattare il pattern di  | `T2-24`, `nudge_candidate`, `#human`                         | consegna in `0366ae0`; resta verifica/chiusura con `/todo`             | carry rv1217                                                                                                                                                                             |
| N53 | human | L0 tool     | HT-054 | Pool audio-avanzato + pattern "cookbook" p | `SL-1207-05`, `SL-1209-05`, `llms.txt`                       | lock/rollback/reconcile op2                                            | carry rv1216                                                                                                                                                                             |
| N67 | agent | hal_system1 | HT-075 | Osservazione continua della scala System 1 | `make mcp-report`, `telemetry-report`, `hal_vegaml`          | Osservazione continua della scala System 1                             | closed 2026-12-18: sezione `_vega_` in mcp-report (gateway) + `vega_routes` in telemetry-report (hal_system1 1318827); VEGA_LADDER_TIMEOUT 6s tarato, VEGA_BAND morto rimosso dal facade |
| N70 | agent | hal_system1 | HT-081 | Registrare i tool `laya_bake_*` (hal_syste | `laya_bake_*`, `T-7C15E`, `laya_bake_status`                 | Registrare i tool `laya_bake_*` (hal_system1 `T-7C15E`                 | blocked — prerequisito HT-077 ora soddisfatto (gate canone+mirror): trigger = bake vera con Δ>0 e kl/ece dal producer                                                                    |
| N71 | human | hal_system1 | HT-082 | [docs] `docs/37` + tassonomia canonica «do | `docs/37`, `laya`, `/version`                                | [docs] `docs/37` + tassonomia canonica «dove scrivere una skill»       | carry rv1217 human: docs/37 + tassonomia                                                                                                                                                 |
| N50 | human | gateway     | HT-042 | Conformità al formato Agent Skills (agents | `#human`                                                     | contract test MCP                                                      | open, carry rv1216                                                                                                                                                                       |
| N65 | human | a-b2b       | HT-071 | a-b2b enrichment — testa ICP fitata (docs/ | `#human`, `#continuos-fit`                                   | a-b2b enrichment — testa ICP fitata (docs/35 §3                        | open, carry rv1216                                                                                                                                                                       |
| N66 | human | hal_memory  | HT-072 | hal_memory — calibrazione recall lato call | `hindsightai/hindsight`, `docs/mcp-endpoints.json`, `retain` | hal_memory — calibrazione recall lato caller (docs/35 §3               | open, carry rv1216                                                                                                                                                                       |
| N72 | human | hal_system1 | HT-083 | [human] Ricalibrazione T-73140 post-bake ( | `laya_gate.py`, `T-C4B17`                                    | [human] Ricalibrazione T-73140 post-bake (`laya_gate                   | open, carry rv1216                                                                                                                                                                       |

```mermaid
graph TD
 subgraph G1["aperte rv1218"]
  N58["HT-063"] N61["HT-065"] N51["HT-005"] N52["HT-011"] N41["HT-023"] N40["HT-033"] N47["HT-036"] N44["HT-037"] N49["HT-039"] N53["HT-054"] N67["HT-075"] N70["HT-081"] N71["HT-082"] N50["HT-042"] N65["HT-071"] N66["HT-072"] N72["HT-083"]
 end
 G1 --> done([chiuse → CHANGELOG])
```

- **Chiusure di sessione (2026-12-18, thread HT-049/032/070/076/077/078/086/087/089)**: laya skill 2.4.1→2.5.1 (sezioni «Ambiente» + «Fit + Calibrate», HT-032/070); gate diff-sanity + `.gitignore` cache (HT-049); `hal-contract.py --apply` 14 fence + toth re-index (HT-076); `calibration-v1.json` rigenerato dal producer corrente, 1550 voti, T-CONS1 (HT-078); gate bake canone `scripts/check_laya_bake.py` strict/shadow + Makefile + mirror (HT-077); producer `laya_bake_*` con firma ed25519 in worker sthiti (HT-089); guardie admin `vega_policy` nel facade (HT-086); flag `vega.offbank` nella seconda opinione (HT-087). Suite: laya 557 verdi, unit gateway 574 verdi.
- **Igiene N61**: `check_secrets.py` esclude `.cache`/`.scratch` + pragma `hal-secret-ok` (3 test, 1291 file verdi); ruff pulito sui file toccati in sessione.
- **Delta sera (N63/HT-080 + follow-up)**: gate bake — le entry `forget` sono giudicate per firma+freschezza, non a metrici protette (invariantemente assenti nel produttore); dedup `campo-assente` per campo, `bank-mismatch` solo con hash non vuoto, riga `current` onesta in `--report`. Produttore (hal_system1 28f3e89): `_forget` firma l'entry e registra `template_hash` come la bake; mirror test gateway (forget firmata strict-verde / scoperta in shadow). Report reale: 1 WARN `legacy` (forget pre-HT-089, by design), exit 0. Ruff: `check_calibration.py` +x, noqa puliti, %-format → f-string. Commits gateway: 56872de → 00da8cd → e22d0ef.
- **Nuovi**: HT-042 conformità agentskills.io (human P2); HT-071 testa ICP fitata via MT-12 (agent, dato-dipendente); HT-072 hal_memory: repo sidecar inesistente (human); HT-083 ricalibrazione T-73140 post-bake (human, n≥300 canary).
- **Registrazioni**: HT-081 resta aperta ma il prerequisito meccanico (gate HT-077) ora esiste — trigger: bake vera con Δ>0 e kl/ece esposti. HT-075 diventa eseguibile: il facade aggrega i tool `vega_*` dal 2026-12-14, quindi `make mcp-report` può conteggiarli.
- **Delta notte (N62 follow-up — igiene working tree)**: `.gitignore` aveva pattern nudi `argparse/os/re/sys` (anti-PostScript del 0c7b442) che inghiottivano omonime directory reali → ancorati a `/` e `agents/` (e65dc28); rimossi 8 file PostScript da 12 MB travestiti da moduli Python. Lezione in `session-learnings.md` (sessione-todo-graph-learn-notturna) + OBSERVATIONS rigenerata.

- **Termination**: tutte le chiuse al prossimo refresh, o `next` assente.
- **Error triage**: recuperabile = gate rosso (rieseguire locale); non recuperabile = dipendenza assente.

- **Prossimo refresh**: carry rv1218 — 17 aperte (4 agent + 13 human); nuovi possibili da telemetria offbank/ladder (campo posato da HT-087, osservazione è HT-075).

## rv 2026-12-29 — 20 voci aperte (7 agent + 13 human): refresh da ToDo.md; carry rv1218 16/16, 0 chiuse, 4 nuovi — cluster #eval (HT-091, HT-097, HT-098, HT-099)

| id  | tipo  | owner       | HT     | bc                                             | files (<=4)                                                  | acceptance (sintesi; body in ToDo.md)                                                            | stato                                                                                             |
| --- | ----- | ----------- | ------ | ---------------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| N78 | agent | gateway     | HT-097 | EVAL spina dorsale: `make eval-suite` nel Mak  | `Makefile`, `benchmark/`, `#eval`                            | un solo gate CPU-only che aggrega gli eval sparsi, exit≠0 se un member è rosso                   | chiuso 2026-12-30 — suite verde 6 membri, eval-baseline.json, docs/39 (HT-097)                    |
| N79 | agent | gateway     | HT-098 | Risvegliare `SystemEvaluationEngine` (global_c | `global_config.py`, `replay`, `shadow`, `#eval`              | shadow passivo: verdetti vs esiti reali rendicontati, roll-forward solo con dati                 | chiuso 2026-12-30 — gate shadow verde, mirror CI, righe harness-hal (HT-098)                      |
| N58 | agent | hal_system1 | HT-063 | Riesaminare disponibilità `qwen4-35b-a3b`      | `qwen4-35b-a3b`, `model_not_found`, `model-prices.md`        | Riesaminare disponibilità `qwen4-35b-a3b` su token plan e orcarouter e                           | blocked (trigger esterno: disponibilità qwen4-35b-a3b), carry rv1218                              |
| N77 | agent | gateway     | HT-091 | Guardrail come policy centralizzata (policy-a  | `docs/mcp-endpoints.json`, `mcp_registry.py`, `mcp_report`   | registro dichiarativo unico + check di coerenza nel gate pre-commit + rilevamento bypass         | aperto, nuovo rv1229 (P1; nel ToDo dal riordino 2026-12-29, non censito in rv1218)                |
| N80 | agent | gateway     | HT-099 | Scheda tool-eval per gli MCP del gateway (`sk  | `skills_list`, `mcp_call`, `#eval`, `T-1F5C2`                | hook a `quick_validate` (N47) e ai target `make eval` dei server, con scheda per tool nel canone | aperto, nuovo rv1229 (P2) — dipende da N47 e dai target per-server                                |
| N51 | human | gateway     | HT-005 | Gold set etichettato per l'eval raw di Lay     | `#human`                                                     | gold set                                                                                         | blocked (~200 casi/famiglia da etichettare a mano), carry rv1218 — sblocca N78                    |
| N61 | human | hal_system1 | HT-065 | Armare la lane vLLM self-hosted (`Qwen/Qwe     | `Qwen/Qwen4-35B-A3B-FP8`, `docs/28_lane_vllm.md`, `VLLM_BASE | Armare la lane vLLM self-hosted (`Qwen/Qwen4-35B-A3B-FP8`)                                       | blocked (host GPU esterno ≥40GB), carry rv1218                                                    |
| N52 | human | gateway     | HT-011 | Adozione delle soglie System 1 proposte da     | `laya_gate`, `#human`                                        | binding soglie + changelog                                                                       | carry rv1218 — dipende da HT-010; soglie calibrate nell'artefatto v1                              |
| N41 | human | a-knowledge | HT-023 | Certificare (o potare) i Terms non certifi     | `demo`, `knowledge`, `#human`                                | decisione import pptx                                                                            | decisione human: import potati vs integrazione demo, carry rv1218                                 |
| N40 | agent | hal_system1 | HT-033 | System 1 giudica male i commit di skill: g     | `feat`, `.agents/skills/**`, `#cycle`                        | soglia/kill criterion n≥150                                                                      | carry rv1218 — (a)(b)(c) fatte, n=76<150; bande calibrate in `calibration-v1.json`                |
| N47 | human | a-knowledge | HT-036 | Integrare la metodologia di `skill-creator     | `skill-creator`, `quick_validate`, `#human`, `#eval`         | coverage PDF → gate 4                                                                            | carry rv1218; tag `#eval` aggiunto 2026-12-29 (mossa 4 del cluster)                               |
| N44 | human | gateway     | HT-037 | Adattare il workflow `doc-coauthoring` (An     | `doc-coauthoring`, `a-copywriter`, `#human`                  | package_skill (+.zip versionato), gate 7                                                         | carry rv1218                                                                                      |
| N49 | human | gateway     | HT-039 | discernment-nudge: adattare il pattern di      | `T2-24`, `nudge_candidate`, `#human`                         | consegna in `0366ae0`; resta verifica/chiusura con `/todo`                                       | carry rv1218                                                                                      |
| N50 | human | gateway     | HT-042 | Conformità al formato Agent Skills (agents     | `#human`                                                     | contract test MCP                                                                                | carry rv1218                                                                                      |
| N53 | human | L0 tool     | HT-054 | Pool audio-avanzato + pattern "cookbook" p     | `SL-1207-05`, `SL-1209-05`, `llms.txt`                       | lock/rollback/reconcile op2                                                                      | carry rv1218                                                                                      |
| N65 | human | a-b2b       | HT-071 | a-b2b enrichment — testa ICP fitata (docs/     | `#human`, `#continuos-fit`                                   | a-b2b enrichment — testa ICP fitata (docs/35 §3                                                  | carry rv1218                                                                                      |
| N66 | human | hal_memory  | HT-072 | hal_memory — calibrazione recall lato call     | `hindsightai/hindsight`, `docs/mcp-endpoints.json`, `retain` | hal_memory — calibrazione recall lato caller (docs/35 §3                                         | carry rv1218                                                                                      |
| N70 | agent | hal_system1 | HT-081 | Registrare i tool `laya_bake_*` (hal_syste     | `laya_bake_*`, `T-7C15E`, `laya_bake_status`                 | Registrare i tool `laya_bake_*` (hal_system1 `T-7C15E`                                           | blocked — prerequisito gate HT-077 soddisfatto; trigger: bake vera con Δ>0 e kl/ece, carry rv1218 |
| N71 | human | hal_system1 | HT-082 | [docs] `docs/38` + tassonomia canonica «do     | `docs/38`, `laya`, `/version`                                | [docs] `docs/38` + tassonomia canonica «dove scrivere una skill»                                 | carry rv1218 human: docs/38 + tassonomia                                                          |
| N72 | human | hal_system1 | HT-083 | [human] Ricalibrazione T-73140 post-bake (     | `laya_gate.py`, `T-C4B17`                                    | [human] Ricalibrazione T-73140 post-bake (`laya_gate                                             | carry rv1218 — n≥300 canary                                                                       |

```mermaid
graph TD
 subgraph G1["aperte rv1229"]
  N58["HT-063"] N77["HT-091"] N80["HT-099"] N51["HT-005"] N61["HT-065"] N52["HT-011"] N41["HT-023"] N40["HT-033"] N47["HT-036"] N44["HT-037"] N49["HT-039"] N50["HT-042"] N53["HT-054"] N65["HT-071"] N66["HT-072"] N70["HT-081"] N71["HT-082"] N72["HT-083"]
 end
 G1 --> done([chiuse → CHANGELOG])
```

- **Nuovi (cluster #eval, inserito ieri in ToDo.md)**: N78 spine `make eval-suite` (aggrega benchmark/, skill-creator gate, schede per-server in un solo gate CPU-only con exit reale); N79 risveglio `SystemEvaluationEngine` in modalità shadow (replay/shadow/rollback di `global_config.py`: verdetti vs esiti reali rendicontati, mai auto-apply); N80 scheda tool-eval per gli MCP del gateway, agganciata a `quick_validate` (N47) e ai target `make eval` dei server; N77 guardrail policy-as-code (già nel ToDo P1 dal riordino 2026-12-29, non era censito in rv1218). Le altre due mosse del piano sono presidiate fuori grafo: gate blind per-rebuild in hal_system1 (`T-8E4A1`) e HT-036/N47, oggi taggata `#eval`.
- **Chiusure di sessione (2026-12-30, secondo ciclo)**: N78 (HT-097 `make eval-suite`: 6 membri, storico `benchmark/history/eval-suite.jsonl`, baseline oro 0.3496, `docs/39`) e N79 (HT-098 gate shadow `scripts/eval_shadow.py` verde su 139 casi, mirror CI, righe in `harness-hal`) → `[x]` in ToDo.md, rimossi dal Mermaid. Nodi aperti: 18 (5 agent + 13 human).
- **Chiusure (2026-12-30, -y multi-cycle)**: N78 e N79 done in questa sessione — la spina eval-suite esiste (membri: gold, calibrazione, shadow, skill-qa, mcp-tools, seo; exit ≠0, baseline `benchmark/eval-baseline.json`, storia `benchmark/history/eval-suite.jsonl`) e il risveglio shadow è verde su 139 casi reali da `events/mcp-calls.jsonl` senza auto-apply. N80 resta aperta ma non più dipendente dalla spine; la duplicazione N63/HT-080 è stata risolta verificando che il piano di controllo è il `global_config.py` del gateway.
- **Duplicazione da coordinare**: N79 ripete nel gateway il loop «wake SystemEvaluationEngine» che hal_system1 ha chiuso come N63/HT-080 il 2026-12-18 (gate bake + forget firmata). Prima di eseguire N79, verificare quale dei due `global_config.py` è il piano di controllo (il gateway lo è) e legare lì il rollout shadow, per non contare due volte lo stesso lavoro.
- **Igiene (lezione della sessione di inserimento)**: l'idempotenza del tool di inserimento era testata con grep di testo semplice → il «già presente» di HT-099 scattò sulla citazione dentro HT-097 («hook HT-099») e saltò l'inserimento reale; corretto con regex ancorata `^- \[ \] \`ID\``. Regola: check di esistenza sulle righe-ancora, mai sul testo libero. Segnalare ad `agent-todo.py` (L0) se il pattern si ripete.
- **Snapshot ToDo.md**: 462e6f6d987451eed9f3807754468ee3 · rigenerato 2026-12-29T23:09Z.

## rv 2026-12-30 (re-run serale `-y`) — post HT-100/HT-063: 17 aperte, N58 e N61 chiuse

**Delta ToDo.md** (vs rv 2026-12-29, 20 aperte): chiuse **N58/HT-063** (qwen4-35b-a3b: probe Token Plan 200 con key TP, live chat via token-plan 4.4 s, provider `qwen` confermato negli eventi system2 post-restart, Zed aggiornato a 12 modelli, lane switchata) e **N61/HT-065** (lane vLLM self-hosted armata). Nuove in ToDo: **N81/HT-101** (window budget per thread, in corso in sessione parallela: `latency_budget.py` + test untracked, note in AGENTS.md/Makefile/mcp_registry.py), **N82/HT-082** (bozza docs/38 tassonomia «dove scrivere una skill» già committata in b138176, manca approvazione), **N83/HT-083** (ricalibrazione umana post-bake, [human]). Nessuna riapertura.

**Nodi aperti (17)** — 6 agent, 11 human:

| Nodo    | Tipo        | BC         | HT     | Tema                                        | Stato                                                              |
| ------- | ----------- | ---------- | ------ | ------------------------------------------- | ------------------------------------------------------------------ |
| N81     | agent       | gateway    | HT-101 | window budget per thread (`latency-budget`) | in corso (sessione parallela)                                      |
| N80     | agent       | gateway    | HT-099 | scheda tool-eval MCP gateway                | open, non più bloccata (spine eval-suite chiusa)                   |
| N49     | agent       | gateway    | HT-039 | discernment-nudge                           | in ToDo (era marcata chiusa in rv precedente)                      |
| N44     | agent       | copywriter | HT-037 | co-authoring copy                           | open                                                               |
| N53     | agent       | tts/canone | HT-054 | audio cookbook                              | open                                                               |
| N70     | agent       | system1    | HT-081 | registro `laya_bake_*`                      | open (job bake done, resta registro endpoint)                      |
| N82     | agent       | docs       | HT-082 | tassonomia docs/38                          | bozza in b138176, da approvare                                     |
| N32/N51 | human       | System 1   | HT-005 | gold set etichettato                        | open                                                               |
| N35/N52 | human       | System 1   | HT-011 | adozione soglie System 1                    | open                                                               |
| N41     | human       | knowledge  | HT-023 | ontology Terms                              | open                                                               |
| N40     | agent/human | System 1   | HT-033 | discernment commit skill                    | open ((a)(b)(c) fatti, resta il blocco judge)                      |
| N47     | agent/human | gateway    | HT-036 | hook `#eval`                                | open                                                               |
| N50     | human       | canone     | HT-042 | frontmatter canone                          | open                                                               |
| N65     | agent       | b2b        | HT-071 | ICP fit head                                | open (dati pronti: `enrichment.sqlite` 183k, label=acquisti 29.5k) |
| N66     | human       | system1    | HT-072 | hal_memory recall                           | open (opzione A: hook /cycle già in cycle.md 1.0.2)                |
| N77     | agent       | System 1   | HT-091 | guardrail policy-as-code                    | open                                                               |
| N83     | human       | system1    | HT-083 | ricalibrazione post-bake                    | open [human] (n≥300 canary)                                        |

```mermaid
flowchart TD
  N81[N81 HT-101 window budget — in corso] --> DONE
  N80[N80 HT-099 scheda tool-eval] --> DONE
  N49[N49 HT-039 discernment-nudge] --> DONE
  N44[N44 HT-037 co-authoring] --> DONE
  N53[N53 HT-054 audio cookbook] --> DONE
  N70[N70 HT-081 registro laya_bake] --> DONE
  N82[N82 HT-082 approvazione docs/38] --> DONE
  N40[N40 HT-033 judge skill] --> DONE
  N47[N47 HT-036 hook eval] --> DONE
  N77[N77 HT-091 guardrail] --> DONE
  N65[N65 HT-071 ICP fit head] --> DONE
  N32[N32/N51 HT-005 gold set — human] --> DONE
  N35[N35/N52 HT-011 soglie — human] --> DONE
  N41[N41 HT-023 ontology — human] --> DONE
  N50[N50 HT-042 canone — human] --> DONE
  N66[N66 HT-072 hal_memory — human] --> DONE
  N83[N83 HT-083 ricalibrazione post-bake — human] --> DONE
  DONE[17 nodi aperti]
```

**Snapshot ToDo.md**: a881adca5351c309608afb3268c28294 · rigenerato 2026-12-30 (re-run serale).
