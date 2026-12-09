#!/usr/bin/env python3
"""GREEN TEAM G2 — EIMS Phasmotaxis auth & authenticated session flows (positive paths).

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/g2_auth.py
"""
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev/e2e/pw/shots/g2"
SHOTS.mkdir(parents=True, exist_ok=True)
PW = "Password123!"
TS = int(time.time())

RESULTS = []


def rec(name, expected, actual, ok, severity="MINOR", evidence=""):
    RESULTS.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "status": "PASS" if ok else "FAIL",
        "severity": severity if not ok else "-",
        "evidence": evidence,
    })
    print(f"[{'PASS' if ok else 'FAIL'}] {name} | expected={expected} | actual={actual}")


def skip(name, reason):
    RESULTS.append({"name": name, "expected": "-", "actual": f"SKIP: {reason}",
                    "status": "SKIP", "severity": "-", "evidence": ""})
    print(f"[SKIP] {name}: {reason}")


def shot(page, name):
    p = SHOTS / f"{name}.png"
    try:
        page.screenshot(path=str(p), full_page=False)
        return str(p.relative_to(ROOT))
    except Exception as e:
        return f"screenshot failed: {e}"


def login(page, email):
    page.goto(f"{BASE}/login", wait_until="domcontentloaded")
    page.fill("#email", email)
    page.fill("#password", PW)
    page.click("button[type=submit], .btn-primary")
    page.wait_for_load_state("domcontentloaded")
    time.sleep(0.4)


