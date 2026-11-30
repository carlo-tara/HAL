#!/usr/bin/env bash
# RED contract (RGR) — isolamento index anti-gara per il comando L0 /commit.
# Origine: brainbeez release 0.14.0 (2026-11-16): il mirror commit «docs(release)» ha
# assorbito 9 file stageati dalla sessione parallela sull'index CONDIVISO — `git commit`
# legge l'index, non «ciò che ho aggiunto io». Recidiva AGG-10 in direzione simmetrica
# (la prima era «l'altrui reset azzecca il mio add»). Regola: commit a index privato
# (GIT_INDEX_FILE seminato da HEAD) + allow-list esplicita + guardie pre/post + push
# verificato via ls-remote. Il contratto è anchesso funzionale (dogfood in repo usa-e-getti).
# Exit 0 = GREEN.
set -euo pipefail
HAL="$(cd "$(dirname "$0")/../.." && pwd)"
CMD="$HAL/agents/a-agentzero/commands/commit.md"
SH="$HAL/agents/a-agentzero/scripts/agent-commit.sh"
fail=0

# 1) Statico: la sezione e i capi saldi del protocollo nel canonico del comando.
grep -q "Isolamento index" "$CMD" \
  || { echo "FAIL: manca la sezione «Isolamento index» in commands/commit.md" >&2; fail=1; }
grep -q "GIT_INDEX_FILE" "$CMD" \
  || { echo "FAIL: il canonico non prescrive l'index privato (GIT_INDEX_FILE)" >&2; fail=1; }
grep -q "ls-remote" "$CMD" \
  || { echo "FAIL: manca la verifica del push (ls-remote) nel canonico" >&2; fail=1; }

# 1b) Riallineamento index condiviso (anti revert-fantasma, scoperta al dogfood 2026-11-16):
#     dopo il commit su index privato, i path committati non devono restare "staged"
#     contro il nuovo HEAD (un commit ingenuo altrui committerebbe il vecchio index).
if [[ -f "$SH" ]]; then
  grep -qE "env -u GIT_INDEX_FILE git (add|update-index)" "$SH" \
    || { echo "FAIL: agent-commit.sh non riallinea l'index condiviso post-commit" >&2; fail=1; }
fi

# 2) Lo script esiste, è eseguibile e parsato.
[[ -x "$SH" ]] || { echo "FAIL: manca agents/a-agentzero/scripts/agent-commit.sh (o non è eseguibile)" >&2; fail=1; }
if [[ -f "$SH" ]]; then
  bash -n "$SH" || { echo "FAIL: agent-commit.sh non parsato da bash -n" >&2; fail=1; }
fi

