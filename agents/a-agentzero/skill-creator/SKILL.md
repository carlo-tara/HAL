---
name: skill-creator
parent: a-agentzero
version: 1.0.1
description: >-
  Reason why: una skill che non si attiva quando serve — o si attiva a vanvera —
  costa token e peggiora le risposte meglio di un'assenza. Skill-creator HAL:
  protocollo authoring (intent→draft→fresh-eyes), QA deterministica
  (`scripts/skill_qa.py`) ed eval del trigger (casi test con/senza skill, asserzioni,
  varianza). Usa per creare, rivedere o valutare una skill L0/L1/L2.
---

# skill-creator — Authoring & QA delle skill

Competenza integrata di **a-agentzero**. Distillata da `anthropics/skills/skill-creator`
(Apache 2.0, pin: [../references/anthropic-skills-source.md](../references/anthropic-skills-source.md)),
adattata al canone HAL (frontmatter HAL, L0/L1/L2, niente marketplace).

Complementare, non sovrapposta: `/version` gestisce la transazione bump↔CHANGELOG,
`l2-analyzer.py` il dedup L2 (DUP/NEED-N), `/sync` la propagazione. Qui sta il **come si
scrive** una skill e **come si verifica** che funzioni.

## 1. Intent prima del testo

Prima di scrivere, chiarire (con l'utente o dal task) —

- quale output fallisce oggi senza la skill (caso concreto, non categoria astratta);
- chi la invoca e quando (slash, delega L1→competenza, trigger descrittivo);
- cosa deve **non** fare (tabella «Non adottato/Non fare» nel corpo).

Se due skill esistenti coprono già il 60%: estendere o reference, non nuovo bundle.

## 2. Bozza conforme al canone

- Cartella == `name` kebab-case (`check-frontmatter-all.sh` la pretende identica).
- Frontmatter: `name`, `version`, `description` (con `Reason why:` per gli agenti `a-*`),
  `extends`/`parent` o `kind: competency` secondo il livello; `competencies:` solo se le
  directory esistono.
- `SKILL.md` ≤ 500 righe: oltre, aggiungere un livello di gerarchia e puntatori espliciti
  («leggi references/x.md quando …»). Reference > 300 righe: indice in testa.
- Stile: imperativo, spiega il **perché** al posto di MUST pesanti; esempi Input/Output dove
  il formato conta; niente dump del vendor (regola `l1-from-proto.md`).
- Descrizione = contratto del trigger: dominio, quando usarla, parole che l'utente direbbe.
  Una descrizione lunga o generosa di sinonimi attiva la skill anche fuori scope: precision
  prima di recall.

## 3. QA statica (ogni modifica, sempre)

```bash
python3 agents/scripts/skill_qa.py [path/SKILL.md ...]   # default: canone intero
bash agents/scripts/check-frontmatter-all.sh
```

`skill_qa.py` riporta FAIL (frontmatter, legami, reason-why, link rotti) e WARN (description
lunga/corta, corpo > 500 righe, indizi d'uso assenti). È contabilità con verdetto: exit 1 su
FAIL, non un report decorativo.

## 4. Eval del trigger e del comportamento

Protocollo completo: [references/eval-protocol.md](references/eval-protocol.md).
Sintesi operativa:

1. 2–3 prompt realistici (uno fuori scope come negativo) → `evals/evals.json` della skill.
2. Eseguire **nella stessa ondata** il run con-skill e il baseline (senza skill o snapshot
   vecchio), fuori contesto via `spawn_agent`/`test_run`; mai leggere lo script del vendor
   prima di aver provato `--help`.
3. Asserzioni verificabili (file prodotto, colonna, uscita) + giudizio qualitativo separato;
   media ± deviazione su ≥2 ripetizioni per run.
4. La skill cambia solo se l'eval mostra un delta; la description si ottimizza contro i
   negativi, non aggiungendo sinonimi a raffica.

## 5. Integrazione

Dopo l'approvazione: bump + CHANGELOG (`/version`), `bash agents/scripts/link-workspace-skills.sh`,
eventuale `publish-global-commands.sh` per i comandi L0, `hal-contract.py` per i consumer.
Se la skill nasce da un corpus esterno: pin in `references/{nome}-source.md` (mapping e
«Non adottato» obbligatori). Per interrogare il catalogo di un corpus (index.json,
shortlist ≤3, fetch verificato, vuoto onesto): [references/catalog-routing.md](references/catalog-routing.md).

## Non fare

- Eseguire script del bundle appena caricata la skill (regola progetto).
- Copiare `SKILL.md` upstream verbatim (valgono sempre le licenze NC/assenti, Apache incluso:
  il canone è distillazione).
- Creare una skill per ogni domanda: sotto le ~30 righe di istruzioni è una competenza o una
  sezione del L1, non un bundle.
