# Contributing to EIMS (Enterprise Information Management System)

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

> **Repository hub:** [README.md](README.md) — the true north for navigating this codebase and its documentation ([full documentation map](README.md#1-documentation-map)).
Thank you for contributing to the Enterprise Information Management System (EIMS) for the DCIT 24 Information Management capstone!

This repository adheres to strict engineering rigor, clean-room standards, and high-assurance architectural invariants. This guide outlines the standards and workflows required for all contributions.

---

## 1. Orientation Docs

Before writing any code, **read the agent and developer briefing**:

- [AGENTS.md](AGENTS.md) — master architecture invariants, git rules, and engineering standards
- [docs/AI-BRIEFING.md](docs/AI-BRIEFING.md) — request lifecycle, rules, file pointers, verification checklist
- [docs/CODE-MAP.md](docs/CODE-MAP.md) — annotated inventory of every file and the request lifecycle
- [docs/MODIFICATION-GUIDES.md](docs/MODIFICATION-GUIDES.md) — "I want to change X → edit Y" task guides
- [docs/ADVERSARIAL-TESTING.md](docs/ADVERSARIAL-TESTING.md) — record of the green/red-team E2E campaigns and security hardening findings

The briefing covers the system mission, architectural context, and the 18-table relational data model across 5 domains, plus local environment setup (Docker Compose vs Native XAMPP).

---

## 2. Core Architectural & Code Invariants

Every contribution touching code, views, or database migrations must respect these non-negotiable invariants:

1. **Strict Typing**: Every PHP source file must begin with:
   ```php
   <?php
   declare(strict_types=1);
   ```
2. **Zero External Frameworks**: Clean-room implementation in vanilla PHP 8.3. No Laravel, Symfony, React, Vue, or Tailwind.
3. **Dual-Driver Relational Resilience**: All database queries must run seamlessly on both MySQL 8.0 and SQLite3 fallback via `App\Core\Database`. Use ANSI-SQL syntax only.
4. **Zero Inline Styles**: Never use inline `style="..."` attributes in HTML or PHP views. All styling must consume semantic CSS custom properties defined in `src/public/assets/css/`.
5. **Multi-Tenant Scoping**: All tenant-level operations must strictly filter by `org_id` or `tenant_id` to prevent cross-tenant data leakage.
6. **Concurrency Safety**: Snapped 15-minute slot boundaries and unique constraints on `reservation_slots (org_id, table_id, slot_start_utc)` through `TableAllocator`.
7. **Pessimistic UI Synchronization**: The database is the single source of truth. Never mutate DOM cards or UI states optimistically before server HTTP 2xx confirmation.

---

## 3. The Golden Contribution Workflow

```
+---------------------------------------------------------------------------------------------------+
|                                      CONTRIBUTION LIFECYCLE                                       |
+---------------------------------------------------------------------------------------------------+
|  1. PICK TASK  -->  2. BRANCH MAIN  -->  3. ATOMIC COMMITS  -->  4. LOCAL QA  --> 5. OPEN PR     |
|   Issue/guide      git checkout -b        Stage specific            php -l        Link issue    |
|                    feat/...-description   files only                Run tests     Reviewer sign |
+---------------------------------------------------------------------------------------------------+
```

### Rule 0: `main` is Sacred
Direct pushes to `main` are strictly forbidden for contributors and agents. All modifications arrive via Pull Requests targeting `main`.

### Step 1: Pick a Task
- Pick up a GitHub Issue using `.github/ISSUE_TEMPLATE/task_ticket.md`, or choose a bounded task from `docs/MODIFICATION-GUIDES.md`.

### Step 2: Branch Off Fresh `main`
```bash
git checkout main
git pull origin main
git checkout -b feat/short-description
```

Branch naming conventions:
- `feat/...`: New features, endpoints, or seed datasets.
- `fix/...`: Bug fixes, layout corrections, error handling.
- `docs/...`: Documentation, guides, manual updates.
- `test/...`: Test runner cases, QA automation, test scripts.

### Step 3: Author Atomic Commits
- **What is an atomic commit?** A single logical unit of work that leaves the repository in a passing state.
- **Stage explicit files only**: Always use `git add path/to/file.php`. NEVER execute `git add .`, `git add -A`, or `git commit -a`.
- **Review before committing**: Always inspect `git status` and `git diff --staged`.
- **Follow Conventional Commits**:
  ```text
  type(scope): imperative summary
  ```
  Allowed types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`. Keep the title concise and do not put ticket tracking numbers in the commit title.

### Step 4: Run the Pre-Push Local Quality Gate
Before pushing to GitHub, you must verify that all three local checks succeed:

```bash
# 1. Syntax check all PHP files
find src/ -name "*.php" -exec php -l {} \; | grep -v "No syntax errors detected" || echo "All PHP files have valid syntax!"

# 2. Execute full integration test suite
php dev/tests/runner.php

# 3. Verify zero inline styles
grep -rn "style=" src/app/Views/ || echo "Zero inline styles confirmed!"
```

Or run the full pyramid in one shot: `just test`.

### Step 5: Push and Open a Pull Request
```bash
git push -u origin feat/short-description
```
- Open a Pull Request on GitHub using `.github/PULL_REQUEST_TEMPLATE.md`.
- Fill in all sections: issue link, changes summary, quality checklist, and test evidence.
- Request review and wait for approval before merging into `main`.

---

## 4. Documentation Contributions

Documentation, slide decks, video scripts, and user manuals live alongside the code:

- Academic paper: `paper/` (LaTeX; compile with `latexmk -xelatex` inside `paper/`)
- Developer docs: `docs/`
- Generated route specimens and screenshots: `docs/specimens/` (regenerated by `just test`; do not hand-edit)

Keep the Documentation Triad in lockstep: `docs/dev/specifications/architecture.md` (WHY), `docs/dev/ai/tasks.md` (WHAT IS), and `docs/CHANGELOG.md` (WHEN, Keep a Changelog v1.1.0).

---

## 5. Getting Help & Asking Questions

If you encounter blockers, questions, or unexpected errors:
- Consult the [FAQ and runbooks in docs/](docs/) and [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md).
- Check `docs/ADVERSARIAL-TESTING.md` for known findings and their dispositions before reporting a suspected bug.
- Open a GitHub Issue describing reproduction steps and expected vs. actual behavior.
