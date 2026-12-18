# Changelog

All notable changes to this project are documented here. Format follows Keep a Changelog v1.1.0 and Semantic Versioning v2.0.0.

## [Unreleased]

### Added
- Custom HTML/CSS/JS form controls across all public, auth, staff, and superadmin views: select listbox dropdowns, shared date and time picker modals, number steppers, and custom checkboxes and radios, with required-field validation, keyboard support, and dynamic control enhancement.
- Session-flash toast messages after reload/redirect for successful async actions, plus explicit success messages for review moderation, waitlist join/leave, and waitlist removal.
- Rubric coverage matrix and 10-15 minute video cut in `docs/PRESENTATION-SCRIPT.md`, plus scenes demonstrating invalid login handling, explicit sign out and protected-route redirect, Analytics search/sort controls, disposable-user creation and Super Admin deletion, live MySQL schema/relationship/record walkthrough with SQL SELECT/INSERT/UPDATE/DELETE, and a System Testing summary; Scene 27 now covers challenges and accomplishments.
- `docs/DEMO-RUNBOOK.md` entries for invalid login, sign out, Analytics sorting, disposable-user deletion, and the MySQL/phpMyAdmin database demonstration.
- Canonical MySQL 8.0 deliverable export at `src/database/dcit24_resto_erp.sql` (25 tables, 28 foreign keys, 422 INSERT statements) verified by clean import, plus XAMPP/WAMP/LAMP setup and test credentials in `README.md`.
- Explicit System Requirements section in `paper/sections/09b-deployment-operations.tex`, missing ERD entities (`admin_venues`, `platform_settings`, `notification_logs`), and refreshed `docs/dev/ai/audit/compliance-rubric-audit.md` plus `compliance-summary.json`.
- Live deployment URL `https://panlasang-pinoy.lyra-on.top` promoted as the front-page headline across GitHub repository description and homepage, README, primary documentation headers, compliance audit, and the LaTeX paper title page plus key chapters.
- Expanded `docs/USER-GUIDE.md` into a complete login and navigation manual: exact sign-in/sign-out steps with role redirects and error messages, public header and console workspace link maps for every role, a 26-route desktop screenshot index, and nine click-by-click user journeys (guest booking, lookup/reschedule/cancel, waitlist, review moderation, FOH, Kitchen, Admin, Super Admin, cross-role verification) naming each control, destination URL, and expected screen message; linked from `README.md`, `docs/DEMO-RUNBOOK.md`, and `docs/PRESENTATION-SCRIPT.md`.
- Added `paper/sections/07b-user-journeys.tex` (Chapter "User Journeys and Navigation Guide") with sign-in/sign-out steps and account landing table, role-specific header and workspace navigation maps, and nine step-by-step view-to-view user journeys; paired every journey with desktop specimen screenshots (login, waitlist join, admin dashboard, reservations, waitlist console, menu, 86 board, review moderation, superadmin venues, accounts, and audit log) copied into `paper/figures/`, and cross-referenced existing public, directory, storefront, diner, floor board, analytics, and superadmin figures to their journeys.

### Fixed
- Responsive layout alignment across public and console pages: console header now places brand and actions on the top row with the full workspace nav on a second scroll-safe row (three compact rows on mobile) so links no longer overlap or wrap into the brand; theme selector shows full names on desktop and stays compact on mobile; inline action rows, selects, steppers, and password fields align without truncation; static table actions stay horizontal and tables scroll safely on narrow screens without document overflow; review cards, stat tiles, floor-board zone cards, hero quick-book fields, and section spacing are equalized; venue reserve tabs honor `?tab=` query state and `.sr-only` labels no longer escape scroll containers; regenerated all 78 PNG specimens and 26 desktop HTML snapshots.
- Restored popup picker modals for party size, date (calendar), time (hour plus 15-minute window), and discovery dietary preferences across home, venue booking, and discovery; hidden inputs keep the existing field names and `<noscript>` plain HTML fallbacks remain.
- Restored the 41 local Wikimedia Commons food photographs with `ATTRIBUTION.txt`; venue cards and detail heroes again use attributed photography via `eims_restaurant_cover()` instead of generated SVG covers.
- Corrected the seeder command in `README.md`, `docs/DEMO-RUNBOOK.md`, and `docs/PRESENTATION-SCRIPT.md` to `python3 dev/scripts/py/seed_clean.py --local --sqlite`.

