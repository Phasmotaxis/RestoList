# PHASMOTAXIS — Phasmotaxis Restaurant Reservation: Product Requirements Document


> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).
**University**: Cavite State University - Main Campus  
**College**: College of Engineering and Information Technology (CEIT)  
**Department**: Department of Information Technology (DIT)  
**Course**: DCIT 24 - Information Management  
**Academic Term**: 1st Semester, Academic Year 2026-2027  
**Submission Date**: December 18, 2026  
**Author**: Phasmotaxis Development Team (EIMS engine)  
**Version**: 2.0.0  
**Status**: Locked for Waves 0–3 implementation; UI overhaul spec ratified  

---

## 1. Product Vision & Problem Statement

**PHASMOTAXIS** (Phasmotaxis Restaurant Reservation) is a multi-tenant restaurant reservation marketplace and enterprise resource planning platform engineered for a rigorous academic evaluation and live oral panel defense at Cavite State University.

**Brand identity**: Circular ✦ emblem, tagline *"Lasang Pinoy. Sarap Pinoy. Sama-sama."* The public storefront is **PHASMOTAXIS**; the restaurant-facing admin console is branded **phasmotaxisflow.** (with a lime `.` accent). The name fuses *phasma* (light) and *taxis* (movement/order): light guiding guests to a table and guiding kitchens, floors, and ledgers through one system.

**Domain**: Filipino restaurant reservation marketplace + restaurant enterprise resource planning — multi-location inventory management, staff scheduling, live table-status operations, supplier/procurement management, and audit-trail financial reconciliation.

**Problem**: Independent restaurants and restaurant chains manage reservations, table layout, menus, waitlists, and finances across disconnected tools (paper, spreadsheets, generic booking sites). None enforce tenant isolation, concurrency-safe booking, immutable financial ledgers, or offline deployability — all requirements for the DCIT 24 Information Management capstone. Diners additionally have no curated Filipino-food discovery surface.

**Solution**: A single self-hosted platform serving three isolated user spaces — a **B2C Public Storefront & Diner Self-Service** (PHASMOTAXIS), a **B2B Restaurant Client ERP** (phasmotaxisflow.), and a **Platform SuperAdmin Console** — built on native PHP 8.3 with zero external backend frameworks, styled by the Phasmotaxis Design System (see [DESIGN.md](DESIGN.md)).

---

## 2. Target Users & Personas

### 2.1 SuperAdmin (Platform Operator) — phasmotaxisflow. Console
- Operates the entire platform across all tenant organizations.
- Manages organizations (restaurants), subscription tiers, per-tenant feature flags, audit logs, admin invitations, and emergency session revocation.
- Unrestricted cross-tenant governance per ADR-006; `Admin` roles remain mathematically bound to `tenant_id`/`org_id` boundaries.

### 2.2 Restaurant Staff (Admin / Manager / Staff / FrontOfHouse / Kitchen) — phasmotaxisflow. ERP
- **Admin**: Tenant administrator; manages dining zones, tables, reservations, waitlist, digital menu & 86-list, staff RBAC, analytics, and reviews for their restaurant(s).
- **Manager**: Restaurant-scoped operator with full ERP capabilities.
- **Staff**: Self-service shift view and personal data export.
- **FrontOfHouse** (bitmask `ROLE_FRONTOFHOUSE = 8`): Servers and hosts; can edit reservations, manage the live table-status board and floor plan, cannot manage staff.
- **Kitchen** (bitmask `ROLE_KITCHEN = 16`): Chefs and prep; can view orders and toggle 86-item availability, cannot book reservations.

### 2.3 Customer Diner — PHASMOTAXIS Public Storefront
- Unauthenticated visitor or email-based account.
- Discovers curated Filipino restaurants (Inasal, Lutong Ulam, Lechon, Pandesal & Kape, Chicken Wings, Grilled), browses live digital menus (honoring 86-lists), books tables at 15-minute slots, joins waitlists with auto-backfill, submits reviews, and uses deposits/loyalty when feature-gated on.
- Uses guest self-service "Find my booking" to look up, modify, or cancel a reservation (releasing `reservation_slots` so waitlist backfill can proceed) — no account required.
- **Privacy invariant**: The storefront never reveals internal floor-plan coordinates or physical table layouts — availability is surfaced as abstract counts and a live-filtered "Available table" select only.

---

## 3. Functional Requirements

