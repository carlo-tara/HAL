---
version: 1.0.2
---

# Cycle (L0)

## Objective

Eseguire lo **skeleton** `/cycle`: slice → red → green → refactor → ready → flush progress, sotto gate Make e permission-modes. Non inventare un secondo loop.

## Process

1. **Handoff-in** — se esiste `product/state/handoff-slice.json`, leggilo (`handoff-read slice`); non ri-chiedere acceptance/files già lockati.
2. **Memory (opt-in)** — se `hal_memory` è attivo per il progetto (server nel client o endpoint registrato in `docs/mcp-endpoints.json`): `recall` sul tema della slice e porta i primi risultati nel brief. Nessun sidecar: dichiara `N/A: memory` e prosegue (non blocca — decisione HT-072, 2026-12-30).
3. **Lean brief** — `bash scripts/harness-prompt-builder.sh render --max-tokens 200 -- …` dallo handoff (acceptance + files only).
4. Carica **a-harness** (solo la sezione § `/cycle` da `a-harness/SKILL.md`) (Template Method / Hollywood) — skeleton **deterministico**, non ri-pianificare le fasi. **Caricamento dinamico:** non caricare mai l'intero L1 `a-harness`.
5. Se Plan aperto senza accept: ripeti scelte; **non** avviare `/red`.
6. Competenze fase on-demand: carica **singolarmente** la competenza di fase attiva (`tdd-red`, `tdd-green`, `tdd-refactor`, `session-progress`, `sustainable-pace`) una fase alla volta. Rimuovi la precedente dal contesto prima di procedere.
7. **Troncamento log test:** Durante i cicli RED e GREEN, quando esegui `make test` o run di test tramite il tool `terminal`, imposta sempre `head_lines: 5` e `tail_lines: 15` per evitare context dumping, focalizzandoti solo sul riepilogo degli errori (exit code e traceback finale).
8. **Memory (opt-in)** — stesso perimetro del passo 2: un `retain` di un solo apprendimento della slice (decisione + evidenza + file), mai il dump del log.
9. Aggiorna `handoff-cycle.json` (o riusa slice) con fase corrente; `ready=0` solo con `MAKE_EXIT` osservato nel run corrente.

## Usage

```
/cycle
/cycle <contesto slice già accettato>
```

## Notes

- **Condizione STOP**: un nodo si segna skip/blocked solo dopo verifica empirica della stop condition (probe: `find_spec` per dipendenze, socket verso il servizio, `git show` per baseline) con evidenza e data nella riga del grafo — mai su presupposto.
- Canone operativo: **a-harness**.
- Memory opt-in (HT-072): `recall`/`retain` vivono qui, nel flow `/cycle`, non nel sidecar; senza `hal_memory` il passo è `N/A` dichiarato.
- Tool: `scripts/harness-prompt-builder.sh` + `handoff-slice.json` / `handoff-cycle.json`.
- Baseline: `a-agentzero/commands/cycle.md`.
