---
version: 1.3.0
---

# Pulizia della lista ToDo.md (L0)

## Obiettivo

- **`/todo`** — riordinare **`./ToDo.md`**, la lista delle cose da fare che sta nella cartella
  principale del repo: elenco delle voci, pulizia, chiarezza, priorità ed etichette.

Il comando ha cinque modalità. `/todo` liscio fa tutto il riordino; gli altri sottocomandi
fanno da soli una sola parte del lavoro:

- **`/todo flush`** — spostare in `./CHANGELOG.md` **solo** le attività completate (le
  `[x]` e la sezione «Già fatto»). Vedi «Modalità `/todo flush`».
- **`/todo clean`** — togliere da `./ToDo.md` **solo** gli appunti vecchi o inutili,
  lasciando intatte le attività. Vedi «Modalità `/todo clean`».
- **`/todo check`** — rivalutare **solo** la classifica delle attività aperte: urgenza,
  blocchi, ordine. Vedi «Modalità `/todo check`».
- **`/todo regen`** — riscrivere **solo il linguaggio** del file in italiano semplice e
  comprensibile, senza cambiare niente altro. Vedi «Modalità `/todo regen`».

Il trasferimento delle voci chiuse nel registro `./CHANGELOG.md` è obbligatorio quando
invochi **`/todo` liscio** sul ramo principale (`master`/`main`) dopo l'ultima unione delle
modifiche. Gli altri sottocomandi non trasferiscono niente (tranne `/todo flush`, che fa
proprio quello). Con questo comando non si esegue nessun lavoro: niente `/slice` e
nessuna azione diretta sulle attività.

## Procedura

1. **Prima di tutto trasferisci le voci chiuse nel registro (passaggio obbligatorio).**
   Prima di far vedere il file all'assistente, esegui lo script
   `python3 /var/www/hal_gateway/agents/a-agentzero/scripts/agent-todo.py flush`
   (o l'equivalente del progetto): gratis e senza usare l'assistente, prende le voci
   completate `[x]` (sottovoci incluse) e la sezione «Già fatto», le toglie da `ToDo.md`
   e le scrive in `CHANGELOG.md`. Regole del trasferimento:
   - si fa solo sul ramo principale (`master`/`main`) e quando non c'è nessun lavoro
     non salvato nel repo; l'ideale è subito dopo l'unione delle modifiche (land);
   - su un ramo di lavoro lo script si rifiuta di girare: le `[x]` restano nel ToDo del
     ramo e le porta avanti l'unione finale; l'opzione `--force` solo per eccezioni
     decise da una persona;
   - mentre scrive, lo script tiene un "lucchetto" condiviso (`agent-commit.lock`), lo
     stesso dei comandi di commit: così due comandi non scrivono gli stessi file nello
     stesso momento;
   - delle voci trasferite restano **solo il titolo e la riga `- Risultato:`**: i report
     lunghi non finiscono nel ToDo o nel registro, si salvano dove restano (per esempio
     una nota datata nella cartella `docs/` del progetto) e nel ToDo lasciano un link;
   - **chiudi il giro subito**: se il trasferimento riesce sul ramo principale, nello
     stesso turno fai `git add ToDo.md CHANGELOG.md && git commit` (un solo comando,
     come da norma `/commit`) e poi `git push`. Le prove dei controlli che richiedono
     una persona (file mhtml/JSON) si salvano nel turno in cui vengono prodotte. Non
     lasciare mai voci trasferite e non ancora salvate nel git.
2. **Prepara un riassunto breve** (al massimo 200 token, cioè poche righe) con
   `scripts/harness-prompt-builder.sh render`: solo i titoli delle voci aperte con le
   priorità più alte (P0/P1). Mai caricare il ToDo o il registro interi nel testo che va
   all'assistente.
3. **Leggi le regole dettagliate.** Carica l'agente **a-harness** e la sua competenza
   **`todo`** (`/var/www/hal_gateway/agents/a-harness/competencies/todo/SKILL.md`, oppure
   la skill globale in `~/.agents/skills`): lì dentro ci sono il formato, le etichette e
   le regole complete del trasferimento.
4. **Riordina la lista.** Segui la pipeline `/todo` descritta lì: metti in ordine, togli
   le duplicazioni, risolve le ambiguità, lavorando solo sull'elenco di voci che lo
   script ha lasciato. Non rifare il trasferimento a mano: lo ha già fatto lo script.
5. **Lascia un messaggio per la sessione successiva.** Scrivi un riepilogo breve in
   `product/state/handoff-todo.json` (`handoff-write todo --field summary='…'`).
6. Non riscrivere qui le regole di formato, etichette e trasferimento: stanno nella
   competenza.

## Modalità `/todo regen` — riscrivere il ToDo in italiano semplice

`/todo regen` riscrive titoli e descrizioni delle voci di `./ToDo.md` con parole chiare e
quotidiane, togliendo il gergo. È una riscrittura del **solo linguaggio**: non è una pulizia,
non sposta, non cancella e non aggiunge nessuna voce, non tocca priorità né stati.

Regole della riscrittura:

- **non cambiare i significati**: ogni voce deve dire le stesse cose di prima, solo in modo
  più semplice; se un passaggio è ambiguo, lascialo com'è e segnalalo a fine lavoro, senza
  inventare dettagli;
- **lasciare intatti**: gli identificatori delle voci (`[tipo:dominio:NNN]` e i numeri
  dentro le parentesi quadre), gli stati (`[ ]`, `[x]`, `[~]`, `[!]`), le priorità
  (`P0`/`P1`/`P2`), le righe `- Risultato:`, le date, i numeri, i percorsi dei file, gli URL e
  i nomi di comandi o script;
- **lasciare la struttura com'è**: stesse sezioni (Open Tasks, Blocked, Waiting, Archived,
  «Già fatto»), stesso ordine e stesso numero di voci; una voce resta una riga sola;
