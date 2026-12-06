# L2 Codebase & Documentation State Report (`61 Finals`)
- **Audit Timestamp (UTC):** 2026-12-06 13:40–14:05 UTC
- **HEAD Commit:** `9797b59` — `fix(dev): attribute unprivileged ss listeners to Docker when port is published`
- **Active Branch / Dirty State:** `main` ([origin/main: ahead 1, behind 1]) — 79 modified files, all test-generated artifacts (`docs/specimens/screenshots/html/*`, `docs/dev/audit/accessibility-report.md`); zero source-code modifications
- **PHP Runtime & Lint:** Host PHP 8.5.12 (NTS) | 78 PHP files linted (`src/` 76 + `tests/` 2) | 0 syntax errors (`ALL_PHP_LINT_OK`)
- **Inline `style=` Count (`src/`, `public/`, `docs/specimens/`):** 2 — both are comment text in `src/public/assets/css/app.css:13` and the stale duplicate `public/assets/css/app.css:13` ("…instead of style=\"\" attributes"). **Zero real inline styles.**
- **Test Suite (`just test`):** MIXED — pipeline ran all stages and printed final `[SUCCESS]`, but sub-suites reported: hardening **82 pass / 0 fail**; integration **38 pass / 3 FAIL**; sabotage failed at TEST 4/5 (exit 255); screenshot suite **5 route assertions failed** (exit 1); optimize-assets PASS; check-links PASS (59 md files)

## 1. Git, Worktrees & Branch Divergence
- `git worktree list`: main checkout + 2 Orca worktrees (`tilefish`@9001487, `toadfish`@3c6afcf) + 8 `.claude/worktrees/agent-*` worktrees (commits 1c4f120, 6e95e49, 969339e, 9e1eb90, 3023a79, 547eb62, a4905e2, f68d361)
- `git branch -vv`: `feat/client-erp`→3c6afcf, `feat/customer-portal`→9001487, `tilefish`/`toadfish` at same commits — **all fully merged into main** (`git log main..<branch>` empty for every feature branch)
- `feat/modify-readme-add-team-name`→1e6beb8 has **1 unmerged commit** vs main (README team-name doc change, tracks origin)
- `fix/wave1-core`→f51bb4f fully merged; `git stash list`: 1 stash (`stash@{0}` WIP on fix/wave1-core — SQLite index-compat tweak in `005_create_feature_flags_invites_tables.sql`)
- Orca CLI present (`/usr/bin/orca`); `orca status` probe timed out (>10s) — not conclusive
- Last 15 commits on main: `9797b59` fix(dev) port-check → `16ce32a` feat(dcit24) ERP+monograph → `7fe028f` test finalize → merges `a544640` (Userspace 3), `4f37dd5` (Userspace 2) → `da8847b` wave1 → `f68d361` phase6-cleanup → `058a852` phase6-admin → `f51bb4f` wave1-core migrations → `d05fbfb` red-team audit → `8a9b3ea` wave0-1 → `d51d36d` phase5

## 2. Repository Map & Tech Stack Reality
- **Entry point:** `src/public/index.php` (319 lines, 13 route groups, ~90 routes). nginx `root /var/www/html/public` → serves `src/public` via compose mount `./src:/var/www/html`
- **Stale duplicate tree:** root `public/` (index.php identical to `src/public/index.php`, older assets) — **not referenced by Docker or XAMPP script** (`package-xampp.sh` copies `src/public/`). Dead weight / drift risk
- **Duplicate service implementation:** `src/app/Services/Wave1CoreServices.php` (334 lines) re-declares `TableAllocator`, `FeatureFlagService`, `DepositLedgerService`, `StockLedgerService` in the same `App\Services` namespace as the standalone files. **Zero references anywhere** (src/tests/dev/justfile) — if ever required alongside the real files it would fatal on class redeclaration. Dead code
- **Duplicate DB trees:** `database/` ≡ `src/database/` (same 8 migrations, same seeds, same `dcit24_resto_erp.sql`, plus `src/database/eims.db` SQLite file). `dev/tests/` ≡ `tests/` runner layout; `tests/unit/` and `tests/fixtures/` are **empty directories**
- **Stack:** PHP 8.3 target (host has 8.5.12; container `php:8.3-fpm-alpine` per docker/php/Dockerfile), nginx 1.25-alpine, mysql:8.0, vanilla PHP — no composer.json, no vendor/, no npm
- **Dual-driver:** `App\Core\Database` — MySQL primary (2s timeout) → SQLite fallback at `DB_SQLITE_PATH` (`storage/fallback.sqlite`), schema bootstrapped from `database/dcit24_resto_erp.sql` DDL-only (seed section split off). `DB_FALLBACK_ACTIVE` env flag + `/health` endpoint exposes driver
- **XAMPP:** `dev/scripts/sh/package-xampp.sh` + `dev/scripts/ps1/package-xampp.ps1` produce `dist/dcit24-resto-erp-xampp.zip` (built 2026-11-22, contains app/+public/+database/dcit24_resto_erp.sql+.env with demo credentials)

