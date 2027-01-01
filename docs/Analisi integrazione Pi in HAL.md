# Integrare Pi (pi.dev) nel repository `hal_gateway`: analisi ragionata

- **Data analisi:** 1 gennaio 2027
- **Repository GitHub verificato:** [`carlo-tara/HAL`](https://github.com/carlo-tara/HAL) (ramo predefinito `master`)
- **Percorso sul server:** `/var/www/hal_gateway` (indicato nel contratto consumer di `AGENTS.md`)
- **Obiettivo del documento:** fornire elementi concreti per decidere *se*, *come* e *quanto* integrare Pi nell'ecosistema HAL, senza confondere il cambiamento dello strumento con il cambiamento del sistema di regole.

---

## 1. Premessa: di cosa stiamo parlando davvero

Su GitHub non esiste un repository separato chiamato `hal_gateway` nell'account `carlo-tara`: il progetto vive nel repository **`carlo-tara/HAL`** e viene distribuito sul server nella cartella `/var/www/hal_gateway`. Al suo interno, `hal_gateway` è anche il nome di un **server MCP** (un piccolo servizio di rete che espone funzioni e contenuti ad altri programmi tramite il protocollo Model Context Protocol), implementato in `mcp_hal_gateway.py`.

Pi (sito ufficiale: [pi.dev](https://pi.dev/)) è un *coding agent* da terminale open source (licenza MIT), oggi sviluppato da Earendil. Non è un modello linguistico: è l'ambiente operativo che collega un modello ai file e al terminale, guidandolo in un ciclo continuo di lettura, decisione, modifica ed esecuzione comandi (l'*agent loop*).

La domanda corretta quindi non è "sostituiamo HAL con Pi?", ma: **chi esegue il ciclo operativo sul codice — l'assistente integrato di Zed, Pi lanciato da terminale, o Pi richiamato dentro il pannello di Zed — e come questo ciclo si rapporta con le regole e i servizi di HAL?**

---

## 2. Fotografia verificata dello stato attuale di HAL

I punti seguenti sono stati controllati direttamente sui file del repository (non sono ipotesi):

### 2.1 Componenti rilevanti nel repository

- `AGENTS.md`: contiene le istruzioni operative per gli agenti e il contratto consumer racchiuso tra i marcatori `BEGIN/END hal-contract`.
- `.agents/skills/` e `.agents/commands/`: espongono le skill del progetto tramite link simbolici ai bundle canonici in `agents/`.
- `~/.agents/skills/` (fuori dal repo, nella home utente): riceve le skill-comando L0 globali pubblicate da `publish-global-commands.sh`.
- `.zed/prompts/`: contiene i comandi convertiti e mostrati come slash-command nell'editor Zed. È generato da `agents/scripts/link-workspace-skills.sh`.
- `mcp_hal_gateway.py`: server MCP di rete in sola lettura sul canone, con trasporto Streamable HTTP su `POST /mcp` (porta predefinita `8084`, autenticazione `Authorization: Bearer $MCP_API_KEY`). Espone sei strumenti:
  - `skills_list` e `skill_read` per consultare il canone;
  - `hal_status` per lo stato del progetto;
  - `mcp_catalog`, `mcp_call` e `mcp_report` per scoprire, chiamare (con obbligo del parametro `purpose`) e misurare gli altri servizi MCP di HAL.
- Telemetria e misurazione già presenti:
  - registro append-only `events/mcp-calls.jsonl`, con intestazioni `X-HAL-Caller` / `X-HAL-Purpose` per identificare chi chiama e perché;
  - `make latency-budget`, che scompone il tempo di sessione in `s1` / `s2` / `tools` / `gap` (quest'ultimo include il tempo di pensiero del modello e gli strumenti locali non tracciati);
  - propagazione di `trace_id` tramite `--trace-id` o variabile `HAL_MCP_TRACE_ID`;
  - `SystemEvaluationEngine` con modalità replay, shadow e rollback, richiamabile con `make eval-shadow` e aggregato in `make eval-suite`.

### 2.2 Regole di canone che vincolano qualsiasi integrazione

1. **Lavoro isolato per attività:** le sessioni concorrenti non lavorano sul ramo principale (`master`); usano `bash agents/scripts/agent-worktree.sh new <nome>` e chiudono con `agent-worktree.sh land <nome>`.
2. **Architettura a due livelli:** System 1 (Laya) per instradamento, scelta tra alternative, punteggio e pre-filtro; System 2 (`SystemTwoEngine.ACTIVE_MODEL_NAME`) per ragionamento complesso, codice e refactoring. Non va creato un *runtime* alternativo né assegnato un modello diverso ai sub-agent.
3. **Feature flag modelli esterni:** `LLM_EXTERNAL_MODE = 0` per ogni agente (uso di OrcaRouter disabilitato in questo momento).
4. **Ingresso unico per System 1:** vietato chiamare direttamente i backend sulle porte `8091`, `8092`, `8094`, `8096` (risultano anche in `proxy_deny`); l'unico ingresso per i consumer è il facade MCP `hal_system1` sul bridge `:9090`.
5. **Telemetria obbligatoria:** ogni chiamata MCP uscente deve dichiarare `purpose`.
6. **Guardie di scrittura sul canone:** non eseguire `link-workspace-skills.sh`, `deploy-all.sh` o `publish-global-commands.sh` fuori dal repository canonico; non modificare il testo tra i marcatori `BEGIN/END hal-contract`.
7. **Gate prima della chiusura:** `make test-unit` e `make ready-for-review` (e `check-toth-index` / rigenerazione dell'indice Toth se si toccano bundle indicizzati).

---

## 3. Cosa cambia con Pi: i tre strati da non confondere

Per ragionare con chiarezza, separiamo tre livelli che spesso vengono fusi in un unico nome ("l'IA dell'editor"):

| Livello | Che cos'è | Chi lo svolge oggi | Effetto dell'ingresso di Pi |
|---|---|---|---|
| **Interfaccia e editor** | Dove leggi e scrivi il codice, vedi le differenze (*diff*) ed evidenziazioni | Zed | Non cambia obbligatoriamente: Pi può girare in un terminale a parte oppure *dentro* il pannello agenti di Zed. |
| **Ciclo operativo (*agent harness*)** | Decide quali file leggere, quali comandi lanciare, come modificare e ritentare dopo un errore | Assistente integrato di Zed (Zed Agent), o un altro strumento da terminale | **È questo il livello che Pi andrebbe a sostituire** per le sessioni in cui lo scegli. |
| **Regole, routing e modelli di HAL** | Laya (S1), `SystemTwoEngine` (S2), skill, gate `make`, telemetria MCP | HAL | **Restano invariati solo se Pi continua a consultarli.** Se Pi chiama i modelli per conto proprio fuori da HAL, il livello S2 di HAL viene aggirato (*bypass*). |

### Conseguenza pratica

- **Non perdi l'assistente nativo di Zed:** resta installato e utilizzabile in qualsiasi momento. Puoi avere due thread diversi, uno su Zed Agent e uno su Pi, senza che l'uno impedisca l'altro.
- **Le due chat non condividono la memoria della conversazione:** condividono i file sul disco, non la storia della discussione. Passando da una all'altra bisogna riassumere lo stato dei lavori o affidarsi al diff Git.
- **Rischio di sovrascrittura:** se due agenti modificano lo stesso file non salvato o sullo stesso checkout contemporaneamente, l'ultimo che scrive vince. La soluzione non è buona volontà ma il *worktree* separato, già previsto da HAL.

---

## 4. Le quattro modalità di integrazione possibili

### Modalità A — Affiancamento da terminale (nessuna modifica al codice di HAL)

Si lancia Pi in una shell, dentro un *worktree* creato con la procedura HAL.

- **Compatibilità immediata:** Pi legge nativamente `AGENTS.md` e scopre le skill sia in `.agents/skills/` (progetto) sia in `~/.agents/skills/` (globali).
- **Gap da colmare:** Pi non legge `.zed/prompts/`. I comandi L0 vanno richiamati leggendo il comando canonico (`agents/a-agentzero/commands/<cmd>.md`) oppure creando piccoli modelli in `.pi/prompts/`.
- **Sforzo iniziale:** basso (circa mezza giornata con configurazione e prova).

### Modalità B — Pi dentro la chat di Zed (tramite ACP)

Zed supporta gli agenti esterni tramite **ACP** (*Agent Client Protocol*: un protocollo standard con cui l'editor dialoga con agenti sviluppati da terze parti). Nella pagina ufficiale della documentazione Zed sugli agenti esterni e nel relativo registro figura **Pi Coding Agent** (riferimento: [Zed — External Agents](https://zed.dev/docs/ai/external-agents)).

- **Esperienza utente:** apri la Agent Panel di Zed e scegli `Pi` nel selettore dell'agente. Resti nell'interfaccia di Zed, ma il modello, le chiavi e gli strumenti sono quelli di Pi.
- **Come funziona oggi:** il collegamento passa da un adattatore chiamato `pi-acp` (attualmente invocato come pacchetto npm, secondo la scheda del registro ACP di Zed), non ancora da un'integrazione ACP incorporata nativamente nel nucleo di Pi. La comunità ha segnalato che questo ponte ha attraversato periodi di manutenzione discontinua e che vengono mantenuti fork alternativi.
- **Limiti tecnici noti del ponte `pi-acp` riportati nelle discussioni aperte:**
  - mancato inoltro delle richieste di permesso all'interfaccia di Zed (*permission prompts* assenti: i comandi di Pi non vengono bloccati per chiedere conferma nell'editor);
  - configurazione MCP della sessione Zed in parte ignorata dal ponte (è quindi preferibile configurare i server MCP direttamente nella configurazione nativa di Pi, `.pi/mcp.json`);
  - supporto limitato alla delega di lettura/scrittura file al client dell'editor o al terminale integrato: nei lavori da remoto via SSH o su file non ancora salvati in Zed bisogna verificare il comportamento reale.

### Modalità C — Pi orchestratore collegato ai servizi MCP di HAL

Pi usa un proprio modello per leggere il codice e decidere i passi, ma attinge al canone e ai servizi di HAL tramite il server MCP `hal_gateway` (`http://127.0.0.1:8084/mcp`).

- **Vantaggio principale:** nessun link simbolico aggiuntivo da mantenere, nessuna modifica ai bundle in `agents/`, rispetto della regola di *delega on-demand* del contratto consumer.
- **Punto di attenzione sul modello:** per essere pienamente conforme al canone su System 2, le generazioni pesanti dovrebbero essere delegate via `mcp_call` a `hal_system2` (`system2_chat`), anziché fatte interamente dal modello principale di Pi. Oppure va deciso consapevolmente che Pi è un'eccezione di *runtime* limitata al suo *worktree* (vedi §6, punto 1).

### Modalità D — Pi come sottoprocesso pilotato da HAL (RPC o CI)

HAL (che è scritto in Python con sola libreria standard) pilota Pi come processo esterno in modalità non interattiva: `pi --mode rpc` (canale JSON su input/output testuale riga per riga) o `pi --print` per singole esecuzioni.

- **Usi sensati:** controllo automatico delle pull request in sola lettura, revisioni programmate, benchmark ripetibili su compiti fissi.
- **Vincoli:** mai esporre Pi direttamente come strumento pubblico dentro `mcp_hal_gateway.py` (che oggi è sicuro anche perché di sola lettura). Se esposto in rete, deve vivere in un **contenitore isolato** (*container*, un ambiente virtuale con permessi e file system limitati) con montata solo la cartella di lavoro e senza la cartella `~/.pi/agent` dell'host, che contiene chiavi e credenziali.

---

## 5. Confronto con l'assistente integrato di Zed (Zed Agent)

| Criterio | Zed Agent (assistente di Zed) | Pi (terminale o via ACP in Zed) |
|---|---|---|
| **Integrazione con l'editor** | Nativa: buffer non salvati, diagnostica dell'editor, diff nel pannello, profili Zed | Nativa se si usa Zed Agent; via ponte `pi-acp` se si usa Pi nella chat di Zed (con i limiti del ponte) |
| **Consumo di contesto (token)** | Più strutturato su profili, strumenti e prompt di sistema di Zed | Nucleo molto leggero: 4 strumenti base e prompt di sistema inferiore a 1.000 token; carica strumenti e skill su richiesta |
| **Scelta del modello e abbonamenti** | Legata ai provider configurati in Zed | Multi-fornitore (oltre 40 provider dichiarati): consente di usare abbonamenti già attivi, API diverse o modelli locali (es. Ollama, llama.cpp) |
| **Costo del software** | Assistente incluso in Zed (paghi l'uso dei modelli secondo il piano scelto) | Software gratuito e MIT; paghi solo i token del modello che scegli (o nessun costo per token in locale) |
| **Coerenza con skill HAL esistenti** | Ottima: è già il target di `.zed/prompts/` e del flusso Zed | Buona sulle skill `.agents/skills/`, ma non usa `.zed/prompts/` |
| **Sicurezza e permessi** | Controlli e permessi integrati nell'interfaccia Zed | Nessuna sandbox e nessuna richiesta di permesso integrata di default; richiede disciplina su *worktree* e regole proprie |
| **Personalizzabilità profonda** | Limitata ai meccanismi offerti da Zed | Alta: estensioni in TypeScript che intercettano gli eventi degli strumenti, modalità JSON/RPC per integrarla in script |
| **Richiamo del canone via MCP** | Possibile, ma con configurazione MCP di Zed | Possibile via `.pi/mcp.json` su `mcp_hal_gateway.py`; supporta il caricamento *deferred* degli schemi degli strumenti per non saturare il contesto |

*Nota metodologica:* il risparmio teorico di token dovuto al prompt di sistema più corto è reale a livello di architettura, ma **non è detto che si traduca 1:1 in minor costo finale su HAL**: se Pi dovesse leggere file lunghi per ricostruire un contesto che in Zed è già presente, o iterare di più per mancanza di conferme intermedie, parte del risparmio può evaporare. Per questo serve una misura su compiti reali (vedi §8).

---

## 6. Rischi, limiti e punti di attrito con HAL

### 6.1 Il nodo più delicato: System 2 e il divieto di un runtime alternativo

`AGENTS.md` stabilisce: "Il modello predefinito di esecuzione è System 2 (`SystemTwoEngine.ACTIVE_MODEL_NAME`)... Non creare un runtime alternativo e non assegnare modelli diversi ai subagent."

Pi è, per definizione, un *agent harness* esterno che esegue il proprio ciclo con il proprio modello principale. Ci sono due interpretazioni possibili:

- **Interpretazione restrittiva (fedele al canone):** Pi è permesso solo come *terminale operativo* che delega il ragionamento System 2 a `hal_system2` (`system2_chat` via `mcp_call`) e le decisioni discrete a Laya. In questo caso, però, il modello che guida le letture e le modifiche di Pi resta comunque attivo: l'allineamento va reso esplicito.
- **Interpretazione pragmatica (scelta da adottare solo consapevolmente):** Pi è un ambiente di sviluppo per l'umano Carlo Gandolfo (come lo è Zed Agent quando chiama un modello configurato dall'utente), non un nuovo servizio automatico di HAL. Se si sceglie questa strada, conviene **scriverlo nero su bianco in una sezione specifica di `AGENTS.md`** per non creare una deroga implicita e non tracciata.

### 6.2 Coerenza con `LLM_EXTERNAL_MODE = 0`

Non conviene puntare Pi direttamente a OrcaRouter o ad altri provider esterni facendo credere al sistema che passi dal percorso previsto dai flag. Se si collega Pi a un modello esterno diretto, il traffico non transita per `SystemTwoEngine`: non usufruisce della cache esatta L1, della redazione dei segreti di HAL, della politica di instradamento né del circuit breaker.

### 6.3 Sicurezza operativa

- Pi esegue comandi shell con i permessi dell'utente che lo lancia. Sul server `/var/www/hal_gateway` questo è particolarmente delicato.
- La cartella `~/.pi/agent/` contiene credenziali (`auth.json`) e impostazioni: non va mai condivisa dentro contenitori che eseguono codice non fidato, né versionata nel repository (verificare che `.gitignore` escluda eventuali file locali con chiavi, lasciando nei file versionati solo riferimenti a variabili d'ambiente come `${MCP_API_KEY}`).
- Il ponte `pi-acp` non filtra i comandi pericolosi con finestre di conferma di Zed: la protezione va costruita con un'estensione di guardia (§7) e con l'isolamento nei *worktree*.

### 6.4 Manutenzione del canone

- Se si aggiungono comandi L0 in formato Pi sotto `.pi/prompts/`, si rischia di creare una **copia che invecchia** rispetto a `agents/a-agentzero/commands/`.
  - *Mitigazione consigliata:* non duplicare il testo; generare i piccoli file `.pi/prompts/` con uno script a partire dal canone, oppure limitarsi a rimandare al percorso canonico.
- Se si modifica `AGENTS.md` aggiungendo una sezione per Pi, farlo **fuori dai marcatori `hal-contract`** (che sono generati automaticamente e sovrascritti).

---

## 7. Configurazione di partenza proposta (bozza da testare)

> Questi frammenti sono punti di partenza verificati nella forma generale, ma vanno provati in un ambiente non di produzione prima del versionamento.

### 7.1 `.pi/mcp.json` (connessione al canone e agli MCP di HAL)

```json
{
  "mcpServers": {
    "hal_gateway": {
      "url": "http://127.0.0.1:8084/mcp",
      "headers": {
        "Authorization": "Bearer ${MCP_API_KEY}",
        "X-HAL-Caller": "pi"
      },
      "exposure": "deferred",
      "description": "Canone HAL (skills_list, skill_read) e proxy MCP HAL (mcp_catalog, mcp_call con purpose obbligatorio)"
    }
  }
}
```

Perché queste scelte:
- `X-HAL-Caller: pi` permette a `mcp_report` e a `make latency-budget` di distinguere le chiamate fatte da Pi da quelle fatte da Zed o altri client.
- `exposure: "deferred"` chiede a Pi di non caricare subito nel contesto gli schemi completi di tutti gli strumenti MCP, ma di cercarli solo quando servono (in linea con l'iniziativa `#token-shrink` di HAL).
- Per operazioni GitHub da Pi si può preferire la CLI `gh` tramite lo strumento `bash` già autenticata, anziché aggiungere un secondo server MCP che occupa contesto. Alternativamente, si può aggiungere il server remoto ufficiale GitHub con `"enabled": false` di default.

### 7.2 Estensione di guardia `.pi/extensions/hal-guard.ts` (bozza)

Obiettivo: bloccare le tre violazioni più rischiose e facili da commettere automaticamente.

```ts
import { type ExtensionAPI, isToolCallEventType } from "@earendil-works/pi-coding-agent";

const FORBIDDEN_BASH: Array<{ pattern: RegExp; reason: string }> = [
  {
    pattern: /:(8091|8092|8094|8096)\b/,
    reason: "Regola HAL: backend S1 diretti vietati; usa il facade hal_system1 su :9090 o il MCP del canone."
  },
  {
    pattern: /mcp_registry\.py\s+call(?![^\n]*--purpose)/,
    reason: "Telemetria HAL: ogni chiamata MCP richiede --purpose."
  },
  {
    pattern: /link-workspace-skills\.sh|publish-global-commands\.sh|deploy-all\.sh/,
    reason: "Guardia HAL: verifica di essere nel repository canonico fisico prima di lanciare script di pubblicazione."
  }
];

export default function (pi: ExtensionAPI) {
  pi.on("tool_call", async (event) => {
    if (isToolCallEventType("bash", event)) {
      const cmd = event.input.command ?? "";
      for (const rule of FORBIDDEN_BASH) {
        if (rule.pattern.test(cmd)) {
          return { block: true, reason: rule.reason };
        }
      }
    }
    return undefined;
  });
}
```

Da estendere solo dopo una prima prova, per esempio con un controllo che impedisca `write`/`edit` quando il percorso corrente non è un *worktree* creato per l'attività.

---

## 8. Come decidere con i numeri invece che con le impressioni

HAL possiede già gli strumenti per non basarsi sull'impressione "mi sembra più veloce". Si propone un piccolo esperimento controllato **di 5 giornate lavorative** (compatibile con la finestra di osservazione HT-101 di `make latency-budget`, prevista fino al **6 gennaio 2027**).

### 8.1 Disegno dell'esperimento

1. **Selezione compiti:** scegliere 12 compiti reali di sviluppo HAL di tre tipi diversi:
   - 4 compiti semplici (piccola correzione mirata, modifica a un test);
   - 4 compiti medi (aggiunta di una funzione o di un endpoint con test);
   - 4 compiti che richiedono orientamento nel canone (scelta della skill giusta e modifica conforme a `AGENTS.md`).
2. **Tre bracci a confronto** (stesso *worktree* iniziale pulito per ciascun giro, stesso modello di base dove possibile per isolare l'effetto dello strumento):
   - **B1 — Zed Agent** così come lavori oggi (baseline);
   - **B2 — Pi da terminale** dentro un *worktree* HAL, con `.pi/mcp.json` e `hal-guard.ts`;
   - **B3 — Pi dentro Zed via ACP** (`pi-acp`) sugli stessi compiti, per misurare quanto il ponte peggiora l'esperienza rispetto a Pi puro.
3. **Identità tracciate:** esportare `HAL_MCP_TRACE_ID` uguale per tutte le chiamate della singola prova e far passare i client MCP con header `X-HAL-Caller` distinti (`zed-agent`, `pi-cli`, `pi-acp`).

### 8.2 Metriche da raccogliere (una riga per prova in una tabella CSV/Markdown)

| Metrica | Dove leggerla | Perché conta |
|---|---|---|
| Token di input e output totali (e costo stimato in euro) | Statistiche di sessione del client / piattaforma modello | Verifica se il prompt più leggero riduce davvero la spesa |
| Tempo totale *wall-clock* e quota `s1` / `s2` / `tools` / `gap` | `make latency-budget` | Dice se Pi spende il tempo a pensare (`gap`), a chiamare modelli (`s2`) o a fare tool (`tools`) |
| Tasso di successo al primo colpo | Suite `python3 -m unittest` e `make test-unit` | Misura la qualità del risultato, non solo la velocità |
| Numero di interventi umani correttivi | Conteggio manuale | Un agente che costa poco ma richiede 10 correzioni costa tempo umano |
| Chiamate MCP errate o respinte (`proxy_deny`, `purpose` mancante) | `make mcp-report` filtrato per `caller` | Verifica se Pi rispetta davvero le regole di rete di HAL |
| Attriti dell'interfaccia (diff, file non salvati, conferme) | Annotazione qualitativa breve (0–3) | Specifico per valutare se `pi-acp` vale la pena rispetto al terminale puro |

### 8.3 Criteri di decisione (soglie proposte)

Pi merita di diventare un'opzione stabile se, rispetto a Zed Agent a parità di modello:

1. riduce di almeno il **20–25% il costo medio in token** oppure riduce in modo visibile il tempo `gap` senza peggiorare il tasso di successo;
2. mantiene un tasso di test verdi **non inferiore** alla baseline;
3. non richiede modifiche manuali per rispettare le regole S1 (zero chiamate dirette ai backend vietati, grazie anche a `hal-guard.ts`);
4. nel caso di uso via ACP, non perde più di una frazione contenuta dei vantaggi misurati da terminale.

---

## 9. Domande ancora aperte (da rispondere prima di scegliere)

Queste sono le incognite che possono spostare la decisione. Compilale nel file quando hai le risposte:

1. **Dove avviene il 70% del tuo lavoro attuale su HAL?**
   - [ ] Sul server via SSH / Remote Development da un altro computer
   - [ ] In locale con file sincronizzati
   - [ ] Direttamente sulla macchina che ospita `/var/www/hal_gateway`
   *Rilevanza:* se lavori via SSH verso `/var/www/hal_gateway`, bisogna verificare dove Zed avvia il processo `pi-acp` e se accede correttamente ai file remoti senza la delega del file system lato client.

2. **Quale modello paghi oggi per Zed Agent, e a che regime?**
   - Abbonamento fisso (es. piano Claude / ChatGPT), crediti a consumo, oppure provider tramite API?
   *Rilevanza:* il vantaggio economico di Pi è massimo quando può riusare un abbonamento che già possiedi o instradare i compiti semplici su modelli molto economici/locali. Se paghi già un piano flat in Zed che copre bene il tuo uso, il risparmio di token si traduce solo in velocità, non in fattura più bassa.

3. **Quanto è rigida la regola "non creare un runtime alternativo"?**
   - Va intesa come divieto assoluto di far ragionare Pi fuori da `SystemTwoEngine`, anche in una chat interattiva?
   - Oppure vale per i *servizi automatici* di HAL mentre per l'operatore umano (Zed o Pi che sia) è lecito scegliere il proprio client?
   *Rilevanza:* la risposta decide se l'architettura deve prevedere obbligatoriamente la delega `system2_chat` a ogni passo (più lenta, più fedele al canone) oppure se Pi può usare il proprio modello principale in modo esplicitamente autorizzato.

4. **Ti serve Pi per un motivo che Zed non risolve oggi?**
   - [ ] Costo / consumo di token troppo alto nelle sessioni Zed
   - [ ] Voglia di usare modelli locali o modelli non disponibili in Zed
   - [ ] Voglia di automatizzare task non interattivi (script, cron, CI GitHub Actions)
   - [ ] Curiosità tecnica / valutazione comparativa prima di investire ulteriormente in HAL

---

## 10. Piano d'azione consigliato per fasi (reversibile a ogni passo)

### Fase 0 — Prerequisiti e pulizia (30 minuti)
- Verificare che sul server sia installato Node.js e la CLI `pi`, e che `gh` sia autenticato se si vogliono usare operazioni GitHub.
- Avviare localmente `mcp_hal_gateway.py` (`make mcp-http`) verificando che risponda su `/health` e che `MCP_API_KEY` non sia quella predefinita `sk-local` se il bind non è solo loopback.
- Non toccare nulla in `agents/` e non rigenerare symlink.

### Fase 1 — Prova da terminale in sola lettura su un *worktree* (1 ora)
- Creare un *worktree* di prova con `bash agents/scripts/agent-worktree.sh new pi-eval` e avviare Pi da quella cartella.
- Lanciare Pi inizialmente con strumenti limitati in sola lettura (es. `pi --tools read,grep,find,ls`) e fare 5 domande di orientamento sul canone chiedendogli di consultare Laya via `router.py` o il MCP prima di proporre soluzioni.
- Verificare che carichi `AGENTS.md` e riconosca le skill in `.agents/skills/` e `~/.agents/skills/`.

### Fase 2 — Abilitazione scrittura protetta e MCP (mezza giornata)
- Inserire `.pi/mcp.json` (MCP `hal_gateway` con `exposure: deferred` e `X-HAL-Caller: pi`) e `.pi/extensions/hal-guard.ts`.
- Lasciare che modifichi codice **solo dentro il worktree `pi-eval`**, chiudendo ogni slice con `make test-unit` e `make ready-for-review`.

### Fase 3 — Prova dentro Zed via ACP (30 minuti, solo se la Fase 2 convince)
- In Zed: aprire il registro agenti (`zed: acp registry`) e installare **Pi Coding Agent**.
- Aprire una finestra di Zed il cui workspace è **la cartella del worktree** (non il checkout principale).
- Ripetere 3 dei compiti già provati da terminale e confrontare diff, permessi e stabilità del ponte.

### Fase 4 — Decisione documentata nel canone
- Se l'esperimento dà esiti positivi e si sceglie la convivenza, aggiungere ad `AGENTS.md` (fuori dai marcatori `hal-contract`) una breve sezione **"Integrazione Pi"** che fissi per iscritto: lavoro obbligatorio in *worktree*, gestione del modello rispetto a System 2, divieto di pubblicazione dei symlink fuori dal canonico, gate obbligatori.
- Se invece i numeri non mostrano vantaggi rispetto a Zed Agent, si disinstalla o si lascia inutilizzato senza aver lasciato debito tecnico nel canone: la reversibilità è totale.

---

## 11. Sintesi in dieci righe

1. Il repository su GitHub è `carlo-tara/HAL`; `/var/www/hal_gateway` è il suo percorso canonico e `hal_gateway` è anche il server MCP di sola lettura.
2. Pi non sostituisce HAL né il canone: sostituisce, solo nelle sessioni in cui lo scegli, il **ciclo operativo** dell'assistente di Zed.
3. Puoi continuare a usare la chat di Zed quando vuoi: non viene disattivata da Pi, e le due chat lavorano sugli stessi file ma non condividono la memoria della conversazione.
4. Puoi anche usare Pi **dentro** il pannello chat di Zed tramite ACP (`pi-acp`), ma quel ponte oggi non chiede permessi nell'interfaccia e ha limiti su file remoti e non salvati.
5. L'allineamento iniziale è sorprendentemente buono: `AGENTS.md` e le skill in `.agents/skills/` e `~/.agents/skills/` vengono letti da Pi senza duplicazioni.
6. Il punto critico vero è la coerenza con **System 2** e `LLM_EXTERNAL_MODE = 0`: far lavorare Pi direttamente su un modello esterno aggira `SystemTwoEngine`, cache L1 e policy S1/S2.
7. Sicurezza: Pi non chiede conferma e non è in sandbox. Mai lanciarlo sul main checkout o su un server pubblico senza *worktree*, estensione di guardia e (in caso di rete) contenitore isolato.
8. Non duplicare i comandi di `.zed/prompts/` copiandoli a mano: leggere il file canonico o generare wrapper automatici.
9. HAL ha già strumenti di telemetria (`make latency-budget`, `mcp-report`, `trace_id`, `eval-shadow`) per misurare il confronto Zed vs Pi su compiti reali prima di decidere, idealmente entro la finestra HT-101 del 6 gennaio 2027.
10. Raccomandazione netta: **prova in affiancamento (Fasi 0–2), poi valuta ACP in Zed (Fase 3) solo se i dati confermano vantaggi di costo o velocità.** Non bypassare SystemTwoEngine per default.

---

## Riferimenti principali

- Sito e documentazione di Pi: [pi.dev](https://pi.dev/)
- Documentazione Zed sugli agenti esterni e ACP: [Zed — External Agents](https://zed.dev/docs/ai/external-agents)
- Repository analizzato: [carlo-tara/HAL](https://github.com/carlo-tara/HAL) — in particolare `AGENTS.md`, `README.md`, `mcp_hal_gateway.py`, `Makefile`
