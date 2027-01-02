---
name: laya
version: 2.5.5
description: >-
  Reason why: senza un modello System 1 veloce e a basso costo per routing, scelte discrete, scoring euristico, stima di confidenza e chiarezza del contesto, l'agente spreca ragionamento su decisioni preliminari. Interfaccia per Laya System 1: routing di categorie, choice tra opzioni, score euristico di rischio o aderenza, confidence 0-100%, context 0-100%, noul. Invocabile via CLI `python3 router.py` (interfaccia primaria; su questo host `/var/www/hal_system1/router.py`), modulo Python router o come tool MCP in Zed (`mcp_laya.py`, server `systemone` — attualmente disattivato).
---

# Laya — System 1 Service

Skill per l'interazione con **Laya**, il modello **System 1** integrato in HAL.

## Dove vive Laya (assetto 2026-12-14)

- `/var/www/hal_laya` — repo **SOURCE** (clone puro di carlo-tara/laya; aggiornamento `git -C /var/www/hal_laya pull`): `router.py`, `laya_service.py`, `mcp_laya.py`, `scripts/`.
- `/var/www/hal_system1` — **control plane**: `docker-compose.yml` reale (build context → hal_laya); lo stdio MCP di Zed parte dall'anchor di compatibilità `/var/www/hal_system1/_laya/mcp_laya.py` (→ repo). La radice di hal_system1 non contiene più il codice laya; gli anchor (`scripts/`, `tests/`, `AGENTS.md` → `_laya/*`) sono gitignored.
- `/var/www/hal_state/laya/` — **stato runtime**: telemetria `data/log.sqlite` (env `LAYA_DB_PATH` esplicito), `logs/`, `benchmarks/`.
- Porte: bridge MCP `:9090` (DNS `laya.local`), inferenza `:8091` GPU / `:8092` CPU.

Dove vedi `python3 router.py` senza path, su questo host la CLI che funziona ed emette l'eco `request_hash` è `/var/www/hal_system1/router.py` (shim in radice che via runpy carica il modulo reale del layer, `services/laya/router.py`; testato 2026-12-31). Fratellastri: `/var/www/hal_gateway/router.py` è il client HAL del protocollo (GlobalLayaHandler) — funziona ma scarta l'hash dell'envelope `/systemone` e può andare in `abstain`, non usarlo per i flussi che chiudono il loop di calibrazione (voto); `/var/www/hal_laya/router.py` non esiste (nel repo source c'è `laya/router.py`, non autonomo: import relativi). Il passo 1 di `/commit` (`commit.md` 1.4.3) forza ora la CLI `hal_system1`.

## Architettura Cognitiva HAL

HAL adotta una separazione rigorosa a due livelli:

1. **System 1 (Laya)**:
   - Modello veloce, reattivo, a basso costo e ad alta efficienza.
   - Compiti: categorizzazione iniziale, instradamento (routing), scelta discreta tra percorsi equivalenti (choice), attribuzione di punteggio euristico (score), pre-elaborazione (noul).
   - Invocazione: via CLI (`python3 router.py ...`, repo `/var/www/hal_laya`) o importando `router` in Python.

2. **System 2 (Agente / Active Reasoning Model)**:
   - Modello di ragionamento ad alta capacità (es. Gemini / Claude / GPT) attivo in Zed / Cursor.
   - Compiti: pianificazione strategica, comprensione profonda del codice, scrittura e modifica file, refactoring, esecuzione test, verifica semantica.

---

## Quando consultare Laya (System 1)

L'agente deve consultare Laya ogni volta che si presenta un compito preliminare di:

- **Triage e Routing**: assegnare un file, una richiesta o un problema a una categoria/rotta (`python3 router.py routing "..." --routes ...`).
- **Scelta discreta**: scegliere tra un set definito di opzioni o strategie operative (`python3 router.py choice "..." --options ...`).
- **Valutazione di rischio o aderenza**: ottenere uno score 0-1 rispetto a un criterio specifico (`python3 router.py score "..." --criteria ...`).
- **Valutazione di confidenza**: stimare la confidenza (0-100%) di una risposta a un quesito o dato (`python3 router.py confidence "..."`).
- **Valutazione del contesto**: stimare la chiarezza e completezza (0-100%) del contesto fornito (`python3 router.py context "..."`).
- **Pre-filtro**: ridurre opzioni prima di una pianificazione approfondita di System 2.

## Quando NON usare Laya (riservato a System 2)

- Modifica, generazione o refactoring del codice.
- Creazione o manipolazione di file nel workspace.
- Esecuzione ed interpretazione di test suite o verifiche deterministiche (`make test-unit`, `check-parity`, ecc.).
- Decisioni architetturali vincolanti che richiedono piena coerenza di contesto.

---

## Tabella di delega — cosa può chiudere System 1

Derivata dalla telemetria 2026-10-11→30 (`laya_calls`, esiti calibrati, benchmark S1/S2 su coding/math/reasoning/source/translation), **rinfrescata 2026-11-30 su ~56k chiamate**: `noul` 99,9% (1528/1530 voti) con reuse 93,7% a 2 ms e p50 fresh 408 ms; decision-family 37% (k=4 → 36%; top-2 coverage `mcp_choice` 49%, `mcp_routing` 25%); preflight benchmark con soglia `confidence`: 32/32 fallback (segnale entropico, mai margin). Costo S1: 0 € (GPU locale), ~2 ms in cache / ~0,4 s p50 in inferenza, contro 2,5–300 s e ~2–3k token per chiamata di System 2 (router_calls + `system2_metrics`).

**✅ Verde — delega con esecuzione diretta**

