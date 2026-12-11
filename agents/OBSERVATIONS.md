# Osservazioni consolidate — HAL

> GENERATA da `learn_consolidate.py` su `session-learnings.md` · 2026-12-10 23:59 UTC — non editare a
> mano: la fonte è il registro; rigenerare con `/learn !` o CLI.

| id | credenza | prove | P | ultimo |
| -- | -------- | ----- | - | ------ |
| OBS-001 | Aggiunta attività di allineamento documentale README in `agents/ToDo.md` | 1 | P2 | 2026-10-02 |
| OBS-002 | Apprese da `hindsightai/hindsight` integrate a 3 livelli: difesa segreti a due layer (`hal_secrets` GATE_DEFS → `gateway_core`/`check_secrets`),Retrieval in hal_mcp_docs (RRF + `semantic_search` con cosine in stdlib, `search mode:"hybrid"`), consolidation `/learn >` (`learn_consolidate.py`), sidecar memoria `hal_memory` opt-in (profile `s1-hindsight`), skill `hal-docs` generata dal registro + gate drift, backend `hindsight` in `laya_remote` (P2 6+7). | 1 | P1 | 2026-12-11 |
| OBS-003 | La convergenza con sessioni parallele sullo stesso working tree è normale nel protocollo worktree: prima di ogni edit rileggere il file (mai fidarsi della copia in contesto) e rendere le patch idempotenti; quando una sessione concorrente completa il medesimo item (HT-030 dedup, HT-029 gate), verificare che implementazione e test coprano l'accettazione invece di rivendicare il nodo. | 1 | P1 | 2026-12-11 |
| OBS-004 | Un test scritto a memoria dell'API (chiavi `unchecked`, nome costante `CHANGELOG_TODO`) fallisce contro l'impl reale: far scorrere i test appena scritti, non a fine batch. | 1 | P2 | 2026-12-11 |

## OBS-001 · HAL

- **Credenza:** Aggiunta attività di allineamento documentale README in `agents/ToDo.md`
- **Prove:** 1
- **Fonti:** sessione-import-agenti
- **Tag:** #docs
- **Cycle:** prima 2026-10-02 · ultimo 2026-10-02

## OBS-002 · HAL

- **Credenza:** Apprese da `hindsightai/hindsight` integrate a 3 livelli: difesa segreti a due layer (`hal_secrets` GATE_DEFS → `gateway_core`/`check_secrets`),Retrieval in hal_mcp_docs (RRF + `semantic_search` con cosine in stdlib, `search mode:"hybrid"`), consolidation `/learn >` (`learn_consolidate.py`), sidecar memoria `hal_memory` opt-in (profile `s1-hindsight`), skill `hal-docs` generata dal registro + gate drift, backend `hindsight` in `laya_remote` (P2 6+7).
- **Prove:** 1
- **Fonti:** sessione-hindsight-integrazioni
- **Tag:** #feature
- **Cycle:** prima 2026-12-11 · ultimo 2026-12-11

## OBS-003 · HAL

- **Credenza:** La convergenza con sessioni parallele sullo stesso working tree è normale nel protocollo worktree: prima di ogni edit rileggere il file (mai fidarsi della copia in contesto) e rendere le patch idempotenti; quando una sessione concorrente completa il medesimo item (HT-030 dedup, HT-029 gate), verificare che implementazione e test coprano l'accettazione invece di rivendicare il nodo.
- **Prove:** 1
- **Fonti:** sessione-hindsight-integrazioni
- **Tag:** #harness
- **Cycle:** prima 2026-12-11 · ultimo 2026-12-11

## OBS-004 · HAL

- **Credenza:** Un test scritto a memoria dell'API (chiavi `unchecked`, nome costante `CHANGELOG_TODO`) fallisce contro l'impl reale: far scorrere i test appena scritti, non a fine batch.
- **Prove:** 1
- **Fonti:** sessione-hindsight-integrazioni
- **Tag:** #harness
- **Cycle:** prima 2026-12-11 · ultimo 2026-12-11
