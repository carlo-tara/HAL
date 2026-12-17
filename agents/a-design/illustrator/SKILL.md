---
name: illustrator
parent: a-design
version: 1.7.0
competencies:
  - stile-visivo
  - prompt-composizione
  - preview-render
  - qa-artefatti
description: >-
  Reason why: senza uno stile e una pipeline di anteprime, le immagini non restano coerenti col brand. Genera illustrazioni coerenti orchestrando stile-visivo, prompt-composizione, preview-render e qa-artefatti. Style file in .cursor/illustration-styles/, API da .env. Usa per illustrazioni, hero, icone, asset visivi.
---

# illustrator — Visual Assets & Illustration Pipeline

Skill per la generazione di illustrazioni coerenti e asset visivi AI. Competenza integrata di **a-design**.

---

## Competenze integrate

- `stile-visivo`: Onboarding, style file, coerenza visiva
- `prompt-composizione`: Formula prompt, varianti A/B/C
- `preview-render`: Anteprime → render via script
- `qa-artefatti`: Ispezione artefatti AI

## Stile come dati

Lo stile visivo vive in `.cursor/illustration-styles/{nome}.md` (brief
standalone: medium, palette, luce, texture, negative). Variante stile =
nuovo file, senza ricaricare la skill. Pipeline: brief → prompt che cita il
file stile → `scripts/generate-image.py --style {nome}` → preview → QA. Un
asset di riferimento rigenerato dal file (showcase) verifica la coerenza
prima della produzione in serie.