- `noul` / pre-filter di intent sulle richieste grezze degli agenti (1528/1530 outcome `correct` al 2026-11-30; reuse 93,7% a ~2 ms).
- **Protocollo triage (default, 2026-11-30)**: ogni richiesta dell'agente passa da `laya_noul`/`noul` PRIMA di System 2; se il verdetto chiude lì la chiamata S2 (~2–3k token, ≥2,5 s) non va fatta e si registra `s1_call` nel token budget.
- Choice binaria/ternaria (k≤3) con `margin ≥ 0.5` — dal 2026-12-01 è l'unica via accept delle decision-family (caution soppressa, sotto).
- Preflight di workflow: proposta task_family/contract, normalizzazione, attachment filtering (Strategy D) — family_confidence 0,97–0,9999 su coding/translation.
- Ripetizioni in cache di verdetti già visti (sub-5 ms, zero token).

**⚠️ Giallo — solo con gate, mai diretto al primo pass**

- Choice 4–5 opzioni (k≥4): mai `system1_direct` e mai `accept_with_caution` (cap rv7 + T-73140) — shortlist top-2 e decide S2. Dal 2026-12-01 il flag `decision_family` estende la soppressione della caution anche a k≤3 sotto `margin ≥ 0.5`: la banda intermediaria vale 46–56% (moneta) anche post self-consistency (telemetria 1.987 verdetti).
- Stime `confidence`/`context`: campioni di esito ancora esigui — segnale debole, mai prova.

**❌ Rosso — resta su System 2**

- Routing su etichette tecniche italiane con ≥5 rotte: 48% dei verdetti sotto `confidence` 0,3 e input troncati nel 33% dei casi. Dal 2026-11-30 l'override `LAYA_FAMILY_ESCALATION_OVERRIDES=mcp_routing` (env del processo MCP) è attivo: la famiglia non viene più inferita del tutto — copertura top-2 25%, il ranking non filtra nulla per S2; rimuoverla dall'env riapre il flusso di voti/calibrazione.
- `score`/rischio: non discriminativo (bypass documentato `NON_DISCRIMINATIVE_TASKS`).
- Matematica e ragionamento numerico: preflight conf 0,062.
- Per contratto: codice, file, test, decisioni architetturali vincolanti.
- Scelte di merito marcate `#human` (ToDo/slice/plan): il tag vince su
  `system1_direct` a qualsiasi margine — Laya ordina, l'umano decide; vota
  sempre l'esito via `/outcome` (evidenza 2026-11-22: choice `732433c1…`
  A@0.868 direct → umano scelse C, outcome `incorrect` registrato in `a11571c`).

## Interfaccia CLI

L'interfaccia principale da terminale è `python3 router.py` (da `/var/www/hal_laya`):

```bash
# 1. Routing
python3 router.py routing "<testo>" --routes "<rotta1>, <rotta2>, <rotta3>"
# con output JSON:
python3 router.py routing "<testo>" --routes "<rotta1>, <rotta2>" --json

# 2. Scelta discreta (Choice)
python3 router.py choice "<prompt o domanda>" --options "<opzione1>, <opzione2>"
python3 router.py choice "<prompt>" --options "<opzione1>, <opzione2>" --json
# routing/choice --json espone il gate: margin, top1_prob, recommendation, passes, request_hash

# 3. Score euristico
python3 router.py score "<testo da valutare>" --criteria "<criterio>"
python3 router.py score "<testo>" --criteria "<criterio>" --json

# 4. Confidenza (0-100%)
python3 router.py confidence "<testo o domanda>"
python3 router.py confidence "<testo o domanda>" --json

# 5. Contesto (0-100%)
python3 router.py context "<testo o contesto>"
python3 router.py context "<testo o contesto>" --json

# 6. Noul
python3 router.py noul "<testo>"
```

## Uso via Zed MCP tool

Oltre alla CLI, Laya è esposta in Zed come **context server MCP**: `mcp_laya.py` (server JSON-RPC stdio senza dipendenze, wrapper di `laya_service.py` per i task su `/predict` e di `POST /systemone` per `noul`). Setup idempotente in `~/.config/zed/settings.json` via `python3 /var/www/hal_system1/scripts/setup_zed_mcp.py` (unica copia presente; preserva lo stato `enabled` della UI) (parser JSONC-aware, backup one-shot `settings.json.bak-laya`). **Stato 2026-12-31: il server `systemone` è `enabled: false` nelle settings Zed — i tool MCP laya non sono nella superficie degli agenti; CLI e script sono l'interfaccia primaria.** L'interfaccia qui sotto resta documentata per quando il server sarà riattivato.

