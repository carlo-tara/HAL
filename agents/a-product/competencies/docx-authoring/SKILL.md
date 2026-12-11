---
name: docx-authoring
kind: competency
version: 1.0.0
description: >-
  Produce e verifica documenti Word (.docx) come deliverable: export di PRD, specs,
  decision doc con stili, indice e verifiche di riapertura. python-docx nel gateway;
  niente docx-js/pandoc. Usa per docx, Word, documento deliverable, PRD word.
---

# Competenza L1 — docx-authoring (a-product)

Deliverable Word per prodotti/consumers che lo richiedono. Distillato da
`anthropics/skills/docx` (Apache 2.0, pin:
[../../../a-agentzero/references/anthropic-skills-source.md](../../../a-agentzero/references/anthropic-skills-source.md)).

## Produzione

- `python-docx` è installato nel gateway: generare da lì (heading gerarchici, tabelle,
  liste numerate), non incollare HTML in Word o convertire a valle senza strumenti nel canone.
- Partire dai contenuti approvati: PRD via `prd-authoring`, sintesi via `/document`. Il
  documento è un involucro: la qualità è quella del testo, la forma è stili.
- Stili: riusare il template del consumer se esiste (`DocumentExisting` di python-docx);
  mai formattazione diretta sparsa quando esiste uno stile.
- Immagini/tabelle da file (charts, export `sheets`) non da screenshot, se la sorgente esiste.
- L'indice è un campo: python-docx può inserirlo ma **Word lo rigenera a mano**
  (`F9`/Update): dichiararlo nella consegna, non promettere un indice già popolato.

## Verifica (non negoziabile — importata da upstream)

Ogni .docx scritto si **riapre**:

```bash
python3 - out.docx <<'EOF'
import sys, docx
d = docx.Document(sys.argv[1])
print("paragrafi:", len(d.paragraphs), "tabelle:", len(d.tables),
      "section:", len(d.sections))
EOF
```

- Heading presenti e nell'ordine giusto; nessun segnaposto del prompt nel testo.
- Se il documento deve passare a revisione: la via leggera è NOTES in coda + versione nel
  nome file (`PRD-1.2.docx`); il redlining/tracked changes (XML `w:ins`/`w:del`) **non** è
  supportato dal canone — dichiararlo quando il consumer lo chiede, senza improvvisare diff.

## Editing di docx esistenti

- Lavorare su copia; salvare con nome/versione nuovi.
- `python-docx` non preserva tutto: textbox/SmartArt possono perdersi — per
  check rapido, unzippàre (`unzip -l file.docx`) e cercare `word/media/`, `word/embeddings/`
  prima di promettere fedeltà dell'edit.

## Non adottato (da upstream)

docx-js (Node), pipeline unpack/XML/repack per editing chirurgico (riserva a richieste
esplicite con L2 dedicata), commenti/redlining nativi, conversione PDF via LibreOffice
(absente nel runtime; via: `pdf-ops` per assemblati, o export nativo Word del consumer).
