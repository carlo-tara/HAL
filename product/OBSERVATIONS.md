# Osservazioni consolidate — HAL

> GENERATA da `learn_consolidate.py` su `session-learnings.md` · 2027-01-02 14:15 UTC — non editare a
> mano: la fonte è il registro; rigenerare con `/learn !` o CLI.

| id | credenza | prove | P | ultimo |
| -- | -------- | ----- | - | ------ |
| OBS-001 | **Stato**: consolidata qui. | 5 | — | 2027-01-02 |
| OBS-002 | **Stato**: consolidata in tool-pitfalls.md. | 4 | — | 2027-01-02 |
| OBS-003 | **Ambito**: repository: hal_gateway. | 3 | — | 2027-01-01 |
| OBS-004 | **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.18. | 3 | — | 2027-01-01 |
| OBS-005 | **Stato**: registrata. | 3 | — | 2027-01-02 |
| OBS-006 | **Stato:** promossa learn 1.11.14. | 2 | — | 2026-12-14 |
| OBS-007 | **Ambito:** canone `hal_gateway` (`tool-pitfalls.md`, `harness-hal` 1.1.13, catene L1, stato master ffdf71a→d9314ea pushato); allucinazione auto-inflitta esclusa dal consolidamento: gli path `agents/a-agentzero/scripts/` vs `agents/scripts/` (AGENTS.md) e il target inesistente `test-contract` sono fatti già nel canone, non nuove lezioni. | 1 | — | 2026-12-14 |
| OBS-008 | **Ambito:** hal_gateway canone (`mcp_registry.py`, `tests/test_mcp_registry.py`); lato test: `mock.patch.dict(os.environ, {VAR: None})` non rimuove una variabile assente — KeyError al ripristino, usare `os.environ.pop` + `addCleanup`. | 1 | — | 2026-12-14 |
| OBS-009 | **Ambito:** trasversale (stato git su repo condiviso + processo /learn ! di dedup). | 1 | — | 2026-12-14 |
| OBS-010 | **Cosa:** (1) lezione «index git disallineato»: grep negativo su HEAD ≠ transazione persa — riseminare read-tree prima di concludere (promossa in tool-pitfalls §replay/stale, variante nova); (2) le lezioni di canale di questa catena (replay/stale, ghost-file, asserzioni post-compattazione, multibyte/mojibake, sh process substitution, parametri numerici stringificati) risultano TUTTE già recepite in 1.11.5-1.11.7 — consolidamento senza nuovo gap, check di copertura prima di aggiungere bullet. | 1 | — | 2026-12-14 |
| OBS-011 | **Cosa:** chiuso lo slice HT-090 (retry/backoff di `mcp_registry.call`,19) test-first nel worktree `slice/mcp-retry`: 10 RED con ragione giusta (`unexpected keyword argument 'retry'`, chiave `retries` assente nella telemetria), passaggio Driver su `mcp_registry.py`, suite completa verde (607 test, skipped=1, exit 0). Due fatti nuovi: dopo `agent-worktree.sh new` gli anchor dei patch vanno riletti dal worktree — nel main checkout sporco l'anchor letto lì era stale e l'assert è fallito a riga 10 (nessuna scrittura parziale grazie alla pre-validazione dei count); e `skill_read` sul comando L0 `slice` risponde «skill sconosciuta», mentre il tool `skill` risolve la globale. | 1 | — | 2026-12-14 |
| OBS-012 | **Cosa:** consolidate le tre lezioni della transazione di re-pin [sync:safe] degli 8 L1 su `a-agentzero` 1.24.0 (e chiusure): (1) `agent-commit.sh -m` accetta solo il PATH del file messaggio — la stringa inline produce «file messaggio inesistente», nessun commit, uscita morbida: in catena con push a valle il risultato sembra un successo («Everything up-to-date»); regole: messaggio sempre via file con path assoluto e verifica HEAD prima della push; (2) `--ff-only` non è un'opzione di `git push` (vive in pull/merge): «opzione sconosciuta» + usage troncati nel tail che mascherano il fallimento — la verità è `status -sb` dopo la catena, e la cintura del canone è il confronto ls-remote; (3) il pin di un figlio è artefatto derivato dal bump del padre: il patch-bump di `a-harness` 1.12.4→1.12.5 ha reso STALE la project-skill `harness-hal` (pinnata 1.12.4), preso solo da `make -C agents version-chains` (il root Makefile non ha quella regola; la cintura pre-commit del root da sola non basta). Risolto nello stesso commit: re-pin 1.12.5 + bump 1.1.13 + changelog + rigenerazione toth. (4) Aftermath di land parallelo: il land del worktree ha pushato `fee36be` mentre il master locale aveva commit non pushati → divergenza 1/1; recupero lineare con `git rebase origin/master` (mai merge di riconciliazione su catene master) e push successivo. | 1 | — | 2026-12-14 |
| OBS-013 | **Destinazione:** tool-pitfalls (1); registro (2, anti-duplicazione). | 1 | — | 2026-12-14 |
| OBS-014 | **Destinazione:** tool-pitfalls (2 — §Sessioni parallele, §Path dei comandi L0); registro (1). | 1 | — | 2026-12-14 |
| OBS-015 | **Destinazione:** tool-pitfalls (3 — variante §Sessioni parallele msg-file, nuovo bullet §Push HTTPS `--ff-only`, nuovo bullet §Registri condivisi cascata pin); registro (2). | 1 | — | 2026-12-14 |
| OBS-016 | **Stato:** promossa learn 1.11.13. Segnalato drift (non risolto qui): `learn/SKILL.md` §Registri impone `product/session-learnings.md`, ma lo script a riga 78 usa `--log agents/session-learnings.md` e le registrazioni 1.11.9–1.11.12 del CHANGELOG stanno lì — i due file divergono. Da comporre in slice dedicato. | 1 | — | 2026-12-14 |
| OBS-017 | **Cosa**: `/todo regen+clean+flush` con sessioni parallele sullo stesso file: rigenerazione/pulizia di ToDo.md a più mani. Due lezioni: (1) un `sha256sum` multi-path può riportare una riga replay per un file inesistente — `/var/www/hal_laya/ToDo.md` non esiste, eppure l'uscita mostrava lo stesso hash del ToDo radice («mirror cross-repo» era una lettura falsa); (2) due `git checkout HEAD -- ToDo.md` per annullare i miei edit hanno azzerato due volte contenuti altrui in gara (HT-073/088, poi HT-097/098 appena aggiunti dalla sorella) — 2ª occorrenza del caso rv1213. | 1 | — | 2026-12-29 |
| OBS-018 | **Destinazione**: tool-pitfalls — nuovo bullet in §Strumenti (`[tool: bash]` — hash per path inesistente = replay, mai claim) ed estensione del bullet §Sessioni parallele (`[repo: hal_gateway]` — 2ª occorrenza checkout distruttivo; regola: ripristina solo la tua fetta se il diff vs HEAD contiene ID non tuoi). | 1 | — | 2026-12-29 |
| OBS-019 | **Ambito**: repository: hal_gateway (`docs/mcp-http.md` §15; registry 6 voci). | 1 | — | 2027-01-01 |
| OBS-020 | **Ambito**: repository: hal_gateway (target: skill harness-hal + righe tabella Target Makefile). | 1 | — | 2027-01-01 |
| OBS-021 | **Ambito**: repository: hal_gateway. | 1 | — | 2027-01-01 |
| OBS-022 | **Ambito**: repository: hal_system2, carlogandolfo_it. | 1 | — | 2027-01-01 |
| OBS-023 | **Cosa**: (1) il canale dei risultati tool ha dichiarato successi mai avvenuti (patch scritto, due commit hash inesistenti, «clean» dedotto da output vuoto) durante il ciclo fix err/warn → commit di `latency_budget.py`; smentiti da re-read indipendenti. (2) Laya CLI: clausola di canone «choice --json non emette request_hash» superata — 5 voti auto_vote registrati dall'eco CLI; e ripetere il flag `--options` non è append (argparse store: ultima vince, k=1 margin 1.0). (3) violata 3× la regola producer→consumer già in canone (write_file+terminal stesso blocco → «can't open file»). | 1 | — | 2027-01-01 |
| OBS-024 | **Cosa**: `mcp-gate` rosso su run verde: il gate aggrega `events/mcp-calls.jsonl` condiviso (135 non-ok dal 2026-12-10, 1 della sessione) — il rosso era storia, non regressione; la riga mancava dalla tabella mirror CI. Tecnica: prima di backfill su JSON generato, check che `json.dumps(indent=2)` riproduca il file byte-a-byte (diff −0 garantito). Corsa: /learn di sorella (copertine-raster-lane) sugli stessi registri durante il ciclo — append-only, mai checkout, àncore rilette subito prima di scrivere. | 1 | — | 2027-01-01 |
| OBS-025 | **Cosa**: chiusa anche la parte consumer: hal_system2 rv78 (`61fc3b3`, use case `lane-image-gen.yaml`) già committato e pushato da sessione parallela; carlogandolfo_it `ac0b115` (pushato, deploy Railway `success`): `gen_article_panels.py` default `image-gen`, HTTP diretto, parser doppio (URL OSS + `data:`), retry 3x, fallback `PANEL_MODEL=harness-image`; 17 pannelli 860×1179 generati e agganciati a `og.image`/`art.image`. Il repo non ha ToDo/.agents/docs: lo script (docstring + commenti) è il canone, nessun file creato (anti-rigonfiamento). | 1 | — | 2027-01-01 |
| OBS-026 | **Cosa**: consolidate le lezioni media-lane della transazione copertine raster (carlogandolfo): (1) rifiutata la «simulazione di non automazione» — il segnale del gate (tools/tracce) non si fabbrica, la manopola umana è l'allow-list `SYSTEM2_LANE_USE_CASES`; (2) modello inesistente upstream — qwen-image-3.5 assente da ogni lane sondato live, abilitazione impossibile alla radice; (3) il gate confronta il token `model`, le use case sono chiavate per id: allow-list dangling passa il gate e muore al routing (rv78: id `image-gen` → `qwen-image-3.0-pro`); (4) MCP `system2_chat` perde l'URL nativo lane (OSS firmata, non b64) → media via HTTP diretto :8910, body a blocchi; (5) porta da registro (8910, non la 9093 a memoria); (6) taglio silenzioso `mcp_registry` a 30s sulle chiamate lunghe. Canonizzato in docs/mcp-http.md §15. | 1 | — | 2027-01-01 |
| OBS-027 | **Cosa**: shebang warning risolta col modo file (`chmod +x`), non col contenuto; fix di tipo su `max(key=shares.get)` (accesso diretto alla chiave) e `datetime.UTC`. Le 12 warning residue del riepilogo progetto vivono in file untracked della sorella HT-101 (`benchmark/pi/`, `benchmark/runner/pi_run.py`): non toccate. | 1 | — | 2027-01-01 |
| OBS-028 | **Cosa**: un `edit_file` riporta successo ma il diff porta 25 righe di riformattazione del formatter dell'editor in zone non toccate; rimedio checkout+script con assert àncora (diff finale +96/−0). Seconda: `${PIPESTATUS[0]}` non esiste in sh (exit finto). Terza: frammento CJK nel file-messaggio di commit generato — colto dallo sweep di chiusura prima della proposta. Quarta: claim ereditato da un riepilogo compattato con citazioni fabbricate («2 test che chiedono l'apertura di HT-091» con path:line e hash di commit inesistenti: grep storico vuoto, cat-file fallito) — la classe si aggrava: dal compattato ri-derivare ogni coordinata concreta. | 1 | — | 2027-01-01 |
| OBS-029 | **Destinazione**: docs §15; registry (6 voci: 4 P1, 2 P2). Nessuna SKILL toccata → nessun bump. | 1 | — | 2027-01-01 |
| OBS-030 | **Destinazione**: harness-hal (riga `mcp-gate` in tabella + nota), promossa 1.1.14→1.1.15; JSON-check e append-sicuro restano nel registro (una sessione; candidate tool-pitfalls alla seconda occorrenza). | 1 | — | 2027-01-01 |
| OBS-031 | **Destinazione**: registro-only (chmod: singola occorrenza; «non toccare untracked altrui» è già in §Sessioni parallele). | 1 | — | 2027-01-01 |
| OBS-032 | **Destinazione**: solo changelog (nessun target di progetto nel consumer). | 1 | — | 2027-01-01 |
| OBS-033 | **Destinazione**: tool-pitfalls — nuovi bullet §Batch edit_file, variante §sh/dash (PIPESTATUS), ricorrenza §Frammenti CJK, estensione §Asserzioni ereditate (3ª occorrenza, citazioni fabbricate dal compattato). | 1 | — | 2027-01-01 |
| OBS-034 | **Destinazione**: tool-pitfalls — rev. bullet `router.py choice` (hash superato + forma argv canonica), ricorrenza «successo fabbricato» in §canale replay/stale, evidenza sulla regola producer→consumer. Nessuna regola nuova: classi esistenti rafforzate. | 1 | — | 2027-01-01 |
| OBS-035 | **Stato**: consolidata qui; follow-up compressione PNG (~1.3 MB cad.) proposto ma non confermato → non in ToDo. | 1 | — | 2027-01-01 |
| OBS-036 | **Stato**: consolidata qui; osservazioni rigenerate con learn_consolidate. | 1 | — | 2027-01-01 |
| OBS-037 | **Stato**: consolidate qui; nessuna ToDo nuova (residuali già su HT-091 open e HT-101 finestra). | 1 | — | 2027-01-01 |
| OBS-038 | **Ambito**: Progetto (benchmark/pi). | 1 | — | 2027-01-02 |
| OBS-039 | **Ambito**: Progetto (pilota Pi / consumo System 2 da runner). | 1 | — | 2027-01-02 |
| OBS-040 | **Ambito**: repository: hal_gateway (`benchmark/gold_set/`, facade hal_system1). | 1 | — | 2027-01-02 |
| OBS-041 | **Ambito**: repository: hal_gateway (`benchmark/pi/RISULTATI.md`). | 1 | — | 2027-01-02 |
| OBS-042 | **Ambito**: repository: hal_gateway (`benchmark/pi/`, `benchmark/runner/pi_*.py` — primo commit di questi file). | 1 | — | 2027-01-02 |
| OBS-043 | **Ambito**: repository: hal_gateway (`benchmark/pi/fixtures/verify_services.py`). | 1 | — | 2027-01-02 |
| OBS-044 | **Ambito**: repository: hal_gateway (`config.pricing`, README §4); il docs token-plan vive in hal_system2 (non toccato qui). | 1 | — | 2027-01-02 |
| OBS-045 | **Ambito**: repository: hal_gateway (`docs/40`, `docs/38`, registro). | 1 | — | 2027-01-02 |
| OBS-046 | **Ambito**: repository: hal_gateway (`global_config.py`, `docs/38` §Allineamento). | 1 | — | 2027-01-02 |
| OBS-047 | **Ambito**: repository: hal_gateway (`pi_acp_run.py`, `~/.config/zed/settings.json` esterno). | 1 | — | 2027-01-02 |
| OBS-048 | **Ambito**: repository: hal_gateway (`pi_run.py zed-durations`, record). | 1 | — | 2027-01-02 |
| OBS-049 | **Ambito**: repository: hal_gateway (canale tool dell'agente). | 1 | — | 2027-01-02 |
| OBS-050 | **Ambito**: repository: hal_gateway (canone learn) ← hal_system2 (origine osservazioni). | 1 | — | 2027-01-02 |
| OBS-051 | **Ambito**: repository: hal_gateway (edit automatici via script/pattern). | 1 | — | 2027-01-02 |
| OBS-052 | **Ambito**: repository: hal_gateway (file tool + protocollo worktree multi-sessione). | 1 | — | 2027-01-02 |
| OBS-053 | **Ambito**: repository: hal_gateway (lock cooperativi agent-commit/land). | 1 | — | 2027-01-02 |
| OBS-054 | **Ambito**: repository: hal_gateway (protocollo) ← hal_system1, hal_system2 (evidenza). | 1 | — | 2027-01-02 |
| OBS-055 | **Ambito**: repository: hal_system2 (hal_system2 `b51d545` su master; attivo post-rebuild → HT-105). | 1 | — | 2027-01-02 |
| OBS-056 | **Cosa**: ACP misurato per davvero: adapter di terze parti `svkozak/pi-acp` 0.0.36 (nel registry ACP di Zed, npm) — il mio «Pi non espone ACP» era vero solo sul monorepo upstream. Headless (`pi_acp_run.py`): payload notifiche annidato in `params.update`; auto-allow su `session/request_permission`; lane TP verificata (`token-plan.maas.qwencloudapi.com/compatible-mode/v1`, 25 modelli incl. flash, ping 31× sotto listino); attrito: `session/new` non vincola il cwd → path-escape dei deliverable. Lesson di canone: la domanda «esiste lintegrazione X» va posta a registry/ecosistema, non solo al repo upstream. | 1 | — | 2027-01-02 |
| OBS-057 | **Cosa**: API :8910 post-redeploy 2027-01-02: vecchio `POST /v1/services/<sid>/chat` rimosso (404), superficie reale `POST /v1/chat/completions` + Bearer `SYSTEM2_API_KEY`; lane Token Plan serve `qwen/qwen3.8-flash` (id catalogo; prefisso `orcarouter/` → 400 a monte) solo a traffico interattivo = tools nel body, il non-interactive cade sulla payg dove il modello non c'è → 404 upstream. Un tool no-op sblocca il braccio single-shot senza riaprire il loop. | 1 | — | 2027-01-02 |
| OBS-058 | **Cosa**: Token Plan validato su export console 270102: Individual Standard 80.000 crediti ($17), notte «40% Discount Nights» (i docs 2026-12-13 dicevano 60% → obsoleto, corretto nei note), tariffa diurna 60/188/12 cr/1M confermata; Credit Pack 20.000 quasi esaurito (27,59 residui); l'intera suite 4×12 vale ~92 crediti ≈ $0,02 (0,19% del ciclo) — il benchmark non incide sul piano, ma la verifica per-braccio richiede il filtro «Group by Model» del console che l'export statico non contiene. | 1 | — | 2027-01-02 |
| OBS-059 | **Cosa**: `edit_file`/`read_file` sono scoped al project root e rifiutano i path fuori dal progetto («not in the project»): i worktree di `agent-worktree.sh` (sotto `/var/www/.wt/`) non sono modificabili con i file tool da una sessione con root sul main. Workaround: lavorare nel checkout main (file committed/puliti, `agent-commit.sh` isola l'index), editare via terminal, o aprire una sessione Zed con root nel worktree. | 1 | — | 2027-01-02 |
| OBS-060 | **Cosa**: bug d'oracolo con sintomo ingannevole: T04 rosso in TUTTI i bracci con «Extra data: char 2» — la fixture leggeva `argv[0]` (il proprio percorso) come JSON. Regola: se bracci indipendenti falliscono lo stesso task, prima ispeziona l'oracolo, poi i modelli. Fixata la working copy (commit 257b3f), ri-verificati i deliverable (contenuti sempre corretti): i falsi rossi sono archiviati in history con nota di recheck. | 1 | — | 2027-01-02 |
| OBS-061 | **Cosa**: canone allineato al modello reale di Zed per il pilota Pi: `ACTIVE_MODEL_NAME` → «Qwen 3.8 Flash» + display key in `MODEL_CAPABILITIES` (pattern Gemini: display+path; senza, il lookup capacità ricade sui default). 664 unit OK; `eval-shadow` verde (155 casi, 89.68%) prima del commit; `eval-suite` GREEN 7/7 (gold 0.3496, shadow keep); `check-calibration` N/A documentato (artefatto assente in ROOT). Guardie: `pi_run.py doctor` confronta la triade `ACTIVE_MODEL_NAME`/`defaults.model`/`expected_model` — vanno mosse nella stessa transazione. | 1 | — | 2027-01-02 |
| OBS-062 | **Cosa**: fatti upstream Pi consolidati dal pilota: usage cumulativa per risposta assistant (somma ai `message_end`), nessun permission system (container = confine, verify resta sull'host: il braccio sandboxato non può rendersi verde l'oracolo), `models.json` con interpolazione `${ENV}` (nessuna chiave su disco), qwen3.8-flash senza thinking → `defaults.thinking=off` (`pi --list-models` in container: 128K ctx, 16.4K max-out), kill del client `docker run` non ferma il container (al timeout serve `docker kill`). | 1 | — | 2027-01-02 |
| OBS-063 | **Cosa**: il canale tool può collassare output multiriga in una riga sola (troncando il resto), soprattutto su grep/log lunghi — workaround: `fold -s -w 110`, chunk da ~15-40 righe, dump su `.tmp-*.txt` + `read_file` con `start_line/end_line`, base64 per code ostinate. Variante nuova della famiglia OBS-028 (collasso, non stale/replay). | 1 | — | 2027-01-02 |
| OBS-064 | **Cosa**: il «documento GEO» creduto esistente in `docs/` non esisteva (ls/grep: nessun corpo; l'indice non elenca i numerati). Due `edit_file` su docs/38/docs/20 dichiarati «success» non erano a terra (docs/20 è inesistente); riscritti e verificati con grep post-scrittura. Metodo GEO scritto ex novo in `docs/40_geo_misura.md`: 4 metriche con fonte e soglia «da pre-registrare dopo il baseline», zero numeri di memoria. Il registro stesso si è rivelato più recente del tail letto (sessioni sorelle appendono): àncora riletta subito prima di scrivere. | 1 | — | 2027-01-02 |
| OBS-065 | **Cosa**: la coda di produzione con oracolo ha funzionato al primo colpo: 3 job estratti dai cluster telemetrici hal_system2 (canary quota, gate raster, triage TDD) → 3/3 first-pass green in container; `--queue` riusa `load_tasks` di tasks.jsonl (campi extra tipo `_why` tollerati, same schema seed/verify_cmd). | 1 | — | 2027-01-02 |
| OBS-066 | **Cosa**: land di `agent-worktree.sh` non funziona sui repo consumer: `origin/master` hard-coded (hal_system1 ha `main` → «no commits to land» falso), guardie `agents/scripts/` invocate sempre e morte se assenti (hal_system2: `check-version-changelog.sh` non c'è), check «sporco» che conta anche `__pycache__` ignorati. Ricetta manuale: merge-base --is-ancestor sul default reale, suite del repo, push con refspec dalla main checkout, ls-remote == sha, cleanup solo dopo. Recidiva evitata per un pelo: `branch -D` eseguito con push fallito (errore opaco da worktree in cancellazione) ha lasciato b51d545 raggiungibile solo per object id. | 1 | — | 2027-01-02 |
| OBS-067 | **Cosa**: lock git — un `flock -n` fallito non prova che sia stuck (holder transiente); cross-checkare `/proc/locks` (inode da `stat -c %i`) e `/proc/*/fd` prima di attendere o forzare; land/agent-commit usano già `flock -w 120`. | 1 | — | 2027-01-02 |
| OBS-068 | **Cosa**: misura System 1 sui 10 item gold via `laya_routing` (facade, purpose dichiarato): match grezzo 4/10, 5 miss in `escalate_system2` (astensione onesta, decide S2), 1 solo silent miss (c010 gold=forzare_scelta, sel=astensione con rec=system1_direct). Nessuna riqualifica sui dati d'oro: il silent miss torna in calibrazione tramite voti outcome, non coi gold. | 1 | — | 2027-01-02 |
| OBS-069 | **Cosa**: obbligo telemetria «quando, quale, perché» non copriva il traffico HTTP diretto ai service: 6.5k+ chat/giorno su :8910 non lasciano nessuna riga request-level (events.jsonl fermo a ottobre, middleware registra solo Prometheus in memoria). Chiuso sul service: riga JSON per richiesta con caller/purpose/trace dagli header X-HAL-* (letti nel middleware: sopravvivono ai 401/403 pre-route), model/stream/tools dallo state post-parse, sink fail-safe. | 1 | — | 2027-01-02 |
| OBS-070 | **Cosa**: promozione L0 di 6 osservazioni da `hal_system2` (brief `inbox/learn-promote-L0-2027-01-02.md`, ok utente esplicito 2027-01-02 — condizione (b) consolidation-targets) in `tool-pitfalls.md`: OBS-014 (quoting `python3 -c`/`bash -c` → heredoc `<<'PY'`), OBS-017 (parser free-form: aggregare continuation lines), OBS-019 (identità JSONL su contenuto semantico, non ID sequenziali), OBS-020 (orchestratore multi-backend: una source of truth + merge), OBS-023 (pipeline multi-backend: facade unico ingresso), OBS-026 (promozione cross-progetto via brief). OBS-028 NON promosso (già coperto da §«Canale tool: collasso di output multiriga»). Il bug di troncamento parser (OBS-017) è presente anche nel canone hal_gateway `learn_consolidate.py`: fix tracciato in attività dedicata (cfr. HT-103 drift renderer). | 1 | — | 2027-01-02 |
| OBS-071 | **Cosa**: specchio finale a 12 task × 4 bracci (stesso modello, worktree pulite, oracoli a exit code): zed 12/12 prima-passate a 111s mediana; pi 12/12 a 41s; pi_nomcp 11/12 (perde T03, −8pp); pi_acp 9/12 per path-escape (contenuti 12/12 corretti). Costo a pari lane (Token Plan): mediana di parità (0,000342 vs 0,000359 $/task), media credituale pi +28,6% (context più pesante: Σ 25,45 vs 19,79 cr). Consiglio: abilitare Pi come esecutore headless di batch (arm `pi`, container), NON come sostituto ACP di Zed (attrito di percorso + costo). Interfaccia utente resta Zed; Pi è secondo motore verificabile. | 1 | — | 2027-01-02 |
| OBS-072 | **Cosa**: telemetria token di Zed recuperata senza dashboard: `~/.local/share/zed/logs/telemetry.log` ha eventi «Agent Thread … Usage Updated» con `thread_id` (= `session_id` dello spawn = id in threads.db), `prompt_id`, input/output/cache; gli snapshot sono cumulativi per prompt → max per `prompt_id` e somma tra prompt; il filtro deve essere substring (la stringa quotata non matcha mai). Wall seriali: created→updated in threads.db (ro, busy_timeout); batch paralleli gonfiano il wall di coda → rifarli seriali. | 1 | — | 2027-01-02 |
| OBS-073 | **Cosa**: àncore di edit automatici sull'header di sezione integrale: un header troncato dal grep non matcha l'header reale con backtick/sottotitolo; verificare l'header (`cat -A` o grep non troncato) prima di ancorare, altrimenti l'edit fallisce in silenzio o scrive nel punto errato. | 1 | — | 2027-01-02 |
| OBS-074 | **Destinazione**: RISULTATI.md (specchio persistente + riproduzione); consiglio in questo registro. | 1 | — | 2027-01-02 |
| OBS-075 | **Destinazione**: ZED_BASELINE (sezione pi ACP aggiornata) + registro. | 1 | — | 2027-01-02 |
| OBS-076 | **Destinazione**: `agents/a-agentzero/references/worktree-land.md` §«Land su repo esterni» + bump a-agentzero 1.24.2. | 1 | — | 2027-01-02 |
| OBS-077 | **Destinazione**: `benchmark/pi/queue/2027-01.jsonl` + `docs/41` §Stato; righe history `Q0*-pi-*`. | 1 | — | 2027-01-02 |
| OBS-078 | **Destinazione**: `benchmark/runner/zed_run.py` (docstring), `benchmark/pi/config.json` (`zed_direct._doc`), `benchmark/pi/queue/2027-01.jsonl` Q01. | 1 | — | 2027-01-02 |
| OBS-079 | **Destinazione**: `tool-pitfalls.md` (6 nuove sezioni) + bump learn 1.11.23 → 1.11.24. | 1 | — | 2027-01-02 |
| OBS-080 | **Destinazione**: `tool-pitfalls.md` §«Canale tool: collasso di output multiriga» (promozione diretta, estende famiglia OBS-028). | 1 | — | 2027-01-02 |
| OBS-081 | **Destinazione**: `tool-pitfalls.md` §«File tool e worktree fuori dal progetto». | 1 | — | 2027-01-02 |
| OBS-082 | **Destinazione**: `tool-pitfalls.md` §«Lock git: cross-check /proc/locks prima di dichiarare stuck». | 1 | — | 2027-01-02 |
| OBS-083 | **Destinazione**: `tool-pitfalls.md` §«Àncore di edit: header di sezione esatti, non troncati». | 1 | — | 2027-01-02 |
| OBS-084 | **Destinazione**: config/README (già applicati, commit f3e13ed) + registro. | 1 | — | 2027-01-02 |
| OBS-085 | **Destinazione**: docs/40 (metodo); registro (classe «success senza rilettura» — ricaduta in tool-pitfalls §canale replay/stale già registrata dalla sorella ht101 qui sopra, quindi non duplicata in skill). | 1 | — | 2027-01-02 |
| OBS-086 | **Destinazione**: hal_system2 `app/metrics.py`+`app/main.py`+test contratto; `docs/41` §Stato. | 1 | — | 2027-01-02 |
| OBS-087 | **Destinazione**: metodo già in ZED_BASELINE; qui il fatto tool (candidata tool-pitfalls: seconda occorrenza del filtro substring dopo il caso grep/argv di ht101). | 1 | — | 2027-01-02 |
| OBS-088 | **Destinazione**: registro (classe «oracolo buggato finge fallimento dei modelli» — candidata tool-pitfalls alla seconda occorrenza) + history già annotata. | 1 | — | 2027-01-02 |
| OBS-089 | **Destinazione**: registro + docs/38 (bullet «modello di interfaccia = voce di registro/policy»); nessuna SKILL toccata → nessun bump. | 1 | — | 2027-01-02 |
| OBS-090 | **Destinazione**: registro-only (fatti di fornitore, candidati tool-pitfalls alla seconda occorrenza). | 1 | — | 2027-01-02 |
| OBS-091 | **Destinazione**: registro-only (prima occorrenza della classe «raw match vs silent miss» come metrica di abstention). | 1 | — | 2027-01-02 |
| OBS-092 | **Stato**: (promossa) — 6 OBS in tool-pitfalls.md; OBS-028 dedup-skipped. | 1 | — | 2027-01-02 |
| OBS-093 | **Stato**: consolidata in RISULTATI.md. | 1 | — | 2027-01-02 |
| OBS-094 | **Stato**: consolidata in worktree-land.md. | 1 | — | 2027-01-02 |
| OBS-095 | **Stato**: consolidata nei file del pilota. | 1 | — | 2027-01-02 |
| OBS-096 | **Stato**: consolidata qui e in docs/40. | 1 | — | 2027-01-02 |
| OBS-097 | **Stato**: consolidata. | 1 | — | 2027-01-02 |
| OBS-098 | **Stato**: scritta a code+test (cross-repo, non qui). | 1 | — | 2027-01-02 |

## OBS-001 · HAL

- **Credenza:** **Stato**: consolidata qui.
- **Prove:** 5
- **Fonti:** sessione-pi-pilot-qwen, sessione-pi-bench-chiusura, sessione-pi-bench-chiusura, sessione-pi-bench-chiusura, sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-002 · HAL

- **Credenza:** **Stato**: consolidata in tool-pitfalls.md.
- **Prove:** 4
- **Fonti:** sessione-learn-promote-s1, sessione-learn-promote-s1, sessione-learn-promote-s1, sessione-fix-pi-lint
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-003 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway.
- **Prove:** 3
- **Fonti:** sessione-todo-regen-clean-flush, sessione-ht091-s1-policy, sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2026-12-29 · ultimo 2027-01-01

## OBS-004 · HAL

- **Credenza:** **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.18.
- **Prove:** 3 · revisioni: 2
- **Fonti:** sessione-todo-regen-clean-flush, sessione-ht091-s1-policy, sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2026-12-29 · ultimo 2027-01-01
- _precedente:_ **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.15. (2026-12-29)
- _precedente:_ **Stato**: consolidata qui e in tool-pitfalls, promossa learn 1.11.17. (2027-01-01)

## OBS-005 · Progetto

- **Credenza:** **Stato**: registrata.
- **Prove:** 3
- **Fonti:** sessione-ht101-fix-commit, sessione-pi-pilot-qwen, sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-02

## OBS-006 · HAL

- **Credenza:** **Stato:** promossa learn 1.11.14.
- **Prove:** 2 · revisioni: 1
- **Fonti:** sessione-graph-learn-refresh-2, sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14
- _precedente:_ **Stato:** promossa 1.11.8. (2026-12-14)

## OBS-007 · HAL

- **Credenza:** **Ambito:** canone `hal_gateway` (`tool-pitfalls.md`, `harness-hal` 1.1.13, catene L1, stato master ffdf71a→d9314ea pushato); allucinazione auto-inflitta esclusa dal consolidamento: gli path `agents/a-agentzero/scripts/` vs `agents/scripts/` (AGENTS.md) e il target inesistente `test-contract` sono fatti già nel canone, non nuove lezioni.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-008 · HAL

- **Credenza:** **Ambito:** hal_gateway canone (`mcp_registry.py`, `tests/test_mcp_registry.py`); lato test: `mock.patch.dict(os.environ, {VAR: None})` non rimuove una variabile assente — KeyError al ripristino, usare `os.environ.pop` + `addCleanup`.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-009 · HAL

- **Credenza:** **Ambito:** trasversale (stato git su repo condiviso + processo /learn ! di dedup).
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-010 · HAL

- **Credenza:** **Cosa:** (1) lezione «index git disallineato»: grep negativo su HEAD ≠ transazione persa — riseminare read-tree prima di concludere (promossa in tool-pitfalls §replay/stale, variante nova); (2) le lezioni di canale di questa catena (replay/stale, ghost-file, asserzioni post-compattazione, multibyte/mojibake, sh process substitution, parametri numerici stringificati) risultano TUTTE già recepite in 1.11.5-1.11.7 — consolidamento senza nuovo gap, check di copertura prima di aggiungere bullet.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-011 · HAL

- **Credenza:** **Cosa:** chiuso lo slice HT-090 (retry/backoff di `mcp_registry.call`,19) test-first nel worktree `slice/mcp-retry`: 10 RED con ragione giusta (`unexpected keyword argument 'retry'`, chiave `retries` assente nella telemetria), passaggio Driver su `mcp_registry.py`, suite completa verde (607 test, skipped=1, exit 0). Due fatti nuovi: dopo `agent-worktree.sh new` gli anchor dei patch vanno riletti dal worktree — nel main checkout sporco l'anchor letto lì era stale e l'assert è fallito a riga 10 (nessuna scrittura parziale grazie alla pre-validazione dei count); e `skill_read` sul comando L0 `slice` risponde «skill sconosciuta», mentre il tool `skill` risolve la globale.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** #designpattern
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-012 · HAL

- **Credenza:** **Cosa:** consolidate le tre lezioni della transazione di re-pin [sync:safe] degli 8 L1 su `a-agentzero` 1.24.0 (e chiusure): (1) `agent-commit.sh -m` accetta solo il PATH del file messaggio — la stringa inline produce «file messaggio inesistente», nessun commit, uscita morbida: in catena con push a valle il risultato sembra un successo («Everything up-to-date»); regole: messaggio sempre via file con path assoluto e verifica HEAD prima della push; (2) `--ff-only` non è un'opzione di `git push` (vive in pull/merge): «opzione sconosciuta» + usage troncati nel tail che mascherano il fallimento — la verità è `status -sb` dopo la catena, e la cintura del canone è il confronto ls-remote; (3) il pin di un figlio è artefatto derivato dal bump del padre: il patch-bump di `a-harness` 1.12.4→1.12.5 ha reso STALE la project-skill `harness-hal` (pinnata 1.12.4), preso solo da `make -C agents version-chains` (il root Makefile non ha quella regola; la cintura pre-commit del root da sola non basta). Risolto nello stesso commit: re-pin 1.12.5 + bump 1.1.13 + changelog + rigenerazione toth. (4) Aftermath di land parallelo: il land del worktree ha pushato `fee36be` mentre il master locale aveva commit non pushati → divergenza 1/1; recupero lineare con `git rebase origin/master` (mai merge di riconciliazione su catene master) e push successivo.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-013 · HAL

- **Credenza:** **Destinazione:** tool-pitfalls (1); registro (2, anti-duplicazione).
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-014 · HAL

- **Credenza:** **Destinazione:** tool-pitfalls (2 — §Sessioni parallele, §Path dei comandi L0); registro (1).
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-015 · HAL

- **Credenza:** **Destinazione:** tool-pitfalls (3 — variante §Sessioni parallele msg-file, nuovo bullet §Push HTTPS `--ff-only`, nuovo bullet §Registri condivisi cascata pin); registro (2).
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-016 · HAL

- **Credenza:** **Stato:** promossa learn 1.11.13. Segnalato drift (non risolto qui): `learn/SKILL.md` §Registri impone `product/session-learnings.md`, ma lo script a riga 78 usa `--log agents/session-learnings.md` e le registrazioni 1.11.9–1.11.12 del CHANGELOG stanno lì — i due file divergono. Da comporre in slice dedicato.
- **Prove:** 1
- **Fonti:** sessione-graph-learn-refresh-2
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-017 · HAL

- **Credenza:** **Cosa**: `/todo regen+clean+flush` con sessioni parallele sullo stesso file: rigenerazione/pulizia di ToDo.md a più mani. Due lezioni: (1) un `sha256sum` multi-path può riportare una riga replay per un file inesistente — `/var/www/hal_laya/ToDo.md` non esiste, eppure l'uscita mostrava lo stesso hash del ToDo radice («mirror cross-repo» era una lettura falsa); (2) due `git checkout HEAD -- ToDo.md` per annullare i miei edit hanno azzerato due volte contenuti altrui in gara (HT-073/088, poi HT-097/098 appena aggiunti dalla sorella) — 2ª occorrenza del caso rv1213.
- **Prove:** 1
- **Fonti:** sessione-todo-regen-clean-flush
- **Tag:** —
- **Cycle:** prima 2026-12-29 · ultimo 2026-12-29

## OBS-018 · HAL

- **Credenza:** **Destinazione**: tool-pitfalls — nuovo bullet in §Strumenti (`[tool: bash]` — hash per path inesistente = replay, mai claim) ed estensione del bullet §Sessioni parallele (`[repo: hal_gateway]` — 2ª occorrenza checkout distruttivo; regola: ripristina solo la tua fetta se il diff vs HEAD contiene ID non tuoi).
- **Prove:** 1
- **Fonti:** sessione-todo-regen-clean-flush
- **Tag:** —
- **Cycle:** prima 2026-12-29 · ultimo 2026-12-29

## OBS-019 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (`docs/mcp-http.md` §15; registry 6 voci).
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-020 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (target: skill harness-hal + righe tabella Target Makefile).
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-021 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-022 · Progetto

- **Credenza:** **Ambito**: repository: hal_system2, carlogandolfo_it.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-023 · HAL

- **Credenza:** **Cosa**: (1) il canale dei risultati tool ha dichiarato successi mai avvenuti (patch scritto, due commit hash inesistenti, «clean» dedotto da output vuoto) durante il ciclo fix err/warn → commit di `latency_budget.py`; smentiti da re-read indipendenti. (2) Laya CLI: clausola di canone «choice --json non emette request_hash» superata — 5 voti auto_vote registrati dall'eco CLI; e ripetere il flag `--options` non è append (argparse store: ultima vince, k=1 margin 1.0). (3) violata 3× la regola producer→consumer già in canone (write_file+terminal stesso blocco → «can't open file»).
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-024 · Progetto

- **Credenza:** **Cosa**: `mcp-gate` rosso su run verde: il gate aggrega `events/mcp-calls.jsonl` condiviso (135 non-ok dal 2026-12-10, 1 della sessione) — il rosso era storia, non regressione; la riga mancava dalla tabella mirror CI. Tecnica: prima di backfill su JSON generato, check che `json.dumps(indent=2)` riproduca il file byte-a-byte (diff −0 garantito). Corsa: /learn di sorella (copertine-raster-lane) sugli stessi registri durante il ciclo — append-only, mai checkout, àncore rilette subito prima di scrivere.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-025 · Progetto

- **Credenza:** **Cosa**: chiusa anche la parte consumer: hal_system2 rv78 (`61fc3b3`, use case `lane-image-gen.yaml`) già committato e pushato da sessione parallela; carlogandolfo_it `ac0b115` (pushato, deploy Railway `success`): `gen_article_panels.py` default `image-gen`, HTTP diretto, parser doppio (URL OSS + `data:`), retry 3x, fallback `PANEL_MODEL=harness-image`; 17 pannelli 860×1179 generati e agganciati a `og.image`/`art.image`. Il repo non ha ToDo/.agents/docs: lo script (docstring + commenti) è il canone, nessun file creato (anti-rigonfiamento).
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-026 · HAL

- **Credenza:** **Cosa**: consolidate le lezioni media-lane della transazione copertine raster (carlogandolfo): (1) rifiutata la «simulazione di non automazione» — il segnale del gate (tools/tracce) non si fabbrica, la manopola umana è l'allow-list `SYSTEM2_LANE_USE_CASES`; (2) modello inesistente upstream — qwen-image-3.5 assente da ogni lane sondato live, abilitazione impossibile alla radice; (3) il gate confronta il token `model`, le use case sono chiavate per id: allow-list dangling passa il gate e muore al routing (rv78: id `image-gen` → `qwen-image-3.0-pro`); (4) MCP `system2_chat` perde l'URL nativo lane (OSS firmata, non b64) → media via HTTP diretto :8910, body a blocchi; (5) porta da registro (8910, non la 9093 a memoria); (6) taglio silenzioso `mcp_registry` a 30s sulle chiamate lunghe. Canonizzato in docs/mcp-http.md §15.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-027 · Progetto

- **Credenza:** **Cosa**: shebang warning risolta col modo file (`chmod +x`), non col contenuto; fix di tipo su `max(key=shares.get)` (accesso diretto alla chiave) e `datetime.UTC`. Le 12 warning residue del riepilogo progetto vivono in file untracked della sorella HT-101 (`benchmark/pi/`, `benchmark/runner/pi_run.py`): non toccate.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-028 · HAL

- **Credenza:** **Cosa**: un `edit_file` riporta successo ma il diff porta 25 righe di riformattazione del formatter dell'editor in zone non toccate; rimedio checkout+script con assert àncora (diff finale +96/−0). Seconda: `${PIPESTATUS[0]}` non esiste in sh (exit finto). Terza: frammento CJK nel file-messaggio di commit generato — colto dallo sweep di chiusura prima della proposta. Quarta: claim ereditato da un riepilogo compattato con citazioni fabbricate («2 test che chiedono l'apertura di HT-091» con path:line e hash di commit inesistenti: grep storico vuoto, cat-file fallito) — la classe si aggrava: dal compattato ri-derivare ogni coordinata concreta.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-029 · HAL

- **Credenza:** **Destinazione**: docs §15; registry (6 voci: 4 P1, 2 P2). Nessuna SKILL toccata → nessun bump.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-030 · Progetto

- **Credenza:** **Destinazione**: harness-hal (riga `mcp-gate` in tabella + nota), promossa 1.1.14→1.1.15; JSON-check e append-sicuro restano nel registro (una sessione; candidate tool-pitfalls alla seconda occorrenza).
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-031 · Progetto

- **Credenza:** **Destinazione**: registro-only (chmod: singola occorrenza; «non toccare untracked altrui» è già in §Sessioni parallele).
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-032 · Progetto

- **Credenza:** **Destinazione**: solo changelog (nessun target di progetto nel consumer).
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-033 · HAL

- **Credenza:** **Destinazione**: tool-pitfalls — nuovi bullet §Batch edit_file, variante §sh/dash (PIPESTATUS), ricorrenza §Frammenti CJK, estensione §Asserzioni ereditate (3ª occorrenza, citazioni fabbricate dal compattato).
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-034 · HAL

- **Credenza:** **Destinazione**: tool-pitfalls — rev. bullet `router.py choice` (hash superato + forma argv canonica), ricorrenza «successo fabbricato» in §canale replay/stale, evidenza sulla regola producer→consumer. Nessuna regola nuova: classi esistenti rafforzate.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-035 · Progetto

- **Credenza:** **Stato**: consolidata qui; follow-up compressione PNG (~1.3 MB cad.) proposto ma non confermato → non in ToDo.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-036 · HAL

- **Credenza:** **Stato**: consolidata qui; osservazioni rigenerate con learn_consolidate.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-037 · Progetto

- **Credenza:** **Stato**: consolidate qui; nessuna ToDo nuova (residuali già su HT-091 open e HT-101 finestra).
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** —
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-038 · Progetto

- **Credenza:** **Ambito**: Progetto (benchmark/pi).
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-039 · Progetto

- **Credenza:** **Ambito**: Progetto (pilota Pi / consumo System 2 da runner).
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-040 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (`benchmark/gold_set/`, facade hal_system1).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-041 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (`benchmark/pi/RISULTATI.md`).
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-042 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (`benchmark/pi/`, `benchmark/runner/pi_*.py` — primo commit di questi file).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-043 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (`benchmark/pi/fixtures/verify_services.py`).
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-044 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (`config.pricing`, README §4); il docs token-plan vive in hal_system2 (non toccato qui).
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-045 · Progetto

- **Credenza:** **Ambito**: repository: hal_gateway (`docs/40`, `docs/38`, registro).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-046 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (`global_config.py`, `docs/38` §Allineamento).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-047 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (`pi_acp_run.py`, `~/.config/zed/settings.json` esterno).
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-048 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (`pi_run.py zed-durations`, record).
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-049 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (canale tool dell'agente).
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-050 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (canone learn) ← hal_system2 (origine osservazioni).
- **Prove:** 1
- **Fonti:** sessione-promo-l0-hal_system2
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-051 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (edit automatici via script/pattern).
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-052 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (file tool + protocollo worktree multi-sessione).
- **Prove:** 1
- **Fonti:** sessione-fix-pi-lint
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-053 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (lock cooperativi agent-commit/land).
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-054 · HAL

- **Credenza:** **Ambito**: repository: hal_gateway (protocollo) ← hal_system1, hal_system2 (evidenza).
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-055 · HAL

- **Credenza:** **Ambito**: repository: hal_system2 (hal_system2 `b51d545` su master; attivo post-rebuild → HT-105).
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-056 · HAL

- **Credenza:** **Cosa**: ACP misurato per davvero: adapter di terze parti `svkozak/pi-acp` 0.0.36 (nel registry ACP di Zed, npm) — il mio «Pi non espone ACP» era vero solo sul monorepo upstream. Headless (`pi_acp_run.py`): payload notifiche annidato in `params.update`; auto-allow su `session/request_permission`; lane TP verificata (`token-plan.maas.qwencloudapi.com/compatible-mode/v1`, 25 modelli incl. flash, ping 31× sotto listino); attrito: `session/new` non vincola il cwd → path-escape dei deliverable. Lesson di canone: la domanda «esiste lintegrazione X» va posta a registry/ecosistema, non solo al repo upstream.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-057 · Progetto

- **Credenza:** **Cosa**: API :8910 post-redeploy 2027-01-02: vecchio `POST /v1/services/<sid>/chat` rimosso (404), superficie reale `POST /v1/chat/completions` + Bearer `SYSTEM2_API_KEY`; lane Token Plan serve `qwen/qwen3.8-flash` (id catalogo; prefisso `orcarouter/` → 400 a monte) solo a traffico interattivo = tools nel body, il non-interactive cade sulla payg dove il modello non c'è → 404 upstream. Un tool no-op sblocca il braccio single-shot senza riaprire il loop.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-058 · HAL

- **Credenza:** **Cosa**: Token Plan validato su export console 270102: Individual Standard 80.000 crediti ($17), notte «40% Discount Nights» (i docs 2026-12-13 dicevano 60% → obsoleto, corretto nei note), tariffa diurna 60/188/12 cr/1M confermata; Credit Pack 20.000 quasi esaurito (27,59 residui); l'intera suite 4×12 vale ~92 crediti ≈ $0,02 (0,19% del ciclo) — il benchmark non incide sul piano, ma la verifica per-braccio richiede il filtro «Group by Model» del console che l'export statico non contiene.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-059 · HAL

- **Credenza:** **Cosa**: `edit_file`/`read_file` sono scoped al project root e rifiutano i path fuori dal progetto («not in the project»): i worktree di `agent-worktree.sh` (sotto `/var/www/.wt/`) non sono modificabili con i file tool da una sessione con root sul main. Workaround: lavorare nel checkout main (file committed/puliti, `agent-commit.sh` isola l'index), editare via terminal, o aprire una sessione Zed con root nel worktree.
- **Prove:** 1
- **Fonti:** sessione-fix-pi-lint
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-060 · HAL

- **Credenza:** **Cosa**: bug d'oracolo con sintomo ingannevole: T04 rosso in TUTTI i bracci con «Extra data: char 2» — la fixture leggeva `argv[0]` (il proprio percorso) come JSON. Regola: se bracci indipendenti falliscono lo stesso task, prima ispeziona l'oracolo, poi i modelli. Fixata la working copy (commit 257b3f), ri-verificati i deliverable (contenuti sempre corretti): i falsi rossi sono archiviati in history con nota di recheck.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-061 · HAL

- **Credenza:** **Cosa**: canone allineato al modello reale di Zed per il pilota Pi: `ACTIVE_MODEL_NAME` → «Qwen 3.8 Flash» + display key in `MODEL_CAPABILITIES` (pattern Gemini: display+path; senza, il lookup capacità ricade sui default). 664 unit OK; `eval-shadow` verde (155 casi, 89.68%) prima del commit; `eval-suite` GREEN 7/7 (gold 0.3496, shadow keep); `check-calibration` N/A documentato (artefatto assente in ROOT). Guardie: `pi_run.py doctor` confronta la triade `ACTIVE_MODEL_NAME`/`defaults.model`/`expected_model` — vanno mosse nella stessa transazione.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-062 · Progetto

- **Credenza:** **Cosa**: fatti upstream Pi consolidati dal pilota: usage cumulativa per risposta assistant (somma ai `message_end`), nessun permission system (container = confine, verify resta sull'host: il braccio sandboxato non può rendersi verde l'oracolo), `models.json` con interpolazione `${ENV}` (nessuna chiave su disco), qwen3.8-flash senza thinking → `defaults.thinking=off` (`pi --list-models` in container: 128K ctx, 16.4K max-out), kill del client `docker run` non ferma il container (al timeout serve `docker kill`).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-063 · HAL

- **Credenza:** **Cosa**: il canale tool può collassare output multiriga in una riga sola (troncando il resto), soprattutto su grep/log lunghi — workaround: `fold -s -w 110`, chunk da ~15-40 righe, dump su `.tmp-*.txt` + `read_file` con `start_line/end_line`, base64 per code ostinate. Variante nuova della famiglia OBS-028 (collasso, non stale/replay).
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-064 · Progetto

- **Credenza:** **Cosa**: il «documento GEO» creduto esistente in `docs/` non esisteva (ls/grep: nessun corpo; l'indice non elenca i numerati). Due `edit_file` su docs/38/docs/20 dichiarati «success» non erano a terra (docs/20 è inesistente); riscritti e verificati con grep post-scrittura. Metodo GEO scritto ex novo in `docs/40_geo_misura.md`: 4 metriche con fonte e soglia «da pre-registrare dopo il baseline», zero numeri di memoria. Il registro stesso si è rivelato più recente del tail letto (sessioni sorelle appendono): àncora riletta subito prima di scrivere.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-065 · Progetto

- **Credenza:** **Cosa**: la coda di produzione con oracolo ha funzionato al primo colpo: 3 job estratti dai cluster telemetrici hal_system2 (canary quota, gate raster, triage TDD) → 3/3 first-pass green in container; `--queue` riusa `load_tasks` di tasks.jsonl (campi extra tipo `_why` tollerati, same schema seed/verify_cmd).
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-066 · HAL

- **Credenza:** **Cosa**: land di `agent-worktree.sh` non funziona sui repo consumer: `origin/master` hard-coded (hal_system1 ha `main` → «no commits to land» falso), guardie `agents/scripts/` invocate sempre e morte se assenti (hal_system2: `check-version-changelog.sh` non c'è), check «sporco» che conta anche `__pycache__` ignorati. Ricetta manuale: merge-base --is-ancestor sul default reale, suite del repo, push con refspec dalla main checkout, ls-remote == sha, cleanup solo dopo. Recidiva evitata per un pelo: `branch -D` eseguito con push fallito (errore opaco da worktree in cancellazione) ha lasciato b51d545 raggiungibile solo per object id.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-067 · HAL

- **Credenza:** **Cosa**: lock git — un `flock -n` fallito non prova che sia stuck (holder transiente); cross-checkare `/proc/locks` (inode da `stat -c %i`) e `/proc/*/fd` prima di attendere o forzare; land/agent-commit usano già `flock -w 120`.
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-068 · Progetto

- **Credenza:** **Cosa**: misura System 1 sui 10 item gold via `laya_routing` (facade, purpose dichiarato): match grezzo 4/10, 5 miss in `escalate_system2` (astensione onesta, decide S2), 1 solo silent miss (c010 gold=forzare_scelta, sel=astensione con rec=system1_direct). Nessuna riqualifica sui dati d'oro: il silent miss torna in calibrazione tramite voti outcome, non coi gold.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-069 · HAL

- **Credenza:** **Cosa**: obbligo telemetria «quando, quale, perché» non copriva il traffico HTTP diretto ai service: 6.5k+ chat/giorno su :8910 non lasciano nessuna riga request-level (events.jsonl fermo a ottobre, middleware registra solo Prometheus in memoria). Chiuso sul service: riga JSON per richiesta con caller/purpose/trace dagli header X-HAL-* (letti nel middleware: sopravvivono ai 401/403 pre-route), model/stream/tools dallo state post-parse, sink fail-safe.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-070 · HAL

- **Credenza:** **Cosa**: promozione L0 di 6 osservazioni da `hal_system2` (brief `inbox/learn-promote-L0-2027-01-02.md`, ok utente esplicito 2027-01-02 — condizione (b) consolidation-targets) in `tool-pitfalls.md`: OBS-014 (quoting `python3 -c`/`bash -c` → heredoc `<<'PY'`), OBS-017 (parser free-form: aggregare continuation lines), OBS-019 (identità JSONL su contenuto semantico, non ID sequenziali), OBS-020 (orchestratore multi-backend: una source of truth + merge), OBS-023 (pipeline multi-backend: facade unico ingresso), OBS-026 (promozione cross-progetto via brief). OBS-028 NON promosso (già coperto da §«Canale tool: collasso di output multiriga»). Il bug di troncamento parser (OBS-017) è presente anche nel canone hal_gateway `learn_consolidate.py`: fix tracciato in attività dedicata (cfr. HT-103 drift renderer).
- **Prove:** 1
- **Fonti:** sessione-promo-l0-hal_system2
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-071 · Progetto

- **Credenza:** **Cosa**: specchio finale a 12 task × 4 bracci (stesso modello, worktree pulite, oracoli a exit code): zed 12/12 prima-passate a 111s mediana; pi 12/12 a 41s; pi_nomcp 11/12 (perde T03, −8pp); pi_acp 9/12 per path-escape (contenuti 12/12 corretti). Costo a pari lane (Token Plan): mediana di parità (0,000342 vs 0,000359 $/task), media credituale pi +28,6% (context più pesante: Σ 25,45 vs 19,79 cr). Consiglio: abilitare Pi come esecutore headless di batch (arm `pi`, container), NON come sostituto ACP di Zed (attrito di percorso + costo). Interfaccia utente resta Zed; Pi è secondo motore verificabile.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-072 · HAL

- **Credenza:** **Cosa**: telemetria token di Zed recuperata senza dashboard: `~/.local/share/zed/logs/telemetry.log` ha eventi «Agent Thread … Usage Updated» con `thread_id` (= `session_id` dello spawn = id in threads.db), `prompt_id`, input/output/cache; gli snapshot sono cumulativi per prompt → max per `prompt_id` e somma tra prompt; il filtro deve essere substring (la stringa quotata non matcha mai). Wall seriali: created→updated in threads.db (ro, busy_timeout); batch paralleli gonfiano il wall di coda → rifarli seriali.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-073 · HAL

- **Credenza:** **Cosa**: àncore di edit automatici sull'header di sezione integrale: un header troncato dal grep non matcha l'header reale con backtick/sottotitolo; verificare l'header (`cat -A` o grep non troncato) prima di ancorare, altrimenti l'edit fallisce in silenzio o scrive nel punto errato.
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-074 · Progetto

- **Credenza:** **Destinazione**: RISULTATI.md (specchio persistente + riproduzione); consiglio in questo registro.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-075 · HAL

- **Credenza:** **Destinazione**: ZED_BASELINE (sezione pi ACP aggiornata) + registro.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-076 · HAL

- **Credenza:** **Destinazione**: `agents/a-agentzero/references/worktree-land.md` §«Land su repo esterni» + bump a-agentzero 1.24.2.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-077 · Progetto

- **Credenza:** **Destinazione**: `benchmark/pi/queue/2027-01.jsonl` + `docs/41` §Stato; righe history `Q0*-pi-*`.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-078 · Progetto

- **Credenza:** **Destinazione**: `benchmark/runner/zed_run.py` (docstring), `benchmark/pi/config.json` (`zed_direct._doc`), `benchmark/pi/queue/2027-01.jsonl` Q01.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-079 · HAL

- **Credenza:** **Destinazione**: `tool-pitfalls.md` (6 nuove sezioni) + bump learn 1.11.23 → 1.11.24.
- **Prove:** 1
- **Fonti:** sessione-promo-l0-hal_system2
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-080 · HAL

- **Credenza:** **Destinazione**: `tool-pitfalls.md` §«Canale tool: collasso di output multiriga» (promozione diretta, estende famiglia OBS-028).
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-081 · HAL

- **Credenza:** **Destinazione**: `tool-pitfalls.md` §«File tool e worktree fuori dal progetto».
- **Prove:** 1
- **Fonti:** sessione-fix-pi-lint
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-082 · HAL

- **Credenza:** **Destinazione**: `tool-pitfalls.md` §«Lock git: cross-check /proc/locks prima di dichiarare stuck».
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-083 · HAL

- **Credenza:** **Destinazione**: `tool-pitfalls.md` §«Àncore di edit: header di sezione esatti, non troncati».
- **Prove:** 1
- **Fonti:** sessione-learn-promote-s1
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-084 · HAL

- **Credenza:** **Destinazione**: config/README (già applicati, commit f3e13ed) + registro.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-085 · Progetto

- **Credenza:** **Destinazione**: docs/40 (metodo); registro (classe «success senza rilettura» — ricaduta in tool-pitfalls §canale replay/stale già registrata dalla sorella ht101 qui sopra, quindi non duplicata in skill).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-086 · HAL

- **Credenza:** **Destinazione**: hal_system2 `app/metrics.py`+`app/main.py`+test contratto; `docs/41` §Stato.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-087 · HAL

- **Credenza:** **Destinazione**: metodo già in ZED_BASELINE; qui il fatto tool (candidata tool-pitfalls: seconda occorrenza del filtro substring dopo il caso grep/argv di ht101).
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-088 · HAL

- **Credenza:** **Destinazione**: registro (classe «oracolo buggato finge fallimento dei modelli» — candidata tool-pitfalls alla seconda occorrenza) + history già annotata.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-089 · HAL

- **Credenza:** **Destinazione**: registro + docs/38 (bullet «modello di interfaccia = voce di registro/policy»); nessuna SKILL toccata → nessun bump.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-090 · Progetto

- **Credenza:** **Destinazione**: registro-only (fatti di fornitore, candidati tool-pitfalls alla seconda occorrenza).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-091 · Progetto

- **Credenza:** **Destinazione**: registro-only (prima occorrenza della classe «raw match vs silent miss» come metrica di abstention).
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-092 · HAL

- **Credenza:** **Stato**: (promossa) — 6 OBS in tool-pitfalls.md; OBS-028 dedup-skipped.
- **Prove:** 1
- **Fonti:** sessione-promo-l0-hal_system2
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-093 · Progetto

- **Credenza:** **Stato**: consolidata in RISULTATI.md.
- **Prove:** 1
- **Fonti:** sessione-pi-bench-chiusura
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-094 · HAL

- **Credenza:** **Stato**: consolidata in worktree-land.md.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-095 · Progetto

- **Credenza:** **Stato**: consolidata nei file del pilota.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-096 · Progetto

- **Credenza:** **Stato**: consolidata qui e in docs/40.
- **Prove:** 1
- **Fonti:** sessione-pi-pilot-qwen
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-097 · Progetto

- **Credenza:** **Stato**: consolidata.
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02

## OBS-098 · HAL

- **Credenza:** **Stato**: scritta a code+test (cross-repo, non qui).
- **Prove:** 1
- **Fonti:** sessione-pi-telemetria-queue
- **Tag:** —
- **Cycle:** prima 2027-01-02 · ultimo 2027-01-02
