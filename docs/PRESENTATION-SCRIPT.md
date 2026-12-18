# EIMS Panel Presentation Script

> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).

A timed, click-by-click presentation runbook for the DCIT24 capstone defense,
told as **one continuous story**: a diner's evening becomes a restaurant's
morning shift becomes a platform operator's oversight — and every page in the
app gets shown because the story needs it. Pair this with
[DEMO-RUNBOOK.md](DEMO-RUNBOOK.md) (scenario details),
[USER-GUIDE.md](USER-GUIDE.md) (canonical route matrix + credentials), and
[GETTING-STARTED.md](GETTING-STARTED.md) (environment setup). Total runtime:
~20 minutes of presentation + Q&A buffer.

**Demo credentials** (all `Password123!`):

| Persona | Login | Story role |
|---|---|---|
| Guest → Customer | `customer@cvsu.edu.ph` | The diner (no account, then registers) |
| Restaurant admin | `manager@hirayabistro.ph` | Hiraya Bistro's manager — all feature flags on |
| Front-of-house | `foh@cvsu.edu.ph` | The floor staff who live in the ERP all shift |
| Kitchen | `kitchen@cvsu.edu.ph` | The line that only sees what it needs to see |
| Platform staff | `user@cvsu.edu.ph` | Minimal workspace, no ERP surfaces |
| SuperAdmin | `superadmin@cvsu.edu.ph` | The platform operator above all tenants |

**Before you start:**

```bash
just up            # or: docker compose up -d
just doctor        # verify containers healthy
curl -s localhost:8080/health   # expect "driver": "mysql" (or "sqlite" fallback)
```

Have **two browser windows** ready: one normal, one **incognito** (the second
customer / the isolation demo). Keep a terminal open for the chaos test.

---

## Act 0 — The Problem & The Machine (0:00–5:00)

### 0:00–2:00 — Hook

> "It's Friday night at a Filipino restaurant. The phone is ringing, the paper
> reservation log is a mess, a walk-in is arguing about a table, and the owner
> has no idea what's happening on the floor. EIMS — the Enterprise Information
> Management System — replaces all of that with one multi-tenant platform:
> discovery, booking, deposits, loyalty, floor plans, inventory, and staff
> roles — for every restaurant on it."

Show the landing page (`/`). Point out the live availability widget and the
theme switcher (top-right — try **Katipunan** "midnight salo-salo" for the
dark look; it persists per visitor).

### 2:00–5:00 — How it's built (90 seconds, while clicking)

> "Under the hood: clean-room vanilla PHP 8.3 — zero frameworks, zero npm,
> zero CDN. It runs air-gapped in an evaluation room with no internet."

- **Request lifecycle**: every request passes `CsrfMiddleware` →
  `AuthMiddleware` → `RoleMiddleware` → router (`src/public/index.php`).
- **Dual database resilience**: `App\Core\Database` abstracts MySQL 8 primary
  with an automatic SQLite fallback — we'll kill the database on stage later.
- **Pseudonymity**: RA 10173 / DPA 2012 — pseudonyms only, no legal names
  anywhere in code, paper, or docs.

---

## Act 1 — Maya's Friday Night (5:00–10:00)

*Every click is Maya, a customer with no account yet.*

### 5:00–6:30 — Discover

1. `/` → pick a party size and date → **Find your table** lands on
   `/restaurants` — the public directory.
2. On the filter bar, show the **Dietary Preference** picker: click it, check
   **Vegetarian** and **Gluten-Free** — it's a multi-select modal, not a
   dropdown. Submit the search: the whole directory narrows to exactly **2
   venues** (Hiraya Bistro and Kape Pandesal) — the query ANDs one `EXISTS`
   clause per tag against `menu_items.dietary_tags`, so a venue must satisfy
   *every* selected preference. (Verified live: `dietary=vegetarian,gluten-free`.)
3. Show the **Date** field too — same calendar-modal widget the booking form
   uses; past dates are disabled. Everything on this row is the same 44px
   control height — no more ragged select boxes.
4. Click **HIRAYA BISTRO** → `/restaurants/hiraya-bistro`. (Deliberate
   choice: this is the tenant our manager logs into in Act 2 — Maya's
   booking has to land somewhere *we* can show the staff side of.) The
   restaurant page embeds the whole booking form: calendar date picker,
   party-size stepper modal, and 15-minute time-slot picker.

