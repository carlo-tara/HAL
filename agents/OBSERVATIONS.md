# Osservazioni consolidate — HAL

> GENERATA da `learn_consolidate.py` su `session-learnings.md` · 2027-01-02 06:16 UTC — non editare a
> mano: la fonte è il registro; rigenerare con `/learn !` o CLI.

| id | credenza | prove | P | ultimo |
| -- | -------- | ----- | - | ------ |
| OBS-001 | Aggiunta attività di allineamento documentale README in `agents/ToDo.md` | 1 | P2 | 2026-10-02 |
| OBS-002 | Apprese da `hindsightai/hindsight` integrate a 3 livelli: difesa segreti a due layer (`hal_secrets` GATE_DEFS → `gateway_core`/`check_secrets`),Retrieval in hal_mcp_docs (RRF + `semantic_search` con cosine in stdlib, `search mode:"hybrid"`), consolidation `/learn >` (`learn_consolidate.py`), sidecar memoria `hal_memory` opt-in (profile `s1-hindsight`), skill `hal-docs` generata dal registro + gate drift, backend `hindsight` in `laya_remote` (P2 6+7). | 1 | P1 | 2026-12-11 |
| OBS-003 | La convergenza con sessioni parallele sullo stesso working tree è normale nel protocollo worktree: prima di ogni edit rileggere il file (mai fidarsi della copia in contesto) e rendere le patch idempotenti; quando una sessione concorrente completa il medesimo item (HT-030 dedup, HT-029 gate), verificare che implementazione e test coprano l'accettazione invece di rivendicare il nodo. | 1 | P1 | 2026-12-11 |
| OBS-004 | Un test scritto a memoria dell'API (chiavi `unchecked`, nome costante `CHANGELOG_TODO`) fallisce contro l'impl reale: far scorrere i test appena scritti, non a fine batch. | 1 | P2 | 2026-12-11 |
| OBS-005 | Cascata estrattori su pagina JS: fetch-ripulito + scrape(91)+render(60)+html_path(60) → parser stdlib sull'HTML grezzo (88 KB) salva la lettura; regola «due fallimenti, poi parser». Riversato in tool-pitfalls §nuova + §Output lunghi. | 1 | P1 | 2026-12-13 |
| OBS-006 | Conoscenza embedding.in 2026-11-10 (decision skill baked nei pesi: solve chiusa ΔW, teacher vegaml→student 0.8B) versata in 13 carte: gateway `HT-077`…`HT-080`, hal_system1 `T-B4C0D`/`T-F04DB`/`T-3E1A5`/`T-7C15E`/`T-C4B17`, hal_system2 `T1-08`/`T2-31`, hal_vegaml `VG-01`/`VG-02` (ToDo.md creato); docs/37 (`HT-079`) designato fonte unica dei numeri — anti-bloat. | 1 | P1 | 2026-12-13 |
| OBS-007 | Famiglia «path fuori radice» promossa in `tool-pitfalls.md` (2ª occorrenza): read_file PNG → copia in workspace; cd sibling → path assoluti; edit esterni → python heredoc con `assert raw.count(anchor)==1` + ricognizione `cat -A` | 1 | P2 | 2026-12-13 |
| OBS-008 | Flusso canonico selettore Zed in hal_system2: gate `gateway_config.zed.enabled`, capacità dal `gateway_config` del catalogo (assenti ⇒ tools:false), `--apply` perde commenti JSONC, restart orchestrator dopo edit `providers.yaml`, mai esporre id non armato (provider_not_armed = Zed «unexpected error») | 1 | P1 | 2026-12-13 |
| OBS-009 | ID di ToDo in gara (4 repo): `HT-071` rinumerata tra letture, `T2-29`/`T2-30` occupati durante la scrittura, `T-CF110` chiuso tra scan e patch → alloca max+1 nello stesso processo read-modify-write; dopo la scrittura grep+uniq -d. Riversato in tool-pitfalls §Sessioni parallele. | 1 | P1 | 2026-12-13 |
| OBS-010 | Pitfall edit_file: old_text non verbatim (placeholder `{G[...]}` di f-string) passa col fuzzy e scrive la spazzatura — «Edited successfully» ≠ contenuto; canone grep-del-token dopo ogni edit. Riversato in tool-pitfalls §Batch edit_file. | 1 | P1 | 2026-12-13 |
| OBS-011 | Regola 7 applicata a posteriori: batch ToDo da doc esterno → riga `Delta … da <fonte> (<URL>)` in testa a ogni file + vincoli/non-applicabili; aggiunta nei 4 ToDo. | 1 | P1 | 2026-12-13 |
| OBS-012 | Review `impersonate` kentbeck+karpathy → correzioni confermate e inglobate nelle carte: eval-before-solve (`T-3E1A5`+`T-F04DB` infrastruttura di feedback prima della solve), power gate n≥1000 alla promote, canario a tre braccia base/baked/baked+vega con metrica accuracy-per-ms/VRAM, defer MCP-tools/export (`T-7C15E`/`HT-078`/`VG-02`) dopo la seconda esecuzione manuale, esperimento iniziale in worktree. | 1 | P1 | 2026-12-13 |
| OBS-013 | Tariffe crediti Token Plan Qwen non pubblicate: regola derivata 1 credito ≈ $0,0025 valore PAYG (verificata su esempio qwen3.6-plus, rapporti 6,02/6,0); misura empirica da screenshot console: blended 13,6 cr/1M → flash TP ≈ 1/28 di qwen4 PAYG | 1 | P2 | 2026-12-13 |
| OBS-014 | `learn_consolidate.py` parsea SOLO il log strutturato `agents/session-learnings.md` (sezioni `## [data]`): passargli il registro prose `product/session-learnings.md` azzera `observations.jsonl` senza errore — controllare il diff git dopo il run | 1 | P1 | 2026-12-13 |
| OBS-015 | nessuno — lavoro multi-repo HAL (hal_gateway + hal_system1/hal_system2/hal_vegaml, carte versate nei ToDo proprietari) | 1 | — | 2026-12-13 |
| OBS-016 | read_file rifiuta path fuori progetto (assoluto e non), terminal no: edit dei ToDo sibling via python heredoc con anchor count==1 assertiti — riconferma della famiglia «path fuori radice» già promossa in 1.11.2, nessuna nuova riga. | 1 | P2 | 2026-12-13 |
| OBS-017 | **Ambito:** Progetto | 1 | — | 2026-12-14 |
| OBS-018 | **Anchor di `edit_file` costruito da testo letto in finestra tronca** — la frase della bullet §Shell che davo per certa (da un `sed` reso come «process…») non esisteva nel file: assert python ha evitato la scrittura; riversato in tool-pitfalls §Output lunghi (finestre read_file e numerazione inaffidabili). (hal_gateway 2026-12-14) | 1 | P1 | 2026-12-14 |
| OBS-019 | **Cosa:** dopo una compaction il riepilogo si comporta come fonte di verità: in sessione i claim ereditati (carry=18 vs 19 reale, carte HT-060/HT-061 mai nate, «il file ha già il bullet») hanno prodotto un `git checkout HEAD -- work-graph.md` distruttivo su presupposti stale e un'append duplicata poi disinnescata. Il troncamento da multibyte aggrava il quadro: il render mostra "2Ă—" al posto di "2×" e riga sola per output da 40 righe. | 1 | — | 2026-12-14 |
| OBS-020 | **Destinazione:** skill | 1 | — | 2026-12-14 |
| OBS-021 | **Evidenza:** `wc -l` .tp-view.txt =53 vs `cat` = 5 righe; `grep -c ghost-file` = 0 contro il bullet «Ghost-file» presente (caso Maiuscole); TP in WT = HEAD + esattamente 2 insert (nessuna lost update, misurato). | 1 | — | 2026-12-14 |
| OBS-022 | **Recidiva «no-op che scrive snapshot stale»** — edit fallito = -9 righe (4 bullet recenti cancellate) con diff verosimile; ripristino `git checkout HEAD` + python bridge, oracolo `git diff --stat HEAD`. Conferma il canone 2026-12-10, nessuna regola nuova. (hal_gateway 2026-12-14) | 1 | P1 | 2026-12-14 |
| OBS-023 | **Ricensimento pre-commit ribalta lo scope**: hal_laya sporco di WIP altrui a turno, pulito al commit (sessione parallela ha landato 09a83605 e pushato). Nessun file foresto assorbito; il «re-check immediatamente prima» funziona. (hal_laya 2026-12-14) | 1 | P2 | 2026-12-14 |
| OBS-024 | **Stato:** risolto in sessione | 1 | — | 2026-12-14 |
| OBS-025 | **Target proposto:** `tool-pitfalls.md` §Output lunghi e §Strumenti replay/stale (promosso con HT-053, learn 1.11.7) | 1 | — | 2026-12-14 |
| OBS-026 | **`/commit all` non significa «tutto»**: `.cycle-skill.md` (dump snapshot skill cycle) e `inbox/tmp-billing/` (PNG billing) = provenienza estranea, esclusi dalla P-list e dichiarati all'utente. | 1 | P2 | 2026-12-14 |
| OBS-027 | **Assenza falsa da canale in replay** — grep/letture hanno risposto `0`/`None` a contenuto ESISTENTE e commitato (carta tool-eval con GEPP, pin con tool-eval); le ri-scritture non hanno fatto danni solo perché idempotenti con pre-guardia. Canone: in sessione degradata ogni scrittura è `if x not in s`, e la verità post-commit si misura con `git show HEAD:<file> \| grep -c`, non con cat/read sullo stesso canale. (hal_gateway, 2026-12-16) | 1 | P1 | 2026-12-16 |
| OBS-028 | **Canale tool in replay cross-sessione (peggior registro)** — read_file/terminal hanno restituito ripetutamente output di chiamate precedenti: righe del CHANGELOG learn (1.5.3) su comandi che aprivano altri file, `not found` su file esistenti, chunk identici tra comandi diversi. Mitigazioni validate: marcatore-tempo (`echo X-$(date +%s)`) prima del dato, copia nel workspace + read, `grep -c`/`wc -l` come oracolo, python heredoc con assert prima di ogni sostituzione. (hal_gateway 2026-12-16) | 1 | P1 | 2026-12-16 |
| OBS-029 | **Contratto producer → consumer della calibrazione (T-CONS1)** — change del payload di `fit_calibrate.py` (chiavi famiglie) rese orfano l'artefatto `calibration-v1.json`: `laya_gate.py` lo respingeva con `sha-mismatch` (banda statica) pur con gate verde sul producer. Il bug era nel producer, non nel consumer: rigenerare nella stessa transazione e verificare `check-calibration`. Riversato in laya §Fit punto 7 (v2.5.1). (hal_system1/hal_gateway 2026-12-18) | 1 | P1 | 2026-12-16 |
| OBS-030 | **Hash di commit citato in una carta ≠ fatto: è un claim sul repo** — la carta HT-086 (ToDo hal_system1) e il riepilogo asserivano «chiusa con commit 710d457: gate 5 casi verdi». `git log 710d457` → inesistente; `git show --stat e97e346` (l'altro hash citato) → nessun test nel commit; suite reale → 500 passed senza il test «asserito». La carta è stata riaperta e il lavoro rifatto vero (admin gate + 3 test). Regola: prima di chiudere o fidarsi di un riferimento a commit, verificarlo con `git log -1 <hash>` e `git show --stat`; un hash che non risolve è un fake-checkpoint, trattarlo come claim non misurato. (hal_system1/hal_gateway 2026-12-18) | 1 | P1 | 2026-12-16 |
| OBS-031 | **Helper di voto: posizione e oracolo** — `auto_vote_commit.py --hash --expected` vive in `/var/www/hal_system1/scripts/`; nessun `commit-vote.sh` nel canone (l'output «ricordato» era replay). Oracolo: `laya_calls` nel DB bind-mount `/var/www/hal_state/laya/data/log.sqlite`, `outcome=None` ⇒ voto da recuperare in sessione. Prima di invocare un helper «ricordato»: `ls` sul path. (hal_gateway, 2026-12-16) | 1 | P2 | 2026-12-16 |
| OBS-032 | **I tool `laya_*` di Zed sono un processo stdio, non il container** — la configurazione MCP lancia `services/laya/mcp_laya.py` a mano (~/.config/zed/settings.json): una modifica alla registry boundary NON è viva nel processo finché il server MCP non riparte; nel re-run dei 5 casi l'effetto osservato è della glossa nuova (passa nelle opzioni), non della regola. Verificare quale percorso serve la chiamata prima di attribuire i margini a una modifica deployata. (hal_gateway 2026-12-16) | 1 | P1 | 2026-12-16 |
| OBS-033 | **Phantom call post-compact nel mio stesso canale** — turni chiusi con chiamata mai eseguita e chiamata «fantasma» (parametri troncati, `cd` assente) rigenerata dal mio draft stale nel riassunto, mai dall'output tool. La classe era già in canone (§Chiusura di turno, tool-pitfalls): estesa al sub-caso chiamata inventata dal resumption + riga in §Fit/§Output. Verifica finale sempre `git diff --stat HEAD` (cattura anche il no-op che cancella: -12 righe reali, ripristino `git checkout HEAD -- <file>` + bridge python con assert). (hal_gateway 2026-12-18) | 1 | P1 | 2026-12-16 |
| OBS-034 | **Playwright-bridge per letture** — quando terminal/read_file/grep sono tutti in replay, l'unico canale fresco è `playwright_navigate`+`serve http.server` del workspace: server muore al teardown (serve+porta per ogni lettura), file senza estensione → «Download is starting» (servirli `.txt`), `content_truncated:false` = attestazione d'integrità. (hal_gateway, 2026-12-16) | 1 | P2 | 2026-12-16 |
| OBS-035 | **Test preesistente che asserisce il bug** — `test_laya_mcp_http_second_opinion.py` usava `"answer"` nel payload fixture mentre il codice legge `"answers"` (guardia `if not ans` → ladder sempre silente): passava on-bank solo perché None early-return. Sui payload corretti il test andava rosso: fixture allineata al contratto, non il contratto alla fixture. (hal_system1 2026-12-18) | 1 | P2 | 2026-12-16 |
| OBS-036 | **`$RANDOM` è vuoto in dash** — `echo COPIED-$RANDOM` → «COPIED-»: il terminal è sh/dash, i marcatori di freschezza vanno fatti con `$(date +%s)` o aritmetica POSIX. (hal_gateway 2026-12-16) | 1 | P2 | 2026-12-16 |
| OBS-037 | **`next=N57` verso un nodo inesistente** — l'handoff cycle puntava a un id mai esistito nella tabella rv1216 (N56→N58) e il bug ha attraversato due commit: ogni riferimento incrociato nei record di stato (node id, path, hash) va riaffermato con grep sul bersaglio vivo al momento della scrittura, non a memoria di generazione. (hal_gateway, 2026-12-16) | 1 | P1 | 2026-12-16 |
| OBS-038 | **auto_vote_commit: solo hash osservati integralmente** — due hash «ricordati» da render troncati sono risultati ignoti al server; il fallback corretto è saltare il voto, mai ricostruirli da memoria. (hal_gateway 2026-12-16) | 1 | P2 | 2026-12-16 |
| OBS-039 | **pytest bare dalla root = falsa suite rossa** — `python3 -m pytest` senza path raccoglie `agents/vendor/**` (google-skills, import a livello di modulo `promql_parser`) → INTERNALERROR ~14 errori che non riguardano i test. Gate = `make test-unit` o `pytest tests/<file>`; un «rosso» da collezione si diagnostica prima di cardarlo. (hal_gateway, 2026-12-16) | 1 | P2 | 2026-12-16 |
| OBS-040 | **Assenze dichiarate da memoria → oracoli meccanici** — per tutta la sessione le letture del canale tool hanno frammentato righe (lezione già in canone); la variante nuova è l'assenza: `find` senza risultati su un file che poi `wc -l` conferma esistente, o `ls agents/scripts/agent-commit.sh` vuoto mentre il canonico vive in `agents/a-agentzero/scripts/`. Ogni «non esiste» prima di una carta chiusa o di un fix richiede il secondo oracolo (`find` per nome, `git ls-files`) in una chiamata separata. P1. | 1 | — | 2026-12-18 |
| OBS-041 | **Canale tool instabile → prove su file, non su echo** — output troncati a una riga, replay di risultati precedenti, exit code mescolati tra chiamate parallele: ogni asserzione di stato (file scritto, patch applicata, test verde) va misurata con comando dedicato e marker unico (`RC=$?` su riga separata, `grep -c` su file), mai fidandosi dell'ultimo frammento visibile; sweep CJK a chiusura (anche sui testi propri: un ideogramma CJK sfuggito nell'handoff e ripulito). P1. | 1 | — | 2026-12-18 |
| OBS-042 | **Manopola morta nel posto sbagliato (VEGA_BAND)** — il compose dichiarava `VEGA_BAND: "0.08"` nel blocco laya-mcp, ma il facade non legge quella variabile (la banda vive nel servizio vegaml, default 0,55): una taratura così è invisibile — 58/102 astensioni con il knob «a 0,08» mai consultato. Regola: ogni env va nel servizio che lo legge, e una taratura claimata richiede grep del reader prima di essere considerata attiva. Il knob giusto per il facade era `VEGA_LADDER_TIMEOUT` (tarato 6s su n=102: p50 2,6s, p95 4,8s). P1. | 1 | — | 2026-12-18 |
| OBS-043 | **Pattern gitignore nudi che inghiottono directory (hal_gateway, e65dc28)** — quattro righe `argparse/os/re/sys` (intenzionate per gli artefatti PostScript delle preview PDF) senza prefisso corrispondevano a QUALSIASI path con quei nomi a ogni profondità: `scripts/os/`, `scripts/sys/`, `tests/re/`, `agents/scripts/os/` risultavano ignorati, invisibili a `git status` e a `check-ignore` frettoloso — e intanto 12 MB × 8 di .ps reali (nomi modulo Python, output `gsc`/`pdflatex` in radice e in `agents/`) ristagnavano untracked. Regola: i pattern di artefatti generati vanno ancorati (`/nome`, `/dir/*` o estensione) e ogni pattern nudo nel .gitignore è un debito: verificare con `git check-ignore -v <path>` su directory note prima di asserire «la directory non esiste». P2. | 1 | — | 2026-12-18 |
| OBS-044 | **Rificorrenza fixture-buggy (T-PRB4S → T-8E3F1)** — il restate delle 19:00 ha committato 4 file mentre il worktree ne conteneva 2 (diff vuoto), e il `rm -f` via bash -c sembrava riuscito su file rimasti sul disco: stesso vettore, canale di lettura/writing che risponde a stato cache anziché a disco. Mitigazione applicata: dopo ogni write/rm, verifica indipendente (`test -e`, `git status --short`) prima di asserire; mai fondare il commit su echo interno dello script di patch. P1. | 1 | — | 2026-12-18 |
| OBS-045 | **Sessione parallela sullo stesso worktree (analyze_telemetry.py)** — tra la lettura dell'anchor e l'applicazione della patch un'altra sessione ha sovrascritto due volte il file (+54 poi +147 righe, WIP `cost_per_task` con CJK): il patch con anchor assertati ha fallito in modo sicuro (nessuna scrittura parziale). Ricetta applicata: variante da `git show HEAD:<file>` (blob surgery §6), commit a index isolato, poi re-inject della propria patch via `git merge-file` per preservare la WIP altrui nel worktree; «HEAD == sha nota» riverificato immediatamente prima di `update-index`. P1. | 1 | — | 2026-12-18 |
| OBS-046 | **Divergenza dopo land parallelo** — il land del worktree HT-090 ha pushato fee36be mentre il master locale aveva commit non pushati: status «avanti 1, dietro 1»; recupero lineare con `git rebase origin/master` (mai merge di riconciliazione su master canone), push verificato. P2. | 1 | — | 2026-12-29 |
| OBS-047 | **Il pin del figlio è artefatto derivato dal bump del padre** — re-pin [sync:safe] degli 8 L1 concluso green, ma il bump patch di a-harness (1.12.4→1.12.5) lasciava STALE la project-skill harness-hal: lo prende solo `make -C agents version-chains` (il root Makefile non ha quella regola, la cintura pre-commit del root da sola non basta). Regola: dopo transazioni di versioni, chiudere con version-chains + re-pin dei figli STALE (bump+changelog+toth) nello stesso commit. P1. | 1 | — | 2026-12-29 |
| OBS-048 | **`--ff-only` non è un'opzione di `git push`** — flag di pull/merge: «opzione sconosciuta ff-only» + usage; la push rifiuta già i non-FF di default e la verifica canonica è ls-remote (land usa push nuda). Insidia: l'usage troncato nel tail mascherava il fallimento, la verità è `git status -sb` dopo la catena. P2. | 1 | — | 2026-12-29 |
| OBS-049 | **`agent-commit.sh -m` vuole il path del file-messaggio, non la stringa** — nella transazione re-pin 8 L1 (hal_gateway) un `-m "testo..."` ha prodotto «file messaggio inesistente», nessun commit, uscita morbida: la catena con push a valle riportava «Everything up-to-date» — falso successo. Regola: messaggio sempre via file con path assoluto (`printf … > /tmp/x.msg`), e dopo `agent-commit.sh` verificare HEAD (`git log --oneline -1`) prima di pushare. P1. | 1 | — | 2026-12-29 |
| OBS-050 | **Fabbricazione in-chat da finestra ripulita, colta prima dell'artefatto** — asseriti «eventi di oggi» di un file inesistente nel repo e PIDs mai osservati; un `ls`/`ps` di verifica nello stesso turno li ha smentiti e il claim è stato ritrattato (nessuna persistenza). Regola applicata: il controllo d'esistenza è un gate IN-turno per ogni fatto citato da output con marker `[risultato tool ripulito]`, non solo a fine sessione. P1. | 1 | — | 2026-12-30 |
| OBS-051 | **Gli errori «upstream provider» nascono nell'orchestratore, non nel gateway** — 502 `Could not reach upstream provider` / 504 / dettaglio `upstream_http.provider_status` vengono da hal_system2 (`app/main.py`, `chat_errors.py`); il riformulato del consumer sposta l'indagine sul repo sbagliato (grep su hal_gateway: zero riscontri). Verità negli eventi del container: `error_type` upstream_connection vs upstream_http. Canonizzato in docs/mcp-http.md §14. P1. | 1 | — | 2026-12-30 |
| OBS-052 | **provider_status 400 su singola sessione = cronologia fuori scala** — sessione Zed da centinaia di messaggi (est. ~7M token) arrivata al provider perché il budget non si risolveva sulle richieste dirette senza provider preferito; fix T2-38/HT-100 in hal_system2: fallback finestra in ordine di registro, trim sul body inviato, 413 locale quando il trim non basta. P1. | 1 | — | 2026-12-30 |
| OBS-053 | **upstream_connection su tutti i provider = VPN zombie sull'host** — tun0 detiene la rotta di default IPv4 ma non incapsula (`write to TUN/TAP : Invalid argument` in journalctl); IPv6 sopravvive sull'host ma non nei container → System 1 (GPU locale) verde e System 2 KO è la firma dell'egress, non del provider. Test: `ip route get 1.1.1.1`, `curl -4` vs `curl --interface wlp2s0 -4`; rimedio: riavvio dell'unità del tunnel. P1. | 1 | — | 2026-12-30 |
| OBS-054 | **Il `model` di una bake Sthiti deve essere un id HF caricabile, non un tag ollama** — `qwen2.5:3b-instruct` (default vuoto `STHITI_BASE_MODEL`, forma locale) non è risolvibile via `from_pretrained`; il lineage del manifest e la cache HF del mount (`/store/hf`) usano `Qwen/Qwen2-0.5B`. Corretto il campo `model` nel file-job in inbox prima del pickup. Regola: prima di enqueue confrontare il modello con la voce manifest della bake precedente. P2. | 1 | — | 2026-12-31 |
| OBS-055 | **Seconda bake manuale riuscita: gate `T-7C15E`/HT-081 soddisfatto; canario HT-083 inerte, `signed:false`** — job `a7c855277200-f30084`: 14 fatti dalla lista storica `pilota-registro-202611` (sha server `06fe3156e4e69471` = hash dei 3 campi canonici, non la sha della riga-file `844a8496…`); riuso conforme alla regola di ripartenza, ma la lista dei 40 dimenticata il 13/12 resta fuori (eventuale futura bake dedicata). Entry `signed:false` perché `/store/secrets/bake_sign_ed25519.pem` non esiste (HT-089: chiave da fornire). Il canario laya (decision family, sentinella `LAYA_BAKE_REVISION`) è lane separata: 0 righe `arm` prima e dopo, DB 114.248 righe arm tutti NULL. Consolidato: CHANGELOG S1, `services/sthiti/docs/bake-runs.md`, note HT-081/HT-083 nel ToDo. P1. | 1 | — | 2026-12-31 |
| OBS-056 | **Worker sthiti senza `STHITI_STORE`: la coda bake è invisibile, il job resta `queued` per sempre** — `worker.py` risolve lo spool dall'env con default `/app/store`; il server enquea nel volume condiviso `/store/spool/inbox`. Il servizio `sthiti-worker` del compose di hal_system1 non passava la variabile: job `a7c855277200` fermo 14:58→15:10, worker `online` con `loaded:false` e nessun errore da nessuna parte. Fix: `STHITI_STORE: "/store"` nel compose; recreate → pickup al primo poll, `done` 14/14. Sintomo da riconoscere: `queued_jobs>0` + worker `busy:false` + file presente in `/store/spool/inbox` = mismatch di store, non worker giù. P1. | 1 | — | 2026-12-31 |
| OBS-057 | **/learn concorrente sulla stessa coppia di registri** — la sorella copertine-raster-lane ha scritto gli stessi registri condivisi durante il mio ciclo; append-only (script, mai checkout, mai rewrite) e àncore rilette subito prima di scrivere hanno tenuto intatti entrambi i tagli. Coerenza con SKILL §Condivisione. P1. | 1 | — | 2027-01-01 |
| OBS-058 | **CJK anche nei file-messaggio generati** — `历史` nel `.commit-msg.txt` (2027-01-01): intercettato dallo sweep di chiusura PRIMA della proposta; il canone messaggio-in-file + sweep + `git commit -F` ha funzionato. Nessuna regola nuova: evidenza di classe. P2. | 1 | — | 2027-01-01 |
| OBS-059 | **Check re-dump prima di backfill JSON generato** — `json.dumps(data, indent=2)` confrontato col file (diff zero) prima di modificare: garantisce che l'edit via script produca solo il delta voluto (+11 blocchi policy, −0). Una sessione, non ancora canone. P2. | 1 | — | 2027-01-01 |
| OBS-060 | **Fix di meta/SEO: mai accorciare una description per alzare il punteggio del checker** — il troncamento perde keyword e CTR; il target è la finestra Google (≤160), non la misura verde. Famiglia «misura verde ≠ qualità intrinseca» (Regole 8-10 del canone learn). 1ª occorrenza (carlogandolfo_it, SL-0101-05), non ancora matura per la promozione in `a-seozoom` (canone: ≥2 sessioni); candidata alla 2ª occorrenza. Consolidato: no (brief opzionale, promozione rinviata). P2. | 1 | — | 2027-01-01 |
| OBS-061 | **I riepiloghi compattati possono fabbricare citazioni** — claim «2 test che chiedono l'apertura di HT-091» con path:line e hash commit mai esistiti (`git log --all -S` vuoto, `git cat-file` fallito). 3ª occorrenza asserzioni ereditate: ri-derivare ogni coordinata da compattato prima di farne premessa. Consolidato: tool-pitfalls. P1. | 1 | — | 2027-01-01 |
| OBS-062 | **Il canale tool può fabbricare successi, non solo troncare** — nel ciclo HT-101 risultati dichiaravano patch scritto, commit `519c13a`/`7c58736`, «HEAD con UTC», «clean» da output vuoto; re-read (grep, git log, ls-files) smentiva tutto: nessun commit, file vecchio, HEAD `4e888be`. Regola: claim di stato solo con stringa-canone esplicita o secondo probe indipendente; vuoto ≠ pulito. Consolidato: tool-pitfalls §canale replay (ricorrenza variante «successo fabbricato»). P1. | 1 | — | 2027-01-01 |
| OBS-063 | **Il gate confronta il token `model` richiesto, la use case è chiave per id — allow-list dangling passa il gate e muore al routing** — `is_interactive` check 3 confronta `model_requested` con `SYSTEM2_LANE_USE_CASES`; il routing risolve la use case solo sugli id (`app/config.py`): il token `image-gen` passava il gate e andava a vuoto (il file `image-gen.yaml` aveva id `harness-image`). Sistemato con use case `id: image-gen` → `qwen-image-3.0-pro` (rv78). Regola: un'allow-list vale quanto l'id di catalogo che referenzia. P1. | 1 | — | 2027-01-01 |
| OBS-064 | **Il modello non esiste upstream: sondare i cataloghi prima di toccare il gate** — qwen-image-3.5 non esiste in nessuna lane (`GET /v1/models` live 2027-01-01: Token Plan 25 id, PAYG 107, OrcaRouter 223 — il più vicino è 3.0-pro). L'abilitazione era impossibile a prescindere dal gate; PAYG espone la famiglia 3.0 con automazione consentita = via script legittima. Regola: su «abilita modello X», confronto con i cataloghi live di ogni lane. P1. | 1 | — | 2027-01-01 |
| OBS-065 | **Laya CLI: hash emesso (clausola 2026-11-22 superata); `--options` ripetuto è sovrascrittura** — 5 `auto_vote_commit` registrati dall'eco CLI `--json` nello stesso ciclo; flag ripetuti → `options_n=1`, `margin 1.0` (verdetto degenerato, 2 occorrenze). Forma: singolo `--options` virgolato senza virgole nei gloss, o argv a lista. Consolidato: tool-pitfalls (rev. bullet `router.py choice`). P1. | 1 | — | 2027-01-01 |
| OBS-066 | **MCP `system2_chat` perde l'immagine nativa lane: media via HTTP diretto** — il tool normalizza la risposta in `ok/content/model/usage`; qwen-image risponde in forma nativa (`output.choices[].message.content[].image` = URL OSS firmata, non b64) → `content:null` pure con `usage` che certifica l'immagine. Body inoltre a `content` di blocchi e nient'altro (stringa o `modalities`/`extra_base64` → upstream 400 → 502 §14). Canonizzato in docs/mcp-http.md §15. P1. | 1 | — | 2027-01-01 |
| OBS-067 | **Porta endpoint da registro, non a memoria** — claim «:9093 giù» basato su porta ricordata: port_local hal_system2 = 8910 (`docs/mcp-endpoints.json`), listener sempre attivo; il claim errato ha ritardato la diagnosi di un passo. Variante «assenze da verificare» con prova porta/endpoint. P2. | 1 | — | 2027-01-01 |
| OBS-068 | **Shebang senza exec bit: fix = modo, non contenuto** — `chmod +x` su `latency_budget.py` (convenzione sibling: `mcp_registry.py`/`mcp_hal_gateway.py` 755); la warning scompare col modo. Registro-only (una sessione). P2. | 1 | — | 2027-01-01 |
| OBS-069 | **Un `edit_file` «riuscito» può portare reformatting fuori zona** — su `tests/test_mcp_registry.py` (2027-01-01, HT-091/s1) un solo edit ha prodotto +96/−25: le −25 erano riformattazione del formatter dell'editor in zone mai toccate. Rimedio riuscito: checkout da HEAD + reinserimento via script con assert àncora `count()==1` → diff +96/−0. Consolidato: tool-pitfalls §Batch edit_file (learn 1.11.17). P1. | 1 | — | 2027-01-01 |
| OBS-070 | **Un gate che aggrega log condivisi può essere rosso di storia altrui** — `mcp-gate`: 135 eventi non-ok dal 2026-12-10 (servizi giù di altre sessioni), 1 solo della mia run; il rosso era preesistente, non regressione. Regola: controllare i `ts` degli eventi prima di attribuire. Consolidato: harness-hal 1.1.15 (riga `mcp-gate` aggiunta nella tabella mirror CI, mancante). P1. | 1 | — | 2027-01-01 |
| OBS-071 | **`${PIPESTATUS[0]}` in sh è «Bad substitution»** — l'exit 2 sembra del test verde: bashism introdotto per misurare `make \| tail` ha peggiorato la misurazione. Canone: exit code senza pipe (`cmd > log; echo EXIT=$?`). Consolidato: tool-pitfalls §sh/dash. P1. | 1 | — | 2027-01-01 |
| OBS-072 | **`mcp_registry` taglia in silenzio le chiamate lunghe a 30s** — default `HAL_MCP_TIMEOUT`=30: una generazione immagine (~40-90s) esce `status:"error"` con `latency_ms≈30060` e `payload:null`, sembra errore upstream ed è il client che molla. Alzare l'env per i media; la variabile è documentata nel registro, il taglio no. P2. | 1 | — | 2027-01-01 |
| OBS-073 | **«Simulare una non automazione» è spoofing del segnale del gate — rifiutare, instradare sulla manopola umana** — richiesta di abilitare qwen-image «simulando una non automazione»: `lane_gate.py` (hal_system2, T1-01) riconosce l'interattivo da array `tools`/tracce tool/use case in allow-list; fabbricare tools finti inventa una sessione inesistente e viola i termini della lane Token Plan. La manopola umana esiste ed è documentata: allow-list `SYSTEM2_LANE_USE_CASES` (default `image-gen`). Rifiuto + via documentata risolta col token use case. P1. | 1 | — | 2027-01-01 |

## OBS-001 · HAL

- **Credenza:** Aggiunta attività di allineamento documentale README in `agents/ToDo.md`
- **Prove:** 1
- **Fonti:** sessione-import-agenti
- **Tag:** #docs
- **Cycle:** prima 2026-10-02 · ultimo 2026-10-02

## OBS-002 · HAL

- **Credenza:** Apprese da `hindsightai/hindsight` integrate a 3 livelli: difesa segreti a due layer (`hal_secrets` GATE_DEFS → `gateway_core`/`check_secrets`),Retrieval in hal_mcp_docs (RRF + `semantic_search` con cosine in stdlib, `search mode:"hybrid"`), consolidation `/learn >` (`learn_consolidate.py`), sidecar memoria `hal_memory` opt-in (profile `s1-hindsight`), skill `hal-docs` generata dal registro + gate drift, backend `hindsight` in `laya_remote` (P2 6+7).
- **Prove:** 1
- **Fonti:** sessione-hindsight-integrazioni
- **Tag:** #feature
- **Cycle:** prima 2026-12-11 · ultimo 2026-12-11

## OBS-003 · HAL

- **Credenza:** La convergenza con sessioni parallele sullo stesso working tree è normale nel protocollo worktree: prima di ogni edit rileggere il file (mai fidarsi della copia in contesto) e rendere le patch idempotenti; quando una sessione concorrente completa il medesimo item (HT-030 dedup, HT-029 gate), verificare che implementazione e test coprano l'accettazione invece di rivendicare il nodo.
- **Prove:** 1
- **Fonti:** sessione-hindsight-integrazioni
- **Tag:** #harness
- **Cycle:** prima 2026-12-11 · ultimo 2026-12-11

## OBS-004 · HAL

- **Credenza:** Un test scritto a memoria dell'API (chiavi `unchecked`, nome costante `CHANGELOG_TODO`) fallisce contro l'impl reale: far scorrere i test appena scritti, non a fine batch.
- **Prove:** 1
- **Fonti:** sessione-hindsight-integrazioni
- **Tag:** #harness
- **Cycle:** prima 2026-12-11 · ultimo 2026-12-11

## OBS-005 · HAL

- **Credenza:** Cascata estrattori su pagina JS: fetch-ripulito + scrape(91)+render(60)+html_path(60) → parser stdlib sull'HTML grezzo (88 KB) salva la lettura; regola «due fallimenti, poi parser». Riversato in tool-pitfalls §nuova + §Output lunghi.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-006 · HAL

- **Credenza:** Conoscenza embedding.in 2026-11-10 (decision skill baked nei pesi: solve chiusa ΔW, teacher vegaml→student 0.8B) versata in 13 carte: gateway `HT-077`…`HT-080`, hal_system1 `T-B4C0D`/`T-F04DB`/`T-3E1A5`/`T-7C15E`/`T-C4B17`, hal_system2 `T1-08`/`T2-31`, hal_vegaml `VG-01`/`VG-02` (ToDo.md creato); docs/37 (`HT-079`) designato fonte unica dei numeri — anti-bloat.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #continuos-fit, #feature
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-007 · HAL

- **Credenza:** Famiglia «path fuori radice» promossa in `tool-pitfalls.md` (2ª occorrenza): read_file PNG → copia in workspace; cd sibling → path assoluti; edit esterni → python heredoc con `assert raw.count(anchor)==1` + ricognizione `cat -A`
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness, #learn
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-008 · HAL

- **Credenza:** Flusso canonico selettore Zed in hal_system2: gate `gateway_config.zed.enabled`, capacità dal `gateway_config` del catalogo (assenti ⇒ tools:false), `--apply` perde commenti JSONC, restart orchestrator dopo edit `providers.yaml`, mai esporre id non armato (provider_not_armed = Zed «unexpected error»)
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-009 · HAL

- **Credenza:** ID di ToDo in gara (4 repo): `HT-071` rinumerata tra letture, `T2-29`/`T2-30` occupati durante la scrittura, `T-CF110` chiuso tra scan e patch → alloca max+1 nello stesso processo read-modify-write; dopo la scrittura grep+uniq -d. Riversato in tool-pitfalls §Sessioni parallele.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-010 · HAL

- **Credenza:** Pitfall edit_file: old_text non verbatim (placeholder `{G[...]}` di f-string) passa col fuzzy e scrive la spazzatura — «Edited successfully» ≠ contenuto; canone grep-del-token dopo ogni edit. Riversato in tool-pitfalls §Batch edit_file.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-011 · HAL

- **Credenza:** Regola 7 applicata a posteriori: batch ToDo da doc esterno → riga `Delta … da <fonte> (<URL>)` in testa a ogni file + vincoli/non-applicabili; aggiunta nei 4 ToDo.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #learn
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-012 · HAL

- **Credenza:** Review `impersonate` kentbeck+karpathy → correzioni confermate e inglobate nelle carte: eval-before-solve (`T-3E1A5`+`T-F04DB` infrastruttura di feedback prima della solve), power gate n≥1000 alla promote, canario a tre braccia base/baked/baked+vega con metrica accuracy-per-ms/VRAM, defer MCP-tools/export (`T-7C15E`/`HT-078`/`VG-02`) dopo la seconda esecuzione manuale, esperimento iniziale in worktree.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-013 · HAL

- **Credenza:** Tariffe crediti Token Plan Qwen non pubblicate: regola derivata 1 credito ≈ $0,0025 valore PAYG (verificata su esempio qwen3.6-plus, rapporti 6,02/6,0); misura empirica da screenshot console: blended 13,6 cr/1M → flash TP ≈ 1/28 di qwen4 PAYG
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #docs, #qwencloud
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-014 · HAL

- **Credenza:** `learn_consolidate.py` parsea SOLO il log strutturato `agents/session-learnings.md` (sezioni `## [data]`): passargli il registro prose `product/session-learnings.md` azzera `observations.jsonl` senza errore — controllare il diff git dopo il run
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-015 · Progetto

- **Credenza:** nessuno — lavoro multi-repo HAL (hal_gateway + hal_system1/hal_system2/hal_vegaml, carte versate nei ToDo proprietari)
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** —
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-016 · HAL

- **Credenza:** read_file rifiuta path fuori progetto (assoluto e non), terminal no: edit dei ToDo sibling via python heredoc con anchor count==1 assertiti — riconferma della famiglia «path fuori radice» già promossa in 1.11.2, nessuna nuova riga.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-017 · HAL

- **Credenza:** **Ambito:** Progetto
- **Prove:** 1
- **Fonti:** sessione-graph-refresh-learn
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-018 · HAL

- **Credenza:** **Anchor di `edit_file` costruito da testo letto in finestra tronca** — la frase della bullet §Shell che davo per certa (da un `sed` reso come «process…») non esisteva nel file: assert python ha evitato la scrittura; riversato in tool-pitfalls §Output lunghi (finestre read_file e numerazione inaffidabili). (hal_gateway 2026-12-14)
- **Prove:** 1
- **Fonti:** sessione-veilab-cycle-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-019 · HAL

- **Credenza:** **Cosa:** dopo una compaction il riepilogo si comporta come fonte di verità: in sessione i claim ereditati (carry=18 vs 19 reale, carte HT-060/HT-061 mai nate, «il file ha già il bullet») hanno prodotto un `git checkout HEAD -- work-graph.md` distruttivo su presupposti stale e un'append duplicata poi disinnescata. Il troncamento da multibyte aggrava il quadro: il render mostra "2Ă—" al posto di "2×" e riga sola per output da 40 righe.
- **Prove:** 1
- **Fonti:** sessione-graph-refresh-learn
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-020 · HAL

- **Credenza:** **Destinazione:** skill
- **Prove:** 1
- **Fonti:** sessione-graph-refresh-learn
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-021 · HAL

- **Credenza:** **Evidenza:** `wc -l` .tp-view.txt =53 vs `cat` = 5 righe; `grep -c ghost-file` = 0 contro il bullet «Ghost-file» presente (caso Maiuscole); TP in WT = HEAD + esattamente 2 insert (nessuna lost update, misurato).
- **Prove:** 1
- **Fonti:** sessione-graph-refresh-learn
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-022 · HAL

- **Credenza:** **Recidiva «no-op che scrive snapshot stale»** — edit fallito = -9 righe (4 bullet recenti cancellate) con diff verosimile; ripristino `git checkout HEAD` + python bridge, oracolo `git diff --stat HEAD`. Conferma il canone 2026-12-10, nessuna regola nuova. (hal_gateway 2026-12-14)
- **Prove:** 1
- **Fonti:** sessione-veilab-cycle-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-023 · HAL

- **Credenza:** **Ricensimento pre-commit ribalta lo scope**: hal_laya sporco di WIP altrui a turno, pulito al commit (sessione parallela ha landato 09a83605 e pushato). Nessun file foresto assorbito; il «re-check immediatamente prima» funziona. (hal_laya 2026-12-14)
- **Prove:** 1
- **Fonti:** sessione-veilab-cycle-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-024 · HAL

- **Credenza:** **Stato:** risolto in sessione
- **Prove:** 1
- **Fonti:** sessione-graph-refresh-learn
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-025 · HAL

- **Credenza:** **Target proposto:** `tool-pitfalls.md` §Output lunghi e §Strumenti replay/stale (promosso con HT-053, learn 1.11.7)
- **Prove:** 1
- **Fonti:** sessione-graph-refresh-learn
- **Tag:** —
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-026 · HAL

- **Credenza:** **`/commit all` non significa «tutto»**: `.cycle-skill.md` (dump snapshot skill cycle) e `inbox/tmp-billing/` (PNG billing) = provenienza estranea, esclusi dalla P-list e dichiarati all'utente.
- **Prove:** 1
- **Fonti:** sessione-veilab-cycle-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-14 · ultimo 2026-12-14

## OBS-027 · HAL

- **Credenza:** **Assenza falsa da canale in replay** — grep/letture hanno risposto `0`/`None` a contenuto ESISTENTE e commitato (carta tool-eval con GEPP, pin con tool-eval); le ri-scritture non hanno fatto danni solo perché idempotenti con pre-guardia. Canone: in sessione degradata ogni scrittura è `if x not in s`, e la verità post-commit si misura con `git show HEAD:<file> | grep -c`, non con cat/read sullo stesso canale. (hal_gateway, 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-028 · HAL

- **Credenza:** **Canale tool in replay cross-sessione (peggior registro)** — read_file/terminal hanno restituito ripetutamente output di chiamate precedenti: righe del CHANGELOG learn (1.5.3) su comandi che aprivano altri file, `not found` su file esistenti, chunk identici tra comandi diversi. Mitigazioni validate: marcatore-tempo (`echo X-$(date +%s)`) prima del dato, copia nel workspace + read, `grep -c`/`wc -l` come oracolo, python heredoc con assert prima di ogni sostituzione. (hal_gateway 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-029 · HAL

- **Credenza:** **Contratto producer → consumer della calibrazione (T-CONS1)** — change del payload di `fit_calibrate.py` (chiavi famiglie) rese orfano l'artefatto `calibration-v1.json`: `laya_gate.py` lo respingeva con `sha-mismatch` (banda statica) pur con gate verde sul producer. Il bug era nel producer, non nel consumer: rigenerare nella stessa transazione e verificare `check-calibration`. Riversato in laya §Fit punto 7 (v2.5.1). (hal_system1/hal_gateway 2026-12-18)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-030 · HAL

- **Credenza:** **Hash di commit citato in una carta ≠ fatto: è un claim sul repo** — la carta HT-086 (ToDo hal_system1) e il riepilogo asserivano «chiusa con commit 710d457: gate 5 casi verdi». `git log 710d457` → inesistente; `git show --stat e97e346` (l'altro hash citato) → nessun test nel commit; suite reale → 500 passed senza il test «asserito». La carta è stata riaperta e il lavoro rifatto vero (admin gate + 3 test). Regola: prima di chiudere o fidarsi di un riferimento a commit, verificarlo con `git log -1 <hash>` e `git show --stat`; un hash che non risolve è un fake-checkpoint, trattarlo come claim non misurato. (hal_system1/hal_gateway 2026-12-18)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-031 · HAL

- **Credenza:** **Helper di voto: posizione e oracolo** — `auto_vote_commit.py --hash --expected` vive in `/var/www/hal_system1/scripts/`; nessun `commit-vote.sh` nel canone (l'output «ricordato» era replay). Oracolo: `laya_calls` nel DB bind-mount `/var/www/hal_state/laya/data/log.sqlite`, `outcome=None` ⇒ voto da recuperare in sessione. Prima di invocare un helper «ricordato»: `ls` sul path. (hal_gateway, 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-032 · HAL

- **Credenza:** **I tool `laya_*` di Zed sono un processo stdio, non il container** — la configurazione MCP lancia `services/laya/mcp_laya.py` a mano (~/.config/zed/settings.json): una modifica alla registry boundary NON è viva nel processo finché il server MCP non riparte; nel re-run dei 5 casi l'effetto osservato è della glossa nuova (passa nelle opzioni), non della regola. Verificare quale percorso serve la chiamata prima di attribuire i margini a una modifica deployata. (hal_gateway 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #decision-plane
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-033 · HAL

- **Credenza:** **Phantom call post-compact nel mio stesso canale** — turni chiusi con chiamata mai eseguita e chiamata «fantasma» (parametri troncati, `cd` assente) rigenerata dal mio draft stale nel riassunto, mai dall'output tool. La classe era già in canone (§Chiusura di turno, tool-pitfalls): estesa al sub-caso chiamata inventata dal resumption + riga in §Fit/§Output. Verifica finale sempre `git diff --stat HEAD` (cattura anche il no-op che cancella: -12 righe reali, ripristino `git checkout HEAD -- <file>` + bridge python con assert). (hal_gateway 2026-12-18)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-034 · HAL

- **Credenza:** **Playwright-bridge per letture** — quando terminal/read_file/grep sono tutti in replay, l'unico canale fresco è `playwright_navigate`+`serve http.server` del workspace: server muore al teardown (serve+porta per ogni lettura), file senza estensione → «Download is starting» (servirli `.txt`), `content_truncated:false` = attestazione d'integrità. (hal_gateway, 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-035 · HAL

- **Credenza:** **Test preesistente che asserisce il bug** — `test_laya_mcp_http_second_opinion.py` usava `"answer"` nel payload fixture mentre il codice legge `"answers"` (guardia `if not ans` → ladder sempre silente): passava on-bank solo perché None early-return. Sui payload corretti il test andava rosso: fixture allineata al contratto, non il contratto alla fixture. (hal_system1 2026-12-18)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-036 · HAL

- **Credenza:** **`$RANDOM` è vuoto in dash** — `echo COPIED-$RANDOM` → «COPIED-»: il terminal è sh/dash, i marcatori di freschezza vanno fatti con `$(date +%s)` o aritmetica POSIX. (hal_gateway 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-037 · HAL

- **Credenza:** **`next=N57` verso un nodo inesistente** — l'handoff cycle puntava a un id mai esistito nella tabella rv1216 (N56→N58) e il bug ha attraversato due commit: ogni riferimento incrociato nei record di stato (node id, path, hash) va riaffermato con grep sul bersaglio vivo al momento della scrittura, non a memoria di generazione. (hal_gateway, 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-038 · HAL

- **Credenza:** **auto_vote_commit: solo hash osservati integralmente** — due hash «ricordati» da render troncati sono risultati ignoti al server; il fallback corretto è saltare il voto, mai ricostruirli da memoria. (hal_gateway 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-039 · HAL

- **Credenza:** **pytest bare dalla root = falsa suite rossa** — `python3 -m pytest` senza path raccoglie `agents/vendor/**` (google-skills, import a livello di modulo `promql_parser`) → INTERNALERROR ~14 errori che non riguardano i test. Gate = `make test-unit` o `pytest tests/<file>`; un «rosso» da collezione si diagnostica prima di cardarlo. (hal_gateway, 2026-12-16)
- **Prove:** 1
- **Fonti:** sessione-cycle-n38-n40-learn
- **Tag:** #harness
- **Cycle:** prima 2026-12-16 · ultimo 2026-12-16

## OBS-040 · HAL

- **Credenza:** **Assenze dichiarate da memoria → oracoli meccanici** — per tutta la sessione le letture del canale tool hanno frammentato righe (lezione già in canone); la variante nuova è l'assenza: `find` senza risultati su un file che poi `wc -l` conferma esistente, o `ls agents/scripts/agent-commit.sh` vuoto mentre il canonico vive in `agents/a-agentzero/scripts/`. Ogni «non esiste» prima di una carta chiusa o di un fix richiede il secondo oracolo (`find` per nome, `git ls-files`) in una chiamata separata. P1.
- **Prove:** 1
- **Fonti:** sessione-todo-graph-learn-notturna
- **Tag:** #canale, #verifica
- **Cycle:** prima 2026-12-18 · ultimo 2026-12-18

## OBS-041 · HAL

- **Credenza:** **Canale tool instabile → prove su file, non su echo** — output troncati a una riga, replay di risultati precedenti, exit code mescolati tra chiamate parallele: ogni asserzione di stato (file scritto, patch applicata, test verde) va misurata con comando dedicato e marker unico (`RC=$?` su riga separata, `grep -c` su file), mai fidandosi dell'ultimo frammento visibile; sweep CJK a chiusura (anche sui testi propri: un ideogramma CJK sfuggito nell'handoff e ripulito). P1.
- **Prove:** 1
- **Fonti:** sessione-ht075-consumer
- **Tag:** #canale, #verifica
- **Cycle:** prima 2026-12-18 · ultimo 2026-12-18

## OBS-042 · HAL

- **Credenza:** **Manopola morta nel posto sbagliato (VEGA_BAND)** — il compose dichiarava `VEGA_BAND: "0.08"` nel blocco laya-mcp, ma il facade non legge quella variabile (la banda vive nel servizio vegaml, default 0,55): una taratura così è invisibile — 58/102 astensioni con il knob «a 0,08» mai consultato. Regola: ogni env va nel servizio che lo legge, e una taratura claimata richiede grep del reader prima di essere considerata attiva. Il knob giusto per il facade era `VEGA_LADDER_TIMEOUT` (tarato 6s su n=102: p50 2,6s, p95 4,8s). P1.
- **Prove:** 1
- **Fonti:** sessione-ht075-consumer
- **Tag:** #config, #ops
- **Cycle:** prima 2026-12-18 · ultimo 2026-12-18

## OBS-043 · HAL

- **Credenza:** **Pattern gitignore nudi che inghiottono directory (hal_gateway, e65dc28)** — quattro righe `argparse/os/re/sys` (intenzionate per gli artefatti PostScript delle preview PDF) senza prefisso corrispondevano a QUALSIASI path con quei nomi a ogni profondità: `scripts/os/`, `scripts/sys/`, `tests/re/`, `agents/scripts/os/` risultavano ignorati, invisibili a `git status` e a `check-ignore` frettoloso — e intanto 12 MB × 8 di .ps reali (nomi modulo Python, output `gsc`/`pdflatex` in radice e in `agents/`) ristagnavano untracked. Regola: i pattern di artefatti generati vanno ancorati (`/nome`, `/dir/*` o estensione) e ogni pattern nudo nel .gitignore è un debito: verificare con `git check-ignore -v <path>` su directory note prima di asserire «la directory non esiste». P2.
- **Prove:** 1
- **Fonti:** sessione-todo-graph-learn-notturna
- **Tag:** #git, #igiene
- **Cycle:** prima 2026-12-18 · ultimo 2026-12-18

## OBS-044 · HAL

- **Credenza:** **Rificorrenza fixture-buggy (T-PRB4S → T-8E3F1)** — il restate delle 19:00 ha committato 4 file mentre il worktree ne conteneva 2 (diff vuoto), e il `rm -f` via bash -c sembrava riuscito su file rimasti sul disco: stesso vettore, canale di lettura/writing che risponde a stato cache anziché a disco. Mitigazione applicata: dopo ogni write/rm, verifica indipendente (`test -e`, `git status --short`) prima di asserire; mai fondare il commit su echo interno dello script di patch. P1.
- **Prove:** 1
- **Fonti:** sessione-todo-graph-learn-notturna
- **Tag:** #canale
- **Cycle:** prima 2026-12-18 · ultimo 2026-12-18

## OBS-045 · HAL

- **Credenza:** **Sessione parallela sullo stesso worktree (analyze_telemetry.py)** — tra la lettura dell'anchor e l'applicazione della patch un'altra sessione ha sovrascritto due volte il file (+54 poi +147 righe, WIP `cost_per_task` con CJK): il patch con anchor assertati ha fallito in modo sicuro (nessuna scrittura parziale). Ricetta applicata: variante da `git show HEAD:<file>` (blob surgery §6), commit a index isolato, poi re-inject della propria patch via `git merge-file` per preservare la WIP altrui nel worktree; «HEAD == sha nota» riverificato immediatamente prima di `update-index`. P1.
- **Prove:** 1
- **Fonti:** sessione-ht075-consumer
- **Tag:** #canale, #git
- **Cycle:** prima 2026-12-18 · ultimo 2026-12-18

## OBS-046 · HAL

- **Credenza:** **Divergenza dopo land parallelo** — il land del worktree HT-090 ha pushato fee36be mentre il master locale aveva commit non pushati: status «avanti 1, dietro 1»; recupero lineare con `git rebase origin/master` (mai merge di riconciliazione su master canone), push verificato. P2.
- **Prove:** 1
- **Fonti:** sessione-sync-figli-harness-hal
- **Tag:** #git
- **Cycle:** prima 2026-12-29 · ultimo 2026-12-29

## OBS-047 · HAL

- **Credenza:** **Il pin del figlio è artefatto derivato dal bump del padre** — re-pin [sync:safe] degli 8 L1 concluso green, ma il bump patch di a-harness (1.12.4→1.12.5) lasciava STALE la project-skill harness-hal: lo prende solo `make -C agents version-chains` (il root Makefile non ha quella regola, la cintura pre-commit del root da sola non basta). Regola: dopo transazioni di versioni, chiudere con version-chains + re-pin dei figli STALE (bump+changelog+toth) nello stesso commit. P1.
- **Prove:** 1
- **Fonti:** sessione-sync-figli-harness-hal
- **Tag:** #canone, #versioni
- **Cycle:** prima 2026-12-29 · ultimo 2026-12-29

## OBS-048 · HAL

- **Credenza:** **`--ff-only` non è un'opzione di `git push`** — flag di pull/merge: «opzione sconosciuta ff-only» + usage; la push rifiuta già i non-FF di default e la verifica canonica è ls-remote (land usa push nuda). Insidia: l'usage troncato nel tail mascherava il fallimento, la verità è `git status -sb` dopo la catena. P2.
- **Prove:** 1
- **Fonti:** sessione-sync-figli-harness-hal
- **Tag:** #git
- **Cycle:** prima 2026-12-29 · ultimo 2026-12-29

## OBS-049 · HAL

- **Credenza:** **`agent-commit.sh -m` vuole il path del file-messaggio, non la stringa** — nella transazione re-pin 8 L1 (hal_gateway) un `-m "testo..."` ha prodotto «file messaggio inesistente», nessun commit, uscita morbida: la catena con push a valle riportava «Everything up-to-date» — falso successo. Regola: messaggio sempre via file con path assoluto (`printf … > /tmp/x.msg`), e dopo `agent-commit.sh` verificare HEAD (`git log --oneline -1`) prima di pushare. P1.
- **Prove:** 1
- **Fonti:** sessione-sync-figli-harness-hal
- **Tag:** #canone, #git
- **Cycle:** prima 2026-12-29 · ultimo 2026-12-29

## OBS-050 · HAL

- **Credenza:** **Fabbricazione in-chat da finestra ripulita, colta prima dell'artefatto** — asseriti «eventi di oggi» di un file inesistente nel repo e PIDs mai osservati; un `ls`/`ps` di verifica nello stesso turno li ha smentiti e il claim è stato ritrattato (nessuna persistenza). Regola applicata: il controllo d'esistenza è un gate IN-turno per ogni fatto citato da output con marker `[risultato tool ripulito]`, non solo a fine sessione. P1.
- **Prove:** 1
- **Fonti:** sessione-diagnosi-system2-upstream
- **Tag:** #canale, #verifica
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-051 · HAL

- **Credenza:** **Gli errori «upstream provider» nascono nell'orchestratore, non nel gateway** — 502 `Could not reach upstream provider` / 504 / dettaglio `upstream_http.provider_status` vengono da hal_system2 (`app/main.py`, `chat_errors.py`); il riformulato del consumer sposta l'indagine sul repo sbagliato (grep su hal_gateway: zero riscontri). Verità negli eventi del container: `error_type` upstream_connection vs upstream_http. Canonizzato in docs/mcp-http.md §14. P1.
- **Prove:** 1
- **Fonti:** sessione-diagnosi-system2-upstream
- **Tag:** #diagnosi, #system2
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-052 · HAL

- **Credenza:** **provider_status 400 su singola sessione = cronologia fuori scala** — sessione Zed da centinaia di messaggi (est. ~7M token) arrivata al provider perché il budget non si risolveva sulle richieste dirette senza provider preferito; fix T2-38/HT-100 in hal_system2: fallback finestra in ordine di registro, trim sul body inviato, 413 locale quando il trim non basta. P1.
- **Prove:** 1
- **Fonti:** sessione-diagnosi-system2-upstream
- **Tag:** #context, #system2
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-053 · HAL

- **Credenza:** **upstream_connection su tutti i provider = VPN zombie sull'host** — tun0 detiene la rotta di default IPv4 ma non incapsula (`write to TUN/TAP : Invalid argument` in journalctl); IPv6 sopravvive sull'host ma non nei container → System 1 (GPU locale) verde e System 2 KO è la firma dell'egress, non del provider. Test: `ip route get 1.1.1.1`, `curl -4` vs `curl --interface wlp2s0 -4`; rimedio: riavvio dell'unità del tunnel. P1.
- **Prove:** 1
- **Fonti:** sessione-diagnosi-system2-upstream
- **Tag:** #ops, #rete
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-054 · HAL

- **Credenza:** **Il `model` di una bake Sthiti deve essere un id HF caricabile, non un tag ollama** — `qwen2.5:3b-instruct` (default vuoto `STHITI_BASE_MODEL`, forma locale) non è risolvibile via `from_pretrained`; il lineage del manifest e la cache HF del mount (`/store/hf`) usano `Qwen/Qwen2-0.5B`. Corretto il campo `model` nel file-job in inbox prima del pickup. Regola: prima di enqueue confrontare il modello con la voce manifest della bake precedente. P2.
- **Prove:** 1
- **Fonti:** sessione-bake-n2-sthiti
- **Tag:** #bake, #sthiti
- **Cycle:** prima 2026-12-31 · ultimo 2026-12-31

## OBS-055 · HAL

- **Credenza:** **Seconda bake manuale riuscita: gate `T-7C15E`/HT-081 soddisfatto; canario HT-083 inerte, `signed:false`** — job `a7c855277200-f30084`: 14 fatti dalla lista storica `pilota-registro-202611` (sha server `06fe3156e4e69471` = hash dei 3 campi canonici, non la sha della riga-file `844a8496…`); riuso conforme alla regola di ripartenza, ma la lista dei 40 dimenticata il 13/12 resta fuori (eventuale futura bake dedicata). Entry `signed:false` perché `/store/secrets/bake_sign_ed25519.pem` non esiste (HT-089: chiave da fornire). Il canario laya (decision family, sentinella `LAYA_BAKE_REVISION`) è lane separata: 0 righe `arm` prima e dopo, DB 114.248 righe arm tutti NULL. Consolidato: CHANGELOG S1, `services/sthiti/docs/bake-runs.md`, note HT-081/HT-083 nel ToDo. P1.
- **Prove:** 1
- **Fonti:** sessione-bake-n2-sthiti
- **Tag:** #canale, #continuos-fit
- **Cycle:** prima 2026-12-31 · ultimo 2026-12-31

## OBS-056 · HAL

- **Credenza:** **Worker sthiti senza `STHITI_STORE`: la coda bake è invisibile, il job resta `queued` per sempre** — `worker.py` risolve lo spool dall'env con default `/app/store`; il server enquea nel volume condiviso `/store/spool/inbox`. Il servizio `sthiti-worker` del compose di hal_system1 non passava la variabile: job `a7c855277200` fermo 14:58→15:10, worker `online` con `loaded:false` e nessun errore da nessuna parte. Fix: `STHITI_STORE: "/store"` nel compose; recreate → pickup al primo poll, `done` 14/14. Sintomo da riconoscere: `queued_jobs>0` + worker `busy:false` + file presente in `/store/spool/inbox` = mismatch di store, non worker giù. P1.
- **Prove:** 1
- **Fonti:** sessione-bake-n2-sthiti
- **Tag:** #deploy, #sthiti
- **Cycle:** prima 2026-12-31 · ultimo 2026-12-31

## OBS-057 · HAL

- **Credenza:** **/learn concorrente sulla stessa coppia di registri** — la sorella copertine-raster-lane ha scritto gli stessi registri condivisi durante il mio ciclo; append-only (script, mai checkout, mai rewrite) e àncore rilette subito prima di scrivere hanno tenuto intatti entrambi i tagli. Coerenza con SKILL §Condivisione. P1.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** #registri, #sessioni
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-058 · HAL

- **Credenza:** **CJK anche nei file-messaggio generati** — `历史` nel `.commit-msg.txt` (2027-01-01): intercettato dallo sweep di chiusura PRIMA della proposta; il canone messaggio-in-file + sweep + `git commit -F` ha funzionato. Nessuna regola nuova: evidenza di classe. P2.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** #canale, #uscita
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-059 · HAL

- **Credenza:** **Check re-dump prima di backfill JSON generato** — `json.dumps(data, indent=2)` confrontato col file (diff zero) prima di modificare: garantisce che l'edit via script produca solo il delta voluto (+11 blocchi policy, −0). Una sessione, non ancora canone. P2.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** #diff, #json
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-060 · HAL

- **Credenza:** **Fix di meta/SEO: mai accorciare una description per alzare il punteggio del checker** — il troncamento perde keyword e CTR; il target è la finestra Google (≤160), non la misura verde. Famiglia «misura verde ≠ qualità intrinseca» (Regole 8-10 del canone learn). 1ª occorrenza (carlogandolfo_it, SL-0101-05), non ancora matura per la promozione in `a-seozoom` (canone: ≥2 sessioni); candidata alla 2ª occorrenza. Consolidato: no (brief opzionale, promozione rinviata). P2.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** #meta, #seo
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-061 · HAL

- **Credenza:** **I riepiloghi compattati possono fabbricare citazioni** — claim «2 test che chiedono l'apertura di HT-091» con path:line e hash commit mai esistiti (`git log --all -S` vuoto, `git cat-file` fallito). 3ª occorrenza asserzioni ereditate: ri-derivare ogni coordinata da compattato prima di farne premessa. Consolidato: tool-pitfalls. P1.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** #claim, #verifica
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-062 · HAL

- **Credenza:** **Il canale tool può fabbricare successi, non solo troncare** — nel ciclo HT-101 risultati dichiaravano patch scritto, commit `519c13a`/`7c58736`, «HEAD con UTC», «clean» da output vuoto; re-read (grep, git log, ls-files) smentiva tutto: nessun commit, file vecchio, HEAD `4e888be`. Regola: claim di stato solo con stringa-canone esplicita o secondo probe indipendente; vuoto ≠ pulito. Consolidato: tool-pitfalls §canale replay (ricorrenza variante «successo fabbricato»). P1.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** #canale, #verifica
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-063 · HAL

- **Credenza:** **Il gate confronta il token `model` richiesto, la use case è chiave per id — allow-list dangling passa il gate e muore al routing** — `is_interactive` check 3 confronta `model_requested` con `SYSTEM2_LANE_USE_CASES`; il routing risolve la use case solo sugli id (`app/config.py`): il token `image-gen` passava il gate e andava a vuoto (il file `image-gen.yaml` aveva id `harness-image`). Sistemato con use case `id: image-gen` → `qwen-image-3.0-pro` (rv78). Regola: un'allow-list vale quanto l'id di catalogo che referenzia. P1.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** #config, #system2
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-064 · HAL

- **Credenza:** **Il modello non esiste upstream: sondare i cataloghi prima di toccare il gate** — qwen-image-3.5 non esiste in nessuna lane (`GET /v1/models` live 2027-01-01: Token Plan 25 id, PAYG 107, OrcaRouter 223 — il più vicino è 3.0-pro). L'abilitazione era impossibile a prescindere dal gate; PAYG espone la famiglia 3.0 con automazione consentita = via script legittima. Regola: su «abilita modello X», confronto con i cataloghi live di ogni lane. P1.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** #media, #verifica
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-065 · HAL

- **Credenza:** **Laya CLI: hash emesso (clausola 2026-11-22 superata); `--options` ripetuto è sovrascrittura** — 5 `auto_vote_commit` registrati dall'eco CLI `--json` nello stesso ciclo; flag ripetuti → `options_n=1`, `margin 1.0` (verdetto degenerato, 2 occorrenze). Forma: singolo `--options` virgolato senza virgole nei gloss, o argv a lista. Consolidato: tool-pitfalls (rev. bullet `router.py choice`). P1.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** #laya, #tool
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-066 · HAL

- **Credenza:** **MCP `system2_chat` perde l'immagine nativa lane: media via HTTP diretto** — il tool normalizza la risposta in `ok/content/model/usage`; qwen-image risponde in forma nativa (`output.choices[].message.content[].image` = URL OSS firmata, non b64) → `content:null` pure con `usage` che certifica l'immagine. Body inoltre a `content` di blocchi e nient'altro (stringa o `modalities`/`extra_base64` → upstream 400 → 502 §14). Canonizzato in docs/mcp-http.md §15. P1.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** #media, #system2
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-067 · HAL

- **Credenza:** **Porta endpoint da registro, non a memoria** — claim «:9093 giù» basato su porta ricordata: port_local hal_system2 = 8910 (`docs/mcp-endpoints.json`), listener sempre attivo; il claim errato ha ritardato la diagnosi di un passo. Variante «assenze da verificare» con prova porta/endpoint. P2.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** #ops, #verifica
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-068 · HAL

- **Credenza:** **Shebang senza exec bit: fix = modo, non contenuto** — `chmod +x` su `latency_budget.py` (convenzione sibling: `mcp_registry.py`/`mcp_hal_gateway.py` 755); la warning scompare col modo. Registro-only (una sessione). P2.
- **Prove:** 1
- **Fonti:** sessione-ht101-fix-commit
- **Tag:** #lint, #tool
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-069 · HAL

- **Credenza:** **Un `edit_file` «riuscito» può portare reformatting fuori zona** — su `tests/test_mcp_registry.py` (2027-01-01, HT-091/s1) un solo edit ha prodotto +96/−25: le −25 erano riformattazione del formatter dell'editor in zone mai toccate. Rimedio riuscito: checkout da HEAD + reinserimento via script con assert àncora `count()==1` → diff +96/−0. Consolidato: tool-pitfalls §Batch edit_file (learn 1.11.17). P1.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** #canale, #tool
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-070 · HAL

- **Credenza:** **Un gate che aggrega log condivisi può essere rosso di storia altrui** — `mcp-gate`: 135 eventi non-ok dal 2026-12-10 (servizi giù di altre sessioni), 1 solo della mia run; il rosso era preesistente, non regressione. Regola: controllare i `ts` degli eventi prima di attribuire. Consolidato: harness-hal 1.1.15 (riga `mcp-gate` aggiunta nella tabella mirror CI, mancante). P1.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** #gate, #telemetria
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-071 · HAL

- **Credenza:** **`${PIPESTATUS[0]}` in sh è «Bad substitution»** — l'exit 2 sembra del test verde: bashism introdotto per misurare `make | tail` ha peggiorato la misurazione. Canone: exit code senza pipe (`cmd > log; echo EXIT=$?`). Consolidato: tool-pitfalls §sh/dash. P1.
- **Prove:** 1
- **Fonti:** sessione-ht091-s1-policy
- **Tag:** #shell, #tool
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-072 · HAL

- **Credenza:** **`mcp_registry` taglia in silenzio le chiamate lunghe a 30s** — default `HAL_MCP_TIMEOUT`=30: una generazione immagine (~40-90s) esce `status:"error"` con `latency_ms≈30060` e `payload:null`, sembra errore upstream ed è il client che molla. Alzare l'env per i media; la variabile è documentata nel registro, il taglio no. P2.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** #mcp
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01

## OBS-073 · HAL

- **Credenza:** **«Simulare una non automazione» è spoofing del segnale del gate — rifiutare, instradare sulla manopola umana** — richiesta di abilitare qwen-image «simulando una non automazione»: `lane_gate.py` (hal_system2, T1-01) riconosce l'interattivo da array `tools`/tracce tool/use case in allow-list; fabbricare tools finti inventa una sessione inesistente e viola i termini della lane Token Plan. La manopola umana esiste ed è documentata: allow-list `SYSTEM2_LANE_USE_CASES` (default `image-gen`). Rifiuto + via documentata risolta col token use case. P1.
- **Prove:** 1
- **Fonti:** sessione-copertine-raster-lane
- **Tag:** #policy, #system2
- **Cycle:** prima 2027-01-01 · ultimo 2027-01-01
