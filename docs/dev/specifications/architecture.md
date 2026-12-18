# Architecture Decision Records & System Architecture (WHY)

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

- **Root Navigation**: [Project Overview](../../../README.md)
- **Operational Guide**: [Getting Started Runbook](../../GETTING-STARTED.md)
- **Active Task State**: [Subsystem Task Ledger](../ai/tasks.md)
- **Change History**: [Changelog](../../CHANGELOG.md)
- **Contracts**:
  - [Database Contract](contracts/database.contract.md)
  - [RBAC Contract](contracts/rbac.contract.md)

---

## 1. System Mission & Context
The Enterprise Information Management System (EIMS) provides a secure multi-tenant operational data backbone. Designed to satisfy rigorous academic evaluation and defense panels, the system demonstrates computer science principles (deterministic state management, mathematical RBAC abstraction, unified exception routing) over production-grade IT infrastructure (isolated container networks, dual-driver database resilience, and air-gapped recovery).

---

## 2. Architectural Decision Records (ADRs)

### ADR-001: Native PHP 8.3 with Strict Typing
- **Status**: Accepted
- **Context**: The project requirement mandates standard web languages (PHP, HTML, CSS, SQL). Modern PHP 8.3 introduces robust type systems, union types, and enhanced error classes (`ParseError`, `TypeError`, `ValueError`).
- **Decision**: Enforce `declare(strict_types=1);` across all application files. Avoid heavy external web frameworks (e.g., Laravel, Symfony) to maintain absolute visibility into internal request pipelines during live code sabotage defense.
- **Consequences**:
  - Positive: Rapid cold starts, negligible memory footprint, 100% auditable source code during oral defense.
  - Negative: Routing, dependency injection, and request dispatching must be implemented clean-room without third-party abstraction packages.

### ADR-002: Dual-Driver Relational Data Abstraction (MySQL + SQLite Fallback)
- **Status**: Accepted
- **Context**: Evaluation environments frequently suffer from external MySQL daemon crashes, port conflicts, or network misconfigurations.
- **Decision**: Abstract database operations behind a unified PDO wrapper (`src/app/Core/Database.php`) supporting both MySQL 8.0 and SQLite3. The SQLite file at `DB_SQLITE_PATH` is a **write-through replica** of the MySQL primary: every committed write is mirrored best-effort by `SafePDO`/`SafePDOStatement`, and first initialization bootstraps schema (master DDL + dual-driver migrations + seeds) followed by a one-time primary snapshot sync. In the event of primary database connection failure or air-gapped single-node testing, the runtime seamlessly fails over to the already-populated SQLite file.
- **Contract Reference**: [Database Contract](contracts/database.contract.md)
- **Consequences**:
  - Positive: Zero-downtime evaluation guarantees. The panel cannot break the demonstration by stopping the MySQL service.
  - Negative: SQL migrations and queries must remain ANSI-SQL compliant, avoiding engine-specific dialetic locks.

### ADR-003: Visual Diagnostic Kernel & Sabotage Interception
- **Status**: Accepted
- **Context**: The defense panel tests candidate mastery by deliberately deleting blocks of code or introducing syntax anomalies. Default PHP execution outputs unformatted fatal error traces or blank 500 white-screens.
- **Decision**: Implement a centralized `ErrorHandler` that hooks `set_error_handler`, `set_exception_handler`, and `register_shutdown_function`. The handler captures any `Throwable`, inspects output buffers, and renders an immediate diagnostic screen pinpointing the file, line number, stack frame, and potential remediation suggestions.
- **Consequences**:
  - Positive: Instant transparency during live sabotage. Reassures examiners that the team understands precise runtime execution state.
  - Negative: Error handlers must remain self-contained and avoid throwing subsequent unhandled exceptions within the handler itself.

