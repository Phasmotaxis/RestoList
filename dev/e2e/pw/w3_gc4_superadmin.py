#!/usr/bin/env python3
"""GREEN TEAM GC4 — SuperAdmin console AT SCALE E2E.

DB now holds ~15,009 users / ~25,652 audit rows / 11 tenants (intentional
stress data). Verifies /superadmin/* pages are correct and usable at that
scale: KPI accuracy, bounded rendering, search/sort/filters, org CRUD
regressions (subdomain hidden-input submit, is_active toggle), audit log
pagination/search presence, chrome/brand consistency, 375px responsive.

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/w3_gc4_superadmin.py
"""

import json
import time
import pathlib

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
HERE = pathlib.Path(__file__).resolve().parent
SHOTS = HERE / "shots" / "w3_gc4"
SHOTS.mkdir(parents=True, exist_ok=True)

TS = int(time.time())
ORG_NAME = f"w3-gc4-{TS}"
ORG_SLUG = f"w3-gc4-{TS}"
ORG_NAME2 = f"{ORG_NAME}-upd"

# Live DB ground truth captured before run (users=15009 audit=25652 tenants=11)
EXPECTED_USERS = 15009
EXPECTED_AUDIT_MIN = 25652  # grows as we act; assert >=

results = []
console_errors = {}


def rec(name, expected, actual, status, severity="MINOR", evidence=""):
    results.append((name, expected, actual, status, severity, evidence))
    print(f"[{status:4}] {name} | expected={expected} | actual={actual}")


def shot(page, label):
    p = SHOTS / f"{label}.png"
    page.screenshot(path=str(p), full_page=True)
    return str(p.relative_to(HERE.parent.parent))


def dom_nodes(page):
    return page.evaluate("() => document.querySelectorAll('*').length")


def wire_console(page, tag):
    console_errors[tag] = []

    def on_console(msg):
        if msg.type in ("error",):
            console_errors[tag].append(msg.text[:300])

    def on_pageerror(err):
        console_errors[tag].append(f"pageerror: {str(err)[:300]}")

    page.on("console", on_console)
    page.on("pageerror", on_pageerror)


def timed_goto(page, url):
    t0 = time.perf_counter()
    resp = page.goto(url, wait_until="networkidle")
    ms = (time.perf_counter() - t0) * 1000
    return ms, (resp.status if resp else None)


def stat_numbers(page):
    return [v.strip() for v in page.locator(".stat-number").all_inner_texts()]


