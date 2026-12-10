<h1 align="center" style="font-weight: bold">
    Changelog
</h1>

This software uses [Semantic Versioning v2.0.0](https://semver.org/spec/v2.0.0.html). This changelog is based on [keepachangelog.com v1.1.0](https://keepachangelog.com/en/1.1.0/).

**Types of Changes**

- `Added` for new features.
- `Changed` for changes in existing functionality.
- `Deprecated` for soon-to-be removed features.
- `Removed` for now removed features.
- `Fixed` for any bug fixes.
- `Security` in case of vulnerabilities.

## [Unreleased]

### Changed

- Rebranded all customer-facing display strings from "Lyra Phasma" to "Panlasang Pinoy": `PANLASANG PINOY` storefront wordmark, `panlasangpinoy.` ERP console brand, page titles, footer/about copy, stylesheet renamed to `erp-panlasang.css`, and header brand tag now renders the tagline "The taste of Filipino hospitality." from system config. Author/copyright metadata now reads "Phasmotaxis Team" (`system.author`, `pdfauthor`, paper title page).

### Added

- Added `dev/scripts/py/seed_users_stress.py`, a mass-account stress seeder that distributes configurable volumes of users (default 15,000) and audit logs (default 25,000) across existing tenants without polluting `/discover`; all seeded accounts share the `Password123!` bcrypt hash for evaluation login.

### Fixed

- WCAG AA contrast remediation: muted text tokens darkened from `#718078` (~3.6:1 on ivory/cream surfaces) to `#5f6a63` (~4.8:1) across `themes/default.css`, `app.css`, and `erp-panlasang.css`; unthemed `base.css` fallbacks moved from `#827b74` to `#6e675e`; ERP table headers `#8a968e` → `#5f6a63`; storefront muted literals `#778074` → `var(--muted)`.
- Readability: storefront micro-labels (`.ref-field label`, `.ref-trust`, `.ref-rating small`) bumped from 0.55rem (~8.8px, below legible minimum) to 0.7rem, and the mobile `.ref-trust` override from 0.5rem to 0.65rem.
- Rewrote `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, and `.github/ISSUE_TEMPLATE/task_ticket.md` for the solo-author/agent workflow, removing references to the retired team task queue, onboarding handbook, and Messenger claiming protocol.
- Wave-3 QA remediation: `/admin/users`, `/admin/staff`, `/superadmin/users`, and `/superadmin/audit-logs` are now paginated (50 rows/page) via a shared `partials/pagination.php` component instead of rendering thousands of rows; `/superadmin/users` Tenant column now JOINs `tenants` for real names; staff roster surfaces pending invites and flash feedback, and staff invite/revoke/role POSTs redirect for browsers instead of returning raw JSON.
- Security: guest bookings no longer bind `reservations.customer_id` by unverified email — only an authenticated session user whose email matches gets bound, closing a cross-customer deposit/loyalty theft path at checkout; admin reservation `customer_id` is now validated to belong to the organization; `GET /loyalty/points` no longer auto-creates guest users; SuperAdmin org create/update now validates subdomain format and returns proper 4xx/5xx JSON statuses; `party_size` rejects non-numeric input on booking, waitlist, and admin reservation writes.
- UX/a11y: skip-link added to storefront and ERP layouts (WCAG 2.4.1); dead "Cancel Reservation"/"Leave Queue" controls hidden on terminal-state pages; dead "Edit" link hidden for SuperAdmin rows in the tenant user roster; error pages use `h1`; login page shows the brand tagline.

### Removed

- Retired the group-delivery documentation suite now that the project is solo-authored: `docs/TEAM-ALLOCATION.md`, `docs/TEAM-ALLOCATION-TASKS.md`, `docs/TEAM-ONBOARDING-GUIDE.md`, `docs/TEAM-TASK-QUEUE.md`, and `docs/GROUPMATE-START-HERE.md`. All inbound links in `README.md`, `docs/AI-BRIEFING.md`, `docs/CODE-MAP.md`, `docs/MODIFICATION-GUIDES.md`, `docs/AI-TOOLING.md`, and `docs/PROJECT-CONTEXT-HANDOFF.md` were repointed to `AGENTS.md`/`CONTRIBUTING.md` or removed. The paper's roster, reflections, and governance chapters were rewritten for single-author attribution. Also removed the stale `CODEBASE-STATE-REPORT.md` snapshot superseded by `docs/CODE-MAP.md`.

### Added

- Added `docs/ADVERSARIAL-TESTING.md` documenting the two-wave Playwright green/red-team E2E campaign (~1,400 live checks), the defect taxonomy it produced, the hardening invariants it locked in, and how to re-run the suites under `dev/e2e/pw/`.
- Added wave-2 E2E artifacts under `dev/e2e/pw/` (GT1 regression, GT2 coverage, RT1 fix-regression, RT2 injection, RT3 state-machine specs, reports, and raw results).

### Security

- Closed reservation lifecycle holes found by the state-machine red team: guest cancel restricted to `pending`/`confirmed`; admin `update()` can no longer set `completed`/`no_show` or resurrect terminal reservations and now releases slots on `→cancelled`; admin `cancel`/`noShow` reject terminal states; checkout re-verifies status under `SELECT ... FOR UPDATE` inside the settlement transaction; `bill_centavos` clamped to ₱50,000.
- Closed cross-tenant ledger theft: `customer_id` parameters in the loyalty and deposit portals must belong to the requesting org; deposit holds capped at ₱50,000 and loyalty earns at 10,000 points per call; successful guest bookings now remove the customer's open waitlist entries.
- Hardened request parsing against array-parameter denial-of-service: `Request::getBody()` collapses non-scalar values (`table_ids` keeps flat scalars only) and `Request::getParam()` returns defaults for arrays, eliminating "Array to string conversion" HTTP 500s across all list and booking endpoints; `ListQuery::str()` guards remaining direct `$_GET` reads.
- Neutralized CSV formula injection in `/user/export` (cells starting with `=`, `+`, `-`, `@`, tab, or CR are apostrophe-prefixed) and added `checkdate()` validation to `/discover/:id/availability` dates.
- Fixed public menu HTML (`/menu/:id`, `/discover/:id/menu`) which rendered the 500 error card due to an unpopulated `$restaurantData`, and made `ReviewModerationController::approve` persist `reviews.approved = 1` (previously a no-op).
- Discover search now uses proper `ESCAPE '!'` LIKE clauses (literal `%`/`_` matching) plus compact alphanumeric matching so `dostres`/`dos-tres` resolve "Dos Tres".

- Added universal `App\Middleware\CsrfMiddleware` (`src/app/Middleware/CsrfMiddleware.php`) enforcing per-session CSRF token validation on every state-changing request (POST/PUT/PATCH/DELETE) before route dispatch, accepting `_csrf` POST fields or the `X-CSRF-Token` header with `hash_equals()` comparison, logging rejections to the audit trail, and rendering HTTP 403 on failure.
- Extended `Session::verifyCsrf()` to also accept the `X-CSRF-Token` header for JSON/AJAX clients, and added `Session::verifyCsrf()` defense-in-depth calls to all POST handlers across DiningZones, DiningTables, Waitlist, MenuItem, StaffRBAC, Restaurant, ReviewModeration, ReviewSubmission, WaitlistPortal, and DepositPortal controllers.
- Added `_csrf` hidden fields to all remaining POST forms (customer booking, booking confirmation cancel, restaurant review, waitlist join/cancel) and a `csrf-token` meta tag plus `window.eimsFetch` header-injecting fetch wrapper (`src/public/assets/js/app.js`).
- Gated `/diagnostics/sabotage` behind `APP_DEBUG === 'true'`; the route now returns HTTP 404 in production builds.
- Removed the dead duplicate Wave-1 services bundle and unused `AuditLogger` service (audit logging consolidated onto `App\Core\Audit`).

### Changed

- **Frontend redesign ("Tablely" warm SaaS aesthetic)**: adopted a warm-neutral design language inspired by modern restaurant-reservation SaaS — warm paper backgrounds (`#f7f5f2`), terracotta accent (`#b85c38`), white cards with 18px radius + hairline borders + soft shadows, pill buttons/badges, dark gradient hero banners, tinted status pills, and a sticky top navbar.
  - `themes/default.css` rewritten as the new "Tablely" warm theme and is now the **platform default theme** (previously `lyra`); all four themes gained new tokens (`--radius-lg`, `--pill-radius`, `--shadow-*`, `--hero-gradient`, `--hero-text-muted`).
  - `base.css` fully restyled (all existing selectors preserved for backward compatibility) and gained new component classes: `.hero-banner`, `.stat-card`, `.pill-badge`, `.status-pill--*`, `.tabs`/`.tab`, `.sidebar-nav`, `.table-wrap`, `.badge-warning`, plus styles for previously-unstyled view classes.
  - `app.css` floor-plan statuses moved to theme-token tinted pills; nav items are now pill-style with active states; added `.floor-plan-legend` styles.
  - `layouts/header.php` rebuilt as a sticky brand navbar (brand wordmark + theme switcher + pill nav); `layouts/footer.php` modernized; `theme-engine.js` fallback theme changed to `default`.
  - Deleted dead `src/public/assets/css/style.css` (unreferenced duplicate stylesheet).
- Rewrote `docs/TEAM-TASK-QUEUE.md` from 54 hyper-detailed step-by-step tickets into 24 broad outcome-based tickets across 9 epics. Tickets now state a Goal, Scope areas, Definition of Done, and Deliverable Path instead of scripted steps. Added dedicated epics for smoke testing & automated QA (TSK-08–TSK-10), manual cross-platform QA (TSK-11–TSK-13), and UI/UX polish (TSK-14–TSK-16), plus final integration/submission tickets (TSK-23–TSK-24). Updated all "54-ticket" references and ticket-ID examples in `TEAM-ONBOARDING-GUIDE.md`, `TEAM-ALLOCATION.md`, `TEAM-ALLOCATION-TASKS.md`, `GROUPMATE-START-HERE.md`, and `README.md`.

### Fixed

- Fixed double-rollback bug in `DepositLedgerService` and `LoyaltyLedgerService`: after an overdraw/insufficient-funds path rolled back an exec-begun SQLite transaction, the catch block rolled back again because `$beganViaExec` was never reset, producing `PDOException: cannot rollback - no transaction is active` that masked the real `InvalidArgumentException`/`RuntimeException`. The transaction closures now reset the flag after COMMIT/ROLLBACK.

### Added

- Added `src/database/seeds/003_featured_partners.sql` seeding six featured Filipino partner restaurants (KOKOKS, Dos Tres, KripyPapi, Kape & Pandesal, On D Wings, Samgyup sa Farm Fresca Indang) as additional tenant organizations with feature flags, dining zones and floor-plan tables, full reference menus (integer centavos), and approved guest reviews; mirrored in section 23 of `src/database/dcit24_resto_erp.sql` for XAMPP/SQLite bootstrap. Existing tenants, eval accounts, and fixtures are unchanged.
- Added `src/app/autoload.php`, a single PSR-4-style autoloader for the entire `App\` namespace (`App\Core\X` → `app/Core/X.php`, etc.). Every entry point (`src/public/index.php`, `dev/tests/runner.php`, `dev/tests/unit/run_unit.php`, `dev/tests/test_concurrency.php`) now requires it once, replacing ~70 manual `require_once` lines — adding a new class requires zero registration anywhere.
- Consolidated the test tree: deleted the stale root `tests/` mirror (`tests/runner.php`, `tests/integration/RestaurantERP_Test.php` were older duplicates of `dev/tests/`); moved `tests/unit/run_unit.php` to `dev/tests/unit/run_unit.php`. `dev/tests/` is now the single test tree.
- Removed `docker-compose.example.yaml` (stale hardcoded-credential duplicate of `docker-compose.yaml`).
- Added comprehensive teammate onboarding documentation suite: `docs/AI-BRIEFING.md` (single agent-orientation doc with copy-paste prompt for any AI coding agent), `docs/CODE-MAP.md` (annotated inventory of every repository file, directory, and the end-to-end request lifecycle), `docs/MODIFICATION-GUIDES.md` (task-based "I want to change X → edit Y" recipes covering front-of-house views/themes, backend routing and middleware, dual-driver database work, services, testing, and justfile automation), and `docs/AI-TOOLING.md` (Devin CLI sign-up/install/usage guide plus Orca multi-agent orchestration instructions with Linux `/usr/bin/orca` screen-reader collision warning).
- Added `docs/GROUPMATE-START-HERE.md`, a five-step quickstart table-of-contents for new teammates covering AI tool install, app boot, agent briefing, task selection, and golden rules.
- Added "Chapter 0: AI-First Setup" to `docs/TEAM-ONBOARDING-GUIDE.md` instructing every teammate (and their AI agent) to install Devin CLI and Orca first, launch Devin in bypass mode (`devin --permission-mode bypass` / `/bypass`), and follow the Golden Git Workflow.
- Hardened `docs/AI-TOOLING.md` Devin CLI installation with prerequisite checks, PATH troubleshooting, auth recovery table, and a full bypass/autonomous permission-mode guide; expanded Orca setup with verification steps.
- Added Devin CLI + Orca install/verify/bypass sections to `docs/getting-started/` (handbook index, Linux prerequisites/installation/verification, Windows prerequisites/installation).
- Added Golden Git Workflow and bypass-mode rules to `docs/AI-BRIEFING.md` so agents follow branch/atomic-commit/PR discipline and skip permission prompts.
- Linked the new documentation hub entries from root `README.md` and added Code Map / Modification Guides pointers to `AGENTS.md` for agent discoverability.
- Added `src/database/seeds/002_eval_users.sql` seeding the documented evaluation tenants (Hiraya Bistro, Katipunan Grill) and six role-masked demo users; `dev/scripts/py/migrate.py` now applies every `*.sql` file in `src/database/seeds/` in sorted order for both MySQL and SQLite fallback.
- Added multi-tenant branding and theming engine (`TASK-022`) featuring modular CSS custom property stylesheets for Personal Platform (`src/public/assets/css/themes/lyra.css`), Filipiniana Heritage (`src/public/assets/css/themes/hiraya.css` for Hiraya Bistro), and Rustic Smokehouse (`src/public/assets/css/themes/katipunan.css` for Katipunan Grill).
- Implemented dynamic tenant theme resolution cascade in `src/app/Views/layouts/header.php` evaluating user cookie overrides, authenticated session tenant context (`tenant-hiraya-001`, `tenant-katipunan-002`), request URI patterns, and platform defaults.
- Added accessible zero-dependency live stage theme switcher in global navigation header (`src/public/assets/css/theme-engine.js` and `src/app/Views/layouts/header.php`) with dual persistence in `localStorage` and `theme` cookie (`SameSite=Lax; max-age=31536000`) enabling real-time presentation switching without page reload.
- Extended `src/public/assets/css/base.css` and `src/public/assets/css/app.css` component primitives (buttons, badges, cards, tables, forms, pagination, floor plans) to consume semantic CSS custom properties while maintaining the zero inline `style=""` invariant and WCAG AAA/AA compliance (up to 18.2:1 contrast).
- Authored comprehensive theming manual in `docs/dev/theming-guide.md` and empirical audit report in `docs/dev/ai/audit/branding-theming-report.md`.
- Recorded ADR-012 (Multi-Tenant Visual Identity, Dynamic Theming Engine, and Heritage Contrast Compliance) in `docs/dev/specifications/architecture.md` and registered theme metadata in `dev/values/constants/main.yaml`.
- Added common diagnostics and auto-escalation engine across all Justfile recipes (`dev/scripts/sh/ensure-docker.sh`) providing cross-platform Docker daemon auto-escalation, systemd socket recovery, macOS Colima/OrbStack start, Windows Docker Desktop detection, and high-contrast actionable recovery banners.
- Added `dev/scripts/sh/doctor.sh` and `just doctor` recipe providing a comprehensive 18-point environmental health audit across Docker Daemon, Docker Compose, network ports (80, 8080, 3306), host PHP runtime & PDO drivers, Python 3 / uv, Just, XeLaTeX, latexmk, biber, Zip / Unzip, and SQLite database (`src/database/eims.db`).
- Implemented `just fix-docker` and `just fix-perms` recipes for automated Docker daemon start and socket/storage permission remediation.
- Upgraded `just test` to an adaptive dual-mode runner executing `php tests/runner.php` and `php dev/scripts/php/test-hardening.php` via host PHP directly when Docker is inactive, preventing hard-fail interruptions.
- Enhanced `dev/scripts/py/migrate.py` (`just migrate` and `just seed`) with empirical MySQL availability probes and automatic SQLite fallback readiness checks (`src/database/eims.db` and `storage/fallback.sqlite`).
- Added `dev/scripts/sh/check-latex.sh` pre-flight guard in `just paper` emitting platform-specific package installation commands across apt, dnf, pacman, brew, and nix on missing XeLaTeX/latexmk binaries.
- Retrofitted all `justfile` recipes (`up`, `down`, `restart`, `logs`, `ps`, `build`, `lint`, `test-sabotage`, `test-hardening`, `test-integration`, `package`) with pre-flight diagnostics and graceful offline handling.
- Documented cross-platform diagnostics and auto-escalation patterns in `docs/dev/tooling.md` and `README.md`.
- Resolved standalone XAMPP / Apache alias rewrite compatibility by adding `src/public/.htaccess` and repository root `.htaccess`, and introducing dynamic base path detection (`Request::getBasePath()`, `Request::url()`), URI prefix stripping in `Request::getPath()`, and auto-prepending base paths on root-relative redirects in `Response::redirect()`.
- Implemented accessible, semantic role-aware navigation bar in `src/app/Views/layouts/header.php` rendering dedicated navigation links and direct logout actions per role (SuperAdmin, Restaurant Admin, FrontOfHouse, Kitchen, Customer, Staff).
- Enriched `src/app/Views/dashboards/admin.php` with direct navigation cards and action links to all 8 core ERP modules (Tables, Zones, Reservations, Waitlist, Menu 86-List, Staff RBAC, Analytics, Reviews) and Public Marketplace.
- Added missing reservation lifecycle action `noShow` in `src/app/Controllers/ReservationController.php` releasing occupied slot buckets and transitioning status to `no_show`.
- Added "Add New Menu Item" form, allowlist search/sort toolbar, and soft-delete archive action in `src/app/Views/admin/menu_86.php` and `src/app/Controllers/MenuItemController.php`.
- Added allowlist search, filter, and sort controls across all domain resource roster views (Reservations, Tables, Menu Items, Waitlist).
- Added comprehensive step-by-step XAMPP / WAMP installation instructions and prominent role credentials table to root `README.md`.
- Updated `dev/scripts/sh/package-xampp.sh` to explicitly bundle `.htaccess` dotfiles into `dist/dcit24-resto-erp-xampp.zip` with verified archive integrity.
- Sanitized residual inline styles across all specimen files in `docs/specimens/screenshots/`, achieving 100% zero inline styles across the entire repository.
- Added append-only `LoyaltyLedgerService` (`src/app/Services/LoyaltyLedgerService.php`) providing atomic, immutable loyalty point accounting (`earnPoints`, `redeemPoints`, `getBalance`, `getLedger`) with dynamic `SUM(points_delta)` queries preventing balance-drift race conditions.
- Added `applyDeposit` to `DepositLedgerService` allowing held diner reservation deposits to be atomically applied toward bill settlements upon completion.
- Implemented `TableAllocator::completeReservation` for atomic reservation status transition to `completed` and immediate release of occupied 15-minute slot buckets from `reservation_slots`.
- Integrated complete end-to-end reservation checkout pipeline into `ReservationController::checkout` (ERP staff management) and `BookingFlowController::checkout` (Customer self-checkout), enforcing role authorization, deposit settlement deduction, slot bucket release, and automatic loyalty point accrual.
- Added Test 41 (`reservation_checkout_flow_deposit_and_loyalty_accrual`) in integration test runners (`tests/runner.php` and `dev/tests/runner.php`) covering full checkout lifecycles, duplicate checkout rejections, and dual-driver state verification across 41 total integration tests.
- Added `Request::setBody` to `App\Core\Request` for test and synthetic body parameter injection.
- Refreshed standalone air-gapped XAMPP deployment package (`dist/dcit24-resto-erp-xampp.zip`, 176 KB) via `dev/scripts/sh/package-xampp.sh` bundling the complete source, assets, and schema seeds.
- Verified academic monograph XeLaTeX compilation (`Paper/main.pdf`, 78 KB) matching CvSU monograph requirements.
- Codified 10 master project engineering invariants derived from the ITEC50 Practical codebase directly into root `AGENTS.md` under `## Codified Project Philosophies (Adapted from ITEC50 Practical)` covering Cartesian zero-trust verification, clean-room vanilla PHP 8.3 architecture, dual-driver resilience, zero inline styles, pessimistic UI updates, 15-minute slot discretization, unified authentication, air-gapped self-sufficiency, task centralization, and red-team QA with 100% `php -l` pre-flight validation.
- Completed comprehensive Round 2 Red Team Adversarial Re-Audit in `docs/dev/ai/audit/dcit24-red-team-r2-re-audit.md`, empirically validating zero broken gates, dining table mutation guards, and sort allowlist sanitization under 40+ hostile SQL injection fuzz vectors.
- Added complete Restaurant Client ERP controller and view suite for Userspace 2 per `docs/SPECIFICATION.md` Section 2.2.B and Section 4:
  - `DiningZonesController` & `DiningTablesController`: Floor plan management, semantic grid layouts, and real-time status mapping.
  - `ReservationController`: 15-minute boundary snapping, multi-table bookings, and double-booking prevention via `TableAllocator`.
  - `WaitlistController`: Walk-in party queue with automated cancellation backfilling and table reassignment.
  - `MenuItemController`: Menu catalog and real-time 86-list toggling with kitchen-specific permissions.
  - `StaffRBACController`: Multi-tenant staff directory, invite tokens, role updating, and strict privilege escalation defenses.
  - `AnalyticsController`: KPI metrics including table turnover, peak hour distribution, no-show rates, and integer centavos revenue.
  - `ReviewModerationController`: Customer review moderation queue, spam heuristics, and manager response system.
  - `RestaurantController`: Tenant restaurant provisioning and settings management.
- Added full Customer Portal routes and controllers for Userspace 3 per `docs/SPECIFICATION.md` Section 2.2.C and Section 4 (`DiscoveryController`, `SlotAvailabilityController`, `BookingFlowController`, `MenuSyncController`, `WaitlistPortalController`, `ReviewSubmissionController`, `DepositPortalController`, `LoyaltyPortalController`, `ConciergeController`, and `CustomerController`).
- Implemented real-time discretized 15-minute slot table availability calculation with abstract capacity counts and privacy-preserving status indicators without leaking floor plan table IDs or coordinates.
- Implemented real-time booking lifecycle with RFC 5322 email validation, clock drift grace checks, atomic allocation via `TableAllocator`, email confirmation verification, and self-service cancellation with slot cleanup.
- Implemented kitchen 86-list live menu sync with centavo currency formatting and dietary/allergen tag extraction.
- Implemented remote waitlist registration with live queue position calculation and cancellation.
- Implemented review submission with 1-5 rating validation, minimum length check, and anti-spam heuristic hyperlink auto-moderation.
- Implemented feature-gated deposit and loyalty ledger portals protected by `FeatureFlagService::isEnabled` guards, append-only immutable balance calculations, and overdraft protection.
- Implemented deterministic Concierge recommendation engine scoring slots by dietary matches, non-peak bonus windows, and rating.
- Implemented customer portal semantic HTML5 views (`discover.php`, `restaurant.php`, `booking.php`, `booking_confirmation.php`, `waitlist.php`) under strict Content Security Policy.
- Added dynamic route parameter parsing (`:param`) and HTTP `PUT`, `PATCH`, `DELETE` methods in native `Router.php` and `Request.php`.
- Added comprehensive integration test suite in `tests/runner.php` and `dev/tests/runner.php` covering all Client ERP and Customer Portal endpoints with 40/40 tests passing (including table mutation guard and sort allowlist sanitization).
- Added tenant-scoped restaurant ERP operations for dining zones, tables, reservation intake, and reservation administration.
- Added customer restaurant browsing, menu detail, and CSRF-protected reservation booking routes.

### Changed

- Normalized `Paper/` directory structure to lowercase `paper/`, updating `justfile` recipes (`just paper`, `just paper-clean`) and Git tracking.
- Engineered comprehensive 40-page XeLaTeX academic defense monograph (`paper/main.pdf`, 275 KB) matching CvSU DCIT24 capstone standards, with 7 modular sections (8,556 words, 27 peer-reviewed and primary source citations in biblatex/biber APA style). Formalized the complete 18-table relational schema across 5 operational domains, `TableAllocator` 15-minute slot discretization, row-level pessimistic locking, formal mathematical proof by contradiction of double-booking prevention (Theorem 4.1), atomic multi-table combinability, active-state mutation guards (Invariants 5.1 & 5.2) yielding HTTP 422, signed centavo financial ledgers, and Cartesian Zero-Trust empirical evaluation across 41 integration tests, 82 hardening tests, and 15 adversarial Red Team probes.
- Repaired conflicted dashboard views while preserving strict typing, CSRF fields, and semantic CSS classes.
- Changed `APP_DEBUG` default from `true` to `false` in `.env.example` and `docker-compose.yaml` for production-safe defaults; developers must explicitly opt in to debug mode.

### Fixed

- Remediated all 9 broken findings from Red Team Adversarial Audit Round 1 (`docs/dev/ai/audit/iterative-green-r1.md`):
  - Fixed relational schema parity between `database/dcit24_resto_erp.sql` and `paper/sections/06-database-design.tex` across all 22 tables with zero AST discrepancies.
  - Enforced strict topological table creation order in `dcit24_resto_erp.sql` with cross-driver comment guards (`/*!40014 SET FOREIGN_KEY_CHECKS=0 */`).
  - Replaced MySQL-specific `ON DUPLICATE KEY UPDATE` syntax in `database/seeds/init_seed.sql` with cross-driver standard `REPLACE INTO`.
  - Updated `Database::bootstrapSqliteSchema()` to provision all 22 operational tables on fallback with translation of `AUTO_INCREMENT` to SQLite `AUTOINCREMENT`.
  - Synchronized temporal reservation evaluations to UTC using explicit bound parameters (`gmdate('Y-m-d H:i:s')`) in `DiningTablesController` and `TableAllocator`, eliminating the 8-hour timezone offset.
  - Fully qualified sort allowlists with explicit table aliases (`r.created_at`, `t.code`, `t.capacity`, `m.name`) across all controllers with JOIN queries.
  - Verified LaTeX bibliography citations in `paper/references.bib`, producing a clean 63-page monograph (`paper/main.pdf`, 343 KB) with zero undefined warnings.
  - Updated `dev/scripts/sh/package-xampp.sh` to bundle `README.md` alongside `README-XAMPP.txt` and verified `.htaccess` rewrite rules for subfolder deployments.
  - Populated comprehensive, parent-before-child seed records across all 22 operational tables in `database/dcit24_resto_erp.sql`.
- Added dining table mutation guard in `DiningTablesController`: table deletion, archiving, and capacity reductions are strictly blocked with HTTP 422 (`Cannot archive table: active future reservations exist.`) if active future reservations (`status IN ('pending', 'confirmed', 'seated')` with `end_at > NOW()`) reference the table.
- Implemented strict `SORT_ALLOWLIST` mapping constants and direction sanitization (`ASC`/`DESC`) across primary list controllers (`ReservationController`, `DiningTablesController`, `WaitlistController`, `MenuItemController`, `ReviewModerationController`, and `RestaurantDiscoveryController`), preventing unvalidated user input from reaching `ORDER BY` clauses while maintaining safe fallbacks.
- Added `RestaurantDiscoveryController` subclass extending `DiscoveryController` to satisfy exact discovery class name contracts.
- Added `Response::getStatusCode()` and test mode state tracking in `Response.php`.
- Added `require_once __DIR__ . '/AuthMiddleware.php';` in `RoleMiddleware.php` for isolated execution resilience.
- Replaced MySQL-only feature-flag upserts and timestamp expressions in reservation, audit, stock, and deposit services with SQLite-compatible statements.
- Fixed reservation overlap detection to fetch from the prepared statement after executing it.
- Removed hardcoded test password `Password123!` from tracked specimen `docs/specimens/screenshots/09_admin_users.html` (line 74).

### Security

- Hardened `DepositLedgerService` with strict positive integer validation across all mutation methods and driver-aware atomic overdraft protection (`executeAtomicDeduction` using `BEGIN IMMEDIATE` on SQLite and `SELECT ... FOR UPDATE` on MySQL), eliminating balance inflation and unauthorized overdraft vulnerabilities.
- Hardened `LoyaltyLedgerService` with positive points validation and driver-aware atomic transaction locking in `redeemPoints()`, eliminating race conditions and double-spending vulnerabilities.
- Aligned `login_attempts` schema between SQL DDL, `LoginThrottle.php`, and LaTeX Data Dictionary (`scope`, `subject`, `attempted_at`).
- Expanded `dev/scripts/sh/test-panel-sabotage.sh` with test 5/5 to verify `APP_DEBUG=false` suppresses stack traces and exception details in HTTP 500 responses, enabling production hardening validation.
- Documented targeted account lockout (3-day hold) as a known design trade-off in `docs/GETTING-STARTED.md`, explaining the restaurant ERP security-availability balance: per-email rate limit (5 failures/15min) blocks brute force without emergency database intervention, per-IP limit (10 failures/15min) prevents collateral lockout on shared IPs.
- Verified `App\Core\LoginThrottle` dual-scope rate limiting: per-IP (10 failures/15min) and per-email (5 failures/15min) tracked separately, with only per-email counter cleared on successful login to deter distributed attacks.

### Security

- Expanded `dev/scripts/php/test-hardening.php` from 22 to 82 unit and source-level assertions, covering SQL injection payloads on sort, filter and search parameters, a grep check for forbidden calls in `src/`, XSS escaping of script and attribute payloads, mass assignment on `is_active` and `role_mask`, cross-tenant access through `AdminController::findManageableUser`, and `LoginThrottle::resolveClientIp` trusted-proxy handling. HTTP-level checks are not included.
- Enforced strict air-gap compliance in `src/public/index.php` Content-Security-Policy header by removing external font declarations in favor of `'self'`.
- Removed the hardcoded default password from `AdminController::createUser`; the admin now enters a password of 12 to 72 bytes, hashed with `password_hash`.
- Added per-session CSRF tokens in `Session::csrfToken` and `Session::csrfField`, and enforced them with `Session::verifyCsrf` on every POST handler, which returns HTTP 403 on mismatch.
- Called `session_regenerate_id(true)` through `Session::regenerate` after a successful login to prevent session fixation.
- Removed the seeded `Password123!` accounts from `init_seed.sql` and from `Database::bootstrapSqliteSchema`, so a fresh install creates no user rows.
- Added `src/database/bootstrap_superadmin.php`, a command-line-only script that creates the first SuperAdmin from `SUPERADMIN_EMAIL` and `SUPERADMIN_PASSWORD`, and leaves an existing `password_hash` unchanged.
- Changed `Session::start` to `SameSite=Strict`, `Secure` when served over HTTPS, and `use_strict_mode`, so the session cookie is not sent on cross-site requests.
- Added `App\Core\LoginThrottle`, which refuses login after 5 failed attempts per client IP or per email within 15 minutes, and returns HTTP 429.
- Changed `AuthController::login` to verify unknown emails against a constant bcrypt hash and to return the same `Invalid email or password.` message for unknown emails and wrong passwords.
- Added `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options` and `Referrer-Policy` headers in `public/index.php`, with no inline script or style allowed.
- Changed `ErrorHandler::renderDiagnosticScreen` to show the stack trace and source only when `APP_DEBUG` is exactly `true`, and to log the full detail with a `request_id` through `error_log`.
- Changed `views/errors/500.php` to show a generic message and the `request_id` in production.
- Removed the `GET /logout` route, so logout requires a `POST` with a CSRF token.
- Moved the debug screen's inline `<style>` block to `public/assets/css/diagnostic.css`.

### Added

- Created `dev/scripts/py/check_links.py` to recursively validate Markdown link resolution across `docs/` and root `README.md`.
- Created `docs/getting-started/README.md` as the unified getting started handbook index with foundational computing definitions (`terminal`, `container`, `environment variable`).
- Wired `test-hardening` and `check-links` into `just test` runner in `justfile`.
- Updated `dev/scripts/sh/test-panel-sabotage.sh` with explicit `APP_DEBUG=true` flag for visual diagnostic console verification.
- Updated `dev/scripts/py/screenshot_routes.py` with CSRF extraction for authenticated login and logout flows across all 13 canonical routes.
- Added `AdminController::editUser` and `AdminController::updateUser` to edit a tenant user's `first_name`, `last_name` and `role_mask`, restricted to the caller's tenant and written to `audit_logs`.
- Added `AdminController::deleteUser` behind a POST confirmation form with CSRF check, blocking self-deletion and writing a `USER_DELETE` audit row.
- Added `SuperAdminController::editOrganization` and `SuperAdminController::updateOrganization` to edit a tenant's `name` and `is_active`, written to `audit_logs`.
- Added search, sort and role filter to the admin and SuperAdmin user lists through `App\Core\ListQuery`, using bound `LIKE` parameters and whitelisted sort and role maps.
- Added `App\Core\Validator` for email, name, password, and subdomain rules, shown as field-level errors in the forms.
- Added `App\Core\Audit::record` to write `audit_logs` rows from the controllers.

- Initialized repository directory structure matching Section 2 specification in [`docs/dev/specifications/architecture.md`](dev/specifications/architecture.md).
- Created root [`README.md`](../README.md) with bidirectional navigation links to operational runbooks and specifications.
- Added agent governance rules in root [`AGENTS.md`](../AGENTS.md) enforcing non-interactive shell execution, explicit Git staging, and documentation sync.
- Defined sub-task execution contracts `task-001-scaffolding.contract.md` and `task-002-docker.contract.md` in [`docs/dev/ai/tasks.md`](dev/ai/tasks.md).
- Implemented multi-stage containerization in [`docker/php/Dockerfile`](../docker/php/Dockerfile), [`docker/nginx/nginx.conf`](../docker/nginx/nginx.conf), and [`docker-compose.yaml`](../docker-compose.yaml) for isolated local development.
- Authored air-gap image archiving utility in [`dev/scripts/sh/pre-cache.sh`](../dev/scripts/sh/pre-cache.sh) for defense against connectivity loss.
- Configured task orchestration runner in [`justfile`](../justfile) with `setup`, `build`, `up`, `down`, `test`, and `pre-cache` targets.
- Added MIT license terms in [`LICENSE`](../LICENSE), [`docs/LICENSE.md`](LICENSE.md), [`docs/licenses/MIT.md`](licenses/MIT.md), and attribution ledger in [`docs/NOTICE.md`](NOTICE.md).
- Authored dynamic YAML metadata parser in [`src/app/Views/partials/header.php`](../src/app/Views/partials/header.php) consuming [`dev/values/constants/main.yaml`](../dev/values/constants/main.yaml) for unified application branding.
- Implemented Live Panel Sabotage verification suite in [`dev/scripts/sh/test-panel-sabotage.sh`](../dev/scripts/sh/test-panel-sabotage.sh) asserting error elevation, visual diagnostic rendering, and syntax integrity.
- Expanded `SuperAdmin` authority in [`src/app/Controllers/SuperAdminController.php`](../src/app/Controllers/SuperAdminController.php) to govern cross-tenant organizations, administrators, users, and audit records under [ADR-006](dev/specifications/architecture.md).
- Implemented full canonical 13-route inventory in [`src/public/index.php`](../src/public/index.php) and [`src/app/Core/Router.php`](../src/app/Core/Router.php).
- Created pure clean-room PHP YAML dictionary parser in [`src/app/Core/Config.php`](../src/app/Core/Config.php) eliminating external dependencies.
- Authored multi-session route verification suite in [`dev/scripts/py/screenshot_routes.py`](../dev/scripts/py/screenshot_routes.py) capturing visual specimens under [`docs/specimens/screenshots/`](specimens/screenshots/).
- Created database migration and seed runner in [`dev/scripts/py/migrate.py`](../dev/scripts/py/migrate.py).
- Engineered modular XeLaTeX academic defense paper in [`paper/`](../paper/) (`main.tex`, `preamble.tex`, `sections/`, `references.bib`).
- Authored static asset optimization and air-gap integrity verification script in [`dev/scripts/sh/optimize-assets.sh`](../dev/scripts/sh/optimize-assets.sh).
- Authored developer runbooks in [`docs/dev/testing-runbook.md`](dev/testing-runbook.md) and [`docs/dev/tooling.md`](dev/tooling.md).
- Added AI agent operational handoff ledger in [`docs/dev/ai/agent-handoff.md`](dev/ai/agent-handoff.md).
- Added rules reconciliation audit matrix in [`docs/dev/ai/audit/rules-reconciliation.md`](dev/ai/audit/rules-reconciliation.md).
- Implemented RA 10173 data portability CSV export endpoint (`/user/export`) in [`src/app/Controllers/UserController.php`](../src/app/Controllers/UserController.php).
- Built semantic HTML views for landing (`home.php`), tenant organizations, users directory, audit logs, and dashboards.
- Added dynamic MySQL-to-SQLite3 runtime database failover and automated container chaos test suite in [`dev/scripts/sh/test-failover-chaos.sh`](../dev/scripts/sh/test-failover-chaos.sh).
- Implemented high-load chunked transactional bulk data seeder (`100,000+` records) in [`dev/scripts/py/seed_stress.py`](../dev/scripts/py/seed_stress.py).
- Implemented relational query SLA benchmark runner in [`dev/scripts/py/benchmark_queries.py`](../dev/scripts/py/benchmark_queries.py) with results audited in [`docs/dev/audit/database-performance.md`](dev/audit/database-performance.md).
- Authored accessible modular CSS variable design system in [`src/public/assets/css/base.css`](../src/public/assets/css/base.css), [`themes/default.css`](../src/public/assets/css/themes/default.css), and [`themes/lyra.css`](../src/public/assets/css/themes/lyra.css) derived from `piiiiink.json` with WCAG AA compliance.
- Created zero-dependency vanilla theme switcher engine in [`src/public/assets/css/theme-engine.js`](../src/public/assets/css/theme-engine.js).
- Authored 5-minute theme extension guide in [`docs/dev/theming-guide.md`](dev/theming-guide.md).
- Built bifurcated multi-tier onboarding runbooks for Linux (`docs/getting-started/linux/`) and Windows WSL2 (`docs/getting-started/windows/`) with student AI prompt templates.
- Upgraded automated route testing suite in [`dev/scripts/py/screenshot_routes.py`](../dev/scripts/py/screenshot_routes.py) to capture multi-viewport specimens (`desktop`, `tablet`, `mobile`) and generate [`docs/dev/audit/accessibility-report.md`](dev/audit/accessibility-report.md).

### Changed

- Updated canonical [`.gitignore`](../.gitignore) to enforce user-defined and template-level path exclusions.
- Integrated automated panel sabotage verification into [`justfile`](../justfile) `test` target.
- Purged legacy `.agents/` rules in favor of sanitized root [`AGENTS.md`](../AGENTS.md) and [`CLAUDE.md`](../CLAUDE.md).
- Expanded [`justfile`](../justfile) recipes to include `lint`, `test-sabotage`, `test-chaos`, `migrate`, `seed`, `seed-stress`, `benchmark-db`, `screenshot`, `paper`, `paper-clean`, and `optimize-assets`.
- Relocated rules reconciliation log to canonical path [`docs/dev/ai/audit/rules-reconciliation.md`](dev/ai/audit/rules-reconciliation.md).
- Relocated agent handoff journal to canonical path [`docs/dev/ai/agent-handoff.md`](dev/ai/agent-handoff.md).
- Purged 100% of inline `style="..."` attributes from all PHP views under `src/app/Views/` in favor of semantic CSS classes.

### Fixed

- Resolved PDO MySQL duplicate parameter binding exception for bitmask checks in [`src/app/Controllers/SuperAdminController.php`](../src/app/Controllers/SuperAdminController.php).
- Corrected root directory resolution in [`dev/scripts/py/migrate.py`](../dev/scripts/py/migrate.py).
