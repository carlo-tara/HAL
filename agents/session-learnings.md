# Changelog apprendimenti — sessioni

Storico append-only generato da `/learn !`.

## [2026-10-02] sessione-import-agenti — /learn !

### Progetto

- (nessuno)

### HAL

- Aggiunta attività di allineamento documentale README in `agents/ToDo.md` · P2 · `#docs`

## [2026-12-11] sessione-hindsight-integrazioni — /learn !

### Progetto

- (nessuno — lavoro tutto sul canone HAL)

### HAL

- Apprese da `hindsightai/hindsight` integrate a 3 livelli: difesa segreti a due layer (`hal_secrets` GATE_DEFS → `gateway_core`/`check_secrets`),Retrieval in hal_mcp_docs (RRF + `semantic_search` con cosine in stdlib, `search mode:"hybrid"`), consolidation `/learn >` (`learn_consolidate.py`), sidecar memoria `hal_memory` opt-in (profile `s1-hindsight`), skill `hal-docs` generata dal registro + gate drift, backend `hindsight` in `laya_remote` (P2 6+7). · P1 · `#feature`
- La convergenza con sessioni parallele sullo stesso working tree è normale nel protocollo worktree: prima di ogni edit rileggere il file (mai fidarsi della copia in contesto) e rendere le patch idempotenti; quando una sessione concorrente completa il medesimo item (HT-030 dedup, HT-029 gate), verificare che implementazione e test coprano l'accettazione invece di rivendicare il nodo. · P1 · `#harness`
- Un test scritto a memoria dell'API (chiavi `unchecked`, nome costante `CHANGELOG_TODO`) fallisce contro l'impl reale: far scorrere i test appena scritti, non a fine batch. · P2 · `#harness`
