# HAL telemetry → OTel GenAI semantic conventions (mapping spec)

Mappa di sola lettura per un futuro exporter OTLP: **nessun import OpenTelemetry ora, nessuna dipendenza nuova**. Scopo: rendere `events/mcp-calls.jsonl` convertibile in trace senza ridisegnare la telemetria.

Fonti (pin per URL, licenze in [vendor-source-pins.md](../../a-agentzero/references/vendor-source-pins.md)):

- https://github.com/anthropics/claude-cookbooks/blob/main/observability/opentelemetry_tracing.ipynb (MIT) — pattern: uno span per call LLM/tool, attributi semconv `gen_ai.*`, propagazione del contesto.
- OpenTelemetry GenAI semantic conventions (denotazione `gen_ai.*`, operation `execute_tool`).

## Stato HAL sorgente

`mcp_registry.py` (writer) registra append-only in `events/mcp-calls.jsonl`: `ts, server, direction (out|in), tool, status, purpose, caller, error, latency_ms, req_bytes, resp_bytes`. Envelope **nuovo in implementazione questa sessione**: `trace_id, span_id, parent_span_id`. Ogni `tools/call` entrante nel gateway è tracciato con header `X-HAL-Caller` / `X-HAL-Purpose`.

## Mapping HAL → OTel

| Campo HAL              | Destino OTel                                         | Nota                                                              |
| ---------------------- | ---------------------------------------------------- | ----------------------------------------------------------------- |
| server                 | attribute `hal.server`                               | registro macchina-leggibile `docs/mcp-endpoints.json`             |
| tool                   | span name `execute_tool {tool}` + `gen_ai.tool.name` | semconv GenAI per le tool call: operation `execute_tool`          |
| (fisso)                | `gen_ai.operation.name = "execute_tool"`             | tutti gli span MCP del gateway rientrano in quest'unico operation |
| direction=out          | span kind `client`                                   | chiamata uscente del gateway verso un MCP                         |
| direction=in           | span kind `server`                                   | tools/call entrante nel gateway                                   |
| ts                     | span start                                           | epoch; end = start + latency_ms, niente misura separata           |
| latency_ms             | span duration                                        | il campo nasce dalla stessa differenza: non riconvertire          |
| status / error         | span status `OK` / `ERROR`; `error` → status message | esito già normalizzato dal writer                                 |
| caller                 | attribute `hal.caller` (`X-HAL-Caller`)              | fuori semconv: prefisso `hal.`                                    |
| purpose                | attribute `hal.purpose` (`X-HAL-Purpose`)            | obbligo di telemetria (AGENTS.md): lo scopo dichiarato            |
| req_bytes / resp_bytes | attributes `hal.req_bytes` / `hal.resp_bytes`        | proxy di dimensione; il payload non si esporta mai                |
| trace_id               | W3C trace-id (128 bit)                               | in implementazione in `mcp_registry.py`                           |
| span_id                | W3C id dello span di questo call                     | in implementazione                                                |
| parent_span_id         | genitore dello span nel chiamante                    | in implementazione; assente = originazione gateway                |

## Propagazione W3C trace context

- Formato `traceparent: 00-<trace_id>-<span_id>-<flags>`. Se il chiamante porta `traceparent`, il gateway lo riprende: `trace_id` e `parent_span_id` dalla header, `span_id` generato per lo span gateway; in assenza, originare un trace nuovo.
- Regola: gli header custom HAL (`X-HAL-Caller`, `X-HAL-Purpose`) restano **attributi**; `traceparent` è il veicolo del contesto. Un trace = una catena di call (caller → gateway → server), leggibile end-to-end.
- Conversione span-per-riga del JSONL: idempotente (chiave naturale: ts + trace_id).

## Cosa NON si mappa (esplicito)

- Contenuti prompt/completion: fuori per design — `purpose` è una riga, non il payload; coerenza con NFR §5 e con la policy "mai corpo in contesto" degli artefatti.
- `gen_ai.system` / provider / model: non riguardano i tool MCP; eventuali solo per `hal_system2`, quando servirà.
- OTLP exporter, SDK, collector: lavoro futuro; oggi resta `make mcp-report` (aggregazioni p50/p95 per server:tool/purpose/caller).

## Regole per l'exporter futuro

1. Solo attributi prefissati `hal.*` per i campi non semconv: niente collisioni con rinomine upstream.
2. `latency_ms` → durata, non attributo duplicato.
3. Il JSONL resta la fonte di verità: l'export è derivato e riproducibile, mai sostitutivo.
