# Catalog routing — usare un catalogo upstream come filtro, mai come contesto

Distillato da `google/skills` (Apache 2.0 — pin:
[../../references/google-skills-source.md](../../references/google-skills-source.md),
skill upstream `finding-google-skills`) e dalla pratica HAL dei corpus in `agents/vendor/`.
Pattern di authoring/QA: come interrogare un catalogo esterno (index.json, JSONL, elenco
di skill) quando si progetta o si critica una skill, senza inalarlo.

## Il contratto

1. **Il catalogo è routing, non contesto.** Scaricalo, usalo per filtrare, e butta:
   l'elenco completo non deve mai finire nel contesto della conversazione né di una
   skill. Se una riga di descrizione ti serve davvero, è già distillata nel pin.
2. **Byte-exact + verifica del parse prima dell'uso.** `curl`/lettura cruda, non
   renderer; poi parse esplicito (JSON valid? schema atteso?) prima di fidarsi dei
   campi. Un rc=0 non è successo: è successo quando il parse restituisce la struttura.
   (Analogo HAL: `validate_sql` prima di `run_sql`; `--check` dopo `toth_index.py`.)
3. **Shortlist ≤3, full fetch solo dei match.** Dal catalogo filtra per descrizione su
   criterion, massimo 3 candidati, poi leggi il SKILL.md completo solo di quelli.
   Lettura a imbuto, non a tappeto.
4. **Integrità dei nomi.** Mai citare skill o path che non compaiono nel catalogo
   ("ne esiste una che…"): se non è nell'indice, non esiste. Vale anche al contrario:
   il mapping di un pin cita nomi esatti verificati riga per riga.
5. **Vuoto onesto.** Se nessuna candidata matcha, dichiararlo e proporre il vicino più utile:
   non forzare un adozione per riempire la tabella di mapping.

## Applicazione HAL

- **Nuovo corpus vendor** → la riga in `vendor-source-pins.md` e il file
  `references/<corpus>-source.md` si compilano così: catalogo → shortlist per dominio
  aderente → lettura solo delle candidate → mapping con anchor reali.
- **Aggiornamento pin** → diff `index.json` (nome+descrizione) ↔ tabella mapping del
  pin: le righe adottate cambiate upstream sono le uniche da riverificare (non tutto il
  corpus).
- **Skill che promettono scoperta** (es. routing tra competenze) → la stessa regola
  a imbuto vale dentro la skill: index in testa, corpo su richiesta.

## Non adottato qui

La meccanica specifica di `npx skills add` / marketplace resta upstream: HAL non è
un marketplace e non esegue installer esterni nel canone.
