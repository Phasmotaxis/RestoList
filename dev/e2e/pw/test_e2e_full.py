#!/usr/bin/env python3
"""Clean-room end-to-end verification for guest, FOH, admin, superadmin journeys and responsive checks."""

import os
import sys
import time
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE_URL", "http://localhost:8080")
PASSWORD = os.environ.get("E2E_PASSWORD", "DemoPass!2026")
ORG = "tenant-ember-001"
RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + str(detail) if detail else ""))


def check(name, cond, detail=""):
    record(name, cond, detail)
    return cond


def login(page, email):
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill('input[name="email"]', email)
    page.fill('input[name="password"]', PASSWORD)
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")


def csrf(page):
    return page.evaluate("document.querySelector('meta[name=\"csrf-token\"]')?.content || ''")


def api(page, method, path, payload=None):
    token = csrf(page)
    return page.evaluate(
        """async ({method, path, payload, token}) => {
            const opts = {method, headers: {'X-CSRF-Token': token, 'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json'},
                credentials: 'same-origin'};
            if (payload !== null) {
                opts.headers['Content-Type'] = 'application/json';
                opts.body = JSON.stringify(payload);
            }
            const r = await fetch(path, opts);
            const text = await r.text();
            let body = null;
            try { body = JSON.parse(text); } catch (e) { body = text.slice(0, 400); }
            return {status: r.status, body};
        }""",
        {"method": method, "path": path, "payload": payload, "token": token},
    )


