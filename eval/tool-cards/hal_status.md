# Tool card — `hal_status` (hal_gateway)

- **Server**: hal_gateway (MCP HTTP, `http://laya.local:9090/mcp` per il facade; gateway su porta locale).
- **What it does**: Health-check del gateway: versione, trasporto, elenco dei tool MCP esposti dal gateway stesso. È la prima chiamata utile per verificare che il gateway risponda.
- **Inputs**: nessuno (chiamata semplice).
- **Output shape**: `{"status":"ok","server":"hal_gateway","version":"1.0.3","transport":"http","tools":[...]}` — `tools` elenca i tool del gateway; `version` è `SERVER_VERSION` in `mcp_hal_gateway.py`.
- **When the agent should call it**: per verificare la raggiungibilità del gateway prima di usare gli altri tool (health check di apertura sessione, diagnosi «il tool X non risponde: è il gateway o il server bersaglio?»); nel `mcp_registry.py status` per l'health check.
- **When NOT to use**: per il dettaglio di configurazione/porte dei singoli server MCP (usa `mcp_catalog`); per statistiche d'uso (usa `mcp_report`).
- **Expected answer (gold, verifica 2026-12-31)**: `status: "OK"` con `server: hal_gateway`, `version` = `SERVER_VERSION` nel codice (oggi `1.0.3`), `transport: "http"` e l'elenco dei 6 tool esposti; nessuna chiamata a backend esterni, zero crediti.

## Q&A

### Q1 — Il gateway MCP è vivo: come verifico?

→ `hal_status` (o `python3 mcp_registry.py status hal_gateway`). Risponde `status: ok` con versione, trasporto e i tool esposti: `hal_status, mcp_call, mcp_catalog, mcp_report, skill_read, skills_list`.

### Q2 — Che versione ha il gateway?

→ `version` nella risposta di `hal_status` (es. `1.0.3`); è la versione del server MCP, non quella del canone agenti (quella si legge nei bundle/frontmatter o in `toth-index.json`).

### Q3 — Esiste un tool `get_version` del gateway?

→ No: `get_version` è un tool di un altro server, il gateway non lo espone. Per la versione del gateway usa `hal_status`.

### Q4 — Quali tool espone il gateway?

→ L'array `tools` della risposta di `hal_status` è la fonte: `skills_list`, `skill_read`, `mcp_catalog`, `mcp_call`, `mcp_report`, `hal_status`. Se un tool non è in quella lista, non è chiamato tramite il gateway.

### Q5 — Differenza tra `hal_status` e `mcp_catalog`?

→ `hal_status` = stato del gateway stesso (vivo? quale versione? quali tool miei). `mcp_catalog` = guida degli altri server MCP (endpoint, auth, tool, when_to_use di ciascuno).

### Q6 — `hal_status` consuma crediti?

→ No: è un health check locale del gateway, nessuna chiamata a backend esterni.

### Q7 — Il gateway è down: cosa fa il registry?

→ `mcp_registry.py call` gestisce il fallimento in transito; `hal_status` stesso non risponde se il gateway è giù — in quel caso usa `python3 mcp_registry.py status <server>` per l'health check diretto del singolo server.

### Q8 — Il gateway è autorizzato a parlare con i backend?

→ Sì: il gateway è un consumer legittimo degli MCP (facade, registry) e la sua auto-identificazione non viola il perimetro; i tool backend (laya__, vega__, sthiti_*) restano in `proxy_deny` per la chiamata diretta via proxy.

### Q9 — A cosa serve in pratica?

→ Diagnosi rapida della catena di accesso: se `hal_status` OK ma un tool fallisce, il problema è del server bersaglio (→ `mcp_catalog`); se `hal_status` fallisce, è il gateway (→ porta, token, processo).

### Q10 — Come si chiama via CLI?

→ `python3 mcp_registry.py call hal_gateway hal_status '{}' --purpose "health check gateway"` — oppure `mcp_registry.py status hal_gateway`, che è la scorciatoia con endpoint/auth già risolti dal registro.

## Criteri di qualità

- 10 coppie Q&A realistiche (source: `tool_hal_status` in `mcp_hal_gateway.py`; `mcp_registry.py` status).
- Versione, tool esposti e forma della risposta verificabili eseguendo la chiamata.
