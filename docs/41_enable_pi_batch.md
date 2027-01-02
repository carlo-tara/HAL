# 41 — Abilitare Pi come esecutore di task con oracolo (piano)

Stato: **approvato dal owner** (2027-01-02: «abilita pi per i task con
oracolo»). Esecutore: pilota in `benchmark/pi/`, risultati in
`benchmark/pi/RISULTATI.md`. Questo doc è la policy d'uso, non il metodo di
misura (che è in `ZED_BASELINE.md`).

## Regola d'ingaggio (una riga)

**Un task va a Pi se e solo se ha un oracolo a exit code**; tutto il resto
resta a Zed. Pi non è un runtime alternativo degli agenti HAL: è un esecutore
esteriore, confinato in container con worktree propria e risultati consegnati
come artefatti che il canone (Zed/System 2) valuta.

## Cosa va a Pi

- Refactor meccanici con test verde/rosso già definiti.
- Generazione docs/FAQ/meta con oracolo grep-abile.
- Estrazioni dati da file (JSON/CSV) confrontabili con source di verità.
- Aggiunte di moduli con test scritto prima (TDD: il test è l'oracolo).
- Job ripetitivi notturni (sconto notte 40% sul Token Plan — tariffa console
  2027-01-02; i docs del 2026-12-13 dicevano 60%: usare 40%).

## Cosa NON va a Pi

- Task aperti, design, decisioni: nessun oracolo → Zed.
- Task multi-turno che dipendono da memoria di sessione (Pi non condivide la
  memoria Zed — frammentazione nota nell'analisi §6).
- Task che richiedono l'editor umano in loop (review visuale, debug interattivo).
- Tutto ciò che tocca `agents/` del canone: mai da Pi.

## Formato di un job

Stesso schema di `benchmark/pi/tasks.jsonl` in una coda separata
(es. `benchmark/pi/queue/2027-01.jsonl`): `{task_id, tier, seed, verify_cmd}`.
Il `seed` deve essere self-contained (la worktree è l'unico orizzonte) e il
`verify_cmd` eseguito **fuori** dal sandbox — un braccio non può rendersi
verde l'oracolo (proprietà testata: braccio-echo → rosso onesto).

## Esecuzione

```sh
python3 benchmark/runner/pi_run.py doctor
python3 benchmark/runner/pi_run.py run --queue benchmark/pi/queue/<mese>.jsonl \
  --arms pi --container --out benchmark/history/pi-jobs.jsonl
python3 benchmark/runner/pi_report.py --runs benchmark/history/pi-jobs.jsonl
```

Lane del modello: di listino (`orcarouter/...`, misurabile) o Token Plan
(`qwen-tp/...`, 31× meno cara — scelta da confermare al primo batch, vedi
RISULTATI §Consiglio).

## Budget e guardie

- Capienza nota: piano Standard 80.000 crediti + pack (20.000, quasi esaurito
  al 2027-01-02). Il pilota intero (4 bracci × 12 task) ≈ 92 crediti ≈ $0,02:
  un batch mensile da 50 job Pi costa ~100-150 crediti — **< 0,2% del piano**.
- Guardie già cablate nel runner: container `--network host` con soli loopback
  raggiungibili, `--offline`/`--exclude-tools web_*`, worktree staccata (mai il
  checkout principale), backend System 1 vietati tracciati (0 violazioni nel
  pilota), cleanup di `runs/<id>` a fine run.
- Regola d'oro dai falsi rossi T04: se bracci indipendenti falliscono lo
  stesso task, prima si ispeziona l'oracolo, poi i modelli.

## Fase 1 (settimana corrente)

1. Coda `benchmark/pi/queue/` con 5-10 job reali a oracolo (refactor/doc/test)
   estratti dal lavoro Zed corrente.
2. Run diurno su lane listino + un run notturno di confronto (sconto 40%).
3. Revisione deliverable a campione (2 su 10) — la parità 12/12 del pilota non
   esime dal campionamento.
4. `pi_report.py --runs .../pi-jobs.jsonl` in coda ogni run; verdetto nel
   registro con `/learn !`.

### Stato (2027-01-02)

1. ✅ Coda `benchmark/pi/queue/2027-01.jsonl`: 3 job reali estratti dalla
   telemetria hal_system2 (canary quota 12-dic, gate raster 31-dic, triage
   TDD dei 42 `test_run`) — prima run di produzione 3/3 first-pass green
   (`--container`, arms default `pi`).
2. 🟡 Run diurno listino fatto (pilota 12 task); run notturno con sconto 40%
   ancora da schedulare.
3. 🟡 `zed_direct` aggiunto come 5° braccio (POST /v1/chat/completions +
   Bearer + gate tool per la lane Token Plan): 5/12 → il valore è il loop,
   non il modello (specchio in `benchmark/pi/RISULTATI.md`).
4. ✅ Buco telemetria chiuso sul service: hal_system2 `b51d545` scrive
   `/data/events/chat-requests.jsonl` (purpose/caller/trace da header) —
   attivo solo dopo rebuild dell'immagine (ToDo HT-105).

## Fase 2 (dopo ~2 settimane)

- Decisione lane definitiva (listino vs qwen-tp) sui dati reali dei job.
- Valutare il braccio ACP (`pi_acp_run.py`) per sessioni Zed interattive con
  Pi — solo se lo schema di consegna (deliverable nella worktree, no path-escape)
  tiene sui job reali; nel pilota ha perso 3 task per sola disciplina di
  scrittura.
- Se i job crescono: soglia di guardia — se la prima passate in produzione
  scende sotto 90% o i crediti mensili superano 1.000, il piano torna in
  revisione.

## Rollback

Cancellare `benchmark/` e le chiavi in `~/.pi`: il canone non è mai stato
toccato, nessun agente/skill/comando dipende da Pi, la decisione non lascia
debiti.
