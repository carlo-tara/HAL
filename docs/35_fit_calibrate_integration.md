# 35 — Fit + Calibrate: integrazione del loop di calibrazione continua nell'ecosistema HAL

> Fonte: Embedding Space, _"Your labels arrive every day. Fit and calibrate every day, measured against J…"_
> <https://embedding.in/blog/continuous-fit-and-calibrate-vs-jev> (6 nov 2026).
> Documento di proposta: non implementa nulla, definisce il piano. Stati e numeri citati sono
> verificati su `data/log.sqlite` e `benchmarks/calibration-table.json` il 2026-12-13.

## 1. Cosa dice l'articolo (sintesi)

Il pezzo è una critica al fine-tuning come risposta a «i dati arrivano ogni giorno», dimostrata su un
caso concreto: lo stesso set di domande giudicato tre volte con tre approcci.

|                 | FT (fine-tune)            | FT+CAL (fine-tune + calibrazione a freddo) | FIT+CAL (reader congelato + fit per domanda)   |
| --------------- | ------------------------- | ------------------------------------------ | ---------------------------------------------- |
| Auto a ~94%     | 64%                       | 5%                                         | 62%                                            |
| Copertura       | 100%                      | 100%                                       | 99.9%                                          |
| ECE (bilico)    | 0.258                     | 0.078                                      | **0.030**                                      |
| Band per classe | nessuna                   | nessuna                                    | 12 band, 8 over/under-confidence               |
| Latenza build   | ~134 s/batch (GPU, 2 job) | nessuna                                    | **~1 s** (CPU, 32 test, matematica elementare) |

Metodo FIT+CAL:

1. **Reader congelato** (`base: frozen`): nessuna riqualificazione del modello.
2. **Testa per famiglia di decisione**: PCA (k=128) + regressione logistica multinomiale con L2,
   pesi salvati come JSON + tabella di calibrazione. Pura matematica, build ~1 s.
3. **Testine autorizzate a fallire**: CV 3-fold con partizione held-out _per ID riga_; se la testa non
   batte il baseline (chance = 20% a 5 classi) e il motore, non viene mai usata — «impara nulla, lo
   dice».
4. **Calibrazione su righe held-out**: temperature scaling (scalare, fitting ~50 righe), set di
   predizione conformal (copertura 90%), banda di revisione con **limite inferiore di Wilson** alla
   precisione-target. Il numero che fissa la banda è _stimato dallo stream dei verdetto_.

La trappola dimostrata (**key ablation**): calibrare sulle stesse righe usate per il fit. Naive:
auto 100% al bilico, ECE reale 0.15–0.21, 5 domande prese a caso con la top-1 sbagliata etichettate
ciascuna con p=1.00. Con lo split corretto: ECE 0.03. La differenza sono «centinaia di righe».

Tre concetti trasferibili:

- **«La banda è il prodotto»**: la domanda non è «il modello è bravo?» ma «quante decisioni possiamo
  fidarci di portare via senza revisione, e a quale precisione?» — e la banda la decide lo stream di
  label che ogni famiglia costruisce per proprio conto.
- **«Un decisore che risponde in produzione, la domanda non è più la qualità del modello ma la
  qualità della pipeline»** — fit, calibrazione, misurazione, rebuild.
- **«Rebuild, not retrain»** e il richiamo diretto: «i nostri checkpoint _laya_ di System 1 sono anch'essi
  fine-tune». L'alternativa proposta è esattamente ciò che l'ecosistema HAL può adottare.

## 2. Mappa: cosa HAL ha già, cosa manca

HAL possiede già metà del loop dell'articolo — l'integrazione non aggiunge un modello, aggiunge
l'anello mancante attorno allo stream che già esiste.

