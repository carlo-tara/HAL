# 37 — Agentic Design Patterns: graduatoria per HAL

Audit dei pattern di `docs/AgenticDesignPatterns/` (libro Gulli, 21 capitoli, 424
pagine; analisi interna `Analisi_Agentic_Design_Patterns.docx`) contro lo stato
reale del canone `hal_*`, verificato su codice il 2026-12-29. Metodo: lettura
completa delle due fonti + audit dei repo (Makefile, `mcp_registry.py`,
`gateway_core.py`, `laya_gate.py`, `benchmark/`, `hal_system1/`).

**Numeri di capitolo.** Il docx usa il catalogo di una stesura precedente; il PDF
ha una numerazione diversa. Riferimenti: Eccezioni = cap. 14 → PDF Ch. 12;
Guardrail = cap. 20 → PDF Ch. 18; Eval = cap. 13 → PDF Ch. 19; RAG = cap. 6 →
PDF Ch. 14. Gli ID ToDo citano la coppia per non perdersi tra le edizioni.

## Graduatoria d'adozione (ciò che HAL NON ha ancora)

| # | Pattern | Rif. | Dove | ID | Priorità |
|---|---------|------|------|----|----------|
| 1 | Eccezioni e recovery nel client MCP: retry ≤2 solo idempotenti, backoff esponenziale + jitter, fallback dichiarato | cap. 14 / Ch. 12 | `mcp_registry.py` (+ test) | `HT-090` (hal_gateway) | P1 |
| 2 | Guardrail come policy centralizzata: registro dichiarativo unico + check di coerenza + rilevamento bypass nel report | cap. 20 / Ch. 18 | `docs/mcp-endpoints.json`, gate, `mcp_report` | `HT-091` (hal_gateway) | P1 |
| 3 | Estensione dell'eval chiuso alle decisioni System 1: gold-set di famiglia dagli outcome vote, mai righe usate per il fit | cap. 13 / Ch. 19 (+ Ch. 11) | `hal_system1` (gate, calibrazione) | `T-D3516` (hal_system1) | P1 |
| 4 | Recupero semantico minimo nella ricerca: normalizzazione query a CPU (typo/edit distance, sinonimi), niente reanker neurali | cap. 6 / Ch. 14 | facade `ontology_*` (doc 29, Livello B) | `MT-21` (hal_mcp_tools) | P2 |

Giustificazione sintetica: (1) today il client ha solo `HAL_MCP_TIMEOUT` a
tentativo singolo mentre il breaker è provider-side (`gateway_core.py`) → i
fallimenti transitori restano errori secchi; (2) le difese esistono ma sono
distribuite su ~8 punti → drift a ogni nuovo tool; (3) il gold_set serve oggi il
benchmark risposte, la calibrazione laya ha campioni piccoli (n=12, banda
review); (4) `search_ontology` dichiara matching lessicale.

## Pattern già implementati in HAL (audit, non da rifare)

- Routing (cap. 2): facade `hal_system1` con `laya_*`, gate k-aware, ladder
  `vega` opt-in, `proxy_deny` — esemplare.
- Tool Use + MCP (cap. 5/10/19): `mcp_registry.py` + `mcp_catalog`/`mcp_call`/
  `mcp_report`, `purpose` obbligatorio, telemetria p50/p95.
- Memoria (cap. 7/8): `hal_memory` opt-in, sthiti (doc 36), redaction in
  `gateway_core.py` (`test_memory_defense.py`).
- Apprendimento (cap. 8/9): loop calibrato rebuild-not-retrain
  (`fit_calibrate.py`, bande per famiglia, voti outcome, `/update-vega`).
- Pianificazione (cap. 6/10): `/slice`, Plan→Act, ToDo a ID stabile, worktree
  + land.
- Istruzioni (cap. 9/20): `AGENTS.md`, fence `hal-contract`, pre-commit.
- Collaborazione (cap. 7/11/15): `spawn_agent` flat con write-set disgiunti.
- Conoscenza/grafi (cap. 12): Toth index + relazioni ontologia
  (`find_join_path`), KG leggero senza GraphRAG.
- Resource-aware (cap. 15/16): split System 1/2, `LLM_EXTERNAL_MODE=0`, freeze
  profili, `cpu_vs_gpu_report.md`, cache (doc 07/10/23).
- HITL (cap. 14/16/13): approvazioni sandbox, accept umano fra Plan e Act.
- Ragionamento (cap. 17): ReAct del System 2 + pre-filtro `laya_*` + astensione
  Vega dichiarata.
- Goal Setting & Monitoring (cap. 11/13/19): `benchmark/gold_set`, runner,
  KPI e SLO nei gate.

## Non adottati (e perché)

- Business-process integration (cap. 17 dell'analisi): presuppone un registro di
  processi che HAL non ha; è canone di agenti, non BPM.
- Multi-agent gerarchico / blackboard (cap. 11/15): reintroduce concorrenza
  che worktree+land ha eliminato; orchestratore singolo + subagent flat resta.
- Reflection "di stile" e self-healing auto-push: auto-correzione non
  ripetibile; HAL la incarna come gate deterministici (test, check-*, ff-only).
- GraphRAG pesante (cap. 12/14): costo ingiustificato alla scala del canone.
- Prioritization ed Exploration (Ch. 20/21 del PDF, assenti nell'analisi):
  già coperti dai P0-P3 dei ToDo e dai gate di ricerca (`laya_*`, `kpis`).

## Decisione e calibrazione

`laya_choice` 2026-12-29 (k=5): prima `policy-as-code` 0.529, poi
`eval-expansion` 0.245, `exception-hardening` 0.171; margine 0.283 →
raccomandazione escalate_system2; banda di calibrazione family = review
(n=12). Graduatoria finale (System 2, evidence-based): 1 → 2 → 3 → 4, con (1)
davanti perché apre lo slice verificabile a perimetro minimo (2 file) e rende
affidabile il canale che (2) e (3) dovranno comunque traversare.
