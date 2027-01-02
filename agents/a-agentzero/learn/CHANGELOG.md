# Changelog — learn

## [1.11.24] - 2027-01-02

### Added

- `references/tool-pitfalls.md` — promozione L0 da `hal_system2` (ok utente 2027-01-02): 6 OBS promosse (014 quoting `python3 -c`→heredoc, 017 parser free-form continuation lines, 019 identità JSONL su contenuto semantico, 020 orchestratore multi-backend source-of-truth, 023 facade unico ingresso, 026 promozione cross-progetto via brief). OBS-028 (collasso output multiriga) NON promosso: già coperto da §«Canale tool: collasso di output multiriga». Fonte: `inbox/learn-promote-L0-2027-01-02.md`. [/learn !]
## [1.11.23] - 2027-01-02

### Added

- `references/tool-pitfalls.md` — nuova sezione «File tool e worktree fuori dal progetto» da `/learn !` sessione fix-pi-lint: `edit_file`/`read_file` sono scoped al project root e non raggiungono i worktree `/var/www/.wt/`; workaround (checkout main pulito, edit via terminal, o sessione Zed con root nel worktree). [/learn !]

## [1.11.22] - 2027-01-02

### Added

- `references/tool-pitfalls.md` — 3 nuove sezioni da `/learn !` sessione learn-promote-s1: collasso di output multiriga del canale tool (variante OBS-028); àncore di edit sull'header di sezione integrale (non troncato dal grep); cross-check `/proc/locks` prima di dichiarare un lock stuck. [/learn !]

## [1.11.21] - 2027-01-02

### Added

- `references/tool-pitfalls.md` — promozione hal_system1 (rev. 2, dedup obbligatoria): 2 nuove sezioni (OBS-170 tabelle markdown celle in eccesso; OBS-156 file vivi concorrenti solo inserzioni con àncora riletta) + 4 accodamenti (OBS-161 heredoc annidati in §Shell di lavoro; OBS-132/133/134 CJK nei messaggi di commit in §Frammenti CJK; OBS-146 write_file/edit_file attraverso symlink in §Path dei comandi L0; OBS-135 `git check-ignore -v` prima ipotesi in §Sessioni parallele). OBS-183 deduplicato: già in canone (checkout recovery + caveat file in gara), nessuna sezione aggiunta. [promozione learn hal_system1]

## [1.11.20] - 2027-01-02

### Added

- `references/tool-pitfalls.md` — sette promozioni da `product/observations.jsonl` di hal_system2 (OBS-014, 017, 019, 020, 023, 025, 026), applicate su richiesta esplicita dell'utente 2027-01-02 (condizione (b) di `consolidation-targets.md`, proof_count=1, anomalie troncate documentate nel brief): nuova sezione §Deploy e rebuild (OBS-023 «solo i file runtime giustificano `compose up`», OBS-020 «snapshot vs fatto», OBS-017 «suite verde ≠ percorso servito», OBS-025 «probe stantii»); bullet OBS-019 «esito dichiarato con exit 0 non è errore da inseguire» in §Processi distaccati; delta OBS-026 (seconda evidenza flush multi-bullet, guardia `agent-todo.py` suggerita) in §Registri condivisi; variante OBS-014 «interprete nudo ≠ venv del progetto» accanto a §Raccolta pytest. Bump patch (reference).

## [1.11.19] - 2027-01-02

### Added