### 3.1 SuperAdmin Portal (Userspace 1 — Platform Console)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| FR-SA-01 | List, create, edit, and archive organizations | Org CRUD persists with audit log entry; archive is soft (no row deletion). |
| FR-SA-02 | Toggle per-organization feature flags | Flags: `enable_floor_plan`, `enable_inventory_erp`, `enable_deposits`, `enable_loyalty`. Disabled features return HTTP 404 at runtime via `FeatureFlagService::isEnabled`. |
| FR-SA-03 | Cross-tenant audit log inspection | `audit_logs` queryable by org, actor, action, and date range. |
| FR-SA-04 | Issue hashed admin invites | `org_invites` stores `invite_code_hashed` only; raw codes never persisted. |
| FR-SA-05 | Revoke active sessions | Session revocation immediately invalidates tokens. |
| FR-SA-06 | SuperAdmin dashboard | Aggregates active orgs, user counts, recent audit events, tenant sessions. |

### 3.2 Restaurant Client ERP (Userspace 2 — phasmotaxisflow.)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| FR-ERP-01 | Live table-status board | 4-column `.live-table-grid` of status cards (available/reserved/occupied/cleaning) plus `.table-status-summary` counters; per-table assign/clear actions write through `TableAllocator` and audit log. |
| FR-ERP-02 | 12×8 dining-zone floor plan grid | Zones and tables stored with grid coordinates; CSP-compliant semantic grid classes (`.floor-plan-grid`, `.gc-1`–`.gc-12`, `.gr-1`–`.gr-8`); rendered when `enable_floor_plan` is on. |
| FR-ERP-03 | Table management | Capacity, combinable flag, coordinates, active state; live occupancy display (available/reserved/occupied/cleaning/cancelled). |
| FR-ERP-04 | Reservation creation & allocation | Party size + time window snapped to 15-minute boundaries (`:00/:15/:30/:45`); atomic allocation via `TableAllocator`. |
| FR-ERP-05 | Double-booking prevention | `UNIQUE KEY (org_id, table_id, slot_start_utc)` on `reservation_slots`; driver-aware locking (`SELECT ... FOR UPDATE` on MySQL, `BEGIN IMMEDIATE` on SQLite). |
| FR-ERP-06 | Reservation lifecycle | Edit / confirm / seat / complete / no-show / cancel transitions; cancellation frees slot buckets, writes audit log, triggers waitlist backfill. `noShow` transitions status to `no_show` and releases slots. |
| FR-ERP-07 | Reservations table UX | Search/filter/sortable table with CSV export and per-row lifecycle actions. |
| FR-ERP-08 | Waitlist & walk-ins | Position tracking, email notification stub, automated backfill when a table frees. |
| FR-ERP-09 | Digital menu & 86-list | Per-restaurant menu items with numbered `.digital-menu-list` presentation (01/02 index, ● Available / Sold Out 86-status, ₱ prices); 86 toggles sync to the storefront in real time; audit-logged with actor and reason. |
| FR-ERP-10 | Staff RBAC | Bitmask roles enforced by `RoleMiddleware`; unauthorized actions abort with HTTP 403. |
| FR-ERP-11 | Analytics | Turnover %, peak hours, no-show %, revenue, top items — computed from `reservations`, `menu_items`, and ledgers. |
| FR-ERP-12 | Review moderation | Staff review/moderate diner's restaurant reviews. |
| FR-ERP-13 | Checkout & settlement pipeline | `ReservationController::checkout` / `BookingFlowController::checkout` enforce role authorization, deposit settlement deduction, slot release (`TableAllocator::completeReservation`), and loyalty accrual (`LoyaltyLedgerService::earnPoints`). |
| FR-ERP-14 | Inventory & recipe ERP (feature-gated) | `ingredients`, `stock_movements`, recipes/BOM, and purchase orders; `stock_movements` is an immutable append-only movement ledger. |
| FR-ERP-15 | Settings | `.settings-layout` panels with `.setting-toggle` switches bound to per-tenant preferences and feature flags. |

