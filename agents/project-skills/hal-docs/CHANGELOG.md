# Changelog — hal-docs

Skill generata da `scripts/generate_docs_skill.py` (non editare SKILL.md a mano;
questo changelog è l'unico file manuale della directory).

## [1.0.5] - 2026-12-14

### Changed

- Rigenerata dopo HT-085: il facade hal_system1 è multi-backend e
  espone 19 tool (8 `laya_*` + 7 `sthiti_*` + 4 `vega_*` via `VEGA_MCP_URL`);
  hal_vegaml resta backend con `proxy_deny` (l'ingresso è il facade).

## [1.0.4] - 2026-12-14

### Changed

- Rigenerata dopo HT-084: hal_system1 espone 15 tool (8 `laya_*` + 7 `sthiti_*`
  aggregati dal bridge); hal_sthiti e hal_vegaml marcati con `proxy_deny` nel
  registro (regola del facade unico resa tecnica: `mcp_call` rifiuta i backend).

## [1.0.3] - 2026-12-14

### Changed

- Rigenerata dopo la regola del facade unico (AGENTS.md 2026-12-14): hal_system1 è l'unico
  ingresso della famiglia System 1 per i consumer; hal_vegaml e hal_sthiti marcati backend
  nei `notes` del registry (vega via campo `vega` dei verdetti `laya_*`, VEGA_LADDER=1;
  `sthiti_*` da aggregare nel facade - HT-084).

## [1.0.2] - 2026-12-14

### Changed

- Rigenerata dopo `c6f2fe3`: hal_system1 porta il bridge MCP di control plane su
  `:9090` (`port_local`/`http_url`/`ports.bridge_mcp` nel registry; 8092 resta la
  porta di sviluppo di hal_laya e quella cpu di laya-cpu). Allineati anche
  `docs/mcp-http.md` (§6, tabella secrets) e il commento proxy in
  `deploy/mcp-http.compose.yml`.

## [1.0.1] - 2026-12-11

### Changed

- Description con indizio d'uso nel generatore (`Usa per: scoprire endpoint/tool
  HAL, chiamare via registry con purpose`) → gate `skill_qa` WARN risolto alla
  fonte: rigenerazione ora produce SKILL.md conforme senza eccezioni nel checker.

## [1.0.0] - 2026-12-10

### Added

- Prima generazione della skill-docs del registro MCP (9 servizi, 36 voci).