### 6:30–8:00 — Book

5. Pick tonight, 7:00 PM, party of 4 → submit → land on the confirmation page
   (`/bookings/<token>`; the seed demo is `/bookings/res-demo-001`).
   Point out: the confirmation is a **bearer-token URL** — Maya doesn't need
   an account to manage her booking, and the GET is mail-scanner safe (only
   POST mutates state).
6. While she's here, flash the **Join waitlist** page
   (`/waitlist/tenant-hiraya-001/join`) and the live **position tracker**
   (`/waitlist/<token>/position`) — two more guest-facing surfaces that need
   no login. And `/discover/tenant-hiraya-001/reviews` shows the public
   reviews list + submission form for completed bookings.

### 8:00–10:00 — Maya becomes a customer

7. Sign in at `/login` as `customer@cvsu.edu.ph` / `Password123!` →
   `/customer/dashboard`. This is "My Account": deposit ledger with **signed
   centavos** (append-only — deposits can never be silently edited), loyalty
   points, booking history, waitlist entries.
8. Point at **Export My Data (CSV)** → `/user/export` — RA 10173 data
   portability, one click.
9. `/logout` (GET) shows a confirmation page first; the POST is CSRF-gated.
   Log back in as the same customer to continue — or stay logged in; the
   next act uses a different window anyway.

> **Transition line:** "That's the whole guest side — discovery, booking,
> waitlist, reviews, account, export. Now let's see what just landed on the
> restaurant's side of the counter."

---

## Act 2 — Hiraya Bistro's Morning Shift (10:00–15:00)

*Same booking, other side of the counter. Log in as
`manager@hirayabistro.ph` / `Password123!` in the second window — Hiraya admin
has every feature flag enabled.*

Walk the ERP sidebar top to bottom — this is a manager's actual morning:

1. **`/admin/dashboard`** — tenant ops overview; everything below is scoped
   to Hiraya's `org_id`.
2. **`/admin/reservations`** — Maya's 7 PM booking is on the board.
   Confirm → seat → checkout; each transition atomically releases or holds
   the slot. (The double-booking guard demo comes in Act 3.)
3. **`/admin/waitlist`** — the walk-in queue: add, notify, reorder. This is
   the staff-side mirror of the guest waitlist page Maya saw.
4. **`/admin/tables`** — the 12×8 floor-plan grid: drag tables, set capacity,
   status pills. **`/admin/zones`** groups them into dining zones.
5. **`/admin/menu`** — items, prices, dietary tags (that's where the tags
   Maya filtered on live). **`/admin/menu/86`** — the sold-out list; kitchen
   flips items here and the public menu syncs live.
6. **`/admin/inventory`** + **`/low-stock`** *(feature flag)* — ingredients,
   stock movements, low-stock alerts. **`/admin/purchase-orders`** *(flag)* —
   create a PO → mark received → stock updates.
7. **`/admin/staff`** *(flag)* — invite staff, assign role bitmask
   (Admin/FOH/Kitchen). This is where the next two demos come from.
8. **`/admin/analytics`** — six reports: turnover, peak hours, no-show rate,
   top items, revenue. Say: "this is the data the owner actually runs the
   restaurant on."
9. **`/admin/reviews`** — approve/reject/reply queue feeding the public
   reviews Maya saw.
10. **`/admin/settings`** — tenant bio, party-size limits, and the **mail
    transport test** button.
11. **`/admin/users`** — tenant-scoped account admin; **`/admin/restaurants`**
    — the venue records themselves (create/edit/show).

> **RBAC flex (30 seconds):** log in as `foh@cvsu.edu.ph` — the nav collapses
to floor-facing pages only (tables, zones, reservations, waitlist, menu): no
inventory, no POs, no staff, no settings. Then `kitchen@cvsu.edu.ph` — lands
straight on `/admin/menu/86` and sees only sold-out items, menu catalog, and
upcoming reservations. Same app, same database — the role bitmask decides
everything. `user@cvsu.edu.ph` gets `/user/dashboard`: a minimal workspace
with none of the ERP surfaces at all.

---

## Act 3 — The Platform & The Stress Tests (15:00–18:00)

### 15:00–16:00 — SuperAdmin's view

