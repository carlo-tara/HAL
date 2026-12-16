# Vendor source pins — indice consolidato

Indice unico delle fonti esterne da cui HAL distilla pattern: clone su disk o pin per URL. Un pin = URL + (SHA se clone) + licenza + destinazione della distillazione. Regola corpus: [anthropic-skills-source.md](anthropic-skills-source.md) resta il modello di formato; i cloni vendor vivono in `agents/vendor/` e non sono versionati (`agents/.gitignore`).

| Fonte            | URL                                              | Licenza                   | Pin                                                       | Clone                                        | Distillazione                                                                                                                                                                                |
| ---------------- | ------------------------------------------------ | ------------------------- | --------------------------------------------------------- | -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| anthropic-skills | https://github.com/anthropics/skills             | Apache-2.0 (per le skill) | master @ `c82f95b` — 2026-12-04                          | su disk `agents/vendor/anthropic-skills/`    | subset LLM-ops vendorizzato `agents/a-harness/references/llm-ops/` (HT-043, gate `tests/test_llm_ops_vendor.py`); righe e mapping upstream in [anthropic-skills-source.md](anthropic-skills-source.md) — non duplicare; carta eval tool [tool-eval.md](../../a-harness/references/tool-eval.md) (HT-038)                                                                                         |
| context-mode     | https://github.com/mksglu/context-mode           | **Elastic License v2**    | main @ `e7a45fc1` — 2026-12-10                            | su disk, gitignored                          | [context-mode-patterns.md](../../a-harness/references/context-mode-patterns.md) — **reference-only, ELv2: mai copiare codice o prosa**, solo pattern descritti                               |
| claude-cookbooks | vedi URL sotto                                   | MIT                       | data-pinned 2026-12-11 — SHA da fissare al prossimo fetch | non clonato                                  | [claude-cookbooks-capabilities.md](../../a-knowledge/references/claude-cookbooks-capabilities.md), [otel-genai-semconv-mapping.md](../../a-harness/references/otel-genai-semconv-mapping.md) |
| awesome-llm-apps | https://github.com/Shubhamsaboo/awesome-llm-apps | Apache-2.0                | data-pinned 2026-12-11 — SHA da fissare al prossimo fetch | **non clonare: repo enorme, picking curato** | [awesome-llm-apps-picks.md](../../a-knowledge/references/awesome-llm-apps-picks.md)                                                                                                          |
| google-skills    | https://github.com/google/skills                 | Apache-2.0 (root LICENSE) | main @ `28e9c53` — 2026-12-11                            | su disk `agents/vendor/google-skills/` (no submodule) | [google-skills-source.md](google-skills-source.md) — 233 skill, distillazione selettiva: ads/GA4→[google-ads](../../a-seozoom/competencies/google-ads/references/upstream-ads-ga4-patterns.md), review HITL→[gherkin](../../a-product/gherkin/references/untrusted-content-hitl.md), routing→[skill-creator](../skill-creator/references/catalog-routing.md) |

## URL claude-cookbooks (MIT)

- capabilities: https://github.com/anthropics/claude-cookbooks/tree/main/capabilities
- OTel tracing: https://github.com/anthropics/claude-cookbooks/blob/main/observability/opentelemetry_tracing.ipynb

## Note di licenza

- **context-mode = ELv2**: la più restrittiva del lotto. Il clone serve solo lettura umana; ogni file derivato dichiara "reference-only, ELv2" e non contiene snippet né prosa sostanziale (i numeri citati nei pattern sono osservazioni di configurazione, non copie).
- anthropic-skills: Apache-2.0 dichiarato dal README upstream per le skill; la verifica per-skill resta delegata al pin file dedicato.
- google-skills: Apache-2.0 a root (README dichiara copy/modify/distribute con attribution). `plugins/` è submodule fuori scope; una skill non indicizzata in `index.json` (deprecated/hidden) non è adottabile.
- awesome-llm-apps: licenza dei contenuti del repo; il picking HAL resta prosa propria. La cartella `agents/vendor/awesome-llm-apps/` è già riservata in `agents/.gitignore` se mai servisse un clone mirato — la regola attuale è non clonare.

## Operazioni

- Pull dei clone su disk: `git -C agents/vendor/context-mode pull --ff-only` (discorso analogo ad anthropic-skills, che però ha updater proprio, come google-skills: `bash agents/scripts/update-google-skills-repo.sh`)) → aggiornare lo SHA in questa tabella dopo ogni pull.
- Fetch dei data-pinned: `git ls-remote <URL> HEAD` per fissare SHA → sostituire la riga "data-pinned 2026-12-11".
- Nuovo vendor: una riga qui + sezione in `agents/vendor/README.md` + cartella gitignored + file di distillazione nell'agente owner del pattern.
