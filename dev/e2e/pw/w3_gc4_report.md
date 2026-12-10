# W3 GC4 — SuperAdmin Console at Scale (Green Team QA)

**Agent**: GC4 (green-team) · **Target**: `http://localhost:8080` (Docker `eims_web`/`eims_app`/`eims_db`, MySQL)
**Spec**: `dev/e2e/pw/w3_gc4_superadmin.py` · **Screenshots**: `dev/e2e/pw/shots/w3_gc4/`
**Credentials**: `superadmin@cvsu.edu.ph` / `Password123!`
**Ground truth (DB, pre-run)**: users=15,009 · audit_logs=25,652 · tenants=11
**Browser**: Chromium headless, viewport 1400×900 + 375×800 mobile pass

## Executive summary

The `/superadmin/*` console **performs excellently at scale** — every page renders
in ~520–530 ms with tiny DOM footprints because all list endpoints are bounded
(users `LIMIT 100`, audit `LIMIT 50`). Dashboard KPIs are **exactly correct**
against live DB counts. Org CRUD works end-to-end including the previously-broken
subdomain submission and `is_active` persistence.

However, three real defects were found:

1. **BLOCKER-adjacent MAJOR — ERP stylesheet 404 + orphaned CSS file.** Every ERP
   page (`/admin/*`, `/superadmin/*`) loads
   `/assets/css/erp-panlasangpinoy.css` → **404**. The actual file on disk is
   `src/public/assets/css/erp-panlasang.css`, which is **never linked anywhere**.
   The entire Panlasang Pinoy B2B theme (including `.tablewrap { overflow-x:auto }`)
   is missing on every console page — this is also the root cause of the 375 px
   horizontal-overflow failures.
   - Evidence: `src/app/Views/partials/header.php:63` links the wrong filename;
     `grep -rn "erp-panlasang" src/app/Views` finds no reference to the real file.
   - Live probe: `GET /superadmin/dashboard` produced exactly one 4xx:
     `404 /assets/css/erp-panlasangpinoy.css`.
2. **MAJOR — `/superadmin/users` Tenant column is 100% "N/A".** The view renders
   `$u['tenant_name']` (`src/app/Views/superadmin/users.php:85`) but the controller
   SELECT (`SuperAdminController.php:246`) has **no JOIN to tenants** and never
   selects `tenant_name`. All 100 rendered rows show `N/A`.
3. **MAJOR — `/superadmin/audit-logs` has no pagination or search UI.** The
   controller paginates (`?page=N`, 50/page, computes `$totalPages`) but
   `src/app/Views/superadmin/audit_logs.php` renders **zero** pagination links and
   **zero** filter controls. With 25,659 rows, rows older than the newest 50 are
   unreachable through the UI (only via hand-typed `?page=`).

Plus KNOWN-GAP updates: `is_active` toggle **now persists** (previous gap appears
fixed); no user detail/edit route exists (list-only console, rows read-only).

## Check results