### 3.3 Customer Diner Portal — PHASMOTAXIS Public Storefront (Userspace 3)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| FR-CU-01 | Editorial storefront | `.reference-page` layout: sticky 76px `#203c2b` `.ref-header` (✦ PHASMOTAXIS brand, nav Our story / Restaurants / Experience / Guest notes, Admin / Super Admin / My Bookings links, gold pill "Book a table ↗", mobile `.ref-links.mobile-open` drawer), `.ref-hero` serif headline with italic `<em>`, 4-column asymmetric `.ref-gallery`, floating ivory `.ref-booking` bar (PARTY SIZE / DATE / TIME / FIND A PLACE + "Find your table →"), and `.ref-trust` strip "✦ CURATED RESTAURANTS · ✦ EASY ONLINE BOOKING · ✦ MADE FOR GOOD MOMENTS". |
| FR-CU-02 | Featured partner showcase | Seed/showcase six featured restaurants — KOKOKS, Dos Tres, KripyPapi, Kape & Pandesal, On D Wings, Samgyup sa Farm Fresca Indang — each with cuisine tag, Indang Cavite location, price tier, rating, and a 5-item signature menu (see §3.5). Existing test tenants (Hiraya Bistro, Katipunan Grill) and all eval accounts (`Password123!`) remain compatible. |
| FR-CU-03 | Restaurant discovery & filtering | `.ref-discover` + `.ref-restaurants` 3-column grid; cuisine filter chips (All, Inasal, Lutong Ulam, Lechon, Pandesal & Kape, Chicken Wings, Grilled), search/sort controls, "X tables available today" badge, View & book action. |
| FR-CU-04 | Restaurant storefront & digital menu | Per-restaurant page with numbered `.digital-menu-list` (01/02 index numbers, ● Available / Sold Out 86-status, ₱ prices) plus the reservation form. |
| FR-CU-05 | Booking flow | Reservation form wired to `TableAllocator` + `CsrfMiddleware`: Date (PHT), Party Size (1–20), Hour select (`09`–`22`) + 15-Minute Window select (`00`/`15`/`30`/`45` buckets) in a `.time-split-group`, a `Pick Time ▾` sliding `.time-picker-modal` with synchronized hour/quarter-hour columns and a live availability pill, preferred dining zone, name/email/phone, dietary notes, special request, optional deposit. `BookingFlowController` accepts `date`+`hour`+`minute` (or `date`+`time`) as the canonical guest contract plus `start_at`/`start_at_utc`; the hidden `start_at_utc` field is synced by `app.js` for JS-enhanced submits. Errors return HTTP 422 with field-level messages; double-booking race returns a deterministic "table unavailable" state. |
| FR-CU-06 | Guest self-service booking lookup | "Find my booking" lookup by confirmation reference/email: view, confirm, cancel, or check out; `GET /bookings/:token/confirm` renders a non-mutating interstitial (POST performs the change), and cancel/checkout require guest-email re-verification. Cancellation releases `reservation_slots` rows and triggers waitlist backfill. No account required. |
| FR-CU-07 | Waitlist portal | Remote waitlist join/cancel mirroring ERP waitlist; auto-backfill notification stub when a matching slot frees. |
| FR-CU-08 | Reviews & ratings | `.ref-reviews` grid + "Write a review"; 1–5 rating + optional text, post-dining window (24h), length/spam heuristic moderation, admin reply. |
| FR-CU-09 | Experience band & concierge | `.ref-experience` 3-step band ("Salo-Salo Starts Here" narrative, `.ref-about` with 4.9 ★★★★★ badge) and floating ✦ "Ask us" `.guest-chat-panel` backed by the deterministic concierge endpoint `/api/concierge`. |
| FR-CU-10 | Deposits & loyalty (feature-gated) | Immutable append-only `deposit_ledger` / `loyalty_ledger`; balances computed via `SUM(amount_centavos)` / `SUM(points_delta)` — never stored as mutable state. `POST /loyalty/earn` requires a verified completed booking and is idempotent per reservation. |
| FR-CU-11 | Account portal | Self-service profile and balance views ("My Bookings") where enabled. |

