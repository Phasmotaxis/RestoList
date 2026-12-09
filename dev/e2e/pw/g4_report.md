# G4 SuperAdmin Console E2E Report

Run: 2026-12-09 14:56:44 | BASE: http://localhost:8080
Org created: `e2e-g4-1796799394` / `e2e-g4-1796799394`

| Check | Expected | Actual | Status | Severity | Evidence |
|---|---|---|---|---|---|
| login superadmin | redirect to /superadmin/dashboard | landed http://localhost:8080/superadmin/dashboard | PASS | BLOCKER | e2e/pw/shots/g4/01-login.png |
| dashboard render | h1 + KPI cards + ops links | h1='Global Deployment Control Plane', stat_cards=4, values=['0', '0', '0', '0'], links=4 | PASS | MAJOR | e2e/pw/shots/g4/02-dashboard.png |
| dashboard KPI values | non-zero tenant/user/audit counts | values=['0', '0', '0', '0'] | FAIL | MAJOR | dashboard view reads $tenantsCount/$adminsCount/$usersCount/$logsCount; controller only sets $metrics -> cards likely... |
| organizations list | tenant table + create form render | rows=13, create_form=True | PASS | BLOCKER | e2e/pw/shots/g4/03-organizations.png |
| create organization (UI) | org 'e2e-g4-1796799394' listed | found_in_list=True, url=http://localhost:8080/superadmin/organizations | PASS | BLOCKER | e2e/pw/shots/g4/04-org-created.png |
| edit form render | name field prefilled, subdomain shown | name='e2e-g4-1796799394', subdomain_disabled=True, subdomain_name_attr=None, is_active=True | PASS | MAJOR | e2e/pw/shots/g4/05-org-edit.png |
| update organization (UI form) | name updated via edit form | post_submit_url=/superadmin/organizations/update (NO redirect), http_status=200, updated_in_list=False; raw_post_status=302; upd_ok_after=True | FAIL | BLOCKER | e2e/pw/shots/g4/06-org-updated.png; POST body lacks `subdomain` (edit view renders it disabled with NO name attr) -> 422 JSON `{"error":"All fields are required"}` |
| update organization (raw POST w/ subdomain) | diagnostic only | status=302 | SKIP | NIT |  |
| users list | user table + search/filter form | rows=13, search_form=True | PASS | MAJOR | e2e/pw/shots/g4/07-users.png |
| users search filter | q=superadmin narrows to superadmin rows | rows=1, superadmin_present=True | PASS | MINOR | e2e/pw/shots/g4/08-users-search.png |
| update validation error HTTP status | 422 on missing fields | got HTTP 200 with JSON error body {"error":"All fields are required"} | FAIL | NIT | SuperAdminController::updateOrganization calls setStatusCode(422) then Response::json(), which resets status to 200 (verified via page.request probe) |
| users create/update | SKIP if no mutation UI exists | mutation_forms=0 (only a GET search form targets /superadmin/users); no POST /superadmin/users route in index.php | SKIP | NIT | user create/update not implemented for superadmin |
| audit logs | recent entries render | rows=50 | PASS | MAJOR | e2e/pw/shots/g4/09-audit-logs.png |
| audit log tenant/IP columns | tenant names + real IPs | N/A_cells=50, 127.0.0.1_cells=50 | FAIL | MINOR | controller SELECT lacks tenant_name/ip_address joins |
| RBAC /admin/dashboard as superadmin | superadmin bypass -> admin console renders (or 403; record actual) | url=http://localhost:8080/admin/dashboard, h1='Tenant Administration: CvSU Main Institutional Commissary', looks_403=False | PASS | NIT | e2e/pw/shots/g4/10-admin-as-superadmin.png |
| probe /superadmin/feature-flags | KNOWN-GAP: no views expected | http=404, title='404 Not Found - EIMS' | SKIP | NIT | KNOWN-GAP confirmed |
| probe /superadmin/sessions | KNOWN-GAP: no views expected | http=404, title='404 Not Found - EIMS' | SKIP | NIT | KNOWN-GAP confirmed |
| probe /superadmin/flags | KNOWN-GAP: no views expected | http=404, title='404 Not Found - EIMS' | SKIP | NIT | KNOWN-GAP confirmed |
| sidebar feature-flag/session items | absent (KNOWN-GAP) | present=False | SKIP | NIT | KNOWN-GAP |
| cleanup | delete/deactivate e2e org if routes exist | org still present=True; no DELETE /superadmin/organizations route exists | SKIP | NIT | no tenant delete route; is_active toggle ignored (KNOWN-GAP) — left in DB |

**Totals: PASS=9 FAIL=4 SKIP=7**

## Key findings

1. **BLOCKER — Org edit form can never succeed.** `src/app/Views/superadmin/organization_edit.php:35` renders the subdomain input `disabled` with **no `name` attribute**, so it is never submitted; `SuperAdminController::updateOrganization` (src/app/Controllers/SuperAdminController.php:200) requires non-empty `subdomain` → every UI save returns `{"error":"All fields are required"}`. Verified: raw POST *with* `subdomain` returns 302 and updates the row; the browser form path does not.
2. **MAJOR — Dashboard KPIs always render 0.** `SuperAdminController::dashboard` sets `$metrics`, but `src/app/Views/dashboards/superadmin.php:20-36` reads `$tenantsCount/$adminsCount/$usersCount/$logsCount` → all four stat cards show `0` despite 13 tenants/users existing.
3. **MINOR — Audit log Tenant/IP columns are dead.** `audit_logs.php:35,38` expects `tenant_name`/`ip_address`, but `SuperAdminController::auditLogs` (lines 273-280) SELECTs neither → every row shows `N/A` / `127.0.0.1` (50/50 cells).
4. **NIT — Validation errors return HTTP 200**, not 422 (`setStatusCode(422)` overridden by `Response::json()`).
5. **KNOWN-GAP confirmed:** `updateOrganization` UPDATE statement touches only `name, subdomain` — `is_active` ignored (controller line 208); no feature-flag/session-revocation routes (all probes 404) or sidebar items; no tenant DELETE route and no superadmin user create/update endpoints.
6. **RBAC:** superadmin bypasses `RoleMiddleware::checkPermission` → `/admin/dashboard` renders the admin console (h1 'Tenant Administration: CvSU Main Institutional Commissary').