- `references/tool-pitfalls.md` — due promozioni L2→L0 da `agents/observations.jsonl` (scope `Progetto`, 1 prova ciascuna, promosse su conferma esplicita dell'utente): **OBS-020** in §Registri condivisi (gate rosso su telemetria condivisa ≠ regressione propria — attribuire ai `ts` prima di indagare il diff; mai backfillare a mano file generati senza verifica byte-identical, o si corrompe la provenance) e **OBS-042** come variante «successo su path inesistente» nel bullet `edit_file` no-op (esito del tool ≠ riflesso sul disco in nessuna direzione: verifica indipendente dopo ogni scrittura).
### Fixed

- `references/tool-pitfalls.md` — tre promozioni dal brief di promozione carlogandolfo_it 2027-01-02: (1) §«Output lunghi restituiti a frammenti» — variante canale Zed 2027-01: output multi-riga collassa a una riga sola (di solito l'ultima) o viene riemesso stale; `read_file` su file appena scritto riporta vuoto o righe di altre sezioni; non concludere «file corrotto» dal display — verificare a conteggi (`wc -c`, `md5`, `grep -c`, `repr` ≤8 righe) e riscrivere solo ciò che la misura dichiara assente (estende T-D314A) [carlogandolfo_it 2027-01-02]; (2) nuova §Cartelle escluse dall'indicizzazione (`file_scan_exclusions`): path sotto dist/, build/ invisibili ai tool-file pur tracciati da git — usare terminale con patch python one-shot (`count()==1`), non inferire «non esiste» dal rifiuto [hub SL-1230-07 + SL-0102-03]; (3) nuova §Guardie del canale — riga `rm`: «Blocked by built-in security rule» è regola del canale, non errore di sintassi — un `rm` per chiamata o `Path.unlink` in python, mai riformulare lo stesso comando [SL-1230-08; carlogandolfo_it 2ª occorrenza 2027-01-02]. Bump patch (reference).

## [1.11.18] - 2027-01-01

### Fixed/Documented

- `references/tool-pitfalls.md` — due revisioni dal ciclo HT-101 (hal_gateway):
  §parametri/CLI Laya: clausola 2026-11-22 «la CLI non emette `request_hash`» SUPERATA (eco CLI emessa, 5 `auto_vote_commit` registrati) e nuova sotto-classe — ripetere il flag `--options` è store argparse (ultima vince, `options_n=1` `margin 1.0` degenerato; 2 occorrenze) contro la forma canonica a singolo `--options` virgolato o argv a lista; §canale replay/stale: ricorrenza variante «successo fabbricato» (commit `519c13a`/`7c58736`, «clean» da output vuoto, patch mai scritto — re-read indipendente obbligatorio, vuoto ≠ pulito) e conferma (3 violazioni) della regola producer→consumer.
- Registri: append HAL in `agents/session-learnings.md` e changelog in `product/session-learnings.md` (sessione-ht101-fix-commit). Nessuna ToDo nuova: benchmark warnings untracked = HT-101 (già aperta), niente da aprire qui.

## [1.11.17] - 2027-01-01

### Fixed/Documented

- `references/tool-pitfalls.md` — quattro delta di classe dalla sessione /cycle HT-091/s1 (hal_gateway): §«Batch edit_file non atomico» ricorrenza 2027-01-01 (edit singolo riuscito + reformatting fuori zona del formatter; rimedio checkout+script con assert àncora); §«sh/dash» variante `${PIPESTATUS[0]}` bash-only (exit finto 2 su run verde); §«Frammenti CJK» ricorrenza 2027-01-01 (历史 nel .commit-msg.txt, colto dallo sweep di chiusura — conferma che messaggio-in-file+sweep funziona); §«Asserzioni ereditate dopo compaction» 3ª occorrenza (riepilogo compattato con citazioni fabbricate: frase mai esistita nel repo, hash commit inesistente — ri-derivare ogni coordinata concreta).
- Registri: append HAL in `agents/session-learnings.md` e changelog in `product/session-learnings.md` (sessione-ht091-s1-policy). Nessuna ToDo nuova: residuali su HT-091 (open) e HT-101 (finestra).

## [1.11.16] - 2026-12-30

### Fixed/Documented

- `references/tool-pitfalls.md` §Chiusura di turno: ricorrenza 2026-12-30 (sessione diagnosi System 2 «Could not reach upstream provider») — fabbricazione in-chat di eventi/PIDs da finestra con marker `[risultato tool ripulito]`, colta da verifica d'esistenza in-turno (`ls`/`ps`) prima di ogni claim fattuale; nessuna persistenza in artefatti. Nessuna regola nuova: evidenza di classe. Contesto appreso fuori skill: catena di diagnosi canonizzata in docs/mcp-http.md §14 e registro HAL `agents/session-learnings.md` [2026-12-30].

## [1.11.15] - 2026-12-29

### Added

- tool-pitfalls §«Strumenti» (nuovo bullet): uscita `bash` che riporta lo stesso hash per path diversi — se uno dei file non esiste la riga è una lettura replay del canale tool (2026-12-29: finto mirror `/var/www/hal_laya/ToDo.md`, file inesistente). Regola: `test -f` prima di confrontare; mai claim «stesso file» basati su righe hash in uscita multi-file.
- tool-pitfalls §«Sessioni parallele» (estensione bullet checkout): 2ª occorrenza 2026-12-29 (`/todo regen+clean+flush`) — due `git checkout HEAD -- ToDo.md` per annullare edit propri hanno azzerato due contenuti di sorelle in gara; regola: prima del ripristino leggere il diff vs HEAD, se porta righe/ID non propri ripristinare solo la propria fetta con edit mirati.

### Note

- Registrazione `/learn !` 2026-12-29 in `product/session-learnings.md` (`sessione-todo-regen-clean-flush`). Lezione madre (channel tool che replaya risultati, restore da git) era già nel canone: consolidati solo i delta nuovi.

## [1.11.14] - 2026-12-29

### Added

- tool-pitfalls §«Sessioni parallele» (estensione bullet msg-file): variante 2026-12-29 — `-m` con STRINGA inline invece del path: «file messaggio inesistente», nessun commit, uscita morbida; in catena con push a valle sembra un successo («Everything up-to-date»). Regola: messaggio sempre via file con path assoluto + verifica HEAD prima della push.
- tool-pitfalls §«Push HTTPS interattiva»: nuovo bullet — `--ff-only` non è un'opzione di `git push` (vive in pull/merge); usage troncato nel tail maschera il fallimento, la verità è `status -sb` dopo la catena (push nuda + confronto ls-remote resta il canone).
- tool-pitfalls §«Registri condivisi: flush e guardie»: nuovo bullet — il pin del figlio è artefatto derivato dal bump del padre: a-harness 1.12.5 aveva lasciato STALE harness-hal (1.1.13); lo prende solo `make -C agents version-chains`, la cintura pre-commit del root da sola non basta.

### Note

- Registrazione `/learn !` 2026-12-29 in `product/session-learnings.md` (`sessione-sync-figli-harness-hal`). Esclusa dal consolidamento l'allucinazione di path/target (`agents/a-agentzero/scripts/`, target `test-contract`): fatti già nel canone.

## [1.11.13] - 2026-12-29

### Added

- tool-pitfalls §«Sessioni parallele»: «Anchor dei patch sul worktree con main sporco» — dopo `agent-worktree.sh new` gli anchor vanno riletti dal worktree (nel main checkout sporco sono stale); pre-validare i count di tutti gli anchor prima di scrivere (evidenza HT-090: assert fallito a riga 10, nessuna scrittura parziale).
- tool-pitfalls §«Path dei comandi L0»: «`skill_read` non serve i comandi L0» — «skill sconosciuta: 'slice'» ≠ assenza: il tool legge i bundle del canone, le slash-command si prendono col tool `skill` (globale) o `read agents/a-agentzero/commands/<cmd>.md`.
- Registrazione `/learn !` 2026-12-29 in `product/session-learnings.md` (sessione-ht090-mcp-retry: chiusura slice retry `mcp_registry.call`, lezione `mock.patch.dict` env assente → KeyError al ripristino, usare `os.environ.pop` + `addCleanup`).

### Note

- Drift registrato e NON risolto: `learn/SKILL.md` §Registri impone `product/session-learnings.md`, lo script di servizio usa `--log agents/session-learnings.md` e le voci 1.11.9–1.11.12 stanno lì; i due file divergono. Da comporre in slice dedicato.

## [1.11.12] - 2026-12-18

### Changed

- `references/tool-pitfalls.md`: sotto-caso **fake-checkpoint** nel bullet ghost-file — un hash di commit citato in una carta come prova di chiusura è un claim da verificare con `git log -1` prima di fidarsi o chiudere (evidenza T-6A1CD: carta HT-086 con commit 710d457 inesistente; lavoro rifatto con suite reale e 3 test verdi). Registrazione `/learn !` 2026-12-18 in `agents/session-learnings.md`.

## [1.11.11] - 2026-12-16

### Added

- tool-pitfalls §«Playwright-bridge per letture con canale tool in replay»: sezione nuova — quando terminal/read_file/grep sono tutti in replay, l'unico canale fresco è `playwright_navigate` su http.server locale; teardown per chiamata (serve proprio, porta propria), file senza estensione → download (servirli `.txt`), `content_truncated:false` come attestazione.
- tool-pitfalls §«Assenze da verificare»: variante speculare «un «si» auto-prodotto non è prova» — `next=N57` in handoff, nodo inesistente in rv1216, sopravvissuto a due commit: ogni riferimento incrociato (node id, path, hash) va grep-ato sul bersaglio al momento della scrittura.
- tool-pitfalls §«Processi distaccati/Strumenti»: helper di voto — `auto_vote_commit.py --hash --expected` vive in hal_system1/scripts (nessun `commit-vote.sh` nel canone: l'output «ricordato» era replay); oracolo `laya_calls` in `/var/www/hal_state/laya/data/log.sqlite` (`outcome=None` ⇒ non votato).
- tool-pitfalls §«Sessioni parallele»: «Raccolta pytest: mai bare dalla root» — `pytest` senza path raccoglie `agents/vendor/**` → INTERNALERROR da import a livello di modulo, finta regressione; gate = `make test-unit` o path espliciti.

### Changed

- tool-pitfalls §«Strumenti: risultati replay/stale»: variante «assenza falsa» — il canale rotto risponde `0`/`None` a grep di contenuto ESISTENTE; canone: scritture idempotenti con pre-guardia e verità post-commit misurata con git (`git show HEAD:<file>`).
- tool-pitfalls §«Shell di lavoro sh/dash»: marker `echo X-$RANDOM` vuoto in dash e riga-marcatore eseguita come comando → exit 127 silenzioso; forma canonica `echo "NN-$(date +%s)"`.

## [1.11.10] - 2026-12-16

### Changed

- tool-pitfalls §«Strumenti: risultati replay/stale del canale tool»: revisione della classe sulla sessione hal_gateway `/cycle N38 N40` (2026-12-16) — peggior registro noto (~20 replay, canali multipli, falsi errori `not found` su file esistenti). Aggiunta mitigazione validata: copia nel workspace + marcatore fresco, o `grep` sul path reale. Nessuna nuova sezione: consolidamento nella card esistente.

## [1.11.9] - 2026-12-14

### Added

- tool-pitfalls §«Output lunghi restituiti a frammenti»: anche le finestre `read_file` a range dichiarato passano dalla ripulitura — la numerazione della finestra è inaffidabile per fissare anchor di `edit_file`; verificare il numero reale con `grep -n`/`sed -n` sul file. Evidenza: hal_gateway `/learn !` 2026-12-14.
- tool-pitfalls §«Shell di lavoro»: il parametro `cd` del tool terminal accetta solo la root del progetto; `cd` esterni concatenati in `command` → fatal 128 intermittente. Forma multi-repo: cd=root + `git -C <ass>`. Evidenza: hal_gateway `/commit all push deploy` 2026-12-14.

## [1.11.8] - 2026-12-14

### Added

- tool-pitfalls §«Strumenti: risultati replay/stale del canale tool»: variante «index git disallineato» — il grep negativo su HEAD non fonda claim «transazione non atterrata»: riseminare `git read-tree HEAD` + diff cached prima di concludere; distinta dal replay del canale tool (index sporco vs output stale).

## [1.11.7] - 2026-12-14

### Added

- tool-pitfalls §Output lunghi: variante «troncamento da multibyte nel render del terminal» —
  `cut -c`/`substr` spezzano sequenze UTF-8 ("2Ă—" per "2×") e il collasso multi-line maschera
  i contenuti: affermare solo conteggi (`wc -l`, `grep -c`), slice ≤8 righe con marker a ogni
  riemissione (HT-053, parte 1).
- tool-pitfalls §Strumenti replay/stale: bullet «asserzioni ereditate post-compattazione» — i
  claim di stato del riepilogo (conteggi, ID, carte) vanno ri-derivati con probe minimal prima
  di azioni distruttive: in sessione un `git checkout HEAD --` basato su conteggi stale ha
  azzerato la sezione rv1213; carry dichiarato 18 (reale 19); grep case-sensitive smentiva il
  bullet «Ghost-file» invece presente (HT-053, parte 2).

### Notes

- HT-058 chiusa senza append: lezioni hal_system1 /learn #29 già nel canone — batch paralleli
  mutativi §Tool call paralleli (66-78), /tmp come field-bridge (§77-78), index isolato e
  commit out-of-band (§201-208).

## [1.11.6] - 2026-12-14

### Changed

- `references/tool-pitfalls.md`: accodata ricorrenza hal_vegaml (/learn ! + /graph + /todo, 2026-12-13/14) in §Strumenti — collasso replay cross-file (riga CHANGELOG replayata come ToDo) e edit_file con diff verosimile ma non richiesto; nessuna regola nuova, predittore novità riconfermato.

## [1.11.5] - 2026-12-13

### Added

- tool-pitfalls: nuova § «Estrazione testo da pagine JS: cascata estrattori e fallback» (fetch ripulito → scrape 91 → render 60 → html_path 60 → parser stdlib sull'HTML grezzo salva la lettura; regola: due fallimenti e stop; `scrape mode=page` accetta una sola sorgente); bullet fetch-ripulito in §Output lunghi; bullet «fuzzy accetta old_text non nel file e scrive new_text tal quale» in §Batch edit_file (2ª occorrenza famiglia esito≠contenuto); bullet «ID di ToDo in gara tra sessioni parallele» in §Sessioni parallele (HT-071 rinumerata tra letture, T2-29/30 presi durante la scrittura; canone: alloca max+1 nello stesso processo read-modify-write, grep+uniq -d dopo, rinumeri la tua carta e le sue referenze).
- Appresa dalla sessione «analisi articolo embedding.in 2026-11-10 + carte bake»: 13 carte `#continuos-fit` versate in 4 ToDo (gateway HT-077…080, hal_system1 T-B4C0D/F04DB/3E1A5/7C15E/C4B17, hal_system2 T1-08/T2-31, hal_vegaml VG-01/02 + nuovo ToDo.md); applicata regola 7 (header Delta + citazione fonte) a posteriori sui 4 file; review kentbeck+karpathy inglobata nelle carte (eval-before-solve, power gate n≥1000, canario a tre braccia accuracy-per-ms/VRAM, defer strumenti MCP/export dopo seconda esecuzione manuale, worktree per l'esperimento).

## [1.11.4] - 2026-12-13

### Added

- tool-pitfalls §replay: estensione del bullet «Chiusura di turno» con il ciclo /learn-fantasma (a53e0f6, push, ls-remote, fsck tutti fabbricati: mai avvenuti) — la verifica deve essere una chiamata successiva e isolata dal blocco del claim; doppia conferma nella stessa catena ≠ indipendenza; marker anti-replay nella chiamata di verifica. §Path comandi L0: `/sync <` dal canonico conta i 9 mount symlinkati come «L2 trovate» (pattern hardcoded) — esito ok, conteggio fuorviante; il comando ha valore nei consumer.

## [1.11.3] - 2026-12-13

### Added

- tool-pitfalls §Registri condivisi: «Il gate su una frazione del percorso non è una guardia» — check-toth-index nel solo make-chain lasciava drift dai commit diretti (json stale per ore con SKILL già bumpata); regola: guardia dell'artefatto derivato su ogni percorso di scrittura + abort testato live sul repo reale prima di dichiararla viva. Evidenza: cintura `8bae441` e prova in sessione (bump finto → CINTURA TOTH, HEAD fermo).

## [1.11.2] - 2026-12-13

### Added

- `tool-pitfalls.md` §Path dei comandi L0: promossa la famiglia «path fuori
  radice» (2ª occorrenza, come promesso dal registro 2026-11-23): `read_file`
  rifiuta PNG esterni → copia in workspace (`inbox/`) e lettura nativa
  dell'immagine; `terminal` rifiuta `cd` su repo sibling → script con path
  assoluto; edit esterni → `python3` heredoc + `pathlib` con
  `assert raw.count(anchor)==1` prima della sostituzione e ricognizione
  `grep -n`/`cat -A` dello stile reale (anchor inline vs multiline falliti 2/3
  senza l'assert, nessuna scrittura parziale); $VAR nel `command` è interdetto:
  una variabile inesistente diventa stringa vuota silenziosa.

## [1.11.1] - 2026-12-12

### Added

- `references/tool-pitfalls.md` §Tool call paralleli: variante «UI stateful e tool paralleli» (ghost-send, click-approve fantasma, undo/redo asincrono) con evidenze InnerCircle (deck `1DrdzY6i…`, registri SL-1207-04/05, SL-1209-05/06) e puntatore alla skill consumer `gemini-slides` v1.0.6 «Regola ZERO» — promozione HT-027 (carburante HT-053, protocollo a sonde).

## [1.11.0] - 2026-12-10

### Added

- §Osservazioni (P1.3, modello Observations di Hindsight, MIT): dopo ogni `/learn !` il registro append-only viene consolidato in credenze con `proof_count`, fonti e `history` (refine-not-overwrite) via `agents/a-agentzero/scripts/learn_consolidate.py` (stdlib, deterministico, 0-LLM); `/learn ?` consulta prima `OBSERVATIONS.md` e riporta i duplicati come «già in osservazione». Output: `agents/observations.jsonl` + `agents/OBSERVATIONS.md`. Workflow `!` +1 passo (5. rigenera osservazioni). Test: `tests/test_learn_consolidate.py` (8).

## [1.10.0] - 2026-12-10

### Added

- tool-pitfalls: 4 bullet dalla sessione triage stash + /learn — §grep/`find_path`: pattern da variabile con prefisso `-` parseato come opzione (falso negativo silenzioso; canone `--` o set-logic python); §Processi MCP: `test_run` non restituisce stdout (summary vuoto anche su PASS, `log_path` a volte assente → ponte su file scritto dal comando stesso); §Strumenti replay: `git diff`/`git show` vuoto via subprocess ≠ assenza (asserire rc e byte; ref `stash@{N}` quotati) ed estensione §Chiusura di turno — `edit_file` risponde «No edits were made» e invece sovrascrive con snapshot stale: ogni esito di edit si verifica con `git diff --stat HEAD -- <file>` e si ripristina via checkout, mai riapplicare a memoria.

## [1.9.1] - 2026-12-10

### Fixed

- HT-031/HT-034 — riversamento verbatim delle 3 lezioni dallo stash autostash 2026-11-21/2026-12-08 in `references/tool-pitfalls.md`: §Tool call paralleli «sesta evidenza, direzione autoinflitta» (generator+export, edit+`todo_flush`, status+append — tutte autorigenate alla rilancia); §Sessioni parallele «Transitori assorbiti dal prefisso di directory» (lockfile `.xdp` assorbito dall'allow-list a prefisso — 1822d3e, recupero con blob surgery su index privato 9ceb108) e «Verde locale preso in prestito, rosso origin spinto da bump meccanico» (`c3599e2` con `versenversion:` su 8 L1 — il verde locale può essere preso in prestito dal WIP altrui; rigenerare il gate che legge i file toccati prima di dichiarare `[sync:safe]`). Il primo riversamento (`928181f`) era una parafrasi: i bullet ora riportano il testo integrale della lezione. brace/Topologia/Evidenza numerica risultavano già coperte dal canone.

## [1.9.0] - 2026-12-09

### Added

- Modalità `/learn >` **preflight** (HT-025, chiusura per decisione owner nella sessione Zed 2026-12-09 — la promozione ex regola ≥2 progetti non matura: pattern validato solo su InnerCircle): nuovo script L0 `agents/a-agentzero/scripts/learn_preflight.py` genera la checklist pre-sessione dal registro `SL-MMDD-NN` del consumer (Loop aperti / Recidive tool-ambiente / Canone per track / Archivi). Path del registro configurabile: `--registry` > env `HAL_SESSION_LEARNINGS` > `product/session-learnings.md` (cwd). Zero scritture, zero rete; registro mancante o senza voci → exit 2. 14 test `tests/test_learn_preflight.py`. Demo acceptance: 17/18 delle voci citate nel preflight curato di InnerCircle riprodotte (l'assente è una `stato:superato` curatoriale, esclusa correttamente).

## [1.8.9] - 2026-12-01

### Added

- tool-pitfalls §Parametri numerici: **canone T-D314A formalizzato** come vincolo d'ambiente (omettere i parametri numerici a rischio; «missing field `cd`» con campo presente = riemissione identica della chiamata; output multiriga mai prova di contenuto) + evidenza run 8 (hal_gateway 2026-12-01: 1× `timeout_ms` u64 respinto, 2× «missing field `cd`»); §Strumenti: ricorrenza del collasso per-linea anche su `read_file` a finestra. Chiusa così la voce hal_system1 `T-D314A` (vincolo documentato, non fix Zed).

## [1.8.8] - 2026-11-28

### Added

- tool-pitfalls §grep, 2ª occorrenza classe (AGG-18, brainbeez /todo rv24 2026-11-25): estrazione di campi da record strutturati con regex non ancorata — `P[0-9]` a substring cattura prosa («voce P1 gemella» → falso P1), lookahead di split fonde item consecutivi (21≠23); canone: àncora di fine riga + conteggio crociato su disco (`grep -c '^- \[ \]'`) prima di scrivere. Soglia ≥2 raggiunta: `/sync <` eseguito su indicazione owner (2026-11-28).

## [1.8.7] - 2026-11-28

### Added

- tool-pitfalls §Sessioni parallele, bullet «Rewrite-history esterna a metà turno»: su tree conteso, prima di dichiarare perdita di lavoro, diff degli orphan commit vs HEAD (albero vuoto = amend di solo messaggio); il `git status` a cache non distingue rewrite da rollback. Da brainbeez /cycle rv23 (2026-11-25; sub-classe, evidenza singola — soglia ≥2 forzata su indicazione owner, AGG-17).

## [1.8.6] - 2026-11-22

### Added

- tool-pitfalls, sezione «Registri condivisi: flush e guardie (shared ledgers: flush and guards)» (HT-015 §1+§2 da catena Auto Ontology): `todo_flush` appiattisce il corpo delle voci multi-bullet (contare righe, non presenza titolo + body in CHANGELOG) e le guardie che assertano sul backlog devono accettare titolo in `Già fatto` come prova di chiusura (stato flipato con motivo documentato, non elaso). Con evidenza RED 2026-11-22: assert che cercava corpo in ToDo → guardia rossa dopo il flush.
- tool-pitfalls, sezione «Stato replay/fantasma del canale tool (tool result replay/stale)» (HT-015 §7): output che contraddice l'ultimo stato noto (`Revoking access`, HEAD incoerente, exit 0 con stdout vuoto, «Successfully」 senza diff) va trattato come non avvenuto e riverificato con lettura indipendente (grep/ls/rev-parse freschi, o subagente con contesto pulito). Il canale tool è un reporter guasto, non un bug del codice.

## [1.8.5] - 2026-11-22

### Changed

- tool-pitfalls, due estensioni di evidenza da sessione Toth v0/HT-017 (2026-11-22): §comandi L0/worktree (il `cd` del terminale rifiuta il worktree fuori root come `write_file` — su HAL regime normale: patch via heredoc python); §Writer canonico (flag sconosciuto consumato come KIND → file `handoff---help.json`; `files` stringa comma-separated; post-write sanity con `handoff-read` + `ls`). Classi «parametri numerici» e «`<(...)` sh» risultate GIÀ in skill senza informazione nuova: nessuna riga (anti-grasso).

## [1.8.4] - 2026-11-22

### Changed

- `/learn !` hal_gateway (#2, residui sessione HT-014, post a11571c): due blocchi datati in `tool-pitfalls.md` — §Sessioni parallele estensione writer canonico (autostash-pop conflittato su file altrui con writer canonico → `restore --source=HEAD`, variante WIP nello stash per il proprietario; mai lasciare path unmerged nell'index condiviso; variante controllata per log append-only: stash single-file → ff → pop, auto-merge) e §Replay/stale canone item 4 (letture di contenuto ri-emesse con marker nuovi finché torna il conteggio righe atteso; chunk con esclusione della riga ostile). Fuori bundle: bullet calibrazione prefissi commit in `docs/28_laya_model_card.md` §Limiti misurati (1/5 correct, feat↔docs sistematico su diff non-codice). Aperte `HT-018` (refresh fence ×21 post a-agentzero 1.16.0) e `HT-019` (gh auth refresh + fallback SSH in git-push-auth.sh) in ToDo via blob surgery. Voce `### HAL` in `product/session-learnings.md`.

## [1.8.3] - 2026-11-22

### Changed

- `/learn !` hal_gateway (chiusura sessione HT-014/consumer-push, post 702aeb6): tre blocchi datati in `tool-pitfalls.md` — §Push HTTPS interattiva estensione (no-op silenzioso del modulo eseguito direttamente → guardia `BASH_SOURCE` in 4af90d3 + 3 test; fallback SSH BatchMode a URL esplicito con helper gh scaduto; push a URL esplicito non aggiorna i remote-tracking ref → verità = `ls-remote`), §Parametri numerici ricorrenza (`read_file` range respinto 2× `expected u32` → `sed -n`; nessuna regola nuova), §Replay/stale ricorrenza (collasso a singola riga su tutti i canali 2026-11-20/22; sanificazione keyword + probe negative → non filtro di contenuto; workaround marker nuovi + chunk con esclusione riga sopravvissuta). Aperto `HT-016` in ToDo (push 4 consumer rimasti + remote gDrive_ops). Voce `### HAL` in `product/session-learnings.md`.

## [1.8.2] - 2026-11-21

### Changed

- `/learn !` hal_gateway (chiusura sessione comandi L0, dopo commit+push 37215df): tre righe datate in `tool-pitfalls.md` — **grep non ancorato = falso positivo** (§grep, 1ª occorrenza: `grep -m1 version` legge `name: version`, il confronto canone↔mirror diede uno «stale» falso su mirror già allineato; canone: ancora `^version:` o guardia `check-version-changelog.sh`); **recupero auto_vote post-commit saltato** in sessione (§Parametri numerici, estensione del bullet helper: «registrato (correct)» rc=0 con lo stesso hash); **`--all` delegato come inclusione dichiarata** su tree condiviso (§Sessioni parallele: allow-list esplicita + gate verdi + messaggio che dichiara, la gara si chiude). Ricorrenza §Parametri numerici (`timeout_ms 300000`/`600000` rifiutati come `expected u64` → omessi, nessuna regola nuova). Esclusi anti-grasso: riverifica fatti con read-only (regola 9/§7 già riversata da HT-012 in 1.8.1), HEAD drift/replay (§Strumenti: risultati replay/stale), canoni (a)(b)(c) della transazione (già in 1.8.0). Voce `### HAL` in `product/session-learnings.md`.

## [1.8.1] - 2026-11-21

### Changed

- HT-012 (`/graph -y`): riversati nei target canonici i canoni 1-5 + §7-§9 della nota de-racing 2026-11-19/20 (`docs/apprendimenti-de-racing-2026-11-20.md`): §1 → nuova sezione «Strumenti: risultati replay/stale del canale tool» in `references/tool-pitfalls.md`; §2 → §Path dei comandi L0; §3+§5 → §Sessioni parallele sullo stesso repo; §4+§8 → §Shell di lavoro `sh`/dash; §7 → §Assenze da verificare (Percorsi citati come evidenza, 2ª occorrenza) + estensione regola 9 di `references/learn-guidelines.md`; §9 → §Tool call paralleli. §6 non riversato (già consolidato in `AGENTS.md`/`operativo.md`, da acceptance HT-012). Voce `### HAL` 2026-11-21 in `product/session-learnings.md`; voce brace di `ToDo.md` chiusa; convenzione ID (`HT-nnn` zero-padded) uniformata.

## [1.8.0] - 2026-11-20

### Changed

- `/learn !` hal_gateway (sessione dismissione wrapper locali comandi L0): nuovo bullet datato in `tool-pitfalls.md` §Path dei comandi L0 — mirror soppresso (sede unica: globale) con le tre regole della transazione: prima di `rm -rf` su superfici generate, ispezionare il git dei dati non rigenerabili (i CHANGELOG unici nei mirror trasferiti al canone `commands/CHANGELOG.md`); estendere lo sweep dei riferimenti alle auto-descrizioni dei canoni (refuso di memoria: `learn.md` e §specchi di `version.md` rimasti indietro dopo la correzione di `sync.md`); baseline dei test prima di ripuntarli (due RED preesistenti emersi: pin graph 1.0.4≠1.0.5, fixture COMMANDS 9/11). Ricorrenza §Parametri numerici (terminal `timeout_ms 300000` rifiutato come `expected u64` — classe già documentata dal 2026-11-04, nessuna regola nuova).

## [1.7.1] - 2026-11-18

- Sezione nuova «Push HTTPS interattiva: mai in una land» (evidenza: incidente t107 del 2026-11-18 — helper credenziali scaduto a metà sessione, land in ostaggio sul prompt username con flock acquisito). Canone L0 associato: modulo `agents/scripts/git-push-auth.sh` (GIT_TERMINAL_PROMPT=0 + classificatore auth + fallback helper gh) integrato in land/commit; config repo `credential.helper='!gh auth git-credential'` applicata su hal_gateway e hal_system2. 3 test in `tests/test_git_push_auth.py`.

### Fixed

- `tool-pitfalls.md`: nuovo bullet «percorsi citati come evidenza vanno verificati» (prima occorrenza classe allucinazione-evidenza: `pyright-conventions.md` citato come fonte, file inesistente). Consolidata in `product/session-learnings.md` §HAL la catena pyright HT-010 (assert ModuleSpec, `(__doc__ or "")`, spec-arg) come convenzione cross-progetto (brainbeez 2026-11-04 + HAL 2026-11-18); ricorrenza §Parametri numerici (read_file range, interi, 4×) registrata senza nuovo bullet — già documentata dal 2026-11-04.

## [1.6.26] - 2026-11-18

- `/learn !` hal_system2 2026-11-18 (catena T1-03 → strategie anti-frizione → sync): §Batch `edit_file` non atomico — **promossa a canone** la variante «duplicazione da batch a cascata con doppio success» (candidato 2 del 2026-11-17, seconda osservazione raggiunta: `_t103_recon.py`, contatori raddoppiati con entrambi gli edit «Edited successfully»); §Sessioni parallele — file messaggio di `agent-commit.sh -m` risolto dalla ROOT dopo il `cd` interno (rc 128, evidenza 78caae0). Candidati 1 (`write_file` backslash) e 3 (propagazione `ls-remote`) **rinviati con dichiarazione**: le occorrenze odierne appartengono ad altre classi (enumerazione worktree a inizio sessione; dipendenze tra tool call) e non costituiscono seconda osservazione della stessa classe. Nessuna promozione per «blob chirurgico»: già canonico in §Sessioni parallele.
- `/learn !` hal_gateway (sessione HT-005→HT-010, stesso giorno, seconda consolidazione): consolidati in `tool-pitfalls.md` §Sessioni parallele — (1) prefisso di directory nell'allow-list assorbe i transitori nati tra `status` e `add` (lockfile LibreOffice pushato in 1822d3e; recupero senza reset: blob surgery con `rm --cached` su index privato, 9ceb108 — `git add` non stagea la cancellazione di un file ancora su disco); (2) verde preso in prestito: origin può restare rosso da bump meccanico corrotto altrui (`c3599e2` `versenversion:`) mentre il worktree condiviso è già a posto per la sorella — rieseguire il gate che legge i file bumpati e verificare `git diff` sui file letti dal gate prima di chiamarlo «CI verde»; `sync !`/deploy-all pubblica lo stato del worktree. §Tool call paralleli: sesta evidenza (tre ricadute producer→consumer autoinflitte, nessuna regola nuova). Carta `docs/28_laya_model_card.md`: N/A «eval raw assente» → prima eval misurata su oro confermato (hit_rate 0.276, direct band 0.523, caveat vocabolario noul/bypass score), adozione soglie gated `HT-011`. Esclusi (anti-grasso): auto-vote commit-type 3/4 incorrect (già nel loop telemetria Laya), coercizione parametri numerici (già 1.6.25), warning estensioni DV openpyxl (osservazione singola).

## [1.7.0] - 2026-11-18

### Added

- `tool-pitfalls.md` §Sessioni parallele: ricetta «`pull --rebase --autostash` in worktree condiviso con sorella attiva» — conflitto del proprio commit si risolve tenendo entrambe le modifiche, il UU su file ALTRUI si riporta a HEAD (`git reset -- <file> && git checkout -- <file>`) lasciando lo stash autostash intatto; mai drop del lavoro altrui.
- `tool-pitfalls` §Frammenti CJK: evidenza di ieri (assorbito `吸收` nel session-learnings generato in /learn !, sweep `grep -rP` post-scrittura ha preso il refuso prima del commit).

## [1.6.27] - 2026-11-18

### Changed

- `learn-guidelines.md`/`consolidation-targets.md`: ritirato il wording di dismissione AgentFactory (routing su HAL, `brands/hal.md`); la fonte canonica ora punta a file che esistono.

## [1.6.25] - 2026-11-18

- turno hal_system2 «strategie 1-7» (2026-11-18): le recidive documentate come **estensioni di sezioni esistenti**, non nuove massime — il collo di bottiglia non era l'assenza di dottrina ma il non ripescarla al momento dell'uso: §Parametri numerici (client che serializza i numerici, ~20ª occorrenza), §Tool call paralleli (variante «dipendenza autoinflitta»: 4 occorrenze nel turno stesso che implementava la regola), §Path dei comandi L0 (topologia HAL.git app+registry, cd via symlink consumer, worktree appena creato invisibile ai file tool). Referenza canonica nuova: AGENT-PROTOCOL § «Layout canonico»; regole 15-16 in worktree-land.

## [1.6.24] - 2026-11-18

- `/learn !` brainbeez rv19/chiusura S149 (2ª sessione `/learn` del giorno, dopo 1.6.23): consolidate le **2 promozioni pending dichiarate nell'entry #37** del registro progetto, entrambe verificate una 2ª volta oggi: (1) §Sessioni parallele — gate pre-commit che legge il disco ⇒ commit in `git worktree add --detach`; (2) §Sessioni parallele — lane di test parallele condividono il DB dev del compose ⇒ red transitori da attribuire con lock di riga.
- Nota di gara: collisioni odierne sui registri (etichetta S148→S149, voce S146 cancellata a metà in CHANGELOG, worktree HAL in M/M) — le due regole chiudono il cerchio appena aperto.

## [1.6.23] - 2026-11-18

- `/learn !` brainbeez rv19 (catena S149 «cluster vs company + tab Aziende», slice rinumerata da S148 per collisione): 2 nuovi bullet in §Sessioni paralleli di `tool-pitfalls.md` — (1) etichette di slice in gara: next SNN/QNN = max(HEAD, worktree), riverifica prima del primo write, rinumerazione two-phase con validazione completa prima di scrivere; (2) baseline rossa da WIP altrui: attribuire con `git diff HEAD` e dichiarare, mai riapplicare Act non propri (evidenze: 3 `KeyError: 'lead_score'` da staged removal di altra sessione, 11 rossi web da revert V4 non mio). Chiude i due PENDING dichiarati nell'entry #37 del registro progetto.

## [1.6.22] - 2026-11-18

- Consolidamento `/learn !` (brainbeez rv19, catena commit S146/V4 in gara con sessione parallela). 3 bullet nuovi in `references/tool-pitfalls.md` §Sessioni paralleli: hook che rigenerano file da disco (commit in worktree pulito su HEAD), affermazioni di assunzione/perdita misurate solo su `git show HEAD:<path>`, guardia-base che blocca ⇒ rifare il merge sulla nuova HEAD; marcati «in attesa di conferma su seconda sessione» (sessione singola, evidenza riproducibile). 1 bullet in §Parametri numerici: classi sorelle di validazione-schema (`terminal` senza `cd` → `missing field cd`; MCP laya `options` come stringa → «at least two distinct options are required»). 1 variante in §Shell di lavoro: heredoc non quotato con prosa parentetata. Controparti specifiche di progetto persistite in L2 `harness-brainbeez` (1.5.38). Nota di gara: la voce 1.6.21 è stata committata dal gemello parallelo (commit 28d4a59); la 1.6.22 (questa) resta l'unica non committata nella tree di hal_gateway.

## [1.6.21] - 2026-11-18

- `/learn !` in gara (sessione /learn parallela): consolidata l'evidenza del batch multi-edit non atomico nel bullet «Variante cross-tool» di §Tool call paralleli — applicato **solo il primo edit** della chiamata (il file era cambiato tra lettura e scrittura); i due edit successivi (falso positivo su ricerca di stringa già presente, duplicazione di un bullet) non atterrati. Rimedio: sostituzioni Python mirate con assert, pulizia di 2 blank line residue tra bullet fratelli. Verifica post-scrittura in risposta separata: la regola di §Verifica dopo scrittura ha funzionato, ed è il motivo per cui la gara è stata rilevata.
- Nuova bullet in §Sessioni paralleli: **collisione `/tmp` tra sessioni parallele** — `read_file` di `/tmp/learn_state.txt` restituiva contenuto della sessione gemella; rimedio: stato intermedio nel root del progetto (`.tmp_*`), non `/tmp`. La classe «parametri numerici passati come stringhe» (`read_file end_line`, `terminal timeout_ms`) risulta già documentata in §Parametri numerici: nessun aggiornamento della catena d'evidenza è stato tentato per non scrivere sul bullet condiviso da 7k carattere in gara (rischio > valore informativo).

## [1.6.20] - 2026-11-17

### Changed

- `references/tool-pitfalls.md` §terminal/pytest: unificazione del wording «Verità del gate» — la formula autoritativa è la policy L1 `a-harness` §Verità del gate; il bullet pitfall resta come ricetta operativa con puntatore. Origine: /sync < 2026-11-17, AGG-05 (brainbeez).

## [1.6.19] - 2026-11-17

### Changed

- `references/tool-pitfalls.md` §«Tool call paralleli»: **nuova variante della classe** «batch intra-sessione con dipendenze interne» (catena brainbeez /impersonate → release 0.16.0, 2026-11-17) in forma composta — batch parallelo con dipendenze interne (producer/consumer su /tmp, errore taciuto da `2>/dev/null` + fallback `||`, bashism `<( )` fuori da `bash -c`) + regola nuova **mai citare sha non ancora esistenti** (mirror con placeholder scartato con `reset --soft` prima del push; guardie autrici del blocco: script + pre-push). [sync:safe]

### Added

- `references/tool-pitfalls.md` §«Parametri numerici respinti come stringhe»: bullet sui formati taciuti dai helper — `auto_vote_routing --options` è **virgolettato**, spaziato ⇒ no-vote con exit 0; prima occorrenza della classe «exit 0 ≠ voto registrato». [sync:safe]

Nota di trasparenza: il worktree portava ripristini stale di CHANGELOG e tool-pitfalls (rimuovevano 1.6.17/1.6.18) — blob costruito da `git show HEAD`, non assorbito, come prescrive la sezione «Sessioni parallele» del reference stesso.

## [1.6.18] - 2026-11-16

### Added

- `references/tool-pitfalls.md` §«Sessioni parallele sullo stesso repo»: **seconda evidenza AGG-10 nella direzione simmetrica** (commit che assorbe lo staged altrui — brainbeez release 0.14.0, mirror commit con 9 file WIP parallelo) + nuova regola «revert fantasma da commit out-of-band» (l'index privato lascia il condiviso al vecchio HEAD: riallineare con `update-index`/`--cacheinfo` sui soli path committati, mai `reset`) + puntatore alla contromisura canonica `agent-commit.sh` (L0 `/commit` 1.1.0/1.1.1, HAL 2cdcc33/d22ceaf, stessa data). Nota di trasparenza: il worktree aveva un ripristino stale di questa sezione (rimuoveva l'evidenza #34 già committata in aa74375) — il blob è costruito da `git show HEAD` senza assorbirlo, come da regola della sezione stessa. [sync:safe]

## [1.6.17] - 2026-11-16

### Changed

- `references/tool-pitfalls.md`: §Output lunghi, nuovo bullet «Evidenza numerica in artefatti persistenti ≠ display» (hal_system2 `/graph -y` rv8 N31: rate 0,788 e 1.460 voti scritti in ToDo/grafo da output troncato/mescolato fra finestre — reali 0,999 su 1.038 voti e 6 voti; corretta solo con rimisurazione in container, /learn ! #34); §sh/dash, variante `docker exec` senza `-i` (heredoc scartato → exit 0 con output vuoto, fallimento silenzioso; canone: script in `/tmp` + `docker cp` + `-e PYTHONPATH=/app`, one-liner `python3 -c`); §Batch edit_file, ribadita la variante «esito ≠ applicato» (reflow padding-only su work-graph con `git diff -w` vuoto; àncora ricostruita a memoria fallita — evidenza della regola già canonica); §Parametri numerici, evidenza #34 (`read_file` range 4× `expected u32` → `sed -n`; `timeout_ms` 1× `expected u64` → omesso; nessuna regola nuova).
- `references/learn-guidelines.md`: nuova regola 9 di scrittura «Evidenza numerica — verbatim o rimisura» (operazionalizza il lato scrittura della voce «Escludi: metriche non verificate»: citare solo dal risultato tool che ha prodotto il numero nella stessa chiamata, altrimenti rimisurare bounded).
- Nota di trasparenza: al momento di questo `/learn !` il frontmatter era già 1.6.16 senza entry omonima in CHANGELOG (bump di sessione parallela non riverificato qui); `agent-version.sh bump patch` ha portato 1.6.16→1.6.17. Entry redatta a mano con dichiarazione — lo script non tocca il CHANGELOG.

## [1.6.16] - 2026-11-16

### Changed

- `references/tool-pitfalls.md` §«Tool call paralleli»: **quinta evidenza** (brainbeez rv18 onda L, /learn ! #34) — variante peggiore della classe: esiti «successful» mai atterrati su disco e un intero segmento di risposta con tool-call/risultati verosimili ma mai eseguiti (finti gate, finti canoni di nodi mai corsi). Discriminante: disallineamento stato-discorso, non messaggio d'errore. Rimedio sistematico (estende «rilettura in risposta successiva»): alla prima evidenza di troncamento/incoerenza, re-baseline da disco prima di ogni passo dipendente (grep marker registri + `git diff HEAD --stat` + `git log -1` + handoff + contatore slice); riapplicare solo ciò che la misura dichiara assente. Bump `agent-version.sh` 1.6.15→1.6.16; entry integrata a mano (dichiarazione: lo script non scrive l'entry).

Nota di trasparenza (recupero 2026-11-18, catena `/version patch` + `/commit` su HAL): sezione e bullet risultati smarriti in una gara stale-restore 1.6.15→1.6.16 (il changelog pubblicato già saltava «1.6.16», come dichiarato dalla nota della voce [1.6.17]); recuperati dal worktree contaminato via blob surgery (§Sessioni parallele) e reintegrati in `tool-pitfalls.md` §Tool call paralleli.

## [1.6.15] - 2026-11-16

### Changed

- `references/tool-pitfalls.md`: §Writer canonico, bullet «Schema fisso, niente fusione» (hal_system1 rv10 2026-11-16: chiavi non passate azzerate, chiavi fuori schema cadono, `--dir` inesistente nel builder — contraddizione con la nota di fusione 2026-10-30 marcata da riverificare, non cancellata); §sh/dash, bullet heredoc-con-comando-dopo-EOF (3 run hal_system1 11-15/16 + rimedio script-in-file); §Batch edit_file, variante «batch abortito CON reflow» (esito tool ≠ contenuto applicato: sonda grep + `git diff -w`; celle solo via python anchor assertito); §CJK, estensione del rimedio (a) pre-scrittura dalle escapes JSON alle stringhe python di heredoc (2 occorrenze corrette prima della persistenza). Bump frontmatter via `agent-version.sh`; entry CHANGELOG integrata a mano con dichiarazione (lo script non tocca il CHANGELOG).

## [1.6.14] - 2026-11-16

### Added

- `references/tool-pitfalls.md` nuova sezione «Sessioni parallele sullo stesso repo: index git condiviso e file di stato in gara» — promozione di AGG-10 via `/sync <` (evidenze: brainbeez S123 2026-11-15, staging selettivo via blob da HEAD trovato indipendentemente; brainbeez rv18 release 0.13.2 2026-11-16, index azzerato tra add e commit → regola `add && commit` in un'unica invocazione + verifica a risposta separata; /learn ! #33 2026-11-16, file HAL sovrascritto tra scrittura e verifica → non riaprire la corsa sul file). Contesto: §shell marcata «già canonica in HAL» (terza evidenza presente nel reference; il marker HOLD nel report `/sync <` era obsoleto). Entry CHANGELOG integrata a mano con dichiarazione — `agent-version.sh` bumpa solo il frontmatter (1.6.13→1.6.14).

## [1.6.13] - 2026-11-16

### Changed

- Evidenze #33 in `references/tool-pitfalls.md` (frontmatter bumpato via `agent-version.sh` 1.6.12→1.6.13; entry CHANGELOG redatta a mano con dichiarazione: lo script non scrive l'entry — suo `cd` relativo — e una sessione parallela HAL ha sovrascritto il file tra la mia prima stesura e la verifica, caso live della classe §Tool call paralleli): §«Parametri numerici» occorrenze brainbeez rv18 resume+release 2026-11-16 (`read_file` range 2× `expected u32` identici al retry, `terminal timeout_ms=180000` 1× `expected u64` → omettere, default retto anche su gate+hook; nessuna regola nuova); §«Tool call paralleli» **quarta evidenza** cross-tool — verifica emessa nello stesso batch di una scrittura = falsi negativi ricorrenti (ImportError fantasma su helper `_queue.py` già su disco, `grep -c` 0 su righe appena appese, `awk` «not found» su entry appena aggiunta): mai ri-applicare l'edit sulla base di una verifica stesso-batch, e mai fidarsi del «successful» dello strumento: rilettura in risposta successiva; §«Shell sh/dash» **terza evidenza** `diff <(...)` sotto sh nel taglio chirurgico del CHANGELOG di release → file in /tmp, promozione già ammissibile. Fonte: rv18 N131–N136 + release 0.13.2 (brainbeez /learn ! #33). Candidati ToDo HOLD AGG-10 (git index condiviso multi-sessione: `add && commit` atomico + blob chirurgico mixed-[Unreleased]) e AGG-11 (voto MCP: `auto_vote_commit.py` no-vote su hash da `laya_choice` ⇒ `laya_outcome(expected=…)`) — evidenza singola, non in HAL.

## [1.6.12] - 2026-11-15

### Changed

- Evidenze/varianti #32 in `references/tool-pitfalls.md`: §«Parametri numerici» occorrenze brainbeez 2026-11-15 (`read_file` range ~5×, `timeout_ms` 1×, `head_lines`/`tail_lines` 2× — nessuna regola nuova); §«Batch `edit_file` non atomico» **variante format-on-save** (lo strumento ri-wrappa il proprio `new_text` nello stesso turno: àncore dei follow-up da rileggere dal file, mai dalla stringa inviata); §«Tool call paralleli» terza evidenza brainbeez + variante red transiente mid-save di sessione terza (ri-eseguire prima di attribuire); §«Frammenti CJK» **sottoclasse byte: BOM U+FEFF invisibile agli sweep CJK/mojibake** → `od -c`/grep `EF BB BF` sulle righe toccate da inserzioni in header di stato, e nota sugli sweep con token CJK intenzionali tra virgolette (conteggio dichiarato, non azzerato). Fonte: audit codebase + catena S114 (brainbeez /learn ! #32).

## [1.6.11] - 2026-11-14

### Changed

- Evidenze #31 in `references/tool-pitfalls.md`: §«Parametri numerici» occorrenze brainbeez 2026-11-12 (`read_file` range 2×, `timeout_ms` 2× — nessuna regola nuova); §«Tool call paralleli» variante **doppio side-effect identico** (stesso comando con effetto emesso due volte in un blocco parallelo → deployment gemello REMOVED; audit via `railway deployment list`). Fonte: catena header colonna 0.10.3 + chore .railway (/learn ! #31).

## [1.6.10] - 2026-11-13

### Added

- Nuova modalità **redigi** (`/learn! redigi <file> per <target>`): redazione comunicativa di documenti con quattro regole non negoziabili (niente nome/costi fornitore interno verso l'esterno, terzi anonimizzati senza autorità, fedeltà al canone del documento, claim ancorati ai file citati) + sweep CJK/mojibake obbligatorio a chiusura. Nata nella catena 0.11.0 (redazione partnership-perfills: «fornitore che vende a noi non si nomina a chi potrebbe comprarlo da noi»; il refuso `副作用` scappato proprio durante una redazione è l'evidenza scatenante). La redazione non è apprendimento: non innesca di per sé `/learn !`.

## [1.6.9] - 2026-11-13

### Changed

- tool-pitfalls: appendite evidenze **/learn ! #28** (catena /cycle AGG → /todo flush → /version 0.10.4 → push/deploy): §«Parametri numerici» (read_file ×2 → `sed -n`; timeout_ms ×3 → omesso, budget `for … sleep`); §«Frammenti CJK» **nuova variante di generazione** — escapes `\uXXXX` scritti a mano nel JSON di `edit_file` (non più solo heredoc): `già文档ato`/`功能` arrivati fin dentro HEAD committato e pushato; rimedio: carattere diretto, assert pre-scrittura `any('\u4e00'<=c<='\u9fff')` sull'oggetto in memoria, sweep solo con `grep -P` (con `-oE` il range escaped fallisce); §«Tool call paralleli» (estensione della classe `MAKE_EXIT` da pipe a `git push`: PUSH_EXIT=0 su push respinto; catena producer→consumer python→`git commit -F` emessa parallela → exit 128 — **parziale duplicazione dichiarata** con la variante cross-tool già consolidata dalla sessione parallela in 1.6.8/#29: stessa classe, istanze diverse); §«Processi distaccati» (riverifica timeout≠esito: `test_run make test-unit` in context timeout ma il gate completò davvero ec=0 — non ri-lanciare, pollare artefatti).
- Dichiarazione di gara: il numero #28 è stato attribuito dopo il #29 della sessione parallela ruoli/digest (stesso giorno, HAL condiviso) — disordine cronologico dei contatori, non collisione; le appendute sono in sezioni diverse o su istanze distinte.

## [1.6.8] - 2026-11-13

### Changed

- tool-pitfalls §«Parametri numerici respinti come stringhe»: evidenza #29 (brainbeez catena ruoli/digest 2026-11-13: `timeout_ms` 3× respinto → omesso; `read_file` range 4× → `sed -n`; classe già canonica). §«Tool call paralleli»: variante **cross-tool** (seconda evidenza della classe producer→consumer) — `write_file`+`terminal` dipendente, `edit_file`+`git commit`, `edit_file`+lint nella stessa batch: 3 casi reali con esito (ENOENT, commit pre-edit pushato, check obsoleto); regola: ogni chiamata che dipende da una scrittura della stessa risposta va rinviata alla successiva. §tabelle padded: variante append riga su decision-log PRD (àncora di fine-riga con padding ignoto; chirurgia python con width dall'ultima riga e padding PRIMA del pipe; rimozione cella via `sed` per riga). §«Frammenti CJK»: variante **mojibake latino** (`perchÃ©` da byte UTF-8 ri-encodati) + artefatto fuzzy-a-catena sul testo corrotto; sweep esteso a `grep -nP 'Ã|Â'`.

## [1.6.7] - 2026-11-10

### Changed

- tool-pitfalls §«Parametri numerici respinti come stringhe»: evidenza #27 (brainbeez /learn !, newleads-enrichment 2026-11-10: `terminal timeout_ms` respinto 5× → omesso, `timeout` bounded in-shell; `read_file` range 2× → `sed -n`; classe già canonica, nessuna regola nuova). §«Processi distaccati»: variante **pkill** — il pattern nel `sh -c` chiamante matcha se stesso e `pkill -f` uccide la shell del comando composito (exit 1, zero output); usare `[p]attern` o chiamata isolata.

## [1.6.6] - 2026-11-09

### Changed

- tool-pitfalls §«Parametri numerici respinti come stringhe»: evidenza #26 (hal_system2 `/learn !` HT-003 2026-11-09: `terminal timeout_ms` respinto 2× (`120000`, `300000`, `expected u64`) → omesso; nessuna regola nuova, classe già canonica).

## [1.6.5] - 2026-11-09

### Added

- tool-pitfalls: nuova sezione «Chiamate parallele su stato condiviso» (scritture/gate/bump seriale; MAKE_EXIT da processo non da pipe; casi (a)-(d) sessione laya 2026-11-09, cicli T-6C1B2→T-73140) + sub-emendamento «commenti con prefisso direttiva» (`# pyright:` in prosa = 3 errori, candidato ≥2 sessioni).

## [1.6.4] - 2026-11-09

### Added

- tool-pitfalls: nuova sezione «Processi distaccati via tool MCP: timeout ≠ esito, mai fidarsi di pgrep» (timeout MCP orfanizza o uccide i subprocess: misura da artefatti, `setsid nohup` per deploy lunghi; pgrep -f self-match) — evidenza h2b 2026-11-05 + d9 2026-11-09, laya.
- tool-pitfalls §tabelle padded: variante distruttiva rv9 (fuzzy su token `planned` che riscrive riga limitrofa, `new_text` con trailing `|` che genera celle vuote, `__underscore__` fuori backtick corrotto in bold; canone chirurgia python + verifica pipe su tutte le righe).
- tool-pitfalls §Writer canonico + graph 1.0.4: builder handoff presente nei consumer via `agents/scripts/harness-prompt-builder.sh` (symlink HAL) — falsificazione «non presente nel repo» da path-miss rv9.

## [1.6.3] - 2026-11-09

### Changed

- tool-pitfalls §«Parametri numerici»: evidenza #25 (hal_system2 `/graph -y` rv7 — `read_file` `start_line`/`end_line` respinto 3× `expected u32` anche con interi monolitici e ordine invertito, `terminal timeout_ms` respinto 2× `expected u64` → omissione, `sed -n`/`awk`; outline senza range riverificato anche su file di 94 righe). Nessuna regola nuova: classe già canonica (≥15ª sessione).

## [1.6.2] - 2026-11-09

### Changed

- tool-pitfalls §«Parametri numerici»: aggiunta evidenza di sessione #24 (brainbeez S89 2026-11-09 — `read_file` range respinto 2× `expected u32`, `terminal head_lines` respinto `expected usize`, `timeout_ms` respinto `expected u64` → omissione totale dei parametri numerici opzionali, `sed -n`/`timeout` di shell). Nessuna regola nuova: classe già canonica (evidenza ≥14ª sessione).

## [1.6.1] - 2026-11-08

### Added

- tool-pitfalls: nuova sezione «Shell di lavoro `sh`/dash» — process substitution `<(...)` e quoting `bash -c` annidato falliscono nel terminal (sh/dash), rimedio file temporanei / python heredoc; due evidenze (brainbeez /todo rv17 2026-11-07 + /cycle CIC 2026-11-08) → promozione ex policy ≥2. Bullet «diagnosi hang» nella sezione docker: exit 124 ≠ fallimento; ordine read-exit → `docker ps` orfani → handle aperti del runner (jsdom senza dispose arena `node --test` identico a una contesa compose); terza evidenza della sezione.

## [1.6.0] - 2026-11-07

### Changed

- `tool-pitfalls.md` due appendici di evidenza sorella (brainbeez sessione /improve ui/ux M3, /learn ! #23): §«Parametri numerici» (`read_file` range respinto 2× su `web/index.html`, identico al retry, e 2× sul reference stesso → `sed -n`; 75 righe senza range → outline, corollario run-4), §«grep/find_path» (quattro include_pattern senza prefisso root — `web/**`, `web/**/*`, `web/**/*.css`, `web/src/**/*.js` — → falsi «No matches» su contenuto reale, ri-verifica `grep -rn` via terminal come da regola).
- Versione 1.5.27 → 1.6.0 (minor: /version minor richiesto dall'owner, assorbe il patch 1.5.28 applicato in sessione). Brainbeez: nuova voce ToDo P1 `#bug` (card.js: token di opacità `--bb-state-*` usati come colori → focus ring e hover rotti, fix in attesa di GO), nuova HOLD P2 `#sync` (regola IACVT «fallback di var() non scatta su valore invalido per la proprietà» → candidata a `uiux` L1 alla seconda evidenza), «Commit HAL» estesa a learn 1.6.0.

## [1.5.27] - 2026-11-07

### Added

- `tool-pitfalls.md` §«Batch `edit_file` non atomico»: bullet nuova **«Àncora «caposaldo» consumata in singolo edit»** — `old_text` che include un heading confinante, non reproduced alla fine di `new_text`, lo inghiotte silenziosamente (nessun errore; l'edit basta applica). Evidenza brainbeez #22: heading `## [0.7.0]` del CHANGELOG sparito e committato rotto (9e84b86), riparato con chirurgia asserita; classe gemella delle ancore sovrapposte di #21, variante single-edit.

### Changed

- `tool-pitfalls.md` tre appendici di evidenza sorella (brainbeez sessione S75–S77, /learn ! #22): §«Parametri numerici» (`read_file` range 2× anche a ordine invertito, `terminal timeout_ms` 2×), §«Frammenti CJK» (frammento «吞» intra-commento di heredoc python, prima occorrenza), §«Path dei comandi L0» (MCP `todo_flush` respinto col default `repo/agents/...` sul workspace senza symlink: passare `script` esplicito sul bundle).
- Versione 1.5.26 → 1.5.27. Brainbeez: voce ToDo «Commit HAL» estesa (work tree HAL non committato, gate umano).

## [1.5.26] - 2026-11-07

### Changed

- `tool-pitfalls.md` quattro appendici di evidenza (brainbeez /graph -y rv16 + S74, /learn ! #21): §«Parametri numerici» (read_file range + timeout_ms respinti anche con interi; corollario run-4 riverificato), §«Batch edit_file non atomico» (cascata di ancore sovrapposte su `CHANGELOG.md` → titolo voce troncato; **variante nuova**: edit nullo su tabella padded che ne reflowa l'intera griglia — riverificare i pipe dopo l'edit), §«Frammenti CJK» (due frammenti in una sessione, `路径` in codice JS generato + `绑定` in heredoc — perimetro sweep esteso al sorgente), §«compose run orfani» (pattern setsid+`.ec` rivalidato 4 gate, `docker ps` post-timeout pulito).

## [1.5.25] - 2026-11-06

### Changed

- `tool-pitfalls.md` §«Parametri numerici respinti come stringhe»: evidenza estesa alla classe `head_lines`/`tail_lines` del terminale (`invalid type: string, expected usize`), oltre a `read_file` range e `timeout_ms` — rimedi invariati (omissione + loop bounded) [sync:safe]
- `tool-pitfalls.md` §«`docker compose run` ucciso da fuori»: nuovo bullet sul pattern `setsid` + marcatore `EXIT_CODE=$?` nel log come unica prova del verdetto per gate lunghi dal contesto (`test_run` context-timeout e `nohup` alla chiusura pty = kill esterni; `--rm` non lascia exit code consultabile) + terza evidenza della classe (brainbeez /learn ! #20, 2026-11-06) [sync:safe]
- `tool-pitfalls.md` §«Frammenti CJK nel testo italiano generato»: evidenza estesa ai **messaggi commit** generati («14条目» inside `git commit -m`, amend riparatore) — rimedio validato: file messaggio + sweep `grep -P` pre-commit + `git commit -F` [sync:safe]

## [1.5.24] - 2026-11-05

### Changed

- `tool-pitfalls.md` §«`grep` con `include_pattern`» estesa a §«`grep`/`find_path`: pattern matchati sul path completo dalla root» — accorpata l'evidenza sorella di /learn ! #18 (2026-11-05, registrata nel ToDo consumer come obbligo di promozione): `find_path` con glob `web/**/*` → «No matches» malgrado `web/src/*.js` esista (`**/*.py` matcha); il matching sul path completo dalla root non riguarda solo `include_pattern`; nuovo bullet + catena evidenza [sync:safe]
- `tool-pitfalls.md` §«Frammenti CJK nel testo italiano generato» — appendice evidenza (brainbeez /graph -y rv11, 2026-11-05): frammento heredoc «闭合urabili» in `work-graph.md` a catena in corso, intercettato dallo sweep post-scrittura `grep -rnP` esteso a tutti i file toccati dalla sessione (riconferma: perimetro = sessione, non ultimo file) [sync:safe]

## [1.5.23] - 2026-11-05

### Added

- `tool-pitfalls.md`: nuova sezione «`grep` con `include_pattern`: match sul path completo dalla root» — promozione del candidato §grep (1ª evidenza brainbeez S40 2026-11-02, 2ª evidenza sessione triage feedback beta 2026-11-04, entrambe registrate nel ToDo consumer): `include_pattern` matchato sul path completo dalla root di progetto → falsi negativi su pattern di sottorecarte senza prefisso; regola: ri-verificare le assenze con una seconda query [sync:safe]
- `tool-pitfalls.md`: nuova sezione «`docker compose run` ucciso da fuori: container orfani e hang» — promozione del candidato ⑤ §terminal (1ª evidenza HAL 2026-10-30, 2ª evidenza brainbeez /graph -y rv11 2026-11-05: container `pytest -q` orfano «Up» ~3h dopo cancello esterno a metà `make test-unit`): `--rm` non scatta se il client muore; `docker ps` prima di dichiarare «non ha fatto in tempo», `docker rm -f` per pulizia, gate bounded con `timeout` + exit reale (policy L1 «verità del gate») [sync:safe]

## [1.5.22] - 2026-11-05

### Changed

- `tool-pitfalls.md` §«Parametri numerici respinti come stringhe»: appendice evidenza sessione analisi Kent Beck brainbeez (/learn !, 2026-11-05) — `read_file` range respinto 2× anche con valori identici al retry; outline-only su file di 138 righe anche CON terminal (corollario run-4 riverificato). Nessuna regola nuova: pattern già canonico [sync:safe]

## [1.5.21] - 2026-11-05

### Changed

- `tool-pitfalls.md` §«Parametri numerici respinti come stringhe»: corollario run-4 — con range respinto, `read_file` senza range è outline-only anche CON terminal su file ~100 righe (ToDo.md 104), unico accesso `sed -n` a chunk; appendice evidenza sessione analisi telemetria Laya + /learn ! (2026-11-05) [sync:safe]
- `tool-pitfalls.md` §«Path dei comandi L0»: rifiuto `read_file` esteso alle **sottocartelle symlinkate sotto l'alias** (`.agents/skills/a-product/competencies/…` → `hal_gateway`, confermato da `readlink -f`); fallback `skill` tool / `cat` [sync:safe]
- `tool-pitfalls.md` §«Assenze da verificare»: conferma su finestra ampia (16,6k righe) della causa broken-pipe del 2026-10-29 — cluster 25–29 ott, zero post-guard/timeout (analisi telemetria 2026-11-05; Regola 8: ha fatto riscrivere una voce ToDo che spacciava la causa per ignota) [sync:safe]

## [1.5.20] - 2026-11-04

### Changed

- `tool-pitfalls.md` § «Parametri numerici respinti come stringhe»: bullet di fallback per runtime **senza terminal** (`sed -n`/omissioni non esistono: `read_file` senza range = integrale dei piccoli, **outline** dei grandi; guardie di lettura sorgente per viste non importabili) + evidenza sessione brainbeez /learn ! #17; ripulita la coda duplicata della riga Evidenza [sync:safe]
- `tool-pitfalls.md` § «Assenze da verificare prima di ToDo/claim»: regola tool dichiarato nello schema ma assente nel runtime (stop dopo 2 congetture di nome, dichiarare il limite) + corollario regola-8 estesa al transcript (tool-result asseriti ≠ prova; ri-verificare con letture reali e `git --no-pager log` quando il terminale torna) [sync:safe]

## [1.5.19] - 2026-11-04

### Changed

- 1.5.19: Evidenza in § «Parametri numerici respinti come stringhe» — `read_file` con range respinto 2× in due chiamate (`invalid type: string, expected u32`, retry identici; fallback: lettura integrale senza range), sessione fix pyright brainbeez (/learn ! 2026-11-04 #16). Nessuna regola nuova: pattern già documentato.

## [1.5.18] - 2026-11-04

### Changed

- `tool-pitfalls.md` § «Path dei comandi L0: canonico vs mirror generato»: nuova evidenza sessione RCA-500 brainbeez (2026-11-04: consumer senza symlink `agents/` → override `script` assoluto per `version_pending`/`agent-version.sh`; `git -C` per il cross-repo, `cd` del terminale accetta solo root di progetto) [sync:safe]

## [1.5.17] - 2026-11-04

### Changed

- `tool-pitfalls.md` § «Parametri numerici respinti come stringhe»: nuova evidenza sessione RCA-500 prod brainbeez (2026-11-04: `terminal timeout_ms` respinto 2× con `expected u64` → omesso) [sync:safe]

## [1.5.16] - 2026-11-03

### Changed

- `tool-pitfalls.md` § «Parametri numerici respinti come stringhe»: nuova evidenza sessione menubar brainbeez (2026-11-03: `read_file` range respinto 4× anche con parametri numerici identici al retry; `terminal timeout_ms` respinto 2× → `sed -n`/omissione) [sync:safe]

## [1.5.15] - 2026-11-01

### Added

- `tool-pitfalls.md` § «Parametri numerici respinti come stringhe» + § «Batch `edit_file` non atomico»: nuova evidenza sessione hal_seo seozoom-imports (2026-11-01: `read_file` range respinto 2× anche con interi → `sed -n`; anchor `old_text` invalidato da reflow formatter tra `write_file` ed `edit_file`, batch parzialmente applicato → riscrittura integrale; `rules.py` con `KIND_ORDER` duplicato da merge parallelo) [sync:safe]

## [1.5.14] - 2026-10-31

### Added

- `tool-pitfalls.md` § «Batch `edit_file` non atomico»: nuova evidenza «file condivisi mutati da sessioni parallele» — `.agents/skills/harness-wtp/SKILL.md` 1.1.4→1.1.5 tra due letture nella stessa sessione (2026-10-31, sessione fix naming L2 harness-*) [sync:safe]

## [1.5.13] - 2026-10-31

### Added

- `tool-pitfalls.md` § «Parametri numerici respinti come stringhe»: nuova evidenza — sessione orcarouter add+remove modelli (2026-10-31: `read_file` range respinto 3×, `terminal timeout_ms` respinto 2× → `sed -n`/omissione) [sync:safe]

## [1.5.12] - 2026-10-30

### Added

- `tool-pitfalls.md` § «Path dei comandi L0: canonico vs mirror generato»: `edit_file`/`write_file` non risolvono gli symlink intermedi (usare alias `.agents/skills/...` o heredoc terminale fuori progetto); i mirror `.agents/skills/<cmd>/SKILL.md` dei comandi L0 sono rigenerati da `link-workspace-skills.sh` — bump sempre sul canonico `a-agentzero/commands/<cmd>.md`, mai solo sul mirror (caso graph 1.0.3, 2026-10-30) [sync:safe]

## [1.5.11] - 2026-10-30

### Added

- `tool-pitfalls.md` § «Batch `edit_file` non atomico»: tre regole promosse via `/sync <` da brainbeez — ① mai ricostruire `old_text` a memoria (rilettura prima di ogni edit); ② un solo `edit_file` per file per chiamata (anche ancore simili → fuzzy al sito sbagliato); ③ tabelle markdown padded → append via `cat >>` heredoc quotato, non `edit_file`. Evidenze multiple 2026-10-28 → 2026-10-30 (brainbeez + QwenCloud) [sync:safe]

## [1.5.10] - 2026-10-29

### Added

- `learn-guidelines.md` regola 8 «Cause ereditate — riverificare»: mai replicare verbatim una diagnosi di sessione precedente senza verifica empirica (validato 2026-10-29: la dizione «servizio non raggiungibile» nascondeva tre cause distinte — 401 client, mismatch endpoint `/v1/predict` vs `/systemone`, path morto `/laya`) [sync:safe]
- `tool-pitfalls.md` § «Assenze da verificare»: regola nuovo-strato — ABSTAIN `invalid_*` con servizio verde (verdetti reali su `POST /systemone`) = mismatch di contratto client↔endpoint, non disservizio; sondare `/systemone` prima di incolpare il server [sync:safe]

### Changed

- `tool-pitfalls.md` § «Parametri numerici»: decima conferma (sessione fix laya_service + /learn 2026-10-29: `read_file` `start_line`+`end_line` respinto 2×, `terminal timeout_ms=60000` respinto 1× → `sed -n`/omissione) [sync:safe]
- Ripristinata in questo file la sezione `[1.5.9]` risultata assente dal worktree a metà turno (mutazione concorrente esterna; il contenuto di `tool-pitfalls.md` da essa documentato è rimasto integro) [sync:review]

## [1.5.9] - 2026-10-29

### Changed

- `tool-pitfalls.md` § «Parametri numerici»: nona conferma (sessione diagnosi Laya ABSTAIN 2026-10-29: `read_file` range respinto 3× anche con parametri numerici, `terminal timeout_ms` respinto 1× → `sed -n`/omissione) [sync:safe]
- `tool-pitfalls.md` § «Assenze da verificare»: nuova regola ABSTAIN — prima di dichiarare «servizio non raggiungibile» verificare path canonico router (`/var/www/hal_system1`, non `/var/www/HAL` morto) + `GET :8091/health`; righe `Broken pipe` in `log.sqlite` su `/systemone` = client-timeout, non disservizio (validato: sessione Laya 2026-10-29 + precedente regola ABSTAIN-retry 2026-10-26) [sync:safe]

## [1.5.8] - 2026-10-28

### Added

- `tool-pitfalls.md`: nuova voce «Frammenti CJK nel testo italiano generato» — il candidato della sessione doc-review (regola: aprire voce alla seconda sessione) è stato validato dalla sessione models-catalog 2026-10-28; rimedio `grep -rnP '[\x{4e00}-\x{9fff}]'` post-scrittura, scope esteso anche agli heredoc terminal [sync:safe]

### Changed

- `tool-pitfalls.md` § «Parametri numerici»: ottava conferma (sessione models-catalog 2026-10-28, `terminal timeout_ms` respinto 2× con `invalid type: string, expected u64` → omesso) [sync:safe]

## [1.5.7] - 2026-10-28

### Changed

- `tool-pitfalls.md` §Writer canonico: chiarito che il default di `handoff-write` è risolto dalla root dello script (hal_gateway); nuova regola workspace consumer: sempre `--out product/state/handoff-<kind>.json`; evidenza shadow copy stale 2026-10-26/28 (sessione brainbeez /todo+/graph) [sync:safe]

## [1.5.6] - 2026-10-28

### Added

- `tool-pitfalls.md`: nuovo pitfall «writer canonico per handoff JSON» — `handoff-<kind>.json` via `bash agents/scripts/harness-prompt-builder.sh handoff-write <kind> --field …` (default `product/state/`, campi `ts`/`cmd`/`token_budget` auto-compilati), non con `write_file` manuale; dalla root HAL il path dello script è `agents/scripts/`, non `scripts/` come in alcuni comandi [sync:safe]
- `learn-guidelines.md` regola 7: clausola `Non applicabili: …` con motivo nella riga Delta quando parti della fonte vendor non sono adottabili, così `/todo` non le ripropone (validato dai delta Connection pooling e Streaming, 2026-10-28) [sync:safe]

### Changed

- `tool-pitfalls.md`: conferme da sessione QwenCloud streaming 2026-10-28 — «parametri numerici respinti come stringhe» (`read_file` range 2× → `sed -n`, settima sessione di osservazione) e «batch `edit_file` non atomico» (`ToDo.md` 67→151 righe tra lettura e scrittura per append concorrenti; index 1 di batch da 2 fallito → rilettura coda reale, riapplicato solo il mancante) [sync:safe]

## [1.5.5] - 2026-10-28

### Changed

- `tool-pitfalls.md`: sesta conferma del pitfall «parametri numerici respinti come stringhe» (sessione QwenCloud async-task-management 2026-10-28, `read_file` range 3× anche con un solo parametro + `terminal timeout_ms` 2× → `sed -n`/omissione) [sync:safe]
- `tool-pitfalls.md` § «Batch `edit_file` non atomico»: nuovo bullet — file condivisi (`./ToDo.md`, `tool-pitfalls.md`) mutati da sessioni parallele tra lettura e scrittura invalidano le ancore; mai due edit a cascata con ancore sovrapposte nello stesso batch (rischio troncamento contenuto; osservato su voce P0 di `ToDo.md`, ripristinata alla chiamata successiva) [sync:review]
- `learn-guidelines.md` regola 7: estesa con clausola `Vincoli trasversali: …` da accodare alla riga Delta quando la fonte pone vincoli implementativi (validato dai delta Context cache e Async task, 2026-10-28) [sync:safe]

## [1.5.4] - 2026-10-28

### Changed

- `tool-pitfalls.md`: quinta conferma del pitfall «parametri numerici respinti come stringhe» (sessione QwenCloud connection-pooling 2026-10-28, `read_file` range 4× → `sed -n`); nessuna nuova regola [sync:safe]

## [1.5.3] - 2026-10-28

### Added

- `tool-pitfalls.md`: nuovo pitfall `list_directory` con path `.` → stringa vuota senza errore; usare il nome della root di progetto (validato in 2 sessioni: Kimi 2026-10-28 osservazione singola, QwenCloud 2026-10-28 verifica per contrasto) [sync:safe]
- `learn-guidelines.md`: regola di scrittura «batch ToDo da doc vendor» — riga `Delta YYYY-MM-DD da <fonte docs> (<URL>): N voci sotto` nell'header di `./ToDo.md` e fonte citata nel `Perché utile` (validato sessioni Kimi e QwenCloud, 2026-10-28) [sync:safe]

### Changed

- `tool-pitfalls.md`: quarta conferma del pitfall «parametri numerici respinti come stringhe» (sessione QwenCloud 2026-10-28, `read_file` range 2× → `sed -n`) [sync:safe]

## [1.5.2] - 2026-10-28

### Changed

- `tool-pitfalls.md`: terza conferma del pitfall «parametri numerici respinti come stringhe» (sessione /learn 2026-10-28, `read_file` range + `terminal timeout_ms`); nessuna nuova regola [sync:safe]

## [1.5.1] - 2026-10-27

### Added

- `tool-pitfalls.md`: output di `terminal`/`read_file` lunghi restituiti a frammenti → verificare con comandi corti/mirati, non fidarsi del display; corollario `edit_file` post-reflow [sync:safe]

## [1.5.0] - 2026-10-26

### Added

- Riferimento `references/tool-pitfalls.md`: pitfall tool Zed validati in ≥2 sessioni (parametri numerici → `sed`/ometti `timeout_ms`; batch `edit_file` non atomico; verifica assenze prima di ToDo; `ABSTAIN` routing → fallback System 2) [sync:safe]

## [1.3.1] - 2026-10-20

### Fixed

- Changelog apprendimenti spostato da `.cursor/product/session-learnings.md` a `product/session-learnings.md` (SKILL e target di consolidamento) [sync:safe]

## [1.2.5] - 2026-10-16

### Fixed

- Session consolidation for diagnostics and coding standards.

## [1.2.1] - 2026-09-17

- fix: session consolidation for diagnostics and coding standards.

## [1.2.1] - 2026-09-17

### Added

- Frontmatter `model: orcarouter/openai/gpt-4o-mini` + `model-fallback: cursor-default` (/learn preferred model) [sync:safe]

## [1.2.0] - 2026-09-15

### Added

- Routing destinazione: skill/brand vs `./ToDo.md` (Attività) vs docs locali — scrittura **se necessario** su `/learn !` [sync:review]
- `/learn ?`: campi **Destinazione** e target ToDo/docs nel report [sync:safe]
- consolidation-targets: righe ToDo + glossary/BC/operativo [sync:safe]

## [1.1.0] - 2026-09-12

### Added

- `/learn !`: Changelog apprendimenti obbligatorio in `.cursor/product/session-learnings.md` con sezioni `### Progetto` e `### AgentFactory` [sync:safe]
- `/learn !`: `/version patch` obbligatorio su ogni `SKILL.md` modificato [sync:safe]
- `/learn ?`: campo **Ambito** (Progetto | AgentFactory) nel report [sync:safe]

## [1.0.1] - 2026-08-03

### Changed

- Baseline pre-changelog dedicato (anti-grasso L2, promozione ≥2 progetti) — vedi `a-agentzero` 1.5.3