- **sciogliere il gergo nelle frasi**: per esempio «effettuare la dismissione» →
  «eliminare», «procedere alla validazione» → «controllare», «implementare la logistica di
  smistamento» → «preparare lo smistamento». Le parole che sono nomi propri di strumenti o
  rami (per esempio `master`, `land`, `flush` quando indica lo script) restano uguali;
- **rispettare il limite di 120 caratteri per riga** (la regola del canone): se la versione
  semplificata lo supera, accorciala senza togliere informazioni;
- **non fare il trasferimento nel registro**: `/todo regen` non esegue
  `agent-todo.py flush` e non sposta nessuna `[x]`. Se serve anche la pulizia, invoca
  `/todo` liscio subito dopo.

A fine riscrittura, se il progetto usa git, controlla la differenza con
`git diff ./ToDo.md` e conferma che sono cambiate solo parole: nessun cambio di voci,
stati, priorità o sezioni.

**Risultato atteso di `/todo regen`**: una sola riga, scritta esattamente così:
`[N] voci riscritte, [M] lasciate uguali` (N = voci riscritte in italiano semplice,
M = voci già chiare così), seguita — solo se serve — al massimo da 3 punti elenco con le
ambiguità trovate. Nessun altro testo.

## Modalità `/todo flush` — le attività completate nel registro

Sposta da `./ToDo.md` a `./CHANGELOG.md` **solo** quello che è già finito: le voci
completate `[x]` (sottovoci incluse) e la sezione «Già fatto». Non riordina e non tocca
le altre righe: è il primo passo del comando `/todo` fatto da solo, con lo stesso script
`python3 /var/www/hal_gateway/agents/a-agentzero/scripts/agent-todo.py flush`
e le stesse regole (ramo principale, lavoro salvato, lucchetto condiviso `agent-commit.lock`,
del trasferito restano titolo e riga `- Risultato:`).

Su un ramo di lavoro lo script si rifiuta e le `[x]` restano dove sono; l'opzione
`--force` solo per eccezioni decise da una persona.

**Risultato atteso di `/todo flush`**: una sola riga, scritta esattamente così:
`[N] Aperte, [M] Flushate in CHANGELOG` (N = voci ancora da fare, M = voci trasferite).
Poi **chiudi il giro subito**: `git add ToDo.md CHANGELOG.md && git commit` (un solo
comando, come da norma `/commit`) e `git push`, nello stesso turno. Nessun altro testo.