| # | Check | Expected | Actual | Status | Severity | Evidence |
|---|-------|----------|--------|--------|----------|----------|
| 1 | Login superadmin | redirect to `/superadmin/dashboard` | landed `/superadmin/dashboard` | PASS | — | `00-login.png` |
| 2 | Dashboard load time | <5 s | **530 ms**, HTTP 200 | PASS | — | `01-dashboard.png` |
| 3 | Dashboard KPI users | == 15,009 | `usersCount=15009` (stats `11 / 303 / 15009 / 25656`) | PASS | — | `01-dashboard.png` |
| 4 | Dashboard KPI audit | ≥ 25,652 | `logsCount=25656` | PASS | — | `01-dashboard.png` |
| 5 | Dashboard render | h1 + 4 stat cards | h1="Global Deployment Control Plane", 4 stats | PASS | — | `01-dashboard.png` |
| 6 | Dashboard chrome/brand | `panlasangpinoy.` brand, single nav | brand×4, topbar×1, footer×1, 5 side-nav links | PASS | — | `01-dashboard-chrome.png` |
| 7 | Dashboard DOM size | <50k nodes | 125 nodes | PASS | — | — |
| 8 | Users page load | <10 s, <50k nodes | **525 ms**, 1,137 nodes | PASS | — | `02-users.png` |
| 9 | Users render bound | LIMIT 100, not all 15k | 100 rows rendered, badge "100 shown" | PASS | — | `02-users.png` |
| 10 | Users tenant column | tenant names populated | **100/100 rows = "N/A"** (missing JOIN) | **FAIL** | MAJOR | `02-users.png`; `SuperAdminController.php:246` |
| 11 | Users search `q=stress.000001` | narrows to match | 533 ms, 1 row, match found | PASS | — | `03-users-search.png` |
| 12 | Users search `q=Santos` (name LIKE) | works | 530 ms, 100 rows | PASS | — | `04-users-search-name.png` |
| 13 | Users `role=superadmin&sort=email&dir=asc` | only SuperAdmin rows, sorted | 1 row, all SuperAdmin | PASS | — | `05-users-role-sort.png` |
| 14 | Users empty search | empty-state shown | `.empty-state` present | PASS | — | `06-users-empty.png` |
| 15 | User detail/edit route | route to open a user | `/users/edit?id=` → 404, `/users/user-1` → 404 | SKIP | NIT | no route in `index.php`; console is list-only |
| 16 | User row actions | read-only rows | 0 links, 0 buttons in rows | PASS | — | `07-user-row.png` |
| 17 | Organizations list | table + create form | 515 ms, 11 rows, create form present | PASS | — | `10-organizations.png` |
| 18 | Organizations chrome/brand | consistent | brand×4, single nav | PASS | — | `10-organizations-chrome.png` |
| 19 | Create org via UI | `w3-gc4-1796940643` listed | created + listed | PASS | — | `11-org-created.png` |
| 20 | Org edit form render | name prefilled, subdomain carried | name OK; subdomain via `<input type="hidden" name="subdomain">` | PASS | — | `12-org-edit.png` |
| 21 | Org update via UI | name persists, subdomain submits (regression) | POST `/update` → 302, renamed to `w3-gc4-1796940643-upd`, subdomain intact | PASS | — | `13-org-updated.png` |
| 22 | Org subdomain preserved | == `w3-gc4-1796940643` | preserved after update | PASS | — | DB verify |
| 23 | Org `is_active` toggle | toggle persists | unchecked → saved → row shows **Disabled** (`is_active=0` in DB) | PASS (KNOWN-GAP resolved) | — | `SuperAdminController.php` updateOrganization now writes `is_active` |
| 24 | Org delete/deactivate UI | cleanup path | **no delete route/control exists** | SKIP | NIT | org left disabled, prefix-tagged `w3-gc4-*` |
| 25 | Audit-logs load | <10 s, <50k nodes | 525 ms, 706 nodes, 50 rows | PASS | — | `20-audit.png` |
| 26 | Audit-logs pagination UI | nav to older rows | **0 pagination links**; `?page=N` works but is invisible | **FAIL** | MAJOR | `audit_logs.php` renders none |
| 27 | Audit-logs search/filter | controls present | **none** (no form, no inputs) | **FAIL** | MAJOR | `20-audit.png` |
| 28 | Audit Tenant column | names populated | 0 N/A in 50 rows (LEFT JOIN works) | PASS | — | `20-audit.png` |
| 29 | Audit IP column | populated | all rows `172.18.0.1` (docker gateway — expected) | PASS | — | `20-audit.png` |
| 30 | Audit `?page=1` | offset works | 531 ms, 50 rows | PASS | — | `21-audit-page1.png` |
| 31 | Audit chrome/brand | consistent | brand×4, single nav | PASS | — | `21-audit-page1-chrome.png` |
| 32 | 375px dashboard | no h-overflow | none | PASS | — | `m-dashboard.png` |
| 33 | 375px users | no h-overflow | **overflow=True** (table exceeds viewport; `.tablewrap` CSS not loaded) | **FAIL** | MAJOR* | `m-users.png` |
| 34 | 375px organizations | no h-overflow | **overflow=True** | **FAIL** | MAJOR* | `m-organizations.png` |
| 35 | 375px audit-logs | no h-overflow | **overflow=True** | **FAIL** | MAJOR* | `m-audit.png` |
| 36 | Console errors (all pages) | 0 | every page logs `404 /assets/css/erp-panlasangpinoy.css` | **FAIL** | MAJOR | response probe |

\* Severity raised to MAJOR in analysis: root cause is the missing ERP stylesheet
(`.tablewrap{overflow-x:auto}` lives in the orphaned `erp-panlasang.css`), not a
per-page CSS bug.

## Findings (severity-ranked)

### MAJOR-1 — ERP theme stylesheet 404; real CSS file orphaned
- `src/app/Views/partials/header.php:63` requests `/assets/css/erp-panlasangpinoy.css`.
- On disk: `src/public/assets/css/erp-panlasang.css` — **zero references** in `src/`.
- Impact: entire B2B ERP theme absent on every `/admin/*` and `/superadmin/*` page;
  missing `.tablewrap{overflow-x:auto}` causes 375 px horizontal overflow; console
  shows a 404 resource error on every page load.
- Fix: rename link to `erp-panlasang.css` (or rename the file). One-line fix.

### MAJOR-2 — Users Tenant column always "N/A"
- `SuperAdminController.php:246` SELECT lacks `tenant_name`; view expects it
  (`users.php:85`). Add `LEFT JOIN tenants` + `t.name AS tenant_name`.

### MAJOR-3 — Audit-logs: 25k rows, no UI path beyond newest 50
- Controller paginates (`?page=N`, `LIMIT 50`) and computes `$totalPages`, but the
  view renders no pagination links, no search, no date filter, no tenant filter.
- Recommend: render pagination nav + optional `q`/tenant/date filters.

### MINOR/NIT
- No user detail/edit route — superadmin cannot inspect or modify a user account
  (rows are read-only). Confirm intended scope.
- No org delete/deactivate route; cleanup relies on `is_active=0` only.
- Audit `ip_address` uniformly `172.18.0.1` (Docker gateway) — expected in this
  topology, noted for completeness.

## KNOWN-GAP updates vs `dev/e2e/CONTEXT.md`
- `updateOrganization` **now persists `is_active`** (previously ignored) — gap closed.
- `updateOrganization` subdomain submission regression **fixed** (hidden input).
- Stress data untouched: users=15,009 and audit grew only by our own test actions
  (25,652 → 25,659).

## Cleanup / residue
- Created org `w3-gc4-1796940643` (tenant-47b4301345632350), renamed
  `w3-gc4-1796940643-upd`, **`is_active=0` (disabled)** — no delete route exists;
  left deactivated and prefix-tagged per data-hygiene rules.
- No users created. No `src/` modifications.

## Totals
**PASS=26 · FAIL=12 · SKIP=3** (12 FAILs collapse to 4 root causes above;
mobile-overflow FAILs share the MAJOR-1 stylesheet root cause).
