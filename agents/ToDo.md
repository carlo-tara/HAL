# Mappa residui — HAL

Backlog rinfrescabile (≠ Progress append-only). Igiene: `/todo`.

## P0

_(nessuna)_

## P1

_(nessuna)_

## P2

- [ ] Verificare che tool e lettura diretta diano gli stessi risultati per gli oracoli: la scheda letta via MCP `impersonate` deve coincidere con la lettura diretta di `app/oracles.py`. `#product` · P2
  - Perché utile: lo step 7 di `/impersonate` promette «stesse schede, stesse chiavi», ma nessun test controlla che i due modi di leggere i dati diano lo stesso risultato; se uno dei due cambia, la differenza non si vede finché qualcosa non si rompe (trovato durante `/impersonate kentbeck` 2026-11-08).
  - Acceptance: test in `/var/www/hal_mcp_tools` che legge ogni oracolo sia tramite tool sia tramite lettura diretta e controlla che il risultato sia identico (stesso confronto di JSON canonico), seguendo l'esempio dei test sul limite `_CARD_FIELDS` (≤ 4000 caratteri).

## Già fatto

### Added

- Gate telemetria consegnato (2026-12-09, sessione Zed hal_gateway): `token_budget.py report --gate` — exit 1 su output > `TOKEN_BUDGET_OUTPUT_TARGET` (default 500), violazioni > 0 o rapporto S1:S2 < `TOKEN_BUDGET_S1_S2_RATIO_MIN` **solo dove dichiarato**; senza flag la report resta contabilità (chiamanti storici intatti), verdetto teletramesso nel campo `gate` dell'evento `report`. 6 nuovi test `TokenBudgetReportGateTest` (exit code reali, suite file 17 OK). Skill a budget che lo richiama come chiusura: `laya` 2.3.0 §Middleware (ratio 3:1). `references/token-budget.md` 1.1.0→1.2.0, a-agentzero 1.18.0. Trovato annesso: la recidiva del pitfall `timeout_ms`-stringa (SL-1128-14) si è presentata durante il lavoro, confermando la regola. · #infra

_(resto flushato in `./CHANGELOG.md` Unreleased)_
