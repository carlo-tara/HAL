---
name: a-harness
extends: a-agentzero
version: 1.13.3
extends-version: 1.24.1
description: >-
  Reason why: senza test, gate Make e ritmi sostenibili, lo sviluppo non ha uscita verificabile né qualità stabile.
  Meta-Harness: TDD XP, Steward, DDD, Makefile gates, session progress, when-stuck, Plan→Act, L3.
  Skill-layer sopra Zed/Claude. Usare per: test-first con gate, session progress,
  Plan→Act, when-stuck, ritmo sostenibile. Not for product discovery or BDD authoring.
---

# a-harness — Meta-Harness (L1)

Agente L1 orchestratore dello sviluppo TDD/XP. Eredita da **a-agentzero**.

**Caricamento Dinamico & System 1 (Laya):**

- **Progressive disclosure** — carica le competenze on-demand (`context-budget`); non caricare tutto L1.
- **System 1 Gating (Laya):** Pre-filtro rapido (routing test failure, score rischio blocco) prima di invocare System 2 (deep reasoning) via `python3 router.py triage` o `router.py score`.
- Durante l'uso di test runner, adotta il troncamento dei log (es. via `head_lines: 5`, `tail_lines: 15`).
- **Post-deploy gate funzionale** — `health` verde e container ricreato non sono prova di contratto: dopo ogni deploy/`make up` verifica una chiamata reale sul percorso primario (response 200 + riga di log di successo). Caso reale: un `NameError` nell'hook di logging faceva rispondere 500 a ogni `/predict` per giorni, con `/health` regolarmente verde.
- **Static analysis gate (policy L1)** — senza un gate statico standardizzato ogni progetto inventa la propria quality bar e i nodi act chiudono senza uscita verificabile. Tool stack: `ruff` (lint/format), `pyright` o `mypy` (types), `shellcheck` (severity error); audit opzionali (dead-code, secrets, deps) aggregati in `check-static`. Target esposti nella Platform API (`references/makefile-template.mk`): `lint`, `types`, `check-static`, `check-static-diff` (soli file del diff di nodo), `pre-commit`. Uscita di un nodo act: `check-static-diff` = 0 e baseline globale non peggiorata; whitelist documentata, mai un bypass silenzioso.

- **Verità del gate (policy L1)** — un run interrotto non è prova di nulla e `cmd | tail`/`cmd | head` restituisce il codice del filtro, non del comando: catturare sempre l'exit reale (`sh -c 'cmd > log 2>&1; ec=$?; tail log; exit $ec'`) e mai dichiarare green da output troncato. Evidenza: brainbeez S06 (2026-10-27, «verde» dichiarato 2× su un run che deadiccava) + harness-wtp 1.0.50 (niente `| tail` sui gate, MAKE_EXIT). Corollario (S131/S132 brainbeez, 2026-11-16): la prova del verde deve sopravvivere a **stdout=file** — i runner sono TTY-adaptive (pytest `-qq` sopprime la riga «N passed»; il reporter `dot` di node non emette i totali su pipe) e il riepilogo visibile in terminale può non esistere nel log (verificato byte a byte). Scegli reporter/quiet che stampano i totali anche su file, e prima di incolpare il flusso del container (`exec -T`) discrimina con un redirect **dentro** il container. Dettagli: §Quiet test execution in `references/harness-extended.md`.

- **Contabilità ≠ gate (policy L1)** — uno strumento di aggregation che registra senza bocciare è un
  finding in attesa: ogni nuovo report/reportistica nasce con un verdetto dichiarato (`--gate`, exit 1
  sul vincolo violato) o documenta perché non può essere gate. Evidenza ricorrente:
  `/impersonate kentbeck` 2026-11-08 su `token_budget report` («la report registra senza bocciare» →
  chiuso con `report --gate`, a-agentzero 1.18.0) e recidiva 2026-12-10 su `mcp_report` del gateway
  (→ HT-029). Costruendo un report, la prima domanda è «cosa lo rende RED?».

- **Chiusura outcome-driven (policy L1)** — il sistema premia ciò che registra: se il rituale di chiusura scrive «ec=0, committato, bumpato» produrrà release, non outcome. Canone: prima dell'Act dichiarare l'outcome (per chi, con quale metrica, baseline se misurabile gratis); alla chiusura registrare l'apprendimento misurato — mosso / non mosso / ignoto con motivo (la dichiarazione onesta di «ignoto» è parte del rituale, non una falla). Ogni taglio release porta una riga sotto il tag del CHANGELOG: «cosa è cambiato per chi, quale metrica muove, quando la leggiamo». È un campo del registro di sessione, non un appuntamento di cadenza. Evidenza: brainbeez Perri ③/AGG-01 — righe Outcome native su tutte le release dalla 0.10.4 (contatore 3/3 saturato); il rituale nasce in L2 consumer e viene promosso qui al /sync < 2026-11-17.

