# Osservazioni consolidate — HAL

> GENERATA da `learn_consolidate.py` su `session-learnings.md` · 2027-01-01 23:45 UTC — non editare a
> mano: la fonte è il registro; rigenerare con `/learn !` o CLI.

| id | credenza | prove | P | ultimo |
| -- | -------- | ----- | - | ------ |
| OBS-001 | **Ambito**: repository: hal_gateway. | 3 | — | 2027-01-01 |
| OBS-002 | **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.18. | 3 | — | 2027-01-01 |
| OBS-003 | **Stato**: registrata. | 3 | — | 2027-01-02 |
| OBS-004 | **Stato:** promossa learn 1.11.14. | 2 | — | 2026-12-14 |
| OBS-005 | **Ambito:** canone `hal_gateway` (`tool-pitfalls.md`, `harness-hal` 1.1.13, catene L1, stato master ffdf71a→d9314ea pushato); allucinazione auto-inflitta esclusa dal consolidamento: gli path `agents/a-agentzero/scripts/` vs `agents/scripts/` (AGENTS.md) e il target inesistente `test-contract` sono fatti già nel canone, non nuove lezioni. | 1 | — | 2026-12-14 |
| OBS-006 | **Ambito:** hal_gateway canone (`mcp_registry.py`, `tests/test_mcp_registry.py`); lato test: `mock.patch.dict(os.environ, {VAR: None})` non rimuove una variabile assente — KeyError al ripristino, usare `os.environ.pop` + `addCleanup`. | 1 | — | 2026-12-14 |
| OBS-007 | **Ambito:** trasversale (stato git su repo condiviso + processo /learn ! di dedup). | 1 | — | 2026-12-14 |
| OBS-008 | **Cosa:** (1) lezione «index git disallineato»: grep negativo su HEAD ≠ transazione persa — riseminare read-tree prima di concludere (promossa in tool-pitfalls §replay/stale, variante nova); (2) le lezioni di canale di questa catena (replay/stale, ghost-file, asserzioni post-compattazione, multibyte/mojibake, sh process substitution, parametri numerici stringificati) risultano TUTTE già recepite in 1.11.5-1.11.7 — consolidamento senza nuovo gap, check di copertura prima di aggiungere bullet. | 1 | — | 2026-12-14 |
| OBS-009 | **Cosa:** chiuso lo slice HT-090 (retry/backoff di `mcp_registry.call`,19) test-first nel worktree `slice/mcp-retry`: 10 RED con ragione giusta (`unexpected keyword argument 'retry'`, chiave `retries` assente nella telemetria), passaggio Driver su `mcp_registry.py`, suite completa verde (607 test, skipped=1, exit 0). Due fatti nuovi: dopo `agent-worktree.sh new` gli anchor dei patch vanno riletti dal worktree — nel main checkout sporco l'anchor letto lì era stale e l'assert è fallito a riga 10 (nessuna scrittura parziale grazie alla pre-validazione dei count); e `skill_read` sul comando L0 `slice` risponde «skill sconosciuta», mentre il tool `skill` risolve la globale. | 1 | — | 2026-12-14 |
| OBS-010 | **Cosa:** consolidate le tre lezioni della transazione di re-pin [sync:safe] degli 8 L1 su `a-agentzero` 1.24.0 (e chiusure): (1) `agent-commit.sh -m` accetta solo il PATH del file messaggio — la stringa inline produce «file messaggio inesistente», nessun commit, uscita morbida: in catena con push a valle il risultato sembra un successo («Everything up-to-date»); regole: messaggio sempre via file con path assoluto e verifica HEAD prima della push; (2) `--ff-only` non è un'opzione di `git push` (vive in pull/merge): «opzione sconosciuta» + usage troncati nel tail che mascherano il fallimento — la verità è `status -sb` dopo la catena, e la cintura del canone è il confronto ls-remote; (3) il pin di un figlio è artefatto derivato dal bump del padre: il patch-bump di `a-harness` 1.12.4→1.12.5 ha reso STALE la project-skill `harness-hal` (pinnata 1.12.4), preso solo da `make -C agents version-chains` (il root Makefile non ha quella regola; la cintura pre-commit del root da sola non basta). Risolto nello stesso commit: re-pin 1.12.5 + bump 1.1.13 + changelog + rigenerazione toth. (4) Aftermath di land parallelo: il land del worktree ha pushato `fee36be` mentre il master locale aveva commit non pushati → divergenza 1/1; recupero lineare con `git rebase origin/master` (mai merge di riconciliazione su catene master) e push successivo. | 1 | — | 2026-12-14 |
| OBS-011 | **Destinazione:** tool-pitfalls (1); registro (2, anti-duplicazione). | 1 | — | 2026-12-14 |
| OBS-012 | **Destinazione:** tool-pitfalls (2 — §Sessioni parallele, §Path dei comandi L0); registro (1). | 1 | — | 2026-12-14 |
| OBS-013 | **Destinazione:** tool-pitfalls (3 — variante §Sessioni parallele msg-file, nuovo bullet §Push HTTPS `--ff-only`, nuovo bullet §Registri condivisi cascata pin); registro (2). | 1 | — | 2026-12-14 |
| OBS-014 | **Stato:** promossa learn 1.11.13. Segnalato drift (non risolto qui): `learn/SKILL.md` §Registri impone `product/session-learnings.md`, ma lo script a riga 78 usa `--log agents/session-learnings.md` e le registrazioni 1.11.9–1.11.12 del CHANGELOG stanno lì — i due file divergono. Da comporre in slice dedicato. | 1 | — | 2026-12-14 |
| OBS-015 | **Cosa**: `/todo regen+clean+flush` con sessioni parallele sullo stesso file: rigenerazione/pulizia di ToDo.md a più mani. Due lezioni: (1) un `sha256sum` multi-path può riportare una riga replay per un file inesistente — `/var/www/hal_laya/ToDo.md` non esiste, eppure l'uscita mostrava lo stesso hash del ToDo radice («mirror cross-repo» era una lettura falsa); (2) due `git checkout HEAD -- ToDo.md` per annullare i miei edit hanno azzerato due volte contenuti altrui in gara (HT-073/088, poi HT-097/098 appena aggiunti dalla sorella) — 2ª occorrenza del caso rv1213. | 1 | — | 2026-12-29 |
| OBS-016 | **Destinazione**: tool-pitfalls — nuovo bullet in §Strumenti (`[tool: bash]` — hash per path inesistente = replay, mai claim) ed estensione del bullet §Sessioni parallele (`[repo: hal_gateway]` — 2ª occorrenza checkout distruttivo; regola: ripristina solo la tua fetta se il diff vs HEAD contiene ID non tuoi). | 1 | — | 2026-12-29 |
| OBS-017 | **Ambito**: repository: hal_gateway (`docs/mcp-http.md` §15; registry 6 voci). | 1 | — | 2027-01-01 |
| OBS-018 | **Ambito**: repository: hal_gateway (target: skill harness-hal + righe tabella Target Makefile). | 1 | — | 2027-01-01 |
| OBS-019 | **Ambito**: repository: hal_gateway. | 1 | — | 2027-01-01 |
| OBS-020 | **Ambito**: repository: hal_system2, carlogandolfo_it. | 1 | — | 2027-01-01 |
| OBS-021 | **Cosa**: (1) il canale dei risultati tool ha dichiarato successi mai avvenuti (patch scritto, due commit hash inesistenti, «clean» dedotto da output vuoto) durante il ciclo fix err/warn → commit di `latency_budget.py`; smentiti da re-read indipendenti. (2) Laya CLI: clausola di canone «choice --json non emette request_hash» superata — 5 voti auto_vote registrati dall'eco CLI; e ripetere il flag `--options` non è append (argparse store: ultima vince, k=1 margin 1.0). (3) violata 3× la regola producer→consumer già in canone (write_file+terminal stesso blocco → «can't open file»). | 1 | — | 2027-01-01 |
| OBS-022 | **Cosa**: `mcp-gate` rosso su run verde: il gate aggrega `events/mcp-calls.jsonl` condiviso (135 non-ok dal 2026-12-10, 1 della sessione) — il rosso era storia, non regressione; la riga mancava dalla tabella mirror CI. Tecnica: prima di backfill su JSON generato, check che `json.dumps(indent=2)` riproduca il file byte-a-byte (diff −0 garantito). Corsa: /learn di sorella (copertine-raster-lane) sugli stessi registri durante il ciclo — append-only, mai checkout, àncore rilette subito prima di scrivere. | 1 | — | 2027-01-01 |
| OBS-023 | **Cosa**: chiusa anche la parte consumer: hal_system2 rv78 (`61fc3b3`, use case `lane-image-gen.yaml`) già committato e pushato da sessione parallela; carlogandolfo_it `ac0b115` (pushato, deploy Railway `success`): `gen_article_panels.py` default `image-gen`, HTTP diretto, parser doppio (URL OSS + `data:`), retry 3x, fallback `PANEL_MODEL=harness-image`; 17 pannelli 860×1179 generati e agganciati a `og.image`/`art.image`. Il repo non ha ToDo/.agents/docs: lo script (docstring + commenti) è il canone, nessun file creato (anti-rigonfiamento). | 1 | — | 2027-01-01 |
| OBS-024 | **Cosa**: consolidate le lezioni media-lane della transazione copertine raster (carlogandolfo): (1) rifiutata la «simulazione di non automazione» — il segnale del gate (tools/tracce) non si fabbrica, la manopola umana è l'allow-list `SYSTEM2_LANE_USE_CASES`; (2) modello inesistente upstream — qwen-image-3.5 assente da ogni lane sondato live, abilitazione impossibile alla radice; (3) il gate confronta il token `model`, le use case sono chiavate per id: allow-list dangling passa il gate e muore al routing (rv78: id `image-gen` → `qwen-image-3.0-pro`); (4) MCP `system2_chat` perde l'URL nativo lane (OSS firmata, non b64) → media via HTTP diretto :8910, body a blocchi; (5) porta da registro (8910, non la 9093 a memoria); (6) taglio silenzioso `mcp_registry` a 30s sulle chiamate lunghe. Canonizzato in docs/mcp-http.md §15. | 1 | — | 2027-01-01 |
| OBS-025 | **Cosa**: shebang warning risolta col modo file (`chmod +x`), non col contenuto; fix di tipo su `max(key=shares.get)` (accesso diretto alla chiave) e `datetime.UTC`. Le 12 warning residue del riepilogo progetto vivono in file untracked della sorella HT-101 (`benchmark/pi/`, `benchmark/runner/pi_run.py`): non toccate. | 1 | — | 2027-01-01 |
| OBS-026 | **Cosa**: un `edit_file` riporta successo ma il diff porta 25 righe di riformattazione del formatter dell'editor in zone non toccate; rimedio checkout+script con assert àncora (diff finale +96/−0). Seconda: `${PIPESTATUS[0]}` non esiste in sh (exit finto). Terza: frammento CJK nel file-messaggio di commit generato — colto dallo sweep di chiusura prima della proposta. Quarta: claim ereditato da un riepilogo compattato con citazioni fabbricate («2 test che chiedono l'apertura di HT-091» con path:line e hash di commit inesistenti: grep storico vuoto, cat-file fallito) — la classe si aggrava: dal compattato ri-derivare ogni coordinata concreta. | 1 | — | 2027-01-01 |
| OBS-027 | **Destinazione**: docs §15; registry (6 voci: 4 P1, 2 P2). Nessuna SKILL toccata → nessun bump. | 1 | — | 2027-01-01 |
| OBS-028 | **Destinazione**: harness-hal (riga `mcp-gate` in tabella + nota), promossa 1.1.14→1.1.15; JSON-check e append-sicuro restano nel registro (una sessione; candidate tool-pitfalls alla seconda occorrenza). | 1 | — | 2027-01-01 |
| OBS-029 | **Destinazione**: registro-only (chmod: singola occorrenza; «non toccare untracked altrui» è già in §Sessioni parallele). | 1 | — | 2027-01-01 |
| OBS-030 | **Destinazione**: solo changelog (nessun target di progetto nel consumer). | 1 | — | 2027-01-01 |
| OBS-031 | **Destinazione**: tool-pitfalls — nuovi bullet §Batch edit_file, variante §sh/dash (PIPESTATUS), ricorrenza §Frammenti CJK, estensione §Asserzioni ereditate (3ª occorrenza, citazioni fabbricate dal compattato). | 1 | — | 2027-01-01 |
| OBS-032 | **Destinazione**: tool-pitfalls — rev. bullet `router.py choice` (hash superato + forma argv canonica), ricorrenza «successo fabbricato» in §canale replay/stale, evidenza sulla regola producer→consumer. Nessuna regola nuova: classi esistenti rafforzate. | 1 | — | 2027-01-01 |
| OBS-033 | **Stato**: consolidata qui; follow-up compressione PNG (~1.3 MB cad.) proposto ma non confermato → non in ToDo. | 1 | — | 2027-01-01 |
| OBS-034 | **Stato**: consolidata qui; osservazioni rigenerate con learn_consolidate. | 1 | — | 2027-01-01 |
| OBS-035 | **Stato**: consolidate qui; nessuna ToDo nuova (residuali già su HT-091 open e HT-101 finestra). | 1 | — | 2027-01-01 |
| OBS-036 | **Ambito**: repository: hal_gateway (`benchmark/gold_set/`, facade hal_system1). | 1 | — | 2027-01-02 |
| OBS-037 | **Ambito**: repository: hal_gateway (`benchmark/pi/`, `benchmark/runner/pi_*.py` — primo commit di questi file). | 1 | — | 2027-01-02 |
| OBS-038 | **Ambito**: repository: hal_gateway (`docs/40`, `docs/38`, registro). | 1 | — | 2027-01-02 |
| OBS-039 | **Ambito**: repository: hal_gateway (`global_config.py`, `docs/38` §Allineamento). | 1 | — | 2027-01-02 |
| OBS-040 | **Cosa**: canone allineato al modello reale di Zed per il pilota Pi: `ACTIVE_MODEL_NAME` → «Qwen 3.8 Flash» + display key in `MODEL_CAPABILITIES` (pattern Gemini: display+path; senza, il lookup capacità ricade sui default). 664 unit OK; `eval-shadow` verde (155 casi, 89.68%) prima del commit; `eval-suite` GREEN 7/7 (gold 0.3496, shadow keep); `check-calibration` N/A documentato (artefatto assente in ROOT). Guardie: `pi_run.py doctor` confronta la triade `ACTIVE_MODEL_NAME`/`defaults.model`/`expected_model` — vanno mosse nella stessa transazione. | 1 | — | 2027-01-02 |
| OBS-041 | **Cosa**: fatti upstream Pi consolidati dal pilota: usage cumulativa per risposta assistant (somma ai `message_end`), nessun permission system (container = confine, verify resta sull'host: il braccio sandboxato non può rendersi verde l'oracolo), `models.json` con interpolazione `${ENV}` (nessuna chiave su disco), qwen3.8-flash senza thinking → `defaults.thinking=off` (`pi --list-models` in container: 128K ctx, 16.4K max-out), kill del client `docker run` non ferma il container (al timeout serve `docker kill`). | 1 | — | 2027-01-02 |
| OBS-042 | **Cosa**: il «documento GEO» creduto esistente in `docs/` non esisteva (ls/grep: nessun corpo; l'indice non elenca i numerati). Due `edit_file` su docs/38/docs/20 dichiarati «success» non erano a terra (docs/20 è inesistente); riscritti e verificati con grep post-scrittura. Metodo GEO scritto ex novo in `docs/40_geo_misura.md`: 4 metriche con fonte e soglia «da pre-registrare dopo il baseline», zero numeri di memoria. Il registro stesso si è rivelato più recente del tail letto (sessioni sorelle appendono): àncora riletta subito prima di scrivere. | 1 | — | 2027-01-02 |
| OBS-043 | **Cosa**: misura System 1 sui 10 item gold via `laya_routing` (facade, purpose dichiarato): match grezzo 4/10, 5 miss in `escalate_system2` (astensione onesta, decide S2), 1 solo silent miss (c010 gold=forzare_scelta, sel=astensione con rec=system1_direct). Nessuna riqualifica sui dati d'oro: il silent miss torna in calibrazione tramite voti outcome, non coi gold. | 1 | — | 2027-01-02 |
| OBS-044 | **Destinazione**: docs/40 (metodo); registro (classe «success senza rilettura» — ricaduta in tool-pitfalls §canale replay/stale già registrata dalla sorella ht101 qui sopra, quindi non duplicata in skill). | 1 | — | 2027-01-02 |
| OBS-045 | **Destinazione**: registro + docs/38 (bullet «modello di interfaccia = voce di registro/policy»); nessuna SKILL toccata → nessun bump. | 1 | — | 2027-01-02 |
| OBS-046 | **Destinazione**: registro-only (fatti di fornitore, candidati tool-pitfalls alla seconda occorrenza). | 1 | — | 2027-01-02 |
| OBS-047 | **Destinazione**: registro-only (prima occorrenza della classe «raw match vs silent miss» come metrica di abstention). | 1 | — | 2027-01-02 |
| OBS-048 | **Stato**: consolidata qui e in docs/40. | 1 | — | 2027-01-02 |
| OBS-049 | **Stato**: consolidata qui. | 1 | — | 2027-01-02 |

## OBS-001 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway.
- **Prove:** 3
- **Fonti:** sessione-todo-regen-clean-flush, sessione-ht091-s1-policy, sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2026-12-29 · ultimo 2027-01-01

## OBS-002 · HAL

- **Credenza:** **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.18.
- **Prove:** 3 · revisioni: 2
- **Fonti:** sessione-todo-regen-clean-flush, sessione-ht091-s1-policy, sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2026-12-29 · ultimo 2027-01-01
- _precedente:_ **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.15. (2026-12-29)
- _precedente:_ **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.17. (2027-01-01)

## OBS-003 · Progetto

- **Credenza:** **Stato**: registrata.
- **Prove:** 3
- **Fonti:** sessione-ht101-fix-commit, sessione-pi-pilot-qwen, sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-02

## OBS-004 · HAL

- **Credenza:** **Stato:** promossa learn 1.11.14.
- **Prove:** 2 · revisioni: 1
- **Fonti:** sessione-graph-learn-refresh-2, sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14
- _precedente:_ **Stato:** promossa 1.11.8. (2026-12-14)

## OBS-005 · HAL

- **Credenza:** **Ambito:** canone `hal_gateway` (`tool-pitfalls.md`, `harness-hal` 1.1.13, catene L1, stato master ffdf71a→d9314ea pushato); allucinazione auto-inflitta esclusa dal consolidamento: gli path `agents/a-agentzero/scripts/` vs `agents/scripts/` (AGENTS.md) e il target inesistente `test-contract` sono fatti già nel canone, non nuove lezioni.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-006 · HAL

- **Credenza:** **Ambito:** hal_gateway canone (`mcp_registry.py`, `tests/test_mcp_registry.py`); lato test: `mock.patch.dict(os.environ, {VAR: None})` non rimuove una variabile assente — KeyError al ripristino, usare `os.environ.pop` + `addCleanup`.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-007 · HAL

- **Credenza:** **Ambito:** trasversale (stato git su repo condiviso + processo /learn ! di dedup).
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-008 · HAL

- **Credenza:** **Cosa:** (1) lezione «index git disallineato»: grep negativo su HEAD ≠ transazione persa — riseminare read-tree prima di concludere (promossa in tool-pitfalls §replay/stale, variante nova); (2) le lezioni di canale di questa catena (replay/stale, ghost-file, asserzioni post-compattazione, multibyte/mojibake, sh process substitution, parametri numerici stringificati) risultano TUTTE già recepite in 1.11.5-1.11.7 — consolidamento senza nuovo gap, check di copertura prima di aggiungere bullet.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-009 · HAL

- **Credenza:** **Cosa:** chiuso lo slice HT-090 (retry/backoff di `mcp_registry.call`,19) test-first nel worktree `slice/mcp-retry`: 10 RED con ragione giusta (`unexpected keyword argument 'retry'`, chiave `retries` assente nella telemetria), passaggio Driver su `mcp_registry.py`, suite completa verde (607 test, skipped=1, exit 0). Due fatti nuovi: dopo `agent-worktree.sh new` gli anchor dei patch vanno riletti dal worktree — nel main checkout sporco l'anchor letto lì era stale e l'assert è fallito a riga 10 (nessuna scrittura parziale grazie alla pre-validazione dei count); e `skill_read` sul comando L0 `slice` risponde «skill sconosciuta», mentre il tool `skill` risolve la globale.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** #designpattern
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-010 · HAL

- **Credenza:** **Cosa:** consolidate le tre lezioni della transazione di re-pin [sync:safe] degli 8 L1 su `a-agentzero` 1.24.0 (e chiusure): (1) `agent-commit.sh -m` accetta solo il PATH del file messaggio — la stringa inline produce «file messaggio inesistente», nessun commit, uscita morbida: in catena con push a valle il risultato sembra un successo («Everything up-to-date»); regole: messaggio sempre via file con path assoluto e verifica HEAD prima della push; (2) `--ff-only` non è un'opzione di `git push` (vive in pull/merge): «opzione sconosciuta» + usage troncati nel tail che mascherano il fallimento — la verità è `status -sb` dopo la catena, e la cintura del canone è il confronto ls-remote; (3) il pin di un figlio è artefatto derivato dal bump del padre: il patch-bump di `a-harness` 1.12.4→1.12.5 ha reso STALE la project-skill `harness-hal` (pinnata 1.12.4), preso solo da `make -C agents version-chains` (il root Makefile non ha quella regola; la cintura pre-commit del root da sola non basta). Risolto nello stesso commit: re-pin 1.12.5 + bump 1.1.13 + changelog + rigenerazione toth. (4) Aftermath di land parallelo: il land del worktree ha pushato `fee36be` mentre il master locale aveva commit non pushati → divergenza 1/1; recupero lineare con `git rebase origin/master` (mai merge di riconciliazione su catene master) e push successivo.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-011 · HAL

- **Credenza:** **Destinazione:** tool-pitfalls (1); registro (2, anti-duplicazione).
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-012 · HAL

- **Credenza:** **Destinazione:** tool-pitfalls (2 — §Sessioni parallele, §Path dei comandi L0); registro (1).
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-013 · HAL

- **Credenza:** **Destinazione:** tool-pitfalls (3 — variante §Sessioni parallele msg-file, nuovo bullet §Push HTTPS `--ff-only`, nuovo bullet §Registri condivisi cascata pin); registro (2).
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-014 · HAL

- **Credenza:** **Stato:** promossa learn 1.11.13. Segnalato drift (non risolto qui): `learn/SKILL.md` §Registri impone `product/session-learnings.md`, ma lo script a riga 78 usa `--log agents/session-learnings.md` e le registrazioni 1.11.9–1.11.12 del CHANGELOG stanno lì — i due file divergono. Da comporre in slice dedicato.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-015 · HAL

- **Credenza:** **Cosa**: `/todo regen+clean+flush` con sessioni parallele sullo stesso file: rigenerazione/pulizia di ToDo.md a più mani. Due lezioni: (1) un `sha256sum` multi-path può riportare una riga replay per un file inesistente — `/var/www/hal_laya/ToDo.md` non esiste, eppure l'uscita mostrava lo stesso hash del ToDo radice («mirror cross-repo» era una lettura falsa); (2) due `git checkout HEAD -- ToDo.md` per annullare i miei edit hanno azzerato due volte contenuti altrui in gara (HT-073/088, poi HT-097/098 appena aggiunti dalla sorella) — 2ª occorrenza del caso rv1213.
- **Prove:** 1
- **Fonti:** sessione-todo-regen-clean-flush
- **Tag:** —
- **Cycle:** prima 2026-12-29 · ultimo 2026-12-29

## OBS-016 · HAL

- **Credenza:** **Destinazione**: tool-pitfalls — nuovo bullet in §Strumenti (`[tool: bash]` — hash per path inesistente = replay, mai claim) ed estensione del bullet §Sessioni parallele (`[repo: hal_gateway]` — 2ª occorrenza checkout distruttivo; regola: ripristina solo la tua fetta se il diff vs HEAD contiene ID non tuoi).
- **Prove:** 1
- **Fonti:** sessione-todo-regen-clean-flush
- **Tag:** —
- **Cycle:** prima 2026-12-29 · ultimo 2026-12-29

## OBS-017 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (`docs/mcp-http.md` §15; registry 6 voci).
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-018 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (target: skill harness-hal + righe tabella Target Makefile).
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-019 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-020 · Progetto

- **Credenza:** **Ambito**: repository: hal_system2, carlogandolfo_it.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-021 · HAL

- **Credenza:** **Cosa**: (1) il canale dei risultati tool ha dichiarato successi mai avvenuti (patch scritto, due commit hash inesistenti, «clean» dedotto da output vuoto) durante il ciclo fix err/warn → commit di `latency_budget.py`; smentiti da re-read indipendenti. (2) Laya CLI: clausola di canone «choice --json non emette request_hash» superata — 5 voti auto_vote registrati dall'eco CLI; e ripetere il flag `--options` non è append (argparse store: ultima vince, k=1 margin 1.0). (3) violata 3× la regola producer→consumer già in canone (write_file+terminal stesso blocco → «can't open file»).
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-022 · Progetto

