# EIMS Playwright E2E — Shared Agent Context

- **Repository hub**: [README.md](../../README.md)

Read this fully before writing or running any test.

## Target

- **BASE_URL**: `http://localhost:8080` (local Docker stack `eims_web`/`eims_app`/`eims_db`, MySQL primary + SQLite fallback).
- Health probe: `GET /health` → `{"status":"healthy","driver":"mysql"}` (driver may report sqlite in fallback).
- Remote production: `https://panlasangpinoy.ph` (same seeded dataset; verify read-only when testing remote).

## Playwright environment

- Python venv: `/tmp/eims-pw-venv/bin/python` (Playwright + Chromium).
- Run: `/tmp/eims-pw-venv/bin/python dev/e2e/pw/<script>.py`
- If the browser is missing: `/tmp/eims-pw-venv/bin/python -m playwright install chromium` once.
- Sync API: `from playwright.sync_api import sync_playwright`.

## Seeded Accounts (password `DemoPass!2026` for all)

| Role | Email | Lands on |
|---|---|---|
| SuperAdmin | `superadmin@panlasangpinoy.ph` | `/superadmin/dashboard` |
| Admin | `admin@panlasangpinoy.ph` | `/admin/dashboard` |
| Ops Admin | `ops@panlasangpinoy.ph` | `/admin/dashboard` |
| FrontOfHouse | `foh@panlasangpinoy.ph` | `/admin/tables` |
| Kitchen | `kitchen@panlasangpinoy.ph` | `/admin/menu/86` |
| Diner | `diner1@example.com` | `/customer/dashboard` |

Login: `POST /login` fields `email`, `password`, `_csrf`. Role is determined by the account's bitmask; redirect follows role.

## CSRF

Every mutating POST requires `_csrf` (form field or `X-CSRF-Token` header). In the browser, submit through the UI; for API calls use the same browser context/cookies and harvest the token from `meta[name="csrf-token"]` or `input[name="_csrf"]`. Missing/invalid token must yield 403 (red-team assertion).

## Seeded Venues

Ember & Rye (`ember-rye`, `tenant-ember-001`), Miso Modern (`miso-modern`, `tenant-miso-002`), Casa Verde Kitchen (`casa-verde`, `tenant-casa-003`), Tide & Tamarind (`tide-tamarind`, `tenant-tide-004`), Ocho Coffee Lab (`ocho-coffee-lab`, `tenant-ocho-005`), Saffron Courtyard (`saffron-courtyard`, `tenant-saffron-006`), Nori & Ash (`nori-ash`, `tenant-nori-007`), Banawe Noodle Bar (`banawe-noodle-bar`, `tenant-banawe-008`).

## Routes (see `src/public/index.php` for the authoritative table)

- Public: `/`, `/restaurants`, `/restaurants/:slug`, `/discover/:id/availability`, `/discover/:id/menu`, `/discover/:id/reviews`, `/bookings/new`, `POST /bookings`, `POST /bookings/lookup`, `/bookings/:token` (+ confirm/cancel/reschedule/checkout), `/waitlist/:restaurant_id/join`, `/waitlist/:token/position`.
- Console: `/admin/{dashboard,reservations,tables,zones,waitlist,menu,menu/86,staff,reviews,analytics,inventory,purchase-orders,settings,users,restaurants}`.
- Super admin: `/superadmin/{dashboard,organizations,users,audit-logs}` and CSV exports.
- Auth: `/login`, `/logout`, `/verify-email`, `/health`.

## Rules

- Prefer prefixing created records `e2e-<ts>`; use far-future dates; clean up created rows via UI/API where possible.
- Never delete rows you did not create.
- Non-interactive commands only; explicit-path git staging; no ticket IDs in code or commits.
- Report counts `PASS/FAIL/SKIP` and evidence per check.