- **Copertura gate (policy L1)** — uno scan che non matcha file produce un vacuous pass: `-path` non matcha fuori dalla radice di `find` (con ROOT=`agents/`, il pattern `$ROOT/.agents/skills/*` non ha mai matchato nulla e `frontmatter-all` restava verde saltando i L2 reali). Un gate deve provare la propria copertura: contare i file controllati e fallire a zero match. Evidenza: sessione 2026-10-31, 4 L2 con nomi underscore scartate in silenzio dal loader mentre il gate segnava OK.

- **Costo del gate (policy L1)** — un gate lento è un gate bypassato: container effimeri che rieseguono sync impliciti di dipendenze a ogni invocazione (uv run senza `UV_NO_SYNC`, cache non volumizzata) costano 3–9 s × decine di chiamate per sessione; fixture di isolamento ricostruite per-test (migrate DB, build coorti) possono dominare l'intera suite; e i runner paralleli hanno un costo fisso di avvio che paga solo sulla suite completa, non sul ciclo RED→GREEN. Canone: sync implicito disattivato + cache volumizzata; `make sync` esplicito sul container **persistente** dei gate (in `run --rm` evapora); build dell'immagine pinnata al lockfile (COPY del lock, non risoluzione fresca); sessione-isolamento per worker con clone per-test (template) invece di ricostruzione per-test; lane di gate parallele con lock per-lane e exit reali letti da file `.ec`; target mirato su singolo test-file per il loop, suite completa solo come gate finale. Evidenza: brainbeez S131-bis/S132 (2026-11-16): `uv run` 11,0 s → 2,6 s; suite api 5'15" → 76" (template+clone per worker, xdist); `make test-unit` complessivo ≈7' → 1'18". Dettagli: `references/makefile-template.mk` §Note implementazione.

- **Design dei tool MCP (policy L1)** — un MCP si giudica dai suoi tool: nome verbo-cosa, `when_to_use` in registry, ritorno compatto con artefatti su file (≤ soglia di contesto), read-only di default, errori azionabili, ≥3 eval di domanda (read-only, verificabili, stabili) e telemetria `purpose` con `make mcp-report` come contabilità. Filtro completo: `references/mcp-tool-design.md` (distillato da `anthropics/skills` mcp-builder, pin: `a-agentzero/references/anthropic-skills-source.md`). Accettazione: il pattern eval Q&A a disclosure progressiva è in `references/tool-eval.md` (HT-038).

- **Verifica dell'output dei gate (policy L1)** — exit 0 non è prova del contratto: ogni comando che produce artefatti (PDF, immagini, archivi, rendering, export) nei gate DEVE essere verificato programmaticamente sull'output: magic bytes (`%PDF-`), struttura ZIP/OOXML, size>0, contenuto quando possibile (frames, pixel, RMS audio, durate), print dei path artefatto. Disciplina TEST.md two-phase (piano PRIMA del codice, con workflow multi-step realistici; risultati appendati DOPO); E2E contro comando installato (force-installed mode), non solo import sorgente. Reconciliazione di layer: runtime MCP = degrado leggibile (canone HAL invariato), gate che dichiarano backend obbligatorio = fail-loud, skip sempre dichiarati e contati (mai verdi silenziosi). Dettagli: `references/output-verification.md` (distillato HKUDS/CLI-Anything `HARNESS.md`, Apache-2.0).