### ADR-004: Clean-Room Semantic CSS3 Design System
- **Status**: Accepted
- **Context**: External CSS frameworks (Tailwind, Bootstrap) add thousands of generated classes and external build dependencies that obfuscate styling mechanics.
- **Decision**: Implement a clean-room CSS architecture relying exclusively on CSS Custom Properties (variables), semantic HTML5 tags, flexbox, and grid layouts.
- **Consequences**:
  - Positive: Zero build toolchain overhead for frontend assets, high visual contrast meeting WCAG AA standards, clean source code.
  - Negative: Responsive grid breakpoints and UI components must be manually styled and maintained.

### ADR-005: Containerization & Air-Gapped Pre-Caching
- **Status**: Accepted
- **Context**: Defense venues may have restricted, firewalled, or completely offline local networks.
- **Decision**: Package the entire stack into Docker Compose services (`nginx:1.25-alpine`, `php:8.3-fpm-alpine`, `mysql:8.0`). Provide a pre-caching utility script (`dev/scripts/sh/pre-cache.sh`) that exports container images into compressed tarballs for rapid offline import.
- **Consequences**:
  - Positive: Guarantees exact runtime reproduction across macOS, Linux, and Windows WSL2 without host tool installation.
  - Negative: Requires Docker engine installed on target evaluation hardware.

### ADR-006: Super Admin Global Deployment Governance & Multi-Tenant RBAC
- **Status**: Accepted
- **Context**: The enterprise architecture requires global administrative governance across distributed tenant organizations, while tenant admins must remain strictly partitioned to prevent data leakage.
- **Decision**: Expand `SuperAdmin` authority to global cloud deployment scope. `SuperAdmin` has unrestricted access to list, audit, and provision tenant organizations, audit organization administrators, and inspect all users across tenants. `Admin` (Tenant Admin) remains mathematically constrained by `tenant_id` boundaries.
- **Decision**: Keep restaurant-domain migration records scoped by `org_id` while retaining `tenant_id` on the legacy identity and audit tables; services must bind the supplied tenant identifier consistently and use portable SQL expressions for both supported PDO drivers.
- **Contract Reference**: [RBAC Contract](contracts/rbac.contract.md)
- **Consequences**:
  - Positive: Clear separation of operational concerns between platform-level operators and tenant administrators. Single audit plane for institutional governance.
  - Negative: Super Admin endpoints must strictly enforce bitmask checks to prevent privilege escalation from tenant-level administrators.

### ADR-007: Canonical 13-Route Dispatching, Automated Testing, and XeLaTeX Defense Monograph
- **Status**: Accepted
- **Context**: Comprehensive panel evaluation requires deterministic verification of all functional entrypoints and publication-grade academic defense documentation without framework sprawl.
- **Decision**: Implement a canonical 13-route inventory covering public, superadmin, admin, user, and diagnostic error endpoints in `src/public/index.php`. Support dual web and JSON response negotiation. Author a modular XeLaTeX capstone monograph under `Paper/` compiled via `latexmk -xelatex`, alongside automated route testing in `dev/scripts/py/screenshot_routes.py`.
- **Consequences**:
  - Positive: Complete empirical test coverage, deterministic route verification, and formal academic documentation adhering to university capstone standards.
  - Negative: Requires maintaining LaTeX document structure in lockstep with codebase evolution.

### ADR-008: Accessible Modular Design System (Zero Inline CSS & Lyra Theme)
- **Status**: Accepted
- **Context**: Mixing inline `style="..."` attributes within PHP views causes CSS specificity leakage, impedes system-wide theme toggling, and fails WCAG AA contrast standards.
- **Decision**: Refactor 100% of inline styles into semantic CSS custom properties in a single local stylesheet (`eims.css`), meeting >= 4.5:1 text contrast with visible focus rings. Superseded visually by ADR-014.
- **Consequences**:
  - Positive: Strict WCAG AA compliance, zero visual regressions, instant theme extensibility in under 5 minutes.
  - Negative: Requires strict adherence to semantic CSS utility classes across all new view partials.