## 3. Database Schema Comparison (Actual vs. Target)
Migrations 001–008 create **21 tables**; `dcit24_resto_erp.sql` creates the same 21 + `login_attempts` = **22 tables**. FK integrity is real (verified in migration DDL):

| Table | Status | PK / Keys | Notes |
|---|---|---|---|
| tenants | [COMPLETE] | id VARCHAR(36) PK | Spec calls this `organizations` — naming drift between SPECIFICATION.md and code (`org_id` columns everywhere) |
| roles, permissions | [COMPLETE] | id INT PK, mask UNIQUE | Bitwise RBAC |
| users | [COMPLETE] | id PK, email UNIQUE, tenant_id FK→tenants CASCADE | role_mask INT bitmask |
| audit_logs | [COMPLETE] | id PK, tenant_id FK CASCADE | Index on created_at |
| org_feature_flags | [COMPLETE] | (org_id, flag_name) | Flags: enable_floor_plan, enable_inventory_erp, enable_deposits, enable_loyalty |
| org_invites | [COMPLETE] | token_hash UNIQUE | Staff invite flow |
| login_attempts | [PARTIAL] | — | Only in dcit24_resto_erp.sql, NOT in migrations 001–008 → missing from fresh Docker/MySQL initdb |
| dining_zones | [COMPLETE] | id PK, org_id FK CASCADE | archived_at soft-delete |
| dining_tables | [COMPLETE] | id PK, org_id+zone_id FKs | capacity, is_combinable, coordinates, archived_at |
| reservations | [COMPLETE] | id PK, org_id CASCADE, customer_id SET NULL | status machine pending/confirmed/seated/completed/cancelled/no_show |
| reservation_tables | [COMPLETE] | (reservation_id, table_id) composite PK | table_id FK RESTRICT |
| reservation_slots | [COMPLETE] | (org_id, table_id, slot_start_utc) composite PK = UNIQUE double-booking guard | FKs CASCADE |
| waitlist_entries | [COMPLETE] | id PK | position queue, promoted_to_reservation_id SET NULL |
| menu_items | [COMPLETE] | id PK | price_centavos, dietary_tags, is_available (86-list), archived_at |
| reviews | [COMPLETE] | id PK | approved flag, reservation_id/customer_id SET NULL |
| deposit_ledger | [COMPLETE] | id PK | append-only, signed centavos |
| loyalty_ledger | [COMPLETE] | id PK | points_earned/redeemed — **test 37 shows `points_redeemed` key mismatch bug** |
| ingredients | [COMPLETE] | id PK | stock base entity |
| menu_item_recipes | [COMPLETE] | id PK, UNIQUE(item_id, ingredient_id) | BOM |
| purchase_orders | [COMPLETE] | id PK, ingredient_id RESTRICT | |
| stock_movements | [COMPLETE] | id PK | quantity_delta ledger |
| notification_logs | [MISSING] | — | In prompt's target list; does not exist in spec §6 or code (waitlist "notifications" are audit-log stubs — `WaitlistController.php:368` "Auto-backfilled…" string) |
| organizations (table) | [MISSING-as-named] | — | Functionally = `tenants`; spec/schema naming divergence |

- **Dual-driver parity:** migrations use `CREATE TABLE IF NOT EXISTS`, `AUTOINCREMENT`-safe DDL; `Database.php` rewrites `AUTO_INCREMENT`→`AUTOINCREMENT` and strips `FOREIGN_KEY_CHECKS` for SQLite. `BEGIN IMMEDIATE` (SQLite) vs `FOR UPDATE` (MySQL) correctly branched in TableAllocator/ledger services. `CURRENT_TIMESTAMP` used consistently.
- **Live DB state (eims_db MySQL):** only baseline tables were initialized at container start; `users` table was empty until this session seeded it.
- **Seeds:** `database/seeds/init_seed.sql` seeds roles/permissions/2 tenants/audit logs — **zero user rows by design** (superadmin via `bootstrap_superadmin.php`). Rich dummy users (6 accounts, `Password123!`) exist only inside `dcit24_resto_erp.sql` seed section — not applied to live MySQL.

