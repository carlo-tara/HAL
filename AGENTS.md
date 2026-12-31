# HAL — istruzioni per Zed

La fonte canonica di agenti e skill è `agents/`.

- Le skill condivise sono esposte in `.agents/skills/` e puntano ai bundle canonici in `agents/`.
- Il modello predefinito di esecuzione è System 2 (`SystemTwoEngine.ACTIVE_MODEL_NAME` in `global_config.py`). Non creare un runtime alternativo e non assegnare modelli diversi ai subagent.
- Preservare contenuti, gerarchia L0/L1/L2 e competenze. I 9 agenti primari portano il prefisso `a-` (`a-agentzero`, `a-b2b`, `a-copywriter`, `a-design`, `a-harness`, `a-knowledge`, `a-product`, `a-seozoom`, `a-wordpress`), mentre le skill integrate e i comandi operativi non usano il prefisso (`personas`, `jtbd`, `gherkin`, `enrichment`, `uiux`, `charts`, `illustrator`, `laya`, `learn`, `sync`).
- Le L2 di progetto vivono nei repo proprietari (`.agents/skills/` del consumer), mai nel mirror di hal_gateway. Lo stato di allineamento dei consumer (mount da rimuovere, catalogo da rigenerare) si gestisce con `python3 agents/scripts/hal-contract.py [--apply] [repo ...]` (dry-run di default, idempotente): toglie i symlink HAL residui e installa il fence «hal-contract» con il catalogo generato dai frontmatter del canonico. L'insieme dei repo consumer è canonico in `agents/consumers.list` (letto da hal-contract.py, prune-local-commands.py e sync-consumer-stale.sh; report: `make -C agents consumers-list`): aggiungere un repo è una riga lì, non una modifica di tre script.
- Non eseguire script dei bundle solo perché una skill è stata caricata.

## Architettura Cognitiva: System 1 (Laya) vs System 2 (Reasoning)

- **System 1 (Laya)**: Da usare SEMPRE per compiti preliminari, euristici, veloci o a basso costo cognitivo:
  - `routing`: classificazione/instradamento di richieste, file o artefatti tra percorsi predefiniti (`python3 router.py routing "<testo>" --routes ...`);
  - `choice`: selezione rapida tra alternative discrete o strategie operative determinate (`python3 router.py choice "<prompt>" --options ...`);
  - `score`: valutazione euristica di priorità, rischio o aderenza rispetto a criteri (`python3 router.py score "<testo>" --criteria ...`);
  - `noul`: elaborazione o pre-filtro rapido di primo livello (`python3 router.py noul "<testo>"`).
    _Regola per l'agente_: Prima di procedere con decisioni discrezionali di classificazione, triage o scelta tra alternative operative, l'agente deve consultare Laya System 1 tramite CLI (`python3 router.py ...` o modulo Python `router`).

- **Calibrazione System 1 — _rebuild, not retrain_ (regola di canone, 2026-12-18)**: i dati nuovi (voti outcome giornalieri) alimentano il loop di calibrazione, non riqualificazioni del modello. Il fit (`hal_system1/scripts/fit_calibrate.py`) rigenera l'artefatto `benchmarks/calibration-v<N>.json` (CPU, ~1 s, mai fixture); il gate del canone (`laya_gate.py`) lo consuma con bande per famiglia: direct solo se banda auto-consistente, review → escalate con set calibrato allegato, mai fitare su righe usate per il fit, auto-voti di `noul` fuori dalle bande, `calib_version` assente/stale oltre `LAYA_CALIBRATION_MAX_AGE_DAYS` → statico documentato e dichiarato. Quando il producer (`fit_calibrate.py`) cambia payload, rigenera l'artefatto nella stessa transazione e chiudi solo con `check-calibration` verde (T-CONS1: `sha-mismatch` = il gate respinge il prodotto vecchio, non un difetto del consumer; `benchmarks/` è gitignored, lo ricorda solo il gate). Freeze dei profili modello e `LLM_EXTERNAL_MODE=0` restano: le soglie cambiano nell'artefatto, non nei pesi. Contratto: skill `laya` §Fit + Calibrate; verifica: `make check-calibration` (+ `check-diff-sanity` per l'igiene del diff).

