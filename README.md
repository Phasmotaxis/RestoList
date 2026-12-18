# Panlasang Pinoy — Filipino Restaurant Reservation Marketplace & Multi-Tenant ERP (EIMS Engine)

**Panlasang Pinoy** (*The taste of Filipino hospitality.*) — a curated Filipino-restaurant discovery and reservation marketplace paired with a multi-tenant restaurant enterprise resource planning platform, engineered for rigorous academic evaluation and live oral panel defense. Demonstrates computer science algorithmic foundations (bitwise RBAC, unified exception kernels, clean-room design) alongside resilient IT infrastructure (multi-container orchestration, failover persistence, air-gapped pre-caching). The B2B admin console is branded **panlasangpinoy.**

**Domain**: Filipino restaurant discovery + reservation marketplace and restaurant enterprise resource planning: floor-plan table operations, waitlist management, menu 86-lists, multi-location inventory management, staff scheduling, supplier/procurement management, and audit-trail financial reconciliation.

**Institutional Hierarchy & Academic Metadata**:
- **University**: Cavite State University - Main Campus
- **College**: College of Engineering and Information Technology (CEIT)
- **Department**: Department of Information Technology (DIT)
- **Course**: DCIT 24 - Information Management
- **Academic Term**: 1st Semester, Academic Year 2026-2027
- **Submission Date**: December 18, 2026
- **Author**: Lyra Phasma

---

## 0. How to Navigate This Repository (True North)