- **Credenza:** **Cosa**: `mcp-gate` rosso su run verde: il gate aggrega `events/mcp-calls.jsonl` condiviso (135 non-ok dal 2026-12-10, 1 della sessione) — il rosso era storia, non regressione; la riga mancava dalla tabella mirror CI. Tecnica: prima di backfill su JSON generato, check che `json.dumps(indent=2)` riproduca il file byte-a-byte (diff −0 garantito). Corsa: /learn di sorella (copertine-raster-lane) sugli stessi registri durante il ciclo — append-only, mai checkout, àncore rilette subito prima di scrivere.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-023 · Progetto

- **Credenza:** **Cosa**: chiusa anche la parte consumer: hal_system2 rv78 (`61fc3b3`, use case `lane-image-gen.yaml`) già committato e pushato da sessione parallela; carlogandolfo_it `ac0b115` (pushato, deploy Railway `success`): `gen_article_panels.py` default `image-gen`, HTTP diretto, parser doppio (URL OSS + `data:`), retry 3x, fallback `PANEL_MODEL=harness-image`; 17 pannelli 860×1179 generati e agganciati a `og.image`/`art.image`. Il repo non ha ToDo/.agents/docs: lo script (docstring + commenti) è il canone, nessun file creato (anti-rigonfiamento).
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-024 · HAL

