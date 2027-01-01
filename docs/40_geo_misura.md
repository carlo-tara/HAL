# 40 — GEO/AEO: integrazione in HAL e metodo di misura

Stato: **metodo approvato in sessione 2027-01-02**, soglie da pre-registrare
dopo il primo baseline (28 giorni). Sostituisce l'aspettativa di un «documento
GEO» che in `docs/` non è mai esistito (verificato: `ls docs/`, grep GEO/AEO →
nessun corpo; la scoperta nasce dalla regola «il success di un tool non è
prova: vale la rilettura»).

## Principio

La visibilità su motori generativi (AI Overviews, ChatGPT, Perplexity) si
gestisce come ogni altra policy HAL: **metriche → baseline → intervento →
riverifica**, mai opinioni. Un intervento GEO che non ha metrica pre-registrata
non è un intervento, è un'ipotesi non tracciata.

## Le quattro metriche (e dove si misurano)

| # | Metrica | Fonte | Soglia |
| --- | --- | --- | --- |
| M1 | Citazioni/brand menzioni nelle risposte AI | `get_ai_visibility_results` + `get_ai_visibility_sources` (tracker OpenSEO per il progetto SEO) | baseline 28 gg, poi Δ pp |
| M2 | Click/impression da scope generativo | `get_search_console_performance` (scope `generativeAi`) | trend mensile |
| M3 | Qualità della risposta HAL sulle domande del mercato | gold-set GEO-dedicato in `benchmark/gold_set/` (stesso formato di `gold_set.jsonl`), via gold-member di `make eval-suite` | score ≥ baseline, Δ ≥ −2 pt |
| M4 | Costo/latenza per risposta buona | `make latency-budget` + `make mcp-report` (per caller/purpose) | quota `s1` su, `gap` sotto il valore del primo report |

Regola di canone: i numeri entrano nei documenti solo se prodotti nella stessa
transazione; le soglie si scrivono dopo la prima misura, mai prima.

## Metodo

1. **Baseline (28 gg)**: un giro M1–M4 senza toccare nulla; salvare i numeri
   in `benchmark/history/geo-baseline.json` (nuovo, schema libero ma
   datato+tracciato) e pre-registrare le soglie di accettazione.
2. **Interventi candidates** (ciascuno = slice separato, una metrica target):
   - pagine e FAQ: skill `a-seozoom` (on-page, schema, topic cluster);
   - contenuto che le risposte AI citano davvero: audit AI-visibility
     (`get_ai_visibility_sources` → gap tra competitor citati e pagine proprie);
   - formato citabile: risposte brevi e fattuali nei punti chiave (heading
     H2 domanda → risposta ≤ 60 parole), misurato con M1, non a gusto.
3. **Riverifica**: stesso giro di 28 gg dopo l'intervento; Δ contro baseline;
   verdetto nel registro (`product/session-learnings.md` con `/learn !`), non
   nella chat.

## Integrazione HAL

- Il pilota Pi (`benchmark/pi/`) è il primo strumento di misura GEO-adiacente:
  confronta risposte a pari modello (`orcarouter/qwen/qwen3.8-flash`) con/senza
  canone MCP; le sue soglie §9 (costo −20%, prima passate ≥ baseline−5pp,
  canone consultato ≥75%, chiamate vietate 0) sono pre-registrate in
  `benchmark/pi/config.json` e calcolate da `pi_report.py`.
- Le chiamate di misura passano dal facade: `purpose` dichiarato, caller per
  braccio, così `mcp-report` risponde a «quando, quale, perché» anche per il
  GEO.
- Nessuna dipendenza da chiavi esterne nei documenti: interpolazione
  `${ORCAROUTER_API_KEY}` (vedi `benchmark/pi/models.json`), mai valori.

## Anti-pattern (imparati dalla sessione 2027-01-02)

- Numeri «di memoria» in un documento permanente: vietati dalla guida
  apprendimenti (fonte o si rimisura); questo doc nasce da un allarme proprio
  su quello.
- Trattare l'astensione di System 1 (`escalate_system2`) come un errore: sui
  10 item gold la maggior parte dei miss era in escalate = comportamento
  onesto; conta il silent miss, non il raw match (4/10 con 1 solo silent miss).
