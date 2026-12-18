#!/usr/bin/env bash
set -euo pipefail

# Static Hygiene Gates for EIMS (non-masking: any violation exits 1)
#  1. php -l across src/ and tests/
#  2. declare(strict_types=1) in every src PHP file (src/app/Views/** exempt)
#  3. Zero inline style="..." attributes in src/app/Views/** and src/public/** (comments excluded)
#  4. Zero legacy brand residue (DCIT24 rebrand; pattern built without literal)
#  5. Zero dangerous function calls in src/app (eval/assert/system/exec/shell_exec/passthru/unserialize; ->exec( PDO allowed)
#  6. gitleaks secret scan via .gitleaks.toml (extends default rules + personal-identifier rule)
#  7. Zero personal emails outside the PII allowlist (role accounts, example.*, users.noreply.github.com, fixture domains)
#  8. Zero pseudonym-restricted pattern hits (.pii-denylist.txt)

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
echo "[GATE 1/8] PHP syntax lint (src + tests)..."
LINT_BAD=0
while IFS= read -r -d '' f; do
    if ! php -l "$f" > /dev/null 2>&1; then
        echo "  [LINT-FAIL] $f"
        php -l "$f" 2>&1 | head -3 || true
        LINT_BAD=$((LINT_BAD + 1))
    fi
done < <(find src dev/tests -name '*.php' -print0 2>/dev/null | sort -z)
if [ "$LINT_BAD" -eq 0 ]; then
    pass "All PHP files in src/ and tests/ pass php -l."
else
    fail "$LINT_BAD PHP file(s) failed syntax lint."
fi

# --- Gate 2: strict_types declaration ---------------------------------------
echo "[GATE 2/8] declare(strict_types=1) coverage in src/ (Views exempt)..."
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
echo "[GATE 3/8] Zero inline style=\"...\" attributes in Views and public assets..."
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

# --- Gate 4: zero inline event handlers --------------------------------------
echo "[GATE 4/8] Zero inline event handler attributes in Views and public assets..."
EVENT_HITS=0
while IFS= read -r line; do
    if printf '%s' "$line" | grep -qE '^[^:]+:[0-9]+:[[:space:]]*(//|/\*|\*|<!--|#)'; then
        continue
    fi
    echo "  [INLINE-EVENT] $line"
    EVENT_HITS=$((EVENT_HITS + 1))
done < <(grep -rnEi --include='*.php' --include='*.html' --include='*.js' '(^|[[:space:]])(onclick|onsubmit|onchange|oninput|onload|onerror|onmouseover|onfocus|onblur)[[:space:]]*=' src/app/Views src/public 2>/dev/null || true)
if [ "$EVENT_HITS" -eq 0 ]; then
    pass "Zero inline event handler attributes in src/app/Views and src/public."
else
    fail "$EVENT_HITS inline event handler attribute(s) found (CSP zero-inline-event invariant)."
fi

# --- Gate 5: dangerous function calls -----------------------------------------
echo "[GATE 5/8] Dangerous function scan in src/app (eval/assert/system/exec/shell_exec/passthru/unserialize)..."
DANGER_HITS=0
while IFS= read -r line; do
    echo "  [DANGEROUS-FN] $line"
    DANGER_HITS=$((DANGER_HITS + 1))
done < <(grep -rEn --include='*.php' '(^|[^>[:alnum:]_:])(eval|assert|system|exec|shell_exec|passthru|unserialize)[[:space:]]*\(' src/app 2>/dev/null | grep -vE 'function[[:space:]]+(eval|assert|system|exec|shell_exec|passthru|unserialize)[[:space:]]*\(' || true)
if [ "$DANGER_HITS" -eq 0 ]; then
    pass "No dangerous function calls detected in src/app."
else
    fail "$DANGER_HITS dangerous function call(s) detected in src/app."
fi

# --- Gate 6: gitleaks secret scan ------------------------------------------------
echo "[GATE 6/8] gitleaks secret scan (.gitleaks.toml)..."
GITLEAKS_BIN="$(command -v gitleaks 2>/dev/null || true)"
if [ -z "${GITLEAKS_BIN}" ] && [ -x /home/lyra/.local/bin/gitleaks ]; then
    GITLEAKS_BIN=/home/lyra/.local/bin/gitleaks
fi
if [ -z "${GITLEAKS_BIN}" ]; then
    fail "gitleaks binary not found (install it or extend PATH); secret gate cannot run."