- **Credenza:** **Cosa**: consolidate le lezioni media-lane della transazione copertine raster (carlogandolfo): (1) rifiutata la «simulazione di non automazione» — il segnale del gate (tools/tracce) non si fabbrica, la manopola umana è l'allow-list `SYSTEM2_LANE_USE_CASES`; (2) modello inesistente upstream — qwen-image-3.5 assente da ogni lane sondato live, abilitazione impossibile alla radice; (3) il gate confronta il token `model`, le use case sono chiavate per id: allow-list dangling passa il gate e muore al routing (rv78: id `image-gen` → `qwen-image-3.0-pro`); (4) MCP `system2_chat` perde l'URL nativo lane (OSS firmata, non b64) → media via HTTP diretto :8910, body a blocchi; (5) porta da registro (8910, non la 9093 a memoria); (6) taglio silenzioso `mcp_registry` a 30s sulle chiamate lunghe. Canonizzato in docs/mcp-http.md §15.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-025 · Progetto

- **Credenza:** **Cosa**: shebang warning risolta col modo file (`chmod +x`), non col contenuto; fix di tipo su `max(key=shares.get)` (accesso diretto alla chiave) e `datetime.UTC`. Le 12 warning residue del riepilogo progetto vivono in file untracked della sorella HT-101 (`benchmark/pi/`, `benchmark/runner/pi_run.py`): non toccate.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-026 · HAL

