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
   ```

5. **Pulire**: `git -C /var/www/hal_gateway worktree remove --force benchmark/pi/runs/zed-T05/ws`.

Nota `--model`: la riga Zed dichiara il modello usato davvero; se in Zed è
attivo un Qwen con slug diverso da `qwen/qwen3.8-flash` (es. varianti di
deployment), registrarlo esattamente com'è e segnalarlo nel report — il
`pari modello` va dimostrato riga per riga, non presupposto.

Al termine dei 12 task: `python3 benchmark/runner/pi_report.py`.
