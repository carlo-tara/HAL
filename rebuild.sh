#!/usr/bin/env bash
# rebuild.sh — rebuild dei container Docker del progetto HAL, uno alla volta.
#
# Per ogni repo HAL con docker-compose.yml: `docker compose build` +
# `docker compose up -d`, poi attende che tutti i container del progetto
# siano running (+ healthy dove l'healthcheck esiste) prima di passare al
# successivo. L'attesa è ciò che rende davvero "uno alla volta": niente
# due caricamenti di modelli o riavvii in parallelo.
#
# Uso:
#   ./rebuild.sh                 # solo i progetti attualmente avviati
#   ./rebuild.sh --all           # tutti i repo HAL con compose (avvia anche gli spenti)
#   ./rebuild.sh --only hal_system1 hal_tts
#   ./rebuild.sh --list          # mostra cosa verrebbe processato, senza agire
#
# Env:
#   HAL_REBUILD_ROOT   radice di discovery (default: /var/www)
#   HEALTH_WAIT        secondi max di attesa per progetto (default: 300;
#                      laya-gpu carica il modello ~2-3 min)
#   DOCKER_COMPOSE     override comando compose (default: auto)
#
# Exit: 0 tutto ok; 1 almeno un progetto fallito; 2 uso errato.

set -u

ROOT="${HAL_REBUILD_ROOT:-/var/www}"
HEALTH_WAIT="${HEALTH_WAIT:-300}"
POLL=5
DRY=0
INCLUDE_ALL=0
ONLY=()

# Ordine di processing: il servizio GPU canone per primo (dipendenza
# logica di gateway/MCP), poi orchestrazione, poi i MCP satelliti.
ORDER=(hal_system1 hal_system2 hal_tts hal_translate hal_mcp_tools hal_mcp_docs hal_seo)

log()  { printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*"; }
fail() { log "ERRORE: $*"; }

while [ $# -gt 0 ]; do
    case "$1" in
        --all)  INCLUDE_ALL=1 ;;
        --list) DRY=1 ;;
        --only)
            shift
            while [ $# -gt 0 ] && [ "${1:0:2}" != "--" ]; do ONLY+=("$1"); shift; done
            continue ;;
        -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
        *) fail "opzione sconosciuta: $1"; exit 2 ;;
    esac
    shift
done

# --- discovery del binario compose (v2 plugin; fallback docker-compose) ---
if [ -n "${DOCKER_COMPOSE:-}" ]; then
    COMPOSE_CMD=($DOCKER_COMPOSE)
elif docker compose version >/dev/null 2>&1; then
    COMPOSE_CMD=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
    COMPOSE_CMD=(docker-compose)
else
    fail "né 'docker compose' né 'docker-compose' disponibili"; exit 1
fi

if ! docker info >/dev/null 2>&1; then
    fail "daemon Docker non raggiungibile"; exit 1
fi

# --- costruzione della lista progetti ---
is_selected() {
    [ ${#ONLY[@]} -eq 0 ] && return 0
    local name="$1"
    for o in "${ONLY[@]}"; do [ "$o" = "$name" ] && return 0; done
    return 1
}

PROJECTS=()
for name in "${ORDER[@]}"; do
    [ -f "$ROOT/$name/docker-compose.yml" ] || continue
    is_selected "$name" || continue
    PROJECTS+=("$ROOT/$name")
done
# ogni altro repo hal_* con compose non in ORDER (inclusi scoperta futura)
for dir in "$ROOT"/hal*/; do
    d="${dir%/}"
    [ -f "$d/docker-compose.yml" ] || continue
    contains=0
    for p in ${PROJECTS[@]+"${PROJECTS[@]}"}; do [ "$p" = "$d" ] && contains=1; done
    [ $contains -eq 1 ] && continue
    is_selected "$(basename "$d")" || continue
    PROJECTS+=("$d")
done

if [ ${#PROJECTS[@]} -eq 0 ]; then
    fail "nessun docker-compose.yml trovato sotto $ROOT (filtri applicati)"; exit 1
fi

is_running() { [ -n "$(cd "$1" && "${COMPOSE_CMD[@]}" ps -q 2>/dev/null)" ]; }

# --- attesa: tutti i container del progetto running (+healthy se healthcheck) ---
wait_project() {
    local dir="$1" deadline=$(( $(date +%s) + HEALTH_WAIT )) id st hs
    while :; do
        local pending=0 bad=0
        for id in $(cd "$dir" && "${COMPOSE_CMD[@]}" ps -q 2>/dev/null); do
            read -r st hs < <(docker inspect -f '{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}' "$id" 2>/dev/null || echo "missing none")
            case "$st" in
                running) ;;
                restarting) pending=1 ;;
                *) bad=1 ;;
            esac
            case "$hs" in
                healthy|none) ;;
                starting) pending=1 ;;
                *) bad=1 ;;
            esac
        done
        [ $bad -eq 1 ]   && { fail "$(basename "$dir"): container in stato errore"; return 1; }
        [ $pending -eq 0 ] && return 0
        [ "$(date +%s)" -ge "$deadline" ] && { fail "$(basename "$dir"): timeout ${HEALTH_WAIT}s (healthcheck non pronto)"; return 1; }
        sleep "$POLL"
    done
}

# --- loop principale: UNO ALLA VOLTA ---
FAILED=(); OK=(); SKIPPED=()
log "rebuild HAL via '${COMPOSE_CMD[*]}' — ${#PROJECTS[@]} progetti candidati, attesa max ${HEALTH_WAIT}s/progetto"
for dir in "${PROJECTS[@]}"; do
    name="$(basename "$dir")"
    if [ ! -f "$dir/docker-compose.yml" ]; then
        SKIPPED+=("$name (nessun compose)")
        continue
    fi
    if [ $INCLUDE_ALL -eq 0 ] && ! is_running "$dir"; then
        SKIPPED+=("$name (non in esecuzione; usa --all)")
        log "SKIP $name — progetto non attivo"
        continue
    fi
    if [ $DRY -eq 1 ]; then
        if is_running "$dir"; then
            log "DRY  $name → build + up -d + wait"
        else
            log "DRY  $name → (non in esecuzione: verrebbe saltato senza --all)"
        fi
        continue
    fi
    log "== $name: docker compose build"
    if ! ( cd "$dir" && "${COMPOSE_CMD[@]}" build 2>&1 | sed "s/^/   [$name] /" ); then
        FAILED+=("$name (build)")
        continue
    fi
    log "== $name: docker compose up -d"
    if ! ( cd "$dir" && "${COMPOSE_CMD[@]}" up -d 2>&1 | sed "s/^/   [$name] /" ); then
        FAILED+=("$name (up)")
        continue
    fi
    if wait_project "$dir"; then
        log "== $name: OK (running/healthy)"
        OK+=("$name")
    else
        FAILED+=("$name (health)")
    fi
done

# --- riepilogo ---
echo
log "RIEPILOGO: ok=${#OK[@]} falliti=${#FAILED[@]} saltati=${#SKIPPED[@]}"
if [ ${#OK[@]} -gt 0 ]; then log "  ok:      ${OK[*]}"; fi
if [ ${#SKIPPED[@]} -gt 0 ]; then log "  saltati: ${SKIPPED[*]}"; fi
if [ ${#FAILED[@]} -gt 0 ]; then log "  falliti: ${FAILED[*]}"; exit 1; fi
exit 0
