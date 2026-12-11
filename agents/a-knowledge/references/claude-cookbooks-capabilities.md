# Claude Cookbooks — capabilities rilevanti per a-knowledge

Fonte: https://github.com/anthropics/claude-cookbooks/tree/main/capabilities (MIT). Repo **non clonato** qui: pin per URL + data 2026-12-11, SHA da fissare al prossimo fetch — vedi [vendor-source-pins.md](../../a-agentzero/references/vendor-source-pins.md). I path delle cartelle sono quelli annunciati upstream: verificare alla fetch prima di ri-citarli altrove.

Filtro di ammissione: conta solo ciò che passa NFR §5 (estrazione zero-GPU/zero-token; LLM ammesso una-tantum per la distillazione, mai nel loop di query). Ogni pattern: what, source pointer, fit, verdetto.

## 1. Map-reduce summarization

- **What:** riassunto a due stadi — map (ogni chunk → mini-riassunto) e reduce (gli intermedi → sintesi di sezione/documento). Scala oltre la finestra senza mai leggere tutto in una volta.
- **Source pointer:** `capabilities/summarization` (notebook map-reduce).
- **Fit HAL:** a-knowledge distilla già a stadi, ma in forma deterministica: chunk su disk → manifest sezioni (`docs_list`) → libro → skill; `chapter_route` è il lato "reduce" interrogativo (finestra ≤2k char, contatori, zero token generativi). La differenza: nei cookbooks la reduce è una chiamata LLM per passo; in HAL la LLM summarize esiste solo come distillazione una-tantum book-to-skill.
- **Verdetto:** pattern convergente — adottato in forma propria; la variante "LLM reduce a ogni query" è scartata (costo/NFR), ammessa solo come passo di distillazione in produzione della skill.

## 2. Contextual-embedding chunking

- **What:** ogni chunk viene embedded con contesto preapposto (titolo/riassunto del documento), così il vettore porta la provenienza e non solo il testo locale: retrieval migliore su chunk brevi e ambigui.
- **Source pointer:** notebook di embedding contestuali nell'area `capabilities/embedding`/retrieval.
- **Fit HAL:** viola il design deterministico su tre fronti: indice opaco (non ispezionabile a sonda singola), versionamento modello+tensori, GPU o API per ogni chunk. NFR §5: estrazione zero-GPU, recall zero-token; `doc_search` è token match onesto.
- **Verdetto:** scartato per NFR zero-GPU/zero-embedding — pattern documentato qui come opzione futura: se mai servirà recall semantico su corpus grandi, sarà un side-car esterno (come auto-ontology), non il canone.

## 3. Knowledge-graph extraction da documenti

- **What:** estrazione di entità, relazioni e triple dal testo per costruire un grafo interrogabile (nodi = concetti, archi = relazioni tipizzate), base per QA multi-hop.
- **Source pointer:** `capabilities/knowledge_graphs`.
- **Fit HAL:** il consumo del grafo esiste già: ontologia MCP con Term, relazioni tipizzate, `check_answerable` → `search_ontology` → `get_query_context`; side-car auto-ontology pinnato (docs/29). Manca il lato produzione: oggi i Term sono modellati a mano o da schema, non estratti da testo. L'estrazione una-tantum su modello free (pipeline book-to-skill) sarebbe coerente; il testo→grafo automatico nel loop no.
- **Verdetto:** da valutare come future work: proposta Term/relazioni da estrazione + validazione umana obbligatoria; niente automodelling nel canone.

## Sintesi

| Pattern | Verdetto | Aggancio HAL |
| --- | --- | --- |
| Map-reduce summarization | adottato in forma propria (reduce = distillazione una-tantum) | docs pipeline, chapter_route |
| Contextual-embedding | scartato (NFR §5), pattern documentato | doc_search lessicale |
| Knowledge-graph extraction | da valutare (future work, human-gated) | check_answerable / search_ontology / auto-ontology |
