# Changelog — laya (System 1 Service)

## [2.5.5] - 2027-01-02

### Added

- §Fit + Calibrate, regola vincolante 8 «Onestà della misura» (promossa da OBS-043, scope `Progetto`, 1 prova, su conferma utente): la metrica onesta su gold set è il match grezzo — astensione onesta = miss in `escalate_system2`, silent miss (rec=`system1_direct` su gold che attende classe) = perdita; nessuna riqualifica sui gold, il silent miss torna in calibrazione via voti outcome.

## [2.5.4] - 2026-12-31

### Added

- **§Ambiente**: knob del canario `LAYA_CANARY_QUOTA`/`LAYA_BAKE_REVISION` in tabella + bullet «Canario a 3 braccia» (HT-083: attivo di default, inerte senza bake residente — X1).
- Nuova sezione «Dove scrivere una conoscenza (tassonomia docs/38)» (close condition HT-082).

## [2.5.3] - 2026-12-31

### Changed

- **§CLI/§MCP allineamento post-hal_laya (bump 596201e del 2026-12-31; header completato ora)**: la CLI canonica su questo host è `/var/www/hal_system1/router.py` (shim in radice che via runpy carica `services/laya/router.py`; emette l'eco `request_hash`, testata 2026-12-31); `/var/www/hal_laya/router.py` non esiste e `/var/www/hal_gateway/router.py` è il client HAL del protocollo (scarta l'hash dell'envelope `/systemone`, può andare in `abstain`: non usarlo per i flussi di voto). Setup MCP via `python3 /var/www/hal_system1/scripts/setup_zed_mcp.py` (unica copia presente; preserva lo stato `enabled` della UI). Stato 2026-12-31: il server `systemone` è `enabled: false` nelle settings Zed — CLI e script sono l'interfaccia primaria; il passo 1 di `/commit` (commit.md 1.4.3) forza la CLI `hal_system1`, quindi il caso «prefisso scelto via MCP» non si presenta più e il voto chiude via `auto_vote_commit.py --hash`.

## [2.5.2] - 2026-12-18

### Added

- **§Scala cognitiva (System 1.5, opt-in)** (HT-075): attivazione `VEGA_LADDER=1` sul facade, campo `vega` allegato ai verdetti senza cambio di raccomandazione, errore/timeout = astensione dichiarata. Documentati il budget `VEGA_LADDER_TIMEOUT` (6s nel compose, tarato su n=102 hop reali: p50 2,6s / p95 4,8s), la convergenza con la banda calibrata (in disaccordo prevale la banda, divergenza come dato) e l'osservazione dei report: `vega_routes` in telemetry-report (bucket + percentuali a costo zero, finestra predatata dichiarata) e `_vega_` in mcp-report (chiamate/errori/p50/p95 delle `vega_*` dal gateway).

## [2.5.1] - 2026-12-18

### Added

- **§Fit punto 7 — contratto producer → consumer** (`/learn !` sessione 2026-12-18, evidenza T-CONS1): quando cambia il payload di `fit_calibrate.py`, l'artefatto su disco resta firmato col vecchio producer e `laya_gate.py` lo respinge con `sha-mismatch` (banda statica dichiarata). La modifica del producer non è chiusa finché `check-calibration` non è verde sull'artefatto rigenerato; `benchmarks/` è gitignored, quindi lo ricorda solo il gate.

## [2.5.0] - 2026-12-18

### Added

- **Sezione «Fit + Calibrate»** (HT-070): il ciclo calibrazione scritto come contratto — Fit (produttore, `hal_system1/scripts/fit_calibrate.py`: artefatto `calibration-v<N>.json` con `T`/`fit_n`/`holdout_n`/`ece_*` per famiglia, CPU, mai fixture) separato da Calibrate (consumatore, `laya_gate.py`: `load_calibration` + `calibration_band`/`apply_calibration_band`, firma sha256 sul body senza metadati). Regole vincolanti documentate: direct solo se banda auto-consistente; review → escalate con set calibrato allegato (`calib_version`); mai fitare su righe usate per il fit; auto-voti `noul` fuori bande; artefatto assente/stale oltre `LAYA_CALIBRATION_MAX_AGE_DAYS` (14) → statico dichiarato.
- **Regola canone «_rebuild, not retrain_»** in `AGENTS.md`: i voti outcome giornalieri rigenerano l'artefatto, non i pesi — freeze dei profili e `LLM_EXTERNAL_MODE=0` restano; soglia review del commit non più numero fisso 0.40 ma banda calibrata con fallback statico documentato (`ROUTE_SELF_CONSISTENT` 0.4 / `ROUTE_FAST` 0.6 solo fallback).
- **Sezione «Ambiente (knob del servizio)»** (HT-032): tabella dei knob `LAYA_*` con posizione nel codice, default ed effetto (`SINGLE_FLIGHT`/`_WAIT`, `CACHE_HIT_SLIM`, `CACHE_NOTES_PILOT`/`_FAMILIES`, `DB_BUSY_MS`, `FIT_TABLE`), hot-load (restart per i knob, stamp-guardato per l'artefatto), mount compose 2026-12-13 (`/var/www/hal_state/laya/{data,benchmarks}` → `/app/host/...`) e riferimento alla carta completa `product/env-knobs.md` (audit T-4A7E2, 50 knob).

## [2.4.1] - 2026-12-14

### Fixed

- **Percorsi allineati all'assetto post-split** (LAYOUT.md Rev. 3, `/var/www/hal_system1`): il codice Laya vive in `/var/www/hal_laya` (repo source), `hal_system1` è solo control plane con anchor `_laya/` (gitignored; lo stdio MCP di Zed parte da `_laya/mcp_laya.py`), telemetria canonica in `/var/www/hal_state/laya/data/log.sqlite` (`LAYA_DB_PATH` esplicito). Sostituiti i riferimenti morti `hal_system1/router.py`, `hal_system1/laya_service.py`, `hal_system1/log.sqlite` nella nuova sezione «Dove vive Laya»; rimossa la menzione `HAL/router.py`. Porta bridge MCP `:9090`, inferenza `:8091`/`:8092` documentate.
- **`token_budget.py`**: i riferimenti `python3 scripts/token_budget.py` (relativi al vecchio repo laya) → `agents/a-agentzero/scripts/token_budget.py` (canone, come in calibrazione e nel protocollo `/commit`).
- `commands/laya.md` (1.1.1): CLI `/var/www/hal_system1/router.py` → `/var/www/hal_laya/router.py`, valido da qualsiasi cwd.

## [2.4.0] - 2026-12-12

### Added

- **Strategy E — Pre-calcolo dello stato (lato chiamante)** (HT-060): i contratti `laya_routing`/`laya_choice`/`laya_noul` richiedono date/età/conteggi già risolti in campi strutturati (`criteria`/`notes`/`params`), mai testo grezzo nel prompt. Evidenza hal_system1 rv17 (`raw_state_audit`): 18% dei prompt `noul` con stato grezzo (13258/73903), 7% decision-family (107/1487), 3% altre (9/348). Regola consumer `T-2C7D5`: nessun fix server-side — la correzione vive nella skill.

## [2.3.0] - 2026-12-09

### Added

- Gate di chiusura sessione sul token budget: la skill dichiara il rapporto S1:S2 ≥ 3:1 e richiama `token_budget.py report --gate` (a-agentzero 1.18.0) con `TOKEN_BUDGET_S1_S2_RATIO_MIN=3` — il budget dichiarato ora ha un test che dice «finito»: exit 1 su output oltre target, violazioni, o ratio sotto il dichiarato; verdetto teletramesso nell'evento `report`. Chiuso l'item 1 di `agents/ToDo.md` (finding `/impersonate kentbeck` 2026-11-08: «la report registra senza bocciare, nessun test dice finito»).

## [2.2.1] - 2026-12-01

### Changed

- Ridondanza gate/override risolta esplicitando i ruoli: autorità del verdetto solo nel gate canonico (`decision_family`, 2.2.0), `LAYA_FAMILY_ESCALATION_OVERRIDES` come politica di costo per confine — confermato solo `mcp_routing` in env (misure 2026-12-01: accuracy 37% piatta, top-2 25% → ranking inutile, saltare l'inferenza è il risparmio; calibrazione della famiglia in pausa per disegno). `mcp_choice` mai in override: voti attivi, decide il gate. Chiusa T-B4C91 su misura in `hal_system1`. [sync:safe]

## [2.2.0] - 2026-12-01

### Changed

- Gate decision_family: `decision_recommendation` accetta il flag `decision_family` (binding choice/routing: `mcp_laya`, `laya_service.smart_*`) e sopprime `accept_with_caution` a ogni k sotto `margin ≥ fast` — telemetria 2026-12-01 su 1.987 verdetti: accuracy piatta 36–41% a ogni banda di margine, prudenza 46–56% anche post self-consistency (moneta); `system1_direct` resta solo a `margin ≥ fast` (70%, n=10). Gateway `laya_service._verification_pass`/preflight contract: accetta solo la banda direct, astensione sotto `FAST_MARGIN` (k<CAP) senza seconda chiamata; import `ESCALATE_MARGIN` rimosso. Mirror `laya_gate.py` risincronizzato; 424 test hs1 + 484 gateway verdi. `noul` invariato (99,9%). [sync:safe]

## [2.1.0] - 2026-11-30

### Changed

- Tabella di delega rinfrescata sulla telemetria 2026-11-30 (~56k chiamate `laya_calls` + `system2_metrics` + hal_system2 `router_calls`): `noul` 99,9% (1528/1530) con reuse 93,7% a 2 ms; decision-family 37% (k=4 → 36%, top-2 coverage choice 49% / routing 25%); benchmark preflight 32/32 fallback con soglia `confidence`. Nuovo costo S1/S2 misurato nel header. [sync:safe]
- `LAYA_FAMILY_ESCALATION_OVERRIDES` è ora early-exit in `mcp_laya` (rv10, repo `hal_system1`): sulle famiglie forzate l'inferenza non viene proprio emessa (`passes=0`, nessun `request_hash` → calibrazione della famiglia in pausa finché l'override è attivo). Impostato `mcp_routing` in `~/.config/zed/settings.json` → `systemone.env` (riavvio Zed); `mcp_choice` NON in override: shortlist 49% ancora utile come filtro. 3 nuovi test in `FamilyOverrideToolTests`. [sync:safe]

### Added

- Protocollo triage: `noul` sempre prima di System 2 sulla richiesta grezza (se chiude lì, niente chiamata S2; log `s1_call` nel token budget). Protocollo shortlist→prompt S2: a k≥cap l'escalation porta a S2 la `shortlist` top-2 come insieme ridotto da valutare, non come verdetto. Branch dei runner benchmark canone `hal_system2` ora a margine (`LAYA_FAST_MARGIN`, default 0,5 = `laya_gate.FAST_MARGIN`; senza probabilities resta la regola `LAYA_MIN_CONFIDENCE`) — 7 test `test_benchmark_margin_gate.py`, suite hs2 867 passate. [sync:safe]

## [2.0.2] - 2026-11-28

### Added

- §Calibrazione: voto commit quando il prefisso arriva dal tool MCP `laya_choice` (request_hash proprio) — `auto_vote_commit.py --hash` è CLI-only e risponde no-vote; rimedio `laya_outcome(request_hash, expected=…)`. Evidenza: brainbeez release 0.13.2 (/learn ! #33, 2026-11-16; soglia ≥2 forzata su indicazione owner, AGG-11).

## [2.0.1] - 2026-11-22

### Added

- Tabella di delega, ❌: priorità delle scelte marcate `#human` su `system1_direct` a qualsiasi margine (l'indice umano vince; voto `/outcome` obbligatorio per la calibrazione). Evidenza: sessione Toth v0/HT-017 — choice hash `732433c1` A@0.868 direct, decisione umana C registrata `incorrect`.

## [2.0.0] - 2026-11-17

### Added

- **S1 Boundary hints**: `mcp_laya.BOUNDARY_RULES` inietta la regola di discriminate nelle istruzioni di entrambe le passate quando due label confusibili (skill↔docs, feat↔refactor, …) sono entrambe tra le opzioni — la confusion matrix delle verità esterne (docs→skill 20, refactor→feat 16, escludi→skill 10) è un confine definitorio, non di tono. [sync:safe]
- **S4 Verdetto end-to-end**: `laya_logger.update_verdict` persiste `recommendation`/`shortlist`/`passes`/`flipped` sulla riga di inferenza dal layer MCP (guard una-riga-un-verdetto, mai cache_hit, best-effort). Il DB misura ora il circuito S1→S2. [sync:safe]
- **S3 KPI copertura top-2**: `analyze_telemetry.top2_coverage` sulle verità esterne + soglia `SHORTLIST_COVERAGE_FLOOR=0,80` nei gate alert con hint `LAYA_FAMILY_ESCALATION_OVERRIDES` — misura al 2026-11-16: 30–36%, il presupposto «top-2 quasi sempre contenente» è falsificato. [sync:safe]
- **S5 Cache decision-family opt-in**: `LAYA_CACHE_NOTES_SIMILARITY` (default 0 = spento) + `LAYA_CACHE_NOTES_SCAN` abilitano il replay per similarità delle note con fingerprint questions identico; headroom stampato da `make telemetry`; righe `fresh` mai sorgente di replay. [sync:safe]
- **S2 Voto routing automatizzato**: `scripts/auto_vote_routing.py` (verità esterna = file modificato, `source='routing'`, mai bloccante) + `--source` su `auto_vote_commit.py` + protocollo `/commit` 1.2.0 passo 1 (glosse di confine) e passo 7 (voto routing). [sync:safe]
- **S7 A/B di modello**: `blind_eval` accetta `--model` e `--compare-models` (target `make blind-eval-models`, artefatto `blind-eval-model-ab.json`); telemetria report aggiunge le sezioni coverage/headroom. [sync:safe]

## [1.13.0] - 2026-11-16

### Added

- Bullet «A/B preliminare middleware» + capability `make expand-ab-probe` (nodo ab1, T-9A4F7 metà d'impatto): runner `scripts/expand_ab_probe.py` — candidati dal corpus congelato giudicati con la regola reale di `laya_service._expand_vague_prompt` (single-source, i non-innescati non costano nulla), bracci OFF/ON via `POST /systemone` single-pass con ON via System 2; flip_rate 0,35 e medio |Δmargin| 0,33 alla prima run reale (434 candidati, 40 innescati, 2026-11-16). Esiti onesti 2/3 mai green silenziosi; dichiarazione IMPATTO-non-accuracy nel report; artefatto `benchmarks/expand-ab-latest.json` consumabile dal gate T-A57AA. 15 contratti fixture-driven senza servizio né GPU. [sync:safe]

## [1.12.0] - 2026-11-16

### Added

- Bullet «Blind-eval» + capability `make blind-eval` (nodo h4h, metà ingegneristica di T-08CA8): runner `scripts/blind_eval.py` su set umano `benchmarks/blind-set.jsonl` via `POST /systemone`, soglia mean(1/k)+ε importata da `analyze_telemetry` (single-source), esiti onesti (NOT-MEASURED senza set / exit 2 schema / exit 1 sotto soglia), artefatto `benchmarks/blind-eval-latest.json` preposto al gate T-A57AA. 14 contratti fixture-driven senza servizio né GPU. L'authoring dei ≥50 casi resta umano: fino ad allora il gate misura nulla, dichiarandolo. [sync:safe]

## [1.11.0] - 2026-11-15

### Added

- Provenienza A/B `_expand_vague_prompt` (T-9A4F7): i client annotano `meta.expanded` sulle richieste espanse, strip-meta server-side mantiene il norm-hash identico, `make telemetry-report` stampa i delta di verdetto per braccio. Dato utile dal deploy 2026-11-15 (al report odierno: nessuna riga espansa — maturazione in corso).
- Loop voti commit LIVE in produzione (T-33B98): step 7 del protocollo `/commit` + `scripts/auto_vote_commit.py` (`source='commit'`, voto cieco `--expected`, best-effort mai bloccante)attivo dal re-deploy 2026-11-15 con guard di prelazione `_vote_guard` in `laya_logger`; coverage 4,0% al primo report — la finestra del gate temporale (recheck ~2026-11-23) riparte da oggi.
- Bullet «Qualità dei voti» (T-6C1B2): `outcome_source` separa accuracy (verità esterne `explicit|commit`) e agreement (`implicit_s2`); i voti legacy escono dalla calibrazione.

### Changed

- Release 1.11.0 taglia lo stack rv9+3 (working tree dal 2026-11-09): gate shortlist k≥4 + prelazione voti + meta A/B + steward gate `make ready-for-review`; MAKE_EXIT 0 osservato 2026-11-15 (302 test + 78 mcp, check-paths/check-secrets clean). [sync:safe]

## [1.10.1] - 2026-11-09

### Added

- Bullet «Runtime container = py3.10» in Diagnosi rapida: i fix UP/lint dell'editor (target ≥3.11) non possono introdurre `datetime.UTC` nel container (3.10.12) — alias `_UTC` con `# noqa: UP017` su riga singola; `removesuffix` ok (3.9+). Appreso dal ciclo «fix errors and warnings» post-T-73140 (8 warning UP017/RUF100 da formatter che spezzava i noqa). [sync:safe]

## [1.10.0] - 2026-11-09

### Added

- Inversione di ruolo k≥4 (T-73140, ok PO 2026-11-09): a `k >= DIRECT_CAP_OPTIONS` System 1 non decide — il payload (MCP `_run_decision` e verdetto CLI `smart_choice`/`smart_route`) porta il campo autoritativo `shortlist` top-2 ordinato con probabilità (tie-break per nome, `laya_gate.top_shortlist`) e la raccomandazione è sempre `escalate_system2` (banda `accept_with_caution` soppressa per quella famiglia); `selected`/`choice` restano per compatibilità come testa deprecata della shortlist. Descrizioni tool MCP e bullet gate/«Campi» aggiornati. Sotto il cap comportamento identico.

## [1.9.1] - 2026-11-09

### Changed

- Bullet «Calibrazione»: unica eccezione al guard una-inferenza-un-voto — il voto post-commit `source='commit'` (verità esterna oggettiva, ok steward T-33B98 2026-11-09) sostituisce al massimo una volta un voto di autorità minore; per `laya_routing` il canale accetta `expected` = file/bersaglio realmente modificato. Nessun cambio di contratto sulle risposte. [sync:safe]

## [1.9.0] - 2026-11-09

### Added

- `laya_protocol.py` sorgente unico del protocollo choice: decoro `**choice**` e trim-set del matcher sono ora un contratto unico (la shape server e il parsing engine non possono divergere per convenzione); `laya_service`/`server` delegano via re-export — nessun cambio di payload per i consumatori
- `LAYA_K2_CPU` (default `0`): seam di backend per domande binarie k=2 → CPU (GPU riservata a k≥3); lato consumatore il contratto non cambia, può cambiare la latenza solo quando l'operatore accende il flag dopo il gate umano (benchmark + parity ≥20 casi); con flag on e CPU non inizializzata: `500 {"error": "cpu backend not initialized…"}` strutturato

### Changed

- Refactor interno senza impatto sui contratti: `smart_choice`/`smart_route` orchestrator ≤40 righe + seam testabili (rv9 r3), test HTTP-driven su `_Probe` invece di bypass del costruttore (rv9 r1) [sync:safe]

## [1.8.0] - 2026-11-05

### Changed

- Gate rv7 c1: con k≥4 `system1_direct` non è mai emesso (revocata l'eccezione ensemble `top1 ≥ LAYA_DIRECT_MIN_TOP1` del 1.7.x — decision-family votata 37% anche a margin≥0,6); il secondo pass viaggia con `fresh=true` e istruzioni canoniche (hash norm identico), campo `flipped` quando i pass divergono
- Voto cieco rv8 (c10/R2): `laya_outcome` accetta `expected` in alternativa mutuamente esclusiva a `outcome` (match calcolato server-side, `400` su conflitto)
- Campi rv7/rv8 nel payload: `degraded_context` (contesto tagliato/compresso visibile), `calibrated_confidence` (accuracy empirica famiglia×banda dalla tabella `--write-table`, env `LAYA_CALIBRATION_TABLE`, fallback null); risposte cache-hit del servizio: `retried`
- `LAYA_FAMILY_ESCALATION_OVERRIDES`: override env live per forzare escalate_system2 su famiglie scelte (C1 parziale, versione completa con il blind set)
- allineati README (contratti, target make rv8) e docs/27 (runbook telemetria) [sync:safe]

## [1.7.2] - 2026-10-31

### Changed

- Trasporto L2 per il voto implicito: `_read_completion` legge gli SSE frame-by-frame fino a `[DONE]`/`finish_reason` (l'orchestratore :8910 non chiude il socket dopo la risposta → `response.read()`Whole-body andava in timeout); validato live end-to-end: verdetto S2 registrato come outcome sulla riga d'inferenza (`smart_option` `incorrect`/`correction`).

## [1.7.1] - 2026-10-31

### Added

- `laya_gate.py`: modulo canonico delle soglie e degli helper k-aware del gate — il gateway lo importa via symlink, CLI/tool/gateway condividono per costruzione le stesse soglie (niente più mirror manuale).
- Sezione «votes by family» in `scripts/analyze_telemetry.py` (`make telemetry`): i verdetti calibrati sono raggruppati `noul` vs `decision-family` vs `other` — è l'accettazione della P1 di monitoraggio del gate (decision-family ≥ 20/settimana).
- Voto implicito configurabile end-to-end: `SYSTEM2_URL`/`SYSTEM2_MODEL` in `hal_system1/.env` puntano l'orchestratore locale e `_extract_completion_text` tollera risposte JSON e SSE (`chat.completion.chunk`).

## [1.7.0] - 2026-10-31

### Added

- Gate k-aware sulla Strategy C: `system1_direct` con k≥4 richiede ensemble `top1 ≥ LAYA_DIRECT_MIN_TOP1` (0.8) e self-consistency forzata — misura telemetrica (a k=4 solo 5% dei primi pass ha top1≥0,8); mirror applicato anche al client gateway (`hal_gateway/laya_service.py`, astensione `low_margin` invece di verdetto inaffidabile).
- § Tabella di delega verde/giallo/rossa derivata dai dati `laya_calls` 2026-10-11→30 e dal benchmark S1/S2.

### Changed

- Strategy C: la soglia non è più la `confidence` entropica (inaffidabile: media 0,34 con top1 0,79 a k=2) ma `margin`/`top1_prob`; `router.py routing/choice --json` espone `margin`, `top1_prob`, `recommendation`, `passes`, `request_hash`.
- Voto implicito System 2: l'escalation di `smart_choice`/`smart_route` registra l'esito L2 su `/outcome` (`LAYA_IMPLICIT_VOTES=0` disattiva); `record_outcome` non sovrascrive verdetti esistenti (una inferenza = un voto).

## [1.5.1] - 2026-10-30

### Changed

- Comando canonico `commands/laya.md`: aggiunto frontmatter `version: 1.0.1` (convenzione dei comandi L0), fix dei path `router.py` (`/var/www/HAL` → `/var/www/hal_system1`) e formattazione code-fence; wrapper `.agents/skills/laya-cmd` rigenerato via `link-workspace-skills.sh` [sync:safe]

## [Unreleased]

### Added

- Protocollo Token Budget: strategie A-D formalizzate con telemetria integrata. Strategy A (multi-question anchoring), B (semantic pacing ≤5 opzioni), C (confidence-based routing con escalation automatica), D (attachment filtering). Tracciamento chiamate System1/System2 in `events/token-budget.jsonl`.

## [1.6.0] - 2026-10-30

### Added

- § MCP: tool `laya_outcome` (verdetto `correct|incorrect` + `correction` su `POST /outcome`, Bearer) e eco `request_hash` su `/predict` lato server → ciclo di calibrazione chiuso anche per routing/choice da Zed (cache-hit saltate: una inferenza = un voto). Gate `make test` (suite completa) accanto a `make mcp-test`. [sync:safe]

### Changed

- (a) Rientro di `noul` in inferenza GPU: rimossa la esclusione `noul_gpu_excluded` da `server.py` — i picchi 3–30 s erano eccezioni da GPU contesa (mediana ~2 s); il budget di latenza ora vive nel client/tool (`LAYA_TIMEOUT`, `LAYA_NOUL_TIMEOUT`, retry-once MCP), non nel server. [sync:safe]

## [1.5.0] - 2026-10-29

### Added

- § «Uso via Zed MCP tool»: Laya come context server MCP per Zed — `mcp_laya.py` (JSON-RPC stdio senza dipendenze, wrapper di `laya_service.py` + `POST /systemone`) espone i 7 tool `laya_routing|choice|score|confidence|context|noul|health`; le decisioni restituiscono `selected`/`margin`/`probabilities` e `recommendation` (`system1_direct`|`accept_with_caution`|`escalate_system2`, Strategy C delegata all'agente System 2), `noul` ecoeggia `request_hash` per `/outcome`. DNS fisso `laya.local` (mai IP), `LAYA_NOUL_TIMEOUT=15` s (picchi 3–30 s = eccezioni), Strategy B applicata al confine, diagnostica su stderr e protocollo solo su stdout. Setup idempotente: `scripts/setup_zed_mcp.py` (merge JSONC-aware + backup). Gate: `make mcp-test`. Appreso da sessione MCP Zed 2026-10-29 [sync:safe]

## [1.4.3] - 2026-10-29

### Added

- § Diagnosi rapida — ABSTAIN: contratto degli endpoint (`/v1/predict` nativo/shorthand con auth vs `POST /systemone` per i task senza auth, `{task_type,text,params}` → `{result:{choice,confidence,probabilities},request_hash}`), by-pass onesto di `score` (`score_not_discriminative` — mai fabricare), log canonico `/var/www/hal_system1/log.sqlite` (in HAL `/var/www/laya/log.sqlite` è una directory vuota), escalation con `confidence < 0.3` su etichette tecniche IT inaffidabili. Appreso da sessione fix laya_service 2026-10-29 [sync:safe]

## [1.4.2] - 2026-10-29

### Fixed

- Percorso comando `/laya`: `/var/www/HAL/router.py` → `/var/www/hal_system1/router.py` (path morto: l'agente eseguiva un file inesistente e riportava «ABSTAIN — servizio non raggiungibile» anche con laya-gpu sano su 8091). Allineati `product/adapters/commands/laya.md` (sorgente), `.agents/commands/laya.md`, `.zed/prompts/laya.md`, `commands/laya.md` e `laya-cmd/SKILL.md` (1.0.1). [sync:safe]

### Added

- Nuova § «Diagnosi rapida — ABSTAIN / GPU» in `SKILL.md`: pre-claim di servizio giù (path canonico + `/health` + `docker ps`), semantica `Broken pipe` = client-timeout, check GPU a 4 livelli (env, boot log, `allocated_gb` in `/health`, util `nvidia-smi` sotto carico). Appreso da sessione diagnosi ABSTAIN 2026-10-29 [sync:safe]

## [1.3.0] - 2026-10-21

### Added

- Protocollo Token Budget: strategie A-D formalizzate con telemetria integrata. Strategy A (multi-question anchoring), B (semantic pacing ≤5 opzioni), C (confidence-based routing con escalation automatica), D (attachment filtering). Tracciamento chiamate System1/System2 in `events/token-budget.jsonl`.

## [1.2.1] - previous

### Changed

- Versione corrente prima delle ottimizzazioni token budget.
