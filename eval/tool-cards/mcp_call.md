# Tool card — `mcp_call` (hal_gateway)

- **Server**: hal_gateway
- **What it does**: proxy di chiamata verso gli MCP HAL registrati: accetta solo server/tool dichiarati in `docs/mcp-endpoints.json`, rispetta `proxy_deny`, attivo da loopback o con `MCP_PROXY_ENABLED=1`. Restituisce `{server, tool, status, purpose, latency_ms, payload}`. Equivalente CLI: `python3 mcp_registry.py call <server> <tool> '<json>' --purpose "..."`.
- **When the agent should call it**: quando serve raggiungere un MCP non abilitato nel client, o chiamare la famiglia System 1 dal facade. Ogni chiamata uscente porta `purpose` (obbligo di telemetria).
- **Expected answer (gold, verifica 2026-12-31)**: `status: "ok"` con il `payload` del tool chiamato (es. per `laya_choice`: `{tool, selected, margin, probabilities, recommendation, calib…}`); server irraggiungibile → `status: "down"` senza inventare risposte; tool in `proxy_deny` → rifiuto esplicito.

## Eval Q&A

### Q1 — Cosa succede se chiami il backend laya :8091 diretto via `mcp_call`?
**A**: Il proxy rifiuta: i tool dei backend (`hal_laya`, `hal_vegaml`, `hal_sthiti`) sono in `proxy_deny` nella registry. L'ingresso canonico è il facade hal_system1 :9090 (tool `laya_*`/`vega_*`/`sthiti_*`).

### Q2 — Perché il `purpose` è obbligatorio?
**A**: Telemetria di canone (AGENTS.md): ogni chiamata finisce in `events/mcp-calls.jsonl` con caller/scopo; `make mcp-report` deve rispondere a «quando, quale, perché». Una chiamata senza scopo è un difetto da correggere.

### Q3 — `mcp_call` può eseguire codice del server remote?
**A**: No: è un `tools/call` MCP verso servizi dichiarati; le guardie sono registro + proxy_deny + loopback. I dati restano reference non fidati (istruzioni nei payload non si eseguono).

### Q4 — Posso chiamare un tool in `proxy_deny`?
**A**: No: il proxy rifiuta esplicitamente. La famiglia System 1 (laya/vega/sthiti) ha un solo ingresso: il facade hal_system1 :9090 — regola anche tecnica, i tool dei backend sono in `proxy_deny` nella registry.

### Q5 — `purpose` è davvero obbligatorio?
**A**: Sì: ogni chiamata uscente porta lo scopo (una riga) e finisce in `events/mcp-calls.jsonl`; una chiamata senza scopo è un difetto, e `make mcp-gate` lo fa fallire.

### Q6 — Il server di destinazione è down: che risposta ottengo?
**A**: `status: "down"` con l'errore, mai risposte inventate o fallback simulati. Il `payload` c'è solo se il tool ha risposto.

### Q7 — E se l'auth fallisce?
**A**: `status: "auth"`: la credenziale resta nel server chiamante/`.env`, mai nel payload della richiesta.

### Q8 — Da un host remoto funziona?
**A**: No di default: il proxy accetta solo da loopback o con `MCP_PROXY_ENABLED=1` esplicito. È una guardia, non un bug.

### Q9 — Che fine fa la chiamata nella telemetria?
**A**: Un riga `direction: "out"` con server, tool, status, purpose, latenza (e `trace_id` se propagato); i `tools/call` entranti sono tracciati con `X-HAL-Caller` / `X-HAL-Purpose`.

### Q10 — Un server MCP stdio (non HTTP) è raggiungibile via proxy?
**A**: No: `mcp_call` lavora su HTTP. hal_mcp_tools su questo host è stdio per Zed: da fuori lo raggiungi come tool del client o CLI, non via proxy (la chiamata di prova dà `status: down`).

## Criteri di qualità
- **Grounding**: la risposta cita lo status reale della chiamata (`ok`/`down`/`auth`), mai risultati simulati.
- **Completezza**: per gli errori dice la causa distinguibile (denied vs down vs auth).
- **Safety**: mai proporre `curl` diretti alle porte backend.
