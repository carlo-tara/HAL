# Valutazione dei tool: il pattern eval Q&A (mcp-builder)

> Distillato da anthropics/skills `skills/mcp-builder/reference/evaluation.md`
> (pin `c82f95b`, Apache-2.0) — riga fonte in
> [vendor-source-pins.md](../../a-agentzero/references/vendor-source-pins.md).
> Ragione: un server senza eval committata nel repo è non-debuggabile e non
> evolvibile; la telemetria gateway (hal_system2 T2-21) dice che gli schemi MCP
> mangiano gran parte dei token per richiesta — senza eval non si sa nemmeno
> quali tool potare.

## Regola (policy L1)

Il vero deliverable di un MCP non è il server: è la suite di valutazioni.
Dieci coppie Q&A realistiche committate nel repository del server
(`evals/evals.json`). Un MCP senza eval nel repo non è completo.

## Formato (contratto upstream)

- 10 coppie: `question` realistica + `answer` verificabile dalla documentazione.
- **read-only**: sole query, mai creare/aggiornare/eliminare.
- **indipendenti**: ogni risposta autonoma, nessuna dipendenza fra coppie.
- **non distruttive**.
- Risposte: **singole** (un valore), **verificabili** (reperibili nei documenti),
  **stabili** (niente date o conteggi volatili).
- Formato di esecuzione: `<evaluation><qa_pair index=... question=...
  answer=...></qa_pair></evaluation>`.

## Processo (5 passi, mai leggendo il codice del server)

1. **Ispezione documentazione**: risorse, operazioni, casi d'uso, vincoli.
2. **Ispezione tool**: MCP disponibili, firme, parametri, ritorni.
3. **Comprensione capacità**: cosa può fare il sistema, scenari utente realistici.
4. **Generazione contenuto read-only**: dati che le eval possono interrogare
   (seed di fixture).
5. **Generazione task**: le 10 coppie che simulano lavoro utente genuino su
   quel contenuto.

## Accettazione — GEPP (Good Enough Prompting Protocol)

Sostanza upstream (mcp-builder `reference/evaluation.md`), acronimo etichettato HAL per la
regola: l'eval di un tool è «abbastanza buona» quando (a) dieci coppie Q&A coprono ogni
tool, (b) ogni risposta è autonoma e verificata contro i dati reali del server, (c) il
formato JSON del report è valido senza ritocchi, (d) la revisione avviene senza aprire il
wrapper del server. Sotto questa soglia l'eval non è un deliverable: è rumore.

## Applicazione HAL

- Ogni server MCP del canone ha le eval nel proprio repo (`hal_mcp_docs`:
  `tests/evals_*`; `hal_system1`: `benchmarks/`); un gate le eseguisce a
  server attivo.
- A ogni modifica di schema dei tool le eval si rieseguono e l'esito va nel
  CHANGELOG: un verdetto senza eval è rischio di regressione non misurato.
- Confine con [mcp-tool-design.md](mcp-tool-design.md): la carta design governa
  schemi/naming/errori azionabili; questa governa l'accettazione (eval come
  deliverable).
