---
name: deck-authoring
kind: competency
version: 1.0.0
description: >-
  Costruisce presentazioni (pptx/Marp) come deliverable di prodotto: narrazione
  one-message-per-slide, speaker notes, QA triple (contenuto/file/visiva) e design
  rules. Usa per deck, slide, pitch, presentation, PRD readout, .pptx.
---

# Competenza L1 — deck-authoring (a-product)

Deliverable di presentazione: pitch, PRD readout, report per lo stakeholder. Distillato da
`anthropics/skills/pptx` (Apache 2.0, pin:
[../../../a-agentzero/references/anthropic-skills-source.md](../../../a-agentzero/references/anthropic-skills-source.md)). Regola madre
upstream: **contenuto prima, design dopo** — un deck con le slide giuste e grafica mediocre
comunica; il contrario è arredamento.

## 1. Narrativa (prima dei file)

- Sintesi in una frase: decisione che il deck deve far prendere, e a chi.
- Mappa: 5–10 slide, **un messaggio per slide**; titolo = affermazione (non «Analisi prezzi»).
- Ogni numero in slide deve avere provenienza (fonte batch `seo/{YYMMDD}`, metrica, ricerca):
  un claim senza fonte nel deck è lo stesso difetto che bocciavamo nel copy (a-copywriter).
- Speaker notes obbligatorie per ogni slide: cosa dire, non ripetere la slide.
- Chiusa con ask esplicito (prossimo passo, decisione, budget).

## 2. Produzione

Nessun runtime Office nel canone:

| Via                         | Quando                                                                                                                                              |
| --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Marp/Markdown** (default) | deck da repo: `slide.md` con frontmatter marp, temi coerenti con i token del brand; convertibile in PDF/HTML/PPTX dove il consumer ha gli strumenti |
| **python-pptx**             | se installato nel runtime del progetto (`import pptx`); template e layout, niente html2pptx/pptxgenjs (non adottati)                                |
| **HTML deck** (a-design)    | quando il deliverable è uno schermo, non un file: reusa i pattern uiux + charts                                                                     |

- Layout: gerarchia tipografica (titolo ≥28pt equiv.), whitespace attivo, max 6 righe testo per
  slide, un grafico per slide (encoding secondo `charts`).
- Palette: da `brands/` o `chart-styles/`; non inventare colori a mano per slide.
- Editing di un .pptx esistente: trattarlo come archivio OOXML (zip): slide layout/template
  non si toccano se non richiesto; la via sicura resta rigenerare dal sorgente Marp.

## 3. QA (richiesta, tutte e tre)

1. **Contenuto**: ogni slide regge da sola senza il parlato; la sequenza risponde a
   situazione→complicazione→soluzione→ask.
2. **File**: riaprire l'output e contare slide/note; nessun placeholder `TBD` residuo;
   font/embedding dichiarati.
3. **Visiva**: conversione in immagini (Marp export o `pdf-ops` per estrarre) e ispezione:
   testo fuori margine, sovrapposizioni, contrasto.

## Non adottato (da upstream)

pptxgenjs/html2pptx (Node runtime fuori canone), editing XML raw delle slide, pack template
aziendali: HAL porta i propri brand file.
