# Osservazioni consolidate — HAL

> GENERATA da `learn_consolidate.py` su `session-learnings.md` · 2026-12-30 16:16 UTC — non editare a
> mano: la fonte è il registro; rigenerare con `/learn !` o CLI.

| id | credenza | prove | P | ultimo |
| -- | -------- | ----- | - | ------ |
| OBS-001 | **SL-1212-01 · Il repo è un hub: thread di default, cartella solo per ciò che è pubblico o long-lived** stato:canone sev:P2 [harness] [hub] — natura del progetto (promozione pubblica + progetti personali/analisi) e convenzione thread-vs-cartella per gli agenti fissate in `AGENTS.md` § Che cos'è questo progetto, `docs/operativo.md` § Ambito di un'iniziativa e `ToDo.md` (intestazione). Criterio di graduazione visibile: `aq/` (cartella, CHANGELOG, test, make target). | 1 | — | 2026-12-12 |
| OBS-002 | **SL-1212-02 · read_file rifiuta path fuori progetto: canoni HAL via skill_read o terminal** stato:canone sev:P3 [harness] [zed] — in sessione `/learn !` il `read_file` di `/var/www/hal_gateway/agents/a-agentzero/learn/SKILL.md` è fallito («not in the project»); funzionano MCP `skill_read` (SKILL.md e reference con `file=`) e `terminal` con `cat`. Consolidato in `docs/operativo.md` § Lettura dei canoni HAL fuori radice (livello progetto). Se il pattern si ripete su ≥2 sessioni, promoverlo in `tool-pitfalls.md` del canone via sessione sul gateway (da qui: mai scrivere in `hal_gateway`). | 1 | — | 2026-12-12 |
| OBS-003 | **SL-1221-01 · La review a sei lenti oracolo (impersonate) su PED e sito converge: il cuore passa, il measurement boccia** stato:canone sev:P1 [seo-content] — Rumelt/Kalbach/Gold/Kim/Martin/Perri applicati ai 14 articoli e alle 5 pagine: diagnosi→mandato promosso da tutte le lenti; criticità unanimi su misura (nessun lead event definito, mailto nudo, `[dato da raccogliere]` senza owner) e IA interna (numeri di backlog come indirizzi). Consolidato: PED — Ordine di lettura (journey), H2 diagnosi art. 7 e trade-off art. 8, hard rule Cadenza CTA, bozza blocco 16, raise in 17/18, criterio Qualifica conversazioni, Ondata 1 1·2·4 come discovery, Prossimi passi 6–8; sito — «Per chi non è» in home, sezione «Come si vive, in pratica» (primo trimestre) in approccio, FAQ «Quanto costa» in carlo (+FAQPage sync e fix @id), esito dichiarato nella mappa in contatto. | 1 | — | 2026-12-21 |
| OBS-004 | **SL-1221-02 · Lente Gold rinviata su indicazione utente: azioni di misura e prove in ToDo, non applicate** stato:aperta sev:P1 [seo-content] — al /learn ! del 2026-12-21 l'utente chiede di tralasciare la lente evidence/data: restano aperti in ToDo.md — piano raccolta `[dato da raccogliere]`, lead event + attribuzione articolo→conversazione, prova on-page per il «dopo» di home e sostenibilità, bozza item 6, pezzi outreach/beta 19–20·23–24. | 1 | — | 2026-12-21 |
| OBS-005 | **SL-1221-03 · read_file può restituire contenuto «ripulito»/fantasma su file grandi: ancore edit solo da grep/sed su disco** stato:aperta sev:P2 [harness] [zed] [pitfall] — in sessione la stessa riga di `docs/carlo/ped-proposta.md` è cambiata tra letture (titoli di articoli mai presenti nel file, scalette diverse): gli edit falliti lo hanno dimostrato. Procedura consolidata: prima di ogni edit_file su quel documento, verificare l'anchor esatto con `sed -n 'X,Yp'` o `grep -n`; mai fidarsi di anteprime troncate dal tool. | 1 | — | 2026-12-21 |
| OBS-006 | **SL-1221-04 · Le decisioni del 2026-12-21 sull'audit oracoli: pubblicare tutto il PED insieme, qualifica solo interna, attribuzione ?ref + calendario** stato:canone sev:P1 [seo-content] — superano la discovery a ondate di SL-1221-01: i 15 pezzi escono insieme come base organica e rete ipertestuale (link `/blog/<slug>/` con titolo come anchor, niente numerazione di lettura online). Criterio qualifica conversazioni: telemetria interna, mai sul sito. Attribuzione: `?ref=<slug>` nei link CTA-A (10, 17, promossi 5 e 11), JS in `/contatto/` che lo inietta nel mailto e nel pulsante prenota (BOOKING_URL da configurare; vuoto = pulsante nascosto). Mini-calcolatori JS (7, 8, 11, 12): input solo dell'utente, calcolo nel browser, nessun benchmark precaricato — coerente con l'anti-fuffa. Umami cookieless: consigliato, in valutazione (ToDo). | 1 | — | 2026-12-21 |
| OBS-007 | **SL-1221-05 · Lente Gold riaperta con sole fonti primarie verificate: motore di ricerca via fetch/playwright inaffidabile, funziona curl diretto su istat.it + pdftotext** stato:canone sev:P2 [seo-content][harness] — consolidate in `docs/carlo/ped-fonti-gold.md`: ISTAT Impresa e ICT 2024/2025 (verificati il 2026-12-21 (AI 5,0→8,2→16,4%; gap 37 punti; competenze frenano ~60%) per art. 9/17/18; Gartner 30% GenAI abbandonati (2024) e MIT NANDA 95% pilot senza P&L (2025) per art. 5/18. Bain 3%, HBR meetings, Ahrefs, Gallup e la survey ISTAT pratiche di gestione NON risaliti in sessione (bot-block): elencati come candidati da verificare, vietato citarli. Il 70%-strategie-falliscono è statisticamente orfano: escluso esplicitamente. Procedura: per fonti su istat.it/MDN/PDF pubblici usare terminal curl (IP locale) + pdftotext, non il tool fetch che passa da un proxy che rompe le query. | 1 | — | 2026-12-21 |
| OBS-008 | **SL-1221-06 · Canale esterno completamente interrotto il 2026-12-22: i cinque nuovi topic restano candidati, non numeri** stato:aperta sev:P2 [harness][seo-content] — fetch, curl e playwright vengono tutti riscritti verso URL proxy con firma non valida (403 SignatureDoesNotMatch), a differenza del 2026-12-21 in cui curl+pdftotext su istat.it funzionava. Sostenibilità (CSRD/Eurostat SDG/Oxford/CDP/BES), strategia (WMS/ISTAT pratiche), esecuzione (HBR/PMI/HBS), output-outcome (ProductFocus/DORA), agility (BCG/State of Agile) + Bain/Gartner-17/Ahrefs/Gallup: mappati in `docs/carlo/ped-fonti-gold.md` con URL primario, cifra attesa e pezzo destinazione. Alla prima sessione con rete funzionante: verifica in un'ora con curl+pdftotext e spostamento nel blocco "verificate"; nel frattempo nessun numero di questi topic entra negli articoli. | 1 | — | 2026-12-21 |
| OBS-009 | **SL-1221-07 · Calendly è lo strumento di prenotazione: catena ?ref→utm_source chiusa, CTA-A consolidata su 5·10·11·17** stato:canone sev:P2 [seo-content] — 2026-12-22: l'utente dichiara Calendly come booking tool; script `/contatto/` aggiornate (ref dell'articolo → utm_source + utm_medium=ped sull'URL dell'evento Calendly; mailto con [slug] nell'oggetto; pulsante Prenota nascosto finché BOOKING_URL è vuoto). Definito il lead event nel documento: conferma Calendly o mailto col ref, un registro interno a righe (data, slug, canale, esito) — niente dashboard finché il registro manuale regge. CTA-A verificata su articoli 5, 10, 11, 17 (righe CTA con ref dedicati). Manca solo l'handle dell'evento Calendly (ToDo P1). | 1 | — | 2026-12-21 |
| OBS-010 | **SL-1221-08 · Nomenclatura servizi: «sessione di chiarezza» → «sessione di diagnosi»; la call gratuita resta «call di ascolto»** stato:canone sev:P2 [seo-content] — 2026-12-22: l'utente boccia «sessione di chiarezza» (suona male in italiano). Rinominato il servizio d'ingresso in «sessione di diagnosi», che è la parola già dominante nel posizionamento (art. 2, raise di 17, «diagnosi prima della roadmap»): unifica PED (4 righe CTA-A «sessione di analisi», calendario Launch, item 23) e sito (approccio, FAQ carlo + JSON-LD, contatto); il bottone Calendly diventa «Prenota la call di ascolto», nome che la FAQ già dava alla prima call gratuita. «Chiarezza» resta solo come sostantivo generico nel copy. Regola: ogni servizio nominato deve usare la stessa parola che gli articoli promettono. | 1 | — | 2026-12-21 |
| OBS-011 | **SL-1221-09 · Booking: Proton Calendar al posto di Calendly; l'attribuzione torna tutta sulla mail** stato:canone sev:P2 [seo-content] — 2026-12-22: l'utente sceglie Proton Calendar (ecosistema già in uso). Proton condivide le disponibilità in sola lettura ma non produce report/UTM: rimossa l'iniezione utm_source dallo script /contatto/, il pulsante diventa «Vedi le disponibilità», il lead event è la mail con [slug] in oggetto (o call fissata dopo disponibilità). Registro interno a righe, niente dashboard. Non verificabile in sessione (rete in 403): se Proton aggiunge slot di prenotazione diretti, aggiornare il commento dello script — la variabile BOOKING_URL resta il punto unico. | 1 | — | 2026-12-21 |
| OBS-012 | **SL-1230-01 · Omnibus (Dir. UE 2026/470) sposta il territorio ESG: hook = filiera, non legge** stato:canone sev:P1 [esg][seo-content] — dal 1/1/2027 l'obbligo di rendicontazione vale solo per imprese >1.000 dipendenti e >450 mln €; le PMI escono dall'obbligo e per le «imprese protette» di filiera lo standard volontario VSME fissa il tetto alle richieste dei grandi. Consolidato 2026-12-30 in: `docs/carlo/posizionamento.md` §8.1 (fatti, quattro conseguenze sulla domanda, posizionamento offerta, hook, falsificatore 90g), `docs/carlo/sinergie/ecomate.md` (aggiornamento + target/test), `carlogandolfo_it/sostenibilita/` (hero, nuova sezione domanda 2027, callout partner, meta). Satellite: headline e bio intoccati. Cifre da segnalazione utente 2026-12-29, da validare in GUUE (EUR-Lex irraggiungibile in sessione; voce ToDo aperta). | 1 | — | 2026-12-30 |
| OBS-013 | **SL-1230-02 · Seconda osservazione read_file disallineato dal disco (ref SL-1221-03)** stato:aperta sev:P2 [harness][zed][pitfall] — `read_file` su `docs/carlo/posizionamento.md` ha restituito una revisione diversa da quella su disco (numerazione sezioni, §8 Territori con righe inesistenti): il primo batch `edit_file` fallito con àncore incoerenti col file reale. Rimedio riuscito: ricostruire TUTTE le àncore via terminal (`cat -n`/`grep`) prima di ogni batch, mai fidarsi della finestra di `read_file`. Due osservazioni nel repo (2026-12-21, 2026-12-30): candidato per tool-pitfalls HAL §Strumenti: risultati replay/stale — serve la seconda sessione/progetto per promuovere. | 1 | — | 2026-12-30 |
| OBS-014 | **SL-1230-03 · Subrepo ignorato fuori dall'indice file-tools: siti in editing via python one-shot** stato:canone sev:P3 [harness][zed][site] — `carlogandolfo_it/` è gitignored nel hub e repo git autonomo: `edit_file`/`write_file` rispondono «path not found» (relativo e assoluto) mentre `read_file`/`cat` leggono. Procedura validata 2026-12-30 (fix `/sostenibilita/`): script python one-shot in `scripts/` con àncore per pattern + `assert count==1` + `.bak`, verifica `git -C carlogandolfo_it diff` + parser HTML; rendering locale con `playwright_navigate serve` e `http.server --bind 127.0.0.1 --directory`, URL con `index.html` esplicito (cartella con slash finale → 404, 1ª osservazione [zed]). Consolidato in `docs/operativo.md` § Editing markdown in questo repo. | 1 | — | 2026-12-30 |
| OBS-015 | **SL-1230-04 · Recurrence: esito edit_file ≠ contenuto applicato; reflow prettier su batch fallito** stato:canone sev:P4 [harness][zed] — batch di 5 edit con index 0 fallito: i 4 precedenti restano applicati (non-atomicità, già in canone HAL); il diff «riuscito» di 124 righe era SOLO reflow del formatter (`git diff -w` 24/24 cosmetico, contenuto integro). Riconferma: verificare ogni scrittura con grep del token voluto + `git diff -w`, mai con l'esito del tool. | 1 | — | 2026-12-30 |
| OBS-016 | **SL-1230-05 · Recurrence (cross-tool): producer→consumer nella stessa risposta esegue lo script vecchio** stato:canone sev:P4 [harness][zed][pitfall] — `write_file` v2 + `terminal python3 script` nello stesso batch parallelo: il terminale ha eseguito la v1 ancora su disco (assert «2 found» bug già corretto in v2). Riconferma la regola di canone HAL: catena A-produce→B-consuma = risposte separate, sempre. | 1 | — | 2026-12-30 |
| OBS-017 | **SL-1230-06 · Hub che è repo git: riga «Versionamento» di harness L2 obsoleta** stato:canone sev:P3 [harness] — la skill registrava «**non** è un repository git» (2026-09-15); `git rev-parse --show-toplevel` = `/var/www/carlogandolfo`, commit fino a `0fa661c` (verifica 2026-12-30). Corretto in `harness-carlogandolfo` 1.0.3: riga riscritta + nota sul subrepo `carlogandolfo_it/`. | 1 | — | 2026-12-30 |
| OBS-018 | **SL-1230-07 · Errore di rete transitorio ≠ autenticazione rotta** stato:canone sev:P3 [harness][pitfall] — clone GitHub con `GnuTLS recv error (-110)` e `gh auth status` «Failed to log in» ma `gh api user` OK e host raggiungibili: il token è valido, la rete è instabile. Mai dichiarare «GitHub irraggiungibile» senza preflight (`curl -sI https://api.github.com` + `gh api user`); riprovare dopo pochi secondi. Appreso da sessione `/learn` omnibus-esg del 2026-12-30. [learn:safe] | 1 | — | 2026-12-30 |
| OBS-019 | **SL-1230-08 · PR fantasma: chiusa ≠ merged, il contenuto può arrivare da altro head** stato:canone sev:P3 [harness][git] — PR(draft, head `__verify_noop__`) ancora aperta a contenuto già mergiato via PRda branch diverso. Verificare l'integrazione con l'equivalenza di tree (`git rev-parse main^{tree}` vs head), non con l'etichetta della PR; `delete_branch_on_merge` off lascia i branch sul remote anche dopo il merge. Appreso da sessione `/learn` omnibus-esg del 2026-12-30. [learn:safe] | 1 | — | 2026-12-30 |
| OBS-020 | **SL-1230-09 · Branch-spazzatura delle runs di verifica** stato:canone sev:P3 [harness][git] — `__verify_noop*`, `__stop__`, `copy/precisazioni-casi-2..8`: duplicati lasciati da retry automatici di push. Regola: le runs di verifica/strumentazione non creano ref nei repo condivisi; cleanup = controllare le head ref delle PR aperte prima di cancellare, `git push --delete`, poi `fetch --prune`. Appreso da sessione `/learn` omnibus-esg del 2026-12-30. [learn:safe] | 1 | — | 2026-12-30 |
| OBS-021 | **SL-1230-10 · Cherry-pick vuoto = fix già integrato; clonazioni vecchie ingannano** stato:canone sev:P3 [harness][git] — i due fix mobile (griglia hero, menu mobile) risultavano «non integrati» su un clone vecchio in `~/tmp`: in `main` c'erano già, e il working tree andava verificato con grep sul file, non sul messaggio del commit. Regola: `fetch`/refresh dei cloni prima di operazioni su branch datati; il sito non ha CI, il deploy è rebuild locale dell'immagine Docker. Appreso da sessione `/learn` omnibus-esg del 2026-12-30. [learn:safe] | 1 | — | 2026-12-30 |

## OBS-001 · Progetto

- **Credenza:** **SL-1212-01 · Il repo è un hub: thread di default, cartella solo per ciò che è pubblico o long-lived** stato:canone sev:P2 [harness] [hub] — natura del progetto (promozione pubblica + progetti personali/analisi) e convenzione thread-vs-cartella per gli agenti fissate in `AGENTS.md` § Che cos'è questo progetto, `docs/operativo.md` § Ambito di un'iniziativa e `ToDo.md` (intestazione). Criterio di graduazione visibile: `aq/` (cartella, CHANGELOG, test, make target).
- **Prove:** 1
- **Fonti:** hub-thread-convenzioni
- **Tag:** —
- **Cycle:** prima 2026-12-12 · ultimo 2026-12-12

## OBS-002 · Progetto

- **Credenza:** **SL-1212-02 · read_file rifiuta path fuori progetto: canoni HAL via skill_read o terminal** stato:canone sev:P3 [harness] [zed] — in sessione `/learn !` il `read_file` di `/var/www/hal_gateway/agents/a-agentzero/learn/SKILL.md` è fallito («not in the project»); funzionano MCP `skill_read` (SKILL.md e reference con `file=`) e `terminal` con `cat`. Consolidato in `docs/operativo.md` § Lettura dei canoni HAL fuori radice (livello progetto). Se il pattern si ripete su ≥2 sessioni, promoverlo in `tool-pitfalls.md` del canone via sessione sul gateway (da qui: mai scrivere in `hal_gateway`).
- **Prove:** 1
- **Fonti:** hub-thread-convenzioni
- **Tag:** —
- **Cycle:** prima 2026-12-12 · ultimo 2026-12-12

## OBS-003 · Progetto

- **Credenza:** **SL-1221-01 · La review a sei lenti oracolo (impersonate) su PED e sito converge: il cuore passa, il measurement boccia** stato:canone sev:P1 [seo-content] — Rumelt/Kalbach/Gold/Kim/Martin/Perri applicati ai 14 articoli e alle 5 pagine: diagnosi→mandato promosso da tutte le lenti; criticità unanimi su misura (nessun lead event definito, mailto nudo, `[dato da raccogliere]` senza owner) e IA interna (numeri di backlog come indirizzi). Consolidato: PED — Ordine di lettura (journey), H2 diagnosi art. 7 e trade-off art. 8, hard rule Cadenza CTA, bozza blocco 16, raise in 17/18, criterio Qualifica conversazioni, Ondata 1 1·2·4 come discovery, Prossimi passi 6–8; sito — «Per chi non è» in home, sezione «Come si vive, in pratica» (primo trimestre) in approccio, FAQ «Quanto costa» in carlo (+FAQPage sync e fix @id), esito dichiarato nella mappa in contatto.
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-004 · Progetto

- **Credenza:** **SL-1221-02 · Lente Gold rinviata su indicazione utente: azioni di misura e prove in ToDo, non applicate** stato:aperta sev:P1 [seo-content] — al /learn ! del 2026-12-21 l'utente chiede di tralasciare la lente evidence/data: restano aperti in ToDo.md — piano raccolta `[dato da raccogliere]`, lead event + attribuzione articolo→conversazione, prova on-page per il «dopo» di home e sostenibilità, bozza item 6, pezzi outreach/beta 19–20·23–24.
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-005 · Progetto

- **Credenza:** **SL-1221-03 · read_file può restituire contenuto «ripulito»/fantasma su file grandi: ancore edit solo da grep/sed su disco** stato:aperta sev:P2 [harness] [zed] [pitfall] — in sessione la stessa riga di `docs/carlo/ped-proposta.md` è cambiata tra letture (titoli di articoli mai presenti nel file, scalette diverse): gli edit falliti lo hanno dimostrato. Procedura consolidata: prima di ogni edit_file su quel documento, verificare l'anchor esatto con `sed -n 'X,Yp'` o `grep -n`; mai fidarsi di anteprime troncate dal tool.
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-006 · Progetto

- **Credenza:** **SL-1221-04 · Le decisioni del 2026-12-21 sull'audit oracoli: pubblicare tutto il PED insieme, qualifica solo interna, attribuzione ?ref + calendario** stato:canone sev:P1 [seo-content] — superano la discovery a ondate di SL-1221-01: i 15 pezzi escono insieme come base organica e rete ipertestuale (link `/blog/<slug>/` con titolo come anchor, niente numerazione di lettura online). Criterio qualifica conversazioni: telemetria interna, mai sul sito. Attribuzione: `?ref=<slug>` nei link CTA-A (10, 17, promossi 5 e 11), JS in `/contatto/` che lo inietta nel mailto e nel pulsante prenota (BOOKING_URL da configurare; vuoto = pulsante nascosto). Mini-calcolatori JS (7, 8, 11, 12): input solo dell'utente, calcolo nel browser, nessun benchmark precaricato — coerente con l'anti-fuffa. Umami cookieless: consigliato, in valutazione (ToDo).
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-007 · Progetto

- **Credenza:** **SL-1221-05 · Lente Gold riaperta con sole fonti primarie verificate: motore di ricerca via fetch/playwright inaffidabile, funziona curl diretto su istat.it + pdftotext** stato:canone sev:P2 [seo-content][harness] — consolidate in `docs/carlo/ped-fonti-gold.md`: ISTAT Impresa e ICT 2024/2025 (verificati il 2026-12-21 (AI 5,0→8,2→16,4%; gap 37 punti; competenze frenano ~60%) per art. 9/17/18; Gartner 30% GenAI abbandonati (2024) e MIT NANDA 95% pilot senza P&L (2025) per art. 5/18. Bain 3%, HBR meetings, Ahrefs, Gallup e la survey ISTAT pratiche di gestione NON risaliti in sessione (bot-block): elencati come candidati da verificare, vietato citarli. Il 70%-strategie-falliscono è statisticamente orfano: escluso esplicitamente. Procedura: per fonti su istat.it/MDN/PDF pubblici usare terminal curl (IP locale) + pdftotext, non il tool fetch che passa da un proxy che rompe le query.
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-008 · Progetto

- **Credenza:** **SL-1221-06 · Canale esterno completamente interrotto il 2026-12-22: i cinque nuovi topic restano candidati, non numeri** stato:aperta sev:P2 [harness][seo-content] — fetch, curl e playwright vengono tutti riscritti verso URL proxy con firma non valida (403 SignatureDoesNotMatch), a differenza del 2026-12-21 in cui curl+pdftotext su istat.it funzionava. Sostenibilità (CSRD/Eurostat SDG/Oxford/CDP/BES), strategia (WMS/ISTAT pratiche), esecuzione (HBR/PMI/HBS), output-outcome (ProductFocus/DORA), agility (BCG/State of Agile) + Bain/Gartner-17/Ahrefs/Gallup: mappati in `docs/carlo/ped-fonti-gold.md` con URL primario, cifra attesa e pezzo destinazione. Alla prima sessione con rete funzionante: verifica in un'ora con curl+pdftotext e spostamento nel blocco "verificate"; nel frattempo nessun numero di questi topic entra negli articoli.
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-009 · Progetto

- **Credenza:** **SL-1221-07 · Calendly è lo strumento di prenotazione: catena ?ref→utm_source chiusa, CTA-A consolidata su 5·10·11·17** stato:canone sev:P2 [seo-content] — 2026-12-22: l'utente dichiara Calendly come booking tool; script `/contatto/` aggiornate (ref dell'articolo → utm_source + utm_medium=ped sull'URL dell'evento Calendly; mailto con [slug] nell'oggetto; pulsante Prenota nascosto finché BOOKING_URL è vuoto). Definito il lead event nel documento: conferma Calendly o mailto col ref, un registro interno a righe (data, slug, canale, esito) — niente dashboard finché il registro manuale regge. CTA-A verificata su articoli 5, 10, 11, 17 (righe CTA con ref dedicati). Manca solo l'handle dell'evento Calendly (ToDo P1).
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-010 · Progetto

- **Credenza:** **SL-1221-08 · Nomenclatura servizi: «sessione di chiarezza» → «sessione di diagnosi»; la call gratuita resta «call di ascolto»** stato:canone sev:P2 [seo-content] — 2026-12-22: l'utente boccia «sessione di chiarezza» (suona male in italiano). Rinominato il servizio d'ingresso in «sessione di diagnosi», che è la parola già dominante nel posizionamento (art. 2, raise di 17, «diagnosi prima della roadmap»): unifica PED (4 righe CTA-A «sessione di analisi», calendario Launch, item 23) e sito (approccio, FAQ carlo + JSON-LD, contatto); il bottone Calendly diventa «Prenota la call di ascolto», nome che la FAQ già dava alla prima call gratuita. «Chiarezza» resta solo come sostantivo generico nel copy. Regola: ogni servizio nominato deve usare la stessa parola che gli articoli promettono.
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-011 · Progetto

- **Credenza:** **SL-1221-09 · Booking: Proton Calendar al posto di Calendly; l'attribuzione torna tutta sulla mail** stato:canone sev:P2 [seo-content] — 2026-12-22: l'utente sceglie Proton Calendar (ecosistema già in uso). Proton condivide le disponibilità in sola lettura ma non produce report/UTM: rimossa l'iniezione utm_source dallo script /contatto/, il pulsante diventa «Vedi le disponibilità», il lead event è la mail con [slug] in oggetto (o call fissata dopo disponibilità). Registro interno a righe, niente dashboard. Non verificabile in sessione (rete in 403): se Proton aggiunge slot di prenotazione diretti, aggiornare il commento dello script — la variabile BOOKING_URL resta il punto unico.
- **Prove:** 1
- **Fonti:** oracoli-ped-sito
- **Tag:** —
- **Cycle:** prima 2026-12-21 · ultimo 2026-12-21

## OBS-012 · Progetto

- **Credenza:** **SL-1230-01 · Omnibus (Dir. UE 2026/470) sposta il territorio ESG: hook = filiera, non legge** stato:canone sev:P1 [esg][seo-content] — dal 1/1/2027 l'obbligo di rendicontazione vale solo per imprese >1.000 dipendenti e >450 mln €; le PMI escono dall'obbligo e per le «imprese protette» di filiera lo standard volontario VSME fissa il tetto alle richieste dei grandi. Consolidato 2026-12-30 in: `docs/carlo/posizionamento.md` §8.1 (fatti, quattro conseguenze sulla domanda, posizionamento offerta, hook, falsificatore 90g), `docs/carlo/sinergie/ecomate.md` (aggiornamento + target/test), `carlogandolfo_it/sostenibilita/` (hero, nuova sezione domanda 2027, callout partner, meta). Satellite: headline e bio intoccati. Cifre da segnalazione utente 2026-12-29, da validare in GUUE (EUR-Lex irraggiungibile in sessione; voce ToDo aperta).
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-013 · Progetto

- **Credenza:** **SL-1230-02 · Seconda osservazione read_file disallineato dal disco (ref SL-1221-03)** stato:aperta sev:P2 [harness][zed][pitfall] — `read_file` su `docs/carlo/posizionamento.md` ha restituito una revisione diversa da quella su disco (numerazione sezioni, §8 Territori con righe inesistenti): il primo batch `edit_file` fallito con àncore incoerenti col file reale. Rimedio riuscito: ricostruire TUTTE le àncore via terminal (`cat -n`/`grep`) prima di ogni batch, mai fidarsi della finestra di `read_file`. Due osservazioni nel repo (2026-12-21, 2026-12-30): candidato per tool-pitfalls HAL §Strumenti: risultati replay/stale — serve la seconda sessione/progetto per promuovere.
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-014 · Progetto

- **Credenza:** **SL-1230-03 · Subrepo ignorato fuori dall'indice file-tools: siti in editing via python one-shot** stato:canone sev:P3 [harness][zed][site] — `carlogandolfo_it/` è gitignored nel hub e repo git autonomo: `edit_file`/`write_file` rispondono «path not found» (relativo e assoluto) mentre `read_file`/`cat` leggono. Procedura validata 2026-12-30 (fix `/sostenibilita/`): script python one-shot in `scripts/` con àncore per pattern + `assert count==1` + `.bak`, verifica `git -C carlogandolfo_it diff` + parser HTML; rendering locale con `playwright_navigate serve` e `http.server --bind 127.0.0.1 --directory`, URL con `index.html` esplicito (cartella con slash finale → 404, 1ª osservazione [zed]). Consolidato in `docs/operativo.md` § Editing markdown in questo repo.
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-015 · Progetto

- **Credenza:** **SL-1230-04 · Recurrence: esito edit_file ≠ contenuto applicato; reflow prettier su batch fallito** stato:canone sev:P4 [harness][zed] — batch di 5 edit con index 0 fallito: i 4 precedenti restano applicati (non-atomicità, già in canone HAL); il diff «riuscito» di 124 righe era SOLO reflow del formatter (`git diff -w` 24/24 cosmetico, contenuto integro). Riconferma: verificare ogni scrittura con grep del token voluto + `git diff -w`, mai con l'esito del tool.
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-016 · Progetto

- **Credenza:** **SL-1230-05 · Recurrence (cross-tool): producer→consumer nella stessa risposta esegue lo script vecchio** stato:canone sev:P4 [harness][zed][pitfall] — `write_file` v2 + `terminal python3 script` nello stesso batch parallelo: il terminale ha eseguito la v1 ancora su disco (assert «2 found» bug già corretto in v2). Riconferma la regola di canone HAL: catena A-produce→B-consuma = risposte separate, sempre.
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-017 · Progetto

- **Credenza:** **SL-1230-06 · Hub che è repo git: riga «Versionamento» di harness L2 obsoleta** stato:canone sev:P3 [harness] — la skill registrava «**non** è un repository git» (2026-09-15); `git rev-parse --show-toplevel` = `/var/www/carlogandolfo`, commit fino a `0fa661c` (verifica 2026-12-30). Corretto in `harness-carlogandolfo` 1.0.3: riga riscritta + nota sul subrepo `carlogandolfo_it/`.
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-018 · Progetto

- **Credenza:** **SL-1230-07 · Errore di rete transitorio ≠ autenticazione rotta** stato:canone sev:P3 [harness][pitfall] — clone GitHub con `GnuTLS recv error (-110)` e `gh auth status` «Failed to log in» ma `gh api user` OK e host raggiungibili: il token è valido, la rete è instabile. Mai dichiarare «GitHub irraggiungibile» senza preflight (`curl -sI https://api.github.com` + `gh api user`); riprovare dopo pochi secondi. Appreso da sessione `/learn` omnibus-esg del 2026-12-30. [learn:safe]
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-019 · Progetto

- **Credenza:** **SL-1230-08 · PR fantasma: chiusa ≠ merged, il contenuto può arrivare da altro head** stato:canone sev:P3 [harness][git] — PR(draft, head `__verify_noop__`) ancora aperta a contenuto già mergiato via PRda branch diverso. Verificare l'integrazione con l'equivalenza di tree (`git rev-parse main^{tree}` vs head), non con l'etichetta della PR; `delete_branch_on_merge` off lascia i branch sul remote anche dopo il merge. Appreso da sessione `/learn` omnibus-esg del 2026-12-30. [learn:safe]
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** #3, #4
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-020 · Progetto

- **Credenza:** **SL-1230-09 · Branch-spazzatura delle runs di verifica** stato:canone sev:P3 [harness][git] — `__verify_noop*`, `__stop__`, `copy/precisazioni-casi-2..8`: duplicati lasciati da retry automatici di push. Regola: le runs di verifica/strumentazione non creano ref nei repo condivisi; cleanup = controllare le head ref delle PR aperte prima di cancellare, `git push --delete`, poi `fetch --prune`. Appreso da sessione `/learn` omnibus-esg del 2026-12-30. [learn:safe]
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30

## OBS-021 · Progetto

- **Credenza:** **SL-1230-10 · Cherry-pick vuoto = fix già integrato; clonazioni vecchie ingannano** stato:canone sev:P3 [harness][git] — i due fix mobile (griglia hero, menu mobile) risultavano «non integrati» su un clone vecchio in `~/tmp`: in `main` c'erano già, e il working tree andava verificato con grep sul file, non sul messaggio del commit. Regola: `fetch`/refresh dei cloni prima di operazioni su branch datati; il sito non ha CI, il deploy è rebuild locale dell'immagine Docker. Appreso da sessione `/learn` omnibus-esg del 2026-12-30. [learn:safe]
- **Prove:** 1
- **Fonti:** omnibus-esg
- **Tag:** —
- **Cycle:** prima 2026-12-30 · ultimo 2026-12-30
