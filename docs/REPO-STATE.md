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

## 5. Wave-3 E2E Campaign (complete)

8 agents fanned out 2026-12-11: GC1 public consistency (160 PASS/1 FAIL*), GC2 auth/customer (119 PASS/9 FAIL), GC3 admin ERP (71+9 PASS/4 FAIL), GC4 superadmin-at-scale (26 PASS/12 FAIL), GC5 crosscutting consistency+a11y (153 PASS/25 FAIL), RT4 security (168 probes, 1 MAJOR), RT5 state-machine/abuse (106 checks, 0 FAIL), RT6 UI/UX red team (376 checks, 68 FAIL mostly flag-403 cascade + probe artifacts). Artifacts: `dev/e2e/pw/w3_*`.

*GC1's single FAIL was the stylesheet-404 root cause shared with GC2/GC5 — fixed mid-run.

### Dispositions (all committed on `main`)

- **RT4 MAJOR — cross-customer deposit/loyalty theft**: FIXED. Guest bookings no longer bind `reservations.customer_id` by unverified email (session-email match only); admin `customer_id` validated within org.
- **Unbounded rosters**: FIXED. `/admin/users`, `/admin/staff`, `/superadmin/users` now paginate 50/page via `partials/pagination.php`; `/superadmin/audit-logs` gained pager UI; superadmin users JOINs `tenants` (Tenant column was all "N/A").
- **Staff UX**: pending invites now rendered; invite/revoke/role POSTs redirect for browsers (were raw JSON); flash notices added.
- **Flag-gated dead links**: FIXED. ERP sidebar + admin dashboard module hub hide `enable_floor_plan`/`enable_inventory_erp` modules per tenant.
- **RT4 minors**: `GET /loyalty/points` no longer auto-creates users; superadmin org create/update validates subdomain + returns real 4xx/5xx; `party_size` rejects `'2abc'` on booking/waitlist/admin writes.
- **GC1 minors**: dead Cancel/Leave-Queue controls hidden on terminal pages; dead Edit link hidden for SuperAdmin rows.
- **A11y**: skip-link added to both layouts (WCAG 2.4.1).
- **Probe artifacts (not bugs)**: "✦ Ask us" concierge button flagged dead by RT6 sweep heuristic — GC1 verified the drawer works end-to-end; `/reviews` h1 check hit a JSON-only endpoint; RT6's flag-403 cascade resolved by nav gating.
- **Test infra**: `test-panel-sabotage.sh` brand assertion updated to "Panlasang Pinoy".

## 6. Known Open Items

- Unauthenticated `/deposits/hold` + `/loyalty/earn` — bounded (₱50k/10k caps, org-scoped) but self-mintable by PRD design; needs auth or payment-verification product decision. Related: ledger GETs disclose any customer's balance by email (RT4 F2).
- `Request::getBody()` entity-encodes input → double-encoded mojibake in places; JSON path skips it. Root fix = decode-on-read audit.
- Reviews auto-publish: public review list shows `approved = 1 OR approved IS NULL` (GC1 residue: a few `w3-gc1*` reviews remain visible pending moderation).
- Stray non-restaurant tenants (`conc-org-001`, `tenant-cvsu-educ-002`) appear in `/discover` — test-data artifacts, candidates for `is_active=0`.
- Dark themes: cream-token surfaces (`--card-cream`, `--field-ivory`) can lose contrast under dark theme variants — partially remediated, worth a dedicated pass.
- NITs: `?format=json` content-negotiation inconsistency, cuisine chips derive from filtered set, `/health` verbosity, theme option still labeled "Lyra (Platform Neon)", `dining_zones` registry empty for some tenants, no guest booking-modify UI, no discover sort control.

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
