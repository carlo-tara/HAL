# Baseline Zed su Qwen 3.8 Flash — runbook del braccio `zed`

Il pilota regge solo se Zed e Pi girano sullo stesso modello:
`orcarouter/qwen/qwen3.8-flash` (Qwen 3.8 Flash), lo stesso di questa sessione.
Se Zed usa un modello diverso, fermare e riallineare (`doctor` lo ricorda).

Per ogni task, nell'ordine:

1. **Snapshot** (stesso criterio dei bracci Pi):
   `git -C /var/www/hal_gateway worktree add --detach /var/www/hal_gateway/benchmark/pi/runs/zed-T05/ws HEAD`
   (sostituire T05; aprire la worktree in Zed come progetto).
2. **Telemetria**: nei comandi terminale della sessione esportare
   `HAL_MCP_CALLER=zed HAL_MCP_TRACE_ID=pp-T05-zed` prima di invocare
   `mcp_registry.py` — le chiamate entrano in `events/mcp-calls.jsonl`
   attribuite al braccio.
3. **Eseguire il seed** del task (testo in `tasks.jsonl`) senza consultare i
   deliverable dei bracci Pi; annotare tempo parete, token/costo dal cruscotto
   OrcaRouter (chiave dedicata della sessione Zed) e le interventi umani.
4. **Registrare** dal repo principale (from /var/www/hal_gateway):

   ```sh
   python3 benchmark/runner/pi_run.py record --task T05 --arm zed --tier medium \
     --model orcarouter/qwen/qwen3.8-flash \
     --wall-s <sec> --input <tok> --output <tok> --cache-read <tok> --cost <eur> \
     --mcp-calls <n> --interventions <n> [--no-pass] [--note \"...\"]

   Il `--cost` è facoltativo: col piano reale in `cfg.pricing` (flat: $17 per
   80.000 token, cache letta inclusa) il costo di riferimento è calcolato dai
   token con `python3 benchmark/runner/pi_run.py recalc-cost --all`.
   ```

5. **Pulire**: `git -C /var/www/hal_gateway worktree remove --force benchmark/pi/runs/zed-T05/ws`.

Nota `--model`: la riga Zed dichiara il modello usato davvero; se in Zed è
attivo un Qwen con slug diverso da `qwen/qwen3.8-flash` (es. varianti di
deployment), registrarlo esattamente com'è e segnalarlo nel report — il
`pari modello` va dimostrato riga per riga, non presupposto.

## Modalità seriale (subagent) — per wall confrontabili

Il batch parallelo deforma il wall (include coda di concorrenza). Versione
seriale, orchestrata dall'agente (non lanciabile da bash: serve il tool di
delega del client):

1. ricreare gli snapshot: `for T in T01 ... T12; do git -C $REPO worktree add --detach $REPO/benchmark/pi/runs/zed-$T/ws HEAD; done`
2. **uno spawn alla volta** (mai in parallelo), stesso prompt/label
   `zed-baseline Txx`, worktree come unico luogo di lavoro;
3. registrare fp/tier come sopra (token/cost dal dashboard, se noti);
4. allineare i wall veri dal DB (creato→chiuso, seriali = durata pulita):
   `python3 benchmark/runner/pi_run.py zed-durations --since <ISO del lancio> --apply`
5. rimozione worktree a fine serie.

Con le run seriali `updated−created` è la durata del task; col parallelo era
solo un upper bound (il report lo diceva: «indizio, non prova»).

## Braccio pi ACP — MISURATO (adapter svkozak/pi-acp)

Pi non ha ACP nel monorepo, ma **svkozak/pi-acp** (npm, nel registry ACP di
Zed) è l'adapter reale: JSON-RPC NDJSON su stdio ↔ figlio `pi --mode rpc`.
Stato 2027-01-02: `pi-acp@0.0.36` + `pi 1.12.0` installati a host; registered
in `~/.config/zed/settings.json` (`agent_servers.Pi ACP`, env
`QWEN_API_KEY={env:QWEN_API_KEY}`, `PI_ACP_PI_ARGS="--model
qwen-tp/qwen3.8-flash --thinking off --no-extensions"`).

Due modi di misurarlo:

1. **Headless**: `python3 benchmark/runner/pi_acp_run.py [--tasks T01,...]` —
   client ACP stdlib; righe `arm=pi_acp` nella stessa history (stopReason,
   tool call, costi da `usage_update` USD con fallback file di sessione, HOME
   isolata per run).
2. **Interattivo in Zed**: picker agente → "Pi ACP" (o `zed: acp registry`).
   Wall da `pi_run.py zed-durations` (i thread Zed finiscono in threads.db);
   costi dal file di sessione pi (~/.pi/agent/sessions) o telemetry.

**Lane di costo**: l'ACP punta `qwen-tp/qwen3.8-flash` = Token Plan
(`token-plan.maas.qwencloudapi.com/compatible-mode/v1`, verificato: 25 modelli,
ping ok, `usage_update` $0.0001025/ping ≈ 31× sotto listino). Così il braccio
ACP paga LA STESSA lane di Zed: il confronto costo non è più un artefatto di
listini diversi. Nota: qwen-tp ha reasoning nativo nascosto (ping: 45 reasoning
token su risposta "pong") → `--thinking off` non lo azzera; per il §9
"pari modello" stretto il riferimento resta il confronto zed↔pi di listino.

Al termine dei 12 task: `python3 benchmark/runner/pi_report.py`.
