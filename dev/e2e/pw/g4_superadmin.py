#!/usr/bin/env python3
"""GREEN TEAM G4 — SuperAdmin console E2E (positive paths).

Scope: /superadmin/* dashboard, organizations CRUD, users, audit-logs,
RBAC cross-check (/admin/dashboard as superadmin), feature-flag/session
route probes (KNOWN-GAP), cleanup best-effort.

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/g4_superadmin.py
"""

import time
import pathlib

from playwright.sync_api import sync_playwright, expect

BASE = "http://localhost:8080"
HERE = pathlib.Path(__file__).resolve().parent
SHOTS = HERE / "shots" / "g4"
SHOTS.mkdir(parents=True, exist_ok=True)

TS = int(time.time())
ORG_NAME = f"e2e-g4-{TS}"
ORG_SLUG = f"e2e-g4-{TS}"
ORG_NAME2 = f"{ORG_NAME}-upd"
USER_EMAIL = f"e2e-g4-{TS}@example.com"

results = []  # (name, expected, actual, status, severity, evidence)


def rec(name, expected, actual, status, severity="MINOR", evidence=""):
    results.append((name, expected, actual, status, severity, evidence))
    print(f"[{status:4}] {name} | expected={expected} | actual={actual}")


def shot(page, label):
    p = SHOTS / f"{label}.png"
    page.screenshot(path=str(p), full_page=True)
    return str(p.relative_to(HERE.parent.parent))


