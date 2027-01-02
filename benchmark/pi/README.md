# Pi-Pilot — misurare l'integrazione di Pi senza toccare il canone

Pilota a bracci confrontabili, derivato da `docs/Analisi integrazione Pi in HAL.md` (§7–§9).
Tutto vive sotto `benchmark/`: nessuna modifica ad `agents/`, nessun runtime alternativo,
nessun target nel Makefile radice (specchio CI). Al termine del pilota si cancella questa
directory e la history, il canone resta pulito.

## Idee di fondo

1. **Attribuzione, non raccolta.** Le chiamate MCP dei bracci finiscono nella stessa
   `events/mcp-calls.jsonl` del gateway tramite `HAL_MCP_TRACE_ID` / `HAL_MCP_CALLER`
   (letti da `mcp_registry.py`) e gli header `X-HAL-Caller` / `X-HAL-Trace-Id` /
   `X-HAL-Purpose` scritti nel `.pi/mcp.json` della worktree da `pi_run.py`.
   `make mcp-report` e `latency_budget.py` vedono il pilota senza modifiche.
2. **Verità di costo anche per Zed.** Il braccio `zed` non è strumentabile: la baseline
   si registra con `pi_run.py record` usando i numeri del dashboard OrcaRouter
   (chiave dedicata per run, ruotata) — il costo non è un'opinione.
3. **Esiti meccanici.** Ogni task di `tasks.jsonl` ha un `verify_cmd` a exit code
   (pytest, grep, oracoli in `fixtures/`). La "prima passate" della §8.2 è quindi
   riproducibile, non un giudizio.
4. **Lane di billing (correzione 2027-01-02).** Il braccio `zed` consuma il Token
   Plan Qwen Cloud (Individual Standard: 80.000 crediti = $17 → $0.0002125/credito;
   tariffa diurna 60/188/12 cr per 1M in/out/cache; sconto notte: **40%** secondo
   il console export del 2027-01-02 — i docs del 2026-12-13 riportavano 60%, da
   rimisurare), gli arm Pi pagano listino OrcaRouter. Confrontare i $ di lane
   diverse è un artefatto: il report calcola `cost_plan` per ogni riga (token ×
   stessa tariffa credituale) e `cost_reduction` usa quella, in lane coerente. I
   token zed vengono da `telemetry.log` di Zed (evento `Usage Updated`, join su
   `thread_id`, max per `prompt_id` perché gli snapshot sono cumulativi).
   Coerenza col console export: consumo ciclo = 28.697 (piano) + 19.972 (pack)
   ≈ 48.670 crediti; l'intera suite dei 4 bracci vale ~92 crediti (~$0,02):
   il benchmark è statisticamente irrilevante sul piano e non isolabile dal
   resto del ciclo — per future verifiche usare il filtro "Group by Model".

## Bracci

Corrispondenza con i bracci B1/B2/B3 del documento (§8.1): `zed`=B1, `pi`=B2,
`pi_acp`=B3; `pi_nomcp` è un braccio di controllo aggiunto per isolare il
contributo del canone MCP.

| braccio    | cosa fa                                                  | automatizzato        |
| ---------- | -------------------------------------------------------- | -------------------- |
| `zed`      | Zed Agent, stesso modello, stessa chiave                 | no → `record`        |
| `pi`       | `pi --mode json` headless, canone MCP via `.pi/mcp.json` | sì (`run`)           |
| `pi_nomcp` | stesso modello, `--no-mcp`, senza contesto               | sì (`run`)           |
| `pi_acp`   | adapter `pi-acp` (ACP↔`pi --mode rpc`, registry Zed)     | sì → `pi_acp_run.py` |

## Prerequisiti (verificare prima del primo run)

- Node.js ≥ 22 e `pi` installato: `curl -fsSL https://pi.dev/install.sh | sh`
  (pacchetto `@earendil-works/pi-coding-agent`).
- Provider: modello del pilota = canone: `ACTIVE_MODEL_NAME = "Qwen 3.8 Flash"`
  (impostato il 2027-01-02 in `global_config.py`, gate `eval-shadow` verde), che
  per Pi è `orcarouter/qwen/qwen3.8-flash` (`expected_model`). Il _pari modello_
  (§8.2) va mantenuto allineando le tre sedi nella stessa transazione se il
  canone cambiasse. `ORCAROUTER_API_KEY` letta dall'ambiente o da
  `/var/www/hal_system2/.env`. In `~/.pi/agent/models.json` il provider
  custom va dichiarato con nome esattamente `orcarouter`
  (base `https://api.orcarouter.ai/v1`), perché `--model` vuole
  `<provider>/<id>`. Verifica: `pi --list-models` e `doctor` (che confronta
  contro `expected_model`).
- Gateway MCP su `:8084` (`make mcp-http`) e facade System 1 su `:9090`;
  `MCP_API_KEY` opzionale (bearer sui server se presente).
- `pi mcp list` dalla worktree esce 0 → salute della superficie MCP misurata.
- pytest disponibile nel venv di progetto.

## Container (confine reale per i bracci Pi)

Pi **non ha permission system** (README upstream) e i suoi tool bash/worktree
girano con i permessi del processo: su host nudo il confine è solo la worktree
git. Con `--container` (o `container.enabled=true`) il wrapper esegue il braccio
in `docker run --rm`:

```sh
docker build -t pi-pilot:latest -f benchmark/pi/container/Containerfile benchmark/pi/container
python3 benchmark/runner/pi_run.py run --arms pi --container
```

