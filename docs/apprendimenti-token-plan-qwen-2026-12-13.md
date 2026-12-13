# Qwen Cloud — calcolo costi Token Plan vs PAYG (metodo e dati)

Documento howto, non regola d'agente. Dati **snapshot 2026-12-12/13** (listini
vendor mobili: riverificare con i comandi in fondo).

## Perché serve

Il Token Plan Qwen Cloud non pubblica le tariffe crediti per modello:
`docs.qwencloud.com/token-plan/token-plan-usage-quota` lo dice esplicitamente —
«the actual consumption per request is subject to **Model usage** in the console».
La pagina pricing elenca piani e modelli supportati ma **non** i rate. Quindi il
costo effettivo per token si ricava, non si legge.

## La regola derivata

Dall'unico esempio ufficiale di consumo (Team, `qwen3.6-plus`: 8.349 input →
1,67 crediti; 40.794 cache → 0,82; 573 output → 0,69) incrociando i prezzi PAYG
del modello (docs `model-prices.md`):

> **1 credito ≈ $0,0025 di valore PAYG**

Verifiche di coerenza: rapporto input:output nel consumo 200 vs 1.204
crediti/1M = 6,02, identico al rapporto dei prezzi ($0,5/$3 = 6,0); cache
20 crediti/1M = $0,05/M, coerente. Assumendo linearità (non documentata ma
coerente su tutti e tre i vettori), per un modello con listino PAYG $X/M:
crediti/1M = X ÷ 0,0025.

- `qwen3.8-flash` (PAYG $0,15/$0,47, cache $0,03): **60 cr/1M input, 188 cr/1M
  output, 12 cr/1M cache**; di notte (22–08 UTC+8, badge «40% Off Nights» = −60%)
  24/75/4,8.
- `qwen4-max` e gli altri: stessa formula sul rispettivo listino.

## Misura empirica (screenshot console)

Metodo validato su due screenshot della console billing
(`inbox/tmp-billing/`, 18 e 30 nov 2026, stesso ciclo con reset il 25):

1. **crediti consumati** = `Plan quota × (1 − Remaining%)` alla data dello
   screenshot (Standard: 80.000 × 11,9% = **9.520** dal reset del 25-nov);
2. **token consumati** = somma delle barre del grafico «Usage Details» (Unit
   Tokens, By Day) nella stessa finestra: ~**700M**;
3. rate blended osservato: **≈13,6 crediti/1M token** — molto sotto i 60/1M
  «puri input» perché il workload agente è cache-dominato (+ ore notturne).
   Il che conferma la regola: cache a 12 cr/1M e notte ×0,4 portano il blended
   esattamente in quella fascia.

## Piani e prezzi (snapshot 2026-12-12, regione Singapore)

| Piano | crediti/mese | promo | listino |
|---|---|---|---|
| Lite | 20.000 | $3 | $8 |
| Essential | 45.000 | $5 | $16 |
| Standard | 80.000 | $18 | $25 |
| Pro | 200.000 | $43 | $51 |
| Credit Pack | 20.000 | $15 | — |

Reset mensile (giorno 25 alle 17:00 UTC+8 per i piani Individual con expiry fine
mese); throttle separato: 1.200–4.000 «unità» per finestra di 5 ore (cfr.
`docs/39_throttle-5h-model-sim-2026-12-02.md`).

## Confronto: flash su Token Plan vs qwen4-35b-a3b su PAYG ($/1M, 10:1 in/out)

| Scenario | flash Token Plan (Standard $18) | qwen4 OSS PAYG |
|---|---|---|
| Teorico input/output puri | $0,016 (5,4× più economico) | $0,087 |
| Notturno (−60%) | $0,006 (≈13×) | n/d |
| **Blended misurato 13,6 cr/1M** | **≈$0,003 (≈28×)** | $0,087 |
| Crediti esauriti → Pack $15/20k | $0,010 (≈9×) | $0,087 |

Eccezioni a favore del PAYG: sotto ~2M token totali il PAYG è $0 (free quota
1M input + 1M output); i crediti non consumati non si cumulano; il PAYG non ha
finestre di 5 ore. Capacità mensile Standard sul profilo reale misurato:
80.000 ÷ 13,6 ≈ **5,9B token/mese**.

## Ricetta di riproba (dati mobili, rinfrescare prima di riusare questi numeri)

```bash
# disponibilità/ids per corsia: lista + chat reale (i 404 dicono più delle liste)
curl -s $TP/compatible-mode/v1/models -H "Authorization: Bearer $QWEN_API_KEY"
# TP=https://token-plan.maas.qwencloudapi.com  (id nudi, ~24 modelli)
# PAYG=https://dashscope-intl.aliyuncs.com/compatible-mode/v1 (~107 id)
# orcarouter=https://api.orcarouter.ai/v1 (~215 id, prefisso qwen/)
curl -s $PAYG/compatible-mode/v1/chat/completions -H "Authorization: Bearer $KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen4-35b-a3b","messages":[{"role":"user","content":"ping"}]}'
```

Stato corsie al 2026-12-12: `qwen4-35b-a3b` presente **solo su PAYG**
($0,06/$0,36/M, 1M free); **assente** da token plan (404 `model_not_found` su
id nudo e 4 varianti) e da orcarouter (solo `qwen/qwen4-max`). Listino PAYG
`qwen3.8-flash` snapshot: $0,15/$0,47 (cache input $0,030; tier 2 e 3 $0,113 e
$0,150 input — 429 e 502 osservati sugli upstream: rate-limit, non guasti).

## Collegamenti

- Registro sessione: `product/session-learnings.md` (2026-12-13).
- Flusso selettore Zed: `agents/project-skills/harness-hal/SKILL.md` §Regola 6.
- Follow-up: ToDo HT-063 (switch qwen4-35b-a3b quando arriva su token plan),
  HT-064 (bug commenti persi in `update_models.py`), HT-065 (armare lane vllm).
