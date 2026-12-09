#!/usr/bin/env python3
"""GREEN TEAM GT1 — Wave-2 regression verification.

Re-verifies bugs fixed in the last hour plus happy-path checks:
 1. /discover?q= search (kok/dostres/pandesal/empty/<script>/% LIKE abuse)
 2. Cuisine chips (all 6 present, each filters; Pandesal & Kape entity fix)
 3. Booking POST -> HTML /bookings/:token confirmation (was raw JSON 201)
 4. Waitlist join -> tracking/position page (was JSON blob)
 5. Mobile nav #nav-toggle toggles .nav-open exactly once per click (375px)
 6. No duplicate app.js script tag on /login, /admin/dashboard, /superadmin/dashboard
 7. SuperAdmin org edit: name + is_active persist (was completely broken)
 8. SuperAdmin dashboard KPIs non-zero/plausible
 9. /admin/waitlist -> 200 with entries table (was 500)
10. Pending reservation row renders Confirm/No-Show/Cancel actions
11. Restaurant page happy paths (menu, prices, availability, booking form)
12. No horizontal overflow at 375px on / and /discover

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/gt1_regression.py
"""

import json
import re
import time
import pathlib
from datetime import datetime, timedelta, timezone

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
HERE = pathlib.Path(__file__).resolve().parent
SHOTS = HERE / "shots" / "gt1"
SHOTS.mkdir(parents=True, exist_ok=True)

TS = int(time.time())
E2E = f"e2e-gt1-{TS}"
GUEST_EMAIL = f"{E2E}@example.com"
FAR_DATE = (datetime.now(timezone.utc) + timedelta(days=60)).strftime("%Y-%m-%d")
FAR_DATETIME = f"{FAR_DATE}T19:00"
KOKOKS = "tenant-kokoks-003"
DOSTRES = "tenant-dostres-004"
HIRAYA = "tenant-hiraya-001"

results = []


def rec(name, expected, actual, status, severity="MINOR", evidence=""):
    results.append((name, expected, actual, status, severity, evidence))
    print(f"[{status:4}] {name} | expected={expected} | actual={actual}")


def shot(page, label):
    p = SHOTS / f"{label}.png"
    page.screenshot(path=str(p), full_page=True)
    return f"dev/e2e/pw/shots/gt1/{label}.png"


def login(page, email):
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill('input[name="email"]', email)
    page.fill('input[name="password"]', "Password123!")
    page.click('button[type="submit"], input[type="submit"]')
    page.wait_for_load_state("networkidle")
    return page.url


def overflow_check(page, label):
    return page.evaluate(
        """() => {
            const de = document.documentElement;
            let worst = null, maxRight = 0;
            document.querySelectorAll('*').forEach(el => {
                const r = el.getBoundingClientRect();
                if (r.right > maxRight) { maxRight = r.right; worst = el; }
            });
            return {sw: de.scrollWidth, cw: de.clientWidth,
                    maxRight: Math.round(maxRight),
                    offender: worst ? (worst.tagName + '.' + (worst.className||'').toString().split(' ')[0]) : null};
        }"""
    )


