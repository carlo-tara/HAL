---
name: pdf-ops
parent: a-knowledge
version: 1.0.0
description: >-
  Reason why: senza produzione PDF locale, ogni report (audit, dispense, sintesi)
  nasce in HTML e muore lì, e unire o proteggere PDF esistenti diventa scripting ad
  hoc. pdf-ops: merge, split, estrazione pagine, filigrana, metadati, protezione
  AES-256, lettura/compilazione moduli — via `scripts/pdf_ops.py` (pypdf/reportlab,
  CPU-first, zero token). Usa per unire PDF, estrarre pagine, timbrare, compilare
  moduli, proteggere o ispezinare PDF.
---

# pdf-ops — Produzione e manipolazione PDF

Skill integrata di **a-knowledge**. Lato **input** del documento (lettura, chunk, routing):
`doc_extract`/`chapter_route` (hal_mcp_docs). Lato **output** e operazioni strutturali:
questa skill. Distillato da `anthropics/skills/pdf` (Apache 2.0, pin:
[../../a-agentzero/references/anthropic-skills-source.md](../../a-agentzero/references/anthropic-skills-source.md).

## Strumento

```bash
python3 agents/a-knowledge/scripts/pdf_ops.py <info|merge|split|extract|stamp|meta|encrypt|forms> ...
# ogni subcomando accetta --help
```

Regole d'uso (canone webapp-testing importato): provare `--help` prima di leggere il source;
lo script è un black-box deterministico, non un riferimento.

## Scelte di design

- **Dipendenze già nel gateway**: `pypdf` (struttura: unione, divisione, cifratura, campi
  modulo) e `reportlab` (overlay filigrana). `pdfplumber` non è installato e non serve:
  l'estrazione testo/tabelle è di `doc_extract`; l'OCR resta la via `needs_ocr` di
  `doc_extract`, non si duplica.
- **Ogni scrittura produce un file nuovo** (`--out`): mai sovrascrivere l'input; l'edit in-place
  di un PDF è corruzione potenziale.
- **Cifratura AES-256** con password utente; `--print-only --restrict` per sola stampa;
  la password owner serve solo per revocare i permessi in futuro: se l'utente non la chiede,
  dichiarare nell'output che il file è irrevocabile.
- **QA dopo ogni generazione**: `info` sul file prodotto (pagine attese, non cifrato se non
  richiesto); campi modulo: `forms` prima (inventario) e dopo (valori). Un PDF «creato» senza
  riaprire è non verificato (a-harness §Verità del gate).

## Ricette ricorrenti

| Obiettivo                                | Sequenza                                                                                                 |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| Unire capitoli/sezioni in un dispense    | `merge a.pdf b.pdf --out dispense.pdf` → `info`                                                          |
| Estrarre un capitolo da un libro chunked | `extract libro.pdf --pages 12-18 --out cap3.pdf` (le pagine corrispondono all'outline `docs_list`)       |
| Timbrare draft (BOZZA/CONFIDENZIALE)     | `stamp report.pdf --out report_bozza.pdf --text BOZZA`                                                   |
| Compilare un modulo ricevuto             | `forms modulo.pdf` (elenca i nomi dei campi) → `forms modulo.pdf --data valori.json --out compilato.pdf` |
| Report SEO in PDF                        | genera HTML/PNG con `docs_report`/`a-design`, poi stampa-to-PDF del consumer o `merge` di più pezzi      |

## Non adottato (da upstream)

Form-filling via browser/pdftk, OCR con tesseract (HAL usa `needs_ocr` di `doc_extract`),
creazione PDF da html2text/pandoc (non nel runtime), estrazione tabelle avanzata pdfplumber.