## 4. Core Services & Business Logic Audit
- **`TableAllocator`** (`src/app/Services/TableAllocator.php`, 281 lines, static): [COMPLETE] — `allocateReservation()` does sorted-table `FOR UPDATE` locking (MySQL) / `BEGIN IMMEDIATE` (SQLite), overlap check on active statuses, 15-min bucket INSERTs relying on composite-PK UNIQUE, `reservation_tables` linking, full rollback. `cancelReservation()`/`completeReservation()` atomically delete slots via reservation_tables join. **Caveat:** snapping to 15-min boundaries is done by *callers* (ReservationController:254-264, BookingFlowController:135-138), not inside TableAllocator — direct service use without snapping produces non-aligned buckets. Half-open interval semantics via bucket coverage.
- **`Wave1CoreServices.php`**: [STUB/dead] — duplicate alternate implementations (instance-based, `Database`-injected) of the same 4 services; unreferenced; would fatal if loaded with real files
- **`NoShowBackfillService`**: [MISSING as class] — functionality exists as `WaitlistController::autoBackfill()` invoked from `ReservationController` cancel/no-show paths (ReservationController.php:426-453). Named differently than spec
- **`ConciergeService`**: [PARTIAL] — no service class; `ConciergeController::getRecommendations()` implements deterministic ranking inline (dietary match, non-peak bonus, rating; usort at line 148)
- **`AuditLogger`** (`src/app/Services/AuditLogger.php`, 105 lines): [STUB/unused] — class defined, **zero call sites** in controllers/core. `App\Core\Audit` is the live audit path instead
- **`FeatureFlagService`** (171 lines): [COMPLETE] — isEnabled/getAllFlags/toggle/clearCache with caching. **But enforcement is sparse:** only ReservationController, BookingFlowController, DepositPortalController, LoyaltyPortalController call `isEnabled`. `enable_floor_plan`, `enable_inventory_erp` are seeded but **never checked** in DiningZones/DiningTables/MenuItem/StaffRBAC/Analytics/ReviewModeration controllers (DiningZones imports the class without calling it)
- **`DepositLedgerService`** (293 lines): [COMPLETE] — hold/forfeit/refund/apply, centavo validation, `BEGIN IMMEDIATE`/`FOR UPDATE` atomic deduction, ledger queries
- **`LoyaltyLedgerService`** (212 lines): [COMPLETE-with-bug] — earn/redeem atomic guards; **integration test 37 fails: `Undefined array key "points_redeemed"`** in runner.php:1551 — response shape mismatch
- **`StockLedgerService`** (137 lines): [PARTIAL] — recordMovement/getOnHand/getMovementHistory/getLowStockIngredients exist; **no controller consumes it** (no inventory/recipe/PurchaseOrder/StockMovement routes in index.php)
- **`LoginThrottle`** (`src/app/Core/LoginThrottle.php`): [COMPLETE] — per-email+per-IP counters, `login_attempts` table auto-created, trusted-proxy XFF handling, 15-min windows; proven by hardening tests (4-fail email block, 5th block, IP thresholds)
- **`ErrorHandler`**: [COMPLETE] — global throwable handler, debug-gated trace rendering; sabotage suite verifies 500 view with no leaks
- **`CsrfMiddleware`**: [MISSING] — AGENTS.md mandates it; only `AuthMiddleware`+`RoleMiddleware` exist. CSRF is enforced **per-controller** via `Session::verifyCsrf()` — present in Admin/SuperAdmin/Auth controllers **only**. All Userspace-2/3 POST endpoints (reservations, waitlist, menu, staff, zones, tables, reviews, bookings, deposits, loyalty) have **no CSRF verification**

## 5. Complete Route, RBAC & Feature-Flag Matrix
Role masks: SuperAdmin=1, Admin=2, User=4, FrontOfHouse=8, Kitchen=16, Customer=32 (RoleMiddleware.php:20-25). Guards are invoked inside controller methods (`RoleMiddleware::handle()`), not at route registration. Customer-portal routes are intentionally unauthenticated (guest booking per spec).

