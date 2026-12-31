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

### Q4 — Come si delimita la finestra?
**A**: Parametri `last` / `since_days` (equivalente CLI `make -C /var/www/hal_gateway mcp-report`). Dichiara sempre la finestra usata quando citi numeri.

### Q5 — Se il log è vuoto o assente?
**A**: Il report dichiara copertura nulla e non produce numeri; un report con copertura parziale va etichettato come tale.

### Q6 — Chi ha chiamato?
**A**: I `tools/call` entranti portano `X-HAL-Caller`: il report raggruppa per caller. Senza header il caller resta un proxy — per thread reali propaga lo stesso `trace_id`.

### Q7 — Ci sono anche le latenze?
**A**: Sì: p50/p95 per server:tool, oltre a conteggi di chiamate ed errori — è la base per le decisioni di budget (HT-101: nessuna ottimizzazione prima di misurare).

### Q8 — Differenza con `make latency-budget`?
**A**: `mcp_report` osserva le chiamate MCP; `latency-budget` scompone il wall-clock di una sessione nei bucket `s1`/`s2`/`tools`/`gap` con la copertura dichiarata della telemetria.

### Q9 — Il log grezzo è versionato?
**A**: No: `events/mcp-calls.jsonl` è append-only e gitignored; retention e redazione seguono `docs/05_retention_redaction.md`. Nei report solo metadati aggregati, mai payload.

### Q10 — Come trovo una chiamata senza scopo?
**A**: Il raggruppamento per purpose mostra le righe vuote: sono il difetto del chiamante. Il gate `make mcp-gate` le fa fallire alla radice.

## Criteri di qualità
- **Grounding**: numeri citati solo da righe di report reali, con finestra dichiarata.
- **Completezza**: distingue copertura (quante chiamate) da esiti (errori/latenze).
- **Safety**: mai esporre payload di chiamata; solo metadati aggregati.
