#!/usr/bin/env bash
# ship.sh — one-command release path for agents: git push -> FFS sync -> Komodo deploy.
#
# Run this ONCE after a unit of work is committed (explicit-path staging +
# conventional commit message first). It never commits for you — the commit
# message is a human/agent decision.
#
# Order matters:
#   1. agent-push  — gitleaks + vault checks + safe push to GitHub main.
#                    If the push fails we ABORT: deploying a stale main to
#                    Komodo would be pointless and the failure should be loud.
#   2. ffs-sync    — fire-and-forget FreeFileSync push (always exits 0).
#   3. komodo      — fire DeployStack so the production stack rebuilds main.
#
# Fail-safe: missing tools degrade to warnings, never break the task — except
# a FAILED agent-push, which aborts before deploy (exit 1).

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"

log() { printf '[ship] %s\n' "$*"; }

AGENT_PUSH="$HOME/.config/agent-policy/bin/agent-push"

# --- 1. git push -------------------------------------------------------------
if [ -x "$AGENT_PUSH" ]; then
    log "Pushing to remote via agent-push..."
    if ! "$AGENT_PUSH"; then
        log "ERROR: agent-push failed — aborting before FFS/Komodo (remote main unchanged)."
        exit 1
    fi
else
    log "WARN: agent-push not found at $AGENT_PUSH — skipping git push."
fi

# --- 2. FreeFileSync remote ---------------------------------------------------
if [ -x ./dev/scripts/sh/ffs-sync.sh ]; then
    ./dev/scripts/sh/ffs-sync.sh || log "WARN: ffs-sync reported a problem (non-fatal)."
else
    log "WARN: ffs-sync.sh missing — skipping FFS sync."
fi

# --- 3. Komodo production deploy ----------------------------------------------
if [ -x ./dev/scripts/sh/komodo-deploy.sh ]; then
    ./dev/scripts/sh/komodo-deploy.sh || log "WARN: komodo-deploy reported a problem (non-fatal)."
else
    log "WARN: komodo-deploy.sh missing — skipping Komodo trigger."
fi

log "Ship sequence complete."
exit 0
