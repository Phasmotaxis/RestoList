# Code Map

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

- **Root Navigation**: [README](../README.md)

Annotated inventory of runtime files. Request lifecycle: `src/public/index.php` → `App\Core\Router` → middleware (`CsrfMiddleware`, `AuthMiddleware`, `RoleMiddleware`) → Controller → Service/Core → View partials/layouts.

## Entry & Assets

| Path | Purpose |
|---|---|
| `src/public/index.php` | Front controller: autoloader, CSP headers, route table, dispatch |
| `src/public/.htaccess` | Apache rewrite to `index.php` |
| `src/public/assets/css/eims.css` | Design tokens and all component styles |
| `src/public/assets/js/eims.js` | Pessimistic async forms/actions, drawers, tabs, modals, live slots, lookup |
| `src/public/assets/images/logo.svg` | Brand SVG logo |
| `src/public/assets/images/*.jpg` | Wikimedia Commons food photographs mapped by slug/cuisine in `eims_restaurant_cover()` |
| `src/public/assets/images/ATTRIBUTION.txt` | Source file, license, and author credits for every photo |
| `src/app/Views/partials/{date_picker_modal,party_picker_modal,time_picker_modal}.php` | Shared CSP-safe popup pickers driven by `eims.js` |

## Core (`src/app/Core`)

| File | Role |
|---|---|
| `Database.php` | MySQL 8.0 primary + SQLite3 fallback; dual-driver queries; replica mirroring |
| `SafePDO.php` | Hardened PDO wrapper |
| `Router.php` | Route registration and parameter matching |
| `Request.php` | Method, path, query, JSON/form body, route params, URL helper |
| `Response.php` | HTML/JSON/redirect/CSV responses |
| `Session.php` | Session access and CSRF field helper |
| `Validator.php` | Field validation and error collection |
| `Audit.php` | Append-only audit log writer |
| `LoginThrottle.php` | Login attempt throttling |
| `ErrorHandler.php` | Exception kernel and error pages |
| `Config.php` | Env/config reader |
| `ListQuery.php` | Query string pagination/filter helper |

## Middleware (`src/app/Middleware`)

| File | Role |
|---|---|
| `CsrfMiddleware.php` | CSRF verification (`_csrf` field or `X-CSRF-Token`) |
| `AuthMiddleware.php` | Session authentication guard |
| `RoleMiddleware.php` | Bitmask RBAC (SuperAdmin 1, Admin 2, User 4, FOH 8, Kitchen 16, Customer 32) |

## Services (`src/app/Services`)

| File | Role |
|---|---|
| `TableAllocator.php` | 15-minute slot snapping, capacity/overlap checks, driver-aware locking, atomic release |
| `PlatformSettingsService.php` | Reads/enforces `advance_booking_days`, `cancellation_cutoff_hours`, `auto_confirm`, `maintenance_mode` |
| `PlatformLockdown.php` | Maintenance-mode guard for public booking writes |
| `VenueAccess.php` | Resolves accessible venues for the authenticated staff user |
| `StockLedgerService.php` | Append-only inventory movements and low-stock evaluation |
| `DepositLedgerService.php` | Deposit hold/balance ledger |
| `LoyaltyLedgerService.php` | Loyalty points ledger |
| `MailerService.php` | Mail dispatch / outbox |
| `NotificationService.php` | In-app notifications |
| `FeatureFlagService.php` | Per-venue feature flags |
| `CustomerAccessService.php` | Customer profile access helpers |

## Controllers (`src/app/Controllers`)

