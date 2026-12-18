# Active System Tasks & Contract Ledger (WHAT IS)

- **Root Navigation**: [Project Overview](../../../README.md)
- **Architecture Context**: [Architecture Decision Records](../specifications/architecture.md)
- **Change History**: [Changelog](../../CHANGELOG.md)
- **Operational Guide**: [Getting Started Runbook](../../GETTING-STARTED.md)
- **Testing Runbook**: [Testing Runbook](../testing-runbook.md)
- **Tooling Guide**: [Developer Tooling](../tooling.md)

---

## 1. Master Task Ledger

| Task ID | Domain / Phase | Status | Subsystem Contract | Target Implementation | Test Suite |
|---|---|---|---|---|---|
| `TASK-001` | Phase 1: Repo Scaffolding | COMPLETED | `Scaffolding Contract` (local contract: `condom/layer-2/001/001/task-001-scaffolding.contract.md`, gitignored) | `README.md`, `AGENTS.md`, `.gitignore` | `just check-links` / File verification |
| `TASK-002` | Phase 1: Docker Foundation | COMPLETED | `Docker Contract` (local contract: `condom/layer-2/001/001/task-002-docker.contract.md`, gitignored) | `docker-compose.yaml`, `docker/php/Dockerfile` | `just test` / `docker compose config` |
| `TASK-003` | Phase 2: Error Kernel & YAML | COMPLETED | `Phase 2 Execution Contract` (local contract: `condom/layer-2/001/001/task-003-phase2-execution.contract.md`, gitignored) | `src/app/Core/ErrorHandler.php`, `header.php` | `dev/scripts/sh/test-panel-sabotage.sh` |
| `TASK-004` | Phase 2: Dual DB Engine | COMPLETED | [Database Contract](../specifications/contracts/database.contract.md) | `src/app/Core/Database.php`, `migrate.py` | `just migrate` / `just seed` |
| `TASK-005` | Phase 3: Bitmask RBAC & 13 Routes | COMPLETED | `Routes Testing Contract` (local contract: `condom/layer-2/001/003/task-003-routes-testing-playwright.contract.md`, gitignored) | `src/public/index.php`, Controllers, Views | `just screenshot` (13/13 routes pass) |
| `TASK-006` | Phase 4: XeLaTeX Paper & Asset Pipeline | COMPLETED | `LaTeX Paper Contract` (local contract: `condom/layer-2/001/003/task-004-compact-latex-paper.contract.md`, gitignored) | `paper/`, `optimize-assets.sh`, `tooling.md` | `just paper` / `just optimize-assets` |
| `TASK-007` | Phase 4: Path Reconciliation & Governance | COMPLETED | `Path Reconciliation Contract` (local contract: `condom/layer-2/001/004/task-001-path-reconciliation.contract.md`, gitignored) | `docs/dev/ai/audit/rules-reconciliation.md`, `agent-handoff.md` | `just check-links` |
| `TASK-008` | Phase 4: Container Failover & Chaos Harness | COMPLETED | `Failover Chaos Contract` (local contract: `condom/layer-2/001/004/task-002-failover-chaos-harness.contract.md`, gitignored) | `src/app/Core/Database.php`, `test-failover-chaos.sh` | `just test-chaos` |
| `TASK-009` | Phase 4: High-Load Seeder & Benchmarking | COMPLETED | `Seed Stress Contract` (local contract: `condom/layer-2/001/004/task-003-seed-stress-engine.contract.md`, gitignored) | `seed_stress.py`, `benchmark_queries.py`, `database-performance.md` | `just seed-stress` / `just benchmark-db` |
| `TASK-010` | Phase 4: Accessible Theming & Zero Inline CSS | COMPLETED | `docs/DESIGN.md` (superseded by ADR-014) | `eims.css`, Views | `just test` (Zero inline styles) |
| `TASK-011` | Phase 4: Bifurcated Onboarding Manual | COMPLETED | `Getting Started Docs Contract` (local contract: `condom/layer-2/001/004/task-005-getting-started-docs.contract.md`, gitignored) | `docs/getting-started/linux/`, `docs/getting-started/windows/` | `just check-links` |
| `TASK-012` | Phase 4: Multi-Viewport & WCAG A11y Suite | COMPLETED | `Screenshot A11y Contract` (local contract: `condom/layer-2/001/004/task-006-screenshot-a11y-suite.contract.md`, gitignored) | `screenshot_routes.py`, `accessibility-report.md`, specimens | `just screenshot` (39 specimens) |
| `TASK-013` | Phase 5: Extended Domain Entities & Syllabus Release | PLANNED | `docs/dev/specifications/contracts/domain.contract.md` | Additional schema migrations and domain entities | Domain integration test suite |
| `TASK-014` | Phase 5: Core Service Portability | COMPLETED | `docs/SPECIFICATION.md` | Feature flags, reservations, audit, deposit, and stock services | PHP 8.3 lint / fresh SQLite migration suite |
| `TASK-015` | Phase 5: Tenant Restaurant ERP Operations | COMPLETED | `src/app/Controllers/AdminController.php` | Dining zones, tables, reservation intake, and admin views | PHP 8.3 lint / canonical route suite |
| `TASK-016` | Phase 5: Customer Restaurant Portal | COMPLETED | `src/app/Controllers/CustomerController.php` | Active restaurant listing, menu detail, and CSRF-protected booking | PHP 8.3 lint / canonical route suite |
| `TASK-017` | Phase 6: Restaurant Client ERP Suite (Worker A) | COMPLETED | `docs/SPECIFICATION.md` Section 2.2.B & 4 | Full suite: DiningZones, DiningTables, Reservation, Waitlist, MenuItem, StaffRBAC, Analytics, ReviewModeration, Restaurant | `just test-integration` (29/29 pass) |
| `TASK-018` | Phase 6: Customer Portal Subsystem (Userspace 3) | COMPLETED | `docs/SPECIFICATION.md` Section 2.2.C & 4 | Discovery, SlotAvailability, BookingFlow, MenuSync, WaitlistPortal, ReviewSubmission, DepositPortal, LoyaltyPortal, Concierge | `tests/runner.php` (Pass tests 30-38) |
| `TASK-019` | Phase 7: Reservation Checkout Flow & Dual-Ledger Settlement | COMPLETED | `docs/SPECIFICATION.md` Section 4 | Atomic slot release (`TableAllocator::completeReservation`), `DepositLedgerService::applyDeposit`, `LoyaltyLedgerService::earnPoints` | `tests/runner.php` (41/41 pass), `test-hardening.php` (82/82 pass) |
| `TASK-020` | Phase 8: Green Team Round 1 Adversarial Remediation | COMPLETED | `docs/ADVERSARIAL-TESTING.md` (round report culled in docs cleanup; findings live in git history) | Schema parity (22 tables), topological SQL ordering, cross-driver SQLite seeds, ledger overdraw protection, UTC timezone sync, sort table prefixes, XAMPP package | `dev/tests/runner.php` (41/41 pass), `test-hardening.php` (82/82 pass), `latexmk` (exit 0) |
| `TASK-021` | Phase 9: Common Diagnostics & Auto-Escalation Engine | COMPLETED | `docs/dev/tooling.md` | `ensure-docker.sh`, `doctor.sh`, `check-latex.sh`, `justfile`, `migrate.py` | `bash dev/scripts/sh/doctor.sh`, `just test`, `just --list` |
| `TASK-022` | Phase 10: Multi-Tenant Branding & Theming Engine | SUPERSEDED | `docs/dev/theming-guide.md` (ADR-014) | `eims.css`, `layouts/header.php` | `just lint`, `just test` |
| `TASK-023` | L3 Final Quality Wave: Human UX, SMTP/SEO, Docs & Paper | COMPLETED | `docs/CHANGELOG.md` `[Unreleased]`, `docs/PRD.md` §10, `docs/DESIGN.md` §19, `docs/USER-GUIDE.md` | Parallel branches: UI/UX overhaul (2-col booking, WCAG AA audit, PHT times, `is_listed`), Gmail SMTP `MailerService` + verification, SEO pillar (slugs, canonical, JSON-LD, sitemap/robots); MySQL→SQLite write-through replica (`Database::replicateWrite`, `SafePDO` hooks, `getReplicaStats()`), 420 themed full-page specimens, paper specimen-gallery appendix; this branch owns changelog/docs/paper | Playwright geometry/contrast audit, `latexmk -xelatex`, `check-links`, `test-static-hygiene.sh`, `test-failover-chaos.sh` |
| `TASK-024` | Marketplace Scale & Concierge AI | COMPLETED | `src/database/migrations/013_tenants_party_size_bounds.sql`, `dev/scripts/py/seed_restaurant_catalog.py`, `src/app/Controllers/ConciergeController.php` | Per-tenant party bounds end-to-end (booking validation, slot clamp, picker range, admin settings), ~110-restaurant seeded catalog (~17k rows) via `just seed-restaurants`, safeguarded OpenAI-compatible `POST /concierge/ask` with deterministic fallback | `php -l`, `node --check`, live availability/party-bound probes, `just seed-restaurants` |
| `TASK-025` | Phase 11: Komodo Production Deployment | COMPLETED | `compose.prod.yaml`, `deploy/mysql-initdb/00-panlasang-init.sh`, `docs/dev/specifications/architecture.md` ADR-013 | Komodo stack `ckn-omv-main_08021_panlasang-pinoy` on `10.0.0.30`, service port `8021`, domain `panlasang-pinoy.lyra-on.top` | `docker compose -f compose.prod.yaml config`, Komodo deploy `31a6227`, HTTP 200 on `/`, `/health` mysql driver, `/restaurants` seeded catalog |
| `TASK-026` | Phase 12: Forensic Taint Purge & Clean-Room UI Rebuild | COMPLETED | `docs/dev/specifications/architecture.md` ADR-014 | `eims.css`, `eims.js`, all public/auth/console views, SVG artwork, docs and tests scrubbed of legacy assets/identifiers | `test-static-hygiene.sh`, `test_anti_slop.py` (31/31), `test_human_ui_ux.py` (65/65) |
| `TASK-027` | Phase 13: Clean-Room Seed Sync & Remote Parity | COMPLETED | `dev/scripts/py/seed_clean.py`, ADR-014 | Deterministic local MySQL, remote MySQL, and SQLite seed with 8 venues, clean menus/tables/reviews/waitlist/accounts | `just seed`, row-count parity queries, DB blacklist scan |
| `TASK-028` | Phase 14: Full E2E & Adversarial Verification | COMPLETED | `docs/dev/specifications/architecture.md` ADR-015 | Booking integrity, atomic release, settings enforcement, RBAC matrix, CSV sanitization, audit trail | `test_e2e_full.py` (108/108), `test_redteam_adversarial.py` (56/56), `dev/tests/runner.php` (41/41), `run_unit.php` (70/70), `test-hardening.php` (83/83), `test_concurrency.php`, smoke/sabotage |

---

## 2. Invariant Tracking & System Health
- **Git Safety Protocol**: Explicit-path staging strictly enforced (`GIT_PAGER=cat`, no `git add .`).
- **Isolation Guarantee**: `docs/dev/ai/condom/` confirmed in `.gitignore` and omitted from commit trees.
- **Documentation Triad**: WHY (`architecture.md`), WHAT IS (`tasks.md` / `contracts/`), and WHEN (`CHANGELOG.md`) updated synchronously.
- **Circuit Breaker**: Armed at 2 consecutive command timeouts.

