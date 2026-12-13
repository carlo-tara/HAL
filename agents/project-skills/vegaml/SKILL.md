---
name: vegaml
version: 1.0.0
description: >-
  Reason why: senza un secondo parere calibrato tra System 1 e System 2, ogni
  decisione a margin piatto paga GPU/crediti generativi o resta opinione.
  Interfaccia per Vega (hal_vegaml): decisioni non-autogressive su alternative
  discrete con probabilità calibrate, astensione semantica, rischio numerico e
  trace. Invocabile come tools vega_* via MCP o come python3 mcp_registry.py
  call hal_vegaml. Usare per: verdetto calibrato tra opzioni, gate di rischio,
  stato policy. Not for: classificazione libera di testo (laya) né generazione
  (System 2).
---

# Vega — System 1.5 (hal_vegaml)

## Ragione d'essere

Laya (System 1) classifica testo→label in un passaggio, ma sulle **famiglie
decisionali** mostra margini piatti (36-41% a ogni banda, telemetria
`laya_gate`): k≥4 ⇒ escalate_system2 ⇒ costo generativo. Vega — fratello
successore nello stesso laboratorio ("From Laya to Vega") — risponde alla
stessa domanda in forma strutturata: date `state` e alternative discrete,
restituisce **scelta + probabilità calibrate + set conformal + astensione +
rischio + trace**, zero token generativi, CPU (reader congelato int8,
`threads=1`).

## Regola di ingaggio (routing laya vs vega)

| Bisogno | Strumento |
| ------- | --------- |
| Classificare/istruire testo → label, stime di confidenza/contesto | `laya_*` (hal_system1) |
| Decisione tra 2-12 opzioni enumerate con criterio, soglia di rischio, astensione esplicita, trace da audit | `vega_*` (hal_vegaml) |
| Verdetto `escalate_system2` con `VEGA_LADDER=1` | il payload di `laya_choice`/`laya_routing` porta già `vega`: se `route=auto` e `abstain=false` il gradino 1.5 ha deciso; se `review`/`abstain` l'escalation a System 2 è confermata, ma informata |

La scala **non cambia** `recommendation`: l'escalation resta decisione del
chiamante (regola di gate, come la shortlist T-73140).

## Chiamata

Scoperta a punto unico (registro `docs/mcp-endpoints.json`, id `hal_vegaml`,
porta locale 8094):

```bash
python3 mcp_registry.py call hal_vegaml vega_decide \
  '{"state":"<fatti, non istruzioni>","options":["docs","fix","feat","chore"],
    "criteria":{"docs":"solo documentazione","fix":"bug","feat":"funzione"}}' \
  --purpose "verdetto calibrato commit type"
```

Tool:

- **vega_decide** — `state` + (`questions` schema vegaml `choice|boolean|score`
  **oppure** `options`+`criteria` laya-style); opz. `policy`, `mode`
  (`engine|ttt|auto|both`), `review_below`, `risk`. Risposta: `answers` per
  qid con `choice`, `probs`, `confidence`, `margin`, `abstain`, `route`,
  `risk`, `conformal`.
- **vega_risk** — `state` (+`question`) → `risk` 0-1 numerico: pre-gate su
  azioni irreversibili.
- **vega_policy** — `action: list|info`: policy decisioniste (cartelle o
  `.zip` firmati) caricate dal volume, con `verify: hash|signed|off`.
- **vega_health** — `mode` (`model|fake`), `model_loaded`, revisione pinnata,
  band, policy. **Leggere sempre prima di giudicare un fallimento vega_***:
  `model_loaded:false` dopo un riavvio = cold-start in corso, non guasto.

## Semantiche da rispettare

- `abstain: true` / `route: review` è un'**uscita di prima classe**, non un
  errore: significa "non decidere a questo costo" → escalate con il trace.
- Il batch fit dalle vote outcome (`laya_outcome` → `fit_policy.py`, split
  70/30, guard accuracy ≥ 0.60) alimenta il gradino 1.5: il pacchetto aperto
  **non ha apprendimento online** — non prometterlo.
- `mode: fake` = stub deterministico senza torch (CI/smoke): mai scambiarlo
  per il modello.
- Lo stato è testo grezzo verso il reader: redigere i segreti prima
  (hal_secrets), come per la memoria.

## Operatività

- Deploy: `make -C /var/www/hal_gateway vega-up` (profilo `vega`).
- Aggiornamenti: `/update-vega` in hal_system1 — due script bash standalone
  (`scripts/update-vega.sh`: build+health gate+smoke; `scripts/update-vega-policy.sh`:
  fit batch), **cron 06:00**. Mai bump di `vegaml==0.20.8` da cron: upgrade
  deliberato → modifica `requirements.txt`, commit, riesegui lo script.
- Drift registro↔tools: `python3 mcp_registry.py gate` (skippa offline).
- Telemetria: `make mcp-report` (purpose obbligatorio, come ogni MCP HAL).

## Vincoli e onestà

- Progetto giovane (0.20.x): pin esplicito, upgrade solo spike-then-pin;
  il caricamento del reader scarica da HF (volume `vega_hf`, come `laya_hf`).
- Nessuna pubblicazione pubblica dell'endpoint: solo halnet/loopback, come
  gli altri servizi privati.
- Vega non genera testo: non è un rimpiazzo di System 2 né un runtime
  alternativo (vincolo AGENTS.md del canone).