This README is the single entry point for the entire repository. Every other Markdown document is reachable from the [Documentation Map](#1-documentation-map) below, and every document links back here. If you are an AI agent, human collaborator, or evaluator, start with the row that matches your goal:

| I am a… | Start here |
| :--- | :--- |
| **Evaluator / panel examiner** | [User Guide](docs/USER-GUIDE.md) (accounts + route access) → [Demo Runbook](docs/DEMO-RUNBOOK.md) → [Presentation Script](docs/PRESENTATION-SCRIPT.md) |
| **Developer touching the code** | [Code Map](docs/CODE-MAP.md) (file inventory) → [Modification Guides](docs/MODIFICATION-GUIDES.md) (task recipes) → [AI Briefing](docs/AI-BRIEFING.md) |
| **AI coding agent** | [AI Briefing](docs/AI-BRIEFING.md) → [AI Tooling](docs/AI-TOOLING.md) → [AGENTS.md](AGENTS.md) (invariants) |
| **New team member** | [Getting Started](docs/GETTING-STARTED.md) → [TEAM-ONBOARDING via getting-started guides](docs/getting-started/README.md) |
| **Researcher / writer** | [PRD](docs/PRD.md) · [SPECIFICATION](docs/SPECIFICATION.md) · [DESIGN](docs/DESIGN.md) · `paper/main.pdf` |
| **Release engineer** | [Getting Started §Deployment](docs/GETTING-STARTED.md) · [DEMO-RUNBOOK §Packaging](docs/DEMO-RUNBOOK.md) · `just package` |

---

## 1. Documentation Map

Every tracked Markdown file in the repository, grouped by purpose. Each entry links to the document; each document links back to this README.

### Product & Requirements
- [PRD — Product Requirements](docs/PRD.md) — vision, three user spaces (B2C storefront, B2B ERP, SuperAdmin), FR/NFR tables, featured-restaurant showcase contract
- [SPECIFICATION — Unified Spec (locked)](docs/SPECIFICATION.md) — canonical Waves 0–3 contract
- [DESIGN — Design System & Architecture](docs/DESIGN.md) — storefront/ERP color tokens, typography, component catalog, CSP rules, as-built system design

### Orientation & Navigation
- [Code Map](docs/CODE-MAP.md) — annotated inventory of every file, directory, and the request lifecycle. **Start here if you're lost.**
- [Modification Guides](docs/MODIFICATION-GUIDES.md) — "I want to change X → edit Y" task recipes for front-of-house, routing, database, services, themes, and tests
- [AI Briefing](docs/AI-BRIEFING.md) — single doc + copy-paste prompt that teaches any AI agent the whole project
- [AI Tooling Guide](docs/AI-TOOLING.md) — sign-up, install, and orchestration instructions for AI coding agents
- [User Guide](docs/USER-GUIDE.md) — seeded accounts, 35-route access matrix, per-role user journeys
- [Presentation Script](docs/PRESENTATION-SCRIPT.md) — evaluator defense walkthrough
- [Demo Runbook](docs/DEMO-RUNBOOK.md) — six-phase live demonstration procedure
- [Adversarial Testing](docs/ADVERSARIAL-TESTING.md) — E2E campaign methodology and findings ledger

### Engineering Governance (WHY / WHAT IS / WHEN)
- [Architecture Decision Records](docs/dev/specifications/architecture.md) — ADR-001…012, the *why* layer
- [Subsystem Contracts](docs/dev/specifications/contracts/) — machine-checkable invariants:
  - [Database Contract](docs/dev/specifications/contracts/database.contract.md) — MySQL primary / SQLite replica semantics
  - [RBAC Contract](docs/dev/specifications/contracts/rbac.contract.md) — bitmask authorization model
- [Task Ledger](docs/dev/ai/tasks.md) — subsystem task registry (what is built)
- [Agent Handoff Ledger](docs/dev/ai/agent-handoff.md) — session continuity journal
- [Audit Reports](docs/dev/ai/audit/) — standing audit artifacts (branding/theming, compliance rubric, rules reconciliation, diagnostics, paper restructure, PII scrub)
- [Accessibility Report](docs/dev/audit/accessibility-report.md) · [Database Performance Report](docs/dev/audit/database-performance.md) — empirical audit evidence under `docs/dev/audit/`
- [Project Changelog](docs/CHANGELOG.md) — Keep a Changelog v1.1.0 / SemVer release history

### Operations & Deployment
- [Getting Started](docs/GETTING-STARTED.md) — hub for all setup paths
  - [Linux: prerequisites](docs/getting-started/linux/prerequisites.md) · [installation](docs/getting-started/linux/installation.md) · [verification](docs/getting-started/linux/verification.md)
  - [Windows/WSL2: prerequisites](docs/getting-started/windows/prerequisites.md) · [wsl2-setup](docs/getting-started/windows/wsl2-setup.md) · [installation](docs/getting-started/windows/installation.md) · [troubleshooting](docs/getting-started/windows/troubleshooting.md) · [AI troubleshooting prompts](docs/getting-started/windows/ai-troubleshooting-prompts.md)
- [Testing Runbook](docs/dev/testing-runbook.md) — how to run every test gate
- [Theming Guide](docs/dev/theming-guide.md) — token system and theme authoring
- [Tooling](docs/dev/tooling.md) — diagnostics scripts (`doctor`, `ensure-docker`, `check-latex`)
- [GitHub Cache Purge](docs/GITHUB-CACHE-PURGE.md) — operator runbook for history-rewrite cache invalidation

### Academic Paper
- `paper/main.tex` → `paper/main.pdf` — XeLaTeX monograph (build: `just paper` / `latexmk` in `paper/`)
- `paper/sections/` — chapter sources; `paper/appendix/` — generated index + visual specimen gallery
- `paper/assets/specimens/` — 420 live-captured themed screenshots (35 routes × 3 viewports × 4 themes)

### Legal & Community
- [Contributing Guide](CONTRIBUTING.md) — golden Git workflow and quality gates
- [AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md) — agent invariants and engineering standards
- [Clean-Room Notice](docs/NOTICE.md) · [MIT License](docs/LICENSE.md) · [Root LICENSE](LICENSE) · [MIT License Text](docs/licenses/MIT.md)
- [Image Attribution](src/public/assets/images/ATTRIBUTION.txt) — licenses for all bundled photography
- [E2E Context](dev/e2e/CONTEXT.md) — Playwright campaign notes

---

## 2. Repository Layout (Codebase Orientation)

```
src/                  Application source (the only runtime code)
  public/             Web root served by Nginx/PHP-FPM
    index.php         Front controller: routing, middleware dispatch, CSP headers
    assets/           css/ (app, base, erp-panlasang, diagnostic, themes/*),
                      js/ (app.js, erp-confirm.js, theme-engine.js), images/
  app/
    Controllers/      One class per route group (Home, Auth, Customer, Admin, SuperAdmin, Staff…)
    Core/             Database (dual-driver + SQLite replica), Router, Request/Response,
                      Session, ErrorHandler, SafePDO, LoginThrottle, Validator, Audit, Config, ListQuery
    Middleware/       CsrfMiddleware, AuthMiddleware, RoleMiddleware (bitmask RBAC)
    Services/         TableAllocator, DepositLedgerService, LoyaltyLedgerService,
                      StockLedgerService, MailerService, NotificationService, FeatureFlagService, CustomerAccessService
    Views/            PHP templates: home, layouts/, partials/, auth/, customer/,
                      admin/, superadmin/, dashboards/, errors/
database/             Genesis schema (dcit24_resto_erp.sql), migrations/, seeds/, bootstrap_superadmin.php
dev/                  Development tooling
  scripts/{sh,py,php} All test, seed, benchmark, capture, and packaging scripts (justfile-driven)
  e2e/pw/              Playwright adversarial E2E campaign specs + reports
docs/                 All documentation (map above)
paper/                LaTeX monograph source + assets + generated PDF
docker/               Dockerfiles and compose service definitions
dist/                 Air-gapped XAMPP bundle (generated by `just package`)
storage/              Runtime storage (SQLite fallback DB, logs)
scripts/ai/           Agent scratch space (tmp/ is gitignored)
```

**Request lifecycle**: `src/public/index.php` → `App\Core\Router` → middleware chain (`CsrfMiddleware` → `AuthMiddleware` → `RoleMiddleware`) → `App\Controllers\*` → `App\Services\*` → `App\Core\Database` (MySQL 8.0 primary, SQLite3 hot write-through replica) → `App\Views\*` rendered through `App\Core\Response`. Every fatal path is intercepted by `App\Core\ErrorHandler`.

---

## 3. Evaluation Accounts & Seed Data

Pre-configured evaluation accounts for Cavite State University defense (Password: `Password123!`):

| Role | Email | Tenant / Restaurant | Key Capability |
| :--- | :--- | :--- | :--- |
| **SuperAdmin** | `superadmin@cvsu.edu.ph` | CvSU Main Commissary | Cross-tenant governance, org feature flags, audit logs |
| **Admin** | `manager@hirayabistro.ph` | Hiraya Bistro | Restaurant operations, menu items, table configuration |
| **Staff** | `user@cvsu.edu.ph` | CvSU Main | Self-service shift view, personal data export |
| **FrontOfHouse**| `foh@cvsu.edu.ph` | Hiraya Bistro | 12x8 floor plan grid, status management, table reservations |
| **Kitchen** | `kitchen@cvsu.edu.ph` | Hiraya Bistro | Recipe Bill of Materials (BOM), ingredient stock |
| **Customer** | `customer@cvsu.edu.ph` | Hiraya Bistro / Portal | Online reservation booking, waitlist, deposit ledger |

The full 35-route access matrix and per-role step-by-step journeys are in [docs/USER-GUIDE.md](docs/USER-GUIDE.md).

---

## 4. Technology Stack & Key Subsystems

- **Runtime Engine**: Native PHP 8.3 Alpine (strict types enforced)
- **Web Gateway**: Nginx 1.25 Alpine reverse proxy with FastCGI process management
- **Data Persistence**: MySQL 8.0 Primary with automated runtime failover **and** a hot SQLite3 write-through replica (`DB_REPLICA_ENABLED`)
- **Frontend Architecture**: Clean-room semantic CSS3 custom properties & HTML5 (zero frameworks, strict CSP, zero inline styles)
- **Build & Workflow Automation**: GNU `just` task runner + Docker Compose
- **Theming**: Four token themes — `default` (Panlasang Pinoy forest/gold), `hiraya`, `katipunan`, `lyra` — switchable via `theme-engine.js` with `prefers-color-scheme` support

---

## 5. Quick Runbook

### Pre-flight Diagnostics & Environment Health
```bash
just doctor        # verify local dependencies and port availability
just fix-docker    # repair Docker socket permissions (Linux)
just fix-perms     # fix socket ACLs
```

### Docker / Linux Environment
```bash
cp .env.example .env
just setup         # pre-flight + build + up (auto-escalates if Docker is down)
just build
just up
just test          # full gate: lint, hardening, integration, sabotage, hygiene, links
```

### Docker Auto-Escalation & Common Error Recovery
If Docker is not running or socket permissions are restricted, EIMS automatically attempts auto-escalation and renders actionable recovery advice:
- **Linux**: `sudo systemctl start docker` or `sudo usermod -aG docker $USER`; `just fix-docker` / `just fix-perms` for socket ACLs.
- **macOS**: Auto-launches Docker Desktop, Colima, or OrbStack with a socket-init poll.
- **Windows / WSL2**: Enable "Use the WSL 2 based engine" in Docker Desktop; see [Windows getting-started](docs/getting-started/windows/wsl2-setup.md).
- **Offline Fallback**: When Docker cannot start, `just test` falls back to host PHP with 100% pass rates against local SQLite.

### XAMPP Environment (Windows / Mac / Linux Standalone)
1. **Extract**: `dist/dcit24-resto-erp-xampp.zip` into your XAMPP web root (e.g. `C:\xampp\htdocs\dcit24-resto-erp` or `/opt/lampp/htdocs/dcit24-resto-erp`). Regenerate with `just package` if stale.
2. **Database Import**: In phpMyAdmin, create `eims_db` (utf8mb4_unicode_ci) and import `database/dcit24_resto_erp.sql`.
3. **Launch**: `http://localhost/dcit24-resto-erp/public/`.
4. **Log In**: Any evaluation account above (`Password123!`).

For full setup instructions, offline tar deployment, and panel defense procedures, refer to [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md).

### Live URL
The development stack serves at **http://localhost:8080** (`docker compose` services `eims_web`/`eims_app`/`eims_db`, bind-mounted `src/`).

---

## 6. Development & Contribution

- **Contributing Guidelines**: Review [CONTRIBUTING.md](CONTRIBUTING.md) for code invariants, the golden Git workflow (feature branch, atomic conventional commits, PR — never commit to `main`), and quality gates.
- **Agent Rules**: [AGENTS.md](AGENTS.md) codifies the 10 project philosophies, DPA-2012 pseudonymity policy, and execution guards; [CLAUDE.md](CLAUDE.md) mirrors the mandatory invariants.
- **Verification Before Done**: `php -l` every touched PHP file, then `just test` (or at minimum `just check-links` + `dev/scripts/sh/test-static-hygiene.sh`).
- **Documentation Triad**: Architectural changes must update `docs/dev/specifications/architecture.md` (WHY), `docs/dev/ai/tasks.md` + contracts (WHAT IS), and `docs/CHANGELOG.md` (WHEN) in lockstep.
