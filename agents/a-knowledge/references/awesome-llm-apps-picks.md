# Awesome-LLM-Apps — picks curati

Fonte: https://github.com/Shubhamsaboo/awesome-llm-apps (Apache-2.0). Repo **non clonato**: centinaia di app, il valore è l'indice, non il codice — picking curato, una riga per pick. Pin per data 2026-12-11, SHA da fissare al prossimo fetch ([vendor-source-pins.md](../../a-agentzero/references/vendor-source-pins.md)). I path sono quelli noti del repo: verificare alla fetch prima di ri-citarli altrove.

Regola: si adotta solo ciò che passa NFR §5 (zero GPU nell'estrazione, determinismo) e ha un aggancio HAL verificabile; altrimenti resta pointer.

| Pick                                    | Path nel repo                                                        | Licenza    | What (una riga)                                                                                                    | HAL relevance                                                                                                                                                                                         | Status                                                                                |
| --------------------------------------- | -------------------------------------------------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Adaptive-reasoning agent                | area reasoning/agent (path da verificare alla fetch)                 | Apache-2.0 | agenti che regolano lo sforzo di ragionamento per query: switch shallow/deep, budget dinamico di token             | è il doppio binario HAL: System 1 Laya (routing/choice/noul, costo quasi nullo) vs System 2 (pianificazione, codice) — il pattern upstream conferma la scelta di architettura, non aggiunge machinery | da valutare (nessuna azione attesa: già coperto da AGENTS.md §Architettura Cognitiva) |
| agent_skills packaging                  | template con cartelle-skill (SKILL.md + risorse; path da verificare) | Apache-2.0 | come le app impacchettano skills riutilizzabili: markdown di istruzioni + script, scoperta e caricamento on-demand | confronto diretto con la disclosure MCP HAL: `skills_list` (catalogo) → `skill_read` (corpo on-demand) → reference per file; HAL aggiunge ereditarietà L0/L1/L2 e canone unico con fence generato     | da valutare: verificare formato dei frontmatter upstream vs canone alla fetch         |
| Context engineering (compaction/recall) | app sparse su memoria/contesto (path da verificare)                  | Apache-2.0 | raccolte di pattern: tool output su file, compaction dello stato, recall di sessione                               | tema già distillato in proprio: [context-mode-patterns.md](../../a-harness/references/context-mode-patterns.md) §1/§4 e context-budget.md di a-knowledge — pointer incrociato, niente duplicazione    | da valutare (pointer-only)                                                            |

## Perché non clonare

- La dimensione rende il clone un costo di sync/indexing senza beneficio: nessun bundle da verificare, nessuna CI upstream da inseguire.
- Il picking curato costa una fetch mirata del singolo path che serve, con SHA fissato qui solo quando il pattern entra in valutazione reale.

## Criterio di uscita

Un pick si chiude (adottato/scartato) solo dopo aver scritto il mapping nei references dell'agente owner; finché resta "da valutare", questo file è il suo unico registro.