- **Credenza:** **Cosa**: un `edit_file` riporta successo ma il diff porta 25 righe di riformattazione del formatter dell'editor in zone non toccate; rimedio checkout+script con assert àncora (diff finale +96/−0). Seconda: `${PIPESTATUS[0]}` non esiste in sh (exit finto). Terza: frammento CJK nel file-messaggio di commit generato — colto dallo sweep di chiusura prima della proposta. Quarta: claim ereditato da un riepilogo compattato con citazioni fabbricate («2 test che chiedono l'apertura di HT-091» con path:line e hash di commit inesistenti: grep storico vuoto, cat-file fallito) — la classe si aggrava: dal compattato ri-derivare ogni coordinata concreta.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-027 · HAL

- **Credenza:** **Destinazione**: docs §15; registry (6 voci: 4 P1, 2 P2). Nessuna SKILL toccata → nessun bump.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-028 · Progetto

- **Credenza:** **Destinazione**: harness-hal (riga `mcp-gate` in tabella + nota), promossa 1.1.14→1.1.15; JSON-check e append-sicuro restano nel registro (una sessione; candidate tool-pitfalls alla seconda occorrenza).
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-029 · Progetto

- **Credenza:** **Destinazione**: registro-only (chmod: singola occorrenza; «non toccare untracked altrui» è già in §Sessioni parallele).
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-030 · Progetto

