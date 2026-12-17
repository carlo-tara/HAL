# Estetica intenzionale (non default di template)

Reference di **uiux**, per le pagine nuove o reshapate. Distillata da
`anthropics/skills/frontend-design` (Apache 2.0, pin:
[../../../a-agentzero/references/anthropic-skills-source.md](../../../a-agentzero/references/anthropic-skills-source.md)).
Si aggiunge a WCAG/layout di uiux, non li sostituisce: prima l'accessibilità e lo stack
M3/vanilla, poi la voce visiva.

## Grounding nel soggetto

La direzione visiva nasce da **cosa è la pagina**, non da una libreria di stili: un catalogo
di caffè non ha la griglia di un cruscotto B2B. Prima di scrivere CSS, dichiarare in due righe
soggetto, pubblico e decisione che la pagina deve facilitare.

## Due direzioni plausibili, poi una

Quando la voce non è ovvia: delineare brevemente due direzioni (es. editoriale-serif vs
densa-system) con 2–3 scelte concrete per ciascuna (tipografia, palette, ritmo, un pattern
distintivo), sceglierne una e mantenerla. Il valore è la coerenza, non la varietà.

## Scelte che «non leggono da template»

- Tipografia: una famiglia con carattere, gerarchia di dimensioni decisa (non scala di default);
  quando il dominio lo chiede, un display font per i titoli — nel canone, la via minima sono
  i font già serviti dal progetto o `brands/`.
- Palette: 1 colore d'accento + neutri con temperatura; i gradienti generici e le ombre di
  libreria sono il marker più visibile del default.
- Ritmo/layout: alternare densità e respiro; una griglia che rompe la simmetria dove il
  contenuto lo chiede (non «card uguali in riga»).
- Un pattern distintivo per pagina (guida/chrome, sezione hero editoriale, numerazione) invece
  di tre effetti decorativi.

## Processo (plan → review vs brief → build → critique)

1. Plan: le scelte sopra, scritte prima del codice.
2. Review vs brief: ogni scelta serve soggetto/pubblico/decisione? Se una non risponde, è décor.
3. Build: stack uiux (vanilla/M3, niente dipendenze nuove per un effetto).
4. Critique a freddo: riguardare come estranei — cosa tradisce il template? Una sola correzione
   alla volta, non un restyling a ondate.

## Restraint

Il «no» è una scelta di design: meno effetti, più intenzione. Se la pagina funziona in
bianco/nero, la gerarchia è vera; se regge solo coi colori, il problema è la struttura.

## Anti-«AI slop» — defaults da non ereditare

Checklist prima della messa online (distillata dalla passata `frontend-design`):

- **Tipografia**: niente Inter/Roboto/system-ui «per default» o come unica
  famiglia: una display voice con carattere + una workhorse leggibile,
  dichiarate nel tema. Arial/Helvetica non sono una scelta.
- **Colore**: vietato il gradiente viola/indigo su bianco come «modo default»;
  neri/bianchi puri solo se scelti, non di libreria. La palette viene dal
  grounding (soggetto/brand), non dal tema più usato altrove.
- **Struttura = informazione**: niente trio hero centrato + tre card + footer
  come schema automatico; l'ordine dei blocchi segue il significato
  (Cosa → Perché → Come → Dove → Fiducia → Nota), non la simmetria.
- **Motion sobrio**: transizioni ≤300ms solo su feedback e cambi di stato;
  niente loop perpetui né decorazioni animate; rispettare
  `prefers-reduced-motion`.
- **Forme e ombre**: radius grandi e `shadow-md` non sono default: angoli,
  ombre e densità coerenti con la scelta dichiarata nel tema.
- **Testo**: niente copy-filler («Scopri il futuro…»): il titolo è
  informazione, il resto regge contenuto reale.

Se una scelta non sa giustificarsi contro queste righe, è slop del modello,
non design.