### 3.4 Cross-Cutting Requirements

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| FR-X-01 | Multi-tenant isolation | Every SELECT/UPDATE/DELETE filtered by `org_id`/`restaurant_id`; cross-tenant access attempts (IDOR) return HTTP 403. |
| FR-X-02 | CSRF protection | Universal `CsrfMiddleware` validates `_csrf` POST field or `X-CSRF-Token` header via `hash_equals()` on every state-changing request before route dispatch; failures log to audit trail and return 403. All storefront/booking forms emit CSRF fields. |
| FR-X-03 | Auth hardening | `PASSWORD_BCRYPT`/`PASSWORD_ARGON2ID` hashing, `session_regenerate_id(true)` on login, uniform error messages (no username enumeration), `LoginThrottle` = 5 failures/email/15 min → HTTP 429. |
| FR-X-04 | Audit logging | Every INSERT/UPDATE/DELETE writes to `audit_logs` with before/after JSON; append-only, no update/delete path. |
| FR-X-05 | Input validation | RFC 5322 email, E.164/local phone, party size 1–20, ISO 8601 UTC dates (no past bookings), non-negative centavo integers. Errors return HTTP 422 with field-level messages. |
| FR-X-06 | CSP-safe interactivity | ZERO inline `style=""` and ZERO inline `onclick=""` anywhere; all interactivity via external CSP-safe JS and `data-*` attributes (see DESIGN.md §10). |
| FR-X-07 | CSV exports | Reservations (and other operational tables) exportable to CSV with sort/filter state preserved; export actions audit-logged. |

### 3.5 Featured Partner Showcase (Seed Contract)

The public storefront seeds six featured restaurants in Indang, Cavite as the canonical demo set. Each entry: name, cuisine, location, price tier, rating, and five signature menu items with centavo-accurate ₱ prices.

| Restaurant | Cuisine | Location | Tier | Rating | Signature menu (₱) |
|---|---|---|---|---|---|
| KOKOKS | Inasal | Indang Cavite | ₱₱ | 4.9 | Chicken Inasal Paa ₱220 · Pecho ₱250 · Inasal Liempo ₱280 · Java Rice ₱55 · Chicken Isaw ₱90 |
| Dos Tres | Lutong Ulam | Indang Cavite | ₱₱ | 4.8 | Pork Sinigang ₱220 · Beef Kare-Kare ₱260 · Chicken Adobo ₱190 · Pork Menudo ₱180 · Pancit Canton ₱150 |
| KripyPapi | Lechon | Indang Cavite | ₱₱ | 4.7 | Lechon Kawali ₱250 · Lechon Belly ₱320 · Classic Cebu Lechon ₱350 · Lechon Sisig ₱220 · Lechon Rice Meal ₱180 |
| Kape & Pandesal | Pandesal & Kape | Indang Cavite | ₱₱₱ | 4.8 | Classic Pandesal ₱35 · Cheese Pandesal ₱55 · Ube Pandesal ₱60 · Kapeng Barako ₱75 · Iced Café Latte ₱110 |
| On D Wings | Chicken Wings | Indang Cavite | ₱ | 4.6 | Classic Buffalo ₱220 · Garlic Parmesan ₱240 · Honey BBQ ₱230 · Korean Soy Garlic ₱240 · Spicy Korean ₱240 |
| Samgyup sa Farm Fresca Indang | Grilled | Indang Cavite | ₱₱₱ | 4.8 | Samgyupsal Set ₱399 · Beef Bulgogi ₱420 · Spicy Pork Bulgogi ₱390 · Korean Side Dish Set ₱120 · Kimchi Fried Rice ₱180 |

**Compatibility invariant**: these showcase tenants coexist with the existing test tenants (`tenant-hiraya-001` Hiraya Bistro, `tenant-katipunan-002` Katipunan Grill) and all evaluation accounts continue to authenticate with `Password123!`.

---

## 4. Non-Functional Requirements

| ID | Requirement | Target |
|----|-------------|--------|
| NFR-01 | Runtime | Native PHP 8.3 Alpine, `declare(strict_types=1);` on every PHP file, zero external backend frameworks. |
| NFR-02 | Database resilience | MySQL 8.0 primary with automatic runtime failover to SQLite3 (`storage/fallback.sqlite`) on connection failure — zero human intervention. All queries ANSI-SQL compliant behind `App\Core\Database`. |
| NFR-03 | Monetary integrity | All money stored as integer centavos; `SUM()` exact; no floating-point arithmetic on currency. |
| NFR-04 | Time integrity | All timestamps stored UTC; 15-minute slot discretization (`:00`, `:15`, `:30`, `:45`). |
| NFR-05 | Frontend & CSP | Semantic HTML5 + CSS3 custom properties implementing the Phasmotaxis Design System; strict CSP `default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; font-src 'self'; frame-ancestors 'none';`; zero inline styles AND zero inline event handlers; zero runtime npm/CDN dependencies (air-gapped self-sufficiency — all fonts/images served locally from `src/public/assets/`). |
| NFR-06 | Accessibility | WCAG-conscious contrast on all Phasmotaxis tokens (deep forest `#172f23`/`#203c2b` surfaces, ivory `#fbf8ee` text zones, gold `#f5cc70` CTAs); keyboard-navigable, visible focus rings, semantic landmarks. |
| NFR-07 | Performance | Indexed queries < 25 ms SLA under stress seed (100k+ records) per `benchmark_queries.py`. |
| NFR-08 | Deployment | Docker Compose dev stack (`nginx:1.25-alpine`, `php:8.3-fpm-alpine`, `mysql:8.0`) → XAMPP production zip; offline image pre-caching via `dev/scripts/sh/pre-cache.sh`. Air-gapped evaluation-venue ready. |
| NFR-09 | Privacy & compliance | DPA 2012 / RA 10173 pseudonymity — no legal names anywhere in repo, docs, seeds, or Git history; attribution via handles only. |
| NFR-10 | Definition of Done | No self-certification: `php -l` on every file, `just test` green (41/41 integration, 82/82 hardening), chaos/failover harnesses pass before any task is marked complete. |

