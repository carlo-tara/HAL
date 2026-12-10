# Mappa residui — HAL

Backlog rinfrescabile (≠ Progress append-only). Igiene: `/todo`.

## P0

_(nessuna)_

## P1

_(nessuna)_

## P2

- [ ] Test di parità tool↔fallback per gli oracoli: scheda via MCP `impersonate` == lettura diretta di `app/oracles.py`. `#product` · P2
  - Perché utile: lo step 7 di `/impersonate` dichiara «stesse schede, stesse chiavi», ma la parità dei due percorsi d'accesso è documentata e non asserita da test; un drift tool/file resta invisibile finché non si rompe (finding `/impersonate kentbeck` 2026-11-08).
  - Acceptance: test in `/var/www/hal_mcp_tools` che serializza ogni oracolo via tool e via fallback e asserisce uguaglianza (o JSON canonico), sull'esempio dei test sul cap `_CARD_FIELDS` (≤ 4000 char).

## Già fatto

### Added

- Gate telemetria consegnato (2026-12-09, sessione Zed hal_gateway): `token_budget.py report --gate` — exit 1 su output > `TOKEN_BUDGET_OUTPUT_TARGET` (default 500), violazioni > 0 o rapporto S1:S2 < `TOKEN_BUDGET_S1_S2_RATIO_MIN` **solo dove dichiarato**; senza flag la report resta contabilità (chiamanti storici intatti), verdetto teletramesso nel campo `gate` dell'evento `report`. 6 nuovi test `TokenBudgetReportGateTest` (exit code reali, suite file 17 OK). Skill a budget che lo richiama come chiusura: `laya` 2.3.0 §Middleware (ratio 3:1). `references/token-budget.md` 1.1.0→1.2.0, a-agentzero 1.18.0. Trovato annesso: la recidiva del pitfall `timeout_ms`-stringa (SL-1128-14) si è presentata durante il lavoro, confermando la regola. · #infra

_(resto flushato in `./CHANGELOG.md` Unreleased)_