- **Gate EVAL (regola di canone, 2026-12-30, HT-097/HT-098)**: la qualità delle risposte è un deliverable verificato, non un'opinione. `make eval-suite` (radice) aggrega i sei eval sparsi (gold set, calibrazione, shadow, skill-qa, mcp-tools, seo) in un solo verdetto con storico `benchmark/history/eval-suite.jsonl`; `make eval-shadow` esegue `SystemEvaluationEngine` su `events/mcp-calls.jsonl` (replay/shadow/rollback, deterministico). Ogni modifica a un profilo modello (`global_config.py`) richiede un `eval-shadow` verde nello stesso commit: senza, la modifica è dichiarata non conforme. Speculare a `check-calibration` per i pesi System 1.
- **System 2 (Agente / Active Model)**: Riservato al ragionamento complesso: pianificazione approfondita, generazione e modifica del codice, refactoring, esecuzione e analisi dei test, verifica semantica e decisioni architetturali vincolanti.
- **System 1.5 (Vega / hal_vegaml)**: engine decisionale calibrato (`vegaml`, non-autogressivo, zero token generativi, CPU) da usare quando la decisione ha alternative enumerabili e serve astensione esplicita, rischio numerico o trace. Ingresso di canone: solo hal_system1 — tool `vega_*` aggregati nel facade
  (via `VEGA_MCP_URL`, HT-085) e campo `vega` nei verdetti `laya_*`; mai il backend :8094
  direttamente. NON sostituisce Laya (testo→label resta a `laya_*`) e non è un runtime alternativo. Scala opt-in: con `VEGA_LADDER=1` il verdetto `escalate_system2` di `laya_choice`/`laya_routing` allega nel payload il campo `vega` senza toccare la raccomandazione — l'escalation resta decisione del chiamante. Operatività: `/update-vega` (hal_system1, due script bash standalone, cron 06:00: build+gate+smoke e fit batch delle policy dalle vote outcome).

## Dove scrivere una conoscenza (tassonomia docs/38)

- **Pesi (bake)**: decisione stabile e ripetuta, teacher calibrato pronto, prompt congelato, serve latenza minima (solo fit).
- **Skill (testo markdown)**: guida di comportamento o ragionamento, passi variabili, revisione umana del testo.
- **Registro/policy (JSON + gate)**: decisioni con effetti esterni o obbligo di audit; bande, soglie, `proxy_deny`.
- **Sthiti (lezioni su modello congelato)**: fatti o lezioni piccole, verifica indipendente per lezione, rimozione singola.

Distinzione di canone: la bake **cambia** i pesi del modello di decisione; Sthiti **aggiunge** un modello congelato con lezioni. Due destinazioni della stessa domanda («dove metto questa conoscenza?») non vanno tenute separate senza nota. Fonte: `docs/38_where_to_write_a_skill.md` (approvata 2026-12-31).

## Feature Flag Modelli Esterni (OrcaRouter)

L'utilizzo di OrcaRouter per ciascun agente è condizionato tramite tre parametri:

- `LLM_EXTERNAL_MODE`: flag numerico (`0` = disabilitato/off, `1` = abilitato/on).
- `LLM_EXTERNAL_URI`: endpoint del router esterno (default: `https://api.orcarouter.ai/v1`).
- `LLM_EXTERNAL_MODEL`: modello OrcaRouter specifico per ciascun agente.

**Stato attuale**: `LLM_EXTERNAL_MODE = 0` per ogni agente. L'esecuzione di tutti gli agenti ricade sul default System 2 (`SystemTwoEngine.ACTIVE_MODEL_NAME`).

## Integrazione Zed Editor

La fonte canonica di comandi e skill è `agents/`. Per mantenere sincronizzato Zed (`.zed/prompts`, `.agents/skills`):

- Eseguire sempre `bash agents/scripts/link-workspace-skills.sh` dopo aver aggiunto o modificato comandi o skill. La rigenerazione è ammessa **solo da hal_gateway**: lo script rifiuta (guardia realpath, «Guardia HAL») ogni scrittura che risolverebbe fuori dal workspace fisico — nei consumer che montano `.agents`/`.zed`/`agents` via symlink non va eseguito: il canonico si legge da `$HAL_ROOT` (path assoluto o MCP).
- Lo script crea i link simbolici verso `.zed/prompts/` e pota i vecchi wrapper locali `.agents/skills/<cmd>/`; `bash agents/scripts/publish-global-commands.sh` (o `deploy-all.sh`) pubblica le skill globali `~/.agents/skills/` — sede unica delle skill-comando L0 per ogni progetto, hal_gateway incluso (nel workspace restano solo i symlink `.agents/commands/*.md` e i prompt `.zed/prompts/`).

