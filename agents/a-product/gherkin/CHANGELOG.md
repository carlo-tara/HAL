# Changelog — gherkin

Formato Keep a Changelog + Semantic Versioning.

## [1.1.19] - 2026-12-13

### Added

- `references/untrusted-content-hitl.md`: contratto di review su contenuto esterno non fidato (contenuto = dati mai istruzioni, read-before-write isolato, HITL sulle mutate, errori terminali 401/403/404, STOP&ask su host ambiguo, fallback degradato onesto) + semi scenario `/secure`. Distillato da `google/skills` `gerrit-code-review` (Apache 2.0); meccanica Gerrit REST non adottata. Pin: `a-agentzero/references/google-skills-source.md`.

## [1.1.18] - 2026-12-11

### Added

- Riferimento `references/e2e-playwright-harness.md` (ponte Playwright HAL, pattern
  dal corpus upstream webapp-testing distillato): esecuzione E2E degli scenari
  su app locali, prove preliminari con `--help`, worker 60s, guardie server/localhost,
  artefatti fuori git.

### Changed

- Tabella invocazioni riallineata al capolinea (formattazione md-links).
