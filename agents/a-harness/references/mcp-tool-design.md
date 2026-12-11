# Design dei tool MCP (policy L1)

Regola: un MCP si giudica dai suoi tool, non dal server. Prima di aggiungere un tool
a un endpoint HAL, passare questo filtro. Distillato da `anthropics/skills/mcp-builder`
(Apache 2.0, pin: [anthropic-skills-source.md](../../a-agentzero/references/anthropic-skills-source.md));
l'infrastruttura HAL (registry, proxy, telemetria) è già canonica in `AGENTS.md` §Ecosistema MCP.

## 1. Nome e descrizione del tool

- Nome: verbo-cosa in snake_case (`doc_extract`, non `extractor2`). Il modello sceglie dal
  nome: deve vincere anche a catalogo chiuso (senza icone, senza contesto).
- Descrizione: **quando** usarlo + cosa restituisce + costo. Il campo `when_to_use` della
  registry (`docs/mcp-endpoints.json`) è parte del tool design: è la prima cosa che l'agente
  legge (tool `mcp_catalog`).
- Mai descrivere l'implementazione; descrivere l'effetto osservabile.

## 2. Granularità e ritorno

- Un tool = una decisione o una lettura. Se il description contiene «e poi anche», spezzare.
- Ritorno **compatto per costruzione**: sintesi strutturata ≤ soglia (canone HAL: ≤4000 char
  negli tool MCP del gateway), artefatti grandi su file e solo il puntatore in risposta
  (pattern: `test_run`, `scrape`, `docs_report`). Il contesto è il budget vero.
- Input: parametri obbligatori minimi, default documentati, enum dove il dominio è chiuso
  (`format: md|text|html`). Uno strumento con 14 flag è una CLI, non un tool.

## 3. Sicurezza operativa

- Read-only di default; ogni mutazione richiede flag esplicito (pattern:
  `hal-contract.py` dry-run default, `--apply` opt-in).
- Nessuna esecuzione implicita: uno script importato dalla skill non parte «per check».
- Guardie di raggiungibilità nel proxy (loopback/`MCP_PROXY_ENABLED`, `proxy_deny`) valgono
  anche per i nuovi server: registrarle, non reimplementarle.
- Errori azionabili: messaggio = cosa + dove + prossimo passo (l'errore MCP è prompt, non log).

## 4. Telemetria e gate (non negoziabile)

- Ogni chiamata uscente porta `purpose`; ogni server nuovo definisce `purpose_examples` nella
  registry. `make mcp-report` è la contabilità: se un tool non risponde a «quando, quale,
  perché», il report lo denuncia (a-harness §Contabilità ≠ gate).
- Un tool nuovo nasce con almeno una domanda di eval **read-only, verificabile, stabile**
  (criteri upstream: Independent/Read-only/Complex/Realistic/Verifiable/Stable): domanda a
  risposta singola confrontabile per stringhe, da eseguire via `test_run` o sub-agent.

## 5. Flusso in 4 fasi (allineato a Plan→Act)

1. **Research**: dominio, utenti del tool, alternative già nel catalogo (`mcp_catalog`).
2. **Implement**: schema + handler + registro (`docs/mcp-endpoints.json`) + `when_to_use`.
3. **Review/Test**: chiamata reale via `mcp_call`/CLI con `--purpose`; exit code e output
   letti da file (non da pipe troncato, §Verità del gate).
4. **Evals**: ≥3 domande come sopra; i fallimenti ricorrenti entrano in `session-learnings.md`.