Cosa fa il wrapper: monta la worktree in `/work` (rw: l'agente deve scrivere i
deliverable) e `sessions/<arm>` in `/pi-sessions`; HOME su tmpfs (nessuna
persistenza tra run); `~/.pi/agent/models.json` montato read-only se esiste
(`mount_models`); env passati: `ORCAROUTER_API_KEY`, `MCP_API_KEY`, più
`HAL_MCP_TRACE_ID`/`HAL_MCP_CALLER` con il valore della run; limiti CPU/mem/pids
da `container.limits`; `--network host` (solo Linux: è così che dentro il
container `127.0.0.1:8084/:9090` sono il gateway dell'host — su macOS servirebbe
`host.docker.internal` + override `gateway_url`, dichiaralo nel report se usi
macchine diverse).

La **verify resta sull'host**: il container isola il modello, non l'oracolo —
così un braccio non può rendere verde il proprio test riscrivendo `tasks.jsonl`
(ne vede solo una copia nella worktree). Al timeout il wrapper esegue
`docker kill` (killare il client docker non ferma il container).

Per l'hardening estremo (shell in tmpfs, niente mount rw sul repo) la strada è
upstream `docs/containerization.md`; nel pilota il worktree + container è il
livello accettato, e i deliverable si rivedono comunque (§7).

## Flusso di lavoro

```sh
# 0. sanità (binario pi, gateway, config, task, pytest) + provider OrcaRouter
python3 benchmark/runner/pi_run.py setup        # installa ~/.pi/agent/models.json
python3 benchmark/runner/pi_run.py doctor

# 1. bracci automatizzati (12 task × 2 bracci ≈ una sessione)
python3 benchmark/runner/pi_run.py run --arms pi,pi_nomcp
# un task alla volta, per debug: --tasks T05 --keep-ws

# 2. baseline Zed: eseguire i 12 task in Zed sul Qwen 3.8 Flash
#    (runbook per-task in ZED_BASELINE.md) e registrarli:
python3 benchmark/runner/pi_run.py record --task T05 --arm zed --tier medium \
    --model orcarouter/qwen/qwen3.8-flash \
    --wall-s 480 --input 52000 --output 2100 --cache-read 140000 \
    --mcp-calls 6 --interventions 0
#    (il --cost manuale è facoltativo: v. cfg.pricing flat + recalc-cost --all)

# 3. report e verdetto (soglie pre-registrate in config.thresholds, §9)
python3 benchmark/runner/pi_report.py --append
```

Criteri calcolati: `cost_reduction` (≥20%), `first_pass_vs_base` (≥ baseline −5pp),
`mcp_degraded_share` (≤10% run con stati error/offline/timeout),
`forbidden_backend_calls` (0 uscite dirette verso `hal_laya`/`hal_vegaml`/`hal_sthiti`),
`canon_consulted` (≥75% dei task canon, da tool osservati negli eventi).

## Artefatti

- `tasks.jsonl` — manifest: seed, `verify_cmd`, tier, `canon_evidence`.
- `fixtures/` — oracoli red-by-design (bug cron, flag mancante, stub non implementato)
  e `verify_services.py`.
- `config.json` — bracci, flag Pi (centralizzati: se un flag cambia con una release,
  si corregge qui), header, soglie §9, percorsi.
- `models.json` — template del provider `orcarouter` (chiave solo via
  `${ORCAROUTER_API_KEY}`, mai su disco); installato da `setup` in
  `~/.pi/agent/models.json`, che è anche ciò che il container monta ro.
- `ZED_BASELINE.md` — runbook del braccio Zed sul Qwen 3.8 Flash (snapshot,
  telemetria, comando `record` per task).
- `runs.jsonl` (sotto `benchmark/history/`) — una riga per run: costo/token da
  `pi --mode json` (`usage` cumulativo per risposta, sommato ai `message_end`),
  wall, verify, `first_pass`, retry/compaction/abort, tool osservati, traccia.
- `sessions/` — stream JSONL grezzi di ogni run (evidenza, gitignored).
- `deliverables/<run_id>/` — output prodotti dal task, per il giudizio qualitativo
  e la revisione (§7: revisione leggera richiesta sempre).
- `runs/` — worktree temporanee (gitignored, rimosse dal wrapper; `--keep-ws` per tenere).

## Limiti dichiarati (non sono difetti del pilota)

- I token del braccio `zed` vengono dal provider, non dal client: registro manuale.
- `latency_budget.py` resta per-braccio via caller/trace; il `gap` nel report è un
  proxy calcolato sugli stessi eventi, non la suddivisione interna del client.
- `canon_consulted` è meccanico solo quando il canone è stato letto **via MCP**;
  letture di file in worktree restano visibili solo nei deliverable.
- Bracci Pi senza container: worktree è il confine git, non di sicurezza
  (uso solo su host controllato); con `--container` il confine reale è il
  runtime e i limiti sono quelli dichiarati in config.
- Il pilota confronta costi di _esecuzione_, non di setup: la configurazione
  provider/Pi del `zed` è considerata data.

## Pulizia

`rm -rf benchmark/pi benchmark/history/pi-*.jsonl benchmark/runner/pi_*.py` e
`git worktree prune` riportano il repo allo stato precedente. Nessuna guardia di
canone è stata toccata: niente registry, niente Makefile, niente `agents/`.