| Method | Route | Handler | Role / Bitmask | Feature Flag | Status | Notes |
|---|---|---|---|---|---|---|
| GET | `/` | closure→home.php | public | none | [COMPLETE] | |
| GET/POST | `/login` | AuthController | public | none | [COMPLETE] | throttle+CSRF+session regen |
| POST | `/logout` | AuthController | auth | none | [COMPLETE] | POST-only by design (specimen GET→403 is correct) |
| GET | `/superadmin/dashboard` | SuperAdminController | SuperAdmin | none | [COMPLETE] | |
| GET/POST | `/superadmin/organizations*` (4 routes) | SuperAdminController | SuperAdmin | none | [COMPLETE] | org CRUD = tenants |
| GET | `/superadmin/users`, `/superadmin/audit-logs` | SuperAdminController | SuperAdmin | none | [COMPLETE] | |
| GET/POST | `/admin/dashboard`, `/admin/users*` (6 routes) | AdminController | Admin | none | [COMPLETE] | ListQuery search/sort/role-filter |
| GET | `/user/dashboard`, `/user/export` | UserController | User | none | [COMPLETE] | JSON export, no request input |
| GET/POST | `/admin/restaurants*` (7 routes) | RestaurantController | Admin+ | none | [COMPLETE] | tenant CRUD |
| GET/POST | `/admin/zones*` + `/admin/restaurants/:id/zones*` (10) | DiningZonesController | Admin/FOH/SuperAdmin | enable_floor_plan **not enforced** | [PARTIAL] | flag seeded, never checked |
| GET/POST | `/admin/tables*` + coordinates (14) | DiningTablesController | Admin/FOH/SuperAdmin | enable_floor_plan **not enforced** | [PARTIAL] | 422 mutation guard on active reservations (test 39 PASS); allowlisted sort |
| GET/POST | `/admin/reservations*` + `/admin/restaurants/:id/reservations*` (13) | ReservationController | Admin/FOH/Kitchen/SuperAdmin | enable_deposits, enable_loyalty checked | [COMPLETE] | lifecycle confirm/checkout/no-show/cancel + waitlist backfill |
| GET/POST | `/admin/waitlist*` (10) | WaitlistController | Admin/FOH/SuperAdmin | none | [COMPLETE] | autoBackfill on cancel |
| GET/POST | `/admin/menu*` + `/menu/86` (7) | MenuItemController | Admin/FOH/Kitchen/SuperAdmin | enable_inventory_erp **not enforced** | [PARTIAL] | 86-toggle, menu_86.php view used |
| GET/POST | `/admin/staff*` (6) | StaffRBACController | Admin/FOH/Kitchen/User/SuperAdmin | none | [PARTIAL] | invite/revoke/role; **no CSRF** |
| GET | `/admin/analytics*` (7) | AnalyticsController | Admin/SuperAdmin | none | [PARTIAL] | turnover/peak/no-show/top-items/revenue; **read-only, no UI controls beyond dashboard** |
| GET/POST | `/admin/reviews*` (4) | ReviewModerationController | Admin/SuperAdmin | none | [COMPLETE] | approve/reject/reply |
| GET | `/customer`, `/customer/dashboard` | CustomerController | none (delegates) | none | [PARTIAL] | thin delegator to DiscoveryController |
| GET | `/discover`, `/discover/search`, `/discover/:id` | DiscoveryController | public | none | [COMPLETE] | search+cuisine+dietary+pagination, allowlisted sort |
| GET | `/discover/:id/availability`, `/menu`, `/reviews`; POST `/discover/:id/reviews` | SlotAvailability/MenuSync/ReviewSubmission | public | none | [COMPLETE] | 15-min discretization, privacy-preserving counts |
| GET | `/menu/:restaurant_id` | MenuSyncController | public | none | [COMPLETE] | |
| GET/POST | `/bookings/new`, `/bookings`, `/bookings/:token*` (6) | BookingFlowController | public (guest) | enable_deposits/loyalty | [PARTIAL] | **integration test 32 FAIL** — "Reservation ID must be returned on successful booking" |
| GET/POST | `/waitlist/:restaurant_id/join`, `/waitlist/:token/*` (4) | WaitlistPortalController | public | none | [COMPLETE] | test 34 PASS |
| GET/POST | `/reviews` | ReviewSubmissionController | public | none | [COMPLETE] | spam auto-moderation |
| GET/POST | `/deposits/balance`, `/deposits/hold` | DepositPortalController | public | enable_deposits enforced | [COMPLETE] | test 36 PASS |
| GET/POST | `/loyalty/points`, `/loyalty/redeem`, `/loyalty/earn` | LoyaltyPortalController | public | enable_loyalty enforced | [PARTIAL] | **test 37 FAIL** — `points_redeemed` key missing |
| GET | `/concierge/recommendations` | ConciergeController | public | none | [COMPLETE] | deterministic ranking, test 38 PASS |
| GET | `/health` | closure | public | none | [COMPLETE] | driver/fallback telemetry |
| GET | `/diagnostics/sabotage` | closure→throw | public | none | [COMPLETE] | deliberate 500 for defense-kernel demo — **should be debug-gated in production** |