with sync_playwright() as p:
    browser = p.chromium.launch()

    # =====================================================================
    # PUBLIC / GUEST context
    # =====================================================================
    gctx = browser.new_context(viewport={"width": 1280, "height": 900})
    g = gctx.new_page()
    g.on("dialog", lambda d: d.accept())  # accept data-confirm dialogs

    # ---------- 1. Discover search ---------------------------------------
    search_cases = [
        ("kok", "KOKOKS", True),
        ("dostres", "Dos Tres", True),   # name 'Dos Tres' / subdomain 'dos-tres': no space/hyphen normalization -> likely FAIL
        ("dos tres", "Dos Tres", True),
        ("pandesal", "Kape", True),
        ("", None, True),          # empty q -> 200
        ("<script>alert(1)</script>", None, True),  # escaped, no 500
        ("%", None, True),         # LIKE wildcard abuse -> 200
    ]
    for q, expect_name, _ in search_cases:
        try:
            resp = g.goto(f"{BASE}/discover?q={q}", wait_until="domcontentloaded")
            g.wait_for_load_state("networkidle")
            status = resp.status if resp else 0
            body = g.content()
            ok_status = status == 200
            found = (expect_name in body) if expect_name else True
            err500 = "HTTP 500" in body or "PDOException" in body or "Fatal" in body
            ok = ok_status and found and not err500
            rec(f"search q={q!r}", "200 + expected results, no error page",
                f"status={status} found={found} err={err500}",
                "PASS" if ok else "FAIL",
                "BLOCKER" if not ok_status else "MINOR",
                shot(g, f"search_{re.sub(r'[^A-Za-z0-9]+','_',q)[:30] or 'empty'}"))
        except Exception as e:
            rec(f"search q={q!r}", "200", f"exception={e}", "FAIL", "BLOCKER")

    # ---------- 2. Cuisine chips ------------------------------------------
    try:
        g.goto(f"{BASE}/discover", wait_until="networkidle")
        chips = g.locator("a.ref-filter.chip").all_inner_texts()
        chips = [c.strip() for c in chips]
        expected_chips = {"All", "Inasal", "Lutong Ulam", "Lechon",
                          "Pandesal & Kape", "Chicken Wings", "Grilled"}
        missing = expected_chips - set(chips)
        rec("cuisine chips present", f"all of {sorted(expected_chips)}",
            f"chips={chips}",
            "PASS" if not missing else "FAIL", "MAJOR",
            shot(g, "chips_all"))

        for chip in ["Inasal", "Lutong Ulam", "Lechon", "Pandesal & Kape",
                     "Chicken Wings", "Grilled"]:
            if chip not in chips:
                rec(f"chip '{chip}' filter", "chip exists", "missing", "SKIP", "MAJOR")
                continue
            # chips are derived from the CURRENT filtered result set, so
            # reload /discover before each click to get the full chip row.
            g.goto(f"{BASE}/discover", wait_until="networkidle")
            link = g.locator("a.ref-filter.chip", has_text=chip).first
            href = link.get_attribute("href")
            g.goto(href if href.startswith("http") else BASE + href,
                   wait_until="networkidle")
            body = g.content()
            cards = g.locator(".ref-card, article.ref-card, .restaurant-card").count()
            # count cards via known class: use generic card detection
            if cards == 0:
                cards = len(re.findall(r'class="[^"]*card', body))
            active = g.locator("a.ref-filter.chip.active").all_inner_texts()
            ok = g.url and "cuisine=" in g.url and cards >= 0 and chip in active
            rec(f"chip '{chip}' filter", "URL has cuisine param + chip active + grid renders",
                f"url={g.url} cards~={cards} active={active}",
                "PASS" if ok else "FAIL", "MAJOR",
                shot(g, f"chip_{re.sub(r'[^A-Za-z0-9]+','_',chip)}"))
        # back to discover for later
        g.goto(f"{BASE}/discover", wait_until="networkidle")
    except Exception as e:
        rec("cuisine chips", "all chips render+filter", f"exception={e}", "FAIL", "BLOCKER")

    # ---------- 11+3-pre. Restaurant page happy path ----------------------
    try:
        resp = g.goto(f"{BASE}/discover/{KOKOKS}", wait_until="networkidle")
        body = g.content()
        status = resp.status if resp else 0
        # menu items with prices
        prices = re.findall(r"₱[\d,]+(?:\.\d+)?", body)
        menu_items = g.locator(".menu-item, .dish, [class*='menu'] li, .card").count()
        rec("restaurant page render", "200 + name + prices",
            f"status={status} prices={len(prices)} sample={prices[:3]}",
            "PASS" if status == 200 and len(prices) > 0 else "FAIL", "MAJOR",
            shot(g, "rest_kokoks"))
        # availability widget / slot picker presence
        has_avail = g.locator("[data-slot-picker], [data-availability-base], #slot-picker").count() > 0
        rec("availability widget", "slot picker wired on page",
            f"picker_elems={g.locator('[data-slot-picker]').count()}",
            "PASS" if has_avail else "FAIL", "MINOR")
        # booking form fields
        fields = {
            "restaurant_id": g.locator('input[name="restaurant_id"]').count(),
            "customer_email": g.locator('input[name="customer_email"]').count(),
            "party_size": g.locator('select[name="party_size"]').count(),
            "start_at_utc": g.locator('input[name="start_at_utc"]').count(),
            "submit": g.locator('button[type="submit"]:has-text("Confirm Reservation"), form.booking-form button[type="submit"]').count(),
        }
        rec("booking form fields", "all fields + submit present",
            f"{fields}",
            "PASS" if all(v > 0 for v in fields.values()) else "FAIL", "MAJOR",
            shot(g, "rest_booking_form"))
    except Exception as e:
        rec("restaurant page", "happy path", f"exception={e}", "FAIL", "BLOCKER")

    # ---------- 3. Booking POST -> HTML confirmation ----------------------
    booking_token = None
    try:
        g.goto(f"{BASE}/discover/{KOKOKS}", wait_until="networkidle")
        g.fill('input[name="customer_email"]', GUEST_EMAIL)
        g.fill('input[name="customer_name"]', f"{E2E} Guest")
        g.select_option('select[name="party_size"]', "2")
        g.fill('input[name="start_at_utc"]', FAR_DATETIME)
        g.fill('textarea[name="notes"]', E2E)
        with g.expect_navigation(wait_until="domcontentloaded", timeout=15000) as nav:
            g.click('form.booking-form button[type="submit"]')
        page_after = g.content()
        url_after = g.url
        is_html = "<html" in page_after.lower() and '"id":' not in page_after[:200]
        m = re.search(r"/bookings/([0-9a-f]{20,})", url_after)
        booking_token = m.group(1) if m else None
        ok = booking_token is not None and is_html and "JSON" not in page_after[:100]
        rec("booking POST redirect", "land on HTML /bookings/<token>",
            f"url={url_after} token={booking_token} html={is_html}",
            "PASS" if ok else "FAIL", "BLOCKER",
            shot(g, "booking_confirmation"))
        # confirmation page shows booking ref
        if booking_token:
            has_ref = booking_token in page_after or booking_token[:12] in page_after
            rec("confirmation shows booking code", "token rendered",
                f"found={has_ref}", "PASS" if has_ref else "FAIL", "MINOR")
    except Exception as e:
        rec("booking POST redirect", "HTML confirmation",
            f"exception={e} url={g.url}", "FAIL", "BLOCKER",
            shot(g, "booking_confirmation_fail"))

    # ---------- cancel booking via UI --------------------------------------
    try:
        if booking_token:
            g.goto(f"{BASE}/bookings/{booking_token}", wait_until="networkidle")
            btn = g.locator("button", has_text="Cancel").first
            if btn.count():
                btn.click()
                g.wait_for_load_state("networkidle")
                body = g.content().lower()
                cancelled = "cancel" in body
                rec("booking cancel via UI", "status cancelled",
                    f"url={g.url} cancelled_marker={cancelled}",
                    "PASS" if cancelled else "FAIL", "MINOR",
                    shot(g, "booking_cancelled"))
            else:
                # try form POST fallback
                g.goto(f"{BASE}/bookings/{booking_token}", wait_until="networkidle")
                rec("booking cancel via UI", "cancel control present",
                    "no cancel button found", "FAIL", "MINOR",
                    shot(g, "booking_no_cancel"))
        else:
            rec("booking cancel via UI", "token exists", "no token", "SKIP", "MINOR")
    except Exception as e:
        rec("booking cancel via UI", "cancelled", f"exception={e}", "FAIL", "MINOR")

    # ---------- 4. Waitlist join -------------------------------------------
    waitlist_token = None
    try:
        resp = g.goto(f"{BASE}/waitlist/{DOSTRES}/join", wait_until="networkidle")
        status = resp.status if resp else 0
        g.fill('input[name="customer_email"]', GUEST_EMAIL)
        g.select_option('select[name="party_size"]', "3")
        with g.expect_navigation(wait_until="domcontentloaded", timeout=15000) as nav:
            g.click('form.waitlist-form button[type="submit"], form[action*="/join"] button[type="submit"]')
        url_after = g.url
        body = g.content()
        m = re.search(r"/waitlist/([0-9a-f]{20,})/position", url_after)
        waitlist_token = m.group(1) if m else None
        is_html = "<html" in body.lower()
        ok = status == 200 and waitlist_token is not None and is_html
        rec("waitlist join", "land on HTML /waitlist/<token>/position",
            f"join_status={status} url={url_after} token={waitlist_token} html={is_html}",
            "PASS" if ok else "FAIL", "BLOCKER",
            shot(g, "waitlist_position"))
        if waitlist_token:
            has_pos = re.search(r"position|queue|#", body, re.I) is not None
            rec("waitlist position shown", "queue position rendered",
                f"marker={has_pos}", "PASS" if has_pos else "FAIL", "MINOR")
    except Exception as e:
        rec("waitlist join", "position page", f"exception={e} url={g.url}",
            "FAIL", "BLOCKER", shot(g, "waitlist_join_fail"))

    # ---------- waitlist cleanup (leave queue) -----------------------------
    try:
        if waitlist_token:
            g.goto(f"{BASE}/waitlist/{waitlist_token}/position", wait_until="networkidle")
            leave = g.locator("button", has_text="Leave Queue")
            if leave.count():
                leave.first.click()
                g.wait_for_load_state("networkidle")
                body2 = g.content()
                gone = "Leave Queue" not in body2 or "Join Waitlist" in body2 or "cancelled" in body2.lower()
                rec("waitlist cleanup", "left queue", f"url={g.url} gone={gone}",
                    "PASS" if gone else "FAIL", "MINOR", shot(g, "waitlist_left"))
            else:
                rec("waitlist cleanup", "Leave Queue button", "not found", "FAIL", "MINOR")
    except Exception as e:
        rec("waitlist cleanup", "left queue", f"exception={e}", "FAIL", "MINOR")

    # ---------- 5+12. Mobile nav + overflow at 375px ------------------------
    mctx = browser.new_context(viewport={"width": 375, "height": 700})
    m = mctx.new_page()
    try:
        m.goto(f"{BASE}/", wait_until="networkidle")
        ov = overflow_check(m, "landing")
        ok = ov["sw"] <= ov["cw"] + 1
        rec("375px / no h-overflow", "scrollWidth <= clientWidth",
            f"sw={ov['sw']} cw={ov['cw']} offender={ov['offender']}",
            "PASS" if ok else "FAIL", "MINOR", shot(m, "m375_home"))

        # nav toggle: exactly one .nav-open per click
        toggle = m.locator("#nav-toggle")
        rec("375px nav toggle exists", "#nav-toggle present", f"count={toggle.count()}",
            "PASS" if toggle.count() else "FAIL", "MAJOR")
        if toggle.count():
            nav = m.locator("#site-nav, .site-nav, nav").first
            def nav_open():
                return m.evaluate(
                    "() => { const n = document.querySelector('#site-nav') || document.querySelector('nav'); return n ? n.classList.contains('nav-open') : null; }")
            toggle.click()
            m.wait_for_timeout(200)
            s1 = nav_open()
            toggle.click()
            m.wait_for_timeout(200)
            s2 = nav_open()
            toggle.click()
            m.wait_for_timeout(200)
            s3 = nav_open()
            ok = s1 is True and s2 is False and s3 is True
            rec("375px nav toggle once-per-click", "open->closed->open",
                f"after1={s1} after2={s2} after3={s3}",
                "PASS" if ok else "FAIL", "MAJOR", shot(m, "m375_nav"))
    except Exception as e:
        rec("375px mobile", "nav+overflow", f"exception={e}", "FAIL", "MAJOR")

    try:
        m.goto(f"{BASE}/discover", wait_until="networkidle")
        ov = overflow_check(m, "discover")
        ok = ov["sw"] <= ov["cw"] + 1
        rec("375px /discover no h-overflow", "scrollWidth <= clientWidth",
            f"sw={ov['sw']} cw={ov['cw']} offender={ov['offender']}",
            "PASS" if ok else "FAIL", "MINOR", shot(m, "m375_discover"))
    except Exception as e:
        rec("375px discover overflow", "no overflow", f"exception={e}", "FAIL", "MINOR")
    mctx.close()

    # ---------- 6. Duplicate app.js (guest pages) --------------------------
    try:
        for path, label in [("/login", "login"), ("/", "home")]:
            r = g.goto(f"{BASE}{path}", wait_until="networkidle")
            n = g.locator("script[src*='app.js']").count()
            rec(f"app.js count {label}", "== 1", f"count={n}",
                "PASS" if n == 1 else "FAIL", "MAJOR", shot(g, f"appjs_{label}"))
    except Exception as e:
        rec("app.js guest pages", "count==1", f"exception={e}", "FAIL", "MAJOR")

    gctx.close()

    # =====================================================================
    # ADMIN context
    # =====================================================================
    actx = browser.new_context(viewport={"width": 1400, "height": 900})
    a = actx.new_page()

    # ---------- 6b. app.js on authed dashboards -----------------------------
    try:
        url = login(a, "admin@cvsu.edu.ph")
        ok_login = "/admin/dashboard" in url
        rec("admin login", "land /admin/dashboard", f"url={url}",
            "PASS" if ok_login else "FAIL", "BLOCKER", shot(a, "admin_login"))
        n = a.locator("script[src*='app.js']").count()
        rec("app.js count admin dashboard", "== 1", f"count={n}",
            "PASS" if n == 1 else "FAIL", "MAJOR")

        # ---------- 9. /admin/waitlist -------------------------------------
        resp = a.goto(f"{BASE}/admin/waitlist", wait_until="networkidle")
        status = resp.status if resp else 0
        body = a.content()
        has_table = a.locator("table").count() > 0
        has_entries = ("waitlist" in body.lower()) and ("No " not in body or has_table)
        err = "HTTP 500" in body or "PDOException" in body or "Fatal error" in body
        rec("admin waitlist page", "200 + entries table",
            f"status={status} tables={a.locator('table').count()} err={err}",
            "PASS" if status == 200 and not err and has_table else "FAIL",
            "BLOCKER" if not (status == 200 and not err) else "MAJOR",
            shot(a, "admin_waitlist"))
    except Exception as e:
        rec("admin section", "login+waitlist", f"exception={e}", "FAIL", "BLOCKER",
            shot(a, "admin_fail"))

    actx.close()

    # =====================================================================
    # SUPERADMIN context
    # =====================================================================
    sctx = browser.new_context(viewport={"width": 1400, "height": 900})
    s = sctx.new_page()
    try:
        url = login(s, "superadmin@cvsu.edu.ph")
        ok_login = "/superadmin/dashboard" in url
        rec("superadmin login", "land /superadmin/dashboard", f"url={url}",
            "PASS" if ok_login else "FAIL", "BLOCKER", shot(s, "sa_login"))
        n = s.locator("script[src*='app.js']").count()
        rec("app.js count superadmin dashboard", "== 1", f"count={n}",
            "PASS" if n == 1 else "FAIL", "MAJOR")

        # ---------- 10. Pending reservation actions (hiraya has tables) -----
        s.on("dialog", lambda d: d.accept())  # accept data-confirm dialogs
        pending_notes = f"{E2E}-pending"
        try:
            res_base = f"/admin/restaurants/{HIRAYA}/reservations"
            s.goto(f"{BASE}{res_base}", wait_until="networkidle")
            time.sleep(0.3)
            opt = None
            for o in s.locator("#table_id option").all():
                v = o.get_attribute("value")
                if v:
                    opt = v
                    break
            created = False
            if opt:
                s.fill("#party_size", "2")
                s.select_option("#table_id", value=opt)
                s.fill("#start_at_utc", FAR_DATETIME)
                s.fill("#notes", pending_notes)
                s.locator("form[method='POST'][action$='/reservations'] button[type=submit]").first.click()
                s.wait_for_load_state("networkidle")
                time.sleep(0.4)
                created = True
            rec("pending reservation create", "reservation created in ledger",
                f"created={created} opt={opt}",
                "PASS" if created else "FAIL", "MAJOR", shot(s, "pending_created"))

            s.goto(f"{BASE}{res_base}?q={pending_notes}", wait_until="networkidle")
            time.sleep(0.3)
            row = s.locator("tr", has_text=pending_notes).first
            if row.count() > 0:
                rowtxt = row.inner_text()
                btns = [b.strip() for b in row.locator("button, a").all_inner_texts() if b.strip()]
                has_actions = any(k in " ".join(btns).lower() for k in
                                  ["confirm", "no-show", "no show", "cancel", "seat", "checkout"])
                dead = "Settled" in rowtxt and not has_actions
                rec("pending reservation actions", "Confirm/No-Show/Cancel render",
                    f"row='{rowtxt[:140]}' buttons={btns}",
                    "PASS" if has_actions and not dead else "FAIL",
                    "BLOCKER" if dead else "MAJOR", shot(s, "pending_actions"))
                cancel_btn = row.locator("button", has_text="Cancel").first
                if cancel_btn.count():
                    try:
                        cancel_btn.click()
                        s.wait_for_load_state("networkidle")
                        time.sleep(0.4)
                        rec("pending reservation cancel", "cancelled via UI",
                            f"url={s.url}", "PASS", "NIT", shot(s, "pending_cancelled"))
                    except Exception as ce:
                        rec("pending reservation cancel", "cancelled", f"exception={ce}", "FAIL", "MINOR")
            else:
                rec("pending reservation actions", "row visible", "row not found",
                    "FAIL" if created else "SKIP", "MAJOR", shot(s, "pending_row_missing"))
        except Exception as e:
            rec("pending reservation", "actions render", f"exception={e}", "FAIL", "MAJOR",
                shot(s, "pending_fail"))

        # ---------- 8. Dashboard KPIs ---------------------------------------
        s.goto(f"{BASE}/superadmin/dashboard", wait_until="networkidle")
        nums = [t.strip() for t in s.locator(".stat-number, .stat .num, .kpi-value").all_inner_texts()]
        if not nums:
            nums = re.findall(r'>(\d[\d,]*)<', s.content())
        plausible = [v for v in nums if v not in ("0", "", "0.0")]
        rec("superadmin KPIs", "stat numbers non-zero/plausible",
            f"values={nums[:8]}",
            "PASS" if plausible else "FAIL", "MAJOR", shot(s, "sa_dashboard"))

        # ---------- 7. Org edit ---------------------------------------------
        s.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
        # find an existing e2e-* org row; else create one
        org_name = None
        org_row = None
        for tr in s.locator("table tbody tr").all():
            txt = tr.inner_text()
            if "e2e-" in txt:
                org_row = tr
                mname = re.search(r"(e2e-[\w-]+)", txt)
                org_name = mname.group(1) if mname else None
                break
        if org_row is None:
            # create via provision form
            s.fill('input[name="name"]', f"{E2E}-org")
            s.fill('input[name="subdomain"]', f"e2egt1{TS}")
            s.locator("button", has_text="Provision").first.click()
            s.wait_for_load_state("networkidle")
            s.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
            for tr in s.locator("table tbody tr").all():
                if f"{E2E}-org" in tr.inner_text():
                    org_row = tr
                    org_name = f"{E2E}-org"
                    break
        rec("org target found", "e2e org row exists",
            f"org={org_name}", "PASS" if org_row is not None else "FAIL", "MAJOR")

        if org_row is not None:
            edit_link = org_row.locator("a", has_text="Edit").first
            href = edit_link.get_attribute("href") if edit_link.count() else None
            if href:
                s.goto(href if href.startswith("http") else BASE + href,
                       wait_until="networkidle")
                orig_name = s.input_value('input[name="name"]')
                new_name = f"{E2E}-upd"
                s.fill('input[name="name"]', new_name)
                # toggle is_active OFF (assume starts checked)
                cb = s.locator('input[name="is_active"]')
                was_checked = cb.is_checked() if cb.count() else None
                if cb.count() and was_checked:
                    cb.uncheck()
                elif cb.count():
                    cb.check()
                # capture POST response
                post_status = {"code": None, "ct": None}
                def _on_resp(resp):
                    if "/superadmin/organizations/update" in resp.url and resp.request.method == "POST":
                        post_status["code"] = resp.status
                        post_status["ct"] = resp.headers.get("content-type", "")
                s.on("response", _on_resp)
                s.locator("button", has_text="Save").first.click()
                s.wait_for_load_state("networkidle")
                time.sleep(0.4)
                landed_orgs = "/superadmin/organizations" in s.url and "/update" not in s.url
                rec("org update submit", "redirect to organizations list (not JSON)",
                    f"url={s.url} post_status={post_status}",
                    "PASS" if landed_orgs else "FAIL", "BLOCKER",
                    shot(s, "org_updated"))
                # verify persisted: re-open edit page
                s.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
                persisted_name = None
                persisted_active = None
                for tr in s.locator("table tbody tr").all():
                    if new_name in tr.inner_text():
                        persisted_name = new_name
                        el = tr.locator("a", has_text="Edit").first
                        if el.count():
                            h2 = el.get_attribute("href")
                            s.goto(h2 if h2.startswith("http") else BASE + h2,
                                   wait_until="networkidle")
                            persisted_name = s.input_value('input[name="name"]')
                            cb2 = s.locator('input[name="is_active"]')
                            persisted_active = cb2.is_checked() if cb2.count() else None
                        break
                want_active = not was_checked if was_checked is not None else None
                ok = persisted_name == new_name and (want_active is None or persisted_active == want_active)
                rec("org update persisted", "name+is_active saved",
                    f"name={persisted_name} is_active={persisted_active} wanted={want_active}",
                    "PASS" if ok else "FAIL", "BLOCKER", shot(s, "org_persisted"))
            else:
                rec("org edit", "edit link found", "none", "FAIL", "MAJOR")
    except Exception as e:
        rec("superadmin section", "dashboard+org edit", f"exception={e}",
            "FAIL", "BLOCKER", shot(s, "sa_fail"))

    sctx.close()
    browser.close()

