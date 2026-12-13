# Osservazioni consolidate — HAL

> GENERATA da `learn_consolidate.py` su `session-learnings.md` · 2026-12-13 00:39 UTC — non editare a
> mano: la fonte è il registro; rigenerare con `/learn !` o CLI.

| id | credenza | prove | P | ultimo |
| -- | -------- | ----- | - | ------ |
| OBS-001 | Aggiunta attività di allineamento documentale README in `agents/ToDo.md` | 1 | P2 | 2026-10-02 |
| OBS-002 | Apprese da `hindsightai/hindsight` integrate a 3 livelli: difesa segreti a due layer (`hal_secrets` GATE_DEFS → `gateway_core`/`check_secrets`),Retrieval in hal_mcp_docs (RRF + `semantic_search` con cosine in stdlib, `search mode:"hybrid"`), consolidation `/learn >` (`learn_consolidate.py`), sidecar memoria `hal_memory` opt-in (profile `s1-hindsight`), skill `hal-docs` generata dal registro + gate drift, backend `hindsight` in `laya_remote` (P2 6+7). | 1 | P1 | 2026-12-11 |
| OBS-003 | La convergenza con sessioni parallele sullo stesso working tree è normale nel protocollo worktree: prima di ogni edit rileggere il file (mai fidarsi della copia in contesto) e rendere le patch idempotenti; quando una sessione concorrente completa il medesimo item (HT-030 dedup, HT-029 gate), verificare che implementazione e test coprano l'accettazione invece di rivendicare il nodo. | 1 | P1 | 2026-12-11 |
| OBS-004 | Un test scritto a memoria dell'API (chiavi `unchecked`, nome costante `CHANGELOG_TODO`) fallisce contro l'impl reale: far scorrere i test appena scritti, non a fine batch. | 1 | P2 | 2026-12-11 |
| OBS-005 | Famiglia «path fuori radice» promossa in `tool-pitfalls.md` (2ª occorrenza): read_file PNG → copia in workspace; cd sibling → path assoluti; edit esterni → python heredoc con `assert raw.count(anchor)==1` + ricognizione `cat -A` | 1 | P2 | 2026-12-13 |
| OBS-006 | Flusso canonico selettore Zed in hal_system2: gate `gateway_config.zed.enabled`, capacità dal `gateway_config` del catalogo (assenti ⇒ tools:false), `--apply` perde commenti JSONC, restart orchestrator dopo edit `providers.yaml`, mai esporre id non armato (provider_not_armed = Zed «unexpected error») | 1 | P1 | 2026-12-13 |
| OBS-007 | Tariffe crediti Token Plan Qwen non pubblicate: regola derivata 1 credito ≈ $0,0025 valore PAYG (verificata su esempio qwen3.6-plus, rapporti 6,02/6,0); misura empirica da screenshot console: blended 13,6 cr/1M → flash TP ≈ 1/28 di qwen4 PAYG | 1 | P2 | 2026-12-13 |
| OBS-008 | `learn_consolidate.py` parsea SOLO il log strutturato `agents/session-learnings.md` (sezioni `## [data]`): passargli il registro prose `product/session-learnings.md` azzera `observations.jsonl` senza errore — controllare il diff git dopo il run | 1 | P1 | 2026-12-13 |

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

## OBS-005 · HAL

- **Credenza:** Famiglia «path fuori radice» promossa in `tool-pitfalls.md` (2ª occorrenza): read_file PNG → copia in workspace; cd sibling → path assoluti; edit esterni → python heredoc con `assert raw.count(anchor)==1` + ricognizione `cat -A`
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness, #learn
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-006 · HAL

- **Credenza:** Flusso canonico selettore Zed in hal_system2: gate `gateway_config.zed.enabled`, capacità dal `gateway_config` del catalogo (assenti ⇒ tools:false), `--apply` perde commenti JSONC, restart orchestrator dopo edit `providers.yaml`, mai esporre id non armato (provider_not_armed = Zed «unexpected error»)
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-007 · HAL

- **Credenza:** Tariffe crediti Token Plan Qwen non pubblicate: regola derivata 1 credito ≈ $0,0025 valore PAYG (verificata su esempio qwen3.6-plus, rapporti 6,02/6,0); misura empirica da screenshot console: blended 13,6 cr/1M → flash TP ≈ 1/28 di qwen4 PAYG
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #docs, #qwencloud
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-008 · HAL

- **Credenza:** `learn_consolidate.py` parsea SOLO il log strutturato `agents/session-learnings.md` (sezioni `## [data]`): passargli il registro prose `product/session-learnings.md` azzera `observations.jsonl` senza errore — controllare il diff git dopo il run
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13
