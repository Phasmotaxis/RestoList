# AI Agent Briefing — EIMS (Read This First, Then Everything Else)

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).
> **What this is**: the single document you hand to an AI coding agent (Devin, Claude, or any agent that can read files) so it understands this repository completely — what it is, where everything lives, how requests flow, what the rules are, and how to verify its own work.
>
> **For humans**: the copy-paste prompt your agent needs is in §9 at the bottom. Do the setup in [AI-TOOLING.md](AI-TOOLING.md) first (install Devin CLI, `devin auth login`), then paste that one-liner.

---

## 1. What This Project Is

**EIMS — Enterprise Information Management System**: a multi-tenant restaurant ERP + reservation platform built for a university capstone (DCIT 24, Cavite State University). It is **100% clean-room vanilla PHP 8.3** — no Composer, no framework, no npm, no build step. HTML5 + CSS3 custom properties only. It runs on Docker (Nginx + PHP-FPM + MySQL 8.0) or plain XAMPP/Apache, and survives MySQL death by auto-falling-back to SQLite.

Three user spaces:
1. **SuperAdmin portal** — cross-tenant org/user/audit governance.
2. **Restaurant ERP** (`/admin/*`) — floor plan, tables, reservations, waitlist, menu/86-list, inventory, POs, staff RBAC, analytics, review moderation.
3. **Customer portal** (`/discover`, `/bookings`, `/waitlist`, `/reviews`, `/deposits`, `/loyalty`, `/concierge`) — public discovery, booking, reviews, ledgers.

Eval logins (all `DemoPass!2026`): `superadmin@panlasangpinoy.ph`, `admin@panlasangpinoy.ph`, `ops@panlasangpinoy.ph`, `foh@panlasangpinoy.ph`, `kitchen@panlasangpinoy.ph`, `diner1@example.com`.

## 2. How a Request Flows (memorize this)

```
Browser → Nginx (:8080) → src/public/index.php
   1. ErrorHandler::register()          (global crash shield)
   2. Security headers (CSP 'self', nosniff, DENY framing)
   3. src/app/autoload.php            (single PSR-4-style autoloader for App\ — no Composer!)
   4. $router->get/post(...)            (the ENTIRE route table lives here)
   5. CsrfMiddleware::handle()          (rejects bad POST/PUT/PATCH/DELETE globally)
   6. $router->resolve()                (exact match → :param regex, deepest first)
   7. Controller method                 (Auth → Role check → validate → SQL → Audit → require View)
   8. View .php echoes HTML             (inside layouts/header.php … layouts/footer.php)
```

