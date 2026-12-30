# 39 — Inventario EVAL (HT-097/HT-098 · #eval)

> Generato 2026-12-30. Fonte dei numeri: `benchmark/history/eval-suite.jsonl`
> (run `20261230T012845-ebe7ea`, rev `55cec30`). Un comando, sei eval, un verdetto:
> `make eval-suite`. Regola di canone: ogni modifica a un profilo modello
> (`global_config.py`) richiede `make eval-shadow` verde nello stesso commit.

## I sei membri

| #   | Membro                                  | Comando reale                                                                      | Soglia                                                                                                                                            | Baseline 2026-12-30                                                                                                                             |
| --- | --------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | **gold** (System 1 vs etichette umane)  | `scripts/gold_set_scoring.py` + runner `benchmark/scripts/gold_set_pred_runner.py` | floor di regressione `EVAL_GOLD_MIN` (default 0.30; target di qualità 0.90 finché il set non è ri-etichettato — difetto dichiarato, non nascosto) | hit_rate **0.3496** su 123 casi (choice 15/31, routing 19/32, noul 9/30, score 0/30 con 30 astensioni)                                          |
| 2   | **calibrazione** (pesi System 1)        | `make check-calibration`                                                           | artefatto `benchmarks/calibration-v<N>.json` presente, `calib_version` fresco entro `LAYA_CALIBRATION_MAX_AGE_DAYS`                               | N/A documentato: artefatto assente → gate PASS con nota (il N/A dichiarato non è un rosso)                                                      |
| 3   | **shadow** (System 2, HT-098)           | `scripts/eval_shadow.py`                                                           | `rollback_metrics`: Δ success, error-rate pp, p95, truncated, fingerprint deterministico                                                          | 139 casi da `events/mcp-calls.jsonl`, fingerprint **a2c52ef74386**, gate verde in modalità offline (hook `HAL_SHADOW_EXECUTOR` per il run live) |
| 4   | **skill-qa** (qualità istruzioni)       | `python3 agents/scripts/skill_qa.py` (passo di HT-036 in `agents pre-commit`)      | 0 FAIL                                                                                                                                            | **73 file, 0 FAIL, 0 WARN**                                                                                                                     |
| 5   | **mcp-tools** (risposte tool vs ground) | `make -C ../hal_mcp_tools check-evals`                                             | ogni eval `evals.xml` verificato, nessuno stale                                                                                                   | **6 verificati (6 ok, 0 stale)**                                                                                                                |
| 6   | **seo** ( estrattori/analizzatori)      | `make -C ../hal_seo eval`                                                          | tutti i casi passati                                                                                                                              | **n=18 passed=18 failed=0**                                                                                                                     |

## Contratto della suite

- **Un membro assente è rosso**: il repo consumer non c'è o il target manca → FAIL,
  non skip silenzioso.
- **Storico + delta**: ogni run appende una riga per membro in
  `benchmark/history/eval-suite.jsonl` (gitignored); il report in stdout confronta
  il `score` con l'ultimo valore dello stesso `target` nello storico → `Δ+0` se
  invariato. Il drift di qualità diventa visibile senza dashboard nuove.
- **Exit ≠0 se un membro è rosso**: il verdetto È il gate. Integrato nella catena
  `make pre-commit` (speculare a `check-calibration`, che resta per i pesi).
- **CI specchio**: `Test System evaluation engine` esegue la suite (la regressione
  gold → red blocca il merge, come da carta HT-097).

## Shadow (`make eval-shadow`, HT-098)

`scripts/eval_shadow.py` risveglia `SystemEvaluationEngine` di `global_config.py`:
ingest da `events/mcp-calls.jsonl` (+ gold set), replay su caso singolo/fissa
% (`shadow_subset` ora order-independent, chiave task+ts+hash locale), confronto
baseline-vs-candidato con `rollback_metrics`, e (opt-in) `shadow_evaluate` per
caso con confronto risposta.

- **Offline di default**: nessun costo GPU/token; l'hook `HAL_SHADOW_EXECUTOR`
  (`file:function`) aggancia l'executor System 2 reale quando si vuole il run live.
- **Rollback raccomandato se**: Δ success < `min_success_rate_delta`,
  error-rate pp > `max_error_rate_delta_pp`, p95 > `max_p95_ratio`,
  truncated aumentate, o fingerprint diverso tra i due run (set instabile =
  verdetto non confrontabile).
- Soglie sconosciute a `rollback_metrics` → `ValueError` esplicito (niente
  gate silenziosi).

## Come usare

```bash
make eval-suite            # i sei eval, un verdetto, storico
make eval-suite JSON=1     # payload machine-readable
make eval-shadow           # gate pre-promozione profilo System 2
```

## Prossimi passi collegati (dal grafo rv 2026-12-29/30)

- **HT-099** (N81): le due carte server (`hal_mcp_tools`, `hal_seo`) si chiudono con
  eval verde nel changelog del commit di ciascun repo; il target unificato le richiama già.
- **T-8E4A1** (hal_system1, N82): blind gate per-rebuild — quando il blind set è
  maturato, diventa il 7° membro (stesso registro, stessa riga JSONL).
- Ri-etichettare il gold set pred (0.3496): il floor 0.30 è un parapendio
  dichiarato; il target 0.90 vale appena il pred è rigenerato post-ottimizzazioni
  B/B2.