Log in as `superadmin@cvsu.edu.ph` → `/superadmin/dashboard` (**Control
Plane**). Four pages: dashboard, **Organizations** (provision tenants, toggle
feature flags — this is why Hiraya has inventory and Katipunan doesn't),
**User Directory** (cross-tenant accounts), **Audit Logs** (immutable
compliance ledger). This is the layer *above* multi-tenancy.

### 16:00–17:00 — The "money" demos (do not skip)

**Multi-tenant isolation** — incognito window, still logged in as the Hiraya
manager. Try to reach a Katipunan Grill resource directly. Every query is
scoped `WHERE org_id = ...`; you get 403/404. Say:

> "Tenant isolation isn't a filter in the UI — it's enforced in SQL."

**Double-booking guard** — two windows, same table, overlapping slot. First
wins; second is rejected by the `UNIQUE` constraint on
`reservation_slots` + driver-aware locking (`FOR UPDATE` on MySQL,
`BEGIN IMMEDIATE` on SQLite).

**Chaos failover** — terminal:

```bash
./dev/scripts/sh/test-failover-chaos.sh
```

Narrate: `/health` flips `mysql → sqlite → mysql` while the site keeps
serving — Maya can keep booking while the database is literally down.
Refresh `/login` mid-test if you want the audience to see it live.

### 17:00–18:00 — Defense-in-depth flexes (pick 2)

- **Error shield**: `APP_DEBUG=true` in `.env`, `docker compose up -d app`,
  then `curl localhost:8080/diagnostics/sabotage` → the ErrorHandler renders
  a sanitized diagnostic page instead of a stack trace. **Note:** with
  `APP_DEBUG=false` the route deliberately returns **404** — that 404 *is*
  the defense (attackers can't fingerprint it). Set it back to `false` after.
- **WCAG AA audit**: `docs/dev/audit/accessibility-report.md` — every route
  scored; show one AAA row.
- **Theming engine**: four palettes, fully re-themed design tokens; the theme
  Maya picked in Act 1 is the same system the ERP uses.
- **Specimen suite**: `just screenshot` → 35 routes × 3 viewports × 4 themes,
  full-page PNGs in `docs/specimens/screenshots/png/`.
- **SEO surfaces** (30-second flex): `/sitemap.xml` and `/robots.txt` are
  generated dynamically; `/health` is the JSON probe the chaos test uses.

---

## Act 4 — The Paper & The Close (18:00–20:00)

> "The monograph isn't a write-up after the fact — it's typeset from the live
> repository. Every listing in the appendix is `\lstinputlisting` of the
> actual source file, so it cannot drift from the code. And every page you
> just saw follows the same path: middleware → controller → tenant-scoped
> query → view."

Flip to `paper/main.pdf`: ERD, data dictionary, concurrency chapter, and the
**Third-Party Assets & License Credits** chapter (Commons photos, OFL fonts,
MIT code).

> "One codebase, two databases, six roles, four themes, zero external
dependencies — verified by chaos tests, not vibes."

---

## Appendix A — Coverage checklist (nothing missed)

Every GET surface, grouped by who sees it. If the panel asks "show me
*everything*" after the story, run down this list — most were already shown
in-story.

### Guest / public

| Page | URL | Shown in |
|---|---|---|
| Landing | `/` | Act 0 |
| Sign in | `/login` | Act 1 (also Act 3 chaos refresh) |
| Directory | `/restaurants` (+ `/discover` → 302 alias, `/discover/search`, `/customer` → same view) | Act 1 |
| Restaurant detail | `/restaurants/hiraya-bistro`, `/restaurants/kokoks`, `/restaurants/dos-tres` (+ `/discover/:id` → 301 to slug) | Act 1 |
| Booking form | `/bookings/new?restaurant_id=…` → 301s to restaurant page | Act 1 |
| Booking confirmation | `/bookings/<token>` (+ `/bookings/<token>/confirm` GET) | Act 1 |
| Waitlist join / track | `/waitlist/tenant-hiraya-001/join`, `/waitlist/<token>/position` | Act 1 |
| Reviews | `/discover/tenant-hiraya-001/reviews` | Act 1 |
| Email verify / invite | `/verify-email?token=…`, `/invite/<token>` → redirects | not shown — mention only |
| SEO / ops | `/sitemap.xml`, `/robots.txt`, `/health` | Act 3 flex |
| Sabotage diagnostic | `/diagnostics/sabotage` → 404 unless `APP_DEBUG=true` | Act 3 flex |

### Customer (`customer@cvsu.edu.ph`)

| Page | URL | Shown in |
|---|---|---|
| Dashboard | `/customer/dashboard` | Act 1 |
| Data export | `/user/export` (CSV) | Act 1 |
| Logout confirm | `/logout` | Act 1 |

### Restaurant ERP (`manager@hirayabistro.ph`)

| Page | URL | Shown in |
|---|---|---|
| Dashboard | `/admin/dashboard` | Act 2 |
| Restaurants CRUD | `/admin/restaurants` (+`/create`, `/:id`, `/:id/edit`) | Act 2 |
| Reservations | `/admin/reservations` (+ restaurant-scoped `/restaurants/:id/reservations`, `/create`, `/:res_id/edit`) | Act 2 |
| Waitlist | `/admin/waitlist` | Act 2 |
| Tables / floor plan | `/admin/tables` (+ restaurant-scoped variants) | Act 2 |
| Dining zones | `/admin/zones` | Act 2 |
| Menu catalog | `/admin/menu` | Act 2 |
| 86-list | `/admin/menu/86` | Act 2 (+ kitchen Act 2 RBAC flex) |
| Inventory | `/admin/inventory` + `/low-stock` *(flag)* | Act 2 |
| Purchase orders | `/admin/purchase-orders` *(flag)* | Act 2 |
| Staff RBAC | `/admin/staff` *(flag)* | Act 2 |
| Analytics ×6 | `/admin/analytics`, `/turnover`, `/peak-hours`, `/no-show-rate`, `/top-items`, `/revenue` | Act 2 |
| Review moderation | `/admin/reviews` | Act 2 |
| Settings | `/admin/settings` | Act 2 |
| Tenant users | `/admin/users` (+`/edit`) | Act 2 |

### Role-scoped quick hits

| Persona | Login | Pages |
|---|---|---|
| FOH | `foh@cvsu.edu.ph` | `/admin/tables`, `/admin/zones`, `/admin/reservations`, `/admin/waitlist`, `/admin/menu` — floor-facing nav only |
| Kitchen | `kitchen@cvsu.edu.ph` | `/admin/menu/86` (landing), `/admin/menu`, `/admin/reservations` |
| Platform staff | `user@cvsu.edu.ph` | `/user/dashboard`, `/user/export` — no ERP surfaces |

### SuperAdmin (`superadmin@cvsu.edu.ph`)

| Page | URL | Shown in |
|---|---|---|
| Control plane | `/superadmin/dashboard` | Act 3 |
| Organizations | `/superadmin/organizations` (+`/edit`) | Act 3 |
| User directory | `/superadmin/users` | Act 3 |
| Audit logs | `/superadmin/audit-logs` | Act 3 |

---

## Q&A ammo (anticipated questions)

- **"Why vanilla PHP?"** — zero supply-chain surface, air-gap safe, readable
  end-to-end for a capstone defense. ADR-001.
- **"What happens when MySQL dies?"** — automatic SQLite fallback; run
  `test-failover-chaos.sh` live if asked. Act 3 already showed it.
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
  satisfy *every* selected preference. Demo combo `vegetarian,gluten-free`
  narrows the directory to 2 venues; note no seeded venue has halal items, so
  `halal` alone returns an empty state (which is correct behavior).
- **"How do roles actually restrict access?"** — role bitmask checked in
  middleware per route group, plus `org_id` tenant scoping in every ERP
  query. FOH and Kitchen literally render different navs from the same code.

## Failure playbook

| Symptom | Fix |
|---|---|
| Site down | `docker compose ps` → `just doctor` → `docker compose up -d` |
| `/health` shows sqlite | MySQL container restarting; wait or `docker compose up -d db` |
| Login fails | Confirm seed ran: `just seed` (check `justfile` for exact recipe) |
| Theme looks broken | Hard-refresh (Ctrl+F5); check `data-theme` on `<html>` |
| `/diagnostics/sabotage` 404s during demo | Expected unless `APP_DEBUG=true`; flip `.env`, `docker compose up -d app` |
| Dietary modal looks unselected | It's a checkbox modal — selections live in the hidden `dietary` input; check **Done** to close |
