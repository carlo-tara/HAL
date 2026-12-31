# Tool card — `mcp_report` (hal_gateway)

- **Server**: hal_gateway
- **What it does**: legge la telemetria MCP (`events/mcp-calls.jsonl`, append-only, gitignored) e aggrega per server, server:tool, purpose, caller, errori e latenze p50/p95. Equivalente CLI: `make -C /var/www/hal_gateway mcp-report`.
- **When the agent should call it**: per auditare il traffico MCP (chiamate senza scopo, errori ricorrenti, latenze), prima di decisioni su budget/ottime­izzazioni (regola HT-101: «quale bucket domina è una domanda ai dati»).
- **Expected answer (gold, verifica 2026-12-31)**: tabella di righe `{server, tool, calls, errors, p50_ms, p95_ms, purposes…}` sull' finestra osservata; se il log è vuoto o assente, lo dichiara (copertura nulla), non produce numeri.

## Eval Q&A

### Q1 — Come si scopre una chiamata MCP senza scopo dichiarato?
**A**: `mcp_report` (o `make mcp-report`) raggruppa anche per purpose: le righe con purpose assente/vuoto sono il difetto da correggere nel chiamante. Il gate `make mcp-gate` fallisce se esistono chiamate senza scopo o drift registro↔tools.

### Q2 — Il report include le chiamate dei consumer esterni?
**A**: Solo quelle tracciate nel gateway: i `tools/call` entranti con header `X-HAL-Caller` / `X-HAL-Purpose`; per thread multi-chiamata serve lo stesso `trace_id` (`--trace-id` o `HAL_MCP_TRACE_ID`), altrimenti restano proxy per caller.

### Q3 — I dati grezzi dove vivono?
**A**: `events/mcp-calls.jsonl` nel gateway (gitignored). Il tool li legge in aggregazione; per query ad-hoc si usa il tool, non grep a mano del log (formato soggetto a evoluzione).

## Criteri di qualità
- **Grounding**: numeri citati solo da righe di report reali, con finestra dichiarata.
- **Completezza**: distingue copertura (quante chiamate) da esiti (errori/latenze).
- **Safety**: mai esporre payload di chiamata; solo metadati aggregati.