- **Endpoint**: sempre DNS `laya.local` (env `LAYA_URL`, default nel codice), mai IP nudi.
- **Tool**: `laya_routing`, `laya_choice`, `laya_score`, `laya_confidence`, `laya_context`, `laya_noul`, `laya_outcome`, `laya_health`.
- **Esito decisioni** (`laya_routing` / `laya_choice`): `selected`, `margin`, `probabilities` e `recommendation` — `system1_direct` | `accept_with_caution` | `escalate_system2`. L'escalation (Strategy C) è decisione dell'agente System 2 che chiama: il tool non consulta mai L2 internamente.
- **`laya_noul`**: path GPU canonico `POST /systemone` `{task_type,text,params}`; budget proprio `LAYA_NOUL_TIMEOUT` (default 15 s vs media ~2 s; picchi 3–30 s da GPU contesa = eccezioni → su timeout retry una volta, poi escalate). Restituisce anche `request_hash` per la calibrazione via `/outcome`.
- **Calibrazione**: `laya_routing`/`laya_choice` (via eco `request_hash` ora presente anche su `/predict`) e `laya_noul` restituiscono `request_hash`; `laya_outcome` registra il verdetto `correct|incorrect` (+ `correction` opzionale) **oppure** il voto cieco `expected` (rv8: il server calcola `correct|incorrect` dal confronto con la scelta archiviata ed è mutuamente esclusivo con `outcome`, `400` su conflitto) su `POST /outcome` con Bearer. Il server salta le righe cache-hit e non sovrascrive righe già votate: una inferenza = un voto. Unica eccezione (T-33B98, gate steward risolto con ok esplicito 2026-11-09): il voto-a-verità-esterna `source='commit'` emesso dal protocollo `/commit` dopo commit riuscito sostituisce al più una volta un voto di autorità minore (implicit_s2/explicit/legacy), mai un altro commit. Per `laya_routing` la verità esterna è il file/bersaglio realmente modificato dopo la decisione: dal 2.0.0 il voto è automatizzato da `scripts/auto_vote_routing.py` (`source='routing'`, verità esterna come commit, provenienza distinta nel report; il flusso manuale via `laya_outcome(expected=<target>)` resta valido). **Qualità dei voti** (T-6C1B2): colonna `outcome_source` (`explicit|implicit_s2|commit|routing`, NULL=legacy) separa l'accuracy (sole verità esterne) dall'accordo S1↔S2 nei report per famiglia; le cifre storiche (es. «decision-family 37%») sono legacy ed escluse dalla calibrazione. **Commit con prefisso scelto via MCP (evidenza singola — soglia ≥2 forzata su indicazione owner 2026-11-28, AGG-11):** quando la scelta del prefisso arriva dal tool `laya_choice` (che ecoa `request_hash`) e non dalla CLI `router.py`, `auto_vote_commit.py --hash` risponde no-vote (l'hash atteso è quello CLI): il voto cieco si registra con `laya_outcome(request_hash, expected=<prefisso scritto>)` — il server calcola `correct|incorrect` dal confronto e una inferenza resta un voto (osservato updated=1, brainbeez release 0.13.2). **Allineamento 2026-12-31:** con `systemone` disattivato e il passo 1 di `/commit` forzato sulla CLI (`commit.md` 1.4.3), questo caso non si presenta più: il voto chiude via `auto_vote_commit.py --hash` con l'eco della CLI.
- **Gate k-aware (rv7 c1, revoca v1.7.0; inversione T-73140, ok PO 2026-11-09; decision_family 2026-12-01)**: il binding choice/routing passa `decision_family=True` a `decision_recommendation` e la banda `accept_with_caution` è soppressa a ogni k (direct solo a `margin ≥ fast`, 70% n=10 — unica banda sopra il caso); il noul (99,9%, 1.601 verdetti) mantiene il ladder storico: con k≥4 `system1_direct` **e** `accept_with_caution` non sono mai emessi — System 1 non è un decisore su quelle famiglie: ordina (campo `shortlist` top-2 con probabilità, `laya_gate.top_shortlist`) e la selezione finale è sempre System 2; `selected`/`choice` restano per compatibilità come testa deprecata della shortlist. `laya_routing`/`laya_choice` forzano il secondo pass (`fresh=true`, istruzioni canoniche ⇒ `request_hash` norm identico) e lo dichiarano in `notes` con `flipped` se i due pass divergono. `LAYA_FAMILY_ESCALATION_OVERRIDES` (liste di famiglie, lettura env live) forza `escalate_system2` senza toccare codice; dal 2026-11-30 (rv10) su famiglia forzata `mcp_laya` **salta del tutto l'inferenza** (`passes=0`, `selected=null`, nessun `request_hash` → niente voti per quella famiglia finché l'override è attivo). **Ruoli risolti 2026-12-01 (T-B4C91 chiusa su misura)**: l'autorità del verdetto vive solo nel gate canonico (`decision_family`); l'override è politica di costo per confine, impostata SOLO su `mcp_routing` in `~/.config/zed/settings.json` → `mcp-servers.systemone.env` — misura: accuracy piatta 37% e copertura top-2 25%, il ranking non filtra nulla per S2, quindi saltare l'inferenza è il risparmio e la calibrazione della famiglia resta in pausa per disegno, non per incidente. `mcp_choice` non è mai stato in override: i suoi voti scorrono e il gate decide (direct ≥ `fast`, prudenza abolita).
- **Protocollo shortlist → prompt S2 (2026-11-30)**: a k≥cap con `recommendation=escalate_system2`, l'agente include la `shortlist` top-2 (opzione+probabilità) nel prompt di System 2 come insieme ridotto da valutare — non come verdetto. Su `mcp_choice` (coverage 49%) è un filtro utile; dove la copertura è sotto ~1/3 (es. `mcp_routing`, 25%) vale l'override, non il ranking.
- **Voto implicito System 2**: l'escalation di `smart_choice`/`smart_route` (CLI/gateway) registra il verdetto L2 come outcome sulla riga del primo pass via `/outcome` (`LAYA_IMPLICIT_VOTES=0` disattiva).
- **Strategy B al confine**: >5 opzioni → errore con hint di raggruppamento; 5 opzioni → truncation diversificata a 4 con nota; label >30 caratteri → warning.
- **Campi rv7/rv8 nel payload**: `degraded_context` (true quando `usage.truncated`/`state_tokens_dropped` — verdetto computato su contesto ridotto), `calibrated_confidence` (accuracy empirica per famiglia×banda dalla tabella di `make telemetry-report ARGS=--write-table`, `LAYA_CALIBRATION_TABLE`; `null` se tabella assente o voti insufficienti — la grezza resta nel campo `margin`/`probabilities`), `flipped` (solo a 2 pass), `shortlist` (k≥4: top-2 ordinata, campo autoritativo per S2 — T-73140). Le risposte cache-hit del servizio espongono `retried`; i corpi freschi riportano il `model` richiesto (rv8 f2).
- **Igiene stdio**: stdout trasporta solo frame JSON-RPC; i warning di `laya_service` vanno su stderr. Su errore di qualsiasi tool, chiamare `laya_health` prima di dichiarare disservizio (Diagnosi ABSTAIN).
- **Gate**: `make mcp-test` (unit tool + setup JSONC + contratto di questa sezione); suite completa del servizio con `make test`.
- **Blind-eval (h4h, 1.12.0)**: `make blind-eval` esegue il set umano congelato `benchmarks/blind-set.jsonl` (famiglie `commit-type`/`routing`, casi `{id, family, text, options, expected, verified_by, frozen_at}`) sul percorso prod `POST /systemone` e giudica per famiglia con la stessa soglia random+ε dei gate alert (costanti importate da `analyze_telemetry`, mai duplicate). Esito onesto: set assente = `NOT-MEASURED` exit 0 (mai green silenzioso), schema invalido exit 2, famiglia sotto soglia con n≥ALERT_MIN_N exit 1. Artefatto `benchmarks/blind-eval-latest.json` = input del prossimo gate auto-regolante (T-A57AA). Finché il set non è authorato, il comando è pronto ma non misura.
- **A/B preliminare middleware (ab1, 1.13.0)**: `make expand-ab-probe` replaya la superficie di innesco reale del corpus congelato (`s1-corpus.jsonl`, regola NON duplicata: metodo importato da `laya_service`) e confronta i bracci OFF/ON con un singolo pass `/systemone` (ON via System 2; senza S1 o S2 = exit 2 dichiarato, corpus assente = 3): prima run 2026-11-16 su 434 candidati → 40 innescati, **flip_rate 0,35** e medio |Δmargin| 0,33 — il middleware NON è inerte sui prompt vaghi. Numero di IMPATTO, non accuracy (la verità esterna resta il gate prod `meta.expanded`, T-9A4F7); artefatto `benchmarks/expand-ab-latest.json`.
- **Boundary hints (S1, 2.0.0)**: la confusion matrix delle verità esterne (2026-11-16: `docs→skill` 20, `refactor→feat` 16, `escludi→skill` 10) è un problema di confini definitori, non di tono. Quando due label confusibili sono entrambe tra le opzioni, `mcp_laya` inietta nelle istruzioni la regola di discriminate della coppia (`BOUNDARY_RULES`, entrambe le passate) e lo dichiara in `notes`; la glossa `label: gloss` del chiamante resta il criterio primario. Le coppie note: skill↔docs, skill↔escludi, skill↔ToDo, feat↔refactor, feat↔fix, feat↔docs, refactor↔docs, refactor↔fix, chore↔fix, chore↔docs.
- **Verdetto persistito end-to-end (S4, 2.0.0)**: dopo ogni `laya_routing`/`laya_choice` il layer MCP scrive `recommendation`, `shortlist`, `passes`, `flipped` sulla riga di inferenza (`laya_logger.update_verdict`, guard una-riga-un-verdetto, mai sulle cache_hit, best-effort: un errore di telemetria non rompe il tool). Il DB ora può misurare se la raccomandazione Strategy C viene accettata: `make telemetry-report` stampa anche la copertura, senza cui il circuito S1→S2 era invisibile.
- **KPI top-2 coverage (S3, 2.0.0)**: a k≥cap il prodotto autoritativo di S1 è il ranking, non la scelta — il KPI onesto della famiglia è la **copertura top-2** sulle verità esterne (`analyze_telemetry.top2_coverage`), non l'accuracy top-1. Sotto `SHORTLIST_COVERAGE_FLOOR` (0,80) il gate giallo suggerisce `LAYA_FAMILY_ESCALATION_OVERRIDES` e set di opzioni più stretti; la misura al 2026-11-16 era 30–36% (il presupposto «top-2 quasi sempre contenente» è falsificato dai dati).
- **Cache decision-family (S5, 2.0.0)**: headroom misurato da `make telemetry` (call `noul` reuse 91,8% vs decision-family 1,4%); replay opt-in per similarità delle note con fingerprint delle questions identico: `LAYA_CACHE_NOTES_SIMILARITY` (default 0 = spento, comportamento invariato) e `LAYA_CACHE_NOTES_SCAN` (righe esaminate, default 400). Le righe `fresh` (secondo pass) non sono mai sorgente di replay.
- **A/B di modello (S7, 2.0.0)**: `make blind-eval ARGS=--model typed-decisions` giudica il set blind su un modello congelato; `make blind-eval-models` (o `MODELS=a,b`) esegue lo stesso set su più modelli e scrive `benchmarks/blind-eval-model-ab.json` — exit 1 se QUALSIASI modello porta una famiglia a rosso; la promozione resta decisione umana.