## Modalità `/todo clean` — gli appunti che non servono più

Toglie da `./ToDo.md` gli appunti diventati inutili, senza toccare le attività.

Cosa si può togliere:

- note e aggiornamenti che ripetono informazioni già chiare altrove (in un commit, nel
  registro `CHANGELOG.md`, in una nota datata in `docs/`);
- righe che citano voci che non esistono più o lavori conclusi da tempo;
- la versione corta di un'informazione quando nel file ne esiste una più completa
  (resta quella più completa).

Cosa NON si tocca mai: le righe delle attività con i loro ID, gli stati, le priorità,
le etichette, i campi `Bloccata da:` e `Si chiude quando:`, e tutto ciò che servirebbe a
chi riprende il lavoro domani. Nei dubbi, tieni la riga: una lista più corta non vale la
perdita di un'informazione.

Come procedere: leggi tutto il file, decidi cosa togliere, salva una sola volta alla fine;
prima di salvare controlla `git diff ./ToDo.md` per conferma. Non trasferire niente nel
registro: per quello c'è `/todo flush`.

**Risultato atteso di `/todo clean`**: una sola riga, scritta esattamente così:
`[N] commenti rimossi, [M] tenuti` (N = righe di appunti cancellate, M = righe rimaste
perché ancora utili); se serve, al massimo 3 punti elenco con i motivi e i dubbi. Poi,
se il file è cambiato sul ramo principale, chiudi il giro con commit e push nello stesso
turno.

## Modalità `/todo check` — il ranking è ancora giusto?

Riguarda le attività aperte una per una e verifica che la loro posizione in classifica sia
ancora vera. Non aggiunge attività nuove e non ne cancella: rivaluta.

Per ogni voce controlla:

- **l'urgenza è cambiata?** Un lavoro secondario che ormai blocca altri sale di livello;
  una voce nata per una scadenza passata o superata scende;
- **è già stata fatta?** Se nel repo c'è la prova (un commit, un file, una nota), chiudi
  la voce: `[x]` e una riga `- Risultato:` di una frase. Il passo nel registro lo farà il
  prossimo `/todo` o un `/todo flush`;
- **il blocco è ancora vero?** Se la causa della riga `Bloccata da:` è conclusa, togli il
  blocco; se esiste ancora, lascialo;
- **l'ordine dentro ogni sezione ha senso?** Prima le più urgenti.

Regola di fondo: cambia livello o posizione **solo con una prova nel repo**, non a intuito;
senza prova, la voce resta dov'è.

**Risultato atteso di `/todo check`**: una sola riga, scritta esattamente così:
`[N] voci rivalutate, [M] cambiate di posto` (N = aperte guardate, M = voci a cui hai
cambiato livello o posizione); se serve, al massimo 3 punti elenco con i motivi. Aggiorna
`handoff-todo.json` e, se il file è cambiato, chiudi il giro con commit e push nello
stesso turno.

## Risultato atteso (modalità `/todo` normale)

- **Niente parole**: nessun discorso, saluto o riassunto parlato.
- `handoff-todo.json` aggiornato.
- Una sola riga di numeri, scritta esattamente così:
  `[N] Aperte, [M] Flushate in CHANGELOG` (N = voci ancora da fare, M = voci trasferite
  nel registro).
- Finito. Non mostrare a schermo il file modificato intero.

## Uso

```
/todo          # tutto il riordino (prima cosa: trasferisce le chiuse nel registro)
/todo flush    # solo: attività completate da ToDo.md a CHANGELOG.md
/todo clean    # solo: via gli appunti vecchi o inutili (le voci restano)
/todo check    # solo: rivaluta urgenze, blocchi e ordine delle voci aperte
/todo regen    # solo: riscrive il ToDo in italiano semplice (cambia solo il linguaggio)
```

## Note

- Versione base (L0): questo file, `a-agentzero/commands/todo.md`.
- Un progetto può sostituirla con una versione sua: `{repo}/.agents/commands/todo.md`.
- Strumenti: `scripts/harness-prompt-builder.sh` + `handoff-todo.json`.
- Regole operative complete: competenza `todo` sotto **a-harness**; non ridescrivere la
  procedura in questo file.
