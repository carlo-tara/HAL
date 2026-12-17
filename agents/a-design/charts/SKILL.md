---
name: charts
parent: a-design
version: 1.4.0
competencies:
  - scelta-tipo
  - leggibilita
  - implementazione
  - qa-grafici
description: >-
  Reason why: senza scelta del tipo e controllo di leggibilità, i grafici confondono o distorcono i dati. Data Visualization integrata in a-design: scelta del tipo, encoding visuale, implementazione (SVG/D3/canvas/HTML) e QA. Style in .cursor/chart-styles/. Usa per chart, grafici, serie temporali, funnel, KPI visuali, dashboard analytics.
---

# charts — Data Visualization & Effective Charts

Skill di Data Visualization e grafici efficaci. Competenza integrata di **a-design**.

---

## Principio guida

> Un grafico buono risponde a **una domanda** in pochi secondi. Se il lettore deve studiare la legenda, decodificare colori o confrontare angoli, riprogetta.

Priorità:
1. **Messaggio** — quale confronto / trend / composizione deve emergere?
2. **Tipo** — encoding più diretto (posizione > lunghezza > angolo > area)
3. **Declutter** — togli tutto ciò che non serve alla lettura
4. **Etichette** — unità, fonte, periodo; etichette dirette quando possibile
5. **Stack progetto** — riusa token/UI esistenti

---

## Temi come dati

Il tema è un file dati separato (`.cursor/chart-styles/{nome}.md`, schema in
`chart-style-template.md`): palette, font pairing e default di progetto
vivono lì, non nel codice del grafico. Variante tema = nuovo file: skill e
grafici esistenti non si toccano, l'asset si rigenera dal file. Il tema è
completo solo con lo showcase di verifica (mini-grafico che usa esclusivamente
i colori del file).

## Competenze integrate

- `scelta-tipo`: Intent → tipo grafico
- `leggibilita`: Encoding, declutter, accessibilità
- `implementazione`: Target di output (SVG, D3, canvas, HTML, Python)
- `qa-grafici`: Checklist pre-consegna