def main():
    stamp = str(int(time.time()))
    future = (date.today() + timedelta(days=24)).isoformat()
    future2 = (date.today() + timedelta(days=25)).isoformat()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # ---------------- PUBLIC / GUEST ----------------
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(f"{BASE}/restaurants", wait_until="networkidle")
        check("public directory loads", "Ember" in page.content() or "ember-rye" in page.content())
        page.goto(f"{BASE}/restaurants?cuisine=Modern+Steakhouse", wait_until="networkidle")
        check("directory cuisine filter works", "Ember &amp; Rye" in page.content() or "Ember & Rye" in page.content())
        page.goto(f"{BASE}/restaurants/ember-rye", wait_until="networkidle")
        html = page.content()
        check("venue detail tabs present", all(x in html for x in ["Overview &amp; Menu", "Reserve a Table", "Reviews &amp; Waitlist"]))
        check("menu item rendered", "Charred Ribeye" in html)
        # Live availability API
        av = api(page, "GET", f"/discover/{ORG}/availability?date={future}")
        check("live availability API 200", av["status"] == 200, av["status"])

        # UI booking
        page.click('button[data-tab="reserve"]')
        page.fill("#b-email", f"e2e-guest-{stamp}@example.com")
        page.fill("#b-name", "E2E Guest")
        page.click("[data-party-picker-open]")
        check("party picker modal opens", page.locator("[data-party-picker-modal]").is_visible())
        page.click('[data-party-option="2"]')
        page.click("[data-party-done]")
        check("party picker updates hidden input", page.locator("#b-party").input_value() == "2")
        page.click("[data-date-picker-open]")
        check("date picker modal opens", page.locator("[data-date-picker-modal]").is_visible())
        for _ in range(3):
            if page.locator(f'[data-date-day="{future}"]').count():
                break
            page.click("[data-date-next]")
        page.click(f'[data-date-day="{future}"]')
        page.click("[data-date-done]")
        check("date picker updates hidden input", page.locator("#b-date").input_value() == future)
        page.click("[data-time-picker-open]")
        check("time picker modal opens", page.locator("[data-time-picker-modal]").is_visible())
        page.click('[data-picker-hour="18"]')
        page.click('[data-picker-minute="00"]')
        page.click("[data-time-picker-done]")
        check("time picker updates hidden input", page.locator("#b-time").input_value() == "18:00")
        table = page.locator('input[name="table_ids[]"]:not([disabled])').first
        table_id = table.get_attribute("value")
        table.check()
        email_guest = f"e2e-guest-{stamp}@example.com"
        with page.expect_response(lambda r: r.url.endswith("/bookings") and r.request.method == "POST") as resp_info:
            page.click('#booking-form button[type="submit"]')
        resp = resp_info.value
        check("guest booking POST 2xx", 200 <= resp.status < 300, f"{resp.status}")
        try:
            page.wait_for_url("**/bookings/**", timeout=8000)
        except Exception:
            pass
        page.wait_for_load_state("networkidle")
        ref = None
        if "/bookings/" in page.url and "/bookings/new" not in page.url:
            ref = page.url.rstrip("/").split("/bookings/")[-1].split("?")[0]
        check("booking confirmation page shows reference", bool(ref), page.url)
        if not ref:
            record("guest flow aborted", False, "no booking reference")
        else:
            cx = page.content()
            check("confirmation displays reference", ref in cx, ref)
            # lookup via API with ref
            lk = api(page, "POST", "/bookings/lookup", {"email": email_guest, "id": ref})
            check("guest lookup finds booking", lk["status"] == 200, f"{lk['status']} {str(lk['body'])[:160]}")
            # reschedule to future2
            rs = api(page, "POST", f"/bookings/{ref}/reschedule", {"email": email_guest, "date": future2, "time": "19:15", "party_size": 2})
            check("guest reschedule 200", rs["status"] == 200, f"{rs['status']} {str(rs['body'])[:200]}")
            # reschedule beyond advance window (45 days > 30)
            too_far = (date.today() + timedelta(days=45)).isoformat()
            rs_far = api(page, "POST", f"/bookings/{ref}/reschedule", {"email": email_guest, "date": too_far, "time": "19:15", "party_size": 2})
            check("reschedule beyond advance window rejected 422", rs_far["status"] == 422, rs_far["status"])
            # cancel
            cc = api(page, "POST", f"/bookings/{ref}/cancel", {"email": email_guest})
            check("guest cancel 200", cc["status"] == 200, f"{cc['status']} {str(cc['body'])[:160]}")
            # double cancel rejected
            cc2 = api(page, "POST", f"/bookings/{ref}/cancel", {"email": email_guest})
            check("double cancel rejected 4xx", 400 <= cc2["status"] < 500, cc2["status"])
            # capacity violation: party 99
            bad = api(page, "POST", "/bookings", {"restaurant_id": ORG, "customer_email": email_guest, "party_size": 99, "date": future, "time": "12:00"})
            check("over-capacity booking rejected 422", bad["status"] == 422, f"{bad['status']} {str(bad['body'])[:160]}")
            # table 1 cap 2 with party 4 explicit
            badt = api(page, "POST", "/bookings", {"restaurant_id": ORG, "customer_email": email_guest, "party_size": 4, "date": future, "time": "14:30", "table_ids": ["tbl-ember-rye-1"]})
            check("party exceeding table capacity rejected 422", badt["status"] == 422, f"{badt['status']} {str(badt['body'])[:160]}")

        # Waitlist join API and position
        wl = api(page, "POST", f"/waitlist/{ORG}/join", {"customer_email": f"e2e-wl-{stamp}@example.com", "party_size": 4, "preferred_zone": ""})
        check("guest waitlist join 201", wl["status"] == 201, f"{wl['status']} {str(wl['body'])[:160]}")
        wl_id = wl["body"].get("id") if wl["status"] == 201 else None
        if wl_id:
            pos = api(page, "GET", f"/waitlist/{wl_id}/position")
            check("waitlist position 200", pos["status"] == 200, pos["status"])

        # Review submit
        rev_submit = api(page, "POST", f"/discover/{ORG}/reviews", {"org_id": ORG, "rating": 5, "comment": f"e2e review {stamp} great food and service", "customer_email": f"e2e-rev-{stamp}@example.com"})
        check("review submit 201", rev_submit["status"] == 201, f"{rev_submit['status']} {str(rev_submit['body'])[:160]}")
        ctx.close()

        # ---------------- FOH ----------------
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        login(page, "foh@panlasangpinoy.ph")
        check("FOH lands on floor board", "/admin/tables" in page.url, page.url)
        nav = page.content()
        check("FOH nav hides staff/settings", "/admin/staff" not in nav and "/admin/settings" not in nav)
        # transitions on D2 table free
        tstat = api(page, "POST", "/admin/tables/tbl-ember-rye-2/status", {"status": "occupied"})
        check("floor occupied transition 200", tstat["status"] == 200, f"{tstat['status']} {str(tstat['body'])[:160]}")
        tstat = api(page, "POST", "/admin/tables/tbl-ember-rye-2/status", {"status": "cleaning"})
        check("floor cleaning transition 200", tstat["status"] == 200, tstat["status"])
        tstat = api(page, "POST", "/admin/tables/tbl-ember-rye-2/status", {"status": "available"})
        check("floor available transition 200", tstat["status"] == 200, tstat["status"])
        # FOH 403 on admin-only routes
        r403 = api(page, "GET", "/admin/settings")
        check("FOH settings page blocked/redirect", r403["status"] in (302, 403) or "<form" not in str(r403["body"]), r403["status"])
        page.goto(f"{BASE}/admin/settings", wait_until="networkidle")
        check("FOH settings rendered 403", "403" in page.content() or "Forbidden" in page.content(), page.url)
        page.goto(f"{BASE}/admin/tables", wait_until="networkidle")
        # floor walk-in guest assignment + cleaning cycle
        assign = api(page, "POST", "/admin/tables/tbl-ember-rye-3/assign", {"guest_name": "E2E Walkin", "guest_email": f"e2e-walkin-{stamp}@example.com", "party_size": 2})
        check("floor walk-in guest assignment 200", assign["status"] == 200, f"{assign['status']} {str(assign['body'])[:160]}")
        walkin_id = assign["body"].get("reservation_id") if isinstance(assign["body"], dict) else None
        if walkin_id:
            api(page, "POST", f"/admin/reservations/{walkin_id}/complete", {})
        api(page, "POST", "/admin/tables/tbl-ember-rye-3/status", {"status": "cleaning"})
        t3free = api(page, "POST", "/admin/tables/tbl-ember-rye-3/status", {"status": "available"})
        check("floor cleanup returns available", t3free["status"] == 200, t3free["status"])
        # FOH reservation create + confirm -> seat -> complete
        foh_date = (date.today() + timedelta(days=26)).isoformat()
        newres = api(page, "POST", f"/admin/restaurants/{ORG}/reservations", {
            "customer_email": f"e2e-foh-{stamp}@example.com", "customer_name": "E2E FOH", "party_size": 4,
            "date": foh_date, "time": "13:00", "table_ids": ["tbl-ember-rye-4"], "notes": "e2e"})
        check("FOH create reservation 2xx", 200 <= newres["status"] < 300, f"{newres['status']} {str(newres['body'])[:200]}")
        rid = newres["body"].get("id") if isinstance(newres["body"], dict) else None
        if rid:
            c = api(page, "POST", f"/admin/reservations/{rid}/confirm", {})
            check("FOH confirm reservation", 200 <= c["status"] < 300, f"{c['status']} {str(c['body'])[:120]}")
            s = api(page, "POST", f"/admin/reservations/{rid}/seat", {})
            check("FOH seat reservation", 200 <= s["status"] < 300, f"{s['status']} {str(s['body'])[:120]}")
            done = api(page, "POST", f"/admin/reservations/{rid}/complete", {})
            check("FOH complete reservation", 200 <= done["status"] < 300, f"{done['status']} {str(done['body'])[:120]}")
        # waitlist notify if created
        if wl_id:
            n = api(page, "POST", f"/admin/waitlist/{wl_id}/notify", {})
            check("FOH notify waitlist", 200 <= n["status"] < 300, f"{n['status']} {str(n['body'])[:120]}")
        ctx.close()

        # ---------------- ADMIN ----------------
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        login(page, "admin@panlasangpinoy.ph")
        check("admin lands dashboard", "/admin/dashboard" in page.url, page.url)
        # menu CRUD
        mi = api(page, "POST", "/admin/menu", {"name": f"E2E Dish {stamp}", "description": "E2E test dish", "price": 199, "category": "Mains", "dietary_tags": "vegetarian", "allergen_tags": "none"})
        check("menu create 201", mi["status"] == 201, f"{mi['status']} {str(mi['body'])[:160]}")
        item_id = mi["body"].get("id") if isinstance(mi["body"], dict) else None
        if item_id:
            mu = api(page, "POST", f"/admin/menu/{item_id}/update", {"name": f"E2E Dish Upd {stamp}", "description": "Updated desc", "price": 249, "category": "Mains", "dietary_tags": "", "allergen_tags": "none"})
            check("menu update 200", mu["status"] == 200, f"{mu['status']} {str(mu['body'])[:120]}")
            t86 = api(page, "POST", f"/admin/menu/{item_id}/toggle-86", {"reason": "e2e sold out"})
            check("menu toggle 86 200", t86["status"] == 200, f"{t86['status']} {str(t86['body'])[:120]}")
            delm = api(page, "POST", f"/admin/menu/{item_id}/delete", {})
            check("menu delete 200", delm["status"] == 200, f"{delm['status']} {str(delm['body'])[:120]}")
        # staff invite / role / revoke
        inv = api(page, "POST", f"/admin/restaurants/{ORG}/staff/invite", {"email": f"e2e-staff-{stamp}@example.com", "role_mask": 8})
        check("staff invite 201", inv["status"] == 201, f"{inv['status']} {str(inv['body'])[:160]}")
        # update role of existing kitchen? don't mutate seed permanently; create user then update
        cu = api(page, "POST", "/admin/users", {"email": f"e2e-user-{stamp}@example.com", "first_name": "E2E", "last_name": "Staff", "password": "DemoPass!2026", "role_mask": 4})
        check("admin create user 201", cu["status"] == 201, f"{cu['status']} {str(cu['body'])[:160]}")
        uid = cu["body"].get("user_id") if isinstance(cu["body"], dict) else None
        if uid:
            rl = api(page, "POST", f"/admin/restaurants/{ORG}/staff/{uid}/role", {"role_mask": 16})
            check("staff role update 200", rl["status"] == 200, f"{rl['status']} {str(rl['body'])[:120]}")
            rvc = api(page, "POST", f"/admin/restaurants/{ORG}/staff/{uid}/revoke", {})
            check("staff revoke 200", rvc["status"] == 200, f"{rvc['status']} {str(rvc['body'])[:120]}")
            # cleanup user via admin delete
            du = api(page, "POST", "/admin/users/delete", {"id": uid, "confirm": 1})
            check("admin delete user 200/302", du["status"] in (200, 302), f"{du['status']} {str(du['body'])[:120]}")
        cu2 = api(page, "POST", "/admin/users", {"email": f"e2e-sa-user-{stamp}@example.com", "first_name": "E2E", "last_name": "Platform", "password": "DemoPass!2026", "role_mask": 4})
        uid2 = cu2["body"].get("user_id") if isinstance(cu2["body"], dict) else None
        check("admin create second user for superadmin test 201", cu2["status"] == 201 and bool(uid2), cu2["status"])
        # review approve
        if rev_submit["status"] == 201 and isinstance(rev_submit["body"], dict) and rev_submit["body"].get("id"):
            rev_id = rev_submit["body"]["id"]
            ap = api(page, "POST", f"/admin/reviews/{rev_id}/approve", {})
            check("admin approve review", 200 <= ap["status"] < 300, f"{ap['status']} {str(ap['body'])[:120]}")
        else:
            # fetch pending reviews list via page
            page.goto(f"{BASE}/admin/reviews", wait_until="networkidle")
            check("admin reviews page 200", "Review" in page.content())
        # waitlist promote
        if wl_id:
            pr = api(page, "POST", f"/admin/waitlist/{wl_id}/promote", {"date": future2, "time": "20:00"})
            check("admin promote waitlist 2xx/409", pr["status"] in (200, 201, 302, 409), f"{pr['status']} {str(pr['body'])[:160]}")
        # CSV export
        csvr = api(page, "GET", "/admin/reservations/export")
        check("reservations CSV export 200", csvr["status"] == 200, csvr["status"])
        body_txt = str(csvr["body"])
        check("CSV export content has header", "status" in body_txt.lower() or "reference" in body_txt.lower(), body_txt[:80])
        # settings enforcement: advance days -> 7 then far booking 20d rejected, then restore 30
        sp = api(page, "POST", "/admin/settings/platform", {"advance_booking_days": 7, "cancellation_cutoff_hours": 2, "auto_confirm": 0, "maintenance_mode": 0})
        check("settings update accepted", sp["status"] in (200, 302), sp["status"])
        page.goto(f"{BASE}/restaurants/ember-rye", wait_until="networkidle")
        far = (date.today() + timedelta(days=20)).isoformat()
        bf = api(page, "POST", "/bookings", {"restaurant_id": ORG, "customer_email": f"e2e-adv-{stamp}@example.com", "party_size": 2, "date": far, "time": "12:00"})
        check("advanceBookingDays enforced 422", bf["status"] == 422, f"{bf['status']} {str(bf['body'])[:160]}")
        # maintenance mode blocks public booking
        api(page, "POST", "/admin/settings/platform", {"advance_booking_days": 30, "cancellation_cutoff_hours": 2, "auto_confirm": 0, "maintenance_mode": 1})
        page.goto(f"{BASE}/restaurants/ember-rye", wait_until="networkidle")
        bm = api(page, "POST", "/bookings", {"restaurant_id": ORG, "customer_email": f"e2e-maint-{stamp}@example.com", "party_size": 2, "date": future, "time": "15:00"})
        check("maintenanceMode blocks booking", bm["status"] in (423, 503, 422) or "maintenance" in str(bm["body"]).lower(), f"{bm['status']} {str(bm['body'])[:160]}")
        page.goto(f"{BASE}/admin/dashboard", wait_until="networkidle")
        check("admin console accessible in maintenance", "/admin/dashboard" in page.url and "403" not in page.title())
        # restore
        api(page, "POST", "/admin/settings/platform", {"advance_booking_days": 30, "cancellation_cutoff_hours": 2, "auto_confirm": 0, "maintenance_mode": 0})
        # venue switch (multi-venue admin?) admin only ember; test endpoint response non-5xx
        sw = api(page, "POST", "/admin/switch-venue", {"org_id": "tenant-ember-001"})
        check("venue switch succeeds", sw["status"] in (200, 302), sw["status"])
        ctx.close()

        # ---------------- SUPERADMIN ----------------
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        login(page, "superadmin@panlasangpinoy.ph")
        check("superadmin lands dashboard", "/superadmin/dashboard" in page.url, page.url)
        sub = f"e2e-venue-{stamp}"
        oc = api(page, "POST", "/superadmin/organizations", {"name": f"E2E Venue {stamp}", "subdomain": sub, "cuisine": "Fusion", "location": "Manila"})
        created_tid = oc["body"].get("id") if isinstance(oc["body"], dict) else None
        check("superadmin create venue 201", oc["status"] == 201 and bool(created_tid), f"{oc['status']} {str(oc['body'])[:160]}")
        page.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
        html = page.content()
        check("new venue appears in list", f"E2E Venue {stamp}" in html)
        if created_tid:
            up = api(page, "POST", "/superadmin/organizations/update", {"id": created_tid, "name": f"E2E Venue {stamp}", "subdomain": sub, "cuisine": "Fusion", "location": "Manila", "is_active": 0, "is_listed": 0})
            check("superadmin suspend venue 200", up["status"] == 200 and up["body"].get("is_active") == 0, f"{up['status']} {str(up['body'])[:120]}")
        # admin user management
        if uid2:
            uu = api(page, "POST", "/superadmin/users/update", {"id": uid2, "role_mask": 2, "tenant_id": ORG, "first_name": "E2E", "last_name": "Promoted"})
            check("superadmin update user role 2xx", uu["status"] in (200, 302), f"{uu['status']} {str(uu['body'])[:120]}")
            ud = api(page, "POST", "/superadmin/users/delete", {"id": uid2})
            check("superadmin delete user 2xx", ud["status"] in (200, 302), f"{ud['status']} {str(ud['body'])[:120]}")
        # audit logs + export
        page.goto(f"{BASE}/superadmin/audit-logs", wait_until="networkidle")
        check("audit log page renders", "Audit" in page.content())
        ex = api(page, "GET", "/superadmin/audit-logs/export")
        check("audit CSV export 200", ex["status"] == 200 and "action" in str(ex["body"]).lower(), f"{ex['status']} {str(ex['body'])[:100]}")
        # responsive admin & superadmin sweep
        for vp, w, h in [("desktop", 1440, 900), ("tablet", 768, 1024), ("mobile", 390, 844)]:
            rctx = browser.new_context(viewport={"width": w, "height": h})
            rpage = rctx.new_page()
            login(rpage, "superadmin@panlasangpinoy.ph")
            errs = []
            rpage.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            rpage.on("response", lambda r: errs.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
            for r in ["/superadmin/dashboard", "/superadmin/organizations", "/superadmin/users", "/superadmin/audit-logs"]:
                rpage.goto(f"{BASE}{r}", wait_until="networkidle")
                ov = rpage.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                broken = rpage.evaluate("Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).length")
                check(f"superadmin responsive {vp} {r}", not ov and not errs and broken == 0, f"ov={ov} broken={broken} errs={errs[:2]}")
            rctx.close()
        ctx.close()
        # admin responsive sweep
        for vp, w, h in [("desktop", 1440, 900), ("tablet", 768, 1024), ("mobile", 390, 844)]:
            rctx = browser.new_context(viewport={"width": w, "height": h})
            rpage = rctx.new_page()
            errs = []
            rpage.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            rpage.on("response", lambda r: errs.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
            login(rpage, "admin@panlasangpinoy.ph")
            for r in ["/admin/dashboard", "/admin/tables", "/admin/reservations", "/admin/waitlist", "/admin/menu", "/admin/staff", "/admin/reviews", "/admin/settings"]:
                rpage.goto(f"{BASE}{r}", wait_until="networkidle")
                ov = rpage.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                broken = rpage.evaluate("Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).length")
                check(f"admin responsive {vp} {r}", not ov and not errs and broken == 0, f"ov={ov} broken={broken} errs={errs[:2]}")
            rctx.close()

        # ---------------- RESPONSIVE SWEEP ----------------
        routes = ["/", "/restaurants", "/restaurants/ember-rye", "/login"]
        for vp, w, h in [("desktop", 1440, 900), ("tablet", 768, 1024), ("mobile", 390, 844)]:
            ctx = browser.new_context(viewport={"width": w, "height": h})
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("response", lambda r: errs.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
            for r in routes:
                page.goto(f"{BASE}{r}", wait_until="networkidle")
                ov = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                broken = page.evaluate("Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).length")
                check(f"responsive {vp} {r} no overflow/errors", not ov and not errs and broken == 0, f"ov={ov} broken={broken} errs={errs[:2]}")
            ctx.close()
        browser.close()

    passed = sum(1 for _, ok, _ in RESULTS if ok)
    failed = len(RESULTS) - passed
    print(f"\nSUMMARY PASS={passed} FAIL={failed} TOTAL={len(RESULTS)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