---

## 5. Data Model Summary

18–22 tables (schema parity achieved in Green Team Round 1):

- **Tenant & auth (4)**: `organizations`, `org_feature_flags`, `org_invites`, `audit_logs`
- **Users & sessions (2)**: `users`, `sessions`
- **Restaurant operations (6)**: `dining_zones`, `dining_tables`, `reservations`, `reservation_tables`, `reservation_slots`, `waitlist_entries`
- **Menu & reviews (2)**: `menu_items`, `reviews`
- **Financial (2, feature-gated)**: `deposit_ledger`, `loyalty_ledger`
- **ERP inventory (2, feature-gated)**: `ingredients`, `stock_movements`

Key invariants: `reservation_slots` carries the double-booking `UNIQUE` constraint; `deposit_ledger`, `loyalty_ledger`, and `stock_movements` are immutable append-only; all monetary columns are integer centavos; all timestamps UTC. The six §3.5 showcase restaurants are ordinary `organizations` + `dining_zones` + `dining_tables` + `menu_items` seed rows — no schema extensions required.

---

## 6. API Contract Summary

- JSON request/response (`Content-Type: application/json`); dual web/JSON negotiation on the canonical 13-route inventory plus domain routes.
- Concierge: deterministic `/api/concierge` endpoint backs the floating guest chat panel — rule-based responses only, no external AI dependency (air-gap safe).
- Error codes: 200/201/204 success; 400 malformed; 403 forbidden/CSRF/IDOR; 404 not found/feature-disabled; 422 validation; 429 rate-limited; 500 server error (stack traces suppressed when `APP_DEBUG=false`).
- Pagination: `?page=&per_page=&sort=&order=` with `{data, pagination}` envelope; sort columns restricted to allowlists.

---

## 7. Deployment & Evaluation Accounts

Password for all evaluation accounts: `Password123!`

| Role | Email | Tenant / Restaurant |
|------|-------|---------------------|
| SuperAdmin | `superadmin@cvsu.edu.ph` | CvSU Main Commissary |
| Admin | `manager@hirayabistro.ph` | Hiraya Bistro |
| Staff | `user@cvsu.edu.ph` | CvSU Main |
| FrontOfHouse | `foh@cvsu.edu.ph` | Hiraya Bistro |
| Kitchen | `kitchen@cvsu.edu.ph` | Hiraya Bistro |
| Customer | `customer@cvsu.edu.ph` | Hiraya Bistro / Portal |

Seeded tenants: six PHASMOTAXIS featured partners (§3.5) plus existing test tenants `tenant-hiraya-001` (Hiraya Bistro) and `tenant-katipunan-002` (Katipunan Grill), plus the `lyra` platform theme. Existing eval accounts remain fully compatible.

The login surface is the split-screen `.login-screen`: left forest-gradient `phasmotaxisflow.` brand panel, right `.login-card` with portal switcher (Admin / Super Admin / Customer) and demo credentials.

---

## 8. Success Metrics

- **Academic**: Panel defense demonstrates live sabotage resilience (visual diagnostic kernel), container kill failover, 100k-record stress benchmarks, WCAG-conscious Phasmotaxis theming, and the full B2C storefront → booking → ERP operations loop end-to-end.
- **Engineering**: 100% `php -l` clean; all integration (41/41) and hardening (82/82) suites green; zero inline styles AND zero inline event handlers repo-wide; zero external runtime dependencies.
- **Deliverable**: `Paper/main.pdf` XeLaTeX monograph compiled and verified; `dist/dcit24-resto-erp-xampp.zip` air-gapped package refreshed.

