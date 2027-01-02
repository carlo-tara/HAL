# Changelog — AgentFactory

Tutte le modifiche rilevanti a livello **repo** (Mappa residui / wave chiuse).  
Formato [Keep a Changelog](https://keepachangelog.com/it/1.1.0/).  
I CHANGELOG degli agenti (`a-*/CHANGELOG.md`) restano ownership di `/version`.

## [Unreleased]

### Added

- Promozioni L2→L0/L1 dalle osservazioni consolidate locali (`agents/observations.jsonl`, scope `Progetto`, 1 prova ciascuna, su conferma esplicita dell'utente 2027-01-02): **OBS-020** e **OBS-042** in `tool-pitfalls.md` (gate rosso su telemetria condivisa ≠ regressione + no backfill non byte-identical di log generati; `edit_file` successo-su-path-inesistente) → `learn` 1.11.19; **OBS-018** (specchi derivati → gate di drift) e **OBS-041** (integrità dell'oracolo: il braccio sandboxato non può certificarsi verde) come policy L1 → `a-harness` 1.13.2 (fuse nel merge con la §Container del brief carlogandolfo_it `0e1c096`: policy amplify + §Container estesa con riferimenti evidenza) + re-pin `harness-hal` 1.1.18 (extends 1.13.2); **OBS-043** (onestà della misura: match grezzo, astensione = silenzio, no retrain sui gold) come regola 8 di §Fit + Calibrate → `laya` 2.5.5. I fatti vendor Pi di OBS-041 restano nel registro locale fino alla 2ª occorrenza; le note di destinazione/scope (OBS-019/028/029/030/033/035/036/037/038/044/046/047/048) e i fatti consumer (OBS-022/023) non promote (meta-specifiche, anti-grasso).

- `learn` 1.10.0→1.11.0 (P1.3, modello Observations di Hindsight, MIT): §Osservazioni nel canone — consolidamento deterministico 0-LLM del registro `/learn !` in credenze con prove/fonti/history (refine-not-overwrite) via `scripts/learn_consolidate.py`; artefatti `observations.jsonl` + `OBSERVATIONS.md`; workflow `!` +passo, `/learn ?` consulta le osservazioni. 8 test nel canone.

- Adozione corpus `anthropics/skills` (Apache 2.0, clone `vendor/anthropic-skills/`, pin `a-agentzero/references/anthropic-skills-source.md`): distillazioni cross-L1 — `sheets` (a-seozoom 1.11.0), `pdf-ops` + `scripts/pdf_ops.py` (a-knowledge 1.3.0), `skill-creator` + `scripts/skill_qa.py` (a-agentzero 1.19.0), policy tool-MCP (a-harness 1.11.11), `deck-authoring`/`docx-authoring` (a-product 2.3.0), reference E2E playwright (gherkin 1.1.18), estetica intenzionale (uiux 1.2.2), interop tabellati (a-b2b 2.3.15), discernment nudge e co-autoria `/document` (L0). Skip motivati nel pin (claude-api, brand-guidelines, academy-guide, web-artifacts-builder, slack-gif-creator).

### Changed

- Appreso da sessione: Estrazione di istruzioni prolisse nel sub-folder `references/` e caricamento _on-demand_ per ottimizzazione token. [sync:safe]
- Appreso da sessione: Pre-filtraggio a zero token con Laya (System 1) per `routing`, `choice` e `score` imposto rigidamente. [sync:safe]
- Appreso da sessione: Contratti di Output stringenti per tutte le skill, per troncare chiacchiere o riepiloghi "Reason why". [sync:safe]
- Appreso da sessione: Diff-tiering e file troncati nei tools (`commit`, `review`, `improve`, test in `cycle`). [sync:safe]
- Appreso da sessione: Logica deterministica scaricata su script bash/python CLI per `todo`, `version`, `sync`. [sync:safe]

### Added

- Nuovo agente L1 `a-knowledge` (Knowledge / Context Engineering): pipeline `check → extract → distill → query` per trasformare testi tecnici (PDF/EPUB/DOCX/HTML/MD) in skill a disclosure progressiva; estrazione locale CPU-first (0 GPU, 0 token), distillazione una-tantum su modello free, routing System 1 al capitolo minimo. Integra `book-to-skill` (MIT) con selezione estrattore cost-aware, cache workdir e cache L1 HAL.
- Promozione pattern sibling `role: data` + `role: editorial` in `a-seozoom` § Estensioni L2 — `a-seozoom` 1.8.11 (`35ebe87`)
- Valutazione Substack in `a-seozoom` → **resta L2 NEED-N** (solo GiocoStrategico; nessun 2° sito) — `/graph -y` n4
- `/sync <` su cwd AgentFactory: inventario L2 in-repo + consumer noti `/var/www` (`sync` 1.1.2)
- HFDP Fase 1–4 su a-harness: Template Method/Hollywood su `/cycle`; Adapter↔ACL / Facade↔Make; stati Plan|Act|Stuck|Ready; `references/gof-meta-patterns.md` (`a-harness` 1.5.7–1.5.10)
- `/graph -y` multi-cycle fino a fine backlog (`graph` 1.2.0)
- `/todo` flush «Già fatto» → questo file (`todo` 1.1.0)

### Changed

- DUP L2 consumer tagliati (`/graph -y` n1–n3): rimossa `liberating-tone-of-voice` da GiocoStrategico; split `seozoom-piratesstraps` + editorial thin; stub `seo-geo-specialist` liberating.it
- Playbook DUP: nota repo target senza git/Make (gate N/A, check greppabili); L2 `harness-agentfactory` 1.1.20 ambito `ready-proof`
- Facade `a-b2b` 2.1.2: Outcome/Success signal (anti–Build Trap) allineata a a-product
- Docs operativo/discovery/README: Build Trap / Product Kata
- L2 extension-template: org/reward → L2 only; `a-po` triage handoff feature-only
- Verifica pin L2 `b2b-*`: 2× `extends: a-b2b`; 0× `a-product` accidentale

### Already shipped (riferimento)

- Fold Profilo B2B + facade a-b2b + `/learn` ToDo/docs (`e24c41b`)
- Escaping the Build Trap → a-product 1.2.0 (`7a74469`)
- `/sync !` deploy post Build Trap/Kata

### Changed

- Calibrazione gate `skill_qa.py` (WARN 53→0): `USAGE_RE` allargato alle varianti reali
  («Usa proattivamente per», «Usa quando», «Use for»), esclusione motivata per
  competency (instradate dal padre), root `a-agentzero` (ereditato) e comandi slash
  `learn`/`sync` (trigger = nome comando); guard `is_dir` per path-argomento.
- Description allineate al canone: `a-harness` +indizio d'uso (in 1.12.0),
  `harness-hal` 1.1.8→1.1.9 (Reason why + uso), `gdrive-sync-safe` 1.0.1→1.0.2
  (Reason why + uso), `hal-docs` 1.0.0→1.0.1 via generatore (+uso, rigenerato senza
  drift). toth-index 36 voci e fence AGENTS.md rigenerati.
