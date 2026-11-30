---
version: 1.1.0
---

# /laya — Invocazione Laya System 1

## Obiettivo

Consultare **Laya** (System 1 di HAL) per eseguire valutazioni veloci, instradamento, classificazione e scelte discrete a basso costo cognitivo prima di passare al ragionamento approfondito di System 2.

## Esecuzione

Tramite terminale:

```bash
python3 /var/www/hal_system1/router.py routing "<testo o problema>" --routes "<rotta1>, <rotta2>, <rotta3>"
python3 /var/www/hal_system1/router.py choice "<prompt di decisione>" --options "<opzioneA>, <opzioneB>"
python3 /var/www/hal_system1/router.py score "<testo da valutare>" --criteria "<criterio>"
```

Oppure in Python:

```python
from router import handle_choice, handle_routing, handle_score
```

## Protocollo di default (telemetria 2026-11-30, ~56k chiamate)

1. **Triage sempre da S1**: la richiesta grezza passa da `noul` prima di System 2 (`python3 /var/www/hal_system1/router.py noul "<testo>"`). Se il verdetto chiude (reuse 93,7% a ~2 ms, 99,9% di accuratezza misurata), la chiamata S2 (~2–3k token, ≥2,5 s) non va fatta; registrare `python3 agents/a-agentzero/scripts/token_budget.py log s1_call`.
2. **Branch a margine, mai a confidence**: con `--json` usare `margin`/`recommendation` (`system1_direct` | `accept_with_caution` | `escalate_system2`); la `confidence` è 1-entropia e sul benchmark ha prodotto 32/32 fallback inutili.
3. **k≥4**: S1 ordina, non decide — la `shortlist` top-2 va inserita nel prompt di System 2 come insieme ridotto da valutare, non come verdetto.
4. **Famiglie in override**: `LAYA_FAMILY_ESCALATION_OVERRIDES` (attivo: `mcp_routing`, in `~/.config/zed/settings.json` → `systemone.env`) salta del tutto l'inferenza; rimuovere la voce dall'env riapre il flusso di chiamate e voti per la calibrazione.