---

## 9. Out of Scope

- Real payment gateway integration (deposits/loyalty are ledger-level, not PCI-bound).
- Real-time push notifications beyond transactional email (the Gmail SMTP mailer covers booking confirmations, verification, and alerts; concierge remains deterministic rule-based).
- Drag-and-drop floor plan editing UI (backend supports coordinates; UI is grid-based).
- External POS hardware integration.
- LLM/AI concierge — `/api/concierge` is deterministic and offline-safe by design.

---

## 10. Cross-Cutting Quality: Human-Centered UX, Transactional Email & Discoverability

Three platform-level quality pillars govern the public diner surface and its operational support systems. They are specified here as product requirements; implementation details live in [DESIGN.md](DESIGN.md) §19 and the ADR ledger.

### 10.1 Human-Centered UI/UX Overhaul

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| FR-UX-01 | Responsive two-column booking card | The restaurant storefront booking form reflows into a two-column card on tablet/desktop and a single stacked column on mobile, keeping party size, date, time, and table selection above the fold. |
| FR-UX-02 | WCAG AA contrast, machine-verified | All diner-facing text pairs meet ≥ 4.5:1 contrast; an automated Playwright geometry/contrast audit asserts computed color pairs across breakpoints on every E2E run — contrast is verified empirically, not by inspection. |
| FR-UX-03 | PHT diner-facing times | All customer-visible times render in Philippine Time (UTC+8) using 12-hour clock format with AM/PM; storage and slot math remain UTC internally. |
| FR-UX-04 | Directory curation via `is_listed` | Each tenant carries an `is_listed` flag controlling public discovery visibility, letting the platform curate the `/discover` directory independently of operational `is_active` state. |
| FR-UX-05 | Distinct restaurant covers | Each featured restaurant presents unique cover artwork so discovery cards are visually distinguishable without relying on color alone. |

### 10.2 Transactional Email Architecture (Gmail SMTP)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| FR-EM-01 | `MailerService` transport | Centralized mailer supporting Gmail SMTP over STARTTLS (port 587) and SSL (port 465); credentials sourced from environment configuration, never hardcoded. |
| FR-EM-02 | Air-gap log-mode fallback | When SMTP is unreachable or credentials are absent (offline evaluation), the mailer degrades to log mode: messages are written to `notification_logs` with full payload instead of failing the request — booking flows never break on mail outage. |
| FR-EM-03 | Email verification tokens | Account-facing flows issue single-use, expiring verification tokens; verification state is persisted and audited. |
| FR-EM-04 | `notification_logs` audit trail | Every send attempt (delivered, logged, or failed) writes an append-only `notification_logs` row with recipient, template, status, and timestamp for defense-day auditability. |

### 10.3 Search Engine Optimization Pillar

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| FR-SEO-01 | Semantic slug routing | Public restaurant pages resolve at `/restaurants/{slug}` using human-readable slugs derived from tenant names, while surrogate integer IDs remain valid for API/ERP references. |
| FR-SEO-02 | Canonical URL normalization | `/restaurants` and `/restaurants/{slug}` are the sole canonical public addresses; every internal link targets them. Legacy `/discover/{id|slug}` and non-canonical `/restaurants/{tenant-id}` HTML requests receive `301 Moved Permanently` to the slug URL (query string preserved); JSON API consumers keep the legacy contract. `HEAD` routes as `GET`. |
| FR-SEO-03 | Schema.org structured data | Restaurant pages embed JSON-LD `Restaurant` entities (name, cuisine, address, aggregate rating, menu URL) for rich-result eligibility. |
| FR-SEO-04 | Dynamic `sitemap.xml` / `robots.txt` | `sitemap.xml` enumerates all `is_listed` public routes with lastmod; `robots.txt` permits crawling of public surfaces and disallows authenticated/ERP paths. |
| FR-SEO-05 | Zero render-blocking assets | All CSS/JS/fonts ship locally from `src/public/assets/` with deferred/non-blocking loading — consistent with the air-gap CSP invariant. |
| FR-SEO-06 | Clean sign-out | `GET /logout` renders a CSRF-protected confirmation card (never a bare 404, never mutates state on GET); `POST /logout` destroys the session and redirects to `/login?logged_out=1` with a signed-out notice. |
