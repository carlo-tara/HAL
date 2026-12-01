# Mappa residui — HAL

Backlog rinfrescabile (≠ Progress append-only). Igiene: `/todo`.

Convention: ID stabile `HT-nnn` (3 cifre zero-padded, es. `HT-012`; non cambia a seguito di riordino — header e voci uniformati 2026-11-21 da `HT-012`); tag di chiusura — `#cycle` = richiudibile con `/cycle` (slice → red → green → refactor sotto gate Make), `#human` = richiede intervento umano (sessioni reali, step cross-repo, validazione).

Delta 2026-11-09 da `/impersonate karpathy hal_gateway` (lente registry `hal_mcp_tools`): le voci HT-003…HT-007 derivano dai finding della lettura (residuo aperto al 2026-11-16: solo HT-005 e HT-007; HT-003/004/006/008/009 chiuse, esiti in CHANGELOG); praise «modello-usato-come-funzione» (`system1_preflight.TaskContract`/`PreflightDecision`) e «calibrazione da telemetria» (`laya_gate.py`) sono già architetture consolidate, senza voce.

Delta 2026-11-18 (sessione HT-005): consegnati strumento e draft oro — `benchmark/gold_set/HT-005_labeling.xlsx` + generator/exporter (`1822d3e`, fix pyright `8f17fb0`) e `benchmark/gold_set/gold_set.jsonl` con 123 casi draft (`f1cdb94`). Aperta e **chiusa in giornata** `HT-010` (estratto ciclabile: pred runner + regressione + misura) — esito: hit_rate 0.276, banda direct 0.52 → nessuna soglia mossa; aperta `HT-011` `#human` per la decisione di adozione; `HT-005` resta `#human` per il completamento a ~200/famiglia e l'allineamento del vocabolario noul (prime 123 label confermate da umano).

## P0

## P1

## P2

