#!/usr/bin/env bash
# Clone o aggiorna vendor/google-skills e riscrive il pin in
# a-agentzero/references/google-skills-source.md (corpus multi-dominio:
# pin radice, mapping per riga — vedi §Licenza e multi-corpus di l1-from-proto.md).
# Nota: plugins/ upstream è un insieme di git submodule (GoogleCloudPlatform/*):
# il clone NON inizializza i submodule — scope del pin è skills/ + index.json.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENDOR_DIR="${REPO_ROOT}/vendor/google-skills"
PIN_FILE="${REPO_ROOT}/a-agentzero/references/google-skills-source.md"
REMOTE_URL="https://github.com/google/skills.git"
BRANCH="${GOOGLE_SKILLS_BRANCH:-main}"

mkdir -p "${REPO_ROOT}/vendor"

PREV_SHA=""
if [[ -d "${VENDOR_DIR}/.git" ]]; then
  PREV_SHA="$(git -C "${VENDOR_DIR}" rev-parse HEAD)"
  echo "Updating existing clone at ${VENDOR_DIR}…"
  git -C "${VENDOR_DIR}" fetch --tags --prune origin
  git -C "${VENDOR_DIR}" checkout "${BRANCH}"
  git -C "${VENDOR_DIR}" pull --ff-only origin "${BRANCH}"
else
  echo "Cloning ${REMOTE_URL} → ${VENDOR_DIR}…"
  git clone --branch "${BRANCH}" --single-branch "${REMOTE_URL}" "${VENDOR_DIR}"
fi

NEW_SHA="$(git -C "${VENDOR_DIR}" rev-parse HEAD)"
NEW_DATE="$(git -C "${VENDOR_DIR}" log -1 --format='%ci')"
NEW_SUBJECT="$(git -C "${VENDOR_DIR}" log -1 --format='%s')"
SHORT_SHA="$(git -C "${VENDOR_DIR}" rev-parse --short HEAD)"
UPDATED_AT="$(date '+%Y-%m-%d %H:%M %z')"

CHANGED_SKILLS=""
if [[ -n "${PREV_SHA}" && "${PREV_SHA}" != "${NEW_SHA}" ]]; then
  CHANGED_SKILLS="$(git -C "${VENDOR_DIR}" diff --name-only "${PREV_SHA}..${NEW_SHA}" -- skills/ | sed -n 's|^skills/[^/]*/\([^/]*\)/.*|\1|p' | sort -u | paste -sd, -)"
elif [[ -z "${PREV_SHA}" ]]; then
  CHANGED_SKILLS="(clone iniziale)"
fi

if [[ ! -f "${PIN_FILE}" ]]; then
  echo "ERROR: manca ${PIN_FILE}" >&2
  exit 1
fi

if [[ ! -f "${VENDOR_DIR}/index.json" ]]; then
  echo "WARNING: index.json assente upstream — verificare struttura repo" >&2
fi

TMP_PIN="$(mktemp)"
awk -v sha="${NEW_SHA}" -v short="${SHORT_SHA}" -v cdate="${NEW_DATE}" -v subject="${NEW_SUBJECT}" -v updated="${UPDATED_AT}" '
  BEGIN { in_pin=0 }
  /^<!-- PIN:START -->$/ {
    print
    print "| Campo | Valore |"
    print "|-------|--------|"
    print "| Commit | `" sha "` (`" short "`) |"
    print "| Data commit | " cdate " |"
    print "| Subject | " subject " |"
    print "| Aggiornato il | " updated " |"
    in_pin=1
    next
  }
  /^<!-- PIN:END -->$/ { in_pin=0; print; next }
  in_pin==1 { next }
  { print }
' "${PIN_FILE}" > "${TMP_PIN}"
mv "${TMP_PIN}" "${PIN_FILE}"

echo
echo "=== google-skills aggiornato ==="
echo "  path:    ${VENDOR_DIR}"
echo "  commit:  ${SHORT_SHA} (${NEW_SHA})"
echo "  date:    ${NEW_DATE}"
if [[ -n "${PREV_SHA}" ]]; then
  if [[ "${PREV_SHA}" == "${NEW_SHA}" ]]; then
    echo "  delta:   già all'ultimo commit su ${BRANCH}"
  else
    echo "  prev:    ${PREV_SHA:0:7} → ${SHORT_SHA}"
    echo "  skills:  ${CHANGED_SKILLS:-nessun path skills/}"
  fi
else
  echo "  delta:   clone nuovo"
fi
echo "  pin:     ${PIN_FILE}"
echo
echo "Prossimi step (manuali / agente):"
echo "  1. Confronta le skill cambiate col mapping in google-skills-source.md"
echo "  2. Se una skill adottata è cambiata: rivedi la controparte distillata (non copia grezza)"
echo "  3. Bump version competenza + CHANGELOG se aggiorni canoni"
echo "  4. Verifica licenza della singola skill (LICENSE root) prima di nuove adozioni"