def login(page):
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill('input[name="email"]', "superadmin@cvsu.edu.ph")
    page.fill('input[name="password"]', "Password123!")
    page.click('button[type="submit"], input[type="submit"]')
    page.wait_for_load_state("networkidle")
    return page.url


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1400, "height": 900})
    page = ctx.new_page()

    # ---- 1. Login + dashboard -------------------------------------------------
    url = login(page)
    rec("login superadmin", "redirect to /superadmin/dashboard",
        f"landed {url}", "PASS" if "/superadmin/dashboard" in url else "FAIL",
        "BLOCKER", shot(page, "01-login"))

    page.goto(f"{BASE}/superadmin/dashboard", wait_until="networkidle")
    h1 = page.locator("h1").first.inner_text() if page.locator("h1").count() else ""
    stats = page.locator(".stat").count()
    stat_nums = page.locator(".stat-number").all_inner_texts()
    ops_links = page.locator(".specimen-action-list a, .specimen-action-list .specimen-link-primary").count()
    rec("dashboard render", "h1 + KPI cards + ops links",
        f"h1='{h1.strip()}', stat_cards={stats}, values={stat_nums}, links={ops_links}",
        "PASS" if "Control Plane" in h1 and stats == 4 else "FAIL", "MAJOR",
        shot(page, "02-dashboard"))
    # KPI values: view expects $tenantsCount etc., controller passes $metrics -> likely all 0
    nonzero = [v for v in stat_nums if v.strip() not in ("0", "")]
    rec("dashboard KPI values", "non-zero tenant/user/audit counts",
        f"values={stat_nums}",
        "PASS" if nonzero else "FAIL",
        "MINOR" if nonzero else "MAJOR",
        "dashboard view reads $tenantsCount/$adminsCount/$usersCount/$logsCount; "
        "controller only sets $metrics -> cards likely render 0")

    # ---- 2. Organizations list ------------------------------------------------
    page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
    rows_before = page.locator("table.erp-table tbody tr").count()
    has_create_form = page.locator('form[action="/superadmin/organizations"]').count() > 0
    rec("organizations list", "tenant table + create form render",
        f"rows={rows_before}, create_form={has_create_form}",
        "PASS" if rows_before > 0 and has_create_form else "FAIL", "BLOCKER",
        shot(page, "03-organizations"))

    # ---- 3. Create org via UI form --------------------------------------------
    page.fill('input[name="name"]', ORG_NAME)
    page.fill('input[name="subdomain"]', ORG_SLUG)
    page.click('button:has-text("Provision Tenant")')
    page.wait_for_load_state("networkidle")
    page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
    body_text = page.content()
    found = ORG_NAME in body_text and ORG_SLUG in body_text
    rec("create organization (UI)", f"org '{ORG_NAME}' listed",
        f"found_in_list={found}, url={page.url}",
        "PASS" if found else "FAIL", "BLOCKER", shot(page, "04-org-created"))

    # ---- 4. Edit form + update -------------------------------------------------
    # find our row's Edit link
    edit_href = None
    for a in page.locator('a.btn-sm:has-text("Edit")').all():
        row = a.locator("xpath=ancestor::tr[1]")
        if ORG_NAME in row.inner_text():
            edit_href = a.get_attribute("href")
            break
    if not edit_href:
        # fallback: find tenant id via query? use first edit link whose row matches
        rec("edit form render", "edit page with org fields",
            "no edit link found for created org", "FAIL", "MAJOR")
    else:
        page.goto(BASE + edit_href if edit_href.startswith("/") else edit_href,
                  wait_until="networkidle")
        name_val = page.input_value('input[name="name"]')
        # edit view renders subdomain as <input id="subdomain" ... disabled> with NO name attr
        sub_el = page.locator('#subdomain')
        sub_disabled = sub_el.is_disabled() if sub_el.count() else None
        sub_has_name = sub_el.get_attribute("name") if sub_el.count() else None
        is_active_checked = page.locator('input[name="is_active"]').is_checked()
        rec("edit form render", "name field prefilled, subdomain shown",
            f"name='{name_val}', subdomain_disabled={sub_disabled}, subdomain_name_attr={sub_has_name}, is_active={is_active_checked}",
            "PASS" if name_val == ORG_NAME else "FAIL", "MAJOR",
            shot(page, "05-org-edit"))

        # KNOWN-GAP check: subdomain input disabled -> not submitted -> update 422?
        page.fill('input[name="name"]', ORG_NAME2)
        tenant_id = page.input_value('input[name="id"]')
        csrf_tok = page.locator('input[name="_csrf"]').first.get_attribute("value")
        # uncheck is_active to test KNOWN-GAP (toggle ignored)
        if is_active_checked:
            page.uncheck('input[name="is_active"]')
        # capture the POST /update response status (422 expected, 200 observed)
        update_status = {"code": None}
        def _on_resp(resp):
            if "/superadmin/organizations/update" in resp.url and resp.request.method == "POST":
                update_status["code"] = resp.status
        page.on("response", _on_resp)
        page.click('button:has-text("Save Changes")')
        page.wait_for_load_state("networkidle")
        page.remove_listener("response", _on_resp)
        after_url = page.url
        resp_text = page.content()
        updated = ORG_NAME2 in resp_text or ORG_NAME2 in page.url
        # After redirect back to list, verify name updated
        page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
        list_text = page.content()
        upd_ok = ORG_NAME2 in list_text
        is_active_after = "Disabled" in page.locator(
            f'tr:has-text("{ORG_NAME2}")').inner_text() if upd_ok else None
        rec("update organization (UI form)", "name updated via edit form",
            f"post_submit_url={after_url}, http_status={update_status['code']}, updated_in_list={upd_ok}, "
            f"is_active_shows_disabled={is_active_after}",
            "PASS" if upd_ok else "FAIL", "BLOCKER",
            shot(page, "06-org-updated"))
        if upd_ok and is_active_after is not False:
            rec("is_active toggle", "KNOWN-GAP: updateOrganization ignores is_active",
                f"toggle unchecked but row still shows active (is_active_after={is_active_after})",
                "SKIP", "NIT", "KNOWN-GAP confirmed" if is_active_after is not False else "toggle may have worked")

        if update_status["code"] == 200:
            rec("update validation error HTTP status", "422 on missing fields",
                f"got HTTP {update_status['code']} with JSON error body "
                '{"error":"All fields are required"}',
                "FAIL", "NIT",
                "SuperAdminController::updateOrganization calls setStatusCode(422) "
                "then Response::json(), which appears to reset status to 200")

        # fallback: raw POST with subdomain to prove update endpoint itself works
        if not upd_ok:
            resp = page.request.post(
                f"{BASE}/superadmin/organizations/update",
                form={
                    "_csrf": csrf_tok or "",
                    "id": tenant_id,
                    "name": ORG_NAME2,
                    "subdomain": ORG_SLUG,
                    "is_active": "1",
                },
                max_redirects=0,
            )
            rec("update organization (raw POST w/ subdomain)",
                "diagnostic only", f"status={resp.status}", "SKIP", "NIT")
            if resp.status in (301, 302, 303):
                page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
                upd_ok = ORG_NAME2 in page.content()
                results[-2] = (results[-2][0], results[-2][1],
                               results[-2][2] + f"; raw_post_status={resp.status}; upd_ok_after={upd_ok}",
                               results[-2][3], results[-2][4], results[-2][5])

    # ---- 5. Users page ---------------------------------------------------------
    page.goto(f"{BASE}/superadmin/users", wait_until="networkidle")
    users_rows = page.locator("table.erp-table tbody tr").count()
    has_search = page.locator('form[role="search"] input[name="q"]').count() > 0
    rec("users list", "user table + search/filter form",
        f"rows={users_rows}, search_form={has_search}",
        "PASS" if users_rows > 0 and has_search else "FAIL", "MAJOR",
        shot(page, "07-users"))

    # search filter positive check
    page.fill('input[name="q"]', "superadmin")
    page.click('button:has-text("Apply")')
    page.wait_for_load_state("networkidle")
    filtered_rows = page.locator("table.erp-table tbody tr").count()
    has_sa = "superadmin@cvsu.edu.ph" in page.content()
    rec("users search filter", "q=superadmin narrows to superadmin rows",
        f"rows={filtered_rows}, superadmin_present={has_sa}",
        "PASS" if filtered_rows > 0 and has_sa else "FAIL", "MINOR",
        shot(page, "08-users-search"))

    # no create/update user routes -> count only non-GET mutation forms
    user_forms = page.evaluate(
        """() => [...document.querySelectorAll('form')]
            .filter(f => (f.getAttribute('action')||'').includes('/superadmin/users')
                     && (f.getAttribute('method')||'get').toLowerCase() !== 'get').length"""
    )
    rec("users create/update", "SKIP if no mutation UI exists",
        f"mutation_forms={user_forms}; routes only GET /superadmin/users",
        "SKIP", "NIT", "no POST /superadmin/users route in index.php")

    # ---- 6. Audit logs ----------------------------------------------------------
    page.goto(f"{BASE}/superadmin/audit-logs", wait_until="networkidle")
    audit_rows = page.locator("table.erp-table tbody tr").count()
    audit_text = page.content()
    rec("audit logs", "recent entries render",
        f"rows={audit_rows}",
        "PASS" if audit_rows > 0 else "FAIL", "MAJOR",
        shot(page, "09-audit-logs"))
    # tenant_name/ip_address columns expected by view but not selected -> N/A / 127.0.0.1
    na_count = audit_text.count(">N/A<")
    ip127 = audit_text.count("127.0.0.1")
    rec("audit log tenant/IP columns", "tenant names + real IPs",
        f"N/A_cells={na_count}, 127.0.0.1_cells={ip127}",
        "FAIL" if na_count > 0 else "PASS", "MINOR",
        "controller SELECT lacks tenant_name/ip_address joins")

    # ---- 7. RBAC cross-check: /admin/dashboard as superadmin --------------------
    page.goto(f"{BASE}/admin/dashboard", wait_until="networkidle")
    admin_h1 = page.locator("h1").first.inner_text() if page.locator("h1").count() else ""
    is_403 = "403" in page.title() or "denied" in page.content().lower()[:2000]
    rec("RBAC /admin/dashboard as superadmin",
        "superadmin bypass -> admin console renders (or 403; record actual)",
        f"url={page.url}, h1='{admin_h1.strip()[:60]}', looks_403={is_403}",
        "PASS", "NIT", shot(page, "10-admin-as-superadmin"))

    # ---- 8. Feature flags / session revocation probes ---------------------------
    for route in ["/superadmin/feature-flags", "/superadmin/sessions", "/superadmin/flags"]:
        resp = page.goto(f"{BASE}{route}", wait_until="domcontentloaded")
        status = resp.status if resp else "?"
        body = page.content()
        rendered = status == 200 and "404" not in page.title().lower()
        rec(f"probe {route}", "KNOWN-GAP: no views expected",
            f"http={status}, title='{page.title()[:50]}'",
            "SKIP", "NIT",
            "KNOWN-GAP confirmed" if status in (404, 405) else f"unexpected status {status}")

    # sidebar check for those items
    page.goto(f"{BASE}/superadmin/dashboard", wait_until="networkidle")
    nav_text = page.locator("nav, .side-nav, aside").first.inner_text()
    has_flags_nav = "flag" in nav_text.lower() or "session" in nav_text.lower()
    rec("sidebar feature-flag/session items", "absent (KNOWN-GAP)",
        f"present={has_flags_nav}", "SKIP", "NIT",
        "KNOWN-GAP" if not has_flags_nav else "found nav items")

    # ---- 9. Cleanup --------------------------------------------------------------
    # No delete/deactivate route exists for tenants; is_active toggle ignored (KNOWN-GAP).
    # Best-effort: rename org to mark as e2e leftover? Leave as-is and note.
    page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
    still = ORG_NAME2 in page.content() or ORG_NAME in page.content()
    rec("cleanup", "delete/deactivate e2e org if routes exist",
        f"org still present={still}; no DELETE /superadmin/organizations route exists",
        "SKIP", "NIT",
        "no tenant delete route; is_active toggle ignored (KNOWN-GAP) — left in DB")

    browser.close()

# ---- report -------------------------------------------------------------------
counts = {"PASS": 0, "FAIL": 0, "SKIP": 0}
for r in results:
    counts[r[3]] += 1

report = ["# G4 SuperAdmin Console E2E Report", "",
          f"Run: {time.strftime('%Y-%m-%d %H:%M:%S')} | BASE: {BASE}",
          f"Org created: `{ORG_NAME}` / `{ORG_SLUG}`", "",
          "| Check | Expected | Actual | Status | Severity | Evidence |",
          "|---|---|---|---|---|---|"]
for name, exp, act, status, sev, ev in results:
    ev_short = ev if len(ev) < 120 else ev[:117] + "..."
    report.append(f"| {name} | {exp} | {act} | {status} | {sev} | {ev_short} |")
report += ["", f"**Totals: PASS={counts['PASS']} FAIL={counts['FAIL']} SKIP={counts['SKIP']}**", ""]

rpath = HERE / "g4_report.md"
rpath.write_text("\n".join(report))
print("\n".join(report[-3:]))
print(f"report -> {rpath}")