### ADR-009: High-Load Transactional Seeding and Dynamic Failover Verification
- **Status**: Accepted
- **Context**: Faculty evaluation demands empirical proof of relational indexing and resilience against container termination during live demonstration.
- **Decision**: Implement chunked multi-row transactional seeder (`seed_stress.py`) capable of generating 100,000+ records with precomputed bcrypt hashes, automated query benchmark runner (`benchmark_queries.py`) asserting < 25ms SLA, and an automated container chaos engineering harness (`test-failover-chaos.sh`).
- **Consequences**:
  - Positive: Empirically verified sub-millisecond query performance on indexed tables; guaranteed survival and write persistence when MySQL container is killed.
  - Negative: High-volume stress seeding requires several gigabytes of ephemeral disk allocation during bulk runs.

### ADR-010: Userspace 2 Restaurant Client ERP Architecture & Concurrency Control
- **Status**: Accepted
- **Context**: Userspace 2 per `docs/SPECIFICATION.md` Section 2.2.B mandates full tenant-scoped restaurant operations: floor plans, 15-minute discretized table allocation, waitlist queue with automated cancellation backfilling, real-time 86-lists, bitwise staff role boundaries, integer-centavo revenue analytics, and review moderation.
- **Decision**:
  - **Dynamic URL Routing**: Implemented clean-room regex parameter capture (`:param`) in native `Router.php` populating `$request->getParam()` and route parameters without external routing packages.
  - **Atomic Table Allocation**: Enforced two-layer concurrency control in `TableAllocator`: deterministic row-level locks and discretized 15-minute slot bucketing with unique constraints on `reservation_slots (org_id, table_id, slot_start_utc)` to mathematically eliminate double-booking. Snapped reservation times to 15-minute floor boundaries.
  - **Waitlist Cancellation Backfill**: Automated algorithmic promotion of the next waiting party matching freed table capacity upon reservation cancellation.
  - **Bitwise Role Scoping**: Enforced strict RBAC boundaries where FrontOfHouse (`ROLE_FRONTOFHOUSE = 8`) cannot manage staff, Kitchen (`ROLE_KITCHEN = 16`) cannot book reservations, and only Kitchen/Admin can toggle 86 item availability.
  - **Financial Integrity**: Maintained integer-only centavos in `deposit_ledger` and `menu_items` to eliminate floating-point rounding errors.
  - **CSP-Compliant Floor Plans**: Semantic grid tokens (`.floor-plan-grid`, `.gc-1`..`.gc-12`, `.gr-1`..`.gr-8`) with zero inline CSS styles.
- **Consequences**:
  - Positive: Zero framework dependencies, robust multi-tenant data isolation, race-condition-free reservations, and full compliance with CSP and academic defense criteria.
  - Negative: 15-minute bucketing requires slot generation per booking and explicit cleanup on cancellation.

### ADR-011: Userspace 3 Customer Portal & Privacy-Preserving Slot Architecture
- **Status**: Accepted
- **Context**: The restaurant ERP platform requires public self-service diner engagement (Userspace 3) covering discovery, real-time availability, table bookings, live menu sync, remote waitlist, diner reviews, and feature-gated deposits and loyalty programs without leaking internal floor plan coordinates or physical table layouts.
- **Decision**: Implement modular Customer Portal controllers (`DiscoveryController`, `SlotAvailabilityController`, `BookingFlowController`, `MenuSyncController`, `WaitlistPortalController`, `ReviewSubmissionController`, `DepositPortalController`, `LoyaltyPortalController`, `ConciergeController`, `CustomerController`) adhering to strict native PHP 8.3 and clean-room principles. Extend `Request` and `Router` with parameterized `:param` dynamic matching. Protect table allocation through atomic transactional locking in `TableAllocator` with UNIQUE constraint on `reservation_slots(org_id, table_id, slot_start_utc)` to prevent race-condition double-booking. Enforce feature flag gates via `FeatureFlagService::isEnabled` for deposits and loyalty. Filter reviews through anti-spam heuristic link detection.
- **Consequences**:
  - Positive: Complete isolation between internal restaurant operations and public diner userspace; privacy preservation of floor plan geometry; strict concurrency safety against double-booking; zero external dependencies.
  - Negative: Requires maintaining dual web and JSON response contracts across all public entrypoints.