## Toth — indice del canone (ingaggio)

`agents/a-agentzero/references/toth-index.json` (generatore `agents/a-agentzero/scripts/toth_index.py`, regole `agents/a-agentzero/references/toth-routing-rules.md`) è la mappa meccanica del canone: per ogni agente, skill embedded, skill di progetto e comando L0 registra `path`, `versione`, `host`, `present`. Toth **registra, non decide**: nessuna deviazione di traffico e nessuna scelta discrezionale delegata a lui (restano a Laya con i suoi margini/k-aware e a System 2).

- **Chiamata in lettura:** quando serve sapere _se una fonte del canone esiste, a quale path e con quale versione_ — leggersi l'artefatto (una lettura) invece di enumerare directory o fidarsi della memoria; `metadata.drift` elenca le bugie del canone. `skills_list`/`skill_read` (MCP) restano l'ingresso per il testo delle istruzioni.
- **Chiamata in scrittura:** ogni transazione che tocca il canone — liste di `hal-contract.py`, aggiunta/rimozione/rimename di bundle o comandi, bump di versione di una fonte indexata — rigenera l'indice **nello stesso commit** (`python3 agents/a-agentzero/scripts/toth_index.py`) e chiude con `--check` a 0. Il gate `check-toth-index` è dentro `make -C agents pre-commit` (land), ma i commit diretti su master via `agent-commit.sh` non eseguono la catena make: lì l'obbligo è dell'agente, non dell'hook.
- **Drift trovato:** una voce `present: false` o un `--check` rosso = difetto del canone (lista stale o fonte sbagliata), non dell'indice: si corregge in slice dedicato; mai editare `toth-index.json` a mano (è derivato).

## Multi-sessione: worktree + branch per slice

Sessioni concorrenti NON lavorano sul main checkout: `bash agents/scripts/agent-worktree.sh new <nome>` crea worktree+branch da `origin/master`; il lavoro si chiude con `agent-worktree.sh land <nome>` (preview `merge-tree`, rebase con rerere, guardie `check-registry`, push ff-only verificato, cleanup). Il main resta verde per costruzione; i consumer (symlink `agents/`, mirror `.agents/skills`) vedono solo il landed. Protocollo completo: `agents/a-agentzero/references/worktree-land.md`.

## Ecosistema MCP — scoperta, chiamata efficace, telemetria

Gli MCP HAL (registry: `docs/mcp-endpoints.json`, doc: `docs/mcp-http.md`) si chiamano da un
unico punto — `mcp_registry.py` (CLI/client) o i tool MCP del gateway `mcp_catalog` /
`mcp_call` / `mcp_report` — che conoscono endpoint, auth e tool di ogni servizio. Regola:
prima di chiamare a memoria, `mcp_catalog` (una chiamata, guida `when_to_use` per servizio);
per raggiungere un MCP non abilitato nel client, `mcp_call` del gateway (proxy con guardie:
server/tool dichiarati nel registro, `proxy_deny` rispettato, attivo solo su loopback o con
`MCP_PROXY_ENABLED=1`).

**Unico ingresso della famiglia System 1 (regola 2026-12-14)**: i backend
`hal_laya` (:8091/:8092), `hal_vegaml` (:8094) e `hal_sthiti` (:8096) non vanno mai
invocati direttamente dai consumer (HTTP, CLI o repo): l'unico punto d'ingresso è il
facade MCP **hal_system1** (bridge :9090). La decisione Vega arriva già nel campo
`vega` dei verdetti `laya_choice`/`laya_routing` con `VEGA_LADDER=1`; gli stessi tool
`sthiti_*` (health/bake/jobs/facts/stats/ask/forget) e i tool `vega_*`
(decide/risk/policy/health) sono esposti dal facade stesso (aggregazione
multi-backend HT-084/HT-085: `FACADE_BACKENDS` sul bridge, hal_laya 4a061a4e). La regola è
anche tecnica: i tool dei backend sono in `proxy_deny` nel registro gateway, quindi
`mcp_call` li rifiuta. Il control plane conserva i propri
cablaggi interni (compose, script di profilo, `global_config`/`laya_service`): la
regola vincola i consumer, non la gestione del piano di controllo.

