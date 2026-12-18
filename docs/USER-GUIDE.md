# Panlasang Pinoy — Route Access & User Journey Guide

> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).

How to reach every page in the system and how each role logs in and moves through it.
For evaluator-facing sabotage/resilience scenarios see [DEMO-RUNBOOK.md](DEMO-RUNBOOK.md);
for the full 160-route API registry see `paper/sections/08-route-api-spec.tex`.

Base URL: `http://localhost:8080` (Docker Compose stack: `app` + `db`).

---

## 1. Accounts & Login

All seeded accounts share the master password **`Password123!`**. Log in at `/login`
(email + password + CSRF token; the form is linked as **Sign In →** in the header for
guests, or type the URL directly).

| Role | Login (email) | Tenant / Organization | Lands on |
| :--- | :--- | :--- | :--- |
| SuperAdmin | `superadmin@cvsu.edu.ph` | CvSU Main Commissary | `/superadmin/dashboard` |
| Admin (Hiraya) | `manager@hirayabistro.ph` | Hiraya Bistro & Farm-to-Table | `/admin/dashboard` |
| Admin (Katipunan) | `admin@katipunangrill.ph` | Katipunan Grill & Smokehouse | `/admin/dashboard` |
| Admin (Kokoks) | `admin@kokoks.ph` | Kokoks Restaurant | `/admin/dashboard` |
| Admin (CvSU) | `admin@cvsu.edu.ph` or `manager@cvsu.edu.ph` | CvSU Main | `/admin/dashboard` |
| Staff / User | `user@cvsu.edu.ph` | CvSU Main | `/user/dashboard` |
| Front of House | `foh@cvsu.edu.ph` | Hiraya Bistro | `/admin/tables` (floor plan) |
| Kitchen | `kitchen@cvsu.edu.ph` | Hiraya Bistro | `/admin/menu/86` |
| Customer | `customer@cvsu.edu.ph` | Hiraya Bistro (portal) | `/customer/dashboard` |

Role masks: SuperAdmin `1`, Admin `2`, Staff `4`, FrontOfHouse `8`, Kitchen `16`,
Customer `32`. SuperAdmin bypasses all role checks; ERP routes additionally enforce
tenant scoping (`org_id`) so a Hiraya admin cannot touch Katipunan/Kokoks data.

### Logging out
Every authenticated header shows a **Logout** button (POST `/logout` with CSRF).
GET `/logout` renders a confirmation page first.

---

## 2. Route Access Matrix (canonical specimen routes)

Legend — **Public**: no login. **Role**: must be logged in as that role (others get
302 → `/login` or 403). ERP routes marked *(flag)* need the tenant feature flag on
(Hiraya admin has all flags enabled).

### Public & diner surface

| # | Path | Access | How to reach it |
| :-: | :--- | :--- | :--- |
| 1 | `/` | Public | Browser home; brand/logo or nav **Home** |
| 2 | `/restaurants` | Public | Nav **Discover Restaurants**; canonical target of legacy `/discover` (301) |
| 3 | `/restaurants/kokoks` | Public | `/restaurants` → click **Kokoks** card → restaurant detail |
| 4 | `/restaurants/dos-tres` | Public | `/restaurants` → click **Dos Tres** card → restaurant detail |
| 5 | `/bookings/new` | Public | Nav **Book a table ↗**; or card **View & book** (`?restaurant_id=` preselects) |
| 6 | `/bookings/res-demo-001` | Public | Confirmation page reached after completing a booking (demo seed ref) |
| 7 | `/waitlist/tenant-kokoks-003/join` | Public | Kokoks detail page → **Join waitlist** |
| 9 | `/login` | Public | Nav **Sign In →** |
| 11 | `/discover` | Public | Legacy alias → 301 redirect to `/restaurants` |
| 32 | `/health` | Public | Direct URL; JSON liveness/driver probe |
| 33 | `/sitemap.xml` | Public | Direct URL; SEO sitemap |
| 34 | `/robots.txt` | Public | Direct URL; crawler policy |
| 35 | `/diagnostics/sabotage` | Public* | Hidden diagnostic; 404 unless `APP_DEBUG=true` (then 500 demo) |

### Customer account surface

| # | Path | Access | How to reach it |
| :-: | :--- | :--- | :--- |
| 8 | `/customer/dashboard` | Customer | Login as `customer@cvsu.edu.ph` → dashboard link |
| 10 | `/logout` | Any session | Header **Logout** (GET shows confirm page) |

### Restaurant ERP surface (`/admin/*`)

All require an Admin/FOH/Kitchen session scoped to the tenant. Hiraya admin
(`manager@hirayabistro.ph`) reaches everything via the ERP sidebar/topbar.

