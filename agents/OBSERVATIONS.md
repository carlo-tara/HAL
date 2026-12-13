# Osservazioni consolidate — HAL

> GENERATA da `learn_consolidate.py` su `session-learnings.md` · 2026-12-13 04:59 UTC — non editare a
> mano: la fonte è il registro; rigenerare con `/learn !` o CLI.

| id | credenza | prove | P | ultimo |
| -- | -------- | ----- | - | ------ |
| OBS-001 | Aggiunta attività di allineamento documentale README in `agents/ToDo.md` | 1 | P2 | 2026-10-02 |
| OBS-002 | Apprese da `hindsightai/hindsight` integrate a 3 livelli: difesa segreti a due layer (`hal_secrets` GATE_DEFS → `gateway_core`/`check_secrets`),Retrieval in hal_mcp_docs (RRF + `semantic_search` con cosine in stdlib, `search mode:"hybrid"`), consolidation `/learn >` (`learn_consolidate.py`), sidecar memoria `hal_memory` opt-in (profile `s1-hindsight`), skill `hal-docs` generata dal registro + gate drift, backend `hindsight` in `laya_remote` (P2 6+7). | 1 | P1 | 2026-12-11 |
| OBS-003 | La convergenza con sessioni parallele sullo stesso working tree è normale nel protocollo worktree: prima di ogni edit rileggere il file (mai fidarsi della copia in contesto) e rendere le patch idempotenti; quando una sessione concorrente completa il medesimo item (HT-030 dedup, HT-029 gate), verificare che implementazione e test coprano l'accettazione invece di rivendicare il nodo. | 1 | P1 | 2026-12-11 |
| OBS-004 | Un test scritto a memoria dell'API (chiavi `unchecked`, nome costante `CHANGELOG_TODO`) fallisce contro l'impl reale: far scorrere i test appena scritti, non a fine batch. | 1 | P2 | 2026-12-11 |
| OBS-005 | Cascata estrattori su pagina JS: fetch-ripulito + scrape(91)+render(60)+html_path(60) → parser stdlib sull'HTML grezzo (88 KB) salva la lettura; regola «due fallimenti, poi parser». Riversato in tool-pitfalls §nuova + §Output lunghi. | 1 | P1 | 2026-12-13 |
| OBS-006 | Conoscenza embedding.in 2026-11-10 (decision skill baked nei pesi: solve chiusa ΔW, teacher vegaml→student 0.8B) versata in 13 carte: gateway `HT-077`…`HT-080`, hal_system1 `T-B4C0D`/`T-F04DB`/`T-3E1A5`/`T-7C15E`/`T-C4B17`, hal_system2 `T1-08`/`T2-31`, hal_vegaml `VG-01`/`VG-02` (ToDo.md creato); docs/37 (`HT-079`) designato fonte unica dei numeri — anti-bloat. | 1 | P1 | 2026-12-13 |
| OBS-007 | Famiglia «path fuori radice» promossa in `tool-pitfalls.md` (2ª occorrenza): read_file PNG → copia in workspace; cd sibling → path assoluti; edit esterni → python heredoc con `assert raw.count(anchor)==1` + ricognizione `cat -A` | 1 | P2 | 2026-12-13 |
| OBS-008 | Flusso canonico selettore Zed in hal_system2: gate `gateway_config.zed.enabled`, capacità dal `gateway_config` del catalogo (assenti ⇒ tools:false), `--apply` perde commenti JSONC, restart orchestrator dopo edit `providers.yaml`, mai esporre id non armato (provider_not_armed = Zed «unexpected error») | 1 | P1 | 2026-12-13 |
| OBS-009 | ID di ToDo in gara (4 repo): `HT-071` rinumerata tra letture, `T2-29`/`T2-30` occupati durante la scrittura, `T-CF110` chiuso tra scan e patch → alloca max+1 nello stesso processo read-modify-write; dopo la scrittura grep+uniq -d. Riversato in tool-pitfalls §Sessioni parallele. | 1 | P1 | 2026-12-13 |
| OBS-010 | Pitfall edit_file: old_text non verbatim (placeholder `{G[...]}` di f-string) passa col fuzzy e scrive la spazzatura — «Edited successfully» ≠ contenuto; canone grep-del-token dopo ogni edit. Riversato in tool-pitfalls §Batch edit_file. | 1 | P1 | 2026-12-13 |
| OBS-011 | Regola 7 applicata a posteriori: batch ToDo da doc esterno → riga `Delta … da <fonte> (<URL>)` in testa a ogni file + vincoli/non-applicabili; aggiunta nei 4 ToDo. | 1 | P1 | 2026-12-13 |
| OBS-012 | Review `impersonate` kentbeck+karpathy → correzioni confermate e inglobate nelle carte: eval-before-solve (`T-3E1A5`+`T-F04DB` infrastruttura di feedback prima della solve), power gate n≥1000 alla promote, canario a tre braccia base/baked/baked+vega con metrica accuracy-per-ms/VRAM, defer MCP-tools/export (`T-7C15E`/`HT-078`/`VG-02`) dopo la seconda esecuzione manuale, esperimento iniziale in worktree. | 1 | P1 | 2026-12-13 |
| OBS-013 | Tariffe crediti Token Plan Qwen non pubblicate: regola derivata 1 credito ≈ $0,0025 valore PAYG (verificata su esempio qwen3.6-plus, rapporti 6,02/6,0); misura empirica da screenshot console: blended 13,6 cr/1M → flash TP ≈ 1/28 di qwen4 PAYG | 1 | P2 | 2026-12-13 |
| OBS-014 | `learn_consolidate.py` parsea SOLO il log strutturato `agents/session-learnings.md` (sezioni `## [data]`): passargli il registro prose `product/session-learnings.md` azzera `observations.jsonl` senza errore — controllare il diff git dopo il run | 1 | P1 | 2026-12-13 |
| OBS-015 | nessuno — lavoro multi-repo HAL (hal_gateway + hal_system1/hal_system2/hal_vegaml, carte versate nei ToDo proprietari) | 1 | — | 2026-12-13 |
| OBS-016 | read_file rifiuta path fuori progetto (assoluto e non), terminal no: edit dei ToDo sibling via python heredoc con anchor count==1 assertiti — riconferma della famiglia «path fuori radice» già promossa in 1.11.2, nessuna nuova riga. | 1 | P2 | 2026-12-13 |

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