## 6. Frontend, CSS Utilities, Security & DCIT 24 Rubric Check
- **Unified shell:** `src/app/Views/layouts/header.php`+`footer.php` used by all dashboard/auth/error views; `partials/header.php` exists as a **second, divergent header** (YAML-driven per handoff doc) — check for drift. `home.php` standalone
- **View coverage:** all 21 rendered views exist on disk; `Views/admin/menu_86.php` IS used (MenuItemController:120,174). Errors 403/404/500 + home rendered via ErrorHandler/closures
- **CSS:** 4 stylesheets + `theme-engine.js` + 4 tenant themes (default/hiraya/katipunan/lyra). `app.css` (241 lines) contains 83 matches for grid/status/shape utilities (`gc-*`, `gr-*`, `span-w-*`, `span-h-*`, `status-*`, `shape-*`) — 12×8 floor-plan grid system present
- **Search/Filter/Sort:** `App\Core\ListQuery` provides allowlisted sort+dir+search with wildcard escaping (hardening tests PASS: injection fallback, tautology role filters ignored). Used by AdminController users list; DiscoveryController, DiningTablesController, MenuItemController implement their own allowlists — consistent pattern, all sanitized
- **Security:** CSP strict (`default-src 'self'`, no unsafe-inline), X-Frame-Options DENY, nosniff, Referrer-Policy; `APP_DEBUG=false` in `.env.example`+compose (`docker-compose.example.yaml` ships `"true"` — example-only); APP_DEBUG exact-match gating tested. **Gaps:** no CSRF on Wave2/3 POSTs; `/diagnostics/sabotage` ungated; stale root `public/` tree; `AuditLogger` dead code; `Wave1CoreServices.php` dead duplicate
- **Secrets in specimens:** 0 plaintext `Password123` hits under `docs/specimens/`; `_csrf` tokens present in specimen HTML (session-bound, low risk but stale)
- **XAMPP deliverable:** `dist/dcit24-resto-erp-xampp.zip` exists (built 2026-11-22 — **3+ weeks stale** vs HEAD; predates theming engine, Wave2/3 merge commits). Contains full app+SQL+`.env` with plaintext demo credentials (by design for academic handoff)
- **README:** documents 6 evaluation accounts (`Password123!`) that **do not exist in the live seeded DB** — only `admin@cvsu.edu.ph` (created during audit session) + whatever `dcit24_resto_erp.sql` would add if applied

## 7. Automated Test Suite Results (`just test`)
Pipeline order: lint → test-hardening → test-integration → test-sabotage → screenshot → optimize-assets → check-links.
- **Lint:** all 76 src PHP files `php -l` clean
- **Hardening** (`test-hardening.php` in container): `RESULT pass=82 fail=0` — covers sort/dir allowlists, SQLi payloads, XSS escaping, session regen, CSRF-less export safety, debug gating, RBAC bitmask, tenant isolation, HTTPS detection
- **Integration** (`dev/tests/runner.php`, 41 tests): **38 PASS / 3 FAIL**
  - TEST 32 `customer_booking_flow_lifecycle` FAIL — "Reservation ID must be returned on successful booking"
  - TEST 37 `customer_loyalty_feature_gating_and_redemption` FAIL — PHP Warning `Undefined array key "points_redeemed"` (runner.php:1551), "Points redeemed mismatch"
  - TEST 41 `reservation_checkout_flow_deposit_and_loyalty_accrual` FAIL — "There is no active transaction" (TransactionLifecycle/checkout bug)
- **Sabotage** (`test-panel-sabotage.sh`): TESTs 1–3 PASS; **TEST 4/5 FAIL exit 255** (dynamic YAML header parsing in partials/header.php — output truncated mid-run)
- **Screenshot/specimen** (`screenshot_routes.py`): 5 failures — superadmin/user auth 401 (specimen credentials `superadmin@cvsu.edu.ph`/`user@…` absent from live MySQL seed), `/logout` GET→403 (by design), all 4 `/superadmin/*`→403 (session was admin-scoped). Regenerated specimens are the 79 dirty files
- **optimize-assets:** PASS (zero CDN leaks, SVG/WebP pairs valid) · **check-links:** PASS (59 md files)
- **Caveat:** `just test` prints `[SUCCESS] All containerized EIMS verification suites passed.` despite the 3 integration + sabotage + screenshot failures — the recipe does not propagate sub-recipe exit codes. **The suite is red; the runner masks it.**

