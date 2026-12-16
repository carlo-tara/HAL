# LLM-ops — reference vendorizzate da anthropics/skills (`claude-api/shared/`)

Subset della libreria upstream pinata a `c82f95b` (Apache-2.0, clone gitignored in
`agents/vendor/anthropic-skills/`; tabella upstream e regole di distillazione:
[`anthropic-skills-source.md`](../../../a-agentzero/references/anthropic-skills-source.md)
— non duplicare le righe di quella tabella). Ogni file porta in testa l'URL
d'origine; il re-sync avviene dal pin, mai a mano.

## Reference → carte consumer

| Reference (questo indice) | Carta consumer | Uso nel canone |
|---|---|---|
| `evals/build-eval.md`, `evals/eval-audit.md` | `T-9A4F7` | costruzione/audit del set di eval per gate decisionali (laya, mcp-test) |
| `evals/eval-hillclimb.md`, `evals/cost-hillclimb.md` | `T-2E8D4` | hillclimbing: migliora il prompt finché l'eval sale, con budget |
| `cost-optimization.md`, `evals/cost-hillclimb.md` | `T-B83F6` | unità di costo (token/€) nei gate di scelta del modello |
| `latency-optimization/` (`latency_probe.py`, `levers.md`, `measuring.md`, `search.md`) | `T-DF7D2` | pattern di probe latenza per il bridge System 1 (`/lat-probe`) |

Altre reference del subset, senza carta dedicata (uso trasversale):

| Reference | Uso |
|---|---|
| `prompt-audit.md` | checklist di revisione prompt/harness nei gate di qualità |
| `harness-audit.md` | audit dell'harness (test-first, exit verification) |
| `agent-design.md` | pattern di progettazione agenti (gerarchia L0/L1/L2) |
| `message-threads.md` | pattern thread/multi-turno per sessioni agente |
| `prompt-caching.md`, `token-counting.md` | economia dei token: cache e conteggio nei budget di contesto |

## Esclusi dal vendor (per scelta, carta HT-043)

La parte `{lang}/` (codice SDK — HAL non chiama l'API nei gate),
`model-migration.md` e gli obsoleti-by-size, `preserved-thinking-migration/`,
`SKILL.md` upstream, tutto il dominio `managed-agents-*`.

## Gate

`tests/test_llm_ops_vendor.py` (RED-first): subset presente + intestazioni di
provenienza + indice ↔ carte + pointer + nessuna violazione delle esclusioni.