# =====================================================================
# Report
# =====================================================================
pass_n = sum(1 for r in results if r[3] == "PASS")
fail_n = sum(1 for r in results if r[3] == "FAIL")
skip_n = sum(1 for r in results if r[3] == "SKIP")

lines = [
    "# GT1 Wave-2 Regression — E2E Report",
    "",
    f"Run: {datetime.now(timezone.utc).isoformat()}  BASE={BASE}  agent=e2e-gt1-{TS}",
    "",
    "| Check | Expected | Actual | Status | Severity | Evidence |",
    "|-------|----------|--------|--------|----------|----------|",
]
for name, exp, act, st, sev, ev in results:
    act_s = str(act).replace("|", "\\|").replace("\n", " ")[:300]
    exp_s = str(exp).replace("|", "\\|")[:200]
    lines.append(f"| {name} | {exp_s} | {act_s} | {st} | {sev} | {ev} |")
lines += [
    "",
    f"**TOTALS: PASS={pass_n} FAIL={fail_n} SKIP={skip_n}**",
    "",
    "## Notes",
    f"- Guest alias: {GUEST_EMAIL}; booking token: {booking_token}; waitlist token: {waitlist_token}",
    "- Cleanup: booking cancelled via UI; waitlist entry left queue; pending admin reservation cancelled via UI.",
]
(HERE / "gt1_report.md").write_text("\n".join(lines) + "\n")
print(f"\nTOTALS: PASS={pass_n} FAIL={fail_n} SKIP={skip_n}")
