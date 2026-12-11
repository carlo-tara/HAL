---
name: sheets
kind: competency
version: 1.0.0
description: >-
  Ragione d'essere: senza un canone tabellare, ogni export SeoZoom o lead list B2B
  viene analizzato ad hoc e i file consegnati si guastano in silenzio (date seriali,
  ID scientifici, percentuali fuori scala). Gestione xlsx/csv: lettura con due
  passate, normalizzazione, consegna con formati e controlli deterministici.
  Usa per xlsx, csv, tsv, tabellati, export SeoZoom, liste keyword o lead.
---

# Competenza L1 — sheets (a-seozoom)

Gestione di fogli di calcolo (.xlsx/.csv/.tsv) come input o output. Integrata in **a-seozoom**;
usata da `seo-import` (ingressi), `metriche-analisi` (normalizzazioni) e `a-b2b` (lead list,
via interop dichiarata nel bundle radice). Pin upstream:
[../../../a-agentzero/references/anthropic-skills-source.md](../../../a-agentzero/references/anthropic-skills-source.md).

## Lettura (input)

Un file xlsx contiene formule **e** valori; una singola passata non dà entrambi:

```python
wb_f = openpyxl.load_workbook(path)                  # formule (stringhe), None se mai ricalcolate
wb_v = openpyxl.load_workbook(path, data_only=True)  # valori cachati, None se il file non è mai stato ricalcolato
```

- `data_only=True` **e salvare** è distruttivo: sostituisce ogni formula con un letterale. Mai salvare un workbook caricato in questa modalità.
- Sconfinamento difensivo: `if not row or len(row) <= col_idx: continue` — le colonne vuote a fine tabella non hanno cella con indice.
- Bulk: `pd.read_excel(path, dtype=str)` per letture grezze; convertire i tipi **dopo**, esplicitamente.
- CSV: `csv.Sniffer()` per delimiter/quote, poi encoding `utf-8-sig` (BOM SeoZoom) e `newline=""` come da RFC 4180.

## Consegna (output) — regole non negoziabili

- **Formule, mai valori cablati**: il foglio deve ricalcolarsi. Eccezione HAL: nel canone non c'è LibreOffice, quindi un file con formule consegnato così com'è mostra celle vuote a chi legge con `data_only` (pandas/preview). Per i **report** chiudere i valori in Python e dichiararlo; per i **modelli** destinabili a Excel tenere le formule con una nota sul primo foglio.
- **Ogni formula nuova ha il suo `number_format`**: niente è dedotto. Una data non formattata esce `45337`, il 30% esce `0.3` — e se il valore è salvato come `15`, esce `1500.0%`. Le percentuali si salvano in frazione (`0.15` + formato `0.0%`).
- **Anni e ID come testo** (`number_format='@'` o `str`): `2024` col separatore diventa `2,024`; un part number numerico troncato in notazione scientifica è un difetto di consegna.
- **Celle unite**: scrivere solo l'ancora in alto a sinistra; le altre sono `MergedCell` di sola lettura.
- **`load_workbook(rich_text=True)`** quando serve il formatting parziale del testo; altrimenti il `.value` è un `CellRichText`, non una `str`.

## QA minima (deterministica, senza Office)

- Intestazioni: uniche e non vuote (doppioni o vuoti = Excel propone «ripara»).
- Nessun `NaN`/`None` Materializzato come stringa letterale «nan» nei dati normalizzati.
- Ogni colonna di date/percentuali/valori ha il proprio `number_format`.
- Su edit di file esistenti: confrontare la mappa `{cella: formula}` prima/dopo (passata default) — nessuna formula toccata fuori scope.

## Non adottato (distillazione da anthropics/skills `xlsx`)

Recalc via LibreOffice (`recalc.py`): nel runtime HAL non c'è `soffice`; il pattern
«verifica i valori cachati» è sostituito dalla QA sopra. Il pack _financial modeling_
(colori input/formula, stili da investment banking) è fuori dominio SEO/B2B: riusato solo
il canone numerico (frazioni, negativi tra parentesi, `#,##0`).