**Consequences you must respect:**
- New URL ⇒ add a `$router->get/post` line in `src/public/index.php`.
- New `App\` class ⇒ just create the file in the right `src/app/` subdirectory — `autoload.php` maps `App\<Subdir>\<Class>` → `app/<Subdir>/<Class>.php` automatically; never add `require_once` lines for classes. Controllers still `require` their view templates by path. Forgetting the autoload require in a brand-new entry point = fatal "class not found".
- Views are plain PHP `require`d inside layouts — NOT a template engine. Escape every dynamic value with `htmlspecialchars($v, ENT_QUOTES, 'UTF-8')`, build URLs with `\App\Core\Request::url('/path')`, include `<?= \App\Core\Session::csrfField() ?>` in every POST form.

## 3. Repository Map (condensed — full detail in CODE-MAP.md)

| Area | Path | Role |
|---|---|---|
| Entry point + routes | `src/public/index.php` | Front controller, route table, security headers |
| Web assets | `src/public/assets/` | `css/eims.css` (single Editorial Daylight design system), `css/diagnostic.css` (debug error kernel), `js/eims.js` (`window.EIMS.apiFetch` CSRF wrapper — use it for ALL fetch POSTs), `images/` (SVG logo plus Wikimedia Commons food photographs with `ATTRIBUTION.txt`) |
| Framework core | `src/app/Core/` | `Config` (YAML-ish reader), `Database` (MySQL primary + SQLite write-through replica/failover, `executeQuery()` is THE query API, `getReplicaStats()` for mirror health), `SafePDO` (mirrors writes to replica), `ErrorHandler`, `Request`, `Response`, `Router`, `Session` (CSRF + fixation defense), `Validator`, `ListQuery`, `Audit` (append-only log), `LoginThrottle` |
| Guards | `src/app/Middleware/` | `CsrfMiddleware` (global), `AuthMiddleware`, `RoleMiddleware` (bitmask RBAC: SUPERADMIN=1, ADMIN=2, USER=4, FRONTOFHOUSE=8, KITCHEN=16, CUSTOMER=32 — never renumber) |
| Controllers | `src/app/Controllers/` (27 files) | One per feature area; signature `(Request $r, Response $res, array $params = [])`; each `require`s its view(s) |
| Business logic | `src/app/Services/` (8 files) | `TableAllocator` (atomic 15-min slot booking, double-booking proof), `DepositLedgerService`, `LoyaltyLedgerService`, `StockLedgerService` (all append-only, integer centavos/points), `FeatureFlagService` (per-tenant module toggles), `NotificationService` (booking-intent logging), `MailerService` (Gmail SMTP STARTTLS/SSL + log fallback), `CustomerAccessService` (diner ledger authz: session membership or booking-token bound to guest email) |
| Views | `src/app/Views/` | `partials/header.php` + `layouts/{header,footer,auth-header,auth-footer,erp-header,erp-footer}.php`, `partials/{pagination,booking_form,restaurant_helpers}.php`, `home.php`, `auth/login.php`, `dashboards/{admin,superadmin,user}.php`, `admin/*`, `superadmin/*`, `customer/*`, `errors/error_page.php` |
| Database | `src/database/` | `dcit24_resto_erp.sql` (master ~22-table schema; DDL above the `REALISTIC SEED DATASET` marker), `migrations/001–011`, `seeds/*.sql`, `bootstrap_superadmin.php` |
| Tooling/tests | `dev/` | `scripts/{sh,py,php}/` (doctor, ensure-docker, chaos/sabotage/smoke/static tests, migrate.py, screenshot/e2e/stress/benchmark, check_links), `tests/` **single canonical test tree** (the old root `tests/` mirror was deleted), `e2e/pw/` consolidated Playwright specs |
| Automation | `justfile` | ALL commands go through `just` (`just --list`). Never run docker/php test commands raw. |
| Docs | `docs/` | This briefing → `CODE-MAP.md` (every file) → `MODIFICATION-GUIDES.md` (task recipes) → `SPECIFICATION.md` (requirements) → `dev/specifications/architecture.md` (ADRs/WHY) → `CHANGELOG.md` (WHEN) |
| Agent rules | `AGENTS.md`, `CLAUDE.md` | Non-negotiable invariants — read before editing |

## 4. Non-Negotiable Rules (violating these = broken PR)

1. Every PHP file starts with `<?php` + `declare(strict_types=1);`.
2. **Zero** inline `style="..."` attributes. CSS custom properties + classes only.
3. **Zero** external frameworks/dependencies — no Composer packages, no npm, no CDN. Air-gapped by design (CSP `default-src 'self'`).
4. All SQL through `Database::executeQuery($sql, $params)` with bound named params. Every tenant-scoped query filters `org_id`/`tenant_id`. SQL must run identically on MySQL 8.0 AND SQLite3 (ANSI only).
5. Concurrency: reservations snap to 15-minute slots; uniqueness enforced by `reservation_slots (org_id, table_id, slot_start_utc)` via `TableAllocator`. Never write booking SQL directly.
6. Money/points are integers (centavos / points_delta) in append-only ledgers — never floats, never UPDATE balances.
7. Pessimistic UI: never hide/update DOM before the server confirms (HTTP 2xx/redirect).
8. CSRF: POST forms need `Session::csrfField()`; JS fetches need `window.EIMS.apiFetch()`.
8a. Booking lifecycle: `GET /bookings/:token/confirm` only renders a confirm interstitial — state changes require POST. `POST /bookings/:token/cancel` and `POST /bookings/:token/checkout` require guest-email re-verification; `POST /loyalty/earn` requires a verified completed booking, idempotent per reservation.
9. Git: stage explicit paths only (`git add path/to/file`), conventional commits (`feat(scope): ...`), never push to `main`, never `git add .`/`git commit -a`.
10. **DPA 2012 pseudonymity**: never write real names/legal emails anywhere — attribution uses the handle Lyra Phasma (@lyraphasma / whinee) only.
11. Verify empirically: `php -l` every touched PHP file; run the relevant `just` recipe; exit code 0 or it's not done.
12. **Git workflow (Golden Workflow from `AGENTS.md` and `CONTRIBUTING.md`)**: never commit to `main`; work on a feature branch (`feat/`, `fix/`, `docs/`, `test/` prefix); make atomic commits (one logical change each, explicit paths, conventional `type(scope): summary` messages, no ticket numbers in commit titles); open a PR and wait for review before merging. If the user hasn't created a branch yet, tell them to — or create one for them.
13. **Permission mode**: the user runs you in bypass/autonomous mode on purpose — don't ask permission for routine reads/edits/tests; still confirm before destructive or irreversible actions (force-push, deleting files you didn't create, dropping tables).

## 5. "I Want to Change X" — Fast Pointers

Full recipes in [MODIFICATION-GUIDES.md](MODIFICATION-GUIDES.md). TL;DR:

- **Landing page** → `src/app/Views/home.php` + `eims.css`
- **Login page/logic** → `Views/auth/login.php` + `Controllers/AuthController.php` (+ `Core/LoginThrottle.php`)
- **Any `/admin/*` page** → matching `Views/admin/*.php` + its `Controllers/*Controller.php` (the `require_once .../Views/...` line inside the controller tells you the exact view)
- **Public discover/booking/waitlist** → `Views/customer/*.php` + `Controllers/{Discovery,BookingFlow,WaitlistPortal,SlotAvailability,MenuSync,ReviewSubmission,DepositPortal,LoyaltyPortal,Concierge}Controller.php`
- **Colors/typography/spacing** → `assets/css/eims.css` `:root` tokens → `dev/values/constants/main.yaml` (`system.*`)
- **Add a route** → `src/public/index.php` `$router->get/post(...)`; new `App\` classes autoload — no `require_once`/`use` needed
- **Add a table/column** → new `src/database/migrations/010_*.sql` (ANSI, dual-driver) + update `dcit24_resto_erp.sql` DDL section → `just migrate`
- **Business rules** (slots, deposits, points, stock, flags) → `src/app/Services/*.php`
- **Nav/header on every page** → `Views/layouts/header.php`; `<head>` meta → `Views/partials/header.php`
- **Site name/domain/banner** → `dev/values/constants/main.yaml` (`system.*`)
- **Tests** → `dev/tests/` is the ONLY test tree; commands: `just lint`, `just test-unit`, `just test-integration`, `just test-hardening`, `just test-static`, `just test`, `just test-all`
- **Docs you must update with your change** → architecture change: `dev/specifications/architecture.md`; contract/schema: `dev/specifications/contracts/` + `dev/ai/tasks.md`; anything shipped: `docs/CHANGELOG.md` `[Unreleased]`; file added/moved: this map's sibling `CODE-MAP.md`

## 6. Verification Checklist (run before claiming done)

```bash
php -l src/app/Controllers/WhateverYouTouched.php   # per file, or:
just lint                                          # all of src/
just test-static                                   # hygiene gates (strict_types, inline styles, dangerous fns)
just test-unit                                     # fast domain tests (SQLite)
just test-integration                              # 41 integration tests
just test                                          # adaptive full-ish gate (works without Docker via host PHP + SQLite)
just test-all                                      # everything, fail-fast (before merge)
just check-links                                   # after editing docs
```

Stack up for manual checking: `just doctor` → `just setup` → `just up` → http://localhost:8080 (`just down` when done). If Docker is unavailable, `just test` auto-falls-back to host PHP + SQLite — that is by design (ADR-002), not an error.

## 7. Documentation Reading Order (depth, as needed)

1. `AGENTS.md` / `CLAUDE.md` — rules (already loaded by most agents automatically)
2. **This file** — orientation
3. `docs/CODE-MAP.md` — exact file for anything
4. `docs/MODIFICATION-GUIDES.md` — step-by-step for common changes
5. `docs/SPECIFICATION.md` — what the system is supposed to do (locked spec)
6. `docs/dev/specifications/architecture.md` — WHY decisions exist (ADRs)
7. `docs/dev/specifications/contracts/*.md` — schema/RBAC contracts
8. `docs/CHANGELOG.md` — what changed recently

## 8. Anti-Patterns (things agents/humans commonly get wrong here)

- ❌ Assuming Composer/autoloading exists — it doesn't; `src/app/autoload.php` is a hand-rolled PSR-4 autoloader required once per entry point, and every entry point must `require` it.
- ❌ `fetch()` for POSTs — use `window.EIMS.apiFetch` (CSRF header).
- ❌ Hardcoding `/path` URLs in views — use `Request::url()` (XAMPP subfolder support).
- ❌ Looking for a root `tests/` tree — it was deleted; `dev/tests/` is the single test tree the justfile recipes run.
- ❌ Direct booking SQL — go through `TableAllocator` or you reintroduce double-booking races.
- ❌ `git add .`, `git commit -am`, pushing to `main`, ticket numbers in commit messages.
- ❌ Claiming "done" without running the verification commands and seeing exit 0.
- ❌ Inline styles, external CDNs/fonts/scripts, `$_GET` concatenated into SQL.
- ❌ Writing real names/legal emails anywhere (DPA 2012).

## 9. The One-Liner (copy-paste this to your AI agent)

```
Read AGENTS.md, then docs/AI-BRIEFING.md, docs/CODE-MAP.md, and docs/MODIFICATION-GUIDES.md in this repo — they explain the full architecture, every file's purpose, and how to modify anything safely. Follow the Golden Git Workflow in AGENTS.md and CONTRIBUTING.md (feature branch, atomic conventional commits, PR — never commit to main). Then help me with: <DESCRIBE YOUR TASK>
```

**Launch the agent in bypass mode** so it doesn't stop to ask permission on every edit: `devin --permission-mode bypass` (or `/bypass` inside a session). See [AI-TOOLING.md](AI-TOOLING.md) §1.4.

For bigger tasks, add: `First give me a plan in /plan mode and wait for my approval before editing.`

For agents that support it, attach `docs/CODE-MAP.md` + `docs/MODIFICATION-GUIDES.md` as context files with `@` — the briefing alone is enough for orientation, the other two give file-level depth on demand.
