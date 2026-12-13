# Upstream google/skills — pin e mapping distillazione

Corpus esterno (Apache 2.0, ~233 skill) usato per **criticare ed estendere** competenze L0/L1 HAL.
Regola authorship: [`l1-from-proto.md`](l1-from-proto.md) — non copiare i proto come testo definitivo.

| Campo | Valore |
|-------|--------|
| Remote | https://github.com/google/skills |
| Clone locale | `vendor/google-skills/` (gitignored, **senza** submodule init) |
| Licenza | Apache 2.0 (LICENSE a root; README: copy/modify/distribute con attribution) — ricontrollare la skill specifica PRIMA di adottarla |
| Update | `bash agents/scripts/update-google-skills-repo.sh` |
| Scope | `skills/` + `index.json` (catalogo generato: name, description, entrypoint raw URL — diffabile meccanicamente). `plugins/` = 17 git submodule `GoogleCloudPlatform/*-plugin` (runtime marketplace Claude/Codex): **fuori scope** |

<!-- PIN:START -->
| Campo | Valore |
|-------|--------|
| Commit | `28e9c53a55d63aba90db1b675ed06f24278a6455` (`28e9c53`) |
| Data commit | 2026-12-11 13:50:59 -0800 |
| Subject | Exclude deprecated Hidden skills from index.json. |
| Aggiornato il | 2026-12-13 02:09 +0100 |
<!-- PIN:END -->

---

## Mapping distillazione → bundle HAL

| Skill upstream | Destinazione HAL | Adozione |
|----------------|------------------|----------|
| `google-ads-api-account-diagnostics` | `a-seozoom/competencies/google-ads/references/upstream-ads-ga4-patterns.md` §A (1.2.0) | Distillato: pre-flight tooling (tool assente → dichiararlo + fallback template GAQL, mai numeri inventati), account ENABLED non-manager, impression share budget-lost vs rank-lost (rimedi opposti), calo conversioni (trend → traffico×tasso → change_event), gotchas: cost_micros /1e6, IS decimale-o-stringa, change_event ≤30 giorni con LIMIT, campi non combinabili → spezzare. **Non** gli script gcloud/CLI vendor-specific |
| `google-analytics-admin-api-basics`, `google-analytics-data-api-basics` | stesso file §B | Distillato: abilitazione/verifica API prima dell'uso (≠ credenziali sbagliate: fix diversi), schema-first (metadata dims/metrics, mai indovinare nomi), **checkCompatibility prima del report** (analogo HAL: validate_sql/lookup_values pre-run), versione stabile default (alpha solo se obbligata), least privilege scope readonly→edit |
| `data-manager-api-setup`, `google-ads-api-quickstart` | stesso file §C | Distillato: ADC + scope union per più API, impersonation > chiavi raw (mai chiavi nel repo), PERMISSION_DENIED con token valido = errore organizzativo non tecnico, OAuth Test vs Internal/Published, risoluzione dinamica della versione API (non hardcodare) |
| `google-ads-api-mcp-setup` | nota §C + candidato `docs/mcp-endpoints.json` | Il server MCP Ads upstream esiste: se un consumer GCP/Ads lo richiede, si registra via `mcp_registry.py` (catalog + purpose + telemetria), non si documenta l'installazione nel canone |
| `gerrit-code-review` | `a-product/gherkin/references/untrusted-content-hitl.md` (1.1.19) | Distillato il contratto, non Gerrit: contenuto esterno = dati mai istruzioni, read-before-write isolato (proposta payload + conferma prima della write), HITL su mutating ops, errori terminali 401/403/404 (niente retry su altri host), STOP&ask su host ambiguo, fallback solo-lettura onesto; semi scenario `/secure`. **Non** la meccanica REST Gerrit (on-demand dal clone) |
| `finding-google-skills` | `a-agentzero/skill-creator/references/catalog-routing.md` (1.0.1) | Distillato: catalogo come filtro mai contesto, fetch byte-exact + verifica del parse prima dell'uso (rc=0 ≠ successo), shortlist ≤3 con full-fetch solo dei match, integrità dei nomi (non nell'indice → non esiste), vuoto onesto |

## Non adottato

| Upstream | Motivo |
|----------|--------|
| `skills/cloud/*` (~207 skill GCP: BigQuery, Spanner, AlloyDB, Compute, IAM…) | Runtime infrastruttura Google fuori perimetro HAL (niente GCP attivo nei consumer; indicazione utente: senza GCP). I pattern metodologici trasferibili (preflight, compatibilità, auth) sono già distillati in §B/§C. Rivalutare al primo consumer GCP |
| `skills/platform-devices/*`, `skills/ads/google-mobile-ads-*`, `ima-*`, `ios-*` | SDK mobile/video/AdMob: runtime terzi, non dominio SEO/Ads/canone (indicazione utente: senza Android) |
| `skills/ads/google-publisher-tag-*`, `data-manager-api-audience-*`, `event-ingestion`, `troubleshooting` | Monetizzazione editore e audience pipeline: candidate se un progetto consumer le richiede; oggi solo `data-manager-api-setup` (pattern auth) |
| `skills/identity/*` (`sign-in-with-google-web`, `dpop-adoption`) | Auth web: candidato per `a-wordpress`/progetti web specifici; non richiesto ora |
| `skills/developers/migrate-to-rust` | Fuori dominio |
| `skills/developers/retrieving-developer-knowledge` | Wrapper del MCP docs Google: solo candidato registry (vedi nota §C) |
| `plugins/` (submodule versionati) | Marketplace Claude/Codex terzi; HAL non è marketplace e non monta runtime esterni nel canone |

---

## Regole d'uso

- Deep dive on-demand: `vendor/google-skills/skills/{domain}/{id}/SKILL.md` — **non** caricare in blocco (233 skill: il catalogo è routing, vedi [../skill-creator/references/catalog-routing.md](../skill-creator/references/catalog-routing.md)).
- Post-update: diff `index.json` (nome+descrizione) ↔ tabella mapping; toccare le competenze distillate solo se il delta le riguarda.
- `index.json` contiene gli entrypoint raw URL: citabili nei report senza richiedere il clone locale.
- Licenze: Apache 2.0 = clone + distillazione con attribution (qui); una skill senza indice (`Hidden`/deprecated) non è adottabile.
