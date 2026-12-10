## Summary of Changes

<!-- Provide a clear, concise 2-3 sentence overview of what this Pull Request introduces, modifies, or fixes. -->

### Related Issue
- Resolves: `[INSERT ISSUE #, e.g. #12]`

---

## Type of Change

- [ ] `feat`: New feature or data seed
- [ ] `fix`: Bug fix or defect correction
- [ ] `docs`: Documentation, runbook, or academic paper updates
- [ ] `style`: CSS, formatting, or theming adjustments (no logic change)
- [ ] `refactor`: Code restructuring without functional changes
- [ ] `test`: New integration tests, QA verification suites, or test fixes
- [ ] `chore`: Maintenance, dependencies, or repository automation

---

## Architectural & Code Invariant Checklist

Please confirm that your changes strictly adhere to all EIMS engineering invariants:

- [ ] **Strict Typing**: All new or modified PHP files begin with `declare(strict_types=1);`.
- [ ] **Zero External Frameworks**: Clean-room implementation in vanilla PHP 8.3 with zero third-party framework dependencies.
- [ ] **Dual-Driver Relational Resilience**: All SQL queries adhere to ANSI-SQL standards and run cleanly on both MySQL 8.0 and SQLite3 fallback.
- [ ] **Zero Inline Styles**: No inline `style="..."` attributes added. All styling relies exclusively on semantic CSS classes and custom properties.
- [ ] **Multi-Tenant Isolation**: All database operations touching tenant-scoped data explicitly enforce `org_id` or `tenant_id` boundaries.
- [ ] **Atomic Commits**: Commits on this branch are atomic, logical, and follow Conventional Commits formatting (`type(scope): summary`).
- [ ] **No Ticket Pollution in Commits**: Commit titles do not contain ticket tracking keys.

---

## Pre-Push Local Quality Gate Results

Empirical verification is required before opening or merging a PR. Mark the checks you executed:

- [ ] **PHP Syntax Pre-Flight**: `find src/ -name "*.php" -exec php -l {} \;` (0 syntax errors)
- [ ] **Full Test Pyramid**: `just test` (all suites passing with exit code 0)
- [ ] **Zero Inline Styles Audit**: `grep -rn "style=" src/app/Views/` (0 matches found)

---

## Verification Evidence (Screenshots / Output Snippets)

<!--
Attach screenshots of UI rendering, terminal test output (e.g., from `php tests/runner.php`),
or verification links to Google Drive/Docs deliverables for non-code artifacts.
-->

```text
[Paste relevant CLI test output or terminal summary here]
```

---

## Reviewer Sign-Off

*To be completed by the reviewer prior to merge:*

- [ ] Code follows project conventions and directory organization.
- [ ] The stated scope of the linked issue is fully satisfied.
- [ ] No regression introduced to existing test suites or database schema.
- [ ] Approved for merge into `main`.
