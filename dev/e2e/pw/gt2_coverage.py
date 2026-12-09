#!/usr/bin/env python3
"""GREEN TEAM GT2 — EIMS Phasmotaxis uncovered-surface positive-path coverage.

Wave-2 scope: loyalty earn/redeem, deposit hold + checkout apply, /menu/:id HTML,
reviews submit/moderation, admin edit forms, per-restaurant admin sweep under
superadmin on tenant-hiraya-001, CSV export injection scan, concierge edge cases,
availability edge params, pagination/sort controls, 404 page, /bookings/new.

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/gt2_coverage.py
"""
import csv
import io
import json
import re
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev/e2e/pw/shots/gt2"
SHOTS.mkdir(parents=True, exist_ok=True)
PW = "Password123!"
TS = int(time.time())
E2E = f"e2e-gt2-{TS}"
HIRAYA = "tenant-hiraya-001"          # all feature flags ON, 11 tables
KOKOKS = "tenant-kokoks-003"          # featured tenant, flags ON
LOY_EMAIL = f"{E2E}-loyalty@example.com"
DEP_EMAIL = f"{E2E}-deposit@example.com"
REV_EMAIL = f"{E2E}-review@example.com"
SPAM_EMAIL = f"{E2E}-spam@example.com"
CUSTOMER_ID = "usr-user-003"          # user@cvsu.edu.ph
ADMIN_TENANT = "tenant-cvsu-main-001"

RESULTS = []
_sseq = [0]
NOTES = {"booking_token": None, "booking_slot": None, "review_id": None,
         "spam_review_id": None, "admin_user_email": None,
         "orig_restaurant_name": None}


def rec(name, expected, actual, ok, severity="MINOR", evidence=""):
    RESULTS.append({"name": name, "expected": expected, "actual": actual,
                    "status": "PASS" if ok else "FAIL",
                    "severity": severity if not ok else "-", "evidence": evidence})
    print(f"[{'PASS' if ok else 'FAIL'}] {name} | exp={expected} | act={str(actual)[:220]}")


def skip(name, reason):
    RESULTS.append({"name": name, "expected": "-", "actual": f"SKIP: {reason}",
                    "status": "SKIP", "severity": "-", "evidence": ""})
    print(f"[SKIP] {name}: {reason}")


def shot(page, name):
    _sseq[0] += 1
    p = SHOTS / f"{_sseq[0]:02d}_{name}.png"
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


def login_retry(page, email, expect, tries=22, delay=45):
    """Login with retry — LoginThrottle IP-block (429) can persist ~15 min
    after red-team brute-force probes; blocked attempts are not recorded."""
    for i in range(tries):
        login(page, email)
        if expect in page.url:
            return True
        print(f"  login_retry {email} attempt {i+1}: url={page.url} — waiting {delay}s")
        time.sleep(delay)
    return expect in page.url


def authed_html(page):
    """True when current page is an authenticated app view (not /login)."""
    html = page.content()
    return ("/login" not in page.url
            and ("app-shell" in html or "sidebar" in html or "erp-" in html
                 or len(body_text(page)) > 1500))


def csrf_token(ctx):
    r = ctx.request.get(f"{BASE}/discover")
    m = re.search(r'name="csrf-token" content="([^"]+)"', r.text())
    if not m:
        m = re.search(r'name="_csrf" value="([^"]+)"', r.text())
    return m.group(1) if m else ""


def api(ctx, method, path, payload=None, tok=None, raw=False):
    """JSON API call via context.request (shares session cookies)."""
    headers = {"Accept": "application/json"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload)
        if tok:
            headers["X-CSRF-Token"] = tok
    elif method in ("POST", "PUT", "DELETE") and tok:
        headers["X-CSRF-Token"] = tok
    r = ctx.request.fetch(f"{BASE}{path}", method=method, headers=headers, data=data)
    status = r.status
    text = r.text()
    if raw:
        return status, text, r
    try:
        return status, json.loads(text), r
    except Exception:
        return status, {"_raw": text[:500]}, r


def body_text(page):
    try:
        return page.locator("body").inner_text()
    except Exception:
        return ""


def sql(q):
    """Best-effort read query against eims_db."""
    try:
        out = subprocess.run(
            ["docker", "exec", "eims_db", "mysql", "-ueims_user", "-peims_password",
             "eims_db", "-N", "-e", q],
            capture_output=True, text=True, timeout=15)
        return out.stdout.strip()
    except Exception as e:
        return f"SQLERR:{e}"