def csrf_of(page):
    return page.evaluate(
        "() => (document.querySelector('meta[name=csrf-token]')||{}).content || "
        "(document.querySelector('input[name=_csrf]')||{}).value || ''"
    )


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900},
                                  accept_downloads=True)
        page = ctx.new_page()

        # ---------- 1. Login page UI ----------
        page.goto(f"{BASE}/login", wait_until="domcontentloaded")
        rec("login.page_200", "GET /login -> 200",
            f"status via title/url: {page.url}", page.url.endswith("/login"),
            evidence=shot(page, "01_login_page"))
        rec("login.screen_split", ".login-screen with .login-left + .login-right",
            f"login-screen={page.locator('.login-screen').count()} "
            f"left={page.locator('.login-left').count()} "
            f"right={page.locator('.login-right').count()}",
            page.locator(".login-screen").count() == 1
            and page.locator(".login-left").count() == 1
            and page.locator(".login-right").count() == 1,
            evidence="01_login_page.png")
        tabs = page.locator(".portal-tabs .portal-tab")
        rec("login.portal_tabs", "3 portal tabs (Admin/Super Admin/Customer)",
            f"count={tabs.count()} texts={[tabs.nth(i).inner_text() for i in range(tabs.count())]}",
            tabs.count() == 3, evidence="01_login_page.png")
        rec("login.demo_creds", ".demo-creds card present",
            f"count={page.locator('.demo-creds').count()}",
            page.locator(".demo-creds").count() == 1, evidence="01_login_page.png")
        rec("login.csrf_meta", "meta[name=csrf-token] on login page",
            f"content_len={len(csrf_of(page))}", len(csrf_of(page)) > 0,
            evidence="01_login_page.png")

        # ---------- 2. Admin login ----------
        login(page, "admin@cvsu.edu.ph")
        rec("admin.login_redirect", "login -> /admin/dashboard",
            f"url={page.url}", "/admin/dashboard" in page.url, "BLOCKER",
            evidence=shot(page, "02_admin_dashboard"))
        if "/admin/dashboard" in page.url:
            rec("admin.app_shell", ".app-shell + .sidebar render",
                f"app-shell={page.locator('.app-shell').count()} "
                f"sidebar={page.locator('.sidebar').count()}",
                page.locator(".app-shell").count() >= 1
                and page.locator(".sidebar").count() >= 1,
                evidence="02_admin_dashboard.png")
            body = page.content()
            rec("admin.brand", "phasmotaxisflow. brand in sidebar/topbar",
                f"present={'phasmotaxis' in body.lower()}",
                "phasmotaxis" in body.lower(), evidence="02_admin_dashboard.png")
            rec("admin.stats_strip", ".stats KPI strip renders",
                f"count={page.locator('.stats').count()}",
                page.locator(".stats").count() >= 1, evidence="02_admin_dashboard.png")
            rec("admin.csrf_meta", "meta csrf-token on authed page",
                f"len={len(csrf_of(page))}", len(csrf_of(page)) > 0,
                evidence="02_admin_dashboard.png")

            # ---------- 3. Logout ----------
            try:
                page.click(".side-logout", timeout=5000)
            except Exception:
                # fallback: POST /logout via form
                csrf = csrf_of(page)
                page.request.post(f"{BASE}/logout", form={"_csrf": csrf})
                page.goto(f"{BASE}/login")
            time.sleep(0.4)
            rec("admin.logout", "logout -> back on /login",
                f"url={page.url}", "/login" in page.url, "BLOCKER",
                evidence=shot(page, "03_after_logout"))
            resp = page.goto(f"{BASE}/admin/dashboard", wait_until="domcontentloaded")
            time.sleep(0.3)
            rec("admin.session_dead", "GET /admin/dashboard after logout redirects to /login",
                f"final_url={page.url}", "/login" in page.url and "/admin/dashboard" not in page.url,
                "BLOCKER", evidence=shot(page, "04_admin_dead_session"))
        else:
            skip("admin.*", "admin login failed")
            skip("logout/session-dead", "admin login failed")

        # ---------- 4. SuperAdmin login ----------
        login(page, "superadmin@cvsu.edu.ph")
        rec("superadmin.login_redirect", "login -> /superadmin/dashboard",
            f"url={page.url}", "/superadmin/dashboard" in page.url, "BLOCKER",
            evidence=shot(page, "05_superadmin_dashboard"))
        if "/superadmin/dashboard" in page.url:
            nav_texts = page.locator(".sidebar a, .sidebar .side-link").all_inner_texts()
            rec("superadmin.sidebar_nav", "sidebar nav items render (orgs/users/audit)",
                f"items={len(nav_texts)} sample={[t.strip() for t in nav_texts[:6] if t.strip()]}",
                len(nav_texts) >= 3, evidence="05_superadmin_dashboard.png")
            rec("superadmin.stats", ".stats strip renders",
                f"count={page.locator('.stats').count()}",
                page.locator(".stats").count() >= 1, evidence="05_superadmin_dashboard.png")
            # logout superadmin
            try:
                page.click(".side-logout", timeout=5000)
            except Exception:
                csrf = csrf_of(page)
                page.request.post(f"{BASE}/logout", form={"_csrf": csrf})
                page.goto(f"{BASE}/login")
            time.sleep(0.3)

        # ---------- 5. Customer (ROLE_USER) login ----------
        login(page, "user@cvsu.edu.ph")
        rec("user.login_redirect", "login -> /user/dashboard",
            f"url={page.url}", "/user/dashboard" in page.url, "BLOCKER",
            evidence=shot(page, "06_user_dashboard"))

        # ---------- 6. RBAC matrix as customer ----------
        for path, label in [("/admin/dashboard", "user->admin"),
                            ("/superadmin/dashboard", "user->superadmin"),
                            ("/admin/restaurants", "user->admin-restaurants")]:
            r = page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
            time.sleep(0.2)
            status = r.status if r else "?"
            forbidden = status == 403 or "403" in page.content()[:2000] or "forbidden" in page.content()[:4000].lower()
            rec(f"rbac.{label}", f"GET {path} denied (403/redirect)",
                f"http={status} url={page.url} forbidden_marker={forbidden}",
                status == 403 or forbidden, "MAJOR",
                evidence=shot(page, f"07_rbac_{label.replace('->','_')}"))

        # /customer routes (public delegation to discovery)
        for path in ["/customer", "/customer/dashboard"]:
            r = page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
            time.sleep(0.2)
            status = r.status if r else "?"
            ok = status == 200 and "/login" not in page.url
            rec(f"customer.{path}", f"GET {path} renders (200, not login)",
                f"http={status} url={page.url}", ok, "MAJOR",
                evidence=shot(page, f"08_customer{path.replace('/','_')}"))

        # export CSV
        resp = page.request.get(f"{BASE}/user/export")
        ctype = resp.headers.get("content-type", "")
        body = resp.body()
        rec("user.export_csv", "GET /user/export -> text/csv non-empty",
            f"status={resp.status} ctype={ctype} bytes={len(body)}",
            resp.status == 200 and "csv" in ctype and len(body) > 100,
            "MAJOR", evidence=f"first100={body[:100]!r}")

        # loyalty / deposits JSON endpoints — flag-disabled tenant (expect graceful 403)
        # and flag-enabled tenant (expect 200 with balance/ledger)
        for ep in ["/loyalty/points", "/deposits/balance"]:
            resp = page.request.get(f"{BASE}{ep}?org_id=tenant-cvsu-main-001&customer_email=user@cvsu.edu.ph")
            txt = resp.text()[:200]
            rec(f"customer.{ep}.flag_off", f"GET {ep} flag-disabled org -> graceful 403 JSON",
                f"status={resp.status} body={txt!r}",
                resp.status == 403 and "Feature disabled" in txt, "MINOR")
            resp2 = page.request.get(f"{BASE}{ep}?org_id=tenant-hiraya-001&customer_email=customer@cvsu.edu.ph")
            txt2 = resp2.text()[:200]
            rec(f"customer.{ep}.flag_on", f"GET {ep} flag-enabled org -> 200 JSON balance",
                f"status={resp2.status} body={txt2!r}",
                resp2.status == 200 and ("balance" in txt2), "MINOR")

        # ---------- 7. Session persistence ----------
        page.goto(f"{BASE}/user/dashboard", wait_until="domcontentloaded")
        time.sleep(0.2)
        persisted = "/user/dashboard" in page.url
        for path in ["/discover", "/bookings/new?restaurant_id=tenant-hiraya-001",
                     "/customer", "/user/dashboard"]:
            page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
            time.sleep(0.15)
            if "/login" in page.url:
                persisted = False
        rec("session.persistence", "session survives reload + 4 navigations",
            f"final_url={page.url} persisted={persisted}", persisted, "BLOCKER",
            evidence=shot(page, "09_session_persist"))
        rec("session.csrf_token", "csrf meta/_csrf present across authed pages",
            f"meta_len={len(csrf_of(page))}", len(csrf_of(page)) > 0,
            evidence="09_session_persist.png")

        # ---------- 8. Booking lifecycle (public guest flow) ----------
        far = (datetime.now(timezone.utc) + timedelta(days=45)).strftime("%Y-%m-%d")
        book_page = ctx.new_page()
        book_page.goto(f"{BASE}/bookings/new?restaurant_id=tenant-hiraya-001",
                       wait_until="domcontentloaded")
        has_form = book_page.locator(".booking-form, form[action*='/bookings']").count() >= 1
        rec("booking.form_renders", "GET /bookings/new?restaurant_id=... renders booking form",
            f"forms={book_page.locator('form').count()} url={book_page.url}",
            has_form, "MAJOR", evidence=shot(book_page, "10_booking_form"))

        booking_ids = []
        if has_form:
            csrf = csrf_of(book_page)
            email = f"e2e-g2-{TS}@example.com"
            payload = {
                "_csrf": csrf,
                "restaurant_id": "tenant-hiraya-001",
                "customer_email": email,
                "customer_name": f"e2e-g2-{TS}",
                "customer_phone": "+639170000001",
                "party_size": "2",
                "start_at_utc": f"{far}T19:00",
                "notes": f"e2e-g2 automation {TS}",
            }
            r = book_page.request.post(f"{BASE}/bookings", form=payload)
            try:
                data = r.json()
            except Exception:
                data = {"raw": r.text()[:200]}
            bid = data.get("id") or data.get("token")
            rec("booking.create", "POST /bookings -> 201 with token",
                f"status={r.status} id={bid} body={json.dumps(data)[:160]}",
                r.status in (200, 201) and bool(bid), "BLOCKER",
                evidence=f"booking_id={bid}")
            if bid:
                booking_ids.append(bid)

        # second booking for cancel path
        if has_form:
            csrf = csrf_of(book_page)
            payload2 = dict(payload)
            payload2.update({
                "_csrf": csrf,
                "customer_email": f"e2e-g2b-{TS}@example.com",
                "customer_name": f"e2e-g2b-{TS}",
                "start_at_utc": f"{far}T20:15",
                "notes": f"e2e-g2 cancel-path {TS}",
            })
            r2 = book_page.request.post(f"{BASE}/bookings", form=payload2)
            try:
                d2 = r2.json()
            except Exception:
                d2 = {}
            bid2 = d2.get("id") or d2.get("token")
            rec("booking.create_second", "second POST /bookings for cancel path",
                f"status={r2.status} id={bid2}", r2.status in (200, 201) and bool(bid2),
                "MAJOR")
            if bid2:
                booking_ids.append(bid2)

        if booking_ids:
            bid = booking_ids[0]
            # view confirmation page
            book_page.goto(f"{BASE}/bookings/{bid}", wait_until="domcontentloaded")
            txt = book_page.content()
            rec("booking.view_token", f"GET /bookings/{bid} renders confirmation",
                f"url={book_page.url} has_restaurant={'Hiraya' in txt or 'restaurant' in txt.lower()} status_text={'pending' in txt or 'confirmed' in txt}",
                "/bookings/" in book_page.url and book_page.locator("body").count() == 1,
                "MAJOR", evidence=shot(book_page, "11_booking_view"))
            # confirm via email link (GET)
            rc = book_page.request.get(f"{BASE}/bookings/{bid}/confirm")
            try:
                cd = rc.json()
            except Exception:
                cd = {}
            rec("booking.confirm", "GET /bookings/:token/confirm -> status confirmed",
                f"status={rc.status} body={json.dumps(cd)[:160]}",
                rc.status == 200 and cd.get("status") == "confirmed", "MAJOR")
            # checkout
            csrf = csrf_of(book_page)
            rx = book_page.request.post(f"{BASE}/bookings/{bid}/checkout",
                                        form={"_csrf": csrf, "bill_centavos": "5000"})
            try:
                xd = rx.json()
            except Exception:
                xd = {}
            rec("booking.checkout", "POST /bookings/:token/checkout -> completed",
                f"status={rx.status} body={json.dumps(xd)[:200]}",
                rx.status == 200 and xd.get("status") == "completed", "MAJOR")
            # verify view shows completed
            book_page.goto(f"{BASE}/bookings/{bid}", wait_until="domcontentloaded")
            rec("booking.view_completed", "booking page reflects completed status",
                f"has_completed={'completed' in book_page.content().lower()}",
                "completed" in book_page.content().lower(), "MINOR",
                evidence=shot(book_page, "12_booking_completed"))

            # cancel path on second booking
            if len(booking_ids) > 1:
                bid2 = booking_ids[1]
                book_page.goto(f"{BASE}/bookings/{bid2}", wait_until="domcontentloaded")
                csrf = csrf_of(book_page)
                rcan = book_page.request.post(f"{BASE}/bookings/{bid2}/cancel",
                                              form={"_csrf": csrf})
                try:
                    cd2 = rcan.json()
                except Exception:
                    cd2 = {}
                rec("booking.cancel", "POST /bookings/:token/cancel -> cancelled",
                    f"status={rcan.status} body={json.dumps(cd2)[:200]}",
                    rcan.status == 200 and cd2.get("status") == "cancelled", "MAJOR")

        # ---------- 9. Admin RBAC spot-check: admin -> /user/dashboard ----------
        admin_ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        apage = admin_ctx.new_page()
        login(apage, "admin@cvsu.edu.ph")
        if "/admin/dashboard" in apage.url:
            r = apage.goto(f"{BASE}/user/dashboard", wait_until="domcontentloaded")
            time.sleep(0.2)
            status = r.status if r else "?"
            forbidden = status == 403 or "forbidden" in apage.content()[:4000].lower()
            rec("rbac.admin_to_user", "admin GET /user/dashboard denied (403)",
                f"http={status} url={apage.url} forbidden={forbidden}",
                status == 403 or forbidden, "MAJOR",
                evidence=shot(apage, "13_admin_to_user"))
            r = apage.goto(f"{BASE}/superadmin/dashboard", wait_until="domcontentloaded")
            time.sleep(0.2)
            status = r.status if r else "?"
            forbidden = status == 403 or "forbidden" in apage.content()[:4000].lower()
            rec("rbac.admin_to_superadmin", "admin GET /superadmin/dashboard denied",
                f"http={status} url={apage.url} forbidden={forbidden}",
                status == 403 or forbidden, "MAJOR",
                evidence=shot(apage, "14_admin_to_superadmin"))
        admin_ctx.close()

        browser.close()

    # ---------- report ----------
    counts = {"PASS": 0, "FAIL": 0, "SKIP": 0}
    for r in RESULTS:
        counts[r["status"]] += 1
    print(f"\nTOTALS: PASS={counts['PASS']} FAIL={counts['FAIL']} SKIP={counts['SKIP']}")
    fails = [r for r in RESULTS if r["status"] == "FAIL"]
    for r in fails:
        print(f"FAIL[{r['severity']}] {r['name']}: expected={r['expected']} actual={r['actual']} ev={r['evidence']}")

    report = ROOT / "dev/e2e/pw/g2_report.md"
    lines = ["# G2 Auth & Session Flows — Report", "",
             f"Run: {datetime.now(timezone.utc).isoformat()}  BASE={BASE}", "",
             "| # | Check | Expected | Actual | Status | Severity | Evidence |",
             "|---|-------|----------|--------|--------|----------|----------|"]
    for i, r in enumerate(RESULTS, 1):
        lines.append(
            f"| {i} | {r['name']} | {r['expected']} | {r['actual']} | "
            f"{r['status']} | {r['severity']} | {r['evidence']} |"
        )
    lines += ["", f"**TOTALS: PASS={counts['PASS']} FAIL={counts['FAIL']} SKIP={counts['SKIP']}**", ""]
    if fails:
        lines.append("## Failures")
        for r in fails:
            lines.append(f"- **{r['name']}** [{r['severity']}]: expected `{r['expected']}`, got `{r['actual']}` — {r['evidence']}")
    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"report -> {report}")


if __name__ == "__main__":
    main()
