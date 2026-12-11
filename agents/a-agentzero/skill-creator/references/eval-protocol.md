# Protocollo di eval delle skill (adattato da skill-creator upstream)

Indice: 1) quando evalua · 2) test case · 3) run comparati · 4) asserzioni e grading · 5) benchmark e varianza · 6) ottimizzare la description · 7) artefatti e pulizia.

## 1. Quando evalua

- Skill **nuova**: sempre (almeno 3 prompt: uno tipico, uno confine, uno fuori scope).
- Skill **modificata**: quando cambia la descrizione, una regola di output o uno script.
- Skill **esistente senza eval**: quando il trigger fallisce in sessione (falsa attivazione
  o mancato richiamo ripetuto 2+ volte).
- Non serve eval per typo, link o riordini di sezioni.

## 2. Test case

`<skill>/evals/evals.json` (versionato, leggero):

```json
{
  "skill_name": "sheets",
  "evals": [
    {
      "id": 1,
      "prompt": "Normalizza questo export SeoZoom in un CSV pulito",
      "expected_output": "csv senza BOM, ID come testo, descrizione dei formati",
      "files": ["fixture.xlsx"]
    },
    {
      "id": 2,
      "prompt": "Quanto costa un dominio .it?",
      "expected_output": "risposta WITHOUT the skill — fuori scope",
      "files": []
    }
  ]
}
```

I prompt devono essere cose che un utente reale direbbe, non istruzioni che citano la skill.

## 3. Run comparati (stessa ondata)

- **Skill nuova**: run con-skill vs run senza skill (baseline nudo).
- **Skill modificata**: run con la nuova vs snapshot della vecchia
  (`cp -r <skill> /tmp/skill-snapshot-<YYMMDD>` prima di editare).
- Lancia tutti i run nella stessa ondata (parallelismo reale), fuori contesto via
  `spawn_agent` o `test_run`; nel messaggio al sub-agent: path skill, prompt, file input,
  cartella output. Non affidarsi alla memoria: gli output si misurano dai file.
- Workspace dei risultati: `<skill>-workspace/iteration-<N>/eval-<id>/{with_skill,without_skill}/outputs/`
  (gitignored: pattern `*-workspace/` in `agents/.gitignore`).

## 4. Asserzioni e grading

- 2–5 asserzioni oggettive per test («l'output contiene una colonna X», «il CSV non ha BOM»),
  nome descrittivo, verificabili da script quando possibile — un grading scritto a occhio non
  è grading.
- `grading.json` per run: campo `expectations: [{text, passed, evidence}]`.
- Soggettivo (voce, design) → giudizio qualitativo separato, non forzare asserzioni.

## 5. Benchmark e varianza

- Ripeti ogni run ≥2 volte; riporta pass-rate, token e durata come media ± deviazione, con
  delta vs baseline.
- Passata la soglia: la skill migliora l'outcome, non solo il testo.
- Pattern da cercare: asserzioni che passano sempre anche senza skill (non discriminanti →
  rimuovile); eval con varianza alta (flaky → stabilizza il task o l'asserzione); costi
  (la skill aggiunge 4 step per risparmiare 1 riga → sfoltisci).

## 6. Ottimizzare la description (trigger)

1. Costruisci 8–12 query: ~metà devono attivare la skill, ~metà NO (vicine ma fuori scope).
2. Esegui come scelta System 1: `python3 router.py choice "<query>" --options "<skill>,altra,nessuna"`
   (laddove l'infrastruttura di routing del progetto lo consenta) oppure un sub-agent per query.
3. Falsi positivi → stringi il dominio nella description (togli sinonimi larghi), non aggiungere
   «NON usare quando» a raffica: la precisione viene dai confini nominati.
4. Falsi negativi → aggiungi le parole dell'utente, non il gergo interno.
5. Itera finché il set di confine regge; conserva le query nel file `evals/trigger.json` della
   skill.

## 7. Chiusura

- Sintesi in CHANGELOG della skill («eval 2026-12-10: pass-rate 4/6 → 6/6 con snapshot»).
- Nessun artefatto di eval nel commit: workspace sotto `*-workspace/` (gitignored), fixture
  minime sì se servono a riprodurre.
- Se l'eval boccia la skill: è un risultato, non un fallimento — registra in
  `session-learnings.md` il pattern scoperto (regola a-harness §Chiusura outcome-driven).