| # | Path | Access | How to reach it |
| :-: | :--- | :--- | :--- |
| 12 | `/admin/dashboard` | Admin+ | Post-login landing; sidebar **Dashboard** |
| 13 | `/admin/restaurants` | Admin+ | Sidebar restaurant settings entry |
| 14 | `/admin/reservations` | Admin/FOH/Kitchen | Sidebar **Reservations** |
| 15 | `/admin/tables` | Admin/FOH *(flag)* | Sidebar **Tables & Floor** / **Floor Plan & Tables** |
| 16 | `/admin/zones` | Admin/FOH *(flag)* | Sidebar **Zones** / **Dining Zones** |
| 17 | `/admin/menu` | Admin/FOH/Kitchen | Sidebar **Menu & Availability** / **Menu Catalog** |
| 18 | `/admin/menu/86` | Kitchen+ | Sidebar **Sold-Out Items** (kitchen landing) |
| 19 | `/admin/inventory` | Admin *(flag)* | Sidebar inventory entry (Hiraya only) |
| 20 | `/admin/purchase-orders` | Admin *(flag)* | Sidebar purchase orders (Hiraya only) |
| 21 | `/admin/waitlist` | Admin/FOH | Sidebar **Waitlist** / **Waitlist Queue** |
| 22 | `/admin/staff` | Admin *(flag)* | Sidebar **Staff RBAC** |
| 23 | `/admin/analytics` | Admin | Sidebar **Analytics** |
| 24 | `/admin/reviews` | Admin | Sidebar **Reviews** |
| 25 | `/admin/settings` | Admin | Sidebar settings entry |
| 26 | `/admin/users` | Admin | Sidebar **Users** |

### Platform superadmin surface (`/superadmin/*`)

Requires `superadmin@cvsu.edu.ph`; header nav shows **Control Plane** items.

| # | Path | Access | How to reach it |
| :-: | :--- | :--- | :--- |
| 27 | `/superadmin/dashboard` | SuperAdmin | Post-login landing; nav **Control Plane** |
| 28 | `/superadmin/organizations` | SuperAdmin | Nav **Organizations** |
| 29 | `/superadmin/users` | SuperAdmin | Nav **User Directory** |
| 30 | `/superadmin/audit-logs` | SuperAdmin | Nav **Audit Logs** |

### Staff workspace surface

| # | Path | Access | How to reach it |
| :-: | :--- | :--- | :--- |
| 31 | `/user/dashboard` | Staff/User+ | Login as `user@cvsu.edu.ph` → nav **Workspace**; also `/user/export` (RA 10173 data export) |

---

## 3. User Journeys

### 3.1 Guest → Diner (no account)

1. Open `/` — hero, steps (Discover → Reserve → Enjoy), restaurant strip.
2. **Discover Restaurants** (`/restaurants`) or click a food cover → detail page
   (`/restaurants/<slug>`) with menu, hours, rating, dietary tags.
3. **Book a table ↗** (`/bookings/new?restaurant_id=…`) → pick date/time (15-minute
   snapped slots), party size, contact details → submit → confirmation page with
   booking reference + manage/cancel links (opaque bearer token, no account needed).
4. **Find My Booking** (header) → look up by reference/token; or **Join waitlist**
   on a full restaurant (`/waitlist/<tenant>/join`).
5. Optional: switch theme via the header **Theme:** selector
   (Panlasang Pinoy / Midnight Salo-Salo / Manila Bistro / Katipunan Grill) —
   persisted in `localStorage` + cookie.

### 3.2 Registered Customer

1. `/login` → `customer@cvsu.edu.ph` / `Password123!` → lands on customer dashboard.
2. Nav: **Discover Restaurants**, **Book a table ↗**, **My Account**, **Export Data**.
3. Book tables, join/cancel waitlist entries, accrue loyalty points and manage
   deposit holds from the dashboard; download personal data export (RA 10173).

### 3.3 Restaurant Admin (e.g., Hiraya Bistro)

1. `/login` → `manager@hirayabistro.ph` / `Password123!` → `/admin/dashboard`.
2. Daily ops via ERP sidebar: **Reservations** (approve/seat/complete — atomic slot
   release), **Waitlist**, **Tables & Floor** + **Zones** (12×8 grid, status pills),
   **Menu & Availability** + **86** sold-out toggles, **Inventory** +
   **Purchase Orders** (flag-gated), **Staff RBAC** (invite/role masks),
   **Analytics**, **Reviews** (moderate), **Users**, **Settings**.
3. All queries are tenant-scoped: cross-tenant IDs return 403/404.

### 3.4 Front-of-House staff

1. `/login` → `foh@cvsu.edu.ph` / `Password123!`.
2. Sees only floor-facing nav: **Floor Plan & Tables**, **Dining Zones**,
   **Reservations**, **Waitlist Queue**, **Menu Availability** — seat parties,
   manage the walk-in queue, flip item availability.

### 3.5 Kitchen staff

1. `/login` → `kitchen@cvsu.edu.ph` / `Password123!` → lands on `/admin/menu/86`.
2. Nav: **Sold-Out Items**, **Menu Catalog**, **Upcoming Reservations** — mark
   items 86'd, check what services are coming.

### 3.6 Platform Staff / User

1. `/login` → `user@cvsu.edu.ph` / `Password123!` → `/user/dashboard` (**Workspace**).
2. Basic operational views + **Data Export**; no ERP or admin surfaces.

### 3.7 SuperAdmin (platform operator)

1. `/login` → `superadmin@cvsu.edu.ph` / `Password123!` → `/superadmin/dashboard`.
2. Nav: **Control Plane**, **Organizations** (provision tenants, toggle feature
   flags: floor plan, inventory ERP, deposits, loyalty), **User Directory**
   (cross-tenant accounts), **Audit Logs** (immutable compliance ledger).

### 3.8 Evaluator resilience check (optional)

- `docker compose stop db` → app degrades to the SQLite replica (`/health` reports
  `degraded`); writes keep working. `docker compose start db` → recovers to MySQL.
- `/diagnostics/sabotage` only renders when `APP_DEBUG=true` (otherwise 404).
