# Panlasang Pinoy — Restaurant Discovery & Reservation Platform

Self-hosted multi-venue restaurant discovery and reservation platform with an integrated operations console and platform super-admin workspace. Native PHP 8.3, vanilla CSS/JS, zero external runtime dependencies, zero CDNs, strict CSP.

- **Institution**: Cavite State University - Main Campus
- **College**: College of Engineering and Information Technology (CEIT)
- **Department**: Department of Information Technology (DIT)
- **Course**: DCIT 24 — Information Management
- **Academic Term**: 1st Semester, Academic Year 2026-2027
- **Submission Date**: December 18, 2026
- **Author**: Lyra Phasma

---

## 0. Start Here

| I am a… | Start here |
| :--- | :--- |
| **Evaluator / panel examiner** | [User Guide](docs/USER-GUIDE.md) → [Demo Runbook](docs/DEMO-RUNBOOK.md) → [Presentation Script](docs/PRESENTATION-SCRIPT.md) |
| **Developer touching the code** | [Code Map](docs/CODE-MAP.md) → [Architecture Decisions](docs/dev/specifications/architecture.md) → [AI Briefing](docs/AI-BRIEFING.md) |
| **Reviewing the UI** | [Design System](docs/DESIGN.md) → [PRD](docs/PRD.md) → `paper/main.pdf` |
| **Release / ops engineer** | [Getting Started](docs/GETTING-STARTED.md) · `just up` · `just seed` · `just ship` |

---

## 1. Documentation Map

- [PRD — Product Requirements](docs/PRD.md)
- [DESIGN — Design System](docs/DESIGN.md)
- [SPECIFICATION — Unified Spec](docs/SPECIFICATION.md)
- [Code Map](docs/CODE-MAP.md)
- [Modification Guides](docs/MODIFICATION-GUIDES.md)
- [AI Briefing](docs/AI-BRIEFING.md) · [AI Tooling](docs/AI-TOOLING.md)
- [User Guide](docs/USER-GUIDE.md) · [Demo Runbook](docs/DEMO-RUNBOOK.md) · [Presentation Script](docs/PRESENTATION-SCRIPT.md)
- [Adversarial Testing](docs/ADVERSARIAL-TESTING.md)
- [Architecture Decision Records](docs/dev/specifications/architecture.md)
- [Task Ledger](docs/dev/ai/tasks.md) · [Agent Handoff](docs/dev/ai/agent-handoff.md)
- [Accessibility Report](docs/dev/audit/accessibility-report.md) · [Theming Guide](docs/dev/theming-guide.md)
- [Project Changelog](docs/CHANGELOG.md) · [Testing Runbook](docs/dev/testing-runbook.md)
- [Getting Started](docs/GETTING-STARTED.md) · [Tooling](docs/dev/tooling.md)
- [Contributing](CONTRIBUTING.md) · [AGENTS.md](AGENTS.md) · [Clean-Room Notice](docs/NOTICE.md) · [License](docs/LICENSE.md)
- [E2E Context](dev/e2e/CONTEXT.md)

---

## 2. Repository Layout

```
src/
  public/
    index.php           Front controller: routing, middleware, CSP headers
    assets/
      css/eims.css      Single stylesheet (design tokens + components)
      js/eims.js        Single deferred interaction script (pessimistic mutations)
      images/           Original SVG artwork (logo, banner, 8 venue covers)
  app/
    Controllers/        Public discovery/booking/waitlist, admin console, super-admin
    Core/               Database (MySQL + SQLite fallback), Router, Request, Response,
                        Session, ErrorHandler, SafePDO, LoginThrottle, Validator, Audit, Config
    Middleware/         CsrfMiddleware, AuthMiddleware, RoleMiddleware (bitmask RBAC)
    Services/           TableAllocator, PlatformSettingsService, PlatformLockdown,
                        StockLedgerService, DepositLedgerService, LoyaltyLedgerService,
                        MailerService, NotificationService, FeatureFlagService, VenueAccess
    Views/              PHP templates (layouts, partials, public, admin, superadmin, auth, errors)
  database/
    migrations/         ANSI-SQL migrations (001…014)
    master_schema.sql   Full schema reference
dev/
  scripts/py/           seed_clean.py (deterministic clean-room seeder), migrate.py, screenshot_routes.py
  scripts/sh/           test-static-hygiene.sh, test-smoke.sh, package-xampp.sh, failover scripts
  tests/                Unit + integration runners (runner.php, tests/unit/run_unit.php)
  e2e/pw/               Playwright E2E suites
docs/                   Product, design, audit, architecture, changelog, specimens
paper/                  XeLaTeX monograph sources
```

---

## 3. Quick Start

```bash
# 1. Start local stack (db, app, web) — app at http://localhost:8080
docker compose up -d

# 2. Apply migrations and clean-room seed (local MySQL + SQLite fallback + remote when reachable)
python3 dev/scripts/py/seed_clean.py --local --sqlite

# 3. Run verification gates
just test
```

### Seeded Accounts

All seeded accounts use password **`DemoPass!2026`**. Sign in at `/login`.

| Role | Email | Venue / Scope |
|---|---|---|
| Super Admin | `superadmin@panlasangpinoy.ph` | Platform-wide |
| Admin | `admin@panlasangpinoy.ph` | Ember & Rye |
| Ops Admin | `ops@panlasangpinoy.ph` | Miso Modern |
| Front of House | `foh@panlasangpinoy.ph` | Ember & Rye |
| Kitchen | `kitchen@panlasangpinoy.ph` | Ember & Rye |
| Diner | `diner1@example.com` | Customer portal |
| Diner | `diner2@example.com` | Customer portal |
| Diner | `diner3@example.com` | Customer portal |

Guests need no account to discover venues, book a table, look up/reschedule/cancel a booking, join a waitlist, or submit a review.

### Seeded Venues

| Venue | Slug | Cuisine | Location |
|---|---|---|---|
| Ember & Rye | `ember-rye` | Modern Steakhouse | BGC, Taguig |
| Miso Modern | `miso-modern` | Japanese Izakaya | Legazpi Village, Makati |
| Casa Verde Kitchen | `casa-verde` | Mediterranean | Katipunan, Quezon City |
| Tide & Tamarind | `tide-tamarind` | Coastal Seafood | IT Park, Cebu City |
| Ocho Coffee Lab | `ocho-coffee-lab` | Specialty Cafe | Jaro, Iloilo City |
| Saffron Courtyard | `saffron-courtyard` | Indian | Poblacion, Makati |
| Nori & Ash | `nori-ash` | Charcoal Grill | Rockwell, Makati |
| Banawe Noodle Bar | `banawe-noodle-bar` | Cantonese | Binondo, Manila |

---

## 4. Verification Gates

| Gate | Command |
|---|---|
| Static hygiene (CSP, zero inline styles/event handlers, PII, no external CDNs) | `just test-static` |
| PHP syntax + unit tests | `just test-unit` |
| Integration tests (overlap, capacity, settings, RBAC, CSV, audit) | `just test-integration` |
| Hardening / adversarial checks | `just test-hardening` |
| Smoke route sweep | `just test-smoke` |
| Playwright E2E (guest, FOH, admin, super admin, responsive) | `/tmp/eims-pw-venv/bin/python dev/e2e/pw/test_e2e_full.py` |
| Screenshots / specimens | `just screenshot` |

---

## 5. Deployment

- `just ship` runs `agent-push` (GitHub `main`) → `just ffs-sync` (FreeFileSync remote, detached) → `just komodo-deploy` (triggers production rebuild).
- `.env` holds secrets and is never committed. See `.env.example`.