- **Credenza:** **Destinazione**: solo changelog (nessun target di progetto nel consumer).
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-031 · HAL

- **Credenza:** **Destinazione**: tool-pitfalls — nuovi bullet §Batch edit_file, variante §sh/dash (PIPESTATUS), ricorrenza §Frammenti CJK, estensione §Asserzioni ereditate (3ª occorrenza, citazioni fabbricate dal compattato).
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-032 · HAL

- **Credenza:** **Destinazione**: tool-pitfalls — rev. bullet `router.py choice` (hash superato + forma argv canonica), ricorrenza «successo fabbricato» in §canale replay/stale, evidenza sulla regola producer→consumer. Nessuna regola nuova: classi esistenti rafforzate.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-033 · Progetto

- **Credenza:** **Stato**: consolidata qui; follow-up compressione PNG (~1.3 MB cad.) proposto ma non confermato → non in ToDo.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-034 · HAL

- **Credenza:** **Stato**: consolidata qui; osservazioni rigenerate con learn_consolidate.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-035 · Progetto

- **Credenza:** **Stato**: consolidate qui; nessuna ToDo nuova (residuali già su HT-091 open e HT-101 finestra).
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-036 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (`benchmark/gold_set/`, facade hal_system1).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-037 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (`benchmark/pi/`, `benchmark/runner/pi_*.py` — primo commit di questi file).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-038 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (`docs/40`, `docs/38`, registro).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-039 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (`global_config.py`, `docs/38` §Allineamento).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-040 · HAL