## Scala cognitiva (System 1.5, opt-in)

- **Attivazione**: `VEGA_LADDER=1` sul facade (hal_system1 `mcp_laya`). I verdetti di `laya_routing`/`laya_choice` allegano il campo `vega` — secondo parere di `hal_vegaml` via MCP (`VEGA_MCP_URL`, `VEGA_TOKEN`) — senza mai cambiare la raccomandazione: l'escalation resta decisione del chiamante. Errore/timeout del backend = astensione: il campo semplicemente non compare.
- **Budget**: `VEGA_LADDER_TIMEOUT` è il tempo massimo del secondo parere; nel compose vale 6s, tarato su traffico reale (n=102 hop: p50 2,6s, p95 4,8s, max 7,8s). La banda di confidenza non è un knob del facade: vive nel servizio vegaml (`VEGA_BAND`, default 0,55).
- **Convergenza con la banda (HT-075)**: `vega.route` (`auto`|`review`) e la banda calibrata di `laya_gate` condividono la semantica; in disaccordo prevale la banda e il verdetto non cambia — la divergenza è dichiarata nelle `notes` e resta come dato, non come decisione.
- **Osservazione (HT-075, chiusa 2026-12-18)**: ogni hop della scala registra nel meta `route` e `offbank`. `make telemetry-report` (hal_system1) espone `vega_routes`: bucket auto/review/astensione/senza-meta con le percentuali a costo zero (denominatore solo le righe con rotta dichiarata; finestra predatata → verdetto esplicito, mai una quota calcolata sul buio). `make mcp-report` (gateway) espone `_vega_`: chiamate, errori e p50/p95 delle `vega_*` uscite dal gateway — gli hop interni del facade non passano di lì, la quota route vive nel telemetry-report.