- **Credenza:** Cascata estrattori su pagina JS: fetch-ripulito + scrape(91)+render(60)+html_path(60) → parser stdlib sull'HTML grezzo (88 KB) salva la lettura; regola «due fallimenti, poi parser». Riversato in tool-pitfalls §nuova + §Output lunghi.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-006 · HAL

- **Credenza:** Conoscenza embedding.in 2026-11-10 (decision skill baked nei pesi: solve chiusa ΔW, teacher vegaml→student 0.8B) versata in 13 carte: gateway `HT-077`…`HT-080`, hal_system1 `T-B4C0D`/`T-F04DB`/`T-3E1A5`/`T-7C15E`/`T-C4B17`, hal_system2 `T1-08`/`T2-31`, hal_vegaml `VG-01`/`VG-02` (ToDo.md creato); docs/37 (`HT-079`) designato fonte unica dei numeri — anti-bloat.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #continuos-fit, #feature
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-007 · HAL

- **Credenza:** Famiglia «path fuori radice» promossa in `tool-pitfalls.md` (2ª occorrenza): read_file PNG → copia in workspace; cd sibling → path assoluti; edit esterni → python heredoc con `assert raw.count(anchor)==1` + ricognizione `cat -A`
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness, #learn
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-008 · HAL

- **Credenza:** Flusso canonico selettore Zed in hal_system2: gate `gateway_config.zed.enabled`, capacità dal `gateway_config` del catalogo (assenti ⇒ tools:false), `--apply` perde commenti JSONC, restart orchestrator dopo edit `providers.yaml`, mai esporre id non armato (provider_not_armed = Zed «unexpected error»)
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-009 · HAL

- **Credenza:** ID di ToDo in gara (4 repo): `HT-071` rinumerata tra letture, `T2-29`/`T2-30` occupati durante la scrittura, `T-CF110` chiuso tra scan e patch → alloca max+1 nello stesso processo read-modify-write; dopo la scrittura grep+uniq -d. Riversato in tool-pitfalls §Sessioni parallele.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-010 · HAL

- **Credenza:** Pitfall edit_file: old_text non verbatim (placeholder `{G[...]}` di f-string) passa col fuzzy e scrive la spazzatura — «Edited successfully» ≠ contenuto; canone grep-del-token dopo ogni edit. Riversato in tool-pitfalls §Batch edit_file.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-011 · HAL

- **Credenza:** Regola 7 applicata a posteriori: batch ToDo da doc esterno → riga `Delta … da <fonte> (<URL>)` in testa a ogni file + vincoli/non-applicabili; aggiunta nei 4 ToDo.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #learn
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-012 · HAL

- **Credenza:** Review `impersonate` kentbeck+karpathy → correzioni confermate e inglobate nelle carte: eval-before-solve (`T-3E1A5`+`T-F04DB` infrastruttura di feedback prima della solve), power gate n≥1000 alla promote, canario a tre braccia base/baked/baked+vega con metrica accuracy-per-ms/VRAM, defer MCP-tools/export (`T-7C15E`/`HT-078`/`VG-02`) dopo la seconda esecuzione manuale, esperimento iniziale in worktree.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-013 · HAL

- **Credenza:** Tariffe crediti Token Plan Qwen non pubblicate: regola derivata 1 credito ≈ $0,0025 valore PAYG (verificata su esempio qwen3.6-plus, rapporti 6,02/6,0); misura empirica da screenshot console: blended 13,6 cr/1M → flash TP ≈ 1/28 di qwen4 PAYG
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #docs, #qwencloud
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-014 · HAL

- **Credenza:** `learn_consolidate.py` parsea SOLO il log strutturato `agents/session-learnings.md` (sezioni `## [data]`): passargli il registro prose `product/session-learnings.md` azzera `observations.jsonl` senza errore — controllare il diff git dopo il run
- **Prove:** 1
- **Fonti:** sessione-selettore-qwen4
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-015 · Progetto

- **Credenza:** nessuno — lavoro multi-repo HAL (hal_gateway + hal_system1/hal_system2/hal_vegaml, carte versate nei ToDo proprietari)
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** —
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13

## OBS-016 · HAL

- **Credenza:** read_file rifiuta path fuori progetto (assoluto e non), terminal no: edit dei ToDo sibling via python heredoc con anchor count==1 assertiti — riconferma della famiglia «path fuori radice» già promossa in 1.11.2, nessuna nuova riga.
- **Prove:** 1
- **Fonti:** sessione-bake-decision-skill
- **Tag:** #harness
- **Cycle:** prima 2026-12-13 · ultimo 2026-12-13
