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

## [2026-12-13] sessione-selettore-qwen4 — /learn !

### Progetto

- (nessuno — sessione su gateway e vendor, non su sito consumer)

### HAL

- Flusso canonico selettore Zed in hal_system2: gate `gateway_config.zed.enabled`, capacità dal `gateway_config` del catalogo (assenti ⇒ tools:false), `--apply` perde commenti JSONC, restart orchestrator dopo edit `providers.yaml`, mai esporre id non armato (provider_not_armed = Zed «unexpected error») · P1 · `#harness`
- Tariffe crediti Token Plan Qwen non pubblicate: regola derivata 1 credito ≈ $0,0025 valore PAYG (verificata su esempio qwen3.6-plus, rapporti 6,02/6,0); misura empirica da screenshot console: blended 13,6 cr/1M → flash TP ≈ 1/28 di qwen4 PAYG · P2 · `#docs` `#qwencloud`
- Famiglia «path fuori radice» promossa in `tool-pitfalls.md` (2ª occorrenza): read_file PNG → copia in workspace; cd sibling → path assoluti; edit esterni → python heredoc con `assert raw.count(anchor)==1` + ricognizione `cat -A` · P2 · `#harness` `#learn`
- `learn_consolidate.py` parsea SOLO il log strutturato `agents/session-learnings.md` (sezioni `## [data]`): passargli il registro prose `product/session-learnings.md` azzera `observations.jsonl` senza errore — controllare il diff git dopo il run · P1 · `#harness`

