# Pack documenti ufficio (DOCX / XLSX / PPTX) — ingest e consegna

Reference di **a-knowledge**, distillata dal bundle [`anthropics/skills`](https://github.com/anthropics/skills) (`docx`, `xlsx`, `pptx`, `pdf`, `doc-coauthoring`; licenza **Apache 2.0**, testo locale in `agents/vendor/anthropic-skills/`). Integrazione: `scripts/extract.py` (ingest) + `pdf-ops` (consegna PDF).

## Ingest nel pipeline (cosa fa `extract.py`)

| Formato | Estrattore     | Dipendenza primaria                                       | Fallback senza dipendenza                                                   |
| ------- | -------------- | --------------------------------------------------------- | --------------------------------------------------------------------------- |
| `.docx` | `extract_docx` | `python-docx`                                             | stdlib `zipfile` + XML (`w:p`/`w:t` in `word/document.xml`)                 |
| `.xlsx` | `extract_xlsx` | `openpyxl` (tutti i fogli, tabella Markdown, celle vuote) | stdlib `zipfile` + XML (`<a:t>`-like `t` inline in `xl/worksheets`)         |
| `.pptx` | `extract_pptx` | `python-pptx`                                             | stdlib `zipfile` + XML (`a:t` per slide, ordinamento numerico `slideN.xml`) |

Nessuna GPU, nessun token: l'ingest ufficio è deterministico come PDF/EPUB. I file OOXML sono zip: se le librerie mancano, il fallback stdlib estrae il testo grezzo (perde formattazione, mantiene contenuto interrogabile).

## Regole operative distillate (consegna/edit, non solo lettura)

- **DOCX a runtime**: `python-docx` va bene per creazione semplice; l'unpack/edit/`pack` di `document.xml` (pattern vendor) serve per revisione con track-changes e commenti. `--author` esplicito su ogni commento.
- **XLSX con formule**: un file scritto con openpyxl contiene la formula ma **non il valore calcolato**; i viewer (incl. Zed/Office web) mostrano celle vuote finché qualcuno non ricalcola. Il vendor risolve con `scripts/recalc.py` (LibreOffice headless). Regola pratica: se il consumatore non può ricalcolare, scrivere **valori letterali** e documentare il calcolo in testo; se servono formule vive, allegare la riga di ricalcolo alle istruzioni.
- **PPTX**: il vendor tratta il deck come XML (`ppt/presentation.xml` `sldIdLst`, `ppt/slides/slideN.xml`); `thumbnail.py` rende la verifica visiva obbligatoria prima della consegna. Per a-knowledge (lettura) il fallback testo per slide basta.
- **PDF in output**: già governato da `pdf-ops` (merge, filigrane, moduli, protezione AES-256). Le skill vendor sui moduli (`check_fillable_fields`, `fill_fillable_fields`) sono ridondanti vs `pdf_ops.py`; mantenerle come ispezione, non duplicare lo strumento.
- **Co-authoring (workflow `doc-coauthoring`)**: tre fasi — contesto → struttura iterativa → reader test con sub-agente. Mappare su a-knowledge: prima di generare un documento derivato da un libro, dichiarare audience/tono/lunghezza; poi un pass di "gap check" (i 4 step: chiarezza, ridondanza, conflitti, gap → riscrittura → prossimità a completamento).

## Script vendor disponibili (senza copiarli)

Percorsi locali in `agents/vendor/anthropic-skills/skills/`: `docx/scripts/{accept_changes,comment,merge_runs}.py`, `xlsx/scripts/recalc.py`, `pptx/scripts/{add_slide,slide_text,thumbnail}.py`, `pdf/scripts/*` (forms). Invocarli da path assoluto; prima dell'uso verificare le dipendenze che autodichiarano (`--help`). Se uno script viene promesso a skill embedded, copiarlo con intestazione Apache 2.0 e test (regola del canone per il vendor).

## Quando NON usare questa reference

Per la domanda "cosa dice il documento" usare `chapter_route`/`doc_search` sul chunk-store; questa reference governa ingest di formati ufficio e generazione/consegna, non il reperimento concettuale.
