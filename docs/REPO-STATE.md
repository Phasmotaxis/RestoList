# Repository State Report — EIMS / Panlasang Pinoy

> Generated: 2026-12-11 · Branch: `main` · Live stack: `http://localhost:8080` (Docker: `eims_web`/`eims_app`/`eims_db`, bind-mounted `src/`)

## 1. Project Identity

| Field | Value |
|---|---|
| System name | EIMS — Enterprise Information Management System |
| Customer-facing brand | **Panlasang Pinoy** — "The taste of Filipino hospitality." |
| Team / copyright | **Phasmotaxis Team** (paper: Phasmotaxis Team; author pseudonym: Lyra Phasma) |
| Stack | Native PHP 8.3, zero frameworks, vanilla CSS3/JS, MySQL 8.0 primary + SQLite3 fallback |
| Repo | `Phasmotaxis/RestoList` |

## 2. Git State

_Filled at report time — see `git log`._

## 3. Verification Status

| Gate | Result |
|---|---|
| `just test` | _pending final run_ |
| `latexmk -xelatex paper/main.tex` | _pending final compile_ |
| Route specimens (13 routes / 39 files) | regenerated post-rebrand |
| `check-links` | 65 markdown files, 0 broken |

## 4. Data State (development DB)

| Table | Rows | Notes |
|---|---|---|
| tenants | 11 active | 7 featured Filipino restaurants + CvSU tenants + conc-org |
| users | ~15,009 | 9 eval accounts + ~15k stress users (`stress.NNNNNN@*.cvsu.edu.ph`, `Password123!`) |
| audit_logs | ~25,649 | seed + stress volume |
| reservations | seed demos + live test residue | cleaned of e2e-* pollution 2026-12-11 |

Stress seeder: `dev/scripts/py/seed_users_stress.py` (`--users`, `--audit-logs`, `--batch-size`).

## 5. Wave-3 E2E Campaign (in progress)

8 agents fanned out 2026-12-11: GC1 public consistency, GC2 auth/customer, GC3 admin ERP, GC4 superadmin-at-scale, GC5 crosscutting consistency+a11y, RT4 security, RT5 state-machine/abuse, RT6 UI/UX red team. Artifacts: `dev/e2e/pw/w3_*`.

_Findings and dispositions: filled after agent reports land._

## 6. Known Open Items

- Unauthenticated `/deposits/hold` + `/loyalty/earn` — bounded (₱50k/10k caps, org-scoped) but self-mintable by PRD design; needs auth or payment-verification product decision.
- `Request::getBody()` entity-encodes input → double-encoded mojibake in places; JSON path skips it. Root fix = decode-on-read audit.
- Feature-flag-gated ERP sidebar links render but 403 when flags off (by design; could hide links).
- `/superadmin/users` caps at `LIMIT 100` with search/sort but no pagination beyond page 1 ("100 shown" badge); audit-logs paginates at 50/page.
- MINORs from wave 2: `?format=json` content-negotiation inconsistency, `party_size='2abc'` coercion, cuisine chips derive from filtered set, `/health` verbosity.

## 7. Repository Layout (abridged)

- `src/app/` — Controllers, Core (Router/Database/Request/Response/Session/Config/ErrorHandler), Middleware, Services (TableAllocator…), Views
- `src/public/assets/` — css (`base.css`, `app.css`, `erp-panlasang.css`, `themes/*`), js (`app.js`, `theme-engine.js`), images
- `dev/scripts/` — py (migrate, seed_stress, seed_users_stress, screenshot_routes, check_links, generate_paper_appendices), sh (test suites, package-xampp, optimize-assets)
- `dev/e2e/pw/` — Playwright campaign specs, reports, screenshots
- `database/` — `dcit24_resto_erp.sql`, `migrations/`, `seeds/`
- `paper/` — LaTeX monograph (`main.tex` + `sections/` + generated `appendix/`)
- `docs/` — PRD, DESIGN, CHANGELOG, ADVERSARIAL-TESTING, CODE-MAP, MODIFICATION-GUIDES, AI-BRIEFING, specimens
- `dist/` — `dcit24-resto-erp-xampp.zip` turnkey package

_Sections 2, 3, 5 finalized after the wave-3 campaign completes._
