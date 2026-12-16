---
name: learn
parent: a-agentzero
version: 1.11.11
description: >-
  Slash /learn con quadrupla modalità: /learn ? illustra gli apprendimenti dalla
  conversazione o sessione corrente; /learn > preflight genera la checklist
  pre-sessione dal registro apprendimenti del consumer (schema SL-MMDD-NN, zero
  scritture); /learn ! consolida nelle skill attive del
  progetto (L2, brand, rules), e — se necessario — apre Attività in ./ToDo.md e/o
  apprendimenti in docs locali; scrive changelog Progetto|HAL e bump
  patch (/version patch) sulle skill toccate; rigenera le osservazioni
  consolidate (prove, fonti, refine-not-overwrite, 0-LLM). /learn! redigi <file> per
  <target> = redazione comunicativa di un documento (non apprendimento): nome
  e costi del fornitore interni mai nel testo, terzi anonimizzati, fedeltà al
  canone del documento, sweep CJK/mojibake a chiusura.
disable-model-invocation: true
---

# /learn — apprendimento da sessione (L0)

Skill utility di **a-agentzero**. Cattura ciò che emerge dalla chat corrente e lo persiste nei file di configurazione progetto o HAL.

**Reference:**

- [consolidation-targets.md](references/consolidation-targets.md)
- [learn-guidelines.md](references/learn-guidelines.md) (per regole cosa apprendere, ambiti e formato scrittura)
- [tool-pitfalls.md](references/tool-pitfalls.md) (pitfall tool Zed validati in ≥2 sessioni)

---

## Invocazione

| Comando                              | Modalità                                                                                      |
| ------------------------------------ | --------------------------------------------------------------------------------------------- |
| `/learn ?`                           | **Riflessione** — report apprendimenti (nessuna scrittura file)                               |
| `/learn >`                           | **Preflight** — checklist pre-sessione dal registro (nessuna scrittura file)                  |
| `/learn !`                           | **Consolidamento** — scrive target + changelog + `/version patch` skill                       |
| `/learn! redigi <file> per <target>` | **Redazione** — riscrive il documento per il destinatario; non insegna nulla, non tocca skill |

---

## Redazione (`/learn! redigi`)

