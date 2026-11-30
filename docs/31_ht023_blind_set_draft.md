# HT-023 — Draft: blind set di 160 casi su frozen rev 55cf4c4

> Stato: **BOZZA per decisione umana** — non chiudere la voce senza validazione.
> Redatto 2026-11-30 da telemetria e run live della sessione.

## 1. Cosa esiste già (contrario dell'assunto "da costruire")

- `scripts/blind_eval.py` (hal_system1): harness completo, endpoint `/systemone`
  con task congelati, soglie per famiglia, margin-guard, esito verde/rosso,
  exit code 0/1. Test associato `tests/test_blind_eval.py` ✓ (suite hs1 verde).
- `benchmarks/blind-set.draft.jsonl`: **160 casi** (80 commit-type + 80 routing),
  non 14 — il set è stato ampliato oltre il perimetro HT-023 senza che la voce
  lo registrasse. k medio 3.9; campi `text`/`expected`/`family` integri.
- `benchmarks/blind-set.jsonl`: assente — lo script cerca questo default;
  oggi si usa `--set benchmarks/blind-set.draft.jsonl`.
- Model card: **vive nel gateway** (`docs/28_laya_model_card.md`), non in
  hal_system1 come indicato in ToDo. Frasi da aggiornare: §Limiti "955 voti
  external-truth" (ora 944 righe decision+external con outcome, di cui 173
  decision-family), "60% choice" (misurato 41.6% decision-family),
  "83-95% noul" (100% noul-family oggi, n=561).

## 2. Run live del 2026-11-30 (rev 55cf4c4, post-rebuild)

| famiglia    | n   | accuracy | soglia | esito                   |
| ----------- | --- | -------- | ------ | ----------------------- |
| commit-type | 80  | **0.30** | 0.31   | 🔴 rosso (di un soffio) |
| routing     | 80  | **0.34** | 0.30   | 🟢 ok (di poco)         |

Fonte: `benchmarks/blind-eval-20261130-draft.json` (run 17:45 UTC, rev 55cf4c4,
post-rebuild). Entrambe le soglie sono quelle calibrate dallo script sul draft
(0.3146 / 0.3031), non soglie di policy.

Lettura: **nessuna famiglia decision è forte sul blind set** — 30-34% a k≈4.
nel routing a 7 classi la telemetria mostrava 100% solo sulle poche righe votate
a k≤3; sul set congelato a k medio 3.9 crolla a 0.34. Coerente col 41,6%
delle decision-family esterne (docs/32). Il "60% choice" della vecchia model
card è sopravvalutato anche sul routing: **la model card va riscritta** su
questi numeri, che è esattamente il motivo delle soglie margine-di-decisione
introdotte oggi.

## 3. Blocco materiale per chiudere HT-023 come definita

Il confronto richiesto è "vs il **gold set esistente** (`/var/www/auto_ontology/gold/gold_set_v2.xlsx`, ...; da validare con GPT-5 Pro)". Verificato 2026-11-30:

- `/var/www/auto_ontology/` **non esiste** su questa macchina;
- nessun `gold_set*.xlsx` da nessuna parte (find su /var/www e /home/carlo);
- il server MCP auto_ontology risponde (demo: 11 terms, non 1001 come in ToDo;
  0 certified; DB in `~/.auto-ontology-mcp`).

→ Senza gold set, la "convalida umana" non ha termine di paragone. Serve una
decisione: (A) fornire/riportare il gold_set_v2.xlsx; (B) ridefinire la ground
truth sul blind set draft a 160 (expected già congelati) e usare quello come
gold; (C) chiudere HT-023 come assorbita dal set 160-casi e aprire una voce
nuova per la validazione formale.

## 4. Proposta di chiusura operativa (da approvare)

1. Congelare i 160 casi come gold locale: copiare draft → `blind-set.jsonl`
   dopo revisione a campione degli `expected` (umano, ~30 min).
2. Aggiornare la model card §Limiti con i numeri di questo documento.
3. Ridurre HT-023 a: "blind set congelato + run verde/rosso per famiglia";
   la validazione GPT-5 Pro contro xlsx diventa voce separata, blocked-on-input.
4. Soglia commit-type: 0.31 → calibrata sui dati (accuracy 0.30 = il modello
   NON è affidabile su commit-type a k=4 → coerente con delega a k≥4).

## 5. Cosa NON affermare

- "blind set da 14 casi": i 14 casi citati in ToDo non esistono in nessun
  file; il draft reale è 160. Probabile residuo di una prima stesura.
- "routing 1.00": una prima versione di questo documento riportava 1.00/0.72
  per il routing (lettura errata); il file d'esito dice 0.3375/0.3031.
- "1001 terms demo": il conteggio reale è 11.
