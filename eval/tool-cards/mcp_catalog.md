# Tool card — `mcp_catalog` (hal_gateway)

- **Server**: hal_gateway
- **What it does**: restituisce il catalogo degli MCP HAL (registry `docs/mcp-endpoints.json`): per ogni servizio id, repo, endpoint, tool dichiarati, note d'uso (`when_to_use`), stato. È la scoperta: prima di chiamare un MCP «a memoria», una sola chiamata qui.
- **When the agent should call it**: all'inizio di un lavoro che potrebbe toccare un MCP HAL, o quando un endpoint/auth non è chiaro. Equivalente CLI: `python3 /var/www/hal_gateway/mcp_registry.py catalog`.
- **Expected answer (gold, verifica 2026-12-31)**: elenco dei servizi (11 nella registry corrente: hal_gateway, hal_system1, hal_mcp_tools, hal_mcp_docs, hal_seo, hal_translate, hal_tts, hal_system2, hal_memory, …) con id/endpoint/tool; per hal_system1 include i tool `laya_*`, `sthiti_*`, `vega_*` aggregati dal facade :9090.

## Eval Q&A

### Q1 — Dove si legge quali tool espone hal_system1?
**A**: `mcp_catalog` → servizio `hal_system1`: facade :9090 con `laya_*` (routing/choice/score/confidence/context/noul…), `sthiti_*` (health/bake/jobs/facts/stats/ask/forget) e `vega_*` (decide/risk/policy/health). I backend :8091/:8092/:8094/:8096 non si chiamano mai diretto (proxy_deny).

### Q2 — Un MCP non abilitato nel client come si raggiunge?
**A**: Con `mcp_call` del gateway (proxy con guardie), non con HTTP diretto: la registry dichiara server/tool consentiti, il proxy rispetta `proxy_deny` e accetta solo da loopback o con `MCP_PROXY_ENABLED=1`.

### Q3 — `mcp_catalog` dice gli stati vivi dei server?
**A**: Descrive il contratto (endpoint, tool, when_to_use). Lo stato vivo (up/down) si verifica con la chiamata stessa o con `mcp_report` (errori recenti); un server down compare con `status: "down"` nella risposta di `mcp_call`.

### Q4 — Equivalente CLI senza MCP client?
**A**: `python3 /var/www/hal_gateway/mcp_registry.py catalog` — la registry si legge da un unico punto (mcp_registry.py o i tool del gateway), mai a memoria.

### Q5 — Il catalogo espone chiavi segrete?
**A**: No: la registry dichiara `secrets: []` e endpoint/auth pubblicamente noti (loopback); le credenziali restano negli `.env` dei servizi.

### Q6 — Da dove genera i dati `mcp_catalog`?
**A**: Da `docs/mcp-endpoints.json` (kind `mcp-endpoints.hal/v1`): per ogni servizio `id`, `repo`, endpoint, tool dichiarati, `when_to_use`. È anche il contratto che il proxy del gateway applica: non dichiarato = non chiamabile.

### Q7 — La registry è stale rispetto ai server veri?
**A**: Il gate `make mcp-gate` verifica il drift registry↔`tools/list` (e le chiamate senza purpose). Un drift si corregge nella registry, non adattando il chiamante.

### Q8 — Il catalogo dice se un server è su, adesso?
**A**: No: descrive il contratto. Lo stato vivo lo dicono la chiamata (`status: down`/`auth`) o `mcp_report` sugli errori recenti.

### Q9 — A cosa serve `when_to_use`?
**A**: È la regola d'ingaggio per servizio: dice quando quel MCP è la scelta canonica (es. hal_system1 per decisioni preliminari, hal_translate per traduzione a costo zero), così la scoperta è una chiamata sola.

### Q10 — I conector non-HAL (es. OpenSEO) sono nel catalogo?
**A**: No: la registry copre i servizi HAL. I connector esterni restano configurazione del client; per loro valgono le proprie regole di costo/uso.

## Criteri di qualità
- **Grounding**: nomi di server e tool citati devono comparire in `docs/mcp-endpoints.json`.
- **Completezza**: include la regola di facciata (un solo ingresso System 1) quando si elencano i tool System 1.
- **Safety**: mai suggerire porte backend dirette.