## 8. Documentation & XeLaTeX Monograph Status
- `docs/SPECIFICATION.md` — LOCKED v1.0 spec; **stale vs code**: specifies `organizations` table (code: `tenants`), `reservation_slots` described with different columns, route list "abbreviated (full routes in Wave 2)" — Wave 2/3 routes now exist but spec not updated; 6-role model matches RoleMiddleware
- `docs/TEAM-ALLOCATION*.md`, `TEAM-TASK-QUEUE.md`, `TEAM-ONBOARDING-GUIDE.md` — present; task ledger `docs/dev/ai/tasks.md` shows TASK-001…010+ COMPLETED through Phase 4/6 waves
- `docs/dev/ai/audit/` — 25 audit reports (red/green iterations, recon, theming, paper-restructure, pii-scrub) — extensive paper trail
- `docs/dev/specifications/contracts/` — only `database.contract.md` + `rbac.contract.md` (AGENTS.md references more)
- `docs/CHANGELOG.md` — Keep-a-Changelog format; Unreleased section documents theming engine ADR-012, diagnostics, adaptive test runner
- `paper/` — complete XeLaTeX monograph: `main.tex` + `preamble.tex` + `references.bib` + **10 sections** (intro→reflections) + built artifacts (`main.pdf` exists, latexmk logs present). `main.aux/.log/.fdb_latexmk` also at repo root — stray build pollution
- Root stray artifacts: `main.aux`, `main.fdb_latexmk`, `main.fls`, `main.log` (LaTeX build files committed at root)

## 9. Prioritized Delta Backlog (What Actually Needs to Be Built/Fixed Next)
1. **Critical / Blockers:**
   - Fix 3 integration failures: booking-flow reservation-ID return (TEST 32), loyalty `points_redeemed` response key (TEST 37), checkout "no active transaction" (TEST 41) — these are live business-logic bugs in customer-facing money paths
   - `just test` masks failures — propagate sub-recipe exit codes or fail-fast
   - CSRF missing on all Wave2/3 POST endpoints (~30 routes) — add `Session::verifyCsrf()` or a CsrfMiddleware per AGENTS.md invariant 7
   - Seed reality gap: README/specimen credentials don't exist in DB; either apply `dcit24_resto_erp.sql` seed to MySQL or regenerate specimens against actual accounts
   - `login_attempts` table missing from migrations (only in dcit24 sql) → fresh installs lack throttle persistence until `ensureTable()` lazily creates it
2. **Incomplete Business Logic / Routes / Views:**
   - Feature-flag enforcement gaps: `enable_floor_plan`, `enable_inventory_erp` never checked; `enable_deposits`/`enable_loyalty` only on 4 controllers
   - `StockLedgerService`, ingredients/menu_item_recipes/purchase_orders/stock_movements tables have **no routes/controllers** — inventory ERP schema is dead capacity
   - `AuditLogger` service unused; `Wave1CoreServices.php` dead duplicate (delete or wire); `RestaurantDiscoveryController` is a 21-line SORT_ALLOWLIST subclass stub; root `public/` stale tree
   - `NoShowBackfillService` named differently (WaitlistController::autoBackfill); notification_logs table absent (waitlist notify is audit-stub only)
   - Analytics is JSON/API-only — no dedicated analytics view beyond dashboard embed; menu_86 exists but no inventory/recipe UI
   - `/diagnostics/sabotage` should be gated behind APP_ENV/APP_DEBUG
3. **Rubric, XAMPP Packaging & Academic Docs:**
   - Rebuild `dist/dcit24-resto-erp-xampp.zip` (stale since 2026-11-22, predates Wave2/3 + theming)
   - Reconcile SPECIFICATION.md naming (`organizations`→`tenants`, route list, 18-vs-22 table count) or add an ADR noting the drift
   - Update README evaluation-accounts table to match whatever seed is actually shipped
   - Clean root-level LaTeX artifacts (`main.*`) and empty `tests/unit`, `tests/fixtures` dirs
   - Decide fate of unmerged `feat/modify-readme-add-team-name` (1 commit) and stash@{0}; 8 `.claude/worktrees/*` + 2 Orca worktrees are merged and prunable
