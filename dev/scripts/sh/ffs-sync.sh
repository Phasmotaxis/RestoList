#!/usr/bin/env bash
# ffs-sync.sh — fire-and-forget FreeFileSync push for the repo ("auto-push" for agents).
#
# Reads FFS_BATCH_PATH from .env (falling back to .env.example), terminates any
# still-running instance of the SAME batch job, then launches a fresh one-shot
# sync detached and returns immediately. Agents must NEVER wait for the upload
# to finish — GDrive syncs are slow and the push is a background concern.
#
# Contract:
#   - Missing/empty FFS_BATCH_PATH  -> skip silently, exit 0 (opt-in feature).
#   - Batch file missing on disk    -> warn, exit 0 (never break the agent loop).
#   - FreeFileSync binary missing   -> warn, exit 0.
#   - Existing instance of same batch -> killed before relaunch (no duplicates).
#   - Launch result                 -> exit 0 whenever the process was spawned;
#     the sync itself is not awaited. Set FFS_STRICT=1 to also fail when the
#     spawn itself fails.
#
# Env overrides:
#   FFS_BATCH_PATH  — override the .env value for this invocation.
#   FFS_BIN         — override the FreeFileSync binary path.
#   FFS_STRICT=1    — return non-zero if the sync process cannot be spawned.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"

log() { printf '[ffs-sync] %s\n' "$*"; }

# --- resolve FFS_BATCH_PATH -------------------------------------------------
BATCH_PATH="${FFS_BATCH_PATH:-}"
if [ -z "$BATCH_PATH" ]; then
    ENV_FILE=".env"
    [ -f "$ENV_FILE" ] || ENV_FILE=".env.example"
    if [ -f "$ENV_FILE" ]; then
        BATCH_PATH="$(grep -E '^FFS_BATCH_PATH=' "$ENV_FILE" | head -n1 | cut -d= -f2- | tr -d '"'"'"' \r')"
    fi
fi

if [ -z "$BATCH_PATH" ]; then
    log "FFS_BATCH_PATH not set — skipping sync (opt-in; set it in .env to enable)."
    exit 0
fi

if [ ! -f "$BATCH_PATH" ]; then
    log "WARN: batch file not found: $BATCH_PATH — skipping sync."
    exit 0
fi

BATCH_NAME="$(basename "$BATCH_PATH")"
# pgrep -f takes an ERE pattern; escape regex metacharacters in the file name
# (. + etc.) so the match is literal.
BATCH_PATTERN="$(printf '%s' "$BATCH_NAME" | sed 's/[][\.*^$/+?(){}|]/\\&/g')"

# --- resolve FreeFileSync binary --------------------------------------------
FFS_BIN="${FFS_BIN:-}"
if [ -z "$FFS_BIN" ]; then
    for candidate in \
        "$(command -v FreeFileSync 2>/dev/null || true)" \
        "$(command -v freefilesync 2>/dev/null || true)" \
        "/opt/FreeFileSync/FreeFileSync" \
        "/opt/FreeFileSync/Bin/FreeFileSync_x86_64"; do
        if [ -n "$candidate" ] && [ -x "$candidate" ]; then
            FFS_BIN="$candidate"
            break
        fi
    done
fi

if [ -z "$FFS_BIN" ] || [ ! -x "$FFS_BIN" ]; then
    log "WARN: FreeFileSync binary not found — skipping sync."
    exit 0
fi

# --- terminate any still-running instance of THIS batch ---------------------
# Match on the batch file name so we never kill unrelated FFS jobs (e.g. the
# parent P01 real-time sync or the user's GUI session).
OLD_PIDS="$(pgrep -f "$BATCH_PATTERN" 2>/dev/null || true)"
if [ -n "$OLD_PIDS" ]; then
    log "Terminating stale sync instance(s) for $BATCH_NAME: $OLD_PIDS"
    # shellcheck disable=SC2086
    kill $OLD_PIDS 2>/dev/null || true
    sleep 1
    # force-kill survivors
    SURVIVORS="$(pgrep -f "$BATCH_PATTERN" 2>/dev/null || true)"
    if [ -n "$SURVIVORS" ]; then
        # shellcheck disable=SC2086
        kill -9 $SURVIVORS 2>/dev/null || true
    fi
fi

# --- launch detached, never wait --------------------------------------------
log "Launching push-only sync: $BATCH_PATH -> $(basename "$FFS_BIN") (background, not awaited)"
if nohup "$FFS_BIN" "$BATCH_PATH" >/dev/null 2>&1 & then
    log "Sync spawned (pid $!) — returning immediately."
    exit 0
fi

log "WARN: failed to spawn FreeFileSync."
if [ "${FFS_STRICT:-0}" = "1" ]; then
    exit 1
fi
exit 0
