# DCIT 24 Finals Rubric Compliance Audit: Panlasang Pinoy (EIMS)

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

> **Repository hub:** [README.md](../../../../README.md) | **Presentation script:** [PRESENTATION-SCRIPT.md](../../../PRESENTATION-SCRIPT.md) | **Demo runbook:** [DEMO-RUNBOOK.md](../../../DEMO-RUNBOOK.md)

- **Evaluation target:** Cavite State University, DCIT 24 (Information Management) final project, 1st Semester AY 2026-2027, submission December 18, 2026.
- **Source rubric:** `DCIT-24-PROJECT.pdf` (deliverables, database requirements, functionality list, video requirements, weighted grading).
- **Audited snapshot:** `main` at `fe95ed7` plus the live deployment promotion described below.
- **Live deployment:** https://panlasang-pinoy.lyra-on.top (verified HTTP 200).
- **Method:** Cartesian zero-trust verification against live files, MySQL 8.0, the running application, built paper PDF, and the packaged zip.

## 1. Weighted Rubric Status

| Criterion | Weight | Status | Evidence |
| :--- | ---: | :--- | :--- |
| Database Design and Implementation | 25% | COMPLIANT | `src/database/dcit24_resto_erp.sql`: 25 tables, 25 primary keys, 28 foreign keys, 422 INSERT statements. Live MySQL import verified 25 tables, 28 FKs, 8 venues, 48 menu items, 8 users, 32 reservations. |
| Functionality and CRUD | 30% | COMPLIANT | Authentication, invalid-login handling, logout, create/read/update/delete flows, search/filter/sort, role dashboards, validation, and error handling verified in controllers, views, and E2E suites. |
| User Interface and Usability | 15% | COMPLIANT | Responsive HTML5/CSS3 interface, role-aware navigation, custom controls, four themes, strict CSP, zero inline styles, accessible forms and feedback. |
| Source Code and Project Documentation | 10% | COMPLIANT | Native PHP 8.3 `declare(strict_types=1)`, vanilla HTML/CSS/JS assets, clean-room zero-dependency code, README install/credential guide, exported SQL, paper PDF, and XAMPP package. |
| Demonstration Video | 10% | NOT RECORDED; LIVE URL PUBLISHED | `docs/PRESENTATION-SCRIPT.md` maps every required video segment to scenes in a 10-15 minute cut. No video file was recorded; the deployed system at https://panlasang-pinoy.lyra-on.top is publicly reachable for direct evaluation. |
| Individual Participation and Technical Understanding | 10% | READY | Solo author (Lyra Phasma), so the every-member requirement is satisfied by the sole member. Attribution and Q&A preparation are in the paper and script. |

## 2. Clause-by-Clause Matrix

### Database Requirements (25%)

| ID | Requirement | Status | Evidence |
| :--- | :--- | :--- | :--- |
| DB-01 | At least 4 interconnected tables | COMPLIANT | 25 tables: `tenants`, `users`, `roles`, `permissions`, `admin_venues`, `platform_settings`, `audit_logs`, `login_attempts`, `org_feature_flags`, `org_invites`, `notification_logs`, `dining_zones`, `dining_tables`, `reservations`, `reservation_tables`, `reservation_slots`, `waitlist_entries`, `menu_items`, `menu_item_recipes`, `reviews`, `deposit_ledger`, `loyalty_ledger`, `ingredients`, `purchase_orders`, `stock_movements`. |
| DB-02 | Primary key on every table | COMPLIANT | `information_schema`: 25 of 25 tables have a primary key; junction tables use composite keys. |
| DB-03 | Foreign keys implementing relationships | COMPLIANT | `information_schema.referential_constraints`: 28 FKs, including `reservations.org_id -> tenants.id` and `reservation_slots.table_id -> dining_tables.id`. |
| DB-04 | Appropriate data types | COMPLIANT | `INT`/`BIGINT` for masks and centavo amounts, `VARCHAR`, `TEXT`, `DAY`/`TIMESTAMP`/`DATETIME`, and `DECIMAL(10,2)` for ingredient stock (`on_hand`, `reorder_level`). |
| DB-05 | Realistic sample records stored in MySQL | COMPLIANT | Canonical export seeds 8 venues, 48 menu items, 8 accounts, 32 reservations, 48 reservation slots, waitlist, reviews, inventory, ledgers, and audit rows. No separate seeder is required after import. |
| DB-06 | Records retrieved from database, not hardcoded | COMPLIANT | Controllers project venue, menu, reservation, review, and dashboard data from SQL queries; views render controller variables. |
| DB-07 | Demonstrate SELECT, INSERT, UPDATE, DELETE | COMPLIANT | `docs/PRESENTATION-SCRIPT.md` Scene 26A runs live SQL `INSERT`, `SELECT`, `UPDATE`, `DELETE`, and final `SELECT COUNT` against `menu_items` using disposable row `item-sql-demo`. |
| DB-08 | Clean standalone exported `.sql` file | COMPLIANT | `src/database/dcit24_resto_erp.sql` imports cleanly into a fresh MySQL 8.0 database (verified: 25 tables, 28 FKs, 422 inserts). Packaged into `dist/dcit24-resto-erp-xampp.zip` under `database/`. |

### Functionality (30%)

