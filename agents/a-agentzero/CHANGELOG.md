# Changelog — a-agentzero

## [1.24.3] - 2027-01-02

### Changed

- `scripts/agent-worktree.sh`: land portabile fuori dal canone (HT-106) — default branch rilevato (symref `origin/HEAD` → HEAD locale → `master`) al posto di `origin/master` hard-coded; guardie `agents/scripts/` e gate `make pre-commit` dichiarati saltati quando assenti; spinta dalla main checkout prima della cleanup. §«Land su repo esterni» di `references/worktree-land.md` aggiornata; regression test con origin a default `main`.

## [1.24.2] - 2027-01-02

### Added

- `references/worktree-land.md` §«Land su repo esterni (consumer, non-hal_gateway)»: il land di `agent-worktree.sh` è canone-only (default branch hard-coded su `origin/master`, guardie `agents/scripts/` obbligatorie, check «sporco» che conta i `__pycache__` ignorati); la ricetta manuale per i consumer è `merge-base --is-ancestor` sul default reale, suite del repo, push con refspec dalla main checkout, `ls-remote` == sha, cleanup solo dopo (evidenza: hal_system1 `b84ecdd`, hal_system2 `b51d545` con `branch -D` prematuro — ref ricostruito da object id, 2027-01-02).

## [1.24.1] - 2026-12-31

- command `/commit` (`commit.md` 1.4.3): passo 1 forzato sulla CLI Laya con path assoluto `python3 /var/www/hal_system1/router.py choice --json`, unica entry che emette l'eco `request_hash` per l'auto-voto del passo 7: il MCP `laya_routing` con `LAYA_FAMILY_ESCALATION_OVERRIDES=mcp_routing` attivo (2026-11-30) salta l'inferenza e non emette hash (rumore «Auto-voto Laya saltato»); anche il MCP `laya_choice` e il `router.py` del gateway (GlobalLayaHandler, scarta l'hash dell'envelope) non completano il loop. Passo 7 distingue il salto by design (override) da quello reale (servizio giù).

## [1.24.0] - 2026-12-29

### Added

- **Uscita in italiano comprensibile (vincolo di canone)**: ogni output finale destinato all'utente è in italiano semplice, senza gergo, con i termini tecnici indispensabili spiegati in una riga; il vincolo vale per ogni richiesta che passa da hal_gateway e dall'ecosistema `hal_*` e riguarda la prosa verso l'umano (codice, log e payload strutturati restano nel loro formato). Ricevuto dall'utente in sessione hal_gateway (2026-12-29). §Output compatto del SKILL.md recepisce il vincolo; `agents/scripts/hal-contract.py` porta il contratto a **tpl 4** (rigola «Uscita in italiano» nel fence, check `fence_state` su `· tpl 4` così il refresh scatta anche a versione invariata; fence del canone rigenerato con `build_fence`, refresh applicato ai 21 consumer via `--apply` senza commit — ogni consumer committa il proprio AGENTS.md).

## [1.23.4] - 2026-12-16

### Changed