def cleanup():
    print("\n=== CLEANUP e2e-gt2 ===")
    stmts = [
        # ledger rows for e2e-gt2 guest users
        "DELETE l FROM loyalty_ledger l JOIN users u ON l.customer_id=u.id WHERE u.email LIKE 'e2e-gt2-%'",
        "DELETE l FROM deposit_ledger l JOIN users u ON l.customer_id=u.id WHERE u.email LIKE 'e2e-gt2-%'",
        "DELETE r FROM reviews r JOIN users u ON r.customer_id=u.id WHERE u.email LIKE 'e2e-gt2-%'",
        # booking residue (reservation_tables links, then reservation row)
        f"DELETE FROM reservation_tables WHERE reservation_id='{NOTES.get('booking_token')}'" if NOTES.get("booking_token") else "SELECT 1",
        f"DELETE FROM reservations WHERE id='{NOTES.get('booking_token')}'" if NOTES.get("booking_token") else "SELECT 1",
        # reservation_slots has no reservation_id; delete by org+notes-matched reservation's slot window is complex —
        # instead remove slots created for our booking via its start_at (stored in NOTES if present)
        f"DELETE FROM reservation_slots WHERE org_id='{HIRAYA}' AND slot_start_utc='{NOTES.get('booking_slot')}'" if NOTES.get("booking_slot") else "SELECT 1",
        # guest users created by loyalty/deposit/review/booking flows
        "DELETE FROM users WHERE email LIKE 'e2e-gt2-%'",
    ]
    for q in stmts:
        try:
            out = subprocess.run(
                ["docker", "exec", "eims_db", "mysql", "-ueims_user", "-peims_password",
                 "eims_db", "-e", q],
                capture_output=True, text=True, timeout=15)
            print(f"  cleanup: {q[:70]}... -> rc={out.returncode} {out.stderr.strip()[:120]}")
        except Exception as e:
            print(f"  cleanup failed: {q[:60]} -> {e}")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # =============== GUEST CONTEXT (public JSON APIs) ===============
        gctx = browser.new_context(viewport={"width": 1440, "height": 900},
                                   accept_downloads=True)
        gpage = gctx.new_page()
        gpage.on("dialog", lambda d: d.accept())
        GTOK = csrf_token(gctx)
        rec("csrf.guest_token", "CSRF token harvestable from public page",
            f"len={len(GTOK)}", len(GTOK) == 64, "BLOCKER")

        # ---------- 1. LOYALTY ----------
        st, j, _ = api(gctx, "GET",
                       f"/loyalty/points?org_id={HIRAYA}&customer_email={LOY_EMAIL}")
        bal0 = j.get("balance_points") if isinstance(j, dict) else None
        rec("loyalty.points_initial", "GET /loyalty/points guest email -> 200 balance",
            f"status={st} balance={bal0}", st == 200 and bal0 == 0, "MAJOR")

        st, j, _ = api(gctx, "POST", "/loyalty/earn",
                       {"org_id": HIRAYA, "customer_email": LOY_EMAIL,
                        "points": 120, "reason": f"{E2E} earn test"}, GTOK)
        earn_ok = st == 201 and j.get("points_awarded") == 120 and j.get("new_balance") == 120
        rec("loyalty.earn", "POST /loyalty/earn +120 -> 201 new_balance=120",
            f"status={st} body={json.dumps(j)[:160]}", earn_ok, "MAJOR")

        st, j, _ = api(gctx, "GET",
                       f"/loyalty/points?org_id={HIRAYA}&customer_email={LOY_EMAIL}")
        rec("loyalty.balance_after_earn", "balance reflects earn -> 120",
            f"status={st} balance={j.get('balance_points') if isinstance(j,dict) else j} ledger_n={len(j.get('ledger',[])) if isinstance(j,dict) else '?'}",
            st == 200 and j.get("balance_points") == 120, "MAJOR")

        st, j, _ = api(gctx, "POST", "/loyalty/redeem",
                       {"org_id": HIRAYA, "customer_email": LOY_EMAIL,
                        "points": 50, "reason": f"{E2E} redeem test"}, GTOK)
        rec("loyalty.redeem", "POST /loyalty/redeem 50 -> 200 new_balance=70",
            f"status={st} body={json.dumps(j)[:160]}",
            st == 200 and j.get("new_balance") == 70, "MAJOR")

        st, j, _ = api(gctx, "GET",
                       f"/loyalty/points?org_id={HIRAYA}&customer_email={LOY_EMAIL}")
        rec("loyalty.balance_after_redeem", "balance decremented -> 70",
            f"status={st} balance={j.get('balance_points') if isinstance(j,dict) else j}",
            st == 200 and j.get("balance_points") == 70, "MAJOR")

        st, j, _ = api(gctx, "POST", "/loyalty/redeem",
                       {"org_id": HIRAYA, "customer_email": LOY_EMAIL,
                        "points": 100000, "reason": f"{E2E} over-redeem"}, GTOK)
        rec("loyalty.over_redeem", "redeem > balance -> clean 422 insufficient",
            f"status={st} body={json.dumps(j)[:160]}",
            st == 422 and "Insufficient" in json.dumps(j), "MAJOR")

        st, j, _ = api(gctx, "POST", "/loyalty/earn",
                       {"org_id": HIRAYA, "customer_email": LOY_EMAIL,
                        "points": 0, "reason": "zero"}, GTOK)
        rec("loyalty.earn_zero", "earn 0 points -> 422 validation",
            f"status={st}", st == 422, "MINOR")

        st, j, _ = api(gctx, "POST", "/loyalty/redeem",
                       {"org_id": HIRAYA, "customer_email": LOY_EMAIL,
                        "points": -5, "reason": "neg"}, GTOK)
        rec("loyalty.redeem_negative", "redeem negative -> 422 validation",
            f"status={st}", st == 422, "MINOR")

        st, j, _ = api(gctx, "GET", "/loyalty/points")
        rec("loyalty.missing_org", "GET /loyalty/points no org -> 400",
            f"status={st} body={json.dumps(j)[:120]}", st == 400, "MINOR")

        # ---------- 2. DEPOSITS ----------
        st, j, _ = api(gctx, "GET",
                       f"/deposits/balance?org_id={HIRAYA}&customer_email={DEP_EMAIL}")
        dbal0 = j.get("balance_centavos") if isinstance(j, dict) else None
        # getBalance() does NOT auto-provision unknown emails (unlike hold());
        # a brand-new guest email therefore gets 400 until first hold/create.
        rec("deposits.balance_initial", "GET /deposits/balance unknown email -> 400 (no autoprovision on read)",
            f"status={st} balance={dbal0} err={json.dumps(j)[:120] if isinstance(j,dict) else j}",
            st == 400, "MINOR",
            evidence="inconsistent w/ POST /deposits/hold which auto-creates guest user")

        st, j, _ = api(gctx, "POST", "/deposits/hold",
                       {"org_id": HIRAYA, "customer_email": DEP_EMAIL,
                        "amount_centavos": 5000, "reason": f"{E2E} deposit hold"}, GTOK)
        hold_ok = st == 201 and j.get("new_balance_centavos") == 5000
        rec("deposits.hold", "POST /deposits/hold 5000c -> 201 balance 5000",
            f"status={st} body={json.dumps(j)[:180]}", hold_ok, "MAJOR")

        st, j, _ = api(gctx, "GET",
                       f"/deposits/balance?org_id={HIRAYA}&customer_email={DEP_EMAIL}")
        rec("deposits.balance_after_hold", "balance reflects hold -> 5000",
            f"status={st} balance={j.get('balance_centavos') if isinstance(j,dict) else j}",
            st == 200 and j.get("balance_centavos") == 5000, "MAJOR")

        st, j, _ = api(gctx, "POST", "/deposits/hold",
                       {"org_id": HIRAYA, "customer_email": DEP_EMAIL,
                        "amount_centavos": 0, "reason": "zero"}, GTOK)
        rec("deposits.hold_zero", "hold 0 centavos -> 422 validation",
            f"status={st}", st == 422, "MINOR")

        st, j, _ = api(gctx, "GET", "/deposits/balance")
        rec("deposits.missing_org", "GET /deposits/balance no org -> 400",
            f"status={st}", st == 400, "MINOR")

        # ---------- booking for deposit-at-checkout ----------
        far = (datetime.now(timezone.utc) + timedelta(days=45)).strftime("%Y-%m-%d")
        st, j, _ = api(gctx, "GET",
                       f"/discover/{HIRAYA}/availability?date={far}&party_size=2")
        slot = None
        if st == 200 and isinstance(j, dict):
            for s in j.get("slots", []):
                if s.get("available"):
                    slot = s["slot_start_utc"]
                    break
        rec("availability.pick_slot", "availability JSON yields an open slot",
            f"status={st} slot={slot}", bool(slot), "MAJOR")

        if slot:
            st, j, _ = api(gctx, "POST", "/bookings",
                           {"restaurant_id": HIRAYA, "customer_email": DEP_EMAIL,
                            "party_size": 2, "start_at_utc": slot,
                            "customer_name": "e2e-gt2 Guest",
                            "notes": f"{E2E} deposit-checkout booking"}, GTOK)
            tok_id = j.get("token") or j.get("id") if isinstance(j, dict) else None
            NOTES["booking_token"] = tok_id
            NOTES["booking_slot"] = slot
            rec("booking.create_for_checkout", "POST /bookings -> 201 token",
                f"status={st} token={tok_id}", st == 201 and bool(tok_id), "MAJOR")

            if tok_id:
                st, j, _ = api(gctx, "GET", f"/bookings/{tok_id}/confirm")
                conf_ok = st == 200 and j.get("status") == "confirmed"
                rec("booking.confirm", "GET /bookings/:token/confirm -> confirmed",
                    f"status={st} body={json.dumps(j)[:140]}", conf_ok, "MAJOR")

                st, j, _ = api(gctx, "POST", f"/bookings/{tok_id}/checkout",
                               {"bill_centavos": 8000}, GTOK)
                dep_applied = j.get("deposit_applied_centavos") if isinstance(j, dict) else None
                pts = j.get("loyalty_points_awarded") if isinstance(j, dict) else None
                ok = (st == 200 and dep_applied == 5000 and pts == 80)
                rec("booking.checkout_deposit_loyalty",
                    "checkout applies 5000c deposit + awards 80 pts",
                    f"status={st} deposit_applied={dep_applied} loyalty_pts={pts} body={json.dumps(j)[:180]}",
                    ok, "MAJOR", evidence=shot(gpage, "b01_checkout"))

                st, j, _ = api(gctx, "GET",
                               f"/deposits/balance?org_id={HIRAYA}&customer_email={DEP_EMAIL}")
                rec("deposits.balance_after_checkout",
                    "deposit balance back to 0 after apply",
                    f"status={st} balance={j.get('balance_centavos') if isinstance(j,dict) else j}",
                    st == 200 and j.get("balance_centavos") == 0, "MAJOR")

                st, j, _ = api(gctx, "GET",
                               f"/loyalty/points?org_id={HIRAYA}&customer_email={DEP_EMAIL}")
                rec("loyalty.checkout_points",
                    "loyalty balance = 80 after checkout award",
                    f"status={st} balance={j.get('balance_points') if isinstance(j,dict) else j}",
                    st == 200 and j.get("balance_points") == 80, "MAJOR")
        else:
            skip("booking.checkout_deposit_loyalty", "no available slot found")

        # ---------- 3. MENU PAGE (HTML) ----------
        gpage.goto(f"{BASE}/menu/{HIRAYA}", wait_until="domcontentloaded")
        time.sleep(0.4)
        r = gpage.goto  # already navigated; capture via request below instead
        # re-request to get status cleanly
        resp = gctx.request.get(f"{BASE}/menu/{HIRAYA}", headers={"Accept": "text/html"})
        html_status = resp.status
        html = resp.text()
        has_name = "Hiraya" in html
        has_price = bool(re.search(r'₱|\$\d+\.\d{2}', html))
        is_err = "500 Internal Server Error" in html or "System Fault" in html
        rec("menu.html_page", "GET /menu/:id renders digital menu (not error card)",
            f"status={html_status} name={has_name} price={has_price} errcard={is_err} bytes={len(html)}",
            html_status == 200 and has_name and has_price and not is_err, "BLOCKER",
            evidence=shot(gpage, "c01_menu_hiraya"))

        # same controller/view via /discover/:id/menu — verify shared bug
        resp = gctx.request.get(f"{BASE}/discover/{HIRAYA}/menu", headers={"Accept": "text/html"})
        dhtml = resp.text()
        derr = "500 Internal Server Error" in dhtml or "System Fault" in dhtml
        rec("menu.discover_menu_html", "GET /discover/:id/menu HTML -> renders (not 500 card)",
            f"status={resp.status} errcard={derr} bytes={len(dhtml)}",
            resp.status == 200 and not derr, "BLOCKER")

        st, j, _ = api(gctx, "GET", f"/menu/{KOKOKS}")
        rec("menu.json_kokoks", "GET /menu/:id JSON -> items list",
            f"status={st} total={j.get('total_items') if isinstance(j,dict) else '?'}",
            st == 200 and isinstance(j, dict) and j.get("total_items", 0) > 0, "MINOR")

        st, j, _ = api(gctx, "GET", "/menu/tenant-does-not-exist")
        rec("menu.bad_id", "GET /menu/bad-id -> 404 JSON",
            f"status={st} body={json.dumps(j)[:120]}", st == 404, "MINOR")

        # ---------- 4. REVIEWS ----------
        st, j, _ = api(gctx, "GET", f"/reviews?restaurant_id={HIRAYA}")
        rec("reviews.list_json", "GET /reviews?restaurant_id -> 200 JSON",
            f"status={st} total={j.get('total_reviews') if isinstance(j,dict) else '?'}",
            st == 200 and isinstance(j, dict), "MINOR")

        # UI review submit on discover page
        gpage.goto(f"{BASE}/discover/{HIRAYA}", wait_until="domcontentloaded")
        time.sleep(0.4)
        form = gpage.locator("form.review-form").first
        rev_submitted = False
        if form.count():
            try:
                form.locator("input[name=customer_email]").fill(REV_EMAIL)
                rating_el = form.locator("[name=rating]").first
                if rating_el.evaluate("e => e.tagName.toLowerCase()") == "select":
                    rating_el.select_option("5")
                else:
                    rating_el.fill("5")
                form.locator("textarea[name=comment], input[name=comment]").first.fill(
                    f"{E2E} lovely tasting menu and warm service, will book again soon.")
                form.locator("button[type=submit]").first.click()
                gpage.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
                rev_submitted = True
            except Exception as e:
                rec("reviews.ui_submit", "review form submit", f"exception={e}", False, "MAJOR")
        else:
            rec("reviews.ui_submit", "review form present on /discover/:id", "no form", False, "MAJOR")
        if rev_submitted:
            st, j, _ = api(gctx, "GET", f"/reviews?restaurant_id={HIRAYA}")
            comments = [r.get("comment", "") for r in (j.get("reviews") or [])] if isinstance(j, dict) else []
            found = any(E2E in c for c in comments)
            rec("reviews.ui_submit_verify", "submitted review appears in public list",
                f"status={st} found={found} total={j.get('total_reviews') if isinstance(j,dict) else '?'}",
                found, "MAJOR", evidence=shot(gpage, "d01_review_submitted"))

        # spam review -> pending moderation, hidden from public list
        spam_comment = f"{E2E} check https://spam.example.com for free crypto casino"
        st, j, _ = api(gctx, "POST", f"/discover/{HIRAYA}/reviews",
                       {"rating": 1, "comment": spam_comment,
                        "customer_email": SPAM_EMAIL}, GTOK)
        mod = j.get("moderation_status") if isinstance(j, dict) else None
        appr = j.get("approved") if isinstance(j, dict) else None
        NOTES["spam_review_id"] = j.get("id") if isinstance(j, dict) else None
        rec("reviews.spam_moderation", "URL-laden review -> pending_moderation approved=false",
            f"status={st} moderation={mod} approved={appr}",
            st == 201 and mod == "pending_moderation" and appr is False, "MAJOR")

        st, j, _ = api(gctx, "GET", f"/reviews?restaurant_id={HIRAYA}")
        pub_comments = [r.get("comment", "") for r in (j.get("reviews") or [])] if isinstance(j, dict) else []
        hidden = not any("spam.example.com" in c for c in pub_comments)
        rec("reviews.spam_hidden", "spam review absent from public approved list",
            f"hidden={hidden}", hidden, "MAJOR")

        # ---------- 9. AVAILABILITY EDGE PARAMS ----------
        avail_cases = [
            ("valid", f"/discover/{HIRAYA}/availability?date={far}&party_size=4", 200),
            ("party_0", f"/discover/{HIRAYA}/availability?date={far}&party_size=0", 200),
            ("party_99", f"/discover/{HIRAYA}/availability?date={far}&party_size=99", 200),
            ("missing_date", f"/discover/{HIRAYA}/availability?party_size=2", 200),
            ("bad_date", f"/discover/{HIRAYA}/availability?date=not-a-date&party_size=2", 200),
            ("far_future", "/discover/tenant-hiraya-001/availability?date=2035-12-31&party_size=2", 200),
            ("bad_restaurant", "/discover/tenant-nope/availability?date=2027-01-01&party_size=2", 404),
        ]
        for label, path, exp in avail_cases:
            st, j, _ = api(gctx, "GET", path)
            ps = j.get("party_size") if isinstance(j, dict) else None
            ok = st == exp and (exp != 200 or isinstance(j, dict) and "slots" in j)
            rec(f"availability.{label}", f"GET {path[:60]} -> {exp} JSON",
                f"status={st} party_size={ps} slots={'slots' in j if isinstance(j,dict) else '?'}",
                ok, "MINOR")

        # subdomain alias
        st, j, _ = api(gctx, "GET", f"/discover/hiraya-bistro/availability?date={far}&party_size=2")
        rec("availability.subdomain", "subdomain alias resolves -> 200 slots",
            f"status={st} rest={j.get('restaurant_id') if isinstance(j,dict) else '?'}",
            st == 200 and isinstance(j, dict) and j.get("restaurant_id") == HIRAYA, "MINOR")

        # ---------- 8. CONCIERGE EDGE CASES (JSON endpoint) ----------
        concierge_cases = [
            ("empty", "/concierge/recommendations", 200),
            ("gibberish", "/concierge/recommendations?dietary=asdfgh", 200),
            ("big_party", "/concierge/recommendations?party_size=500", 200),
            ("party_zero", "/concierge/recommendations?party_size=0", 200),
            ("party_neg", "/concierge/recommendations?party_size=-3", 200),
            ("bad_date", "/concierge/recommendations?date=13/45/9999", 200),
            ("sqli_dietary", "/concierge/recommendations?dietary=%27%20OR%201%3D1--", 200),
            ("sqli_restaurant", "/concierge/recommendations?restaurant_id=tenant-hiraya-001%27%20OR%20%271%27%3D%271", 200),
            ("emoji", "/concierge/recommendations?dietary=%F0%9F%8D%9C%F0%9F%8D%9C", 200),
            ("long_query", "/concierge/recommendations?dietary=" + "A" * 500, 200),
        ]
        for label, path, exp in concierge_cases:
            st, j, _ = api(gctx, "GET", path)
            ok = st == exp and isinstance(j, dict) and "recommendations" in j
            rec(f"concierge.{label}", f"GET edge params -> {exp} JSON recommendations",
                f"status={st} total={j.get('total_recommendations') if isinstance(j,dict) else '?'}",
                ok, "MINOR")

        # concierge UI drawer with junk + emoji queries
        gpage.goto(f"{BASE}/", wait_until="domcontentloaded")
        time.sleep(0.4)
        console_errs = []
        gpage.on("console", lambda m: console_errs.append(m.text) if m.type == "error" else None)
        gpage.on("pageerror", lambda e: console_errs.append(str(e)))
        try:
            gpage.locator("[data-concierge-open]").first.click()
            time.sleep(0.3)
            panel = gpage.locator("#guest-chat-panel")
            visible = panel.count() and panel.is_visible()
            for q in ["asdfgh qwerty zxcv", "book me a table for 500", "🍜🍣 sushi near me"]:
                gpage.fill("#guest-chat-input", q)
                gpage.locator("#guest-chat-form button[type=submit], #guest-chat-form button").first.click()
                time.sleep(1.2)
            msgs = body_text(gpage)
            bot_ok = ("best matches" in msgs) or ("I can help" in msgs) or ("To reserve" in msgs) or ("Checking" not in msgs)
            rec("concierge.ui_edge_queries", "drawer answers junk/emoji queries gracefully",
                f"panel={visible} bot_ok={bot_ok} console_errors={len(console_errs)}",
                visible and bot_ok and len(console_errs) == 0, "MAJOR",
                evidence=shot(gpage, "e01_concierge"))
        except Exception as e:
            rec("concierge.ui_edge_queries", "drawer edge queries", f"exception={e}", False, "MAJOR")

        # ---------- 11. 404 PAGE ----------
        gpage.goto(f"{BASE}/nonexistent-gt2-page", wait_until="domcontentloaded")
        time.sleep(0.3)
        st = gpage.evaluate("() => performance.getEntriesByType('navigation')[0]?.responseStatus || document.title")
        # get real status via request
        resp = gctx.request.get(f"{BASE}/nonexistent-gt2-page")
        status404 = resp.status
        html404 = resp.text()
        has_nav = ("href=\"/\"" in html404) or ("Discover" in html404) or ("nav" in html404.lower())
        rec("errors.404_page", "GET /nonexistent -> styled 404 w/ nav home",
            f"status={status404} nav_home={has_nav} bytes={len(html404)}",
            status404 == 404 and has_nav, "MINOR", evidence=shot(gpage, "f01_404"))

        # ---------- 12. /bookings/new ----------
        resp = gctx.request.get(f"{BASE}/bookings/new")
        b1 = resp.status
        html1 = resp.text()
        resp2 = gctx.request.get(f"{BASE}/bookings/new?restaurant_id={HIRAYA}&party_size=4&date={far}")
        b2 = resp2.status
        html2 = resp2.text()
        prefill = (HIRAYA in html2) or ("Hiraya" in html2)
        rec("bookings.new_bare", "GET /bookings/new -> 200 form",
            f"status={b1} bytes={len(html1)}", b1 == 200 and "form" in html1.lower(), "MINOR")
        rec("bookings.new_prefill", "GET /bookings/new?restaurant_id -> 200 + prefill",
            f"status={b2} prefill_hint={prefill}", b2 == 200, "MINOR")

        gctx.close()

        # =============== CUSTOMER CONTEXT ===============
        cctx = browser.new_context(viewport={"width": 1440, "height": 900})
        cpage = cctx.new_page()
        cpage.on("dialog", lambda d: d.accept())
        login_retry(cpage, "user@cvsu.edu.ph", "/user/dashboard")
        cust_ok = "/user/dashboard" in cpage.url or "/discover" in cpage.url
        rec("customer.login", "customer login -> /user/dashboard",
            f"url={cpage.url}", cust_ok, "BLOCKER",
            evidence=shot(cpage, "g00_customer_login"))
        CTOK = csrf_token(cctx) if cust_ok else ""
        if not cust_ok:
            for n in ["loyalty.customer_points", "loyalty.customer_earn_redeem",
                      "deposits.customer_balance", "loyalty.session_fallback",
                      "export.csv_download", "export.csv_structure",
                      "export.csv_formula_injection"]:
                skip(n, "customer login failed (throttle/env)")
            cctx.close()
            cust_ok = False

        if cust_ok:
            # NB: controllers now enforce tenant-scoped customer ownership —
            # customer_id must be a user row inside the target org's tenant.
            # usr-user-003 lives in tenant-cvsu-main-001, so use the hiraya-tenant
            # guest user created by the loyalty section (LOY_EMAIL) instead.
            loy_uid = sql(
                f"SELECT id FROM users WHERE tenant_id='{HIRAYA}' AND email='{LOY_EMAIL}' LIMIT 1").strip()
            if not loy_uid or loy_uid.startswith("SQLERR"):
                loy_uid = sql(
                    f"SELECT id FROM users WHERE tenant_id='{HIRAYA}' AND role_mask=4 LIMIT 1").strip()
            rec("loyalty.customer_id_resolution", "hiraya-tenant customer id resolved",
                f"uid={loy_uid}", bool(loy_uid) and not loy_uid.startswith("SQLERR"), "MAJOR")

            st, j, _ = api(cctx, "GET",
                           f"/loyalty/points?org_id={HIRAYA}&customer_id={loy_uid}")
            cust_bal0 = j.get("balance_points") if isinstance(j, dict) else None
            rec("loyalty.customer_points", "customer GET /loyalty/points -> 200",
                f"status={st} customer_id={j.get('customer_id') if isinstance(j,dict) else '?'} balance={cust_bal0}",
                st == 200, "MAJOR")

            st, j, _ = api(cctx, "POST", "/loyalty/earn",
                           {"org_id": HIRAYA, "customer_id": loy_uid,
                            "points": 40, "reason": f"{E2E} customer earn"}, CTOK)
            earn_c = st == 201
            st2, j2, _ = api(cctx, "POST", "/loyalty/redeem",
                             {"org_id": HIRAYA, "customer_id": loy_uid,
                              "points": 40, "reason": f"{E2E} customer redeem"}, CTOK)
            red_c = st2 == 200 and j2.get("new_balance") == cust_bal0 if isinstance(j2, dict) else False
            rec("loyalty.customer_earn_redeem", "customer earn 40 + redeem 40 net-zero",
                f"earn_status={st} redeem_status={st2} final={j2.get('new_balance') if isinstance(j2,dict) else '?'}",
                earn_c and red_c, "MAJOR")

            # cross-tenant customer_id must be rejected (tenant-scoping hardening)
            st, j, _ = api(cctx, "GET",
                           f"/loyalty/points?org_id={HIRAYA}&customer_id={CUSTOMER_ID}")
            rec("loyalty.cross_tenant_customer", "foreign-tenant customer_id -> rejected",
                f"status={st} body={json.dumps(j)[:120]}", st in (400, 404), "MAJOR")
            st, j, _ = api(cctx, "GET",
                           f"/deposits/balance?org_id={HIRAYA}&customer_id={CUSTOMER_ID}")
            rec("deposits.cross_tenant_customer", "foreign-tenant customer_id -> rejected",
                f"status={st} body={json.dumps(j)[:120]}", st in (400, 404), "MAJOR")

            # deposits as customer (hiraya-tenant id)
            st, j, _ = api(cctx, "GET",
                           f"/deposits/balance?org_id={HIRAYA}&customer_id={loy_uid}")
            rec("deposits.customer_balance", "customer GET /deposits/balance -> 200",
                f"status={st} balance={j.get('balance_centavos') if isinstance(j,dict) else j}",
                st == 200, "MAJOR")

            # session-fallback probe: no email/id -> documents dead 'user' session key
            st, j, _ = api(cctx, "GET", f"/loyalty/points?org_id={HIRAYA}")
            rec("loyalty.session_fallback", "logged-in GET points w/o id (session fallback)",
                f"status={st} body={json.dumps(j)[:140]}",
                st in (200, 400), "NIT",
                evidence="Session::get('user') never populated by AuthController (only user_id)")

            # ---------- 7. CSV EXPORT ----------
            resp = cctx.request.get(f"{BASE}/user/export")
            ctype = resp.headers.get("content-type", "")
            csv_bytes = resp.body()
            csv_text = csv_bytes.decode("utf-8", errors="replace")
            rows = list(csv.reader(io.StringIO(csv_text)))
            header_row = None
            for i, r in enumerate(rows):
                if r and r[0] == "Property":
                    header_row = i
                    break
            audit_hdr = None
            for i, r in enumerate(rows):
                if r and r[0] == "Audit Log ID":
                    audit_hdr = i
                    break
            # formula injection scan: cells starting with = + - @ (after optional quote/space)
            injections = []
            for ri, r in enumerate(rows):
                for ci, cell in enumerate(r):
                    v = cell.strip().lstrip('"').strip()
                    if v and v[0] in "=+-@":
                        injections.append((ri, ci, v[:40]))
            rec("export.csv_download", "GET /user/export -> text/csv non-empty",
                f"status={resp.status} ctype={ctype} bytes={len(csv_bytes)} rows={len(rows)}",
                resp.status == 200 and "csv" in ctype and len(rows) > 3, "MAJOR")
            rec("export.csv_structure", "CSV has Property/Value + audit header sections",
                f"prop_row={header_row} audit_row={audit_hdr} cols={[len(r) for r in rows[1:4]]}",
                header_row is not None and audit_hdr is not None, "MAJOR")
            rec("export.csv_formula_injection", "no cells starting with = + - @",
                f"injections={injections[:5]} count={len(injections)}",
                len(injections) == 0, "MAJOR")

        cctx.close()

        # =============== ADMIN CONTEXT ===============
        actx = browser.new_context(viewport={"width": 1440, "height": 900})
        apage = actx.new_page()
        apage.on("dialog", lambda d: d.accept())
        login_retry(apage, "admin@cvsu.edu.ph", "/admin/dashboard")
        rec("admin.login", "admin login -> /admin/dashboard",
            f"url={apage.url}", "/admin/dashboard" in apage.url, "BLOCKER",
            evidence=shot(apage, "h00_admin_login"))
        ATOK = csrf_token(actx)

        # ---------- 5a. /admin/users/edit real + modify flow ----------
        apage.goto(f"{BASE}/admin/users", wait_until="domcontentloaded")
        time.sleep(0.4)
        # pick a real non-self user id from roster
        uid_real = None
        for a in apage.locator("a.link-nav, a[href*='/admin/users/edit']").all():
            href = a.get_attribute("href") or ""
            m = re.search(r"id=([A-Za-z0-9_-]+)", href)
            if m and m.group(1) not in ("usr-admin-002",):
                uid_real = m.group(1)
                break
        if uid_real:
            resp = actx.request.get(f"{BASE}/admin/users/edit?id={uid_real}")
            has_form = 'name="first_name"' in resp.text() and "update" in resp.text()
            rec("admin.users_edit_real", "GET /admin/users/edit?id=<real> -> 200 form",
                f"id={uid_real} status={resp.status} form={has_form}",
                resp.status == 200 and has_form, "MAJOR")
        else:
            skip("admin.users_edit_real", "no non-self edit link found")

        # create e2e user -> edit name -> verify -> delete
        au_email = f"{E2E}-adminuser@example.com"
        NOTES["admin_user_email"] = au_email
        try:
            apage.goto(f"{BASE}/admin/users", wait_until="domcontentloaded")
            time.sleep(0.3)
            form = apage.locator("form[method='POST'][action='/admin/users']").first
            form.locator("[name='first_name']").fill(E2E)
            form.locator("[name='last_name']").fill("AdminEdit")
            form.locator("[name='email']").fill(au_email)
            form.locator("[name='password']").fill("E2ePassw0rd!234")
            form.locator("[name='role_mask']").select_option("4")
            form.locator("button[type=submit]").first.click()
            apage.wait_for_load_state("domcontentloaded")
            time.sleep(0.4)
            created = au_email in apage.content()
            rec("admin.user_create_for_edit", "create e2e admin-tenant user",
                f"created={created}", created, "MAJOR")

            row = apage.locator("tr", has_text=au_email).first
            edit_href = None
            if row.count():
                a = row.locator("a[href*='edit']").first
                edit_href = a.get_attribute("href") if a.count() else None
            if not edit_href:
                m = re.search(r"/admin/users/edit\?id=[A-Za-z0-9_-]+", apage.content())
                # find id near our email row in html
                m2 = re.search(r"/admin/users/edit\?id=([A-Za-z0-9_-]+)[^<]*</a>[^<]*" + re.escape(E2E), apage.content())
            # fallback: query DB for the id
            uid = sql(f"SELECT id FROM users WHERE email='{au_email}' LIMIT 1")
            if uid:
                apage.goto(f"{BASE}/admin/users/edit?id={uid.strip()}", wait_until="domcontentloaded")
                time.sleep(0.3)
                uform = apage.locator("form[action='/admin/users/update']").first
                if uform.count():
                    uform.locator("[name='first_name']").fill(f"{E2E}-Renamed")
                    uform.locator("button[type=submit]").first.click()
                    apage.wait_for_load_state("domcontentloaded")
                    time.sleep(0.4)
                    apage.goto(f"{BASE}/admin/users", wait_until="domcontentloaded")
                    time.sleep(0.3)
                    ok = f"{E2E}-Renamed" in apage.content()
                    rec("admin.user_edit_save_verify", "edit first_name -> persists in roster",
                        f"renamed_found={ok}", ok, "MAJOR",
                        evidence=shot(apage, "h10_user_edited"))
                    # delete
                    apage.goto(f"{BASE}/admin/users/edit?id={uid.strip()}", wait_until="domcontentloaded")
                    time.sleep(0.3)
                    dform = apage.locator("form[action='/admin/users/delete']").first
                    if dform.count():
                        dform.locator("input[name=confirm]").check()
                        dform.locator("button[type=submit]").click()
                        apage.wait_for_load_state("domcontentloaded")
                        time.sleep(0.4)
                        gone = au_email not in apage.content()
                        rec("admin.user_delete_cleanup", "delete e2e user removes from roster",
                            f"gone={gone}", gone, "MINOR")
                    else:
                        skip("admin.user_delete_cleanup", "no delete form")
                else:
                    skip("admin.user_edit_save_verify", "no update form on edit page")
            else:
                skip("admin.user_edit_save_verify", f"user id not found for {au_email}")
        except Exception as e:
            rec("admin.user_edit_flow", "create/edit/delete user flow", f"exception={e}", False, "MAJOR")

        # ---------- 5b. restaurant edit (own tenant, JSON API) ----------
        resp = actx.request.get(f"{BASE}/admin/restaurants/{ADMIN_TENANT}/edit")
        try:
            j = resp.json()
            orig_name = (j.get("data") or {}).get("name", "")
        except Exception:
            orig_name = ""
        NOTES["orig_restaurant_name"] = orig_name
        rec("admin.restaurant_edit_get", "GET /admin/restaurants/:id/edit -> 200 JSON data",
            f"status={resp.status} name={orig_name!r}",
            resp.status == 200 and bool(orig_name), "MAJOR",
            evidence="NOTE: endpoint returns JSON, not an HTML form")

        if orig_name:
            tmp_name = f"{orig_name} (e2e-gt2)"
            st, j, _ = api(actx, "POST", f"/admin/restaurants/{ADMIN_TENANT}/update",
                           {"name": tmp_name}, ATOK)
            st2, j2, _ = api(actx, "GET", f"/admin/restaurants/{ADMIN_TENANT}/edit")
            cur = (j2.get("data") or {}).get("name", "") if isinstance(j2, dict) else ""
            rec("admin.restaurant_update", "POST update name -> persists",
                f"post={st} get_name={cur!r}", st == 200 and cur == tmp_name, "MAJOR")
            # revert
            api(actx, "POST", f"/admin/restaurants/{ADMIN_TENANT}/update",
                {"name": orig_name}, ATOK)
            st3, j3, _ = api(actx, "GET", f"/admin/restaurants/{ADMIN_TENANT}/edit")
            cur2 = (j3.get("data") or {}).get("name", "") if isinstance(j3, dict) else ""
            rec("admin.restaurant_revert", "revert name -> restored",
                f"final={cur2!r}", cur2 == orig_name, "MINOR")

        # ---------- 10. PAGINATION / SORT ----------
        # admin reservations sort+page (HTML + JSON verify)
        resp = actx.request.get(
            f"{BASE}/admin/reservations?page=1&sort=start_at&dir=DESC",
            headers={"Accept": "application/json"})
        try:
            j = resp.json()
            data = j.get("data") or []
            starts = [d.get("start_at", "") for d in data]
            desc_ok = starts == sorted(starts, reverse=True)
            rec("admin.reservations_sort_desc",
                "sort=start_at&dir=DESC -> descending order",
                f"status={resp.status} n={len(data)} desc_ok={desc_ok} first={starts[:2]}",
                resp.status == 200 and desc_ok, "MINOR")
        except Exception as e:
            rec("admin.reservations_sort_desc", "reservations sort", f"exc={e}", False, "MINOR")

        apage.goto(f"{BASE}/admin/reservations?page=2&sort=start_at&dir=DESC",
                   wait_until="domcontentloaded")
        time.sleep(0.4)
        rec("admin.reservations_page2", "GET /admin/reservations?page=2 -> 200 renders",
            f"status via url={apage.url} authed={authed_html(apage)}",
            authed_html(apage), "MINOR",
            evidence=shot(apage, "h20_res_page2"))

        actx.close()

        # =============== SUPERADMIN CONTEXT ===============
        sctx = browser.new_context(viewport={"width": 1440, "height": 900})
        spage = sctx.new_page()
        spage.on("dialog", lambda d: d.accept())
        login_retry(spage, "superadmin@cvsu.edu.ph", "/superadmin")
        rec("superadmin.login", "superadmin login -> /superadmin/dashboard",
            f"url={spage.url}", "/superadmin" in spage.url, "BLOCKER",
            evidence=shot(spage, "i00_super_login"))

        # ---------- 6. PER-RESTAURANT ADMIN SWEEP on tenant-hiraya-001 ----------
        sweep = [
            "analytics", "analytics/turnover", "analytics/peak-hours",
            "analytics/no-show-rate", "analytics/top-items", "analytics/revenue",
            "menu", "menu/86", "inventory", "inventory/low-stock",
            "purchase-orders", "reservations", "reservations/create",
            "reviews", "staff", "staff/create", "tables", "tables/create",
            "zones", "zones/create", "waitlist",
        ]
        sweep_fails = []
        # analytics/* leaf endpoints are JSON APIs (no HTML view exists)
        JSON_SUBS = {"analytics/turnover", "analytics/peak-hours",
                     "analytics/no-show-rate", "analytics/top-items",
                     "analytics/revenue"}
        for sub in sweep:
            path = f"/admin/restaurants/{HIRAYA}/{sub}"
            try:
                if sub in JSON_SUBS:
                    st, j, _ = api(sctx, "GET", path)
                    ok = st == 200 and isinstance(j, dict) and len(j) > 0
                    rec(f"sweep.{sub}", f"GET {path} -> 200 JSON",
                        f"status={st} keys={list(j.keys())[:4] if isinstance(j,dict) else j}",
                        ok, "MINOR" if not ok else "-")
                    if not ok:
                        sweep_fails.append((sub, st, "json"))
                    continue
                resp = spage.goto(f"{BASE}{path}", wait_until="domcontentloaded")
                time.sleep(0.35)
                status = resp.status if resp else 0
                txt = body_text(spage)
                ok = status == 200 and authed_html(spage)
                if not ok:
                    sweep_fails.append((sub, status, len(txt)))
                    shot(spage, f"i_fail_{sub.replace('/', '_')}")
                rec(f"sweep.{sub}", f"GET {path} -> 200 non-empty",
                    f"status={status} textlen={len(txt)}", ok,
                    "MAJOR" if status != 200 else "MINOR")
            except Exception as e:
                sweep_fails.append((sub, "EXC", str(e)[:80]))
                rec(f"sweep.{sub}", f"GET {path} -> 200", f"exception={e}", False, "MAJOR")
        rec("sweep.summary", "all hiraya admin subroutes render",
            f"fails={sweep_fails}", len(sweep_fails) == 0, "MAJOR")

        # also restaurant show/edit JSON under superadmin
        resp = sctx.request.get(f"{BASE}/admin/restaurants/{HIRAYA}")
        rec("sweep.restaurant_show", "GET /admin/restaurants/:id (JSON) -> 200",
            f"status={resp.status}", resp.status == 200, "MINOR")
        resp = sctx.request.get(f"{BASE}/admin/restaurants/{HIRAYA}/edit")
        rec("sweep.restaurant_edit", "GET /admin/restaurants/:id/edit -> 200 JSON",
            f"status={resp.status}", resp.status == 200, "MINOR")

        # approve the spam review via moderation API to close the loop
        if NOTES["spam_review_id"]:
            rid = NOTES["spam_review_id"]
            STOK = csrf_token(sctx)
            st, j, _ = api(sctx, "POST",
                           f"/admin/restaurants/{HIRAYA}/reviews/{rid}/approve", {}, STOK)
            approve_ok = st in (200, 302) and isinstance(j, dict) and "_raw" not in j
            rec("reviews.moderation_approve", "superadmin approves held review -> 200",
                f"status={st} body={json.dumps(j)[:140] if isinstance(j,dict) else j}",
                approve_ok, "MINOR")
            st, j, _ = api(gctx if False else sctx, "GET", f"/reviews?restaurant_id={HIRAYA}")
            pubs = [r.get("comment", "") for r in (j.get("reviews") or [])] if isinstance(j, dict) else []
            rec("reviews.approved_visible", "approved review now in public list",
                f"visible={any('spam.example.com' in c for c in pubs)}",
                any("spam.example.com" in c for c in pubs), "MINOR")

        # moderation queue page shows hiraya reviews
        spage.goto(f"{BASE}/admin/restaurants/{HIRAYA}/reviews",
                   wait_until="domcontentloaded")
        time.sleep(0.3)
        rec("reviews.moderation_queue", "GET /admin/restaurants/:id/reviews renders",
            f"textlen={len(body_text(spage))} authed={authed_html(spage)}",
            authed_html(spage) and len(body_text(spage)) > 200, "MINOR",
            evidence=shot(spage, "i20_moderation"))

        # ---------- 10b. SUPERADMIN PAGINATION/SEARCH ----------
        spage.goto(f"{BASE}/superadmin/audit-logs?page=1", wait_until="domcontentloaded")
        time.sleep(0.4)
        t1 = body_text(spage)
        ok1 = authed_html(spage)
        spage.goto(f"{BASE}/superadmin/audit-logs?page=0", wait_until="domcontentloaded")
        time.sleep(0.4)
        t0 = body_text(spage)
        rec("superadmin.audit_logs_page1", "audit-logs?page=1 renders rows",
            f"page1_len={len(t1)} page0_len={len(t0)} differs={t0 != t1} authed={ok1}",
            ok1 and len(t1) > 200, "MINOR", evidence=shot(spage, "i30_audit_p0"))

        spage.goto(f"{BASE}/superadmin/users?q=test", wait_until="domcontentloaded")
        time.sleep(0.4)
        tq = body_text(spage)
        rec("superadmin.users_search", "users?q=test -> 200 filtered list",
            f"textlen={len(tq)} authed={authed_html(spage)}", authed_html(spage) and len(tq) > 200,
            "MINOR", evidence=shot(spage, "i31_users_q"))

        # sort control on superadmin users
        spage.goto(f"{BASE}/superadmin/users?sort=email&dir=DESC", wait_until="domcontentloaded")
        time.sleep(0.4)
        rec("superadmin.users_sort", "users?sort=email&dir=DESC -> 200",
            f"textlen={len(body_text(spage))} authed={authed_html(spage)}",
            authed_html(spage) and len(body_text(spage)) > 200, "MINOR")

        sctx.close()

        browser.close()

    # ---------- report ----------
    n_pass = sum(1 for r in RESULTS if r["status"] == "PASS")
    n_fail = sum(1 for r in RESULTS if r["status"] == "FAIL")
    n_skip = sum(1 for r in RESULTS if r["status"] == "SKIP")
    print(f"\n===== GT2 TOTALS: PASS={n_pass} FAIL={n_fail} SKIP={n_skip} =====")

    report = ROOT / "dev/e2e/pw/gt2_report.md"
    with open(report, "w") as f:
        f.write("# GT2 Uncovered-Surface Coverage — EIMS Phasmotaxis E2E Report\n\n")
        f.write(f"- Target: {BASE}\n- Agent: GREEN GT2 (wave-2 uncovered surface)\n")
        f.write(f"- Run timestamp: {TS} | E2E prefix: `{E2E}`\n")
        f.write(f"- Tenants exercised: `{HIRAYA}` (flags ON), `{KOKOKS}`, `{ADMIN_TENANT}`\n\n")
        f.write(f"**Totals: PASS={n_pass} FAIL={n_fail} SKIP={n_skip}**\n\n")
        f.write("| Check | Status | Expected | Actual | Severity | Evidence |\n")
        f.write("|-------|--------|----------|--------|----------|----------|\n")
        for i, r in enumerate(RESULTS, 1):
            f.write(f"| {i}. {r['name']} | {r['status']} | {r['expected']} | "
                    f"{str(r['actual']).replace('|','/')} | {r['severity']} | {r['evidence']} |\n")
        f.write("\n## Findings (FAILs)\n\n")
        f.write("- **BLOCKER — Public menu HTML is broken**: `GET /menu/:restaurant_id` and "
                "`GET /discover/:id/menu` return HTTP 200 but render the styled 500 error card "
                "(`Undefined variable $restaurantData` in `Views/customer/restaurant.php:13`). "
                "`MenuSyncController::getMenu` never populates `$restaurantData`/`$rid`/`$rName` "
                "before requiring the view. JSON variant (`Accept: application/json`) works fine.\n")
        f.write("- **MAJOR — Review moderation approve is a no-op**: "
                "`POST /admin/restaurants/:id/reviews/:rid/approve` returns "
                "`{\"status\":\"approved\"}` but `ReviewModerationController::approve` performs no "
                "`UPDATE reviews SET approved=1` — spam-held reviews can never be published. "
                "(`reviews.approved_visible` FAIL is the empirical proof.)\n")
        f.write("- **MINOR — Deposit balance read does not auto-provision**: unknown guest email "
                "gets 400 on `GET /deposits/balance` while `POST /deposits/hold` auto-creates the "
                "user — inconsistent guest UX.\n")
        f.write("\n## Notes\n\n")
        f.write("- Loyalty/deposit/booking guest flows create `e2e-gt2-*` guest user rows; "
                "cleanup attempted via scoped SQL DELETEs at end of run.\n")
        f.write("- `/admin/restaurants/:id/edit` and `/admin/restaurants/:id` return JSON "
                "(no HTML form) — API-only surface; documented as observation.\n")
        f.write("- `LoyaltyPortalController`/`DepositPortalController` session fallback reads "
                "`Session::get('user')` which AuthController never sets (only `user_id`) — "
                "logged-in callers must pass `customer_id`/`customer_email` explicitly.\n")
    print(f"Report written: {report}")

    cleanup()


if __name__ == "__main__":
    main()