| Concetto dell'articolo                                   | Già presente in HAL                                                                                                                                                                  | Gap                                                                                                                                                   |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Voto sul verdetto, append-only, con hash della richiesta | `laya_outcome` + `request_hash`, colonna `outcome`/`outcome_source` in `laya_calls`; `chapter_outcome` in hal_mcp_docs; `events/router-calls.jsonl`                                  | manca il **vincolo di fit** sul log (oggi i voti alimentano solo report)                                                                              |
| Banda stimata dai verdetti                               | doc `32_ht011_margin_curve_proposal.md`: curva margin→accuracy rigenerata da query; tabella family×band→accuracy (`benchmarks/calibration-table.json`, env `LAYA_CALIBRATION_TABLE`) | la tabella è **descrittiva**: le soglie `LAYA_MARGIN_FAST/MID` restano fisse in codice; nessun limite di Wilson, nessun target di precisione          |
| Misura di qualità (ECE)                                  | `scripts/analyze_telemetry.py`: ECE per famiglia (`ece-latest.json`)                                                                                                                 | l'ECE è **osservato**, mai **corretto**: nessun temperature scaling applicato all'output                                                              |
| Split held-out anti-trucco                               | anti-Negroponte gate su `outcome_source` (voti self vs external), guardie nei test di calibrazione                                                                                   | il gate c'è per i _report_, non per una _fit_; i voti `noul` self-confermativi (2163 a accuratezza 1.00 su 2165) inquinerebbero qualunque fit ingenuo |
| Chance / NOT-MEASURED                                    | soglia `random + ε` nei blind-eval (`benchmarks/blind-set-draft-rv17.jsonl`), uscita `NOT-MEASURED`                                                                                  | coerente con «chance 20% a 5 classi»: da riusare come gate anche per le testine                                                                       |
| Versione + checksum del decisore                         | revisioni pinnate dei checkpoint nel config freeze (`server.py` health), `toth-index.json`                                                                                           | l'artefatto di calibrazione **non è versionato**, non ha sha256, e ogni decisione non porta con sé la versione di calibrazione che l'ha giudicata     |
| Costo ~zero / CPU-first                                  | principio a-knowledge (estrazione CPU-first, zero token)                                                                                                                             | il fit per famiglia (PCA+logreg) non esiste: oggi la «risposta» a dati che arrivano è solo umano (promozione a System 2) o nIENTE                     |
| Set di predizione onesto                                 | top-2 shortlist a k≥4 (corto circuito del band di mezzo)                                                                                                                             | la shortlist è ranked, non **calibrata per copertura** (90%): non sai quanto è onesto l'insieme                                                       |
| «rebuild, not retrain»                                   | policy esistente: `LLM_EXTERNAL_MODE=0`, freeze dei profili modello, promotion solo umana dopo blind-eval                                                                            | da consolidare in regola scritta: i dati giornalieri alimentano il loop di calibrazione, non riqualificazioni                                         |

Numeri correnti dello stream (2026-12-13, `data/log.sqlite`):

- 78.178 chiamate totali; 54.063 chiamate e ~1.620 voti negli ultimi 30 giorni — i dati arrivano ogni
  giorno, come nell'articolo.
- **mcp_choice**: 273 voti, accuratezza 0.38 (commit=126: il loop commit già chiude il voto in
  automatico — il «label stream quotidiano» esiste già).
- **mcp_routing**: 140 voti, accuratezza 0.37.
- **smart_option**: 34 voti, 0.47 — sotto il pavimento di Wilson per qualunque band → oggi dice solo
  «review/escalate», ed è l'risposta onesta.
- **noul**: 2.165 voti ma quasi tutti self/confirm (accuratezza 1.00) → da escludere dal fit per
  regola (il gate `outcome_source` esiste, va reso vincolante per la calibrazione).