# 3) Funzionale (dogfood): la gara sull'index condiviso NON deve contaminare il commit.
if [[ -x "$SH" && $fail -eq 0 ]]; then
  T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
  (
    cd "$T"
    git init -q -b master
    git config user.email test@contract.local
    git config user.name contract
    echo base > base.txt
    git add base.txt
    git commit -qm base
    # la MIA modifica (da committare)
    echo mine > mine.txt
    # la «sessione parallela»: suo file già stageato sull'index condiviso
    echo foreign > foreign.txt
    git add foreign.txt
    printf 'feat: solo il mio file\n' > msg.txt
    bash "$SH" -m msg.txt -- mine.txt
    committed="$(git show --name-only --format= HEAD | sed '/^$/d')"
    echo "$committed" | grep -qx "mine.txt" \
      || { echo "FAIL: il commit non contiene mine.txt" >&2; exit 1; }
    if echo "$committed" | grep -qx "foreign.txt"; then
      echo "FAIL: sweep — il file altrui stageato è finito nel MIO commit" >&2
      exit 1
    fi
    # anti revert-fantasma: l'index condiviso deve essere pari al nuovo HEAD sui MIEI path
    if echo "$(git diff --cached --name-only)" | grep -qx "mine.txt"; then
      echo "FAIL: index condiviso non riallineato (mine.txt ancora staged vs HEAD)" >&2; exit 1
    fi
    # caso directory (scoperta 2026-11-16, brainbeez D): allow-list che passa una
    # DIRECTORY deve ammettere gli staged sotto quel prefisso, non far scattare la guardia
    mkdir -p batch_dir
    echo one > batch_dir/one.txt
    echo two > batch_dir/two.txt
    printf 'feat: batch di directory\n' > msg2.txt
    bash "$SH" -m msg2.txt -- batch_dir >/dev/null || { echo "FAIL: guardia Pre su allow-list a directory" >&2; exit 1; }
    committed2="$(git show --name-only --format= HEAD | sed '/^$/d' | sort)"
    echo "$committed2" | grep -qx "batch_dir/one.txt" || { echo "FAIL: batch dir — one.txt mancante" >&2; exit 1; }
    echo "$committed2" | grep -qx "batch_dir/two.txt" || { echo "FAIL: batch dir — two.txt mancante" >&2; exit 1; }
    staged="$(git diff --cached --name-only)"
    echo "$staged" | grep -qx "foreign.txt" \
      || { echo "FAIL: index condiviso manomesso (foreign non più stageato)" >&2; exit 1; }
  ) || fail=1

  # 3b) Rinomina in allow-list (HT-024, evidenza hal_system2 b0442d1 2026-11-20):
  #     il path SORGENTE di un `git mv`/`git rm` dopo il commit non esiste più né
  #     nel work-tree né nel nuovo HEAD; l'add di ri-allineamento finale faceva
  #     fatal pathspec 128, saltando push e ri-allineamento degli altri path.
  #     Sandbox separato: l'index del caso 3 ha già foreign.txt stageato.
  T2="$(mktemp -d)"; trap 'rm -rf "$T" "$T2"' EXIT
  (
    cd "$T2"
    git init -q -b master
    git config user.email test@contract.local
    git config user.name contract
    echo a > a.txt
    git add a.txt
    git commit -qm base
    git init -q --bare -b master origin.git
    git remote add origin "$T2/origin.git"
    git push -q origin master
    git mv a.txt b.txt
    printf 'fix: rinomina in allow-list\n' > msg3.txt
    bash "$SH" -m msg3.txt --push -- a.txt b.txt >/dev/null \
      || { echo "FAIL: HT-024 — ri-allineamento fatal su path sorgente di rinomina" >&2; exit 1; }
    [[ "$(git rev-parse HEAD)" == "$(git ls-remote origin refs/heads/master | cut -f1)" ]] \
      || { echo "FAIL: HT-024 — push non atterrato dopo rinomina" >&2; exit 1; }
    git diff --cached --quiet \
      || { echo "FAIL: HT-024 — index condiviso non allineato al nuovo HEAD" >&2; exit 1; }
    git cat-file -e HEAD:b.txt 2>/dev/null \
      || { echo "FAIL: HT-024 — b.txt (destinazione) mancante dal commit" >&2; exit 1; }
    if git cat-file -e HEAD:a.txt 2>/dev/null; then
      echo "FAIL: HT-024 — a.txt (sorgente rinomina) ancora in HEAD" >&2; exit 1
    fi
    # git rm (rimozione secca): sorgente già coerente post-commit, identica gara
    echo c > c.txt
    git add c.txt
    git commit -qm c
    git rm -q c.txt
    printf 'fix: rimozione in allow-list\n' > msg4.txt
    bash "$SH" -m msg4.txt -- c.txt >/dev/null \
      || { echo "FAIL: HT-024 — ri-allineamento fatal su path rimosso con git rm" >&2; exit 1; }
    git diff --cached --quiet \
      || { echo "FAIL: HT-024 — index non allineato dopo git rm in allow-list" >&2; exit 1; }
  ) || fail=1
fi

if [[ $fail -ne 0 ]]; then
  echo "check-harness-commit-index: RED" >&2
  exit 1
fi
echo "check-harness-commit-index: GREEN"
