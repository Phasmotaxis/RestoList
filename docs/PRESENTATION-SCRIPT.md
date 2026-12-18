# EIMS Panel Presentation Script

> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).

A timed, click-by-click presentation runbook for the DCIT24 capstone defense.
Pair this with [DEMO-RUNBOOK.md](DEMO-RUNBOOK.md) (scenario details),
[USER-GUIDE.md](USER-GUIDE.md) (canonical route matrix + credentials), and
[GETTING-STARTED.md](GETTING-STARTED.md) (environment setup). Total runtime:
~20 minutes of presentation + Q&A buffer, plus an optional page-blitz appendix
that touches every remaining route once.

**Demo credentials** (all `Password123!`):

| Persona | Login | Lands on |
|---|---|---|
| Customer | `customer@cvsu.edu.ph` | `/customer/dashboard` |
| Restaurant admin (all feature flags) | `manager@hirayabistro.ph` | `/admin/dashboard` |
| Front-of-house | `foh@cvsu.edu.ph` | floor-facing ERP nav |
| Kitchen | `kitchen@cvsu.edu.ph` | `/admin/menu/86` |
| Platform staff | `user@cvsu.edu.ph` | `/user/dashboard` |
| SuperAdmin | `superadmin@cvsu.edu.ph` | `/superadmin/dashboard` |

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
2. `/restaurants` → open **KOKOKS** (`/restaurants/kokoks`). The restaurant
   detail page embeds the booking form: date picker is a **calendar modal**
   (same widget as everywhere else), party size opens a **stepper modal**,
   and the **Dietary Preference** filter is now a **multi-select modal** —
   check Vegan + Halal and the directory only returns venues with both.
3. Book a table; land on the confirmation page (`/bookings/<token>`, e.g.
   `/bookings/res-demo-001` for the seed demo).
4. Log in as `customer@cvsu.edu.ph` / `Password123!` → **My Account**
   (`/customer/dashboard`): deposit ledger (signed centavos, append-only),
   loyalty points, booking history, and the RA 10173 **Export Data** link.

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
  a sanitized diagnostic page instead of a stack trace. **Note:** with
  `APP_DEBUG=false` (production) the route deliberately returns **404** —
  that 404 *is* the defense. Set it back to `false` afterward.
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
**Third-Party Assets & License Credits** chapter (Commons photos, OFL
fonts, MIT code).

## 18:00–20:00 — Close

> "One codebase, two databases, five roles, four themes, zero external
dependencies — verified by chaos tests, not vibes."

---

## Appendix A — Every page, at least once (page blitz)

If the panel asks "show me everything," run this blitz. Public pages need no
login; ERP pages use `manager@hirayabistro.ph` (Hiraya admin has every
feature flag enabled — floor plan, inventory ERP, deposits, loyalty).

### Public / diner surface

| Page | URL | What to point at |
|---|---|---|
| Landing | `/` | Hero, steps, live availability widget, theme switcher |
| Sign in | `/login` | Unified auth — same form for all six roles |
| Restaurant directory | `/restaurants` | Filter bar: search, cuisine chips, **multi-select dietary modal**, **calendar date modal**, party size; responsive card grid |
| Directory search | `/discover/search` | Legacy-compatible search endpoint view |
| Restaurant detail | `/restaurants/kokoks`, `/restaurants/dos-tres` | Embedded booking form (calendar + party + time pickers), menu sync, dietary tags, reviews |
| Booking form | `/bookings/new?restaurant_id=<id>` | 301s to the restaurant page — booking lives there now |
| Booking confirmation | `/bookings/<token>` | Reference, slot summary, confirm/cancel/checkout actions; GET is mail-scanner safe |
| Waitlist join | `/waitlist/<tenant>/join` | Walk-in queue signup (e.g. `/waitlist/tenant-kokoks-003/join`) |
| Waitlist tracking | `/waitlist/<token>/position` | Live position + cancel for the guest |
| Review list + form | `/discover/<id>/reviews` | Public approved-reviews list + submission tied to a completed booking |
| Email verification | `/verify-email?token=…` | Token-gated verify + resend; `/invite/<token>` redirects here for staff invites |
| SEO surfaces | `/sitemap.xml`, `/robots.txt` | Generated dynamically by `SeoController` |
| Health probe | `/health` | JSON: driver, fallback_active, version — used by chaos test |
| Sabotage diagnostic | `/diagnostics/sabotage` | **404 by design** unless `APP_DEBUG=true` (then sanitized 500 demo) |
| Legacy alias | `/discover` | 302 → `/restaurants` |