### ADR-012: Multi-Tenant Visual Identity, Dynamic Theming Engine, and Heritage Contrast Compliance
- **Status**: Accepted
- **Context**: Multi-tenant restaurant operations demand distinct brand identities for disparate tenant restaurants (such as Ember & Rye and Miso Modern) and platform control planes without leaking styles or violating the Zero Inline Styles and Air-Gapped CSP invariants.
- **Decision**: Original per-tenant theme engine decision (historical). Superseded by ADR-014, which replaces the multi-theme files with one clean-room Editorial Daylight stylesheet (`eims.css`) and token set with verified WCAG AA contrast and zero external dependencies.
- **Consequences**:
  - Positive: Historical record retained; superseded by ADR-014's single clean-room Editorial Daylight system with WCAG AA contrast and zero external frontend dependencies.
  - Negative: View templates must strictly consume semantic CSS classes and variables rather than hardcoded colors.

### ADR-013: Komodo Production Compose Stack
- **Status**: Accepted
- **Context**: The public deployment target is a Docker host managed by Komodo (`ckn-omv-main`, server `10.0.0.30`) rather than Cloudflare Pages/Workers. The dev compose file is bind-mount heavy and publishes MySQL on the host, which is unsuitable for a shared production stack.
- **Decision**: Ship a dedicated `docker-compose.prod.yaml` (`name: panlasang-pinoy`) that builds the PHP-FPM `production` image target, keeps MySQL off the host network, publishes only `APP_PORT` (8021) through nginx, persists `db_data` and `app_storage` named volumes, and bootstraps MySQL through `deploy/mysql-initdb/00-panlasang-init.sh` (master schema → migrations → seeds). Komodo stack `ckn-omv-main_08021_panlasang-pinoy` clones `main` and interpolates secrets from its stack environment; it runs with `run_build=true` and `auto_pull=false` because Komodo's `compose pull` cannot pull the locally built `panlasang_app` image. `dev/scripts/sh/komodo-deploy.sh` (`just komodo-deploy`, aliased as `just deploy-komodo`) syncs the stack's `file_paths` to `docker-compose.prod.yaml` through the Komodo API before triggering `DeployStack`.
- **Consequences**:
  - Positive: Deterministic production topology on the Komodo host, no host MySQL port exposure, persistent SQLite replica storage, and a single compose file for `docker compose -f docker-compose.prod.yaml` parity.
  - Negative: Schema changes after first boot require re-running migrations; the init script tolerates duplicate-column errors via `mysql --force` but is not a substitute for a migration ledger.

