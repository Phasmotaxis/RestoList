# Panlasang Pinoy — Product Requirements Document

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

- **Root Navigation**: [README](../README.md)
- **Design System**: [DESIGN](DESIGN.md)
- **Architecture Decisions**: [Architecture](dev/specifications/architecture.md)
- **Course**: DCIT 24 — Information Management
- **Academic Term**: 1st Semester, AY 2026-2027
- **Version**: 3.0.0

---

## 1. Product Vision

**Panlasang Pinoy** is a self-hosted multi-venue restaurant discovery and reservation platform with an integrated operations console. It serves three isolated user spaces:

1. **Public diner surface** — browse listed venues, filter by cuisine, tier, capacity, and live time-slot availability; view menus; book tables at 15-minute intervals; look up, reschedule, or cancel bookings by reference code + email; join waitlists; submit reviews. No account required.
2. **Operations console** — venue admins and front-of-house manage the floor board, reservations queue, waitlists, menus/86 list, staff roles, reviews, analytics, inventory, purchase orders, users, zones, and policy settings. Kitchen staff manage menu availability and inventory.
3. **Platform super-admin console** — provision and suspend venues, manage platform-wide accounts, inspect immutable audit logs, export audit CSV.

**Problem**: independent restaurants juggle reservations, floor state, waitlists, menus, and staff pay across paper and disconnected spreadsheets without concurrency-safe booking or tenant isolation.

**Solution**: native PHP 8.3 + clean-room CSS/JS, dual-driver persistence (MySQL 8.0 primary with automatic SQLite3 fallback), strict CSP, zero external runtime dependencies.

## 2. Roles & Permissions

Bitmask RBAC (`App\Middleware\RoleMiddleware`): `ROLE_SUPERADMIN=1`, `ROLE_ADMIN=2`, `ROLE_USER=4`, `ROLE_FRONTOFHOUSE=8`, `ROLE_KITCHEN=16`, `ROLE_CUSTOMER=32`. Super-admin bypasses checks; all other roles are scoped to their tenant/venue unless granted via `admin_venues`.

| Space | Capabilities |
|---|---|
| Guest (no account) | Discover/filter venues, live slot chips, view menu/reviews, book, lookup/reschedule/cancel by reference + email, join waitlist, submit review, view waitlist position |
| Front of House (8) | Floor board status transitions and guest assignment, reservations lifecycle, waitlist, menu view |
| Kitchen (16) | Menu view, 86-list toggle, inventory movements, purchase orders |
| Admin (2) | All FOH/Kitchen operations plus table/zone CRUD, menu item CRUD, staff invite/role/revoke, review moderation, analytics, users, venue settings/bio/party limits, platform policy settings |
| Super Admin (1) | Everything above plus venue creation/edit/suspension/listing, platform account management, cross-tenant audit log + CSV |

## 3. Functional Requirements

### 3.1 Public Discovery & Booking
- **FR-PUB-01** Directory (`/restaurants`) filters by query, cuisine, price tier, party capacity, and date/time slot availability; venue cards show live slot chips.
- **FR-PUB-02** Venue detail (`/restaurants/{slug}`) shows contact metadata, bio, tabbed `Overview & Menu`, `Reserve a table`, `Reviews & Waitlist`; categorized menus with 86-marked items hidden or labeled unavailable; original SVG cover.
- **FR-PUB-03** Booking flow validates party size against venue min/max and selected table capacity; timestamps snap to 15-minute boundaries (`:00/:15/:30/:45`); returns field-level 422 errors.
- **FR-PUB-04** Server-side integrity: reject when `party_size > table.capacity`, table status is not bookable (`unavailable`/turnaround/etc.), or any active booking (`pending`, `confirmed`, `seated`) overlaps the window. Active states are protected from conflicting mutation.
- **FR-PUB-05** Guest lookup by reference code + email shows booking details and allows reschedule (re-validates capacity/overlap, reassigns or rejects) and cancel (atomically releases `reservation_tables` and `reservation_slots`).
- **FR-PUB-06** Waitlist join and position tracking; admin promotion into a confirmed reservation when a slot opens.
- **FR-PUB-07** Public review submission with rating + comment, spam heuristic, moderation state; approved reviews visible on venue page.