Riscrittura comunicativa di un documento esistente per un destinatario dichiarato (pubblico, Cliente, Prospect). Regole non negoziabili, valide anche in `/cycle`: (1) **mai** il nome del fornitore/servizio dati interno né i suoi costi nel testo rivolto all'esterno — esiste solo la funzione; (2) terzi nominati solo con autorità scritta, altrimenti anonimi per ruolo; (3) fedeltà al canone del documento (struttura, tag HTML, classi M3, i18n) — la redazione tocca la prosa, non l'architettura; (4) numeri e claim ancorati ai file citati nel documento stesso. Uscita obbligatoria: sweep `grep -nP '[\x{4e00}-\x{9fff}]|Ã|Â'` sul file redatto (la classe #21/#28/#29 di tool-pitfalls nasce proprio da redazioni frettolose). La redazione NON è apprendimento: niente changelog skill, salvo che emerga una regola permanente (allora `/learn !` separato).

## Preflight (`>`)

Trasforma il registro `SL-MMDD-NN` del consumer da log a posteriori a filtro
pre-sessione: lettura deterministica, zero rete, zero scritture. `/cycle` può
invocarla a inizio sessione quando il registro esiste.

```
Task Progress:
- [ ] 1. Risolvi il registro: `--registry` > env `HAL_SESSION_LEARNINGS` > `product/session-learnings.md` (cwd del consumer).
- [ ] 2. `python3 agents/a-agentzero/scripts/learn_preflight.py [--max N]` — sezioni: Loop aperti (`stato:aperta`), Recidive tool/ambiente (`stato:canone` + tag `harness`/`sync:safe`), Canone per track (data più recente prima), Archivi (contatori superati/volatile, ponte alle § del registro).
- [ ] 3. Registro mancante o senza voci SL → exit 2: dichiarare l'assenza, mai green silenzioso.
```

La checklist generata è un **superset** meccanico di quella curata a mano: il
demo su InnerCircle (2026-12-09, owner decision che promuove la modalità) ha
riprodotto 17/18 delle voci citate in `product/session-preflight.md` — l'unica
assente è una citazione curatoriale di voce `stato:superato`, esclusa
correttamente dal generatore. Test: `tests/test_learn_preflight.py` (14).

---

## Osservazioni (consolidamento 0-LLM)

Il registro (`session-learnings.md`) è append-only: senza consolidamento, la
stessa credenza ricomparirebbe come voce nuova a ogni sessione. Dopo ogni
`/learn !` rigenerare le **osservazioni** — credenze deduplicate con prove,
fonti e storia, _raffinate non sovrascritte_ (modello Observations di
Hindsight, MIT):

```
python3 agents/a-agentzero/scripts/learn_consolidate.py \
    --log agents/session-learnings.md \
    --out agents/observations.jsonl --render agents/OBSERVATIONS.md
```

- Deterministico e puro (stdlib): stesso registro → stesse osservazioni; Jaccard
  sui token foldati ≥ 0.55 (per area) → stessa osservazione, `proof_count += 1`;
  credenza diversa → la precedente migra in `history`, `revisions += 1`.
- Priorità: vince la più alta (P1 < P2); tag: unione.
- `/learn ?` consulta **prima** `agents/OBSERVATIONS.md` (o il render del
  consumer): un apprendimento che rafforza un'osservazione esiste già → si
  riporta come «già in osservazione OBS-NNN», non come voce nuova.
- Il consumer passa il proprio registro via `--log` (default: registro canonico).

---

## Workflow `?` (Riflessione)

```
Task Progress:
- [ ] 1. Ricostruisci sessione: messaggi, decisioni, file toccati.
- [ ] 2. Usa `python3 router.py routing "<testo>" --routes skill ToDo docs escludi` per classificare ogni voce (System 1).
- [ ] 3. Verifica duplicati nei file in contesto.
- [ ] 4. Emetti report.
```

### Formato Output `?`

```markdown
# /learn ? — Apprendimenti

## Sintesi

[1-2 frasi]

## Apprendimenti

### 1. [Titolo breve]

- **Cosa:** [enunciato]
- **Evidenza:** [da chat]
- **Stato:** nuovo | già in skill/docs/ToDo
- **Ambito:** Progetto | HAL
- **Destinazione:** skill | ToDo | docs | escludi
- **Target proposto:** `path/file.md` (o `./ToDo.md` · P1 · #tag)

## Prossimo passo

Esegui `/learn !` per consolidare.
```

---

## Workflow `!` (Consolidamento)

```
Task Progress:
- [ ] 1. Estrai apprendimenti (se non fatto prima in sessione).
- [ ] 2. Applica diff minimo sui target (vedi `consolidation-targets.md`).
- [ ] 3. Se serve ToDo: `- [ ] Titolo #tag · P1` (non sovrascrivere `todo` tool).
- [ ] 4. Changelog apprendimenti in `product/session-learnings.md` (obbligatorio).
- [ ] 5. Rigenera osservazioni: `learn_consolidate.py` (§Osservazioni; idempotente, zero LLM).
- [ ] 6. Bump patch version e agg. `CHANGELOG.md` delle `SKILL.md` toccate.
- [ ] 7. Emetti report finale.
```

### Formato Output `!`

```markdown
# /learn ! — Consolidamento completato

## Scritto

| Apprendimento | Ambito          | Destinazione          | File   |
| ------------- | --------------- | --------------------- | ------ |
| ...           | Progetto \| HAL | skill \| ToDo \| docs | `path` |

## Changelog

Appended: `product/session-learnings.md`

## Versioni

- `skill-name` 1.0.0 → 1.0.1
```
