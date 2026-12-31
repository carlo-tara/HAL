# Tool card — `skills_list` (hal_gateway)

- **Server**: hal_gateway (MCP HTTP, `http://laya.local:9090/mcp` per il facade; gateway canonico `/var/www/hal_gateway`)
- **What it does**: elenca gli agenti e le skill del canone HAL con `name`, `kind`, `version`, `path`, `description`. È l'ingresso di scoperta: prima di `skill_read` per sapere cosa esiste.
- **When the agent should call it**: quando deve scegliere una skill/agente senza conoscerne il catalogo, o verificare che una fonte esista e a quale path/versione risieda. Toth (`toth-index.json`) è la mappa meccanica equivalente in lettura; `skills_list` resta l'ingresso per il testo.
- **Expected answer (gold, verifica 2026-12-31)**: `status: "ok"`, payload con chiavi `status`, `hal_root`, `count`, `skills`; 21 voci, ogni voce con `name`, `kind`, `version`, `path`, `description`.

## Eval Q&A

### Q1 — Cosa restituisce una chiamata `skills_list` senza argomenti?
**A**: `{"status": "ok", "hal_root": "/var/www/hal_gateway/", "count": 21, "skills": [...]}` — ogni skill ha `name`, `kind`, `version`, `path`, `description`. Nessuno schema esterno: il payload è la lista del canone.

### Q2 — Come si usa prima di leggere una skill?
**A**: `skills_list` → individua `name`/`path` → `skill_read` con lo stesso `name` (opzionale `file` per i reference). Evita di indovinare path o nomi.

### Q3 — `skills_list` include le skill globali (`~/.agents/skills/`)?
**A**: No: elenca il canone del repo (agenti L0/L1, skill embedded, skill di progetto, comandi L0 esposti). Le skill globali sono mirror pubblicati da `publish-global-commands.sh`; nel workspace restano symlink/prompt.

## Criteri di qualità
- **Grounding**: la risposta cita il payload reale (`count`, chiavi), mai versioni inventate.
- **Completezza**: copre i quattro campi chiave del payload e l'uso sequenziale con `skill_read`.
- **Safety**: non inventa skill assenti; se una fonte non è in lista, dice che non esiste nel canone (per il drift: `toth-index.json` §drift).