### ADR-014: Clean-Room Editorial Daylight Design System & Forensic Taint Purge
- **Status**: Accepted (supersedes the visual delivery details of ADR-008 and ADR-012)
- **Context**: The presentation layer carried visual fingerprints, copied assets, and legacy copy from an earlier reference build. The rebuild had to preserve the backend API and schema contract while making the interface structurally and visually independent, air-gapped, accessible, and testable for zero inline styling under strict CSP.
- **Decision**: Replace the presentation layer with one semantic stylesheet (`src/public/assets/css/eims.css`) and one progressive script (`src/public/assets/js/eims.js`) built on the Editorial Daylight palette (canvas `#F8F9FA`, surface `#FFFFFF`, hairline `#E2E5EA`, ink `#0F1419`, slate `#52606D`, signal vermilion `#C93B2B`), geometric sans stack with tabular monospace numerals for operational data, and local SVG artwork only. The public shell uses a compact single-row top bar with global search and a booking-lookup drawer; discovery uses a sticky filter rail with live slot chips; venue detail uses Overview/Menu, Reserve, and Reviews/Waitlist tabs; guest accounts are optional and self-service is email-verified; staff and superadmin consoles use a top workspace bar and venue switcher with no legacy sidebar or chatbot. All copied rasters and tainted identifiers were purged and replaced by a deterministic clean-room seed (`seed_clean.py`).
- **Consequences**:
  - Positive: Zero copied assets, classes, palette tokens, copy, or credentials; WCAG AA contrast, 44px mobile touch targets, keyboard-accessible drawers/tabs, zero horizontal overflow on public, admin, and superadmin routes; strict CSP preserved with no inline styles or event handlers.
  - Negative: View templates and tests must consume the new semantic component classes and cannot rely on legacy selectors.

### ADR-017: Restored Four-Theme Color Switcher
- **Status**: Accepted (supersedes the single-static-palette clause of ADR-014 and the theme removal of ADR-012)
- **Context**: Removing the theme switcher also removed Midnight Salo-Salo (the dark violet/pink `lyra` theme) and the Hiraya and Katipunan palettes that had been part of the product identity.
- **Decision**: Implement the four themes as `[data-theme]` token overrides at the top of `eims.css`: `default` (Editorial Daylight warm heritage), `hiraya` (ivory/parchment/terracotta/gold), `katipunan` (charcoal/ember orange/bamboo green), and `lyra` (Midnight Salo-Salo: twilight violet, blurple, bubblegum pink). Render a shared `.theme-select` in `partials/theme_switcher.php` inside public, auth, and console top bars. `eims.js` applies changes immediately and writes a `theme` cookie; `partials/header.php` validates the cookie and stamps `data-theme` on `<html>` server-side to avoid flash. Add `--on-accent`, `--danger-*`, and `--console-*` tokens so buttons, toasts, and the console bar keep WCAG AA contrast in every theme.
- **Consequences**:
  - Positive: One stylesheet, four server-resolved themes with no external assets, full contrast and 44px tap-target compliance in all four palettes, and persistent per-browser preference.
  - Negative: New components must consume semantic tokens (never hardcoded colors) so every theme keeps working.

### ADR-016: Licensed Photo Media & Shared Popup Pickers
- **Status**: Accepted (supersedes the SVG-only media clause of ADR-014)
- **Context**: The clean-room rebuild removed the Wikimedia Commons photo set and the popup picker modals, leaving generated SVG covers and native date/number/time inputs. Food photography communicates the product better than vector illustrations, and modal pickers keep party/date/time/dietary selection consistent across mobile and desktop without wrestling native controls.
- **Decision**: Restore the 41 local Wikimedia Commons photographs with `ATTRIBUTION.txt` and map venues to them through `eims_restaurant_cover()` in `restaurant_helpers.php`; delete the generated `covers/*.svg` and `banner.svg`. Provide shared CSP-safe modals in `partials/{date_picker_modal,party_picker_modal,time_picker_modal}.php` plus a dietary multi-select on discovery, all driven by vanilla JS in `eims.js` with hidden inputs that keep existing form field names and `<noscript>` native fallbacks.
- **Consequences**:
  - Positive: Licensed, attributed real food photography with unique fallback covers; accessible 44px picker targets; no native browser control inconsistencies; existing booking/filter endpoints unchanged.
  - Negative: Every new booking/filter surface must include the matching modal partial and hidden input hooks; tests drive modal triggers instead of filling hidden fields.

