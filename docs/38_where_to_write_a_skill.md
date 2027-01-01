# 38 — Dove scrivere una skill: pesi, testo, registro o lezioni

Stato: **approvata** (HT-082, owner 2026-12-31). Fonte: articolo embedding.in del
2026-11-10 «A decision skill written into the weights in 3 milliseconds»
(testo locale: `.hal/adp-article.txt`), nota Sthiti del 2026-12, docs/35 §3.6.

## Cosa dimostra l'esperimento

Una policy di decisione vegaml (teacher calibrato, addestrato su 393 richieste
etichettate con due decisioni: quale tool serve + se la richiesta è pronta per
agire) è stata scritta nei pesi di Qwen3.5-0.8B con un solo solve a forma
chiusa (equazioni normali con penalità), senza discesa del gradiente.

- pronto-agire: 18% → 97,8%; scelta tool: 80% → 93,5%.
- costo: 262.000 pesi in un solo layer (matrice di uscita dell'MLP, layer 23
  su 24, 256 colonne di input su 3.584); solve 3 ms, run completo 87 s.
- confronto LoRA (rank 16 su tutti gli MLP, 60 passi): LoRA arriva a 100% su
  entrambe le decisioni, ma cambia 263 milioni di pesi, impiega 252 s e
  trapela nella chat ordinaria (risponde «no» a «suggerisci un nome per un
  gatto»). L'edit diretto risponde e poi prosegue come il modello originale.
- la protezione È il metodo: senza il termine C_SS sul testo da lasciare
  intatto (frasi ordinarie, resto del prompt, posizione dopo la risposta),
  lo stesso solve colpisce i target ma distrugge il modello (perplexity
  WikiText 31,7 → 1,2e11). Due guardie tengono onesto il risultato: dose
  scelta tra 0,5/1/1,5/2 su 40 righe tenute fuori dal solve; qualsiasi dose
  che muove il testo protetto oltre KL 0,03 viene rifiutata.
- il teacher calibrato serve alla confidenza, non alla correttezza: con
  etichette secche le risposte sono le stesse ma l'errore di calibrazione
  quasi raddoppia (0,25 contro 0,14 sulla domanda pronto-agire).
- un cambiamento casuale della stessa entità NON è innocuo: porta pronto-agire
  a 82% solo perché il modello è già sbilanciato su «no», e fa crollare
  ARC-Easy da 70,5% a 52,5%; l'edit risolto lascia ARC invariata.

## I paletti dichiarati (leggere prima di entusiasmarsi)

1. L'edit «accende» in modo affidabile solo sul formato di prompt su cui è
   stato risolto: riformulando la domanda, 5 risposte corrette su 11 (il
   modello non modificato faceva 8 su 11; LoRA 9).
2. Un solo task, un modello piccolo, set di test piccoli; lo stacking di
   molti edit (dove lavori precedenti vedevano accumulare forgetting) non è
   stato testato.
3. Si applica a decisioni, non a comportamenti: la stessa classe di edit sui
   cicli di ragionamento in tracce di matematica lunghe non li muove.

## Nota Sthiti (dicembre 2026) — distinzione che nel canone va rispettata

L'edit sopra CAMBIA i pesi: una skill di decisione fissa, scritta in un layer
da un singolo solve, annullata ripristinando quel layer. Sthiti NON cambia
pesi: addestra un modello congelato con lezioni piccole che agiscono dentro il
forward pass, ciascuna verificata su domande mai viste prima di essere tenuta
e rimovibile singolarmente. Sono due destinationi diverse della stessa
domanda («dove metto questa conoscenza?»): non vanno confuse.

## Tassonomia: quattro destinazioni, quattro criteri