| Controller | Routes |
|---|---|
| `AuthController` | `/login`, `/logout` |
| `DiscoveryController` | `/restaurants`, `/restaurants/{slug}`, `/discover/search` |
| `SlotAvailabilityController` | `/discover/{id}/availability` |
| `BookingFlowController` | `/bookings`, `/bookings/new`, `/bookings/lookup`, `/bookings/{token}` (+ confirm/cancel/reschedule/checkout) |
| `WaitlistPortalController` | `/waitlist/{restaurant_id}/join`, `/waitlist/{token}/position`, cancel |
| `ReviewSubmissionController` | `/discover/{id}/reviews`, `/reviews` |
| `MenuSyncController` | `/discover/{id}/menu`, `/menu/{restaurant_id}` |
| `ConciergeController` | `/concierge/recommendations`, `/concierge/ask` |
| `DepositPortalController`, `LoyaltyPortalController` | Deposits and loyalty portals |
| `CustomerController`, `UserController` | Customer dashboard, `/user/dashboard`, `/user/export` |
| `AdminController` | `/admin/dashboard`, settings, bio, party limits, test email, platform settings, venue switch, users CRUD |
| `ReservationController` | `/admin/reservations` queue, create/edit/update, confirm, seat, checkout, complete, cancel, no-show, CSV export |
| `DiningTablesController` | Floor board, table status transition, guest assignment, table CRUD, coordinates |
| `DiningZonesController` | Zones list/CRUD |
| `WaitlistController` | Admin waitlist add/notify/promote/position/remove |
| `MenuItemController` | Menu CRUD, 86 toggle/list |
| `InventoryController` | Inventory CRUD, low stock, stock movements |
| `PurchaseOrderController` | Purchase orders create/receive |
| `StaffRBACController` | Staff invite, role update, revoke |
| `AnalyticsController` | Dashboard, turnover, peak hours, no-show rate, top items, revenue |
| `ReviewModerationController` | Pending reviews, approve/reject/reply |
| `RestaurantController` | `/admin/restaurants` venue directory CRUD |
| `SuperAdminController` | `/superadmin/dashboard`, organizations CRUD, users update/delete, audit logs + CSV |
| `EmailVerificationController` | `/verify-email` |
| `SeoController` | `/sitemap.xml`, `/robots.txt` |

## Views (`src/app/Views`)

- `layouts/`: `header.php` + `footer.php` (public), `erp-header.php` + `erp-footer.php` (console), `auth-header.php` + `auth-footer.php` (auth).
- `partials/`: `header.php` (head/CSP meta/CSRF), `restaurant_helpers.php` (cover map, money/time formatting).
- `home.php`, `customer/{discover,restaurant,booking,booking_confirmation,waitlist,dashboard}.php`
- `auth/{login,logout_confirm,verify_email}.php`
- `dashboards/{user,admin,superadmin}.php`
- `admin/{reservations,tables,zones,waitlist,menu_86,staff,reviews,analytics,inventory,purchase_orders,settings,users,user_edit,restaurants}.php`
- `superadmin/{organizations,organization_edit,users,audit_logs}.php`
- `errors/{403,404,500,error_page}.php`

## Database (`src/database`)

- `migrations/001…014`: tenants, roles/permissions, users, audit logs, feature flags/invites, zones/tables, reservations/slots, menu/ledger, notification/attempts, listing flag, customer email, email verification, venue bio, party bounds, hospitality OS.
- `master_schema.sql`: full schema reference.
- Clean-room seeder: `dev/scripts/py/seed_clean.py`.

## Tests & Scripts

- `dev/tests/runner.php` — integration suite runner.
- `dev/tests/unit/run_unit.php` — pure unit checks.
- `dev/scripts/php/test-hardening.php` — security/hardening checks.
- `dev/scripts/sh/test-static-hygiene.sh` — static CSS/HTML/PII/CDN gates.
- `dev/scripts/sh/test-smoke.sh` — route smoke sweep.
- `dev/e2e/pw/` — Playwright E2E suites (`test_e2e_full.py`, `test_anti_slop.py`, `test_human_ui_ux.py`, `test_redteam_adversarial.py`).
- `dev/scripts/py/screenshot_routes.py` — multi-viewport Playwright specimen capture and a11y checks.
