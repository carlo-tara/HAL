# Context-Mode — pattern distillati (reference-only, ELv2)

Clone `agents/vendor/context-mode/` (gitignored) di [mksglu/context-mode](https://github.com/mksglu/context-mode), pin `e7a45fc1` 2026-12-10 (main). Licenza **Elastic License v2**: questo file descrive solo pattern e architettura — nessun codice, nessuna prosa significativa copiata. reference-only, ELv2.

Regola: un pattern entra nel canone solo se mappa su machinery HAL esistente. Stati: `da valutare / adottato / scartato`. Indice dei pin: [vendor-source-pins.md](../../a-agentzero/references/vendor-source-pins.md).

## 1. Output shielding — esito compatto, payload su disco

- **Source:** README "How it works"; `src/core/contracts/constants.ts` (`OUTPUT_CAP` = 16.384 byte, unico tetto per reply/replace/Read-deny; `ECHO_MAX_BYTES` = 256 per l'eco minima).
- **Why (reason-why):** senza un tetto tra output del tool e contesto, un solo comando loquace divora la finestra; all'agente serve l'orientamento (cosa, quanti byte, dove il log), non il payload. Il modello ragiona meglio su puntatori che su dump.
- **Mapping HAL:** già praticato: hal_mcp_tools `test_run` ("esito sintetico ≤4000 char; log completo su file"), `events_parquet` (query whitelisted, esito ≤4000 char, log integrale su file), `scrape` (testo integrale SOLO su `out_dir`, risposta = indice compatto), hal_mcp_docs `doc_search` (SOLO puntatori doc_id/chunk_id/score/chars, cap 50). Tetto HAL = 4.000 char, più severo del cap upstream (16 KB): da rubare è il **contratto**, non la soglia.
- **Stato:** adottato (de facto) → formalizzare la clausola «esito compatto ≤4000 char, log integrale su file» nel design dei tool: [mcp-tool-design.md](mcp-tool-design.md), [output-verification.md](output-verification.md).

## 2. PreToolUse shielding — filtro della chiamata, non della risposta

- **Source:** `src/core/hooks/decision.ts` + `dispatch.ts` (decisione di policy prima dell'esecuzione del tool, layering denylist/pattern), README (hook da "trustare" nell'host).
- **Why:** intercettare dopo è tardi — il payload è già entrato in contesto una volta. La guardia va posta sulla chiamata in ingresso: se il comando sta per stampare un file intero o un fetch pesante, si risponde con un digest o un rifiuto motivato, e l'agente cambia strategia.
- **Mapping HAL:** Zed non espone un layer PreToolUse client-side; HAL mette la guardia sul tool server che ospita il tool: proxy `mcp_call` (solo server/tool dichiarati nel registro, `proxy_deny` rispettato, attivo su loopback o con `MCP_PROXY_ENABLED=1`), `run_sql` read-only (rifiuta scritture, DDL, statement multipli, tabelle fuori catalogo), `validate_sql` come gate prima dell'esecuzione. Equivalente funzionale: shield all'ingresso del gateway.
- **Stato:** da valutare — estendere il pattern ai tool che accettano path/URL in richiesta (`scrape`, `doc_extract`, `events_*`): cap dichiarato in ingresso (timeout, max_pages, limit) prima ancora che la risposta esista.

## 3. FTS5-style recall — richiamo lessicale, niente vector DB

- **Source:** `docs/algorithms.md` — SQLite FTS5, doppio indice lessicale (porter + trigram), fusione BM25 + RRF su più liste; SQLite WAL in-process; tool `ctx_search`; tesi dichiarata upstream: in-process SQLite batte un daemon separato.
- **Why:** il recall su parole esatte (errori, identificatori, citazioni) è un problema di precisione lessicale, non semantico. Un DB vettoriale aggiunge modello, GPU e versionamento degli embedding per un beneficio incerto su questo caso d'uso — e distruggerebbe la riproducibilità del debug.
- **Mapping HAL:** la scelta HAL è identica nel principio, deterministica nei mezzi: `doc_search` = token match (fold case/accenti) su chunk su disk, solo puntatori, zero LLM; `search_ontology` dichiara "matching lessicale, non semantico" e delega la sinonimia al glossario/synonimi dei Term. Tradeoff documentato: HAL non copre i typo (il trigram upstream sì) né la sinonimia automatica → compensato da glossary esplicito.
- **Stato:** adottato (principio); upgrade porter/trigram/RRF come variante FTS5 di `doc_search`: da valutare solo se il token match puro mostrerà buchi misurabili.

## 4. Session resume protocol — handoff di stato compatto

- **Source:** tool `ctx_resume`; `STATE_BUDGET` = 2.048 byte per il blocco di stato compresso; journal + spool su SQLite (`src/core/hooks/spool.ts`).
- **Why:** tra sessioni sopravvive lo stato minimo (decisioni, prossimo passo, puntatori), non il transcript. Un budget piccolo è il meccanismo che forza la sintesi: lo stato che non entra nel budget non era essenziale.
- **Mapping HAL:** `product/state/handoff-*.json` (slice/todo/cycle/graph, runtime gitignored) con protocollo di riscrittura su corruzione (ToDo.md); la finestra ≤2k di `chapter_route` è lo stesso budget applicato al documento. Lezione corruzione già nel canone (ToDo.md:22, tool-pitfalls): quando il display è inaffidabile — stdout multilinea collassa con caratteri multibyte — preferire **sonde a riga singola** (`tr -cd`, `paste -sd'|'`) alle letture multilinea; lo stato handoff deve restare verificabile a sonda singola.
- **Stato:** adottato (HAL aveva il pattern in forma propria; context-mode ne conferma budget e ruolo del journal).

## 5. log_terminal_output — output di test/terminal su file, sintesi in contesto

- **Source:** item 6 del piano di integrazione. README "Keeping usage data" (tutto l'esito exec finisce su disco/DB locale, mai in finestra) e tool `ctx_batch`/`ctx_execute` per esecuzioni con output catturato.
- **Why:** l'output di build/test è il payload meno governabile (progress, ANSI, migliaia di righe). Caturarlo su file e tenere in contesto solo esito (exit code, conteggi, prime righe utili) protegge la finestra e lascia audit per il post-mortem.
- **Mapping HAL:** è già la semantica di `test_run` (hal_mcp_tools): comando fuori contesto, esito sintetico ≤4000 char, log integrale su `log_path`. Lato telemetria: `events/mcp-calls.jsonl` (ts, server, tool, direction, status, caller, purpose, latency_ms, req_bytes, resp_bytes — writer `mcp_registry.py`) letto con `events_tail` (seek dalla fine) o aggregazioni (`make mcp-report`), mai re-ingest integrale.
- **Stato:** adottato; clausola operativa: ogni nuovo tool che esegue comandi DEVE esporre `log_path` e restituire solo sintesi (richiamo §1).

## Sintesi

| Pattern | Mapping HAL | Stato |
| --- | --- | --- |
| Output shielding | esito ≤4000 char + log su file (test_run, events_parquet, scrape, doc_search) | adottato → da formalizzare |
| PreToolUse shielding | guardie gateway: mcp_call, run_sql/validate_sql | da valutare (estendere in ingresso) |
| FTS5-style recall | doc_search token match, search_ontology lessicale | adottato (variante FTS5: da valutare) |
| Session resume | product/state/handoff-*.json + sonda a riga singola | adottato |
| log_terminal_output | test_run log_path + events/mcp-calls.jsonl | adottato |

Nessun codice ELv2 in questo file: i nomi di costanti/costi citati sono osservazioni di configurazione nel clone pinato, usate per descrivere il pattern.