Con n esterni ~400 su due famiglie: il temperature scaling (50 righe bastano, per l'articolo) è
fattibile subito; le bande auto per classe si apriranno quando lo stream le ripaga.

## 3. Proposta di integrazione

### 3.1 hal_system1 — il cuore (dove vive il loop)

Nuovo script L0 **`scripts/fit_calibrate.py`** (CPU-only, stdlib/numpy, nessuna GPU, nessun credito —
come `analyze_telemetry.py` oggi):

- **Input**: `data/log.sqlite` (`laya_calls`), solo voti ammissibili: `outcome IS NOT NULL` E
  `outcome_source ∈ {commit, explicit, routing}` E famiglia non self-confirming (esclusione `noul`
  dai fit di routing/choice finché i suoi voti restano auto-generati). Regola esplicita: _mai
  calibrare sulle righe usate per il fit_ — split held-out per hash della `rowid` (75/25), il fix
  dell'ablation del pezzo.
- **Per famiglia** (choice, routing, smart_option, …):
  1. **Temperature scaling**: scalare T fitato sul 75% minimizing NLL; valutazione ECE _solo_ sul 25%
     held-out; se `ece_after ≥ ece_before` → `status: NOT-KEPT` (la calibrazione è autorizzata a
     fallire, esattamente come le testine dell'articolo).
  2. **Bande Wilson**: per ogni banda margin (le fasce attuali `<0.15 / 0.15–0.30 / ≥0.30`, poi più
     fini quando n lo paga) calcolo del limite inferiore di Wilson a confidenza 95% sull'accuratezza
     osservata; `verdict: auto` solo se `LB ≥ target_precision` (default 0.90) E `n_banda ≥ 30` — il
     numero che fissa la banda è stimato dallo stream, non deciso a tavolino.
  3. **Copertura conformal**: `alpha_hat` calibrato per copertura target 90%; payload: set di label
     (la shortlist attuale diventa un insieme onesto: «quando sbaglia, sbaglia onestamente»).
- **Artefatto**: `benchmarks/calibration-vN.json` — versione + sha256 obbligatori:

  ```json
  {
    "version": "v3",
    "sha256": "…",
    "generated_at": "2026-12-13T…",
    "source": {
      "db": "data/log.sqlite",
      "n_votes_fit": 312,
      "n_votes_holdout": 101
    },
    "families": {
      "mcp_choice": {
        "temperature": 1.42,
        "ece_before": 0.121,
        "ece_after": 0.041,
        "status": "KEPT",
        "bands": [
          {
            "margin": "<0.15",
            "n": 48,
            "acc": 0.31,
            "wilson_lb": 0.19,
            "verdict": "review"
          },
          {
            "margin": "0.15-0.30",
            "n": 22,
            "acc": 0.55,
            "wilson_lb": 0.35,
            "verdict": "review"
          },
          {
            "margin": ">=0.30",
            "n": 31,
            "acc": 0.94,
            "wilson_lb": 0.79,
            "verdict": "auto@0.80?"
          }
        ],
        "conformal_alpha": 0.09,
        "coverage_target": 0.9
      }
    }
  }
  ```

- **Regenerazione = bump deliberato**: `make calibrate` rigenera; `make check-calibration` verifica che
  l'artefatto committato sia pari alla rigenerazione (stesso contratto di `toth --check` e dei freeze
  config). «Un cambiamento qui senza un bump deliberato significa che la calibrazione è rotta.»
  I dati nuovi _quotidiani_ aggiornano lo stato, non il comportamento: la banda entra in vigore solo
  al commit della versione.
- **Log**: colonna `calib_version` in `laya_calls` (migrate in `laya_logger.py`): ogni decisione porta
  il nome della versione di calibrazione che l'ha giudicata.
- **Health**: `/health` espone `calibration_version` + `calibration_sha256` (stesso pattern delle
  revisioni pinnate dei checkpoint — catena di approvvigionamento verificabile).

### 3.2 hal_gateway — consumo, telemetria, canone

- **`laya_gate.py`**: quando l'artefatto è presente e `status: KEPT`, la raccomandazione deriva dalla
  banda della famiglia (auto/review/escalate + `p_calibrated`), con le soglie margin statiche come
  fallback documentato. `decision_recommendation` ritorna `band`, `wilson_lb`, `calib_version`.
- **`mcp_laya.py`**: payload dei tool `laya_routing/choice/noul/score` arricchito con
  `calibrated_confidence` (temperatura applicata), `calibrated_set` (conformal) e `calib_version`;
  campo `calibrated: true|false` per non confonderlo con `laya_confidence` (euristica System 1,
  NFR-01: non è probabilità di correttezza).
- **Telemetry report** (`make telemetry-report`): nuova sezione _calibration health_ — ECE per famiglia
  con/senza T, copertura della banda auto (quante decisioni passerebbero senza revisione), LB di
  Wilson in drift tra finestre. Il concetto di banda del pezzo diventa la domanda operativa del
  report: «quante ce ne fidiamo di portare via senza revisione?».
- **`mcp_report`** (gateway): dimensione `calib_version` sulle chiamate uscenti → rispondi «quando,
  quale, perché» anche per la versione.
- **Toth**: rigenerazione dell'indice nello stesso commit del bump dell'artefatto (`toth-index.json`
  registra la versione della fonte di calibrazione; mai editare l'indice a mano).
- **`docs/mcp-endpoints.json`**: aggiornare la descrizione dei tool con i campi calibrati.
- **Skill `laya` → v2.5.0**: nuova sezione «Fit + Calibrate» con le regole per gli agenti:
  1. _direct solo se banda = auto_ (LB ≥ target), non più solo margine sopra `fast`;
  2. _review = escalate con il `calibrated_set` allegato_ a System 2;
  3. mai calibrare sulle righe del fit; i voti `noul` self non contano per le bande di routing/choice;
  4. una decisione senza `calib_version` (artefatto assente/stale > N giorni) è degradare a cautela.
- **`AGENTS.md` / a-agentzero**: regola scritta che _consolida_ la policy attuale — i dati che arrivano
  ogni giorno alimentano il loop di calibrazione (rebuild), non riqualificazioni; LLM_EXTERNAL_MODE=0
  e freeze restano, e la banda calibrata è il modo in cui una famiglia guadagna autonomia.
- **`laya-cmd` / commit**: il voto `commit` (già 154 su mcp_choice, auto-quotidiano) entra nello
  stream di fit; la soglia statica 0.40 del comando commit diventa il fallback della banda finché
  `auto@target` è disponibile per la famiglia.

### 3.3 hal_system2 — il consumatore che chiude il loop

- **Payload di escalation**: quando System 1 dice _review_, l'handoff a System 2 (`system2_chat`,
  `escalation.py`) porta `calibrated_set` + `p_calibrated` + `calib_version`: System 2 lavora dentro
  l'insieme onesto (verifica le label del set) invece che contro un numero grezzo.
- **Voto automatico**: quando il verdetto di System 2 conferma/contraddice la scelta System 1 della
  stessa richiesta, scrive lui l'`outcome` via `laya_outcome` (source `system2`). È il pezzo
  chiave: _il pipeline si alimenta da solo_ senza aspettare il verdetto umano a mano.
- **`expert_router.py` / `lane_gate.py`**: selezione lane/esperto su `p_calibrated` e banda, non su
  euristiche di confidenza; un gate a precisione-target (Wilson) per le scorciatoie auto.
- **Coerenza FT**: `ft_gate.py` oggi filtra modelli in free tier — rinominare/chiarire (FT = fine-tune
  nell'articolo, non free tier) per evitare ambiguità nel canone.

### 3.4 hal_mcp_docs — stesso loop sul routing di capitolo

- `chapter_route` (System 1 a due livelli) + `chapter_outcome` (voto append-only) sono già la forma
  HAL della «famiglia di decisione». Applicare `fit_calibrate.py` agli eventi di route: temperatura
  per documento/famiglia di query, banda Wilson per `abstain → escalate` (oggi regola fissa), riga
  `route-events.jsonl` con `calib_version`.
- Mental model: la riusabilità della risposta materializzata (proof_count) è già «rebuild, not
  retrain» in scala locale; nessun fit aggiuntivo, solo telemetria di copertura.

### 3.5 hal_seo / enrichment (a-b2b) — gate a precisione-target

- **Gates SEO** (`meta_check`, `readability_gate`, dedup): dichiarare la precisione-target del gate e
  sostituire le soglie fisse con la regola Wilson (auto solo quando LB ≥ target, altrimenti flag per
  revisione). I voti arrivano dagli audit/rettifiche già tracciati (pattern `route-events.jsonl`).
- **Enrichment / ICP fit**: qui ha senso la _testa fitata_ dell'articolo: features dal testo
  (domain, nome, settore già nello SQLite master) + label dai lead confermati/scartati. Regola come
  nel pezzo: 32 test in CV, se la testa non batte chance E il gate euristico attuale → `NOT-KEPT`,
  resta la regola e il report lo dichiara. CPU-only, rebuild in ~1 s, nessuna GPU.

### 3.6 hal_memory — confidenza di recall calibrata

- Voto implicito: il contesto richiamato è stato usato/utile nella sessione (`retain`/`recall` +
  esito). Banda Wilson su `score` di recall per decidere auto-inject vs omissione, con artefatto
  di calibrazione per bank (un endpoint per bank = una famiglia).

### 3.7 hal_mcp_tools — host del fit opzionale

- Lo script `fit_calibrate.py` e `fit_head.py` (testine PCA+logreg pure-numpy/sklearn per
  enrichment/SEO, quando servono) vivono qui come tool deterministici (stessa categoria di
  `l2_analyze`, `skill_draft`): esito sintetico ≤4000 char, log su file, exit code veri.

### 3.8 hal_translate / hal_tts — N/A dichiarati

Nessun flusso di label quotidiane; la calibrazione continua non si applica. Documentare N/A (come
già fatto per int/e2e/parity nel harness) invece di inventare un loop.

## 4. Roadmap a fasi (ogni fase = slice, TDD prima del codice)

| Fase                          | Contenuto                                                                                                                                                                | Gate di uscita                                                                                                                                                                                         |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **P0 — calibrazione shadow**  | `fit_calibrate.py` (split per hash rowid, temperatura, Wilson, conformal), artefatto vN + sha256, colonna `calib_version`, target `make calibrate` + `check-calibration` | fixture sintetiche che riproducono le trappole del pezzo passano; ECE holdout migliora su mcp_choice e mcp_routing o `NOT-KEPT` onesto; il gate non cambia comportamento (shadow: logga banda e basta) |
| **P1 — consumo nel gate**     | `laya_gate`/`mcp_laya` usano artefatto (auto/review/escalate da Wilson), campi calibrati nei payload, sezione _calibration health_ nel report, skill laya v2.5           | parità k=2 ancora verde; regressione band peggiori di prima = CI rossa (test band-accuracy esistente)                                                                                                  |
| **P2 — loop chiuso System 2** | voto automatico da System 2, escalation con `calibrated_set`, lane/expert router su p_calibrated                                                                         | stream di voti cresce senza voti manuali; drift monitorato                                                                                                                                             |
| **P3 — fit heads**            | `fit_head.py` per enrichment ICP e gates SEO, hal_mcp_docs bands                                                                                                         | ogni testa pubblicata solo con CV che batte chance+engine, altrimenti NOT-KEPT nel report                                                                                                              |

## 5. Test di accettazione (anti-trappola, in stile a-harness)

1. **Fixture «ablation»**: dati sintetici dove il fit ingenuo sulle righe del fit darebbe auto 100% /
   ECE 0.26 → `fit_calibrate.py` deve rifiutare (status NOT-KEPT, exit 0, nessuna banda auto).
2. **Idempotenza**: rigenerazione senza dati nuovi = stessa versione (nessun bump silenzioso).
3. **Pavimento n**: banda con n < 30 → mai `auto`; n famiglia < 100 → solo temperatura, banda astenuta.
4. **Anti-Negroponte sul fit**: reinserire voti `noul` self nel fit di choice → artifact invariato
   (esclusi dal gate).
5. **Provenienza**: ogni riga di decisione con artefatto attivo ha `calib_version` pari al sha256
   dichiarato in `/health`.
6. **Retro-compat**: artefatto assente → comportamento identico a oggi (margini statici).

## 6. Rischi e decisioni aperte

- **n piccoli per banda**: la banda auto resterà vuota a lungo per le famiglie giovani — è il
  comportamento corretto (l'articolo: l'anello debole è lo stream di verdetto, non la matematica).
  Nessun auto per decreto: solo da Wilson.
- **Non-stazionarietà**: il drift di accuratezza tra finestre è già nel report; il bump
  dell'artefatto deve essere periodico (make calibrate + CI), altrimenti le bande si raffreddano
  come quelle dell'FT+CAL (auto 5%).
- **Voto System 2 che conferma se stesso**: i voti P2 devono marcare `outcome_source='system2'`
  ed essere ponderati/affiancati (non mescolati ciecamente) con quelli umani, per non replicare
  il bias self-fulfilling dei voti noul.
- **Doppia fonte di verità**: `calibration-table.json` (descrittiva, rigenerata dal report) vs
  `calibration-vN.json` (normativa, pinnata): quest'ultima comanda nel gate, l'altra resta nel
  report; la skill lo dichiara.

## 7. Perché l'articolo parla di noi

L'articolo nomina esplicitamente _laya_ («anche i nostri checkpoint laya di System 1 sono
fine-tune») e la sua stessa economia (CPU, ~1 s, rebuild, onestà statistica) coincide con i
principi HAL: CPU-first, zero token per il routing, telemetria obbligatoria, gate blindati da
guardie e CI. La proposta non cambia architettura né modelli: aggiunge il loop che trasforma
lo stream di voti — che HAL già raccoglie da 78k chiamate — in una banda di automisura
versionata per famiglia. La banda, non un modello più grande, è il prodotto.

## 8. Carte aperte (distribuite 2026-12-13, tag `#continuos-fit`)

| Repo                    | Carte                                                                     | Copertura §                                                           |
| ----------------------- | ------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| hal_gateway             | `HT-068` (P1), `HT-069` (P1), `HT-070` (P2), `HT-071` (P2), `HT-072` (P2) | §3.2 + §3.5 enrichment + §3.6 memory (lato registro: sidecar esterno) |
| hal_system1             | `T-CF110` (P1)                                                            | §3.1                                                                  |
| hal_system2             | `T1-07` (P1), `T2-27` (P2), `T2-28` (P2)                                  | §3.3                                                                  |
| hal_mcp_docs            | «Fit + Calibrazione continua sul routing di capitolo» (P2)                | §3.4                                                                  |
| hal_mcp_tools           | `MT-12` (P2)                                                              | §3.7                                                                  |
| hal_seo                 | «Gate a precisione target» (P2)                                           | §3.5                                                                  |
| hal_translate / hal_tts | nessuna carta                                                             | §3.8 (N/A dichiarati)                                                 |

Note operative:

- Il tag è mantenuto nella grafia richiesta (`continuos-fit`) per coerenza di grep tra i repo; per
  rinomarlo a `continuous-fit` basta un sed sui sei ToDo.md.
- `agent-todo.py` estrae i tag con regex `#(\w)+`: i tag con trattino non sono riconosciuti
  (bug tracciato in `HT-062`) — per il flush verso CHANGELOG usare il grep letterale del tag finché
  la regex non è sistemata.