- **Credenza:** **Cosa**: canone allineato al modello reale di Zed per il pilota Pi: `ACTIVE_MODEL_NAME` → «Qwen 3.8 Flash» + display key in `MODEL_CAPABILITIES` (pattern Gemini: display+path; senza, il lookup capacità ricade sui default). 664 unit OK; `eval-shadow` verde (155 casi, 89.68%) prima del commit; `eval-suite` GREEN 7/7 (gold 0.3496, shadow keep); `check-calibration` N/A documentato (artefatto assente in ROOT). Guardie: `pi_run.py doctor` confronta la triade `ACTIVE_MODEL_NAME`/`defaults.model`/`expected_model` — vanno mosse nella stessa transazione.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-041 · Progetto

- **Credenza:** **Cosa**: fatti upstream Pi consolidati dal pilota: usage cumulativa per risposta assistant (somma ai `message_end`), nessun permission system (container = confine, verify resta sull'host: il braccio sandboxato non può rendersi verde l'oracolo), `models.json` con interpolazione `${ENV}` (nessuna chiave su disco), qwen3.8-flash senza thinking → `defaults.thinking=off` (`pi --list-models` in container: 128K ctx, 16.4K max-out), kill del client `docker run` non ferma il container (al timeout serve `docker kill`).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-042 · Progetto