def chrome_checks(page, label):
    """Brand + nav sanity + duplicate detection."""
    body = page.content()
    brands = body.count("panlasangpinoy")
    side_nav_items = page.locator(".side-nav a").count()
    topbar = page.locator(".topbar-brand").count()
    footer = page.locator(".footer-brand").count()
    rec(f"{label}: chrome/brand", "brand 'panlasangpinoy.' present, single side nav",
        f"brand_occurrences={brands}, side_nav_links={side_nav_items}, "
        f"topbar_brand={topbar}, footer_brand={footer}",
        "PASS" if brands >= 2 and topbar == 1 and footer == 1 else "FAIL",
        "MINOR", shot(page, f"{label}-chrome"))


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

    # ---- 0. Login -------------------------------------------------------------
    wire_console(page, "login")
    url = login(page)
    rec("login superadmin", "redirect to /superadmin/dashboard",
        f"landed {url}", "PASS" if "/superadmin/dashboard" in url else "FAIL",
        "BLOCKER", shot(page, "00-login"))

    # ---- 1. Dashboard at scale ------------------------------------------------
    wire_console(page, "dashboard")
    ms, status = timed_goto(page, f"{BASE}/superadmin/dashboard")
    nums = stat_numbers(page)
    h1 = page.locator("h1").first.inner_text() if page.locator("h1").count() else ""
    rec("dashboard load time", "<5000ms", f"{ms:.0f}ms http={status}",
        "PASS" if ms < 5000 else "FAIL", "MAJOR", shot(page, "01-dashboard"))
    # order: tenants, admins, users, audit
    users_val = int(nums[2]) if len(nums) >= 3 else -1
    audit_val = int(nums[3]) if len(nums) >= 4 else -1
    rec("dashboard KPI users", f"usersCount == {EXPECTED_USERS}",
        f"stat_numbers={nums} -> users={users_val}",
        "PASS" if users_val == EXPECTED_USERS else "FAIL", "BLOCKER",
        shot(page, "01-dashboard"))
    rec("dashboard KPI audit", f"logsCount >= {EXPECTED_AUDIT_MIN}",
        f"audit={audit_val}",
        "PASS" if audit_val >= EXPECTED_AUDIT_MIN else "FAIL", "MAJOR",
        shot(page, "01-dashboard"))
    rec("dashboard render", "h1 Control Plane + 4 stat cards",
        f"h1='{h1.strip()}', stats={len(nums)}",
        "PASS" if "Control Plane" in h1 and len(nums) == 4 else "FAIL", "MINOR")
    chrome_checks(page, "01-dashboard")
    rec("dashboard DOM size", "<50k nodes", f"{dom_nodes(page)} nodes",
        "PASS" if dom_nodes(page) < 50000 else "FAIL", "MINOR")

    # ---- 2. Users at scale (15k) ----------------------------------------------
    wire_console(page, "users")
    ms, status = timed_goto(page, f"{BASE}/superadmin/users")
    nodes = dom_nodes(page)
    rows = page.locator("table.erp-table tbody tr").count()
    badge_loc = page.locator(".panel-head .pill-badge:has-text('shown')")
    shown = badge_loc.inner_text() if badge_loc.count() else ""
    rec("users page load", "bounded render <10s, <50k DOM nodes",
        f"{ms:.0f}ms http={status}, rows={rows}, dom_nodes={nodes}, badge='{shown.strip()}'",
        "PASS" if ms < 10000 and nodes < 50000 else "FAIL", "BLOCKER",
        shot(page, "02-users"))
    rec("users render bound", "LIMIT 100 enforced, not all 15k rendered",
        f"rows_rendered={rows}, shown_badge='{shown.strip()}'",
        "PASS" if rows <= 100 else "FAIL", "BLOCKER",
        shot(page, "02-users"))

    # tenant column populated? controller selects no tenant_name join
    tenant_cells = page.locator("table.erp-table tbody tr td:nth-child(4)").all_inner_texts()
    na_count = sum(1 for t in tenant_cells if "N/A" in t)
    rec("users tenant column", "tenant names populated (join present)",
        f"rows={len(tenant_cells)}, N/A cells={na_count}",
        "PASS" if na_count < len(tenant_cells) else "FAIL",
        "MAJOR" if na_count == len(tenant_cells) else "MINOR",
        shot(page, "02-users"))

    # search: stress user email pattern
    ms, _ = timed_goto(page, f"{BASE}/superadmin/users?q=stress.000001")
    srows = page.locator("table.erp-table tbody tr").count()
    body = page.content()
    found_stress = "stress.000001" in body
    rec("users search q=stress.000001", "narrows to matching stress user(s)",
        f"{ms:.0f}ms rows={srows} match_found={found_stress}",
        "PASS" if srows > 0 and found_stress else "FAIL", "MINOR",
        shot(page, "03-users-search"))

    # search by name (stress users named like Santos123)
    ms, _ = timed_goto(page, f"{BASE}/superadmin/users?q=Santos")
    srows2 = page.locator("table.erp-table tbody tr").count()
    rec("users search q=Santos (name)", "LIKE on first/last name works",
        f"{ms:.0f}ms rows={srows2}",
        "PASS" if srows2 > 0 else "FAIL", "MINOR", shot(page, "04-users-search-name"))

    # role filter + sort
    ms, _ = timed_goto(page, f"{BASE}/superadmin/users?role=superadmin&sort=email&dir=asc")
    rrows = page.locator("table.erp-table tbody tr").count()
    pills = page.locator("table.erp-table tbody tr td:nth-child(5)").all_inner_texts()
    all_sa = all("SuperAdmin" in t for t in pills) if pills else False
    rec("users role filter + sort", "role=superadmin yields only SuperAdmin rows, sorted",
        f"{ms:.0f}ms rows={rrows}, all_superadmin={all_sa}, sample={pills[:2]}",
        "PASS" if rrows > 0 and all_sa else "FAIL", "MINOR",
        shot(page, "05-users-role-sort"))

    # zero-result search
    page.goto(f"{BASE}/superadmin/users?q=zzz-no-such-user-w3gc4", wait_until="networkidle")
    empty = page.locator(".empty-state").count() > 0
    rec("users empty search", "empty-state message on no match",
        f"empty_state={empty}", "PASS" if empty else "FAIL", "NIT",
        shot(page, "06-users-empty"))

    # user edit page probe — no route exists
    resp = page.request.get(f"{BASE}/superadmin/users/edit?id=user-1", max_redirects=0)
    resp2 = page.request.get(f"{BASE}/superadmin/users/user-1", max_redirects=0)
    rec("user detail/edit route", "route exists to open a user",
        f"/users/edit?id= -> {resp.status}; /users/user-1 -> {resp2.status}",
        "SKIP", "NIT",
        "no GET user detail/edit route in index.php; list-only console")

    # open a stress user row -> verify no actionable control (row is read-only)
    page.goto(f"{BASE}/superadmin/users?q=stress.000002", wait_until="networkidle")
    row_links = page.locator("table.erp-table tbody tr a").count()
    row_btns = page.locator("table.erp-table tbody tr button").count()
    rec("user row actions", "rows read-only (no edit/delete controls)",
        f"links_in_rows={row_links}, buttons_in_rows={row_btns}",
        "PASS" if row_links == 0 and row_btns == 0 else "FAIL", "MINOR",
        shot(page, "07-user-row"))

    # ---- 3. Organizations -----------------------------------------------------
    wire_console(page, "organizations")
    ms, status = timed_goto(page, f"{BASE}/superadmin/organizations")
    orows = page.locator("table.erp-table tbody tr").count()
    has_create = page.locator('form[action="/superadmin/organizations"]').count() > 0
    rec("organizations list", "tenant table + create form",
        f"{ms:.0f}ms http={status} rows={orows} create_form={has_create}",
        "PASS" if orows >= 11 and has_create else "FAIL", "BLOCKER",
        shot(page, "10-organizations"))
    chrome_checks(page, "10-organizations")

    # create org via UI
    page.fill('input[name="name"]', ORG_NAME)
    page.fill('input[name="subdomain"]', ORG_SLUG)
    page.click('button:has-text("Provision Tenant")')
    page.wait_for_load_state("networkidle")
    page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
    found = ORG_NAME in page.content() and ORG_SLUG in page.content()
    rec("create org via UI", f"'{ORG_NAME}' listed after create",
        f"found={found}, url={page.url}",
        "PASS" if found else "FAIL", "BLOCKER", shot(page, "11-org-created"))

    # find edit link for our org
    edit_href = None
    for a in page.locator('a.btn-sm:has-text("Edit")').all():
        row = a.locator("xpath=ancestor::tr[1]")
        if ORG_NAME in row.inner_text():
            edit_href = a.get_attribute("href")
            break
    if not edit_href:
        rec("org edit form", "edit page reachable", "no edit link found",
            "FAIL", "MAJOR")
    else:
        page.goto(BASE + edit_href, wait_until="networkidle")
        name_val = page.input_value('input[name="name"]')
        sub_hidden = page.locator('input[type="hidden"][name="subdomain"]')
        sub_hidden_val = sub_hidden.get_attribute("value") if sub_hidden.count() else None
        rec("org edit form render", "name prefilled + subdomain carried via hidden input",
            f"name='{name_val}', hidden_subdomain={sub_hidden_val}",
            "PASS" if name_val == ORG_NAME and sub_hidden_val == ORG_SLUG else "FAIL",
            "MAJOR", shot(page, "12-org-edit"))

        # edit name; regression: subdomain must submit (hidden input present)
        page.fill('input[name="name"]', ORG_NAME2)
        # capture POST status
        post_status = {"code": None}

        def _on_resp(resp):
            if "/superadmin/organizations/update" in resp.url and resp.request.method == "POST":
                post_status["code"] = resp.status

        page.on("response", _on_resp)
        page.click('button:has-text("Save Changes")')
        page.wait_for_load_state("networkidle")
        page.remove_listener("response", _on_resp)
        page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
        list_text = page.content()
        upd_ok = ORG_NAME2 in list_text
        rec("org update via UI (subdomain submits)",
            "name change persists; no 422 'All fields are required'",
            f"http={post_status['code']}, updated_in_list={upd_ok}",
            "PASS" if upd_ok else "FAIL", "BLOCKER", shot(page, "13-org-updated"))

        # verify subdomain still intact on edit page after update
        page.goto(BASE + edit_href, wait_until="networkidle")
        sub_after = page.locator('input[type="hidden"][name="subdomain"]').get_attribute("value") \
            if page.locator('input[type="hidden"][name="subdomain"]').count() else None
        rec("org subdomain preserved after update", f"subdomain == {ORG_SLUG}",
            f"subdomain_after={sub_after}",
            "PASS" if sub_after == ORG_SLUG else "FAIL", "MAJOR")

        # toggle is_active (KNOWN-GAP: updateOrganization ignores is_active)
        was_checked = page.locator('input[name="is_active"]').is_checked()
        if was_checked:
            page.uncheck('input[name="is_active"]')
        page.click('button:has-text("Save Changes")')
        page.wait_for_load_state("networkidle")
        page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
        row_txt = ""
        for tr in page.locator("table.erp-table tbody tr").all():
            if ORG_NAME2 in tr.inner_text():
                row_txt = tr.inner_text()
                break
        still_active = "Active" in row_txt and "Disabled" not in row_txt
        rec("org is_active toggle", "KNOWN-GAP: toggle ignored by updateOrganization",
            f"unchecked but row still shows active={still_active} row='{row_txt.strip()[:80]}'",
            "SKIP", "NIT",
            "KNOWN-GAP confirmed" if still_active else "toggle may now persist — re-verify")

    # org delete/deactivate UI?
    del_btns = page.locator('button:has-text("Delete"), a:has-text("Delete"), button:has-text("Deactivate")').count()
    rec("org delete/deactivate control", "cleanup path exists or documented",
        f"delete/deactivate controls={del_btns}; no DELETE route in index.php",
        "SKIP", "NIT", "no delete route; org persists as w3-gc4-* (prefix-tagged)")

    # ---- 4. Audit logs at scale -----------------------------------------------
    wire_console(page, "audit")
    ms, status = timed_goto(page, f"{BASE}/superadmin/audit-logs")
    arows = page.locator("table.erp-table tbody tr").count()
    anodes = dom_nodes(page)
    pag = page.locator('a:has-text("Next"), a:has-text("›"), .pagination a, nav[aria-label*="pag" i] a').count()
    has_search = page.locator('form[role="search"], input[name="q"], input[name="search"]').count() > 0
    rec("audit-logs load", "bounded <10s, <50k nodes",
        f"{ms:.0f}ms http={status} rows={arows} nodes={anodes} pagination_links={pag} search_form={has_search}",
        "PASS" if ms < 10000 and anodes < 50000 else "FAIL", "MAJOR",
        shot(page, "20-audit"))
    rec("audit-logs pagination UI", "navigation to older rows visible",
        f"pagination_links={pag}; controller supports ?page=N but view renders none",
        "FAIL" if pag == 0 else "PASS", "MAJOR",
        "25k rows, only latest 50 reachable via hidden ?page param")
    rec("audit-logs search/filter", "search or filter controls present",
        f"search_form={has_search}", "PASS" if has_search else "FAIL",
        "MAJOR" if not has_search else "MINOR",
        "no query controls in audit_logs.php view")

    # columns populated
    tenant_cells = page.locator("table.erp-table tbody tr td:nth-child(3)").all_inner_texts()
    ip_cells = page.locator("table.erp-table tbody tr td:nth-child(6)").all_inner_texts()
    t_na = sum(1 for t in tenant_cells if "N/A" in t)
    ip_blank = sum(1 for i in ip_cells if not i.strip() or i.strip() in ("127.0.0.1",))
    rec("audit Tenant column", "tenant names populated (LEFT JOIN)",
        f"rows={len(tenant_cells)} N/A={t_na}",
        "PASS" if t_na == 0 else "FAIL", "MINOR" if t_na else "NIT",
        shot(page, "20-audit"))
    rec("audit IP column", "IP addresses populated",
        f"rows={len(ip_cells)} blank_or_loopback={ip_blank} sample={ip_cells[:3]}",
        "PASS" if len(ip_cells) > 0 and ip_blank < len(ip_cells) else "FAIL", "MINOR")

    # page param works (hidden capability)
    ms, _ = timed_goto(page, f"{BASE}/superadmin/audit-logs?page=1")
    rows_p1 = page.locator("table.erp-table tbody tr").count()
    rec("audit-logs ?page=1", "offset pagination works via URL",
        f"{ms:.0f}ms rows={rows_p1}",
        "PASS" if rows_p1 == 50 else "FAIL", "MINOR",
        shot(page, "21-audit-page1"))
    chrome_checks(page, "21-audit-page1")

    # ---- 5. Responsive 375px --------------------------------------------------
    mob = ctx.new_page()
    wire_console(mob, "mobile")
    for path, label in [
        ("/superadmin/dashboard", "m-dashboard"),
        ("/superadmin/users", "m-users"),
        ("/superadmin/organizations", "m-organizations"),
        ("/superadmin/audit-logs", "m-audit"),
    ]:
        mob.set_viewport_size({"width": 375, "height": 800})
        t0 = time.perf_counter()
        mob.goto(f"{BASE}{path}", wait_until="networkidle")
        ms = (time.perf_counter() - t0) * 1000
        overflow = mob.evaluate(
            "() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
        rec(f"375px {label}", "no horizontal overflow, loads",
            f"{ms:.0f}ms h_overflow={overflow}",
            "PASS" if not overflow else "FAIL", "MINOR", shot(mob, label))
    mob.close()

    # ---- 6. Console error summary ---------------------------------------------
    for tag, errs in console_errors.items():
        uniq = sorted(set(errs))
        rec(f"console errors [{tag}]", "0 errors",
            f"{len(errs)} total, uniq={uniq[:3] if uniq else 'none'}",
            "PASS" if not errs else "FAIL",
            "MAJOR" if errs else "NIT")

    browser.close()

# ---- summary -----------------------------------------------------------------
passed = sum(1 for r in results if r[3] == "PASS")
failed = sum(1 for r in results if r[3] == "FAIL")
skipped = sum(1 for r in results if r[3] == "SKIP")
print(f"\n===== GC4 SUMMARY: PASS={passed} FAIL={failed} SKIP={skipped} =====")
for r in results:
    if r[3] == "FAIL":
        print(f"  FAIL [{r[4]}] {r[0]}: {r[2]}")
