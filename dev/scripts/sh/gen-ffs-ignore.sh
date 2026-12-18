#!/usr/bin/env bash
# gen-ffs-ignore.sh — derive FreeFileSync exclude/exception filter lists from .gitignore
#
# FreeFileSync filter syntax (manual: "Exclude Files"):
#   - items are paths relative to the folder pair, '/' or '\' separators
#   - '*' matches zero+ chars ACROSS directory separators, '?' one char
#   - matching is case-insensitive; no '!' negation inside one list
#   - trailing '/' or '\' restricts the match to folders only
#
# Outputs:
#   .ffs_exclude.txt     -> paste into FFS "Exclude filter"
#   .ffs_exceptions.txt  -> '!' gitignore rules; FFS needs a second folder pair
#                           with these in the INCLUDE filter (see FFS manual)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
GITIGNORE="$ROOT/.gitignore"
OUT_EX="$ROOT/.ffs_exclude.txt"
OUT_INC="$ROOT/.ffs_exceptions.txt"

if [ ! -f "$GITIGNORE" ]; then
    echo "[ERROR] $GITIGNORE not found." >&2
    exit 1
fi

EX_TMP="$(mktemp)"; IN_TMP="$(mktemp)"
trap 'rm -f "$EX_TMP" "$IN_TMP"' EXIT

# Collapse single-char classes like [Dd] or [DD] -> D (FFS is case-insensitive).
normalize() {
    sed -E \
        -e 's/\[([A-Za-z])\1\]/\1/g' \
        -e 's/\[([A-Z])([a-z])\]/\1/g' \
        -e 's/\[([a-z])([A-Z])\]/\2/g'
}

emit() { # $1 = destination tmp file, rest = phrases
    local dest="$1"; shift
    local p
    for p in "$@"; do
        [ -n "$p" ] && printf '%s\n' "$p" >> "$dest"
    done
}

while IFS= read -r raw; do
    line="$(printf '%s' "$raw" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' | normalize)"
    case "$line" in '' | '#'*) continue ;; esac

    dest="$EX_TMP"
    case "$line" in '!'*) dest="$IN_TMP"; line="${line#!}" ;; esac
    [ -z "$line" ] && continue

    dir=0
    case "$line" in */) dir=1; line="${line%/}" ;; esac

    # Leading '**/' means "at any depth" -> strip and treat as basename pattern.
    # (escape the stars: '**' must be literal, not a glob)
    while [ "${line#\*\*/}" != "$line" ]; do line="${line#\*\*/}"; done
    # Trailing '/**' -> '/*' (FFS '*' already spans directories).
    if [ "${line%/\*\*}" != "$line" ]; then line="${line%/\*\*}/*"; fi
    [ -z "$line" ] && continue

    if [[ "$line" == */* ]]; then
        # Contains a slash: anchored to the folder-pair (repo) root.
        if [ "$dir" -eq 1 ]; then emit "$dest" "$line/"; else emit "$dest" "$line"; fi
    elif [ "$dir" -eq 1 ]; then
        # Bare directory name -> matches at any depth, folders only.
        emit "$dest" "$line/" "*/$line/"
    elif [[ "$line" == [*?]* ]]; then
        # Leading wildcard absorbs leading directories by itself.
        emit "$dest" "$line"
    else
        # Literal basename -> root level plus any nested directory.
        emit "$dest" "$line" "*/$line"
    fi
done < <(grep -vE '^[[:space:]]*(#|$)' "$GITIGNORE" || true)

sort -u "$EX_TMP" -o "$OUT_EX"
sort -u "$IN_TMP" -o "$OUT_INC"

echo "[SUCCESS] Wrote FreeFileSync filter lists:"
echo "  $OUT_EX ($(grep -c . "$OUT_EX" || true) exclude patterns)"
echo "       -> paste into FreeFileSync 'Exclude filter' (Local or Global)"
echo "  $OUT_INC ($(grep -c . "$OUT_INC" || true) exception patterns from '!' rules)"
echo "       -> FFS has no in-list negation; use a second folder pair with"
echo "          these in the INCLUDE filter (see FFS manual > Exclude Files)."