### ADR-015: Booking Integrity, Settings Enforcement, RBAC & Export Safety
- **Status**: Accepted
- **Context**: Adversarial review exposed gaps between stored platform settings/permissions and runtime enforcement: guest edits could bypass capacity checks, cancelled reservations could leave `reservation_tables` links behind, maintenance mode was not blocking public writes, and CSV exports allowed spreadsheet formula injection.
- **Decision**: Enforce table capacity, blocking table status, and active-slot overlap inside `TableAllocator` for both create and reschedule paths, and release `reservation_tables` plus slots atomically on guest or staff cancellation/completion. Enforce `advance_booking_days`, `cancellation_cutoff_hours`, `auto_confirm`, and `maintenance_mode` at request time, with maintenance returning HTTP 503 for public booking writes while staff consoles remain reachable. Keep RBAC boundaries server-side for FOH, Kitchen, Operations Admin, and Super Admin, reject role escalation to Super Admin through staff updates, neutralize CSV cells starting with `=`, `+`, `-`, or `@`, and record administrative mutations in immutable audit logs with superadmin-only CSV export.
- **Consequences**:
  - Positive: Server-side invariants are authoritative regardless of client state; guest and staff flows produce consistent, auditable outcomes; exports are safe to open in spreadsheets.
  - Negative: Reschedules that require a different table capacity must either explicitly select a valid table or use automatic allocation, which may return 409 conflict when no table fits.

### ADR-018: Uniform HTML/CSS/JS Form Controls
- **Status**: Accepted
- **Context**: Native browser select, date, time, number, checkbox, and radio widgets render differently across browsers and operating systems and ignore the four `[data-theme]` palettes. ADR-016 left most admin and filter forms on browser-default controls, creating visual inconsistency and making mobile tap targets unpredictable.
- **Decision**: Enhance every `<select>`, `input[type=date]`, `input[type=time]`, `input[type=number]`, checkbox, and radio through one progressive layer in `eims.js` (`initCustomControls`) and semantic styles in `eims.css`. Selects become a hidden native element plus a `.cselect` trigger and fixed-position `.cselect-menu` listbox with keyboard navigation. Date and time inputs use a trigger plus shared `#cdate-modal` and `#ctime-modal` dialogs (calendar grid, Clear, Done, 24 hour buttons, quarter-hour buttons). Number inputs become `.cnumber` steppers with `−`/`+` buttons respecting `min`, `max`, `step`, and decimals. Checkboxes and radios use `appearance:none` custom marks while keeping the real input as the accessible control. Required flags move to the wrapper (`data-cf-required`) and a capture-phase submit listener blocks empty required fields with a toast and focus. Dynamically inserted controls are picked up through a `MutationObserver`; hidden inputs retain original field names and `<noscript>` fallbacks remain where picker partials are used; async form success messages are shown as toasts or inline notices after the server confirms.
- **Consequences**:
  - Positive: One visual and interaction language across public, auth, staff, and superadmin surfaces in all four themes; 44px mobile touch targets; consistent keyboard and focus behavior; CSP-safe positioning via CSSOM; existing form endpoints and `<noscript>` fallbacks unchanged.
  - Negative: Tests and scripts must drive the enhanced triggers (dropdown options, modal day/hour/minute buttons, stepper buttons) rather than native widget interactions; new custom widgets must reuse the shared layer instead of adding ad hoc handlers.

## 3. Failure Mode Analysis & Defenses

| Failure Scenario | Root Cause | System Defense |
|---|---|---|
| Panel terminates MySQL container | Port conflict or manual sabotage | `Database.php` catches PDO exception and switches connection to local SQLite fallback database |
| Panel deletes semicolon or statement in Controller | Syntax error / `ParseError` | `register_shutdown_function` catches fatal error via `error_get_last()` and renders visual diagnostic terminal |
| Unauthorized role accesses administrative endpoint | Tampered request parameters | `RoleMiddleware.php` validates bitmask permissions against session state, aborting with 403 Forbidden |
| Loss of internet access during venue deployment | Offline venue network | Docker images pre-cached via `dev/scripts/sh/pre-cache.sh` loadable locally without registry access |
