# Tool card — `skills_list` (hal_gateway)

- **Server**: hal_gateway (MCP HTTP, `http://laya.local:9090/mcp` per il facade; gateway canonico `/var/www/hal_gateway`)
- **What it does**: elenca gli agenti e le skill del canone HAL con `name`, `kind`, `version`, `path`, `description`. È l'ingresso di scoperta: prima di `skill_read` per sapere cosa esiste.
- **When the agent should call it**: quando deve scegliere una skill/agente senza conoscerne il catalogo, o verificare che una fonte esista e a quale path/versione risieda. Toth (`toth-index.json`) è la mappa meccanica equivalente in lettura; `skills_list` resta l'ingresso per il testo.
- **Expected answer (gold, verifica 2026-12-31)**: `status: "ok"`, payload con chiavi `status`, `hal_root`, `count`, `skills`, `spec_clean`; ogni voce con `name`, `kind`, `version`, `path`, `description`.

## Eval Q&A

### Q1 — Cosa restituisce una chiamata `skills_list` senza argomenti?

**A**: `{"status": "ok", "hal_root": "/var/www/hal_gateway/", "count": 21, "skills": [...]}` — ogni skill ha `name`, `kind`, `version`, `path`, `description`. Nessuno schema esterno: il payload è la lista del canone.

### Q2 — Come si usa prima di leggere una skill?

**A**: `skills_list` → individua `name`/`path` → `skill_read` con lo stesso `name` (opzionale `file` per i reference). Evita di indovinare path o nomi.

### Q3 — `skills_list` include le skill globali (`~/.agents/skills/`)?

**A**: No: elenca il canone del repo (agenti L0/L1, skill embedded, skill di progetto, comandi L0 esposti). Le skill globali sono mirror pubblicati da `publish-global-commands.sh`; nel workspace restano symlink/prompt.

### Q4 — Che valori prende `kind`?

**A**: `agent` (i 9 primari con prefisso `a-`), `skill` (bundle embedded o di progetto), `utility` (comandi/interfacce esposte come skill, es. learn, sync, laya). Verifica 2026-12-31: 9 + 9 + 4 = 22 voci.

### Q5 — Cosa significa il campo `spec_gaps` di una voce?

**A**: È la conformità al formato Agent Skills (HT-042): `name` = directory in kebab-case ≤64, `description` presente ≤1024 senza angolari. Lista vuota = conformi. I gap noti esentati (`description-xml-angle-brackets` per learn/sync, comandi L0 pubblicati) sono documentati nel gateway: mai aggiungere waiver per silenziare un gap nuovo.

### Q6 — Una skill che cerco non è nella lista. Esiste?

**A**: Nel canone no: non inventarla. Le L2 di progetto vivono nel repo consumer (`.agents/skills/`), fuori dal catalogo HAL; per il drift del canone (fonte presente/assente/path/versione) c'è `toth-index.json` §`metadata.drift`.

### Q7 — `skills_list` spende crediti o avvia qualcosa?

**A**: No: il gateway MCP serve il canone in sola lettura, nessun costo e nessun check avviato (a differenza dei tool a pagamento dell'ecosistema search).

### Q8 — Differenza tra `skills_list` e `toth-index.json`?

**A**: Sono la stessa mappa letta da due ingressi: `skills_list` è il tool MCP vivo, `toth-index.json` l'artefatto generato con `path`/`versione`/`host`/`present` e la lista `drift`. Toth registra, non decide: le scelte restano a Laya/System 2.

### Q9 — E se il client Zed del progetto non ha l'MCP hal_gateway abilitato?

**A**: Due ingressi equivalenti da un unico punto: `python3 /var/www/hal_gateway/mcp_registry.py call hal_gateway skills_list '{}' --purpose "..."` oppure `read` diretto dei path in catalogo (AGENTS.md: fallback senza MCP = lettura del canone dal filesystem, mai copie).

### Q10 — Il payload contiene il testo delle istruzioni?

**A**: No: solo la `description` del frontmatter. Per il testo integrale (o un reference con `file`) c'è `skill_read` con lo stesso `name`.

## Criteri di qualità

- **Grounding**: la risposta cita il payload reale (`count`, chiavi), mai versioni inventate.
- **Completezza**: copre i quattro campi chiave del payload e l'uso sequenziale con `skill_read`.
- **Safety**: non inventa skill assenti; se una fonte non è in lista, dice che non esiste nel canone (per il drift: `toth-index.json` §drift).
