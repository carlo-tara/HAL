# Upstream anthropics/skills — pin e mapping distillazione

Corpus esterno (Apache 2.0 per skill) usato per **criticare ed estendere** competenze L0/L1 HAL.
Regola authorship: [`l1-from-proto.md`](l1-from-proto.md) — non copiare i proto come testo definitivo.

| Campo | Valore |
|-------|--------|
| Remote | https://github.com/anthropics/skills |
| Clone locale | `vendor/anthropic-skills/` (gitignored) |
| Licenza | Apache 2.0 (verificata a campione: `skill-creator`, `xlsx`, `mcp-builder`, `discernment-nudge`); ogni skill ha `LICENSE.txt` proprio — ricontrollare PRIMA di adottare una nuova skill |
| Update | `bash agents/scripts/update-anthropic-skills-repo.sh` |
| Scope | `skills/` (19). `spec/` + `template/` = standard Agent Skills (agentskills.io), HAL già conforme |

<!-- PIN:START -->
| Campo | Valore |
|-------|--------|
| Commit | `c82f95bc9d46711013adb11f692bcd915f559ce0` (`c82f95b`) |
| Data commit | 2026-12-04 09:28:56 -0800 |
| Subject | Update claude-api skill: harness audit, vision, and SDK examples (#2335) |
| Aggiornato il | 2026-12-10 23:46 +0100 |
<!-- PIN:END -->

---

## Mapping distillazione → bundle HAL

| Skill upstream | Destinazione HAL | Adozione |
|----------------|------------------|----------|
| `xlsx` | `a-seozoom/competencies/sheets` (1.0.0) + interop `a-b2b` | Distillato: schema-first, due-load openpyxl (valori vs formule), formato-cella come stringa (anti serial-date), ID-numerici in testo, nomenclature/lingua. **Non** recalc LibreOffice (assente nel canone): valori calcolati in Python per report, formule solo per modelli consegnati-editabili con nota. No financial-model pack (out of scope) |
| `skill-creator` | `a-agentzero/skill-creator` (1.0.0) + `scripts/skill_qa.py` | Distillato: protocollo authoring (intent→draft→fresh-eyes), 500-line cap + gerarchia references, writing style (spiega il perché, non MUST), test case `evals/evals.json`, loop with-skill vs baseline con variance. **Non** eval-viewer/nohup né packaging ZIP (niente marketplace HAL) |
| `pdf` (lato output) | `a-knowledge/pdf-ops` (1.0.0) + `scripts/pdf_ops.py` | Distillato: merge/split/stamp/meta/forms via pypdf (input-side già coperto da `doc_extract`). OCR non riusato: HAL ha la propria via `needs_ocr`. pdfplumber non installato: niente tabelle-avanzate |
| `mcp-builder` | `a-harness/references/mcp-tool-design.md` | Solo reference: workflow 4 fasi, mcp_best_practices + evaluation. HAL ha già registry/telemetria; il doc governa il design dei nuovi tool |
| `webapp-testing` | `a-product/gherkin/references/e2e-playwright-harness.md` | Pattern con bridge HAL (playwright_navigate/test_run): decision tree, reconnaissance-then-action, `--help`-before-source, wait networkidle. Non i loro script (HAL usa il ponte MCP playwright) |
| `frontend-design` | `a-design/uiux/references/distinctive-aesthetics.md` | Prose: grounding nel soggetto, plan→review-vs-brief→build→critique, restraint, due direzioni (bold vs minimal). Compatibile con stack M3/vanilla |
| `pptx` | `a-product/competencies/deck-authoring` (1.0.0) | Distillato: contenuto-prima, 1 messaggio/slide, QA content/file/visual, design rules. Niente pptxgenjs (runtime AF è python; senza python-pptx: fallback OOXML zip stdlib o Marp) |
| `docx` | `a-product/competencies/docx-authoring` (1.0.0) | Distillato: verificare l'output, edit via docx (python-docx OK), redlining solo se serve. Niente docx-js/pandoc dump |
| `discernment-nudge` | regola in `a-agentzero/SKILL.md` §Discernimento | Solo metodo: quando/not, once per conversation, output formato. Non una skill separata |
| `doc-coauthoring` | workflow in `a-agentzero/commands/document.md` 1.1.0 | Tre stage (context→refine→reader testing) adattati al contesto repo-docs, non a Google Docs |

## Non adottato

| Upstream | Motivo |
|----------|--------|
| `academy-guide` | Promuove Claude Academy, fuori dominio HAL |
| `claude-api` | Vendor-specific: il canone vieta runtime/model alternativi a SystemTwoEngine |
| `brand-guidelines` | È il brand Anthropic; HAL usa `brands/` (a-copywriter) e file stile (a-design) |
| `slack-gif-creator` | Fuori dominio |
| `web-artifacts-builder` | React/Tailwind/shadcn contro lo stack vanilla/M3 di uiux |
| `theme-factory` | Sovrapposto a `chart-styles/` e `illustration-styles/`; rivalutare dopo deck-authoring |
| `algorithmic-art`, `canvas-design` | Distinti in `a-design/illustrator`; pattern opzionali non richiesti |

---

## Regole d'uso

- Deep dive on-demand: `vendor/anthropic-skills/skills/{id}/` — **non** caricare in blocco.
- Post-update: confrontare delta `skills/` ↔ tabella mapping; aggiornare le competenze distillate solo se il delta le tocca.
- Licenze: Apache 2.0 = clone + distillazione con attribution (qui); se una skill futura cambia licenza, trattarla come i corpus NC (solo metodologia riscritta).
