#!/usr/bin/env bash
set -euo pipefail

# Static Hygiene Gates for EIMS (non-masking: any violation exits 1)
#  1. php -l across src/ and tests/
#  2. declare(strict_types=1) in every src PHP file (src/app/Views/** exempt)
#  3. Zero inline style="..." attributes in src/app/Views/** and src/public/** (comments excluded)
#  4. Zero legacy 'dict24' brand residue except allowed '+DICT24' course-path refs
#  5. Zero dangerous function calls in src/app (eval/assert/system/exec/shell_exec/passthru/unserialize; ->exec( PDO allowed)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../../.." && pwd)"
cd "${REPO_ROOT}"

FAILURES=0

fail() {
    echo "[FAIL] $1"
    FAILURES=$((FAILURES + 1))
}

pass() {
    echo "[PASS] $1"
}

echo "[INFO] === EIMS Static Hygiene Gates ==="

# --- Gate 1: PHP syntax lint across src/ and tests/ -------------------------
echo "[GATE 1/5] PHP syntax lint (src + tests)..."
LINT_BAD=0
while IFS= read -r -d '' f; do
    if ! php -l "$f" > /dev/null 2>&1; then
        echo "  [LINT-FAIL] $f"
        php -l "$f" 2>&1 | head -3 || true
        LINT_BAD=$((LINT_BAD + 1))
    fi
done < <(find src tests -name '*.php' -print0 2>/dev/null | sort -z)
if [ "$LINT_BAD" -eq 0 ]; then
    pass "All PHP files in src/ and tests/ pass php -l."
else
    fail "$LINT_BAD PHP file(s) failed syntax lint."
fi

# --- Gate 2: strict_types declaration ---------------------------------------
echo "[GATE 2/5] declare(strict_types=1) coverage in src/ (Views exempt)..."
STRICT_MISSING=0
while IFS= read -r -d '' f; do
    if ! head -n 8 "$f" | grep -q 'declare(strict_types=1)'; then
        echo "  [STRICT-MISSING] $f"
        STRICT_MISSING=$((STRICT_MISSING + 1))
    fi
done < <(find src -name '*.php' -not -path 'src/app/Views/*' -print0 | sort -z)
if [ "$STRICT_MISSING" -eq 0 ]; then
    pass "Every non-View src PHP file declares strict_types=1."
else
    fail "$STRICT_MISSING src PHP file(s) missing declare(strict_types=1)."
fi

# --- Gate 3: zero inline style attributes ------------------------------------
echo "[GATE 3/5] Zero inline style=\"...\" attributes in Views and public assets..."
STYLE_HITS=0
while IFS= read -r line; do
    # Exclude comment-only lines (//, /*, *, <!--, #)
    if printf '%s' "$line" | grep -qE '^[^:]+:[0-9]+:[[:space:]]*(//|/\*|\*|<!--|#)'; then
        continue
    fi
    echo "  [INLINE-STYLE] $line"
    STYLE_HITS=$((STYLE_HITS + 1))
done < <(grep -rn --include='*.php' --include='*.html' --include='*.css' --include='*.js' 'style="' src/app/Views src/public 2>/dev/null || true)
if [ "$STYLE_HITS" -eq 0 ]; then
    pass "Zero inline style attributes in src/app/Views and src/public."
else
    fail "$STYLE_HITS inline style attribute(s) found (ADR-004 zero-inline-style invariant)."
fi

# --- Gate 4: legacy brand residue --------------------------------------------
echo "[GATE 4/5] Legacy 'dict24' brand residue scan (allowed: '+DICT24' course-path refs)..."
BRAND_HITS=0
while IFS= read -r line; do
    echo "  [BRAND-RESIDUE] $line"
    BRAND_HITS=$((BRAND_HITS + 1))
done < <(git grep -in 'dict24' 2>/dev/null | grep -v '+DICT24' || true)
if [ "$BRAND_HITS" -eq 0 ]; then
    pass "No 'dict24' residue outside allowed '+DICT24' path references."
else
    fail "$BRAND_HITS 'dict24' reference(s) remain outside '+DICT24' path refs (DCIT24 rebrand incomplete)."
fi

# --- Gate 5: dangerous function calls -----------------------------------------
echo "[GATE 5/5] Dangerous function scan in src/app (eval/assert/system/exec/shell_exec/passthru/unserialize)..."
DANGER_HITS=0
while IFS= read -r line; do
    echo "  [DANGEROUS-FN] $line"
    DANGER_HITS=$((DANGER_HITS + 1))
done < <(grep -rEn --include='*.php' '(^|[^>[:alnum:]_])(eval|assert|system|exec|shell_exec|passthru|unserialize)[[:space:]]*\(' src/app 2>/dev/null || true)
if [ "$DANGER_HITS" -eq 0 ]; then
    pass "No dangerous function calls detected in src/app."
else
    fail "$DANGER_HITS dangerous function call(s) detected in src/app."
fi

echo "================================================================================"
if [ "$FAILURES" -eq 0 ]; then
    echo "[SUCCESS] All static hygiene gates passed."
    exit 0
else
    echo "[FAILURE] ${FAILURES} static hygiene gate(s) failed."
    exit 1
fi
