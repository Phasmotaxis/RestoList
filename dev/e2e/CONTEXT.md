# EIMS Playwright E2E — Shared Agent Context


> **Repository hub:** [README.md](../../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../../README.md#1-documentation-map)).
Read this fully before writing any test. Your own task prompt defines your scope.

## Target

- **BASE_URL**: `http://localhost:8080` (live Docker stack `eims_web`/`eims_app`/`eims_db`, MySQL on :3306).
- The `eims_app` container **bind-mounts `./src` live** — the code under test is the current `main` working tree (Phasmotaxis UI overhaul, merged).
- Health probe: `GET /health` → `{"status":"healthy","driver":"mysql"}`.

## Playwright environment (already provisioned — do NOT reinstall)

- Python venv: `/tmp/eims-pw-venv/bin/python` (has `playwright` installed; chromium-1255 browser cached in `~/.cache/ms-playwright`).
- Run scripts with: `/tmp/eims-pw-venv/bin/python dev/e2e/pw/<your_script>.py`
- Use **sync API**: `from playwright.sync_api import sync_playwright`. Launch `p.chromium.launch()` (headless default fine).
- If the browser is missing, run `/tmp/eims-pw-venv/bin/python -m playwright install chromium` ONCE.

## Credentials (seeded, password `Password123!` for all)

| Role      | Email                        | Lands on          |
|-----------|------------------------------|-------------------|
| SuperAdmin| `superadmin@cvsu.edu.ph`     | `/superadmin/dashboard` |
| Admin     | `admin@cvsu.edu.ph`          | `/admin/dashboard`     |
| Customer  | `user@cvsu.edu.ph`           | `/user/dashboard`      |

Login form: `POST /login` with fields `email`, `password` (+ `_csrf` hidden input or `csrf-token` meta). The `/login` page has portal tabs (Admin / Super Admin / Customer→`/discover`); role is auto-detected from the account — the tabs are cosmetic navigation, not a role selector.

## CSRF

- Every mutating POST requires `_csrf`. In the browser just submit forms / click buttons normally — `app.js` and `Session::csrfField()` handle it.
- For raw `page.request`/`context.request` calls, harvest the token from `meta[name="csrf-token"]` or any `input[name="_csrf"]` on a prior GET, and reuse the same browser context (cookies).
- Missing/invalid `_csrf` should yield 403 — that is a RED-TEAM assertion, not a bug.

## Route inventory (from `src/public/index.php`)

Public/B2C: `GET /`, `/discover`, `/discover/search`, `/discover/:id`, `/discover/:id/menu`, `/discover/:id/availability`, `/discover/:id/reviews`, `POST /discover/:id/reviews`, `/menu/:restaurant_id`, `/reviews`, `POST /reviews`, `/bookings/new`, `POST /bookings`, `/bookings/:token`, `/bookings/:token/confirm`, `POST /bookings/:token/cancel`, `POST /bookings/:token/checkout`, `/waitlist/:restaurant_id/join`, `POST /waitlist/:restaurant_id/join`, `/waitlist/:token/position`, `POST /waitlist/:token/cancel`, `/concierge/recommendations`, `/deposits/balance`, `POST /deposits/hold`, `/loyalty/points`, `POST /loyalty/earn`, `POST /loyalty/redeem`, `/health`, `/login`, `POST /login`, `POST /logout`, `/diagnostics/sabotage` (404 prod / 500 debug).

Admin ERP (`/admin/*`, role Admin): dashboard, analytics, inventory(+low-stock, movements), menu(+86 toggle), purchase-orders(+receive), reservations(+create, confirm, checkout, no-show, cancel, update), restaurants(CRUD, per-restaurant analytics/menu/inventory/POs/reservations/reviews/staff/tables/zones/waitlist subroutes), reviews(moderate: approve/reject/reply), staff, tables, users, waitlist, zones.

SuperAdmin (`/superadmin/*`): dashboard, organizations(+edit, create/update), users, audit-logs.

Customer (`/user/*`, `/customer/*`): dashboard, export.

## Featured restaurants (seeded, B2C discover)

KOKOKS (Inasal), Dos Tres (Lutong Ulam), KripyPapi (Lechon), Kape & Pandesal, On D Wings (Chicken Wings), Samgyup sa Farm Fresca Indang (Grilled) — all Indang Cavite. Plus legacy tenants (Hiraya Bistro / Katipunan Grill) used by tests.

## Hard rules for every agent

- **DO NOT** kill/restart Docker, `orca`, or any process. DO NOT `git push`, `git commit`, or modify tracked source files. You MAY create new files ONLY under `dev/e2e/pw/` (your own script + `*_report.md`).
- **Data hygiene**: prefix every created record `e2e-<agent>-<ts>`; prefer far-future dates; clean up best-effort via UI delete/cancel routes at the end. Other agents share this DB — expect and tolerate unrelated rows; NEVER delete rows you didn't create.
- **DPA-2012 pseudonymity**: never write legal names; use `e2e-*` aliases only.
- **Report format**: end your script output and `*_report.md` with counts `PASS/FAIL/SKIP` and a table of every check: name, expected, actual, severity (BLOCKER/MAJOR/MINOR/NIT), evidence (screenshot path or DOM snippet).
- Save failure screenshots to `dev/e2e/pw/shots/<agent>/`.
- Non-interactive only; no `-i`, no pagers. Bash: quote paths (repo path contains spaces & `+`).

## Known pre-existing gaps (report as KNOWN-GAP, not bugs)

- No assign/clear table-status routes; `updateOrganization` ignores `is_active`; no feature-flag or session-revocation UI views.
- Portal tabs on `/login` are links, not a functional switcher.
