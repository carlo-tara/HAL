# Tool card — `skill_read` (hal_gateway)

- **Server**: hal_gateway
- **What it does**: restituisce il testo integrale del `SKILL.md` di una skill/agente del canone, oppure un reference specifico con il parametro `file`. È l'ingresso per il contenuto delle istruzioni (per l'esistenza/path/versions: `skills_list` o `toth-index.json`).
- **When the agent should call it**: dopo `skills_list` (o da una richiesta esplicita dell'utente che nomina una skill), quando serve leggere le istruzioni prima di eseguirle.
- **Expected answer (gold, verifica 2026-12-31)**: `{"status": "OK", "name": ..., "kind": "agent|skill", "path": ..., "size": N, "content": "<testo>", "references": [...]}` — `content` è il Markdown integrale.

## Eval Q&A

### Q1 — Come si legge un reference di una skill?
**A**: `skill_read` con `name` della skill e `file` relativo alla directory della skill (es. `references/learn-guidelines.md`). Il path risolve sempre dentro il bundle, mai fuori dal canone.

### Q2 — `skill_read` di una skill non presente nel canone?
**A**: Errore esplicito con suggerimento (`skill sconosciuta: <nome> (usa skills_list per il catalogo del canone)`), senza fallback inventati.

### Q3 — Quando usare `skill_read` invece di leggere il file da disco?
**A**: Da un consumer (progetto esterno) sempre: il canone si legge via MCP (`skill_read`) o `read` del path assoluto canonico. Lo script del bundle NON va eseguito solo perché la skill è stata caricata (regola AGENTS.md).

### Q4 — Con `file` posso leggere qualsiasi path?
**A**: No: il reference risolve sempre dentro la directory del bundle (es. `references/learn-guidelines.md`); path fuori dal bundle rifiutati.

### Q5 — `skill_read` di un comando globale (`/graph`, `/todo`)?
**A**: Errore `skill sconosciuta: <nome> (usa skills_list per il catalogo del canone)`: i comandi L0 non sono skill del catalogo. Il testo canonico si legge da `read /var/www/hal_gateway/agents/a-agentzero/commands/<cmd>.md`.

### Q6 — Le skill vendorizzate (`agents/vendor/`) sono leggibili?
**A**: Non sono nel catalogo del canone (`skill_read` non le trova): per il testo vendorizzato usa `read` del path diretto nel repo hal_gateway.

### Q7 — Il payload riporta la versione?
**A**: Il `content` è il testo integrale: la versione è nel frontmatter di quel testo e va coerente con `toth-index.json`. Il payload aggiunge `kind`, `path`, `size`, `references`.

### Q8 — Dopo `skill_read` posso eseguire gli script della skill?
**A**: Solo se il flusso lo chiede: regola di canone AGENTS.md — non eseguire script dei bundle solo perché la skill è stata caricata.

### Q9 — `skill_read` ha effetti collaterali (cache, crediti, check)?
**A**: Nessuno: lettura del file dal canonico, zero crediti, nessun check avviato.

### Q10 — Come leggo una sola sezione di un SKILL.md lungo?
**A**: `skill_read` restituisce il testo integrale; per una finestra specifica usa `read_file`/`read` sul path canonico con `start_line`/`end_line` (il path è nel payload).

## Criteri di qualità
- **Grounding**: il testo restituito è quello del bundle, con `path` e `versione` coerenti con `toth-index.json`.
- **Completezza**: include la lista dei `references` disponibili.
- **Safety**: mai eseguire script del bundle automaticamente dopo la lettura.