| Serve…                                                               | MCP                                                                                                | Tool tipici                                                                  |
| -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Skill/agente del canone                                              | hal_gateway                                                                                        | `skills_list`, `skill_read`                                                  |
| Decisione preliminare (routing/choice…)                              | hal_system1 (facade unico)                                                                         | `laya_routing`, `laya_choice`, `laya_score`, `laya_confidence`, `laya_noul`  |
| Decisione calibrata su opzioni discrete (astensione, rischio, trace) | hal_system1 (facade :9090 — `vega_*` nativi + ladder `vega` nei verdetti; backend in `proxy_deny`) | `vega_decide`, `vega_risk`, `vega_policy`, `vega_health`                     |
| Documenti/libri → chunk e capitolo                                   | hal_mcp_docs                                                                                       | `doc_extract`, `doc_search`, `chapter_route`                                 |
| QA SEO on-page e import SeoZoom                                      | hal_seo                                                                                            | `meta_check`, `readability_gate`, `keyterm_extract`, `dedup_check`           |
| Traduzione a costo zero                                              | hal_translate                                                                                      | `translate`, `probe`, `select_backend`                                       |
| Audio da testo                                                       | hal_tts                                                                                            | `tts_synth`, `tts_status`                                                    |
| Test/gate fuori contesto, scrape, sync                               | hal_mcp_tools                                                                                      | `test_run`, `scrape`, `sync_report`, `version_pending`, `impersonate`        |
| Generazione System 2 delegata                                        | hal_system2                                                                                        | `system2_chat`, `system2_models`                                             |
| Memoria che apprende tra sessioni (opt-in)                           | hal_memory                                                                                         | `retain`, `recall`, `reflect` (un endpoint MCP per bank)                     |
| Fatti che vivono nei pesi (memoria parametrica, opt-in)              | hal_system1 (facade :9090 — `sthiti_*` aggregati; backend in `proxy_deny`)                         | `sthiti_bake`, `sthiti_ask`, `sthiti_facts`, `sthiti_stats`, `sthiti_forget` |

**Telemetria (obbligo)**: ogni chiamata uscente porta `purpose` (lo scopo, una riga) —
`python3 mcp_registry.py call <server> <tool> '<json>' --purpose "..."`; i `tools/call`
entranti nel gateway sono tracciati con caller/scopo da header `X-HAL-Caller` /
`X-HAL-Purpose`. Log append-only: `events/mcp-calls.jsonl` (gitignored); query:
`make mcp-report` (o `mcp_report` via MCP) → per server, server:tool, purpose, caller,
errori e latenze p50/p95. Un MCP chiamato senza scopo dichiarato è un difetto da correggere,
non un dettaglio: il report deve rispondere a «quando, quale, perché».

**Budget per thread (finestra di osservazione HT-101, fino a 2027-01-06)**: `make
latency-budget` scompone il wall-clock di ogni sessione in `s1`/`s2`/`tools`/`gap`
(pensiero del modello + tool locali non loggati) e dichiara la copertura della telemetria.
Per avere thread reali — non proxy per caller — propaga lo stesso `trace_id` su tutte le
chiamate della sessione (`--trace-id` o export `HAL_MCP_TRACE_ID`). Quale bucket domina è
una domanda ai dati: nessuna ottimizzazione va introdotta prima di misurarla.

<!-- BEGIN hal-contract: generato da a-agentzero 1.24.0 · tpl 4 — NON EDITARE TRA I FENCE -->

## HAL — contratto consumer

- HAL canonico: `/var/www/hal_gateway` (repo `hal_gateway`). **Da questo progetto**: mai modificare
  `agents/` del canonico, mai eseguire `link-workspace-skills.sh` / `deploy-all.sh` /
  `publish-global-commands.sh` (guardie: «Guardia HAL» e path assoluto), mai ricreare
  symlink HAL verso `.agents`/`agents`/`.zed`/`product` — i mount sono rimossi (de-racing).
- **Uscita in italiano**: l'output finale destinato all'utente è in italiano
  comprensibile, senza gergo; i termini tecnici indispensabili vanno spiegati in una
  riga. Vincolo di canone (`a-agentzero` §Output compatto): vale per ogni richiesta
  che passa da hal_gateway e dall'ecosistema `hal_*`.