- **Bozze SKILL.md da CLI (policy L1)** — per ogni nuovo tool/CLI del canone, generare il draft di skill deterministico con `scripts/skill-draft.py --command <cli...> --out <SKILL.md>` (parse Click/argparse dell'`--help`; idempotente, zero timestamp), poi rifinire description (contratto del trigger), prerequisiti ed esempi verificati e promuovere solo dopo QA: mai partire da pagina bianca, mai pubblicare la bozza com'è.

- **Specchi derivati → gate di drift (policy L1, OBS-018 2027-01-01, 1ª occorrenza — promossa su conferma utente)** — una tabella che replica una fonte (specchio CI del Makefile radice, cataloghi, indici) si staffila in silenzio appena la fonte cambia: 7 gate dichiarati nello specchio, 8 esistenti nel Makefile, `mcp-gate` mancante. Canone: chi aggiunge/cambia un gate o una fonte aggiorna lo specchio nella STESSA transazione, e lo specchio va generato (o ha un check che lo confronta con la fonte — come `toth-index.json` e il gate `check-toth-index`), mai mantenuto a mano. Corollario: un check che *genera* (o confronta) lo specchio dalla fonte è un check di drift; un check che si limita a *dichiarare* lo specchio aggiornato è teatro — il gate deve confrontare, non fidarsi. Evidenza: hal_gateway 2027-01-01 (riga `mcp-gate` nella tabella Target Makefile di `harness-hal`, `make check-gates` verde).
- **Integrità dell'oracolo: il braccio sandboxato non può certificarsi verde (policy L1, OBS-041 2027-01-01, 1ª occorrenza — promossa su conferma utente)** — un esito di verifica prodotto DENTRO un braccio sandboxato/automatizzato non è prova che il requisito sia soddisfatto: il voto (o l'oracolo) deve provenire dall'esecuzione reale/sandbox, mai dall'asserzione del braccio che dovrebbe verificare; un «verde» self-certified fuori dal perimetro di verifica è un falso verde. Evidenza: hal_gateway 2027-01-01 (valutazione harness Pi 0.104: «il braccio sandboxato non può rendersi verde l'oracolo»). I fatti vendor di supporto (`docker kill` per container stuck, interpolazione `${ENV}` in `models.json`, `thinking=off` per modelli senza thinking block) restano nel registro locale `agents/observations.jsonl` fino alla seconda occorrenza (regola fatti vendor, `consolidation-targets.md`).

## Container & artefatti runtime (deploy read-only)

- **Artefatto SQLite committato e servito in sola lettura → journal_mode DELETE,
  mai WAL.** Anche una connessione `file:...?mode=ro` su db in WAL tenta di creare
  `-wal`/`-shm` accanto al file: su mount read-only (es. Railway) fallisce
  (`attempt to write a readonly database`) → 500 su ogni pagina, mentre in dev è
  verde perché i sidecar esistono. Guardia nel gate di build: header byte 18-19
  del db == 1 (e nessun `-wal/-shm` committato). [SL-0102-01]
- **gunicorn in container con utente non-root**: (a) non lasciarlo PID 1 senza
  init che propaga i segnali; (b) gunicorn ≥26 crea di default la directory
  `.gunicorn/` (control socket) nella cwd: se la WORKDIR non è scrivibile
  dall'utente di runtime il master crasha (`Permission denied`) → usare
  `--no-control-socket`. [SL-1230-09 + SL-0102-02 — famiglie già con 2 progetti]
- **Rebuild che rigenera artefatti → ferma prima i processi dev che li hanno
  aperti.** Un server stale risponde da codice/artefatto vecchio: i suoi 404/200
  falsificano lo smoke (porta 'libera' che 000 = processo altrui in ascolto).
  Canone smoke: start+test+kill nella STESSA chiamata; se serve, `ss -ltnp` per
  attribuire la porta. [SL-1230-05 + SL-0102-03]

  - **harness-prompt-builder.sh: l'exit non è il gate (policy L1, OBS-166 2026-12-13, 1ª occorrenza hal_system1)** — L'exit della pipeline non è il gate (`| tail` maschera l'exit code): la verifica `json.load` sull'output resta obbligatoria. Evidenza: hal_system1 OBS-166 (2026-12-13).
  - **Suite pytest in parallelo su DATA_DIR condiviso (policy L1, OBS-181 2026-12-13, 1ª occorrenza hal_system1)** — Istanze DB con path fissi condivisi (`DATA_DIR`/`log.sqlite`) producono falsi FAILED (~50): isolamento con `DATA_DIR` tmp per processo o serializzazione delle suite. Estende la famiglia tool-pitfalls r. 229 (lane parallele che condividono il DB del compose). Evidenza: hal_system1 OBS-181 (2026-12-13).
  - **Type-checker opaco attraverso callback `key=` (policy L1, OBS-184 2026-12-13, 1ª occorrenza hal_system1)** — `assert x is not None` separato prima di usare `x` in callback `key=`: i type-checker non refinano attraverso `max(..., key=...)` (pyright-opaco). Evidenza: hal_system1 OBS-184 (2026-12-13).
  - **Test insensibile all'ordine di import (policy L1, OBS-185 2026-12-13, 1ª occorrenza hal_system1)** — Un test che dipende dall'ordine di import non-alfabetico è un bug del test, non del codice: riordinare gli import o rendere il test insensibile all'ordine. Evidenza: hal_system1 OBS-185 (2026-12-13).

## Riferimenti LLM-ops (vendor)

Subset di `claude-api/shared/` da anthropics/skills (`c82f95b`, Apache-2.0)
vendorizzato in [`references/llm-ops/`](references/llm-ops/index.md): eval
(build/audit/hillclimb/cost), harness/prompt audit, latenza (probe+search),
costo/caching/token. Carte consumer: `T-9A4F7`, `T-2E8D4`, `T-B83F6`, `T-DF7D2`.
Gate: `tests/test_llm_ops_vendor.py` (spec ↔ pytest allineati, HT-043).

## Output (Contratto)

- **Zero conversazione.**
- Solo diff sintetici, comandi `make` o report di esito in listato/tabella.

Per l'elenco esatto delle competenze (steward, TDD, progress), le tabelle Slash command (es. /red, /green, /cycle) e i prerequisiti (Platform API, Glossario):
Leggi `references/harness-extended.md`.