### 3.2 Operations Console
- **FR-OPS-01** Floor board grouped by dining zone, status pills (available/reserved/occupied/seated/cleaning/turnaround/unavailable), occupancy timer, instant status transitions, slide-over/inline guest assignment.
- **FR-OPS-02** Reservations queue filterable by search/date/status with transitions: confirm, seat, complete, cancel, no-show; create drawer with available table checkboxes; edit route; CSV export with formula-injection neutralization for cells beginning `=`, `+`, `-`, `@`.
- **FR-OPS-03** Menu CRUD (create/edit/delete) and 86 toggle with reason; categories, dietary tags, allergen tags, centavo prices.
- **FR-OPS-04** Staff management: invite by email + role, role update, revoke; scope to venue.
- **FR-OPS-05** Review moderation: approve, reject, reply.
- **FR-OPS-06** Venue settings: bio, party limits, platform policy (`advance_booking_days`, `cancellation_cutoff_hours`, `auto_confirm`, `maintenance_mode`), test email diagnostics.
- **FR-OPS-07** Analytics: capacity, reservations, guests, turnover, no-show rate, revenue, retention, peak hours, top items.
- **FR-OPS-08** Inventory and purchase orders: ingredients, stock movements (append-only deltas), low-stock board, POs receive flow.
- **FR-OPS-09** Zones and tables CRUD; users CRUD; venue directory cards.

### 3.3 Super Admin Console
- **FR-SA-01** Venues list + create drawer (name, unique subdomain, cuisine, location); edit venue metadata, listing/suspension flags, tier, phone, hours, parking, bio.
- **FR-SA-02** Accounts list with search/role filters; update role, tenant, optional password; delete non-self accounts.
- **FR-SA-03** Immutable audit logs view with PHT timestamps, action, entity, details, IP; CSV export.

### 3.4 Platform Settings Enforcement
- `advanceBookingDays` limits how far ahead guests can book (2xx validation error beyond bound).
- `cancellationCutoffHours` rejects guest cancellation inside the cutoff window.
- `autoConfirm` controls whether new bookings start confirmed or pending.
- `maintenanceMode` blocks new public booking submissions with a maintenance notice while staff console remains accessible.

### 3.5 Security & Hygiene
- Universal CSRF (`_csrf` field or `X-CSRF-Token`) verified with `hash_equals`.
- Bcrypt password hashing; `session_regenerate_id(true)` on login; uniform login error; login throttling.
- Strict output escaping in all views; CSV formula neutralization.
- CSP: `default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'`.
- No hardcoded credentials rendered in production UI.
- All timestamps stored UTC and displayed in PHT (UTC+8).

## 4. Seed Dataset (Clean Room)

Eight original venue concepts:

| Venue | Slug | Cuisine | Location | Tables (zones) |
|---|---|---|---|---|
| Ember & Rye | `ember-rye` | Modern Steakhouse | BGC, Taguig | 6 (3) |
| Miso Modern | `miso-modern` | Japanese Izakaya | Legazpi Village, Makati | 6 (3) |
| Casa Verde Kitchen | `casa-verde` | Mediterranean | Katipunan, Quezon City | 6 (3) |
| Tide & Tamarind | `tide-tamarind` | Coastal Seafood | IT Park, Cebu City | 6 (3) |
| Ocho Coffee Lab | `ocho-coffee-lab` | Specialty Cafe | Jaro, Iloilo City | 6 (3) |
| Saffron Courtyard | `saffron-courtyard` | Indian | Poblacion, Makati | 6 (3) |
| Nori & Ash | `nori-ash` | Charcoal Grill | Rockwell, Makati | 6 (3) |
| Banawe Noodle Bar | `banawe-noodle-bar` | Cantonese | Binondo, Manila | 6 (3) |

Accounts (all password `DemoPass!2026`): `superadmin@panlasangpinoy.ph`, `admin@panlasangpinoy.ph`, `ops@panlasangpinoy.ph`, `foh@panlasangpinoy.ph`, `kitchen@panlasangpinoy.ph`, plus diners `diner1@example.com`, `diner2@example.com`, `diner3@example.com`. Seeder: `dev/scripts/py/seed_clean.py` (deterministic; idempotent wipe + insert; MySQL, remote MySQL, and SQLite).

## 5. Non-Functional Requirements

- Native PHP 8.3-compatible code (`declare(strict_types=1);` in every PHP file), zero external frameworks, zero CDNs.
- Dual DB: MySQL 8.0 primary + SQLite3 fallback behind `App\Core\Database` and runtime write-through replica.
- Money in integer centavos; timestamps UTC.
- WCAG AA contrast, keyboard reachable controls, visible focus rings, responsive at 1440 / 768 / 390 px.
- DPA 2012 pseudonymity: pseudonymous attribution only; no personal legal names or legal-name-derived emails in repo.