- Script L0: invocarli con path assoluto, es. `bash /var/www/hal_gateway/agents/a-agentzero/scripts/<script>.sh`.
- Comandi L0 `/version`, `/document`, `/review`, `/improve`, `/commit`, `/todo`, `/slice`, `/cycle`, `/graph`, `/sync`, `/learn`, `/laya`: pubblicati come skill globali (`~/.agents/skills/`,
  rigenerate solo da hal_gateway via `publish-global-commands.sh`); una skill locale
  omonima ha priorità. Lettura del canone: `read`
  `/var/www/hal_gateway/agents/a-agentzero/commands/<cmd>.md`.
- **Delega MCP (scelta voce per voce)**: agenti L1 e skill embedded (jtbd, gherkin,
  enrichment, uiux, charts, illustrator, personas, laya…) NON sono globali né montati:
  il progetto le usa solo se servono, caricandole on-demand dai tool MCP del server
  hal_gateway (`skills_list` per il catalogo, `skill_read` per il SKILL.md integrale o
  un reference con `file`); fallback senza MCP: `read` del path in catalogo.
- **Ecosistema MCP (scoperta + telemetria)**: prima di chiamare un MCP HAL a memoria,
  catalogo via tool `mcp_catalog` (hal_gateway) o `python3 /var/www/hal_gateway/mcp_registry.py catalog`.
  Chiamata da un unico punto: tool `mcp_call` (proxy con guardie) o CLI
  `python3 /var/www/hal_gateway/mcp_registry.py call <server> <tool> '<json>' --purpose "<scopo>"` —
  il `purpose` è obbligatorio: ogni chiamata finisce in `/var/www/hal_gateway/events/mcp-calls.jsonl`
  (report: `make -C /var/www/hal_gateway mcp-report` o tool `mcp_report`).
- Le skill `.agents/skills/` presenti in questo repo sono L2 di questo progetto.

### Catalogo HAL (generato — non editare a mano)