| ID | Requirement | Status | Evidence |
| :--- | :--- | :--- | :--- |
| FUNC-01 | User authentication: login, invalid login, logout | COMPLIANT | Bcrypt verification, uniform `Invalid email or password.` HTTP 401 response, login throttling, `session_regenerate_id(true)`, POST logout with flash `You have been signed out.` and protected-route redirect. |
| FUNC-02 | Role-based access and dashboards | COMPLIANT | Bitmask roles SuperAdmin, Admin, User, FrontOfHouse, Kitchen, Customer; role-aware navigation and 403/redirect guards; venue-scoped admin access. |
| FUNC-03 | CRUD operations | COMPLIANT | Create, retrieve, update, and delete flows for users (Admin create -> SuperAdmin delete), menu items, reservations, tables, zones, waitlist, reviews, venues, and inventory. Scene 19A + Scene 25 demonstrate real `DELETE` on a disposable user and audit log. |
| FUNC-04 | Search, filter, and sorting | COMPLIANT | Public directory filters, admin list search/filter/sort, and Analytics `Search`, `Sort items` (Price/Name/Newest), and `Direction` (scene 17A). |
| FUNC-05 | Input validation and error handling | COMPLIANT | Server-side `Validator`, CSRF middleware, HTTP 400/401/403/404/422 responses, error flash messages, and `ErrorHandler` production rendering. System Testing table in the script lists adversarial cases. |
| FUNC-06 | Real-world problem | COMPLIANT | Multi-venue restaurant discovery, reservations, waitlist, floor plan, kitchen 86 board, inventory, reviews, analytics, and platform administration. |

### UI and Navigation (15%)

| ID | Requirement | Status | Evidence |
| :--- | :--- | :--- | :--- |
| UI-01 | Clean, usable interface | COMPLIANT | Shared design system, responsive mobile/tablet/desktop layouts, custom form controls, four themes, status text plus icon/color. |
| UI-02 | Intuitive navigation | COMPLIANT | Role-tailored top navigation, active states, back links, search bars, pagination, and consistent sign-out. |
| UI-03 | Dashboard main interface | COMPLIANT | Separate SuperAdmin, Admin, FOH floor board, Kitchen 86 board, customer, and public discovery interfaces. |
| UI-04 | CSP, offline assets, zero inline styles | COMPLIANT | Strict CSP, local fonts/icons/images, zero inline `style` attributes in views, and Playwright/static hygiene gates. |

### Deliverables and Documentation (10% + 10% + 10%)

| ID | Requirement | Status | Evidence |
| :--- | :--- | :--- | :--- |
| DOC-01 | Source code ZIP contents | COMPLIANT | `just package` builds `dist/dcit24-resto-erp-xampp.zip` with PHP app, HTML/CSS/JS, images/assets, `.htaccess`, `.env`, `README.md`, `README-XAMPP.txt`, and `database/dcit24_resto_erp.sql`. |
| DOC-02 | README install/run instructions and test credentials | COMPLIANT | Root `README.md` headlines the live URL https://panlasang-pinoy.lyra-on.top, has Docker and XAMPP/WAMP/LAMP steps, SQL import path, package command, and all 8 seeded accounts with `DemoPass!2026`. |
| DOC-03 | Project documentation sections | COMPLIANT | `paper/main.pdf` rebuilt with Title Page (live URL headline), Introduction, Objectives, Scope and Limitations, System Requirements, ERD (25 entities), Database Design/Data Dictionary (25 tables), System Features, Testing and Results, Deployment, and Conclusion. |
| VID-01 | 10-15 minute video coverage | NOT RECORDED | Script has a 13-minute sequence covering introduction, overview, auth, CRUD, search/filter/sort, MySQL demo, system testing, and conclusion. Video was not recorded; live URL promoted across repo and paper as compensation. |
| VID-02 | Database demonstration in phpMyAdmin/MySQL client | NOT RECORDED | Scene 26A documents both `docker compose exec db sh -c 'mysql ...'` and XAMPP phpMyAdmin alternatives, with 25 tables, 28 FKs, and live SQL CRUD. |
| ORAL-01 | Individual technical understanding | READY | Solo author Lyra Phasma; Q&A bank and Recovery Card updated for SQL export, XAMPP, real DELETE, sorting, and architecture challenges. |

## 3. Gaps Found and Fixed in This Audit Pass

1. **Missing exported SQL deliverable:** `src/database/dcit24_resto_erp.sql` was absent and `package-xampp.sh` fell back to concatenating migrations with an empty seeds folder. Fixed by generating a clean MySQL 8.0 export from the 25-table schema plus deterministic seed data, updating the packager to require schema and INSERT statements, and rebuilding the zip.
2. **Stale packager and documentation references:** Removed the broken fallback and nonexistent `package-xampp.ps1` references, added XAMPP instructions and test credentials to `README.md`, and corrected venue metadata.
3. **Paper mismatches:** Added an explicit System Requirements section, corrected stale 23-table/22-table and 6-account claims to 25 tables and 8 accounts, added missing ERD entities (`admin_venues`, `platform_settings`, `notification_logs`), regenerated the ERD figure, fixed two LaTeX compile errors, and rebuilt `paper/main.pdf`.
4. **Presentation script and runbook:** Added rubric matrix, 10-15 minute cut, invalid login/logout scenes, Analytics sorting, disposable user create/delete, live database demonstration, system testing table, and conclusion challenges.

## 4. Remaining Submission Actions (Non-Code)

- Live system is public at https://panlasang-pinoy.lyra-on.top for direct evaluation. Author is the sole group member (Lyra Phasma), so no multi-member roster applies.
- No demonstration video was recorded; if a make-up recording is possible, follow `docs/PRESENTATION-SCRIPT.md`.
- Confirm the exported SQL import on the evaluation machine's XAMPP/phpMyAdmin before the demo, and keep `dist/dcit24-resto-erp-xampp.zip` attached to the submission.