- **Credenza:** **Cosa**: il «documento GEO» creduto esistente in `docs/` non esisteva (ls/grep: nessun corpo; l'indice non elenca i numerati). Due `edit_file` su docs/38/docs/20 dichiarati «success» non erano a terra (docs/20 è inesistente); riscritti e verificati con grep post-scrittura. Metodo GEO scritto ex novo in `docs/40_geo_misura.md`: 4 metriche con fonte e soglia «da pre-registrare dopo il baseline», zero numeri di memoria. Il registro stesso si è rivelato più recente del tail letto (sessioni sorelle appendono): àncora riletta subito prima di scrivere.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-043 · Progetto

- **Credenza:** **Cosa**: misura System 1 sui 10 item gold via `laya_routing` (facade, purpose dichiarato): match grezzo 4/10, 5 miss in `escalate_system2` (astensione onesta, decide S2), 1 solo silent miss (c010 gold=forzare_scelta, sel=astensione con rec=system1_direct). Nessuna riqualifica sui dati d'oro: il silent miss torna in calibrazione tramite voti outcome, non coi gold.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-044 · Progetto

- **Credenza:** **Destinazione**: docs/40 (metodo); registro (classe «success senza rilettura» — ricaduta in tool-pitfalls §canale replay/stale già registrata dalla sorella ht101 qui sopra, quindi non duplicata in skill).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-045 · HAL

- **Credenza:** **Destinazione**: registro + docs/38 (bullet «modello di interfaccia = voce di registro/policy»); nessuna SKILL toccata → nessun bump.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-046 · Progetto

- **Credenza:** **Destinazione**: registro-only (fatti di fornitore, candidati tool-pitfalls alla seconda occorrenza).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-047 · Progetto

- **Credenza:** **Destinazione**: registro-only (prima occorrenza della classe «raw match vs silent miss» come metrica di abstention).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-048 · Progetto

- **Credenza:** **Stato**: consolidata qui e in docs/40.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-049 · HAL

- **Credenza:** **Stato**: consolidata qui.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02