- `learn` 1.11.11 (`/learn !`, sessione hal_gateway /graph -y + /cycle N56): cinque varianti nuove in tool-pitfalls (assenza falsa da replay con git-oracolo, Playwright-bridge per letture, helper di voto path+oracolo `laya_calls`, «si» auto-prodotto da riaffermare sul bersaglio, pytest bare dalla root che raccoglie `agents/vendor`) + marker dash `$RANDOM`/127. Nessuna carta ToDo nuova (l'unica azione emersa, HT-088 suite rossa pre-esistente, è già stata cardata in giornata).

## [1.23.3] - 2026-12-16

### Changed

- `learn` 1.11.10 (`/learn !`): consolidata la card replay/stale di tool-pitfalls con la revisione della sessione `/cycle N38 N40` (falsi `not found`, mitigazioni validate: copia+marcatore, grep come canale più fresco). Nessuna nuova section, nessuna carta ToDo (solo apprendimento, non azione).

## [1.23.2] - 2026-12-16

### Changed

- comando `/commit` (HT-033, commit.md 1.4.2): glossa `feat` estesa — «aggiunge comportamento nuovo o modifica quello esistente, visibile all'utente **o all'agente che invoca la skill**»; era la causa delle misclassification docs/refactor su commit di skill (casi hal_mcp_docs 4f85c6ca/6554bfa6/5db64628). Registry laya: SKILL_COMMIT_RULE prompt-keyed in services/laya/mcp_laya.py (hal_system1), re-run 5/5 within acceptance; global publish rigenerato.

## [1.23.1] - 2026-12-14

### Fixed

- `scripts/agent-todo.py flush` (HT-062): i tag delle carte a squadrella (`[bug]`, `[feature]`, `[sync:safe]`) non erano riconosciuti e i figli di esito delle carte chiuse andavano persi al flush. Aggiunti `TAG_MARK`/`extract_tags` (forme `#tag` e `[tag]`, span citato preservato), fusione del figlio `Esito:` nel titolo dell entry, altri figli verbatim; test canonici in `tests/test_agent_todo.py` (14 passed).

## [1.23.0] - 2026-12-13

### Added

- Learn (HT-057, delega hal_system2 `docs/27` T2-23): variante «ghost-file» in `references/tool-pitfalls.md` §Strumenti risultati replay/stale — un hit grep su path X non fonda claim su path Y; oracolo = verifica mirata + secondo canale. Variante (1) della delega già coperta dai bullet 2026-12-10 (prove per count, no re-read).

## [1.22.0] - 2026-12-13

### Added

- **Adozione corpus `google/skills` (pin)**: `references/google-skills-source.md` (pin radice a `28e9c53`, mapping per riga, non-adozioni motivate: `cloud/` GCP runtime, mobile/AdMob, identity, `plugins/` submodule fuori scope), `scripts/update-google-skills-repo.sh` (clone/pull senza submodule, PIN riscritto, delta `skills/` per id), riga in `vendor/README.md` + registro `references/vendor-source-pins.md`, `vendor/google-skills/` in `.gitignore`.
- **Adozioni cross-L1 dichiarate nel mapping del pin** (bump nei rispettivi bundle, figli re-pinnati al prossimo [sync:safe]): `a-seozoom` google-ads 1.2.0 (`upstream-ads-ga4-patterns.md`: diagnostica GAQL, preflight GA4/checkCompatibility, auth ADC, developer token dismissione 2026-09-09), `gherkin` 1.1.19 (`untrusted-content-hitl.md`), `skill-creator` 1.0.1 (`catalog-routing.md`).

## [1.21.0] - 2026-12-13

### Added

- HT-066 — cintura toth in `scripts/agent-commit.sh`: se lo staged include una fonte dell'indice (`SKILL.md` di agenti/bundle, comandi, `hal-contract.py`, `toth_index.py`) il json rigenerato DEVE essere coerente già all'commit — abort `CINTURA TOTH` con riga DRIFT e recupero, prima di `git commit`. Chiude il loop dei commit diretti su master, che non attraversano `make -C agents pre-commit` (gate HT-021). `tests/test_agent_commit_toth.py`: mini repo git temporaneo + hc stub (3 casi: abort su stale, passa con rigenerazione, silente su non-fonti). Fail-open su repo senza generatore/python3 (warn); limitazione documentata: il check valuta il work tree (su albero sporco di fonti altrui l'abort è il comportamento giusto).

## [1.20.1] - 2026-12-12

### Fixed

- `scripts/agent-todo.py flush` (HT-061): nel buffer «Già fatto» solo le card `- [x]` vengono flushate; le card `- [ ]` restano nel ToDo con le loro continuazioni, e gli elenchi puntati semplici (senza checkbox) continuano a essere flushati. Prima il filtro raccoglieva qualsiasi riga `- `: un `- [ ]` parcheggiato nel buffer veniva rimosso silenziosamente dal ToDo e la sua voce finiva in CHANGELOG con il checkbox intatto (il `CHECKED.sub` di `make_entry` toglie solo `- [x]`). Contratto chiuso dal test `tests/test_agent_todo.py::test_flush_done_buffer_keeps_unchecked_cards`.

## [1.20.0] - 2026-12-11

### Added

- Nuovo script `scripts/skill-draft.py` (stdlib-only, zero LLM): bozza SKILL.md deterministica da CLI installate — esegue `<cli> --help` (o legge `--help-file` offline), estrae programma/description/comandi/flag (Click `Commands:`/`Options:`, argparse subparsers `{a,b,c}`) ed emette frontmatter Agent-Skills + tabelle + checklist TODO di promozione; idempotente (nessun timestamp), exit 0 OK · 2 uso · 3 target fallito. Fase 6.5 distillata da HKUDS/CLI-Anything `skill_generator.py` (Apache-2.0): input = output `--help`, non metadati Click sorgente ⇒ vale per qualsiasi CLI. Hook §Note in `SKILL.md`.

## [1.19.0] - 2026-12-10

### Added

- Nuova skill `skill-creator` (1.0.0, `agents/a-agentzero/skill-creator/`): protocollo di authoring (intent→bozza→QA→eval→integrazione), description come contratto del trigger, QA deterministica via nuovo `scripts/skill_qa.py` (FAIL/WARN con exit code; default: canone intero) e `references/eval-protocol.md` (casi test con/senza skill, asserzioni, media±deviazione, ottimizzazione description; workspace `*-workspace/` gitignored). Distillato da `anthropics/skills/skill-creator` (Apache 2.0); non adottati eval-viewer/nohup e packaging ZIP.
- Nuova policy §Discernimento in `SKILL.md`: nudge di 2-3 domande di verifica dopo risposte sostanziali attivabili, una sola volta per conversazione, con le esclusioni upstream (didattica, formato, codice eseguito, verifica già chiesta). Distillato da `anthropics/skills/discernment-nudge`.
- `commands/document.md` 1.0.0→1.1.0: §Workflow di co-autoria per documenti nuovi (contesto a passi, raffinamento, reader testing con sub-agent senza contesto) distillato da `anthropics/skills/doc-coauthoring`.
- Corpus esterno `anthropics/skills`: pin + mapping in `references/anthropic-skills-source.md`, update script `scripts/update-anthropic-skills-repo.sh`, sezione in `vendor/README.md`, `vendor/anthropic-skills/` e `*-workspace/` in `.gitignore`. Adozioni cross-L1 dichiarate nei rispettivi bundle (a-seozoom sheets 1.11.0; a-knowledge pdf-ops 1.3.0; a-harness mcp-tool-design 1.11.11; a-product deck/docx-authoring 2.3.0; a-design uiux 1.2.2; a-b2b interop 2.3.15). I figli restano pinnati a 1.18.0: re-pin all prossimo [sync:safe] (regola 4 `agent-versioning.md`).

## [1.18.0] - 2026-12-09

### Added

- `token_budget.py report --gate` — la report diventa gate pass/fail (item 1 `agents/ToDo.md`, finding `/impersonate kentbeck` 2026-11-08 «la report registra senza bocciare»): exit 1 se output > `TOKEN_BUDGET_OUTPUT_TARGET` (default 500), violazioni > 0, o rapporto S1:S2 < `TOKEN_BUDGET_S1_S2_RATIO_MIN` **solo dove dichiarato**; senza flag comportamento storico invariato (i chiamanti non si rompono). Verdetto teletramesso nel campo `gate` dell'evento `report`. +6 test `TokenBudgetReportGateTest` (suite 17 OK); `references/token-budget.md` 1.1.0→1.2.0; prima skill a budget che lo richiama: `laya` 2.3.0 (ratio 3:1).
- `learn_preflight.py` — script L0 della skill `learn` 1.9.0 (HT-025, owner decision 2026-12-09): preflight `/learn >` dal registro `SL-MMDD-NN` del consumer (loop/recidive/track/archivi, exit 2 su registro assente, zero scritture). 14 test.
- Ecosistema MCP a punto unico (hal_gateway): `mcp_registry.py` (client/registry stdlib-only — endpoint/auth/tool di ogni MCP HAL), registry `docs/mcp-endpoints.json` con `when_to_use`/`purpose_examples`/`client` e tool gateway `mcp_catalog` / `mcp_call` (proxy guardato: loopback o `MCP_PROXY_ENABLED=1`, `proxy_deny`, auth del registro mai dal client) / `mcp_report` (aggregati + latenze p50/p95 da `events/mcp-calls.jsonl`); telemetria entrante via header `X-HAL-Caller`/`X-HAL-Purpose` e gate `purpose` obbligatorio in locale (violazione => riga `warning:purpose_missing`, non perdita del log); blocco "Ecosistema MCP" in `AGENTS.md` con tabella servizio->tool; appendice §10 in `docs/mcp-http.md`; 20 test (`test_mcp_registry` 12 + `test_mcp_gateway_proxy` 8) e gate `make mcp-report`.

## [1.17.3] - 2026-12-04

### Changed

- Descrizione skill utility `sync`: «comandi Cursor L0 ereditabili» → «comandi L0 ereditabili». Il canone non nomina più l'editor: i comandi L0 vivono in `~/.agents/skills/` e `.agents/commands/` (i consumer stanno migrando le sedi L2 legacy verso `.agents/`). Solo testo descrittivo, zero modifiche a script o workflow; bump patch.
- Sync selettivo [sync:safe] nella stessa transazione: 8 figli L1 re-pinnati 1.17.2→1.17.3 e `harness-hal` 1.11.7→1.11.8; `references/toth-index.json` rigenerato. [sync:safe]

## [1.17.2] - 2026-11-22

### Changed

- HT-025 (batch a tre perché i residui condividono lo stesso driver di costo: un solo bump L0 = una sola cascata di refresh sui 21 fence invece di tre). (a) Tag `[sync:safe]` retro-apposti sulle 5 voci 1.15.0–1.17.1, che `agent-versioning.md` riga 77 richiede e mancavano: la classificazione del delta era stata ricostruita a mano da `git diff --name-only 37215df..HEAD` durante il `[sync:safe]` delle 8 catene L1 (`3ce3c3a`). (b) `commands/commit.md` §Isolamento index punto 5 — mitigazione operativa della race sul work-tree: ricontrollo `git status --porcelain -- <file>` immediatamente prima del commit (non al censimento), `agent-worktree.sh` quando più sessioni insistono sullo stesso file, audit post-commit delle righe realmente entrate, dichiarazione dell'assorbimento e divieto di revert su ref già pushato; evidenza `hal_mcp_docs` `5d04050`. Il comando passa 1.3.1 → **1.4.0** (modifica additiva: nessun passaggio esistente riscritto, precedente `commit.md` 1.0.1→1.1.0). (c) `agents/Makefile:38` — `L2_HARNESS` riallineato da `project-skills/harness-agentfactory/SKILL.md` (skill eliminata dalla purga; il guard `[[ -f ]]` la rendeva silenziosamente inattiva, quindi `version-chains` non validava più alcuna L2 harness del gateway) a `project-skills/harness-hal/SKILL.md`, con etichetta di report coerente. [sync:safe]
- Sync selettivo `[sync:safe]` nella stessa transazione: 8 figli L1 re-pinnati 1.17.1→1.17.2 e `harness-hal` sul nuovo `a-harness` — delta interamente infrastruttura L0, body dei figli invariati (regola 4 di `agent-versioning.md`), `references/toth-index.json` rigenerato insieme ai bump. [sync:safe]

## [1.17.1] - 2026-11-22

### Added

- `references/l1-from-proto.md` — sotto-sezione «Corpus esterni senza tag né release: pin SHA + script di aggiornamento (external corpora: SHA pin + update script)» (HT-015 §6, da catena Auto Ontology): regola di authorship per skill che consumano repo upstream — clone gitignored in `vendor/<nome>/`, pin SHA (mai `latest`/branch mobile), script L0 `update-<nome>-repo.sh` con fetch/pull ff-only + diff changed-paths + riga pin, guardie (niente `git add -A`, niente rebase automatico), refresh contestuale del pin nei reference al momento dello script. Precedente: `a-knowledge/references/marketingskills-source.md`; pattern validato sul side-car `auto-ontology-mcp` (nessun tag/release a monte → pin `0fb5ecf`).

## [1.17.0] - 2026-11-22

### Changed

- `scripts/git-push-auth.sh` — terzo tier di fallback SSH (HT-019): dopo il retry via credenziali `gh`, se il remote è GitHub https e la chiave SSH dell'utente risponde (`ssh -T git@github.com`, 5s, fail-open), ultima spinta sulla rotta `git@github.com:owner/repo` con `GIT_SSH_COMMAND="ssh -o BatchMode=yes"`. Helper `https_to_ssh_url` (solo github.com; host diversi e URL non-https restituiscono stringa vuota → nessun rewrite); il branch passa invariato. Necessario: token `gh` nel keyring scaduto — `refresh`/`login` richiedono browser (impossibile in modalità non interattiva) e il manager credenziali di Git non è installato; la chiave SSH è l'unica credenziale non interattiva viva (evidenza sessione 2026-11-22: push https 403, ssh OK). Preservato il contratto anti-hang: `GIT_TERMINAL_PROMPT=0`, un solo tentativo per rotta, exit non zero senza prompt. Test: 4 casi in `tests/test_git_push_auth.py` (conversione, non-https, host non-GitHub, fallback dopo https fallito).

## [1.16.1] - 2026-11-22

### Changed

- /learn ! sessione Toth v0/HT-017: §«Manutenzione» in `references/toth-routing-rules.md` — lezioni collaudate in produzione: rigenerazione dell'artefatto derivato nella STESSA transazione che tocca liste/versioni (`737d776` dimostrazione di marcescenza in ore), invarianti cross-file come test che legge il file gemello (`test_override_tied_to_publisher`), e il drift può essere difetto della guardia (laya = falso negativo, l'indice guardava la directory sbagliata).

## [1.16.0] - 2026-11-22

### Changed

- HT-017 — smaltiti i 2 drift del canone marcati dalla guardia Toth (`a236779` li aveva scoperti, `#human` il merito su laya): `scripts/toth_index.py` gains `COMMAND_SOURCE_OVERRIDES` (laya → `agents/project-skills/laya/commands/laya.md`, mirror della `LAYASRC` di `publish-global-commands.sh`; guardia `test_override_tied_to_publisher` impedisce divergenza) → `command:laya` risolto senza cancellare `/laya` dal catalogo L0; rimossa la riga stale `project-skills/harness-agentfactory` da `PROJECT_SKILLS` in `agents/scripts/hal-contract.py` (bundle L2 eliminato deliberatamente in `20cd6d9`, il fence non cambia contenuto perché già skipped su file mancante). Artefatto rigenerato: 33 voci, `drift: []` (assorbito anche lo staleness introdotto da `737d776`, che aveva bumpato learn 1.8.3 senza rigenerare l'indice — prima prova che `--check` funziona su master mosso). Test 8/8: + override su fake tree, drift reale vuoto, binding col publisher, freshness.

## [1.15.0] - 2026-11-22

### Added

- Slice v0-toth-index: `scripts/toth_index.py` — gemello meccanico del catalogo hal-contract (liste L1/BUNDLED/PROJECT_SKILLS/COMMANDS e parser fm_field/shorten importati, nessuna regola propria), artefatto `references/toth-index.json` (schema 1, byte-deterministico, `present=false` marca le fonti del canone assenti che il fence salta in silenzio — oggi 2: `project:project-skills/harness-agentfactory`, `command:laya`) + `--check` per gate freshness; regole `references/toth-routing-rules.md`; test `tests/test_toth_index.py` (fake tree + canone reale + freshness).

## [1.14.0] - 2026-11-20

### Changed

- Comandi L0 — sede unica delle skill-comando: la globale `~/.agents/skills/`. `scripts/link-workspace-skills.sh` dismette `link_zed_skill` e introduce `prune_command_skill_wrapper` (pota i mirror residui marcati, guardie through-symlink/fuori-workspace); `scripts/check-editor-links.sh` inverte l'invariante (assenza dei 12 wrapper + entrypoint learn/sync rimossi); `scripts/sync-agents.sh` non pretende più il symlink locale di learn/sync. Canoni comando: `sync.md` 1.0.1, `version.md` 1.3.3 («canonico vs specchi» senza mirror), `learn.md` 1.0.1 (refuso di sweep — la frase identica era già corretta in sync.md: grepare le auto-descrizioni, non ricordarle); nuovo `commands/CHANGELOG.md` canonico accoglie la storia dei mirror (graph/cycle/version) + i bump senza registro. Sync selettivo [sync:safe]: 8 figli L1 re-pinnati 1.13.11→1.14.0 (chiusura catena STALE post-HT-014; per a-design/a-knowledge solo pin, bump in transazione parallela) + harness-hal 1.0.8 su a-harness 1.11.4. Test: `test_graph_rerun_rules` ripuntato al canone (pin dinamico, era RED preesistente 1.0.4≠1.0.5), `test_link_workspace_skills` riscritto sul contratto prune, fixture `COMMANDS` 9→11 nel guard (RED preesistente da bf67d62). Canoni doc allineati alla sede unica: `sync/SKILL.md` 1.3.0 (bullet mirror→specchi), `references/agentzero-extended-rules.md` (publish = copia reale per tutti i comandi, nessun symlink sync/learn), `commands/README.md` (riga workspace). [sync:safe]

## [1.13.15] - 2026-11-20

### Added

- HT-014 (transazione separata): delta «consumers.list canonica» in `references/agentzero-extended-rules.md` (bullet **Contratto consumer**: l'insieme dei repo consumer è canonico in `agents/consumers.list`, letto dai tre script; aggiungere un repo è una riga lì) + refresh dei fence «hal-contract» sui 21 consumer via `hal-contract.py --apply` (il bump patch aggiorna il marcatore BEGIN del fence: versione 1.13.15). [sync:safe]

### Fixed

- `git-push-auth.sh`: l'esecuzione diretta (`bash git-push-auth.sh`) usciva 0 in silenzio SENZA spingere — definiva solo le funzioni (evidenza 2026-11-20, spinta HT-014: push creduta riuscita, `origin/master` fermo). Guardia `BASH_SOURCE`: il modulo resta sourcabile (agent-commit.sh, agent-worktree.sh invariati); se eseguito direttamente effettua la push — argomenti espliciti o `origin HEAD:<branch-corrente>` — con rc propagato, messaggio d'esito esplicito ed exit 2 su detached HEAD. 3 test di regressione in `tests/test_git_push_auth.py` (push diretta su remote bare locale, mai no-op silenzioso senza remote, source senza effetti collaterali) — 6/6 verdi.

## [1.13.14] - 2026-11-20

### Added

- Fonte unica consumer: `consumers.list` (21 repo) + loader `scripts/consumers_list.py` (`load_consumers()`, CLI `--strict`/`--paths`); `hal-contract.py`, `prune-local-commands.py`, `sync-consumer-stale.sh` de-hardcodati (le tre liste divergenti 11/11/10 → 19 unici lasciavano fuori pickwaise 41 mount, liberating.it 18, gDrive_ops 2 — misurati in dry-run). Gate `make -C agents consumers-list` (`STRICT=1`); guardia «canone, mai toccato» aggiunta a hal-contract.py. AGENTS.md/operativo.md allineati. [sync:safe]

## [1.13.13] - 2026-11-20

### Added

- De-racing step 4 (comandi L0 globali): nuovo `scripts/publish-global-commands.sh` (guardia canonico + scritture atomiche cmp→mv + manifest per la potatura) pubblica i 10 comandi L0 come skill globali `~/.agents/skills/<cmd>/SKILL.md` — la scoperta globale nativa di Zed (docs: «Returns the global skills directory: ~/.agents/skills», priorità sotto le skill locali). `deploy-all.sh` ora rigenera anche i globali (il `/sync !` di gateway è l'unico publisher). Canoni aggiornati: commit 1.3.1, graph 1.0.5, version 1.3.2 + frontmatter orfano sanato in todo/slice/document/review/improve (versione esplicita 1.0.0, same bug del commit 1.0.1 pre-fix: la strip-specchi taceva il default); in tutti i comandi gli script L0 sono invocati con path assoluto /var/www/hal_gateway (i consumer non montano più nulla). Fence contratto → template con riga «comandi globali» (hal-contract.py, confronto marker ora a eguaglianza); specchi .zed/prompts rimossi dai 4 consumer che li avevano (copia orfana di improve inclusa). hal_mcp_tools f39badc: _resolve_script con fallback HAL_ROOT, suite 173 verdi. Fix successivo (3d7a448): la description dei globali conteneva ": " (scalar YAML non quotato illegale → «Invalid YAML frontmatter» su todo in Zed, esteso a tutte le 10) → rimossa, ripubblicato e validato con PyYAML 10/10. Estensione (2026-11-19, richiesta utente): anche le utility canoniche `sync`/`learn` sono ora skill globali — symlink in `~/.agents/skills` verso il bundle (stesso modello del mirror di gateway: canone live senza rigenerazione, override locale possibile, il marker di prune non le tocca); run doppi idempotenti, PyYAML OK anche sui due frontmatter canonici. [sync:safe]

- /sync e /learn promossi a comandi L0 canonici (2026-11-19, richiesta utente): l'estensione symlink del mattino è sostituita dal modello comando — entry point `commands/sync.md` e `commands/learn.md` v1.0.0 (wrapper sottili: superficie d'invocazione + routing agli script con path assoluti; il canone operativo resta la skill utility deep nel bundle, con references e CHANGELOG proprî). sync utility 1.2.2: §Notes aggiornata al nuovo modello; learn non toccata (WIP presso altra sessione). `link-workspace-skills.sh`: sync/learn in L0_COMMANDS, rimosso il loop symlink `learn sync`, nuova guardia anti-through-write in `link_zed_skill` (rifiuta di scrivere ATTRAVERSO un symlink sul canone — era il rischio reale del passaggio). `publish-global-commands.sh`: blocco utility eliminato, sync/learn in COMMANDS con guardia sui symlink residui; globali ora 12. `hal-contract.py`: COMMANDS allineato (fence consumer al prossimo refresh). Verifiche: canoni illesi (md5), publish idempotente 12/12, PyYAML 12/12. [sync:safe]

- Delega MCP per L1/embedded (2026-11-19, decisione «voce per voce»): gli agenti L1 e le skill embedded (jtbd, gherkin, enrichment, uiux, charts, illustrator, personas, laya) NON vengono globalizzati — il consumer le carica on-demand dai tool `skills_list`/`skill_read` del server hal_gateway (hal_mcp_tools a12ddd5, v1.10.0: lettura deterministica del canone, SKILL.md integrale senza cap, reference .md via `file`, sandbox dentro la dir della skill). `hal-contract.py`: fence tpl 2 con riga di delega e refresh forzato a versione invariata; applicato ai 11 consumer (9 push, hal_system1/InnerCircle/brainbeez in coda locale — push atteso dai rispettivi proprietari; brainbeez bloccato dal suo pre-push gate su WIP ruff altrui). [sync:safe]

- Prune duplicati locali post-globalizzazione: nuovo `scripts/prune-local-commands.py` (dry-run default) rimuove dai consumer le copie locali che shadowano le skill globali dei comandi L0 — solo se body-identico al canone o firma di wrapper generato («Command <cmd> for HAL workspace»); override autentici di progetto (body proprio) restano e sono segnalati. Applicato: 10 wrapper stale in InnerCircle (commit 624da0f, NO-PUSH: branch con commit altrui in coda); gli override InnerCircle in .agents/commands/ (prosa della migrazione .cursor) intatti; nessun candidato negli altri 10 consumer. [sync:safe]

## [1.13.12] - 2026-11-19

### Added

- De-racing step 3: `scripts/hal-contract.py` — contratto consumer idempotente (dry-run di default, `--apply` per eseguire): rimuove i symlink HAL residui nelle dir note dei consumer (`.agents`, `agents`, `.zed`, `product`) riconoscendoli dal target che risolve dentro l'albero fisico di hal_gateway (os.walk senza followlinks, niente rimozione di directory reali) e installa/aggiorna il fence «hal-contract» nell'AGENTS.md di ciascun consumer: regole d'ingaggio (canonico non scrivibile da qui, script L0 con path assoluto, L2 = contenuto locale) + catalogo L1/comandi generato dai frontmatter del canonico (righe corte: il fence è iniettivo). Adozione applicata: 11 consumer (hal_system1 9a081a6*, hal_system2 9d3472a, hal_mcp_tools c64e2a8, hal_mcp_docs 51d449d, hal_seo 2f76932, hal_translate 909ec51, hal_tts de4186a, semidifocusing 43fc1bf, brainbeez 01ee283, WTP_App 1d1855e, InnerCircle f9c55ab*); * commit non pushati (commit altrui non pushati sulla branch: mai pubblicare lavoro di altri). Re-scan: 0 mount residui, fence `current` ovunque. AGENTS.md documenta lo strumento. [sync:safe]

## [1.13.11] - 2026-11-19

### Changed

- De-racing step 2: le 13 skill L2 di progetto non risiedono più nel mirror di hal_gateway (`.agents/skills/`), dove erano file reali tracciati nel repo sbagliato e mescolavano il WIP di progetti diversi nello stesso index (recidive brainbeez/AGG-10 in commit.md). Rimosse e d'ora in poi versionate nei repo proprietari, con gli mount `.agents`/`.agents/skills` verso gateway staccati: harness-wtp, a-copywriter-wtp, wtp-brand-voice, wtp-ux-ui, b2b-explorer, b2b-explorer-ui-ux → WTP_App (e654075); harness-hal-mcp-tools + impersonate → hal_mcp_tools (f94d400); harness-hal-mcp-docs → hal_mcp_docs (c49cfda); harness-hal-seo → hal_seo (97930d2); harness-hal-translate → hal_translate (b0388a6); harness-hal-tts → hal_tts (02c0e94); harness-semidifocusing → semidifocusing (7ec25d6+2b08daf, push verificato ls-remote). La catena extends-version continua a risolvere i padri L1 via HAL_AGENTS_ROOT (agent-version.sh, path assoluto). Incidenti dogfood: in semidifocusing il pattern nudo `skills` nel .gitignore catturava `.agents/skills` → ancorato a `/skills`; il riallineamento dell'index condiviso di agent-commit è morto su `index.lock` di un processo esterno (sync file esterna sul repo) — recupero con `git add -A` sui soli path di slice (mai reset), coerente con §Isolamento index. `link-workspace-skills.sh` non ricrea le L2 (non sono nel perimetro del mirror) → rimozione stabile; editor-links e frontmatter-all verdi.

## [1.13.10] - 2026-11-18

### Added

- Guardia anti-collisione (de-racing step 1) in `scripts/link-workspace-skills.sh`: preflight su `.agents`, `.zed/prompts`, `product/adapters` e verifica su ogni singola destinazione — il path reale (realpath con camminata per componenti, fail sui symlink dangling) deve restare dentro il workspace fisico; altrimenti «Guardia HAL» e exit 1 PRIMA di qualunque scrittura. Due varietà per tipo di scrittura: foglia per i writer di contenuto (python `open('w')`, `rm -f`+ricreazione, `mkdir -p`) e contenitore per `ln -sfn` (sostituire un vecchio mount con un link locale è l'uso legittimo). `deploy-all.sh` e `a-seozoom/deploy.sh` ereditano la guardia (delegano allo script). Evidenze: le tre topologie di mount osservate sul campo (symlink totale `.agents`, wrapper-skill in fuga, `.zed` condivisa) e il Red proof con script di HEAD: senza guardia un consumer esce 0 e scrive `.agents/commands/` nel tree di gateway. Test: `tests/test_link_workspace_skills_guard.py` (5 casi: canonico verde+idempotente, rifiuto con tree intatto ×3, scrittura locale ammessa). AGENTS.md recepisce: rigenerazione ammessa solo da hal_gateway.

## [1.13.9] - 2026-11-18

### Added

- Builder riusabile per i test di protocollo: `tests/wt_scratch.py` (`make_scratch`: origin bare + seed pushato + clone con untracked d'ambiente, opzioni `.wt-extra` e registry-symlink; `new_slice`: esegue il vero `agent-worktree.sh new`) e refactor di `tests/test_agent_worktree.py` sul builder con 2 self-test (6 verdi, refactor senza cambio di comportamento).

### Changed

- Regola 14 estesa fino a git: il flush riuscito su master è transazione che si chiude nello stesso turno con commit+push dei soli file toccati; `commands/todo.md` e AGENT-PROTOCOL §Multi-sessione recepiscono (evidenza hal_system2: chiusura T1-03 flushata-non-committata ≈ 15 chiamate di forensics+rebase il giorno dopo).
- Regole 15-16 in `references/worktree-land.md` (confine di slice = contratto; foto di apertura del turno); AGENT-PROTOCOL: nuovo § «Layout canonico» (topologia HAL.git app+registry, symlink consumer, `.wt/`); conteggio regole 13→16 allineato nei due riferimenti.

## [1.13.8] - 2026-11-18

### Fixed

- `agent-worktree.sh new` non aborta più sui consumer con registry via symlink tracciata (hal_system2, brainbeez…): il riuso `.tools/shellcheck` copia solo se il path non è già valido nel worktree — prima il `cp` same-file sotto `set -e` uccideva il comando a metà (evidenza: adoption hal_system2 2026-11-18; test `test_new_survives_registry_symlinked_to_main` con seed a registry symlinkata).

## [1.13.7] - 2026-11-18

### Added

- `agent-worktree.sh new` supporta il tracciato `.wt-extra` alla radice del repo: un file per riga (commenti `#` ignorati) di path untracked necessari al checkout (es. `.env`) viene symlinkato dal MAIN nel nuovo worktree; sorgente assente = warning non-fatale, file già presente nel checkout = salto. Documento nel ciclo di vita di `references/worktree-land.md` e in AGENT-PROTOCOL §Multi-sessione; `.wt-extra` del gateway dichiara `.env`. 3 smoke test in `tests/test_agent_worktree.py` (repo scratch con origin bare: symlink valido, assenza file non rotta, sorgente mancante degradata).

## [1.13.6] - 2026-11-18

### Changed

- Flush come transazione di consolidamento (regola 14 in `references/worktree-land.md`): `agent-todo.py` rifiuta il flush sui branch slice (le `[x]` restano nel ToDo e le trasporta il merge per ID; `--force` per eccezioni umane) e scrive sotto il flock cooperativo `agent-commit.lock` (stesso di `agent-commit.sh` e del land; timeout 60 s, `lock_wait_s` regolabile; fuori da una repo le guardie degradano a no-op, comportamento storico). Contratto di appiattimento documentato in `commands/todo.md`: sopravvivono titolo + figlio `Esito:`, i report lunghi nascono nella final-home (nota datata in `docs/`). 3 test nuovi in `tests/test_agent_todo.py` (rifiuto su slice + force, serializzazione a lock occupato, degrado fuori repo).
- `references/worktree-land.md`: regola 14 + sezione «Residui del modello — massime dal campo» (read-the-tool-before-the-tool; final-home; contratti `#human` leggibili-macchina) con evidenze hal_system2 2026-11-18.

## [1.13.5] - 2026-11-18

### Changed

- Header di convalida (check-version-changelog.sh --fix): il bump era nel frontmatter senza registro — voce da integrare a mano.

## [Unreleased]

### Added

- Comando L0 `commit` **1.1.0** — sezione «Isolamento index (gare multi-sessione)» + script `scripts/agent-commit.sh`: `git commit` legge l'index CONDIVISO, quindi con sessioni parallele il commit assorbe i file altrui già stageati (evidenza: brainbeez release 0.14.0, 2026-11-16 — mirror commit con 9 file WIP parallelo) o arriva vuoto per reset altrui (AGG-10, già in tool-pitfalls). Il script: index privato `GIT_INDEX_FILE` seminato da `read-tree HEAD`, `flock` cooperativo, guardia pre (`staged ⊆ allow-list`), audit post (`committed ⊆ allow ∪ extra-hook`), push con verifica `ls-remote` + retry; fallback documentato: `git commit -F <msg> -- <pathspec>` + audit. Limiti dichiarati: protegge l'index non il work-tree (stesso file in due mani ⇒ write set disgiunti / `git worktree`). Contratto RGR: `product/contracts/check-harness-commit-index.sh` (RED 2026-11-16: 4 asserzioni + funzionale ⇒ GREEN, test dogfood in repo usa-e-getti con file alieno stageato). Nessuna SKILL.md toccata: la catena L1 resta su 1.13.3, `commit` è versionato sull'asse proprio del comando; [sync:safe] ⇒ riallineo figli opzionale (chiusura completa a bundle, precedenti 5e8d4d9/2f37faf). Specchi rigenerati via `link-workspace-skills.sh` (`.agents/skills/commit`, `.zed/prompts/commit.md`).

- Comando L0 `commit` **1.1.1** (fix scoperta al dogfood dello 1.1.0, stesso giorno): dopo il commit su index privato, l'index CONDIVISO restava al vecchio HEAD; un `git commit` ingenuo di una sessione parallela lo avrebbe committato come revert-fantasma dei path appena pubblicati. Lo script chiude ora con `env -u GIT_INDEX_FILE git update-index --add --remove -- <P>` (parità sui soli path committati, mai `reset` su repo condiviso); contratto esteso con asserzione statica + funzionale (dopo il commit, il path committato non deve risultare staged vs HEAD). [sync:safe]

- Comando L0 `commit` **1.1.2** (seconda fix al dogfood, stessa catena: esecuzione brainbeez D): le guardie pre/post confrontavano staged/committed con la allow-list per uguaglianza ESATTA ⇒ un path-directory in allow-list («docs/newleads/outreach») faceva scattare «GUARDIA PRE» su tutti i suoi file (falso positivo, riprodotto). Guardie ora prefix-aware (path esatto o prefisso directory); realineamento finale dell'index condiviso passato da `update-index --add` (rifiuta le directory: «is a directory - add files inside instead») a `git add -A`; contratto esteso con caso funzionale directory + assert sul primitivo `env -u GIT_INDEX_FILE` (non sull'implementazione). Scoperta collaterale: `[[ ]] && cmd` dentro funzione con `set -e` ammazza silenziosamente il command-substitution ⇒ condizioni interne ora `if…fi`. [sync:safe]

- `token_budget.py` — **attribuzione di sessione alla telemetria** (a-agentzero 1.13.4→1.13.5): `init` genera `session_id` (uuid hex 16, formato omogeneo ai `session_id` gateway) nel SESSION_FILE; `_append_event` stampa il campo `session` su OGNI evento JSONL (`null` per sessioni legacy senza campo → lettura `.get()` retrocompatibile, nessun writer rotto). Una coorte è ora contabile per sessioni distinte e non per proxy di cluster orario (gate esperimento P1 `impersonate`, hal_mcp_tools). RGR: +4 test in `tests/test_token_budget_gates.py` (RED 4f/7p → GREEN 11/11); `references/token-budget.md` 1.0.0→1.1.0 con §Schema eventi. Slice cross-repo WAIVER 6 file (5 pool + 1 riga ToDo consumer), accept umano via `/cycle` 2026-11-17.

## [1.13.3] - 2026-11-09

### Added

- Comando L0 `commit`: passo 7 «Auto-voto post-commit» (T-33B98, ok steward esplicito 2026-11-09) — dopo commit esito 0, voto cieco `expected`+`source=commit` via `scripts/auto_vote_commit.py` sul `request_hash` ecoato dal choice di step 1 (ora con `--json`); best-effort: mai far fallire il commit, skip se non c'è hash reale; ground truth `laya_routing` = file modificato. Skill `laya` 1.9.1 (eccezione commit nel bullet Calibrazione). Prelazione nel guard implementata nel logger laya (stack rv9, waiver un meccanismo). [sync:safe]
- Comando L0 `commit` **1.0.1**: front matter `version:` applicata al canonico — il file aveva un `---` orfano senza versione, quindi `command_version()` di link usava il default 1.0.0 e il bump del passo 7 restava invisibile negli specchi; specchi rigenerati via `link-workspace-skills.sh` (.agents/skills, .zed/prompts, product/adapters). [sync:safe]

## [1.13.2] - 2026-11-09

### Changed

- Comando L0 `graph` 1.0.3 → 1.0.4 (canonico `commands/graph.md`): nota Tool — da workspace consumer il builder handoff canonico è `agents/scripts/harness-prompt-builder.sh` (symlink HAL), non `scripts/` del consumer; la nota rv9 «builder non presente nel repo, brief a mano» in `product/state/work-graph.md` era un path-miss, non un'assenza (evidenza laya rv9 2026-11-08/09, /learn !). [sync:safe]
- Skill `learn` 1.6.3 → 1.6.4: tool-pitfalls nuova sezione «Processi distaccati via tool MCP: timeout ≠ esito, mai fidarsi di pgrep» (evidenze h2b+d9 laya) + variante distruttiva tabelle padded e corollario writer canonico nei consumer. [sync:safe]

## [1.13.1] - 2026-10-31

### Added

- `references/extension-scaffold.md` §4–5: contratto naming del loader Agent Skills per le skill L2 — `name` kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`) pari alla directory, sanificazione degli underscore dei nomi progetto allo scaffold, «su disco ≠ in catalogo» come sintomo di scarto silenzioso. Promossa via `/sync <` da `harness-agentfactory` (validata su 4 L2 `harness-hal_*`, 2026-10-31). Contratti: `product/contracts/check-harness-skill-naming.sh` (RED 2026-10-31 → GREEN), enforcement `check-frontmatter-all.sh`. [sync:safe]

## [1.13.0] - 2026-10-30

### Fixed

- `scripts/sync-agents.sh` § `report_workspace_links`: `expected` risolto con `resolve_link` prima del confronto (loop skill condivise e comandi L0): nei workspace con `agents/` symlinkato il confronto letterale stringa-vs-realpath produceva sempre «DRIFT» falsipositivi (×29 in hal_system1). Red (DRIFT su tutti i link corretti) → Green (tutti OK) validato 2026-10-29; gate `check-shellcheck.sh` OK. [sync:review]

### Added

- `AGENT-PROTOCOL.md` § "Regole di protocollo: contesto, dichiarazioni, cache": quattro regole da doc Kimi/QwenCloud 2026-10-28 (append-only dichiarazioni iniettate; mai reinserire `reasoning_content` nella history; ordering static-first con divieto di normalizzazione sul body inviato; persistere i risultati entro la retention del provider 24h/30g) — chiude le voci ToDo P1 `#docs` append-only/reasoning/ordering e la P2 `#docs` retention provider [sync:safe]

### Changed

- Skill `learn` 1.5.6 → 1.5.7: `tool-pitfalls.md` §Writer canonico — chiarito che il default di `handoff-write` è risolto dalla root dello script (hal_gateway); nuova regola workspace consumer: sempre `--out product/state/handoff-<kind>.json`; evidenza shadow copy stale 2026-10-26/28 (sessione brainbeez /todo+/graph) [sync:safe]

## [1.12.0] - 2026-10-26

### Changed

- Comandi canonici `cycle.md`/`graph.md` @ 1.0.1: bullet appresi da /learn 2026-10-25 (condizione STOP; celle `work-graph.md` senza pipe grezzi) spostati dal wrapper al canonico, frontmatter `version:` corretta — la rigenerazione dei wrapper via `link-workspace-skills.sh` ora è idempotente [sync:safe]
- `scripts/agent-todo.py flush`: guardia esplicita con `RuntimeError` se la sezione `[Unreleased]` manca dopo l'inserimento [sync:safe]
- Skill `learn` 1.4.0 → 1.5.0: nuovo reference `learn/references/tool-pitfalls.md` (pitfall tool Zed validati in ≥2 sessioni) [sync:safe]

## [1.11.0] - 2026-10-24

### Changed

- Voce retroattiva (commit `3ddc96f`): rimozione dei campi modello preferito dal frontmatter di tutti gli agenti, con bump di versione coordinati [sync:safe]

## [1.10.1] - 2026-10-21

### Added

- Protocollo Token Budget (L0): 13 strategie per ridurre l'output token senza perdere informazioni o qualità. Riferimento: [references/token-budget.md](references/token-budget.md).
- Modulo telemetria `scripts/token_budget.py`: traccia tokens in/out, chiamate System1 vs System2, file letti, diff size, violazioni regole. Output JSONL in `events/token-budget.jsonl`.
- Regole globali di budget: max 500 token output/sessione, lazy-load per file >100 righe, attachment filtering per liste lunghe, skip preamble enforced.
- `scripts/context_compress.py`: compressione semantic-aware per skill/instruction file (classifica per tipo di contenuto, regole deterministiche per livello, deduplicazione cross-file, stima token, validazione marker comportamentali); derivato da vidanov/context-compress. Test in `tests/test_context_compress.py` (24 test).
- `token_budget.py`: nuovi eventi telemetrici `skill_compress` e `dedup_found` per tracciare risparmio da compressione e deduplicazione skill files.
- Riferimento `references/token-budget.md`: strategie 14-17 integrate (semantic compression, dedup, stats, validation).

## [1.8.7] - 2026-10-21

### Fixed

- `scripts/agent-todo.py flush`: rimuove le voci `[x]` insieme alle loro sotto-voci (prima restavano orfane sotto la voce precedente) e scrive nel CHANGELOG in formato Keep a Changelog: sezione dal tag (`#bug` → Fixed, `#feature` → Added, altri → Changed), `### Added/Changed/Fixed/Removed` di «Già fatto» rispettati, tag e priorità tolti, righe `Esito:` accodate al titolo, deduplica e ordine standard delle sezioni. Test in `tests/test_agent_todo.py`.

## [1.8.6] - 2026-10-20

### Changed

- Aggiornati i path di esempio da `.cursor/` a `.agents/` in `references/agent-versioning.md` e `references/extension-scaffold.md`; allineato l'ordine di lookup product in `AGENT-PROTOCOL.md` (`.claude/product/` → `product/`). Versioni dei tre documenti: 1.0.1.

## [1.8.5] - 2026-10-16

### Added

- Coding Standards: added `references/coding-standards.md` for HAL agents.
- Python: promoted `datetime.UTC` and `# noqa` patterns for silent failures.

## [1.8.0] - 2026-10-02

### Added

- Ottimizzazioni avanzate di System 1 (Laya): caching in-memory `@lru_cache` (maxsize=128) e HTTP session pooling persistente (`requests.Session`) in `laya_service.py` [sync:safe]

## [1.7.1] - 2026-10-02

### Added

- Layer cognitivo System 1 (Laya) in `a-agentzero`: definizione formale del protocollo di routing globale (`router.py routing` / `triage`), pre-filtro (`noul`) e scoring euristico (`score`) obbligatori prima di invocare il ragionamento System 2 [sync:safe]

## [1.7.0] - 2026-10-02

### Added

- Zed editor integration: workspace settings (`.zed/settings.json`), automatic prompt mapping (`.zed/prompts/`), and command-to-skill packaging in `.agents/skills/` for seamless multi-editor support (Cursor ⇄ Zed) [sync:safe]
- Automatic frontmatter stripping for Zed prompts and skills via `agents/scripts/link-workspace-skills.sh` [sync:safe]

## [1.6.15] - 2026-09-18

### Changed

- L0 `/graph` `/slice` `/cycle` `/todo`: lean brief via `harness-prompt-builder` + `handoff-*.json` [sync:safe]

### Added

- Appreso da sessione: selezione modelli OrcaRouter (costo a parità; no image-gen come LLM) in agent-versioning [sync:safe]
- Comandi L0: frontmatter `model` + `model-fallback: cursor-default` (OrcaRouter; fallback Cursor default) [sync:safe]
- Comando L0 `/todo` (Mappa residui → competenza a-harness `todo`; modello `deepseek-v4-flash-free`) [sync:safe]
- Comandi L0 `/slice`, `/cycle`, `/graph` (→ a-harness; modello `deepseek-v4-flash`) [sync:safe]

## [1.6.14] - 2026-09-17

### Added

- Frontmatter `model: orcarouter/deepseek/deepseek-v4-flash-free` + `model-fallback: cursor-default` (OrcaRouter preferred; Cursor default se non raggiungibile) [sync:safe]

## [1.6.13] - 2026-09-15

### Changed

- Appreso da sessione: `/learn !` può scrivere `./ToDo.md` e docs locali (se necessario) — sintesi § Apprendimento [sync:safe]

## [1.6.12] - 2026-09-15

### Changed

- Deleghe: `a-b2b` = facade B2B; canone orchestra in `a-product` § Profilo B2B [sync:review]

## [1.6.11] - 2026-09-15

### Added

- Registry L1 `a-product` (orchestratore peer multi-step); Deleghe + agents + PROTOCOL [sync:safe]

## [1.6.10] - 2026-09-15

### Changed

- Appreso da sessione: Reason why in description + regole di ingaggio subagent [sync:safe]

## [1.6.9] - 2026-09-15

### Added

- Appreso da sessione: Comunicazione all'utente — scelte e ragionamenti in italiano chiaro, gergo tecnico minimo (prose verso l'umano) [sync:safe]

## [1.6.8] - 2026-09-15

### Added

- Appreso da sessione: mappa residui permanente → `./ToDo.md` in root repo (≠ progress append-only) [sync:safe]

## [1.6.7] - 2026-09-15

### Changed

- Appreso da sessione: manutenzione registry → allineare § Deleghe + `agents/a-agentzero.md` nello stesso slice; no PageSpeed su L1 seozoom [sync:safe]

## [1.6.6] - 2026-09-15

### Changed

- Deleghe L1 complete (13) + CWV/PageSpeed solo L2; companion `agents/a-agentzero.md` tabella/scaffold/perimetro allineati [sync:safe]
- Description L0: reason-why esplicita (protocollo/sync/sicurezza condivisi) [sync:safe]

## [1.6.5] - 2026-09-15

### Changed

- Appreso/ottimizza: registry L1 completo + legacy po/harness/uiux/enrichment [sync:safe]

## [1.6.4] - 2026-09-08

### Changed

- Scaffold § Git: commit staged-only quando UI elenca file ma index vuoto (lista autoritativa + `-f` se gitignored) [sync:safe]

## [1.6.3] - 2026-08-17

### Changed

- Scaffold: sezione Git per tracciare skill L2 (`git add -f`) quando `.cursor/` è in `.gitignore` [sync:safe]

## [1.6.2] - 2026-08-15

### Changed

- Appreso da sessione: `l1-from-proto` — CC BY-NC-SA / non-commercial = distillazione + attribution only, no redistribuzione pack [sync:safe]

## [1.6.1] - 2026-08-15

### Added

- Registry L1 `a-po`, `a-enrichment`: discovery file dati + elenco L1 [sync:safe]

## [1.6.0] - 2026-08-13

### Changed

- Registry L1 `a-b2b`: deploy-all, sync-agents, discovery, naming L2 `b2b-*` [sync:safe]

## [1.5.8] - 2026-08-13

### Changed

- `humanizer` L0 1.1.0: principio Never inject (togliere/affilare, non aggiungere voice/fatti) [sync:review]

## [1.5.7] - 2026-08-13

### Changed

- Appreso da sessione: `l1-from-proto` — multi-corpus, no-SPDX, override conflitti, no runtime-upstream; `docs/operativo` Ship L1 (anche bump) con tree sporco [sync:safe]

## [1.5.6] - 2026-08-07

### Added

- L1 `a-charts`: registry deploy/sync, discovery `.cursor/chart-styles/`, deleghe, naming L2 `charts-*` [sync:safe]

## [1.5.5] - 2026-08-03

### Changed

- `tono-di-voce` L0 1.0.2: voice-as-brand (brand file opzionale se skill voice è unica fonte) [sync:review]

## [1.5.4] - 2026-08-03

### Added

- `/sync <`: analisi L2 per generalizzazione L1/L0 (report only); reference `sync/references/l2-generalization.md`; sync skill 1.1.0 [sync:safe]

## [1.5.3] - 2026-08-03

### Added

- Multi-figlio L2: `role:` / `primary:`, risoluzione task→ruolo (AGENT-PROTOCOL) [sync:review]
- Agent companion sync dopo L2←L1 (extension-scaffold, agent-versioning) [sync:review]
- Template deleghe sibling + conflitto voice vs SEO (extension-template) [sync:safe]
- `/learn`: anti-grasso L2, promozione ≥2 progetti, brand vs voice skill [sync:review]
- L0 `tono-di-voce` 1.0.1: brand file vs skill voice [sync:review]

## [1.5.2] - 2026-07-28

### Changed

- Appreso da sessione: `l1-from-proto` esteso a corpus skill esterni (vendor gitignored + pin + update; adozione opt-in; no dump) [sync:safe]

## [1.5.1] - 2026-07-27

### Changed

- Appreso da sessione: `[sync:safe]` su comandi/deploy L0 → L1 allinea solo `extends-version` (nessun delta body) in `agent-versioning.md` + `sync/SKILL.md` [sync:safe]

## [1.5.0] - 2026-07-27

### Added

- Comandi Cursor L0 ereditabili in `commands/` (`version`, `document`, `review`, `improve`, `commit`) pubblicati in `~/.cursor/commands/` via deploy/`/sync !` [sync:safe]
- Report stato comandi L0 (`OK`/`MISSING`/`DRIFT`) e override vs inherit in `scripts/sync-agents.sh` [sync:safe]

## [1.4.1] - 2026-07-27

### Added

- Appreso da sessione: regola authorship L1 da proto-prompt (critica/estensione, non copia) in `references/l1-from-proto.md` [sync:safe]

## [1.4.0] - 2026-07-27

### Added

- Competenza L0 `po-interviewer` (engagement PO, anti-invention, cascade triage discovery) [sync:review]
- Discovery file dati per L1 `a-personas`, `a-jtbd`, `a-gherkin` (path product portabili) [sync:review]
- Target `/learn` per pipeline discovery in `consolidation-targets.md` [sync:safe]

## [1.3.1] - 2026-07-27

### Changed

- Appreso da sessione: file dati ≠ competenze; esempi L1-only SEO + illustrazioni; lista competenze a-illustrator in adozione opt-in [sync:safe]

## [1.3.0] - 2026-07-27

### Added

- Release minor protocollo competenze: L0 opzionale, asset operativi fuori da competencies, riuso cross-dominio on-demand, adozione opt-in (regole già in 1.2.1–1.2.2) [sync:safe]

## [1.2.2] - 2026-07-27

### Changed

- Appreso da sessione: baseline L0 competenze opzionale; asset operativi fuori da competencies; riuso cross-dominio on-demand [sync:safe]

## [1.2.1] - 2026-07-27

### Changed

- Appreso da sessione: adozione competenze opt-in per dominio; sync L1←L0 senza copiare moduli non pertinenti [sync:safe]

## [1.2.0] - 2026-07-27

### Added

- Competenze modulari path-based L0→L1→L2 (`kind: competency`): protocollo, risoluzione runtime, versionamento indipendente per id [sync:review]
- Baseline L0: `competencies/tono-di-voce`, `competencies/humanizer`, `competencies/italiano-locale` [sync:review]
- Script `agent-version.sh competency-chain` per confrontare versioni stessa competenza [sync:safe]
- Note in `agent-versioning.md` e `extension-scaffold.md` su override competenze L2 [sync:review]

## [1.1.2] - 2026-07-16

### Added

- Skill L0 [sync/SKILL.md](sync/SKILL.md): `/sync ?` (report) e `/sync !` (deploy-all + report versioni) [sync:safe]
- Script [scripts/sync-agents.sh](scripts/sync-agents.sh) e comando Cursor `.cursor/commands/sync.md` [sync:safe]
- Deploy: symlink top-level `~/.cursor/skills/sync` (come `learn`) [sync:safe]

## [1.1.1] - 2026-07-13

### Changed

- `learn/references/consolidation-targets.md`: target generici AgentFactory + pattern consumer, rimossi riferimenti a progetti specifici [sync:safe]

## [1.1.0] - 2026-07-13

### Added

- Skill L0 [learn/SKILL.md](learn/SKILL.md): `/learn ?` (riflessione sessione) e `/learn !` (consolidamento in skill) [sync:safe]
- Reference [learn/references/consolidation-targets.md](learn/references/consolidation-targets.md) [sync:safe]
- Sezione Apprendimento da sessione in SKILL.md e AGENT-PROTOCOL.md [sync:safe]

## [1.0.0] - 2026-07-13

### Added

- Versionamento semver e protocollo sync selettivo [sync:safe]
- Campo `version` nel frontmatter L0
- Reference [agent-versioning.md](references/agent-versioning.md) e script `scripts/agent-version.sh` [sync:safe]
- Sezione Versionamento in [AGENT-PROTOCOL.md](AGENT-PROTOCOL.md) [sync:safe]