- [ ] `HT-005` — Gold set etichettato per l'eval raw di Laya (~200 casi/famiglia task) `#human` · P2 · System 1 (Laya)
  - STATO 2026-11-18: infrastruttura e strumento consegnati (HT-008 schema+scoring; workbook con 800 id/famiglia e workflow nel foglio Istruzioni, export `benchmark/scripts/gold_set_xlsx_to_jsonl.py`). Draft versionato in `benchmark/gold_set/gold_set.jsonl`: 123 casi validati (choice 31, routing 32, score 30, noul 30) con label **confermate da umano il 2026-11-18** (`f1cdb94`). Residuo umano: (a) confermare/rettificare le 123 label — **FATTO 2026-11-18** (conferma in sessione Zed; note del workbook aggiornate a «confermata»), (b) redigere i casi mancanti fino a ~200/famiglia, re-esportando dopo ogni sessione di etichettatura. La parte automatizzata dell'acceptance è estratta in `HT-010` (sull'orma dell'estratto `HT-008`).
  - Perché utile: l'accuracy ~96,5% del gate è misurata su **traffico di produzione** (8k chiamate, telemetria margini), non su casi con risposta nota: è calibrazione della soglia, non eval del modello. Un gold set rende l'eval di Laya una regressione riproducibile (benchmark, non impressione) ed è la baseline che il reject di `/impersonate karpathy` chiede («feature AI senza baseline»).
  - Acceptance: set versionato (choice/routing/score/noul, ~200 casi con label **confermate da umano**) + script di scoring in `benchmark/` (già consegnato, HT-008); il gate e le soglie di `laya_gate.py` ricalibrati sul set e la run di regressione agganciata a una make target esistente — estratti in `HT-010`.
  - Esito (2026-11-18, conferma umano): 123 casi confermati e misurati dal primo run HT-010. Residuo: estendere il set verso ~200/famiglia e **allineare il vocabolario noul** (le label dell'oro usano {routing, choice, score, astensione}, lo spazio di risposta del servizio è testo normalizzato → 0/30 sistematico, difetto dello strumento non del modello); la parte gate si decide con `HT-011` (la misura ora esiste).

- [ ] `HT-011` — Adozione delle soglie System 1 proposte da `HT-010` (ricalibrazione `laya_gate` + binding allineate) `#human` · P2 · System 1 (Laya)
  - Perché utile: il set draft (`benchmark/gold_set/gold_set.jsonl`, 123 casi) non era mai stato misurato contro il modello: HT-010 ha colmato il vuoto e prodotto la misura; ora serve decidere se e come muovere le soglie — decisione umana perché il dato al draft è ambiguo (debolezza del modello vs label non verificate).
  - Acceptance: rieseguire il runner sul set esteso; con n≥150 decision-family rivalutare la curva margin→accuracy; se una soglia regge, bump `FAST_MARGIN` (e coerenza con `ROUTE_FAST`) via `/cycle`, con guardia che le tre binding restino allineate; altrimenti documentare N/A e chiudere con esito negativo dichiarato (precedent HT-003). Campionare a mano 10 miss ad alto margine (es. c001: regola AGENTS «/sync ? prima di /sync !» violata con margin 0.85) per distinguere errore-modello da errore-label.

- [ ] `HT-023` — Certificare (o potare) i Terms non certificati dei datasource `demo` e `knowledge` del side-car Auto Ontology `#human` · P2 · #knowledge
  - Perché utile: `check_readiness` riporta `demo` 11 terms / **0 certificati** e `knowledge` 26 terms / **0 certificati**, con la nota «answers will cite draft Terms until a person certifies them»: le risposte su quei due datasource citano bozze non validate da umano. `railway_prod` è invece 16/16 certificati (+ 10 SQL attributes e, dal 2026-11-22, 6 example queries) — la certificazione è quindi l'unico differenziale che separa un datasource affidabile da uno che non lo è.
  - Acceptance: per `demo` e `knowledge`, decisione umana registrata per ciascun Term — certificato, riscritto o rimosso — con `check_readiness` che riporta `certified == total` oppure la rimozione del datasource dallo store; la certificazione resta atto umano (nessun bump automatico da parte dell'agente). Ref: `docs/29_auto_ontology_semantic_layer.md` §6 AO-2, pin `agents/a-knowledge/references/auto-ontology-source.md`.

- [ ] `HT-025` — `/learn`: modalità preflight da registro apprendimenti (checklist pre-sessione) `#policy` · P2 · #harness
  - Perché utile: InnerCircle (consumer) ha riorganizzato `product/session-learnings.md` con schema `SL-MMDD-NN` + campi `stato`/`sev` e sezioni § Fatti volatili/§ Superati, e ne ha derivato `product/session-preflight.md` (checklist da scorrere PRIMA della sessione). I pitfall tool recidivi (2 sessioni consecutive, 29-30/11) emergono perché le regole arrivano a fine sessione, nel changelog: `/learn ?`/`/cycle` potrebbero caricare a inizio sessione le voci `stato:aperta` + le recidive dal registro del consumer attivo, trasformando il registro da log a posteriori a filtro System 1. Il pattern è validato su 1 progetto solo: promozione ex regola (≥2 progetti) o decisione owner.
  - Acceptance: canone `a-agentzero/learn` documenta la modalità (invocazione dedicata o default di `?`) con path del registro configurabile per consumer; demo: preflight generato dal registro InnerCircle reproduce le voci di `product/session-preflight.md`. Ref: `InnerCircle/product/session-learnings.md` §Schema + `session-learnings-scamper.md` §Esito (2026-11-30).

- [ ] `HT-026` — Promemoria residui `#human`/`#policy` — valutare chiusura al 2026-12-07 `#human` · P2 · #infra
  - Scadenza: 2026-12-07. Una-tantum: `scripts/residui-reminder.py` via cron (marker `HAL-F1D7A2`, auto-elimina dopo l'invio); email a carlo@tara.it con le voci `#human`/`#policy` ancora aperte in ToDo; transport SMTP `LOCAL_SMTP_*` del `.env` (già testato 2026-11-30).

## Già fatto

_(Buffer pre-flush in formato Keep a Changelog: sotto `### Added`, `### Changed`, `### Fixed` o `### Removed`; `/todo` lo svuota nel CHANGELOG.)_