| Destinazione                              | Quando                                                                                                                                       | Reversibilità           | Costo di cambio                                 |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------- | ----------------------------------------------- |
| **Pesi (bake)**                           | decisione stabile e ripetuta, teacher calibrato già pronto, formato prompt congelato, serve latenza minima o shipping come solo file-modello | ripristino del layer    | ms per re-solve, ma serve eval gate             |
| **Skill (testo markdown)**                | guida di comportamento o ragionamento, serve spiegare il perché, formati variabili, più modelli, revisione umana del testo                   | edit del file           | zero runtime, ma costo contesto a ogni chiamata |
| **Registro/policy (JSON + gate)**         | decisione con effetti esterni, soglie e bande, audit obbligatorio, nessuna modifica del modello                                              | edit del registro       | zero, verificato dai gate                       |
| **Sthiti (lezioni su modello congelato)** | fatti/lezioni piccole, verifica indipendente per lezione, rimozione singola                                                                  | rimozione della lezione | CPU/fit locale                                  |

## Regola di scelta (checklist)

1. La decisione ha effetti esterni o requisiti di audit? → registro (bande,
   proxy_deny, gate). Mai nei pesi ciò che un gate deve poter rifiutare.
2. Serve spiegare il perché o coordinare comportamenti lunghi? → skill (testo).
3. È una decisione stretta (quale tool, pronto-agire), con teacher calibrato
   e formato prompt stabile? → pesi (bake), con le guardie dell'articolo:
   protezione C_SS, dose validata su holdout, rifiuto KL > 0,03.
4. Sono fatti piccoli che devono essere verificati e rimossi uno a uno senza
   toccare i pesi? → sthiti.

## Allineamento con lo stack HAL

- laya (System 1) = il modello da eventualmente bakkare; oggi l'artifact è
  multilingue e l'health riporta `model: "multilingual"`. Il paletto 1
  (formato) è il motivo per cui un bake va rifatto/riverificato a ogni
  cambio di formato prompt o artifact: il gate HT-077 (`make check-laya-bake`)
  e la misura `scripts/gate_score.py` esistono per questo.
- vegaml = il classe di teacher calibrato usato nell'articolo (un head per
  domanda su reader congelato). I margini k-aware e le bande laya_gate sono
  l'equivalente «registro» della stessa policy: prima di un bake, la domanda
  è se bastano le bande.
- sthiti = la riga 4 della tabella (fatti nei pesi? no: lezioni su modello
  congelato, HT-072 ha appena deciso di adottarlo e calibrarlo).
- skills/embedded skills = riga 2; la regola L0/L1/L2 del canone non cambia.
- registro (`docs/mcp-endpoints.json`, proxy_deny) = riga 3.
- il modello di interfaccia (`SystemTwoEngine.ACTIVE_MODEL_NAME`) è una voce di
  registro/policy (riga 3): un solo valore, la cui modifica è una transazione
  con gate (`make eval-shadow` verde nello stesso commit), mai una fork di
  runtime. dal 2027-01-02 il valore è «Qwen 3.8 Flash» (prima Gemini 3.5
  Flash-Lite, allineato al modello reale di Zed per il pilota Pi,
  benchmark/pi/); verso Pi serve la forma `<provider>/<id>`
  (`orcarouter/qwen/qwen3.8-flash`) e la display key coerente in
  `MODEL_CAPABILITIES` — la triade `ACTIVE_MODEL_NAME`/`defaults.model`/
  `expected_model` va mossa nella stessa transazione (guardia `pi_run.py doctor`).

## Cosa NON fare adesso

- Nessun bake di laya prima che T-7C15E (tool laya_bake_*) sia consegnato in
  hal_system1 e che l'eval gate HT-077 sia verde (HT-081 è a valle).
- Nessuna promessa di stacking di edit (non testato).
- Nessun bake di comportamenti (il paper dice: non si applica).
- Nessuna confusione Sthiti/bake nei testi di skill (la nota di dicembre).

## Prossimi passi (dopo approvazione)

1. Rimpiazzare questo frontmatter DRAFT con versione stabile; aggiornare
   la tabella di AGENTS.md (riga System 1) con il puntatore a questo doc.
2. Aggiungere in `agents/project-skills/laya/SKILL.md` una riga §Bake che
   rimanda qui (bump + CHANGELOG, toth rigenerato nello stesso commit).
3. Chiudere HT-082 nel ToDo.