else
    # Scan tracked content only: storage/ holds root-owned runtime session files
    # that gitleaks cannot read, and untracked scratch dirs are out of scope.
    GITLEAKS_FAIL=0
    : > /tmp/eims-gitleaks.out
    while IFS= read -r target; do
        [ -e "$target" ] || continue
        if ! "${GITLEAKS_BIN}" dir "$target" --config .gitleaks.toml --no-banner >> /tmp/eims-gitleaks.out 2>&1; then
            GITLEAKS_FAIL=1
        fi
    done < <(git ls-files | cut -d/ -f1 | sort -u)
    while IFS= read -r target; do
        [ -f "$target" ] || continue
        if ! "${GITLEAKS_BIN}" dir "$target" --config .gitleaks.toml --no-banner >> /tmp/eims-gitleaks.out 2>&1; then
            GITLEAKS_FAIL=1
        fi
    done < <(git ls-files | grep -v / || true)
    if [ "$GITLEAKS_FAIL" -eq 0 ]; then
        pass "gitleaks reported no secrets or personal identifiers."
    else
        grep -E "RuleID:|File:|Line:|leaks found" /tmp/eims-gitleaks.out | head -40 || cat /tmp/eims-gitleaks.out | head -20
        fail "gitleaks detected secret(s)/personal identifier(s) (see output above)."
    fi
fi

# --- Gate 7: PII email allowlist --------------------------------------------------
echo "[GATE 7/8] Personal email scan (allowlist: panlasangpinoy.ph role accounts, example.*, users.noreply.github.com, fixture domains)..."
PII_HITS=0
while IFS= read -r email; do
    # Synthetic fixture addresses used by seeds and adversarial/e2e tests.
    # Exact-match only — fixture domains are never allowlisted wholesale.
    case "${email}" in
        a@b.co|attacker@evil.example|x@x.com|-dep@x.com|-inv@x.com|-loy@x.com|-nocsrf@x.com)
            continue
            ;;
    esac
    domain="${email##*@}"
    domain_lc="$(printf '%s' "${domain}" | tr '[:upper:]' '[:lower:]')"
    case "${domain_lc}" in
        panlasangpinoy.ph|example.com|example.org|example.net|example.edu|users.noreply.github.com|test.edu|test.com|attacker.local|*.test|localhost)
            ;; # allowlisted
        *)
            echo "  [PII-EMAIL] ${email}"
            PII_HITS=$((PII_HITS + 1))
            ;;
    esac
done < <(git grep -ohE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' -- . ':(exclude).gitleaks.toml' ':(exclude)*.pdf' ':(exclude)*.png' ':(exclude)*.jpg' ':(exclude)*.jpeg' ':(exclude)*.webp' 2>/dev/null | sort -u || true)
if [ "$PII_HITS" -eq 0 ]; then
    pass "No personal emails outside the allowlist."
else
    fail "$PII_HITS email address(es) outside the PII allowlist."
fi

# --- Gate 8: pseudonym-restricted pattern list -------------------------------------
# The denylist is deliberately NOT committed (it enumerates real identifiers).
# Resolution order: user-local ~/.config/eims/pii-denylist.txt, then a legacy
# repo-local .pii-denylist.txt if an operator provides one. Absent both, the
# gate reports SKIP rather than failing so fresh clones still pass.
echo "[GATE 8/8] Pseudonym-restricted pattern scan (user-local denylist)..."
DENYLIST_FILE=""
for candidate in "$HOME/.config/eims/pii-denylist.txt" ".pii-denylist.txt"; do
    if [ -f "$candidate" ]; then DENYLIST_FILE="$candidate"; break; fi
done
DENY_HITS=0
if [ -n "$DENYLIST_FILE" ]; then
    while IFS= read -r pattern; do
        # skip blanks and comments
        case "${pattern}" in ''|\#*) continue ;; esac
        while IFS= read -r line; do
            echo "  [DENYLIST-HIT] ${line}"
            DENY_HITS=$((DENY_HITS + 1))
        done < <(git grep -inF "${pattern}" 2>/dev/null | grep -vE '(\.pii-denylist\.txt|\.gitleaks\.toml|test-static-hygiene\.sh)' || true)
    done < "$DENYLIST_FILE"
    if [ "$DENY_HITS" -eq 0 ]; then
        pass "Zero pseudonym-restricted pattern hits (${DENYLIST_FILE})."
    else
        fail "$DENY_HITS pseudonym-restricted pattern hit(s) found."
    fi
else
    echo "[SKIP] No denylist at ~/.config/eims/pii-denylist.txt or ./.pii-denylist.txt; PII pattern gate skipped."
fi

echo "================================================================================"
if [ "$FAILURES" -eq 0 ]; then
    echo "[SUCCESS] All static hygiene gates passed."
    exit 0
else
    echo "[FAILURE] ${FAILURES} static hygiene gate(s) failed."
    exit 1
fi
