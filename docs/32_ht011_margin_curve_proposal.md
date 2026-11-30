# HT-011 — Proposta di soglia da curva margin→accuracy (rigenerato 2026-11-30 da `laya_calls`)

> Questo file è generato da query:calcolati live, nessuna trascrizione manuale. Rigenerare con lo script in testa alla voce ToDo quando servono numeri aggiornati.

## Dati

**173 voti decision-family con verità esterna** (fonti commit/explicit/routing, riga di inferenza, con margin non-null) su ('mcp_choice', 'mcp_routing', 'smart_option', 'decision'). Accuracy complessiva: **41.6%**.

| banda margine | n | accuracy |
|---|---|---|
| <0,15     |  50 | 0.380 |
| 0,15–0,3  |  35 | 0.400 |
| 0,3–0,5   |  33 | 0.394 |
| 0,5–0,8   |  37 | 0.351 |
| ≥0,8      |  18 | 0.722 |

Cumulative: ≥0.5 → 47.3% (n=55)·≥0.6 → 53.8% (n=39)·≥0.8 → 72.2% (n=18).

## Lettura

1. Sotto 0,5 la curva è piatta fra 38 e 40%: nessun ritaglio basso supporta il direct.
2. Sopra 0,5 l'accuracy sale (47%) ma il campione è piccolo (n=55) e la fascia >0,8 è dominata dai voti commit 11-15/16 (via CLI `smart_option`, 5 opzioni) e dai casi docs↔skill.
3. Il regime dove FAST_MARGIN decide davvero (k≤3, single-pass) resta il punto cieco: i voti k≤3 ad alto margine sono unitari. Muovere la soglia senza dati su quel regime =decisione non provata (precedente HT-003: ≥0,7→0,5 peggiorò il drift).

## Miss ad alto margine (≥0,6, verità esterna): 18 righe

| hash | data | funzione | margine | S1 scelse | correzione |
|---|---|---|---|---|---|
| `f218c95c` | 11-15 | smart_option | 0.93 | refactor | feat |
| `0a8e91e5` | 11-16 | smart_option | 0.93 | refactor | feat |
| `fabfc240` | 11-16 | smart_option | 0.91 | refactor | docs |
| `60920331` | 11-29 | mcp_choice | 0.89 | fix | feat |
| `b224a044` | 11-16 | smart_option | 0.83 | refactor | docs |
| `9e05cbe7` | 11-16 | smart_option | 0.80 | refactor | docs |
| `732433c1` | 11-22 | mcp_choice | 0.78 | A | C: COMMAND_SOURCE_OVERRIDES — l'in |
| `1af6928f` | 11-20 | mcp_choice | 0.74 | refactor | docs |
| `89a1c237` | 11-16 | smart_option | 0.71 | refactor | docs |
| `38583b55` | 11-21 | mcp_choice | 0.71 | refactor | fix |
| `3954261d` | 11-18 | mcp_choice | 0.71 | docs | fix |
| `21131b4b` | 11-22 | mcp_choice | 0.70 | style | test |
| `e5c9598e` | 11-18 | mcp_routing | 0.67 | docs | skill |
| `dae85f3b` | 11-23 | mcp_choice | 0.66 | fix | feat |
| `a7e62f26` | 11-23 | mcp_routing | 0.63 | chiudi la voce | escala a umano: azione owner (wall |
| `5c4219cf` | 11-25 | mcp_routing | 0.62 | docs/ |  |
| `337a98ce` | 11-16 | mcp_routing | 0.62 | docs | skill |
| `7514201d` | 11-16 | mcp_routing | 0.61 | docs | skill |

Coppie ricorrenti: docs↔refactor 5; docs↔skill 3; feat↔refactor 2; feat↔fix 2; A↔C 1; fix↔refactor 1; docs↔fix 1; style↔test 1; chiudi la voce↔escala a umano 1. Nessuna correzione randomica: sono 3-4 confini definitori (refactor↔docs/feat, docs↔skill, fix↔feat) già censiti in BOUNDARY_RULES. Errore di label, non di segnale → la riparazione è nel protocollo (gloss delle opzioni), non nella soglia.

## Proposta

- **Non muovere FAST_MARGIN/ROUTE_FAST adesso**: esito negativo dichiarato (dati sopra), precedente HT-003.
- **Portare la misura sul regime k≤3**: l'unico upgrade che chiude HT-011 è oro su decisioni binarie/ternarie con verità esterna — delegato a HT-005 (estensione oro) + blind set HT-023 (che però è k=4: serve una variante k≤3, nuovo figlio se l'umano approva).
- **Risolutore label per le coppie fisse** (refactor↔docs, docs↔skill): due righe di gloss nelle opzioni — a carico umano quali definizioni adottare.
