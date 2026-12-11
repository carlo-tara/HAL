# E2E su app locali con Playwright (ponte HAL)

Reference di **gherkin** per l'esecuzione degli scenari E2E. Distillata da
`anthropics/skills/webapp-testing` (Apache 2.0, pin:
[../../../a-agentzero/references/anthropic-skills-source.md](../../../a-agentzero/references/anthropic-skills-source.md)).
Il runtime HAL non usa gli script upstream: gli strumenti del canone sono i tool browser
nativi (`browser_*`), il ponte MCP `playwright_navigate` e `test_run` fuori contesto.

## Decision tree

```
Lo scenario tocca una pagina?
├─ HTML statico (scaffold L2, report docs)
│    → leggi il file per i selettori; browser_* o scrape(html_path) senza server
└─ app dinamica (dev server, container)
     ├─ server NON attivo
     │    → avvio e teardown gestiti dal nodo act (a-harness): test_run
     │      --command "sh -c 'make dev & ...; playwright script; kill %1'"
     │      oppure playwright_navigate su porta già nota del progetto
     └─ server attivo
          → reconnaissance-then-action (sotto)
```

## Reconnaissance-then-action

1. **Naviga e aspetta**: `page.wait_for_load_state("networkidle")` PRIMA di ispezionare —
   su app dinamica il DOM pre-JS non ha i selettori che cercherai (pitfall upstream n.1).
2. **Ispeziona lo stato renderizzato**: screenshot full-page, `page.content()`, locator dei
   bottoni. Con vision: coordinate dallo screenshot per elementi non esposti ad a11y.
3. **Identifica i selettori** dallo stato renderizzato, preferendo `text=`/`role=` (stabili
   quanto lo scenario Gherkin); CSS/ID solo se il progetto li usa come test hook.
4. **Esegui** con waits espliciti (`wait_for_selector`) mai `sleep` a nastro; chiudi il browser.

## Regole operative HAL

- **Log e prove**: console (`browser_console_messages`) e richieste di rete
  (`browser_network_requests`) si salvano su file (log_path/filename), l'esito in contesto
  resta sintetico ≤4000 char (canone tool MCP; §Verità del gate: exit reale da file, non da
  pipe).
- **`--help` prima del source**: ogni script del progetto (con with_server-like) va provato
  come black-box; leggere il sorgente solo se serve un'analisi dedicata.
- **Headless sempre** nel ponte; finestra nota (browser_resize) per screenshot confrontabili
  tra iterazioni.
- **Fallimento = artefatto**: su scenario RED, allegare screenshot + console + ultima richiesta
  di rete fallita nell'handoff ad a-harness (`handoff-from-gherkin.md`).

## Mappa scenario → step

| Dato Gherkin | Uso nell'E2E |
|---|---|
| `Given` url/stato | `browser_navigate` + wait networkidle + seed stato (fetch API o fixture) |
| `When` azione utente | click/fill/press sui selettori scoperti alla fase 2 |
| `Then` osservabile | assert su testo/URL/attributi (non su screenshot, salvo visual contract dichiarato) |