### Changed
- Renamed the production compose file from `compose.prod.yaml` to `docker-compose.prod.yaml`; `komodo-deploy.sh` now validates the file and syncs the Komodo stack `file_paths` through the API before triggering `DeployStack`, with `just deploy-komodo` added as an alias of `just komodo-deploy`.
- Replaced the home hero banner with a four-photo gallery and extended `.quick-book` to five fields including time.
- Restored the four-theme switcher on public, auth, and console headers: Panlasang Pinoy (Warm Heritage), Manila Bistro / Hiraya (Light), Katipunan Grill (Rustic Smokehouse), and Midnight Salo-Salo / Lyra (Dark), persisted via cookie and resolved server-side with zero theme flash.
- Updated `test_e2e_full.py` booking steps to drive the picker modals.
- Rewrote `docs/PRESENTATION-SCRIPT.md` in singular first person and aligned every scene with the exact labels, custom controls, and server messages in the running UI.
- `package-xampp.sh` now requires the canonical SQL export with schema and INSERT rows, removes stale staging before packaging, and documents the XAMPP import and credentials.
- Paper documentation updated from stale 23-table and 6-account claims to the current 25-table schema and 8 evaluation accounts, rubric percentages aligned with the DCIT 24 PDF, and the full ERD figure regenerated.
- Fixed LaTeX compile errors in the data dictionary seed path and removed the deleted `banner.svg` appendix entry; rebuilt `paper/main.pdf`.
- Recorded solo author status (Lyra Phasma) and the absence of a recorded demonstration video in the compliance audit, replacing the live deployment URL as the primary evaluation path.

### Removed
- Generated `banner.svg` and `covers/*.svg` venue illustrations.

## [3.0.0] - 2026-12-18

### Changed
- **Clean-room UI rebuild**: replaced the entire presentation layer with the Editorial Daylight & Obsidian Hospitality OS design system (`src/public/assets/css/eims.css`, `src/public/assets/js/eims.js`). New palette (canvas `#F8F9FA`, ink `#0F1419`, signal vermilion `#C93B2B`, semantic status tones), geometric sans + tabular mono typography, single-row public top bar with live search and booking lookup, split-view discovery workbench with sticky filter rail and live slot chips, tabbed venue detail with categorized menu grid, zone-grouped floor board, reservations queue, and purpose-built views for every console route.
- **Clean-room seed dataset**: replaced all legacy tenants, menu items, reviews, waitlist entries, tables, and accounts with eight original venues (Ember & Rye, Miso Modern, Casa Verde Kitchen, Tide & Tamarind, Ocho Coffee Lab, Saffron Courtyard, Nori & Ash, Banawe Noodle Bar) and clean staff/diner accounts seeded by `dev/scripts/py/seed_clean.py` across local MySQL, remote MySQL, and SQLite fallback.
- **Media**: removed all copied raster photography; all artwork is original SVG (`logo.svg`, `banner.svg`, eight venue covers).
- **Role-aware console navigation**: staff workspace links are rendered only for roles permitted to open them; Operations Admin / FOH / Kitchen share the console shell; dashboard accessible to all staff roles.

### Fixed
- Booking integrity: server-side capacity, table-status, and overlap validation; cancelling/completing (guest or admin) atomically releases `reservation_tables` links; guest reschedule re-validates capacity/conflict.
- Platform settings now enforced at runtime (`advance_booking_days`, `cancellation_cutoff_hours`, `auto_confirm`, `maintenance_mode`).
- `ReservationController::export` audit call no longer passes null entity id (fixes HTTP 500 on CSV export).
- `AdminController::roleError` accepts an unchanged current role (FOH/Kitchen) when editing a user.
- CSV exports neutralize spreadsheet formula prefixes.
- Console views hide admin-only actions from FOH to avoid dead 403 links.

### Security
- Enforced table capacity, table status, and active-slot overlap checks on booking create and guest reschedule; cancellation and completion atomically release `reservation_tables` and slot buckets.
- Enforced `advance_booking_days`, `cancellation_cutoff_hours`, `auto_confirm`, and `maintenance_mode` (public booking writes return 503 while staff consoles stay accessible).
- Added server-side RBAC checks for FOH/Kitchen/Admin/Super Admin flows, blocked staff-role escalation to Super Admin, neutralized CSV formula prefixes in exports, and wired superadmin-only audit log CSV export with complete audit entries.
- Escaped stored review markup in moderation views and kept strict CSP with zero inline styles or event handlers across all rebuilt views.

### Tests
- Added clean-room Playwright E2E suite (`dev/e2e/pw/test_e2e_full.py`, 108 checks), red-team adversarial suite (`dev/e2e/pw/test_redteam_adversarial.py`, 56 checks), anti-slop gate (`test_anti_slop.py`, 31 checks), and human UI/UX audit (`test_human_ui_ux.py`, 65 checks) covering 1440/768/390 viewports, contrast, labels, tap targets, and overflow.

### Documentation
- Rewrote `docs/PRD.md`, `docs/DESIGN.md`, `docs/USER-GUIDE.md`, `docs/DEMO-RUNBOOK.md`, `docs/PRESENTATION-SCRIPT.md`, `docs/dev/theming-guide.md`, and refreshed paper sources for the clean-room architecture and seed.