- **a-agentzero** — Agente radice HAL: ereditarietà a 3 livelli, competenze modulari, avvio multiprogetto, workflow generici, checklist e scaffold L2. Istruzioni: `read /var/www/hal_gateway/agents/a-agentzero/SKILL.md`
- **a-b2b** — Agente L1 per piloti B2B e contact/account research: orchestra il profilo B2B e include la skill enrichment per ricerca ICP, CRM cascade e lead valid…. Istruzioni: `read /var/www/hal_gateway/agents/a-b2b/SKILL.md`
- **a-copywriter** — Scrive e revisiona copy web generico (prodotti, categorie, blog, landing, meta, FAQ). Istruzioni: `read /var/www/hal_gateway/agents/a-copywriter/SKILL.md`
- **a-design** — Agente L1 Design & Visual Experience: unifica layout e accessibilità (uiux), grafici e data visualization (charts) e asset illustrativi (illustrator). Istruzioni: `read /var/www/hal_gateway/agents/a-design/SKILL.md`
- **a-harness** — Meta-Harness: TDD XP, Steward, DDD, Makefile gates, session progress, when-stuck, Plan→Act, L3. Istruzioni: `read /var/www/hal_gateway/agents/a-harness/SKILL.md`
- **a-knowledge** — Agente L1 Knowledge / Context Engineering: trasforma libri e documentazione tecnica (PDF, EPUB, DOCX, HTML, Markdown) in skill interrogabili on-demand. Istruzioni: `read /var/www/hal_gateway/agents/a-knowledge/SKILL.md`
- **a-product** — Agente L1 Product Management: discovery, PO (PRD, Lean Canvas, priorità, validazione), JTBD, Personas e BDD Spec. Istruzioni: `read /var/www/hal_gateway/agents/a-product/SKILL.md`
- **a-seozoom** — Agente SEO/GEO multi-progetto: orchestra import dati, analisi metriche, on-page, GEO/AEO, audit, schema, pSEO, IA, hreflang, topic-cluster, tabellati…. Istruzioni: `read /var/www/hal_gateway/agents/a-seozoom/SKILL.md`
- **a-wordpress** — Analizza installazioni WordPress specifiche e sviluppa, mantiene e revisiona plugin (stabili e migrate). Istruzioni: `read /var/www/hal_gateway/agents/a-wordpress/SKILL.md`
- **charts** (in a-design) — Data Visualization integrata in a-design: scelta del tipo, encoding visuale, implementazione (SVG/D3/canvas/HTML) e QA. `read /var/www/hal_gateway/agents/a-design/charts/SKILL.md`
- **enrichment** (in a-b2b) — Contact/account enrichment B2B: dual entry (CRM cohort + domain-first), ICP/fit gates, HubSpot → Apollo → LeadMagic → SQLite master, lead-research ou…. `read /var/www/hal_gateway/agents/a-b2b/enrichment/SKILL.md`
- **gherkin** (in a-product) — QA Lead / BDD Spec integrato in a-product: suite Gherkin da jtbd seeds, inventory UI/IO, journey E2E, expand edge, /cover, add-scenario da NL, /secur…. `read /var/www/hal_gateway/agents/a-product/gherkin/SKILL.md`
- **illustrator** (in a-design) — Genera illustrazioni coerenti orchestrando stile-visivo, prompt-composizione, preview-render e qa-artefatti. `read /var/www/hal_gateway/agents/a-design/illustrator/SKILL.md`
- **jtbd** (in a-product) — Job Analyst / JTBD integrato in a-product: Jobs-To-Be-Done job-first, ODI needs/unmet, continuity di flusso, job stories e scenario seeds per BDD;. `read /var/www/hal_gateway/agents/a-product/jtbd/SKILL.md`
- **learn** (in a-agentzero) — Slash /learn con quadrupla modalità: /learn ? illustra gli apprendimenti dalla conversazione o sessione corrente;. `read /var/www/hal_gateway/agents/a-agentzero/learn/SKILL.md`
- **pdf-ops** (in a-knowledge) — pdf-ops: merge, split, estrazione pagine, filigrana, metadati, protezione AES-256, lettura/compilazione moduli — via `scripts/pdf_ops. `read /var/www/hal_gateway/agents/a-knowledge/pdf-ops/SKILL.md`
- **personas** (in a-product) — User Researcher integrato in a-product: definisce personas da PRD/mockup con intervista PO, verifica journey coherence vs mockup/PRD, aggiunge person…. `read /var/www/hal_gateway/agents/a-product/personas/SKILL.md`
- **skill-creator** (in a-agentzero) — Skill-creator HAL: protocollo authoring (intent→draft→fresh-eyes), QA deterministica (`scripts/skill_qa. `read /var/www/hal_gateway/agents/a-agentzero/skill-creator/SKILL.md`
- **sync** (in a-agentzero) — Sincronizza agenti HAL L0/L1 (deploy) e comandi L0 ereditabili;. `read /var/www/hal_gateway/agents/a-agentzero/sync/SKILL.md`
- **uiux** (in a-design) — UI/UX per siti statici e shell pagina integrato in a-design: stack M3/vanilla CSS, accessibilità WCAG, layout editoriale, pattern guida/chrome comuni…. `read /var/www/hal_gateway/agents/a-design/uiux/SKILL.md`
- **gdrive-sync-safe** — Guide to safely manage local Google Drive mirrors and prevent IDE freezes or recursive index locking. `read /var/www/hal_gateway/agents/gdrive-sync-safe/SKILL.md`
- **laya** — Interfaccia per Laya System 1: routing di categorie, choice tra opzioni, score euristico di rischio o aderenza, confidence 0-100%, context 0-100%, no…. `read /var/www/hal_gateway/agents/project-skills/laya/SKILL.md`
- **harness-hal** (solo gateway) — Delta harness per HAL Gateway: Platform API root (Makefile specchio CI), path artefatti, profile bootstrap standard, N/A documentati (int/e2e/parity)…. `read /var/www/hal_gateway/agents/project-skills/harness-hal/SKILL.md`
- **hal-docs** — json e docs/mcp-http. `read /var/www/hal_gateway/agents/project-skills/hal-docs/SKILL.md`
- **vegaml** — Interfaccia per Vega (hal_vegaml): decisioni non-autogressive su alternative discrete con probabilità calibrate, astensione semantica, rischio numeri…. `read /var/www/hal_gateway/agents/project-skills/vegaml/SKILL.md`

<!-- END hal-contract -->
