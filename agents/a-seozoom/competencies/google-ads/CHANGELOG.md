# Changelog — google-ads (competenza)

## [Unreleased]

## [1.2.0] - 2026-12-13

### Added

- `references/upstream-ads-ga4-patterns.md`: diagnostica Ads via GAQL (pre-flight tooling con fallback dichiarativo, ENABLED non-manager, IS budget-lost vs rank-lost, calo conversioni, gotchas micros/IS decimale-o-stringa/change_event ≤30d+LIMIT), preflight GA4 (abilitazione API, metadata/schema-first, checkCompatibility come analogo di validate_sql, least privilege), auth ADC (scope union, impersonation > chiavi, PERMISSION_DENIED con token valido = errore organizzativo, developer token dismissione 2026-09-09). Distillato da `google/skills` (Apache 2.0); pin: `a-agentzero/references/google-skills-source.md`.

### Fixed

- Frontmatter `version` allineato al CHANGELOG (era 1.1.0 con changelog a 1.1.2).

## [1.1.2] - 2026-09-12

### Changed
- Sezione **Non-goals** greppabile (no `a-ads` L1; voce→copywriter; organico→seo) [sync:safe]

## [1.1.1] - 2026-09-07

### Changed
- `campaign-design.md`: RSA ruoli Pain/Promise/Proof; LP checklist message-match proof [sync:safe]

## [1.1.0] - 2026-09-07

### Added
- `references/ops-analysis.md`: 6 procedure ricorrenti (CPA diagnostic, wasted spend, budget scenarios, asset fatigue, narrative, anomaly) + Google-only leverage; principi metodo≠dati / un job per run [sync:review]
- Ispirazione pubblica Ryze “6 most-used” ads skills — distillata, non vendorizzata

### Changed
- SKILL: quando applicare + deliverable analisi; ordine step 8 ops post-launch; description routing ampliata
- `tracking-budget.md`: ciclo post go-live allineato a ops-analysis

## [1.0.0] - 2026-09-05

### Added
- Competenza L1 distillata da itallstartedwithaidea/agent-skills `skills/google-ads/` (MIT) [sync:review]
- Reference: `campaign-design.md`, `pmax-shopping.md`, `tracking-budget.md`
- Pin: `references/google-ads-agent-skills-source.md` + script/comando update
