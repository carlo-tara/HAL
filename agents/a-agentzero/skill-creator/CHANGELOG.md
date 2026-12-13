# Changelog — skill-creator

## [1.0.1] - 2026-12-13

### Added

- `references/catalog-routing.md`: catalogo esterno come filtro mai contesto — fetch byte-exact con verifica del parse prima dell'uso (rc=0 ≠ successo), shortlist ≤3 con full-fetch solo dei match, integrità dei nomi, vuoto onesto. Distillato da `google/skills` `finding-google-skills` (Apache 2.0); meccanica `npx skills add` non adottata. Pin: `a-agentzero/references/google-skills-source.md`.

## [1.0.0] - 2026-12-10

### Added

- Prima versione: protocollo authoring (intent→bozza→QA statica→eval→integrazione) e regole di scrittura canone (500 righe, references on-demand, description come contratto del trigger). Distillato da `anthropics/skills/skill-creator` (Apache 2.0); non adottati eval-viewer/nohup e packaging ZIP. Collegato a `scripts/skill_qa.py` (QA deterministica) e `references/eval-protocol.md`. Pin: `a-agentzero/references/anthropic-skills-source.md`.
