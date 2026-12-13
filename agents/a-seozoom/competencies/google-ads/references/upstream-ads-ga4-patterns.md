# Pattern upstream — Google Ads API, GA4, auth ADC

Distillato da `google/skills` (Apache 2.0 — pin:
[google-skills-source.md](../../../../a-agentzero/references/google-skills-source.md)).
Contenuto proprio: method e gotchas verificati sul corpus, nessuna copia verbatim dei
`SKILL.md` upstream. Uso: diagnostica Ads e reporting GA4 quando servono i flussi di
lavoro, non le keyword di campagna (vedi §Output del `SKILL.md` della competenza).

## A. Diagnostica account Ads via GAQL (query, non guessing)

- **Pre-flight a due vie**: verificare che il tooling Ads (MCP o CLI) sia effettivamente
  disponibile prima di promettere diagnosi; se manca, **dichiararlo** e passare a template
  GAQL che l'utente esegue da sé. Mai inventare numeri "plausibili" al posto della query.
  (Analogo HAL: `validate_sql` → `run_sql`, mai valori a memoria.)
- **Scope della diagnosi**: partire dagli account attivi non-manager (status ENABLED,
  escludere MCC); una query per livello, non una mega-query.
- **Calo conversioni**: distinguere perdita vera (traffico, offsite conversions) da
  perdita tecnica (upload offline interrotti, conversion action disabilitata, attribution
  window). Flusso: confermare il trend → separare traffico × tasso di conversione →
  controllare gli eventi di modifica (change_event).
- **Impression share**: budget-lost vs rank-lost hanno rimedi opposti (budget vs
  bids/quality); prima segmentare la causa di perdita, poi consigliare.
- **Gotchas GAQL ricorrenti** (da verificare a ogni export):
  - `cost_micros` sono micro-unità: `/1e6` per l'euro; un `SUM(cost_micros) > 100` non
    significa "100€".
  - L'impression share può tornare come decimale **o** come stringa (`"<0.10"`):
    normalizzare prima del confronto.
  - `change_event`: finestre limitate (≤30 giorni) e `LIMIT` richiesto — una query che
    funziona oggi fallisce su range più ampi.
  - Alcuni campi metrici non sono combinabili con certi segment (es. costi con
    certain breakdown di conversion): in caso di errore, spezzare in due query.
- **Uscita**: sempre coerente col contratto della competenza (tabelle markdown / CSV
  bulk), nient'altro.

## B. Preflight GA4 prima del reporting

- **Abilitazione e verifica API prima dell'uso** (admin API): controllare che l'API sia
  abilitata sul progetto, non assumere. Errore "API not enabled" ≠ credenziali sbagliate:
  due strade di fix diverse.
- **Versioni API**: usare la versione stabile dichiarata upstream (beta) come default;
  la alpha solo per ciò che non esiste altrove. Non hardcodare nomi endpoint di versione.
- **Schema-first**: prima di costruire un report, leggere l'elenco dimensioni/metriche
  supportato (metadata) — mai indovinare nomi di metrica.
- **checkCompatibility**: la lezione GA4 più trasferibile: **verificare la compatibilità
  della combinazione dimensione×metrica prima di eseguire**, come HAL fa con
  `validate_sql`/`lookup_values` prima del `run_sql`. Un report "compatibile a mente" non
  è compatibile.
- **Least privilege**: scope di sola lettura come default; aggiungere lo scope di
  scrittura solo quando il task lo richiede davvero.

## C. Auth ADC, permessi, errori che mentono

- **Application Default Credentials + scope union**: più API = un solo ADC con gli scope
  sommati, non una credenziale per servizio.
- **Service account impersonation > chiavi raw**: preferire impersonazione/ workload
  identity; se una chiave è inevitabile, va in env/secret store — mai nel repo o nei log.
- **Errori di permission con token valido**: un `PERMISSION_DENIED` con credenziali
  corrette significa che manca l'appartenenza all'account di destinazione (o il
  `login-customer-id` non ha visibilità del `client-customer-id`): è un errore
  organizzativo, non tecnico. Distinguerlo subito fa risparmiare cicli di retry.
- **OAuth consent levels**: stato "Test" ha limiti rigidi (utenti di prova listati);
  "Internal/Published" cambia superficie. Prima di incolpare l'integrazione, controllare
  il livello di consenso.
- **Developer token in dismissione (2026-09-09)**: l'accesso all'Ads API appartiene al
  progetto GCP che possiede l'OAuth client, non a un token separato; una config legacy
  con `GOOGLE_ADS_DEVELOPER_TOKEN` è un segnale di migrazione, non un requisito.
- **Ads MCP upstream**: esiste un server MCP ufficiale (stdio locale o HTTP remoto);
  se un consumer lo richiede, si registra via `mcp_registry.py` (endpoint, auth,
  purpose, telemetria) — non si documenta qui né nel canone.