### Customer account (`customer@cvsu.edu.ph`)

| Page | URL | What to point at |
|---|---|---|
| Customer portal index | `/customer` | Delegates to the discovery directory for guests |
| Customer dashboard | `/customer/dashboard` | Deposit ledger (signed centavos, append-only), loyalty points, bookings, waitlist |
| Data export | `/user/export` | RA 10173 portability download (CSV) — linked from the dashboard |
| Logout confirm | `/logout` | GET shows confirmation; POST actually logs out (CSRF-gated) |

### Restaurant ERP (`manager@hirayabistro.ph`, tenant-scoped)

| Page | URL | What to point at |
|---|---|---|
| ERP dashboard | `/admin/dashboard` | Tenant ops overview |
| Restaurants CRUD | `/admin/restaurants` (+`/create`, `/:id`, `/:id/edit`) | Tenant's venue records |
| Reservations board | `/admin/reservations` (+ restaurant-scoped `/:id/reservations`, `/create`, `/:res_id/edit`) | Confirm/seat/checkout/no-show lifecycle; atomic slot release |
| Waitlist queue | `/admin/waitlist` | Walk-in queue, notify, reorder |
| Floor plan tables | `/admin/tables` (+ restaurant-scoped variants) | 12×8 coordinate grid, capacity, status |
| Dining zones | `/admin/zones` | Zone CRUD feeding the floor plan |
| Menu catalog | `/admin/menu` | Items, prices, dietary tags |
| 86-list | `/admin/menu/86` | Sold-out toggles — kitchen landing page |
| Inventory | `/admin/inventory` + `/low-stock` *(flag)* | Ingredients, stock movements, alerts |
| Purchase orders | `/admin/purchase-orders` *(flag)* | PO create → receive flow |
| Staff RBAC | `/admin/staff` *(flag)* | Invite staff, role bitmask assignment |
| Analytics | `/admin/analytics` + `/turnover`, `/peak-hours`, `/no-show-rate`, `/top-items`, `/revenue` | Six report views |
| Review moderation | `/admin/reviews` | Approve/reject/reply queue |
| Tenant settings | `/admin/settings` | Bio, party-size limits, **mail transport test** |
| User management | `/admin/users` (+`/edit`) | Tenant-scoped account admin |

### Platform superadmin (`superadmin@cvsu.edu.ph`)

| Page | URL | What to point at |
|---|---|---|
| Control plane | `/superadmin/dashboard` | Cross-tenant platform health |
| Organizations | `/superadmin/organizations` (+`/edit`) | Provision tenants, toggle feature flags |
| User directory | `/superadmin/users` | Cross-tenant account list |
| Audit logs | `/superadmin/audit-logs` | Immutable compliance ledger |

### Other roles (quick hits)

| Page | Login | URL | What to point at |
|---|---|---|---|
| Staff workspace | `user@cvsu.edu.ph` | `/user/dashboard` | Minimal ops views, no ERP surfaces |
| FOH floor view | `foh@cvsu.edu.ph` | `/admin/tables`, `/admin/reservations`, `/admin/waitlist`, `/admin/menu` | Floor-facing nav only — no inventory/POs/staff/settings |
| Kitchen view | `kitchen@cvsu.edu.ph` | `/admin/menu/86`, `/admin/menu`, `/admin/reservations` | Lands on sold-out list; sees upcoming services |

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
- **"Why does /diagnostics/sabotage 404?"** — deliberate: the fault-injection
  route only exists when `APP_DEBUG=true`; in production it renders the same
  404 as any unknown path so attackers can't fingerprint it.
- **"How does multi-select dietary filtering work?"** — the modal submits one
  comma-separated `dietary` param; the controller splits it and ANDs one
  `EXISTS` clause per tag against `menu_items.dietary_tags`, so a venue must
  satisfy *every* selected preference.

## Failure playbook

| Symptom | Fix |
|---|---|
| Site down | `docker compose ps` → `just doctor` → `docker compose up -d` |
| `/health` shows sqlite | MySQL container restarting; wait or `docker compose up -d db` |
| Login fails | Confirm seed ran: `just seed` (check `justfile` for exact recipe) |
| Theme looks broken | Hard-refresh (Ctrl+F5); check `data-theme` on `<html>` |
| `/diagnostics/sabotage` 404s during demo | Expected unless `APP_DEBUG=true`; flip `.env`, `docker compose up -d app` |