## Fit + Calibrate

Il ciclo è una catena corta con due ruoli separati: **Fit** produce l'artefatto, **Calibrate** lo consuma. Sono fasi diverse con momenti diversi: il fit gira off-line quando ci sono voti nuovi, la calibrazione è in linea a ogni chiamata.

**Fit** — `scripts/fit_calibrate.py` (hal_system1). Dai voti outcome storicizzati (punteggio Laya vs verità esterna dell'epilogo) produce l'artefatto di fit: un `T` (soglia) per famiglia di decisione, con contatori `fit_n`/`holdout_n` ed errori calibrati (`ece_raw`/`ece_scaled`). È un fit CPU su dati di telemetria reali, mai fixture: `make calibrate` rigenera l'artefatto, niente GPU e niente retraining. `calib_version` (`v<N>:<sha12>`) entra in ogni riga di telemetria, così ogni decisione dice con quale fit è stata giudicata.

**Calibrate** — `laya_gate.py` (canone). `load_calibration()` individua l'artefatto (esplicito via `LAYA_CALIBRATION_DIR`, poi i percorsi del prodotto, default `$HAL_ROOT/benchmarks`) e ne riverifica la firma (`calibration_sha` = sha256 sul body, chiavi di metadato `generated_at`/`sha256`/`calib_version` escluse — includerle significherebbe rifiutare ogni artefatto reale); `calibration_band()` e `apply_calibration_band()` usano il `T` di famiglia come _override_ della zona cauta, solo se la famiglia ha storia (≥10 decisioni e ≥3 voti per esito), e dichiarano sempre cosa fanno (`band`, `calib_action`, `calib_reason`).

Regole vincolanti (tutte già nel codice, qui diventano contratto):

1. **direct solo se banda=auto** — un verdetto `system1_direct` con banda calibrata che non ha ancora abbastanza storia per l'override non è diretto: è cautela dichiarata (`calib_reason: no-history`/`no-band`). Il binding della raccomandazione vale solo quando la banda è auto-consistente col margine.
2. **review → escalate con `calibrated_set` allegato** — quando la banda sposta il verdetto verso l'alto, la risposta trasporta la banda applicata e la versione del fit (`calib_version`), non solo il verdetto: System 2 riceve il set calibrato con cui la scelta è stata giudicata.
3. **mai fitare sulle righe usate per il fit** — l'artefatto separa `fit_n` da `holdout_n`: le soglie sono stimate su una parte, la validazione (errore calibrato `ece_*`) sull'altra. Un fit senza separazione non è pubblicabile.
4. **voti self di `noul` fuori dalle bande** — `noul` è il pre-filtro, non un decisore: i suoi auto-voti restano in telemetria ma non alimentano né `T` né `calibrated_confidence` di nessuna banda.
5. **`calib_version` assente/stale oltre N giorni → cautela** — artefatto mancante, firma non corrispondente o più vecchio di `LAYA_CALIBRATION_MAX_AGE_DAYS` (default 14): il gate torna al comportamento statico e lo dichiara (`reason: absent`/`sha-mismatch`/`stale`); `make check-calibration` nel gateway lo verifica in CI.
6. **la soglia di review del commit non è più il numero fisso 0.40** — le statiche (zona cauta `MARGIN_CAUTION` 0.2 / `MARGIN_FAST` 0.4, `ROUTE_SELF_CONSISTENT` 0.4 / `ROUTE_FAST` 0.6 per il routing) restano **fallback documentato**: il valore effettivo per famiglia è il `T` dell'artefatto, e la provenienza di ogni soglia applicata è tracciata nella risposta (`calib_reason`).

7. **Contratto producer → consumer: rigenera nella stessa transazione** — quando cambia il payload di `fit_calibrate.py` (chiavi, forma delle famiglie), l'artefatto già su disco resta firmato col vecchio producer e `laya_gate.py` lo respinge con `sha-mismatch` → banda statica dichiarata (regola 5). Evidenza T-CONS1 2026-12-18: chiavi `n_t`→`n_decision`/`n_context` resero orfano l'artefatto del 14/12, gate rosso sul proprio prodotto. Regola: la modifica del producer non è chiusa finché `check-calibration` non è verde sull'artefatto rigenerato (gitignored in `benchmarks/`: nessun diff lo ricorda, lo dice il gate).

8. **Onestà della misura: match grezzo, astensione = silenzio (OBS-043, 2027-01-02, 1ª occorrenza — promossa su conferma utente)** — la metrica onesta su un gold set è il **match grezzo**: un miss finito in `escalate_system2` è astensione onesta (conta come miss, mai come «corretto»), mentre il **silent miss** (sel=astensione ma rec=`system1_direct` dove il gold attende una classe) è astensione non onesta e conta come perdita. Nessuna riqualifica sui dati d'oro: il silent miss torna in calibrazione tramite i voti outcome, non coi gold. Evidenza: hal_system1, gold set 10 item via `laya_routing` (facade, purpose dichiarato): match grezzo 4/10, 5 miss in `escalate_system2`, 1 silent miss (c010 gold=forzare_scelta).

### _Rebuild, not retrain_

I dati nuovi ogni giorno alimentano il loop di calibrazione (fit → artefatto → bande), **non** riqualificazioni del modello: freeze dei profili e `LLM_EXTERNAL_MODE=0` restano; nessuna promessa di retraining. L'adattamento di Laya è ricostruire l'artefatto CPU in ~1 s, mai toccare i pesi — i fatti che vivono nei pesi sono un altro progetto (`hal_sthiti`), con il suo gate di promozione meccanico (HT-077).

## Best Practices per Agenti (Ottimizzazione L1)

Per massimizzare la confidenza e l'efficacia di Laya, la skill `smart_choice` implementa automaticamente le seguenti strategie:

### Strategy A — Multi-question Anchoring

Le decisioni complesse vengono ancorate a una domanda di categorizzazione preliminare nello stesso payload.

**Pattern:**

```bash
python3 router.py routing "<testo>" --routes "<rotta1>, <rotta2>"
# Prima di System 2, verificare:
python3 router.py confidence "<testo categorizzato>"
```

**Telemetria:** `python3 agents/a-agentzero/scripts/token_budget.py log s1_call` dopo ogni routing.

### Strategy B — Semantic Pacing

Evitare più di 5 opzioni e usare descrizioni di criteri con alta distanza semantica.

**Regole:**

- Max 5 opzioni per chiamata `choice` / `routing`.
- Se le opzioni sono > 5, raggrupparle semanticamente prima di chiamare Laya.
- Usare etichette brevi (< 30 caratteri) per ogni opzione.

**Telemetria:** `python3 agents/a-agentzero/scripts/token_budget.py log attachment_filter <original_count> <summary_length>` quando si troncano liste.

### Strategy C — Gate k-aware (top1_prob / margin)

La telemetria (8.091 chiamate `laya_calls`, 2026-10-11→30; estesa rv7 a n=94 voti family) falsifica la `confidence` entropica come soglia: il gate corretto è il **margine top-1/top-2** di `probabilities`; a k≥4 il margine stesso non separa più (37% anche a margin≥0,6) → il cap blocca `system1_direct` del tutto (rv7 c1).

| Opzioni | Diretto richiede                                                                                                                           | Se non diretto                                                                                                                                               |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 2–3     | `margin ≥ 0.5` (`LAYA_FAST_MARGIN`)                                                                                                        | self-consistency (seconda passata con ordine invertito, vettori mediati); ensemble `margin < 0.5` → escalate (decision_family: caution soppressa 2026-12-01) |
| 4–5     | mai `system1_direct` con k≥4, a prescindere da top1 (rv7 c1: l'eccezione `top1 ≥ 0.8` è revocata — decision-family 37% anche a margin≥0,6) | self-consistency forzata (pass2 con `fresh=true` sul `request_hash` canonico); verdetto = `escalate_system2` + `shortlist`                                   |
| Routing | `margin ≥ 0.6` (`LAYA_ROUTE_FAST`); con k≥4 mai direct (rv7 c1)                                                                            | banda `≥ 0.4` self-consistency (pass2 `fresh=true`), poi `escalate_system2`                                                                                  |

- I tool MCP applicano già il gate: `recommendation` non emette `system1_direct` su primo pass k≥4 a massa dispersa; il payload espone `margin`, `probabilities` e `thresholds.direct_min_top1`.
- **Sorgente canonico del gate**: soglie e helper (`verdict_directly_acceptable`, `decision_recommendation`) vivono in `laya_gate.py`; il gateway (`hal_gateway/laya_service.py`) lo importa via symlink, quindi CLI, tool MCP e gateway condividono per costruzione le stesse soglie.
- **Sorgente canonico del protocollo choice** (rv9): `laya_protocol.py` possiede il testo del formato opzioni/completion — decoro `**choice**` (`CHOICE_DECORATION`), trim-set del matcher derivato (`OPTION_TRIM_CHARS`), `extract_completion_text`/`match_option`/`format_predict_as_text`/`systemone_result`; engine (`laya_service.py`) e layer HTTP (`server.py`) delegano via re-export: shape e parsing non possono più divergere per convenzione.
- CLI `--json` su `routing`/`choice` espone `margin`, `top1_prob`, `recommendation`, `passes`, `request_hash`: usa quelli, non la `confidence`, per il branch.
- **Voto implicito**: quando il percorso CLI/gateway escala a System 2 e L2 risponde, il suo verdetto viene registrato come outcome calibrato (`POST /outcome`: `correct` se concorde, `incorrect`+`correction` se no) sulla riga d'inferenza del primo pass. Disattivabile con `LAYA_IMPLICIT_VOTES=0`. L2 è configurabile via `SYSTEM2_URL`/`SYSTEM2_MODEL`/`SYSTEM2_API_KEY`; `_read_completion` + `_extract_completion_text` tollerano JSON e SSE fermandosi al terminatore del flusso (`[DONE]`/`finish_reason`): l'orchestratore locale (:8910) può tenere aperta la connessione anche dopo la fine della risposta, quindi non usare mai `response.read()` intero. Se L2 non risponde, nessun voto: comportamento atteso, non disservizio.

**Pattern:**

```bash
rec=$(python3 router.py choice "<testo>" --options "a,b,c" --json | grep -oP '"recommendation":\s*"\K[^"]+')
case "$rec" in
    system1_direct)     # verdetto usato così com'è ;;
    accept_with_caution) # accettato ma verificato con un check deterministico a valle ;;
    escalate_system2)   # decisione passa a System 2 ;;
esac
```

**Telemetria:** `python3 agents/a-agentzero/scripts/token_budget.py log s1_call` o `s2_call` in base al branch.

### Strategy D — Attachment Filtering

Liste lunghe di allegati o file vengono riassunte (es. "15x .JPG") per ridurre il rumore testuale.

**Regole:**

- Non elencare mai più di 5 elementi nello stesso payload.
- Riassumere: "N x .estensione" per gruppi omogenei.
- Mantenire solo i nomi rilevanti per la decisione corrente.

**Telemetria:** `python3 agents/a-agentzero/scripts/token_budget.py log attachment_filter <original_count> <summary_length>`.

### Strategy E — Pre-calcolo dello stato (lato chiamante)

I contratti `laya_routing`, `laya_choice` e `laya_noul` pretendono che date, età e conteggi arrivino **già risolti in campi strutturati** (`criteria`/`notes`/`params`), non come testo grezzo nel prompt: a System 1 si chiede di decidere, non di fare i conti.

**Regole:**

- Lo stato si calcola nell'harness prima della chiamata (data corrente, età da timestamp, conteggi, giorno/orario): il prompt deve contenere il valore, mai l'istruzione a ricavarlo.
- Forma canonica: `notes`/`params` con etichette stabili (`data: 2026-12-12`, `eta_card: 2gg`, `n_file: 4`) e testo concentrato sulla decisione; il `text` non deve più contenere frasi come «oggi è…», «da oltre N giorni», «la prossima settimana cade…».
- Valori già risolti = prompt più corti e verdetti ripetibili: lo stato grezzo costringe il modello a estrarre numeri dal testo, il modo più economico per farlo sbagliare.

**Evidenza:** hal_system1 rv17 (`raw_state_audit` in `make telemetry-report`): stato grezzo nell'18% dei prompt `noul` (13258/73903), 7% nelle decision-family (107/1487), 3% sulle altre chiamate (9/348).

**Ref consumer:** hal_system1 `T-2C7D5` — audit chiuso, regola: nessuna modifica al server, il fix vive nel chiamante (questa skill). Fonte: «do not use a model to compute state you could pre-compute in the harness».

---

### Middleware di sistema

Laya include middleware che:

- **Validano il payload** segnalando pattern a bassa confidenza (troppe opzioni).
- **Migliorano il prompt** chiamando System 2 se l'input è ambiguo, troppo corto o "caricato".
- **Chiudono la sessione con gate sul token budget** (dal 2026-12-09): qui il rapporto S1:S2 ≥ 3:1 è dichiarato (`references/token-budget.md`), quindi la chiusura di una sessione laya tracciata è `TOKEN_BUDGET_S1_S2_RATIO_MIN=3 python3 agents/a-agentzero/scripts/token_budget.py report --gate` — exit 1 se output oltre il target, violazioni > 0 o rapporto sotto target; il verdetto è teletramesso nell'evento `report`. Uscita non zero = contabilità non chiusa, non disservizio Laya: leggere i fallimenti elencati prima di dichiarare verde (policy «Verità del gate»).

- **Provenienza A/B (T-9A4F7)**: le richieste espanse da `_expand_vague_prompt` portano `meta.expanded` nel payload; il server normalizza con strip-meta (norm-hash identico con/senza espansione) e persiste in `request_json`. `make telemetry-report` stampa la riga «expand-vague A/B» con i delta di verdetto per braccio; primo dato utile dal deploy 2026-11-15 in poi.

Se eseguito all'interno di script o runtime Python in HAL:

```python
from router import handle_choice, handle_routing, handle_score, handle_confidence, handle_context, handle_noul

scelta = handle_choice("strategia", ["opt1", "opt2"])
rotta = handle_routing("richiesta", ["docs", "agents", "infra"])
punteggio = handle_score("snippet", "rischio_regressione")
conf = handle_confidence("quanti abitanti ha Milano?")
ctx = handle_context("richiesta utente con dettagli...")
```

---

## Ambiente (knob del servizio)

Il servizio legge variabili `LAYA_*`; la carta completa (50 knob letti nel codice, nessuno ghost — audit hal_system1 T-4A7E2, `product/env-knobs.md` rigenerabile via `product/env_doc.py`) è la fonte; qui stanno i knob che un caller del canone deve conoscere:

| Knob                              | Dove (codice)          | Default                          | Effetto                                                                                                                                                                  |
| --------------------------------- | ---------------------- | -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `LAYA_SINGLE_FLIGHT`              | `single_flight.py:29`  | `1`                              | kill switch della deduplica dei call in-flight: a `0` ogni richiedente ricalcola (fallback comportamentale).                                                             |
| `LAYA_SINGLE_FLIGHT_WAIT`         | `single_flight.py:30`  | `120` (s)                        | budget del follower: se il leader non risponde entro il budget, il follower calcola comunque — la coordinazione non perde mai una richiesta.                             |
| `LAYA_CACHE_HIT_SLIM`             | `laya_logger.py:55`    | `1`                              | a `1` le righe `cache_hit` registrano solo il replay, non il payload duplicato (misura: 202 MB/288 MB di DB, ~12× righe per hash prima del taglio).                      |
| `LAYA_CACHE_NOTES_PILOT`          | `laya_logger.py:41`    | `0.9`                            | soglia di similarità del pilota note-cache; `0` = pilota spento.                                                                                                         |
| `LAYA_CACHE_NOTES_PILOT_FAMILIES` | `laya_logger.py:42-45` | `mcp_choice,smart_option`        | famiglie del pilota; la guardia opt-in globale resta `LAYA_CACHE_NOTES_SIMILARITY` (default 0).                                                                          |
| `LAYA_DB_BUSY_MS`                 | `laya_logger.py:58`    | `15000` (ms)                     | busy_timeout SQLite: il DB è scritto dal container e letto da processi host concorrenti (`journal_mode=delete`); senza timeout i lettori fallivano «database is locked». |
| `LAYA_FIT_TABLE`                  | `laya_logger.py:60+`   | `benchmarks/calibration-v1.json` | tabella di fit letta per allegare `calib_version` alla telemetria; il gate del canone carica il proprio via `LAYA_CALIBRATION_DIR`.                                      |
| `LAYA_CANARY_QUOTA` | `laya_canary.py:28` | `20` (%) | quota chiamate decision-family armate nel canario; `0` = spento |
| `LAYA_BAKE_REVISION` | `laya_canary.py:29` · compose | vuoto | sentinella revisione baked residente; vuoto = canario inerte (X1) |

- **Hot-load**: i knob `single_flight`/`cache_*`/`db_busy` sono letti all'import del modulo → richiedono restart del servizio (`docker compose restart laya`); l'artefatto di fit/calibrazione è invece letto a runtime con stamp guardato → rigenerarlo ha effetto senza restart.
- **Mount compose (assetto 2026-12-13)**: lo stato vive fuori repo su path dell'host montati nel container — `/var/www/hal_state/laya/data` → `/app/host/data` (`laya.db` + sidecar `events.d/`) e `/var/www/hal_state/laya/benchmarks` → `/app/host/benchmarks` (`calibration-v1.json`); il gateway legge lo stesso artefatto dalla sua posizione di default (`$HAL_ROOT/benchmarks`).
- **Versionamento dell'artefatto**: il fit rigenerato è `calibration-v<N>.json` (oggi v1); `make check-calibration` nel gateway ne verifica integrità/freshness prima che il consumo diventi normativo.
- **Canario a 3 braccia (T-C4B17/HT-083, arma 2026-12-31)**: meccanismo deployato e attivo di default (`LAYA_CANARY_QUOTA=20`), ma inerte finché `LAYA_BAKE_REVISION` non indica una revisione baked residente: senza bake `laya_calls.arm` resta NULL (X1). Arma reale: atterrare il bake su host → revisione in `.env` → restart `laya-gpu` → verificare righe `arm` non-NULL.

## Dove scrivere una conoscenza (tassonomia docs/38)

Quattro destinazioni con criteri distinti (`docs/38_where_to_write_a_skill.md`, approvata HT-082): **pesi (bake)** = decisioni stabili/ripetute con teacher calibrato e prompt congelato; **skill (markdown)** = guida comportamentale con passi variabili e revisione umana; **registro/policy (JSON + gate)** = decisioni con effetti esterni o obbligo di audit; **Sthiti** = lezioni fattuali piccole, indipendenti, rimovibili. La bake cambia i pesi, Sthiti aggiunge un modello congelato: non tenere due destinazioni della stessa domanda senza nota.

## Diagnosi rapida — ABSTAIN / GPU

- Prima di dichiarare «servizio non raggiungibile»: verificare la CLI che funziona su questo host `/var/www/hal_system1/router.py` (shim in radice → `services/laya/router.py`, emette l'eco `request_hash`; testato 2026-12-31; nota: `/var/www/hal_laya/router.py` non esiste e `/var/www/hal_gateway/router.py` scarta l'hash dell'envelope), `GET http://127.0.0.1:8091/health`, `docker ps --filter name=laya-gpu`.
- Righe `log.sqlite` con `error_message` `[Errno 32] Broken pipe` su `/systemone`: il client ha mollato per primo (timeout troppo basso vs inferenza GPU), non disservizio. Budget client ≥ p99 della funzione più lenta (`noul`: ~2 s media, picchi 3–30 s; hal_system2 `LAYA_TIMEOUT=3`).
- Check GPU a 4 livelli: env `LAYA_DEVICE=cuda`; boot log `laya ready device=cuda` (nessun `falling back to cpu`); `/health` con `cuda.available=true` e `allocated_gb>0` (tensor nel processo server); util `nvidia-smi` >0% sotto carico.
- `LAYA_K2_CPU` (default `0`): seam backend rv9 — con `1` le domande binarie k=2 sono deviate su CPU (GPU riservata a k≥3 e model load). Finché il gate umano non ha fatto benchmark + parity ≥20 casi il flag resta `0` = comportamento invariato; con `1` e backend CPU non inizializzato la richiesta risponde `500 {"error": "cpu backend not initialized…"}`: segnale atteso di gate, non disservizio — lato client trattalo come escalate.
- `/health` con `device: "cpu"` = fallback attivo dopo carico CUDA fallito (`load_router` in `server.py`): indagare con `docker logs laya-gpu`.
- **Contratto endpoint**: `/v1/predict` (richiede `Authorization: Bearer`) accetta solo nativo `{state,questions}` o shorthand `{text}` (→ intent-only); i campi `{task,routes,options,criteria}` sono lì ignorati → `invalid_*` NON è disservizio. Il task endpoint canonico è `POST /systemone` `{task_type,text,params}` (localhost, senza auth) → `{"result":{choice,confidence,probabilities},"request_hash"}`. Client HAL referenziale: `/var/www/hal_laya/laya_service.py` (nativo `{state:{notes,language},questions}` + atteso pesato per lo score).
- **`score` by-pass**: `NON_DISCRIMINATIVE_TASKS` risponde `{"bypass":true,"reason":"score_not_discriminative"}` (misurato: distribuzione identica per testi benigni/iniettivi/harmful) → astensione documentata, mai fabricare punteggi.
- **Runtime container**: `laya-gpu` gira **Python 3.10.12** (`docker exec laya-gpu python3 --version`) — nei fix dei warning lint non introdurre `datetime.UTC` (3.11+): usare l'alias `_UTC = datetime.timezone.utc` con `# noqa: UP017` su riga singola; `removesuffix()` (3.9+) e' ammesso.
- **Log canonico**: `/var/www/hal_state/laya/data/log.sqlite` (env `LAYA_DB_PATH`; anchor `hal_system1/data/` → `_laya/data`); in HAL `/var/www/laya/log.sqlite` è una directory vuota (sqlite3 «unable to open database file» ≠ DB corrotto).
- Verdetti con `confidence < 0.3` → escalation System 2 (Strategy C); su etichette tecniche italiane il routing può essere inaffidabile (sonde 2026-10-29: conf 0.02–0.63) — non usare verdetti a bassa confidenza come prova.
