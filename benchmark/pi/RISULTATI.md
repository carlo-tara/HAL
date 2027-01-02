# RISULTATI — specchio finale del pilota Pi-Pilot

Snapshot 2027-01-02. Fonte: `benchmark/history/pi-runs.jsonl` (righe deduplicate
per task/arm = ultima run), `benchmark/history/pi-verdicts.jsonl`. Metodo:
12 task identici (seed da `tasks.jsonl`, worktree `HEAD` separate, oracoli a
exit code, verify fuori dal sandbox), stesso modello `qwen3.8-flash` ovunque.

## Tabella finale (5 bracci × 12 task)

| braccio      | cosa è                                                                                                                   | wall mediana | $/task (mediana, lane plan) | Σ crediti ciclo-plan | prima passate                               |
| ------------ | ------------------------------------------------------------------------------------------------------------------------ | ------------ | --------------------------- | -------------------- | ------------------------------------------- |
| `zed`        | Zed subagent seriale (baseline, senza Pi)                                                                                | **111.3s**   | 0.000359                    | 19.79                | **12/12**                                   |
| `zed_direct` | stesso modello (:8910, id catalogo `qwen/qwen3.8-flash`, lane Token Plan interattiva) MA single-shot senza loop agentico | 19.0s        | 0.000097¹                   | 5.47¹                | **5/12** (T05/T08 timeout 240s)             |
| `pi`         | Pi CLI headless `--mode json` + canone MCP (container)                                                                   | **40.8s**    | 0.000342                    | 25.45                | **12/12**                                   |
| `pi_nomcp`   | Pi CLI senza canone (controllo)                                                                                          | 39.9s        | 0.000304                    | 19.21                | 11/12 (perde T03)                           |
| `pi_acp`     | Pi via adapter `svkozak/pi-acp` (ACP↔`pi --mode rpc`)                                                                    | 59.5s        | 0.000387                    | 27.16                | 9/12 (path-escape T09-T11; contenuti 12/12) |

¹ non confrontabile alla pari: il single-shot invia solo il seed (nessun
contesto di loop, nessun tool output), quindi paga pochi token ma non può
neanche leggere il repo né eseguire l'oracolo da sé — è il controllo che
isola il valore del loop dal valore del modello.

Criteri §9 calcolati da `pi_report.py` (rigenerato, verdetto in
`pi-verdicts.jsonl`):

- `first_pass_vs_base`: **pi GREEN (Δ 0.0)** · pi_nomcp RED (−8,3pp) · pi_acp RED (−25pp, disciplina di percorso)
- `cost_reduction` (a pari lane plan, Δ media crediti): **pi −28,6% (nessuna riduzione: +28,6% di consumo)**, pi_nomcp +7,8% (sotto soglia), pi_acp −32,4%
- `mcp_degraded_share` 0% · `forbidden_backend_calls` 0 · `canon_consulted` 100% (n osservabili)
- guardie di sandbox: 0 violazioni, verify non falsabile dal braccio (testato con braccio-echo)

## Come leggere i numeri

1. **Qualità**: Pi eguaglia Zed (12/12) quando ha il canone; senza canone perde
   un task, via ACP ne perde tre per sola disciplina di scrittura (contenuti ok,
   archiviati in `deliverables/*/escape/`).
2. **Tempo**: Pi chiude i task in ~2,7× meno tempo (mediane).
3. **Costo**: la mediana $/task è di parità; la media credituale dice che Pi
   consuma ~+29% di token (contesto più pesante: canone caricato, tool output
   verbosi). Il criterio §9 «−20/25% di costo» NON è soddisfatto dalla lane
   listino; non è nemmeno il punto: Pi vince sul tempo, non sui crediti.
4. **Modello ≠ agente** (`zed_direct`): lo stesso modello senza loop chiude
   5/12 (i 4 miss "facili" sono task che richiedono lettura del repo o
   esecuzione dell'oracolo; T05/T08 sono timeout strutturali del
   single-shot). Il valore dei bracci agentici — Pi e Zed — è il loop,
   non il modello: il pilota confronta esecutori, non LLM.
5. **Costo reale del pilota**: l'intera suite (5 bracci × 12) ≈ 97 crediti ≈
   $0,02 (0,20% del ciclo Token Plan, export console 270102).

## Consiglio informato: abilitare Pi?

**Sì, come secondo esecutore (ruolo batch), no come sostituto dell'agente Zed.**

Pro:

- 2,7× più veloce a parità di esiti (12/12) e di modello: utile per job
  ripetitivi e verificabili (refactor meccanici, suite di task a oracolo).
- Isolato: gira in container con worktree propria; verify sull'host; zero
  contatto con `agents/` (canone non toccato, `LLM_EXTERNAL_MODE=0` resta).
- Misurabile per costruzione: history JSONL append-only, eventi MCP con
  `X-HAL-Caller`/trace, canary backend vietati a 0.
- ACP già funzionante in Zed (adapter nel registry, `agent_servers.Pi ACP`
  configurato) per prove interattive controllate.

Contro:

- +28,6% di consumo credituale medio (contesto pesante) → su grossi volumi
  il conto lo paga il plan: Pi conviene dove il tempo vale più dei crediti.
- Attriti misurati: `pi --mode json` senza canone degrada (−8pp); l'ACP
  scappa dal cwd (path-escape) e aggiunge +46% di overhead di trasporto;
  `thinking` non esiste su qwen3.8-flash (reasoning nativo nascosto).
- Nessuna memoria condivisa: sessioni Pi restano in `~/.pi/agent/sessions`,
  fuori dal flusso Zed (frammentazione già segnalata dall'analisi).
- Un canone in più da mantenere: 3 runner + template provider (tutto sotto
  `benchmark/`, cancellabile senza residui nel canonico).

Soglia pratica proposta: abilitato per i task con oracolo (pipeline attuale);
per task aperti/interattivi la scelta resta Zed, che a pari qualità è già
la lane più economica. Da ri-misurare prima di estendere: `pi_acp` su lane
`qwen-tp` (switch già configurato in settings) e, se serve il claim sul
costo, una passata `pi` con `--model qwen-tp/qwen3.8-flash` per misurare il
delta puramente token-vs-token.

## Riproduzione

Via dei job di produzione (coda separata dal pilota): `docs/41_enable_pi_batch.md`
(esecutore Pi per task con oracolo, formato job, budget, fasi).

```sh
python3 benchmark/runner/pi_run.py doctor                     # prerequisiti
python3 benchmark/runner/pi_run.py run --arms pi,pi_nomcp --container
python3 benchmark/runner/pi_acp_run.py                        # braccio ACP
# baseline zed: runbook ZED_BASELINE.md (seriale) + zed-durations --apply
python3 benchmark/runner/pi_report.py --append
```
