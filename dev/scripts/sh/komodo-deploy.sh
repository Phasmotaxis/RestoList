#!/usr/bin/env bash
# komodo-deploy.sh — trigger a Komodo stack deploy after a git push ("auto-deploy" for agents).
#
# Reads KOMODO_BASE_URL / KOMODO_KEY / KOMODO_SECRET from .env (falling back to
# .env.example), then POSTs DeployStack to the Komodo Core API so the production
# stack rebuilds from the latest main. The deploy itself runs on the Komodo
# host — this script only fires the trigger and returns.
#
# Contract (mirrors ffs-sync.sh — never break the agent loop):
#   - Missing/empty KOMODO_* env    -> skip silently, exit 0 (opt-in feature).
#   - Stack name                    -> KOMODO_STACK env override, default below.
#   - curl missing / network error  -> warn, exit 0.
#   - Non-2xx or API error body     -> warn, exit 0 unless KOMODO_STRICT=1.
#
# Env overrides:
#   KOMODO_BASE_URL  — Komodo Core base URL (scheme optional; https assumed).
#   KOMODO_KEY       — Komodo API key.
#   KOMODO_SECRET    — Komodo API secret.
#   KOMODO_STACK     — stack name or id (default: ADR-013 production stack).
#   KOMODO_STRICT=1  — return non-zero when the deploy cannot be triggered.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"

log() { printf '[komodo-deploy] %s\n' "$*"; }

# --- env resolution: process env wins, then .env, then .env.example ---------
env_file_value() {
    local key="$1" file
    for file in .env .env.example; do
        [ -f "$file" ] || continue
        local val
        val="$(grep -E "^${key}=" "$file" | head -n1 | cut -d= -f2- | tr -d '"'"'"' \r')"
        if [ -n "$val" ]; then printf '%s' "$val"; return 0; fi
    done
    return 1
}

BASE_URL="${KOMODO_BASE_URL:-$(env_file_value KOMODO_BASE_URL || true)}"
API_KEY="${KOMODO_KEY:-$(env_file_value KOMODO_KEY || true)}"
API_SECRET="${KOMODO_SECRET:-$(env_file_value KOMODO_SECRET || true)}"
STACK="${KOMODO_STACK:-ckn-omv-main_08021_panlasang-pinoy}"

if [ -z "$BASE_URL" ] || [ -z "$API_KEY" ] || [ -z "$API_SECRET" ]; then
    log "KOMODO_* not fully set — skipping deploy trigger (opt-in; set them in .env to enable)."
    exit 0
fi

# Normalize scheme: bare hostnames get https://.
case "$BASE_URL" in
    http://*|https://*) ;;
    *) BASE_URL="https://${BASE_URL}" ;;
esac
BASE_URL="${BASE_URL%/}"

if ! command -v curl >/dev/null 2>&1; then
    log "WARN: curl not found — skipping deploy trigger."
    exit 0
fi

# Strip characters that could break the JSON body (stack names are safe, but be strict).
STACK_SAFE="$(printf '%s' "$STACK" | tr -d '"\\' | tr -d '\r\n')"
BODY="{\"stack\":\"${STACK_SAFE}\"}"

log "Triggering Komodo DeployStack: ${BASE_URL}/execute/DeployStack (stack=${STACK_SAFE})"

set +e
RESP="$(curl -sS --max-time 30 -w $'\n%{http_code}' -X POST "${BASE_URL}/execute/DeployStack" \
    -H 'Content-Type: application/json' \
    -H "X-Api-Key: ${API_KEY}" \
    -H "X-Api-Secret: ${API_SECRET}" \
    --data "$BODY" 2>&1)"
CURL_EXIT=$?
set -e

if [ "$CURL_EXIT" -ne 0 ]; then
    log "WARN: curl failed (exit ${CURL_EXIT}): $(printf '%s' "$RESP" | tail -n1)"
    [ "${KOMODO_STRICT:-0}" = "1" ] && exit 1
    exit 0
fi

HTTP_CODE="$(printf '%s' "$RESP" | tail -n1)"
BODY_OUT="$(printf '%s' "$RESP" | sed '$d')"

if [ "$HTTP_CODE" -ge 200 ] && [ "$HTTP_CODE" -lt 300 ]; then
    log "DeployStack accepted (HTTP ${HTTP_CODE}). Komodo is rebuilding/deploying in the background."
    exit 0
fi

log "WARN: DeployStack returned HTTP ${HTTP_CODE}: $(printf '%s' "$BODY_OUT" | head -c 400)"
if [ "${KOMODO_STRICT:-0}" = "1" ]; then
    exit 1
fi
exit 0
