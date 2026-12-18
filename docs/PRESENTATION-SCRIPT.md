# EIMS Panel Presentation Script

> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).

A timed, click-by-click presentation runbook for the DCIT24 capstone defense.
Pair this with [DEMO-RUNBOOK.md](DEMO-RUNBOOK.md) (scenario details) and
[GETTING-STARTED.md](GETTING-STARTED.md) (environment setup). Total runtime:
~20 minutes of presentation + Q&A buffer.

**Before you start:**

```bash
just up            # or: docker compose up -d
just doctor        # verify containers healthy
curl -s localhost:8080/health   # expect "driver": "mysql" (or "sqlite" fallback)
```

Have two browser windows ready: one normal, one **incognito** (for the
multi-tenant isolation demo). Keep a terminal open for the chaos test.

---

## 0:00–2:00 — Hook & Problem (slides or live)

> "Filipino restaurants still run reservations on paper logs and phone calls.
> Walk-ins collide with bookings, deposits are IOUs, and owners can't see
> floor status in real time. EIMS — the Enterprise Information Management
> System — is a multi-tenant restaurant ERP and reservation platform built
> for exactly this."

Show the landing page (`http://localhost:8080/`). Point out: curated
restaurant discovery, live availability widget, theme switcher (top-right —
try **Katipunan** "midnight salo-salo" for the dark look).

## 2:00–5:00 — Architecture in 90 seconds

> "Clean-room vanilla PHP 8.3 — zero frameworks, zero npm runtime, zero CDN.
> Everything is self-hosted so it runs air-gapped in an evaluation room with
> no internet."

Hit these talking points while clicking:

- **Request lifecycle**: every request passes `CsrfMiddleware` → `AuthMiddleware`
  → `RoleMiddleware` → router (`src/public/index.php`).
- **Dual database resilience**: `App\Core\Database` abstracts MySQL 8 primary
  with an automatic SQLite fallback (`storage/fallback.sqlite`).
- **Pseudonymity**: RA 10173 / DPA 2012 — the paper and repo use pseudonyms
  only; no legal names anywhere.

## 5:00–9:00 — Live customer booking flow

1. `/` → pick a party size/date → **Find your table**.
2. `/restaurants` → open **KOKOKS** (`/restaurants/kokoks`).
3. Book a table; show the confirmation at `/bookings/res-demo-001`.
4. Log in as `customer@cvsu.edu.ph` / `Password123!` → **My Account**:
   deposit ledger (signed centavos, append-only) + loyalty points.

## 9:00–13:00 — The "money" demos (do not skip)

**Multi-tenant isolation** — incognito window, log in as
`manager@hirayabistro.ph`. Try to reach a Katipunan Grill resource. Every
query is scoped `WHERE org_id = ...`; you get 403/404. Say:

> "Tenant isolation isn't a filter in the UI — it's enforced in SQL."

**Double-booking guard** — two windows, same table, overlapping slot. First
wins; second is rejected by the `UNIQUE` constraint on
`reservation_slots` + driver-aware locking (`FOR UPDATE` / `BEGIN IMMEDIATE`).

**Chaos failover** — terminal:

```bash
./dev/scripts/sh/test-failover-chaos.sh
```

Narrate: `/health` flips `mysql → sqlite → mysql` while the site keeps
serving. Refresh `/login` mid-test if you want the audience to see it live.

## 13:00–16:00 — Defense-in-depth flexes (pick 2)

- **Error shield**: `APP_DEBUG=true` in `.env`, `docker compose up -d app`,
  then `curl localhost:8080/diagnostics/sabotage` → the ErrorHandler renders
  a sanitized diagnostic page instead of a stack trace. Set it back to
  `false` afterward.
- **WCAG AA audit**: `docs/dev/audit/accessibility-report.md` — every route
  scored; show one AAA row.
- **Theming engine**: switch themes live; mention the B2C design tokens are
  fully re-themed per palette.
- **Specimen suite**: `just screenshot` → 35 routes × 3 viewports × 4 themes,
  full-page PNGs in `docs/specimens/screenshots/png/`.

## 16:00–18:00 — Paper & provenance

> "The monograph isn't a write-up after the fact — it's typeset from the live
> repository. Every listing in the appendix is `\lstinputlisting` of the
> actual source file, so it cannot drift from the code."

Flip to `paper/main.pdf`: ERD, data dictionary, concurrency chapter, and the
new **Third-Party Assets & License Credits** chapter (Commons photos, OFL
fonts, MIT code).

## 18:00–20:00 — Close

> "One codebase, two databases, five roles, four themes, zero external
dependencies — verified by chaos tests, not vibes."

---

## Q&A ammo (anticipated questions)

- **"Why vanilla PHP?"** — zero supply-chain surface, air-gap safe, readable
  end-to-end for a capstone defense. ADR-001.
- **"What happens when MySQL dies?"** — automatic SQLite fallback; run
  `test-failover-chaos.sh` live if asked.
- **"Is customer data safe?"** — bcrypt/argon2id hashes, `hash_equals`,
  session regeneration on login, uniform auth errors, CSRF on all
  state-changing requests, DPA-2012 pseudonymity in all published artifacts.
- **"How do I deploy without Docker?"** — `dist/dcit24-resto-erp-xampp.zip`;
  import `database/dcit24_resto_erp.sql` into phpMyAdmin (DEMO-RUNBOOK §4).

## Failure playbook

| Symptom | Fix |
|---|---|
| Site down | `docker compose ps` → `just doctor` → `docker compose up -d` |
| `/health` shows sqlite | MySQL container restarting; wait or `docker compose up -d db` |
| Login fails | Confirm seed ran: `just seed` (check `justfile` for exact recipe) |
| Theme looks broken | Hard-refresh (Ctrl+F5); check `data-theme` on `<html>` |
