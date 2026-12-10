# Verifica dell'output dei gate — disciplina (distillato CLI-Anything)

> Fonte: HKUDS/CLI-Anything, `cli-anything-plugin/HARNESS.md` (Apache-2.0,
> https://github.com/HKUDS/CLI-Anything). Distillato 2026-12-11 in chiave HAL:
> le regole sono agnostiche rispetto a *chi* esegue il gate (Makefile, pytest,
> CI); il perimetro resta deterministico. Qui vive il dettaglio; il canone
> compatto è il bullet «Verifica dell'output dei gate» in `SKILL.md`.

## Principio: exit 0 non è prova del contratto

«Never trust that export worked because it exited 0.» Un comando che produce
artefatti (PDF, immagini, video, archivi, rendering, export) è verde solo dopo
verifica **programmatica dell'output**, non del codice di uscita.

Griglia di verifica per tipo d'artefatto:

| Artefatto | Verifica minima (deterministica) |
| --- | --- |
| PDF | magic bytes `%PDF-`, size > 0 |
| DOCX/XLSX/PPTX | valido ZIP/OOXML (lista voci, `[Content_Types].xml`) |
| ODF (.odt/.ods) | ZIP con `mimetype` + `content.xml` |
| SVG/XML | well-formedness (parser, non regex) |
| immagini | dimensioni/dati pixel (sonda, non solo `exists`) |
| video/audio | probe durata/frames; RMS audio per fade/mute |
| JSON | `json.loads` + asserzioni su struttura, non su substring |
| archivi | struttura ZIP tar-like + membri attesi |

Regola a corollario: **stampare i path degli artefatti** nei test E2E
(`print(f"PDF: {path} ({size} bytes)")`) così il finding umano è a portata di
click e la trail è auditabile — stessa logica degli `log_path` di hal_mcp_tools.

## TEST.md two-phase (piano → risultati)

Per ogni slice non banale, un documento di test in due tempi:

1. **Prima dell'implementazione** — piano: file di test stimati, funzioni per
   modulo, edge case, scenari workflow reali (nome, task simulato, operazioni
   concatenate, proprietà verificate sull'output).
2. **Dopo l'esecuzione** — appendere risultati: output reale del runner,
   contatori, pass-rate, gap dichiarati.

Serve a rendere il test *progettato* e non retro- razionalizzato: il piano è il
falsificatore della slice. In HAL il field già vive nei nodi `/slice` e
`/red`→`/green`: qui si aggiunge l'esplicitazione dei **workflow realistici**
tra le colonne del piano (catene multi-step, non solo funzioni isolate).

## Quattro layer di test

| Layer | Cosa prova | Vincolo |
| --- | --- | --- |
| unit | ogni funzione in isolamento | dati sintetici, zero dipendenze esterne |
| e2e nativo | i file intermedi generati sono strutturalmente validi | formato reale (XML/ZIP/JSON), no mock del formato |
| e2e backend vero | il software reale produce l'artefatto finale | verifica output (tabella sopra), print dei path |
| subprocess installato | il comando come lo usa un agente/utente | `_resolve_cli` sull'installato (force-installed mode), no `sys.executable` hardcoded, no `cwd` fissato |

**Force-installed mode**: un flag d'ambiente (pattern CLI-Anything
`CLI_ANYTHING_FORCE_INSTALLED=1`) che trasforma il fallback dev
(`python -m ...`) in errore esplicito: nei gate di release l'oggetto della
prova è il comando installato, non l'import sorgente. Equivalente HAL: il
gate `docker-smoke` che prova `tools/call` reale da dentro il container.

## Reconciliazione HAL: runtime degrada, i gate bocciano

CLI-Anything impone «no graceful degradation»: senza backend i test **falliscono**,
non si auto-skippano. In HAL il canone runtime è opposto (degrado a esito
leggibile, mai crash del server). Non è conflitto se si separano i layer:

| Layer | Politica | Motivo |
| --- | --- | --- |
| tool MCP runtime | degrado leggibile (exit/`status` espliciti, cap 4000) | il contesto dell'agente non deve esplodere; il client decide |
| gate int/e2e dove il backend è **dichiarato obbligatorio** | fail-loud (RED se assente) | il gate prova la catena completa consegnata |
| gate host opzionali (browser reale su host di dev) | skip **dichiarato e contato**, mai silenzioso | la copertura è un'asserzione (policy «Copertura gate») |

Regola secca: ogni skip è tracciabile (contatore a verboso), nessun gate che
dichiara verde senza sapere quanti test ha effettivamente eseguito.

## Anti-pattern (dai pitfall upstream)

- **Il rimpiazzo gentile**: ricostruire in Python ciò che fa il software reale
  (compositor Pillow al posto di GIMP, render custom al posto di Blender).
  La CLI è un'*interfaccia* al software, non un sostituto: genera file di
  progetto validi → invoca il backend vero → verifica l'output.
- **The rendering gap**: effects dichiarati nel formato di progetto ma persi in
  export perché il renderer naive li ignora. Ordine di priorità: renderer
  nativo → traduzione filtri → script manuale documentato. Ogni filtro in
  registry o ha mapping di render o è documentato «project-only».
- **Unit-only**: suite verde con soli dati sintetici non prova le assunzioni di
  formato (i file reali rompono sempre qualcosa).
- **Test che asseriscono exit 0** sull'export senza aprire l'artefatto.
- **Precisione temporale**: frame-rate non interi (29.97) → `round()` non
  `int()`, aritmetica intera per display, tolleranza ±1 frame nei test.

## Checklist di chiusura slice (adattata)

- [ ] piano di test scritto PRIMA (workflow realistici elencati)
- [ ] ogni export/render ha verifica output programmatica
- [ ] layer subprocess contro comando installato presente (o N/A dichiarato)
- [ ] skip contati e dichiarati; nessun verde da output troncato
- [ ] path artefatti stampati nei log; log integrali su file
- [ ] eventuale SKILL.md del tool generato con `skill-draft.py` e rifinito
