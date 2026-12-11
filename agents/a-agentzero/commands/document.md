---
version: 1.1.0
---

# Documentazione (L0)

## Objective

Aggiornare la documentazione operativa del **repository corrente** dopo cambiamenti significativi a codice, config, workflow o API pubbliche.

## Fonti di verità (discovery)

Cerca in ordine ciò che esiste nel repo:

| Cosa                   | Dove tipico                           |
| ---------------------- | ------------------------------------- |
| Panoramica             | `README.md`                           |
| Doc operativa          | `docs/`                               |
| Changelog              | `CHANGELOG.md` (root o per pacchetto) |
| Skill agenti L2        | `.agents/skills/*/SKILL.md`           |
| Brand / tono           | `docs/brands/*.md`                    |
| Protocollo HAL (se AF) | `a-agentzero/AGENT-PROTOCOL.md`       |

Adatta l'elenco al progetto: non inventare file assenti.

## Process

1. **Routing Documentale (System 1):** Usa `python3 router.py routing "[argomento] o diff" --routes README docs CHANGELOG skill` per determinare quale sezione documentale aggiornare a costo zero.
2. Leggere `git log` recente e diff (usando la pre-selezione System 1) se il task riguarda una release.
3. Allineare i file scelti dal triage a:
   - quick start reale
   - comandi build/test/deploy verificati
   - link alle fonti di dettaglio (niente duplicazione enciclopedica)
4. Aggiornare tracker/changelog di progetto solo se già in uso.
5. Non documentare segreti (API key, token, path con credenziali).
6. Se toccate skill agenti: verificare coerenza con `/version` e CHANGELOG della skill.

## Workflow di co-autoria (documenti nuovi: proposte, spec, decision doc)

Distillato da `anthropics/skills/doc-coauthoring` (pin: `agents/a-agentzero/references/anthropic-skills-source.md`). Vale quando il documento **non esiste ancora** — per doc-update resta il Process sopra. Il documento finale deve reggere da solo: chi legge non ha il contesto della sessione.

1. **Contesto** — trasferire info a piccoli passi: 2-4 domande mirate per volta (destinatario, decisione richiesta, vincoli, cosa succede se non si decide) tra un'informazione e l'altra data; mai un questionario unico; mai redigere prima di questa fase.
2. **Raffinamento** — brainstorming di varianti → curation esplicita con l'utente (cosa resta e perché) → **gap check** (quali sezioni il lettore cercherebbe e non ci sono) → drafting per sezioni con iterazione su una sezione alla volta, non sul documento intero.
3. **Reader testing** — predire 5-8 domande di un lettore a freddo; farle rispondere a un sub-agente **senza** il contesto della sessione (solo dal documento, via `test_run` o delega); ogni domanda senza risposta nel testo è un buco da colmare prima della consegna. Se un'affermazione dipende da fonte, allegarla o citarla nel doc.

Limite: non sostituire la ratifica PO/utente sulle scelte di contenuto — il workflow struttura, non decide.

## Checklist

- [ ] README / docs allineati al comportamento attuale
- [ ] Comandi in doc verificati (eseguiti o controllati)
- [ ] Nessun segreto in chiaro
- [ ] Nessuna doc orfana o contraddittoria introdotta
- [ ] (Documenti nuovi) reader testing eseguito o salto motivato

## Expected output

- **Nessun preambolo narrativo né saluti.**
- Elenco puntato sintetico dei file aggiornati.
- Comando `git commit -m "docs: ..."` (solo se richiesto dall'utente).

## Usage

```
/document
/document deploy
/document API
```

## Notes

- Baseline L0: `a-agentzero/commands/document.md` (pubblicata da `/sync !`).
- Override progetto: `{repo}/.agents/commands/document.md` se presente.
- Per versioning formale usare `/version`; per deploy agenti `/sync`.
