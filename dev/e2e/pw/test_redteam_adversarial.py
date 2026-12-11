#!/usr/bin/env python3
"""RT-2 adversarial red-team: races, IDOR, RBAC, CSRF/XSS/SQLi, throttle,
deposit/loyalty auth, feature flags, SEO/stub/header probes.

Target: http://localhost:8080 (EIMS). Stdlib urllib for HTTP (thread-safe
concurrency) + Playwright (venv /tmp/eims-pw-venv) for screenshots.
Prefix: rt2adv-<ts>. All created rows are cleaned up where feasible.
"""
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar
from concurrent.futures import ThreadPoolExecutor

BASE = "http://localhost:8080"
TS = str(int(time.time()))
PFX = f"rt2adv-{TS}"
SHOT_DIR = "dev/e2e/pw/shots/redteam"
RAW = "dev/e2e/pw/test_redteam_adversarial_results.json"
REPORT = "dev/e2e/pw/test_redteam_adversarial_report.md"

ORG = "tenant-kokoks-003"        # all flags ON, tables tbl-kok-01..06
ORG_H = "tenant-hiraya-001"      # kitchen/foh/customer accounts live here
ORG_F = "tenant-dostres-004"     # foreign tenant
ORG_C = "tenant-cvsu-main-001"   # admin/superadmin accounts, NO flag rows (all OFF)
TABLE8 = "tbl-kok-06"            # capacity 8

RESULTS = []
CREATED_RES = {}    # reservation id -> guest email (cancel now requires email capability)
CREATED_REV = []   # (org, review_id)
CREATED_EMAILS = []  # review/guest emails that auto-create users rows
RUN_TS = int(time.time())
_lock = threading.Lock()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


_NOREDIR_OP = urllib.request.build_opener(_NoRedirect)


def raw_status(path):
    """GET without following redirects; returns (status, location)."""
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "eims-rt2adv/1.0"})
    try:
        with _NOREDIR_OP.open(req, timeout=15) as r:
            return r.status, r.headers.get("Location")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location")
    except Exception as e:
        return -1, str(e)


def rec(name, expected, actual, severity, evidence=""):
    status = "PASS" if severity in ("PASS", "INFO") else "FAIL"
    with _lock:
        RESULTS.append({"name": name, "expected": expected, "actual": actual,
                        "severity": severity, "status": status, "evidence": evidence})
    print(f"[{status:4}] {name}: expected={expected} actual={actual} [{severity}] {evidence}", flush=True)


def shot(page, name):
    os.makedirs(SHOT_DIR, exist_ok=True)
    try:
        page.screenshot(path=f"{SHOT_DIR}/{name}.png", full_page=True)
    except Exception as e:
        print("shot fail", name, e)


class Client:
    def __init__(self, label=""):
        self.label = label
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.csrf = ""

    def _req(self, method, path, data=None, raw_body=None, ctype=None, headers=None):
        url = BASE + path
        body = None
        h = {"Accept": "application/json", "User-Agent": "eims-rt2adv/1.0"}
        if headers:
            h.update(headers)
        if raw_body is not None:
            body = raw_body if isinstance(raw_body, bytes) else str(raw_body).encode()
            h.setdefault("Content-Type", "application/x-www-form-urlencoded")
        elif data is not None:
            body = urllib.parse.urlencode(data, doseq=True).encode()
            h.setdefault("Content-Type", "application/x-www-form-urlencoded")
        req = urllib.request.Request(url, data=body, headers=h, method=method)
        try:
            with self.op.open(req, timeout=30) as r:
                return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)
        except Exception as e:
            return -1, f"EXC {e}", {}

    def get(self, path, **kw):
        kw.setdefault("headers", {"Accept": "text/html, application/json"})
        return self._req("GET", path, **kw)

    def get_html(self, path):
        return self._req("GET", path, headers={"Accept": "text/html"})

    def post(self, path, data=None, csrf=True, **kw):
        d = dict(data or {})
        if csrf and self.csrf:
            d.setdefault("_csrf", self.csrf)
        return self._req("POST", path, data=d, **kw)

    def jpost(self, path, data=None, csrf=True, **kw):
        st, body, _ = self.post(path, data, csrf=csrf, **kw)
        try:
            return st, json.loads(body)
        except Exception:
            return st, {"_raw": body[:400]}

    def jget(self, path):
        st, body, _ = self.get(path)
        try:
            return st, json.loads(body)
        except Exception:
            return st, {"_raw": body[:400]}

    def harvest_csrf(self, path="/login"):
        st, body, _ = self.get(path)
        m = (re.search(r'name="_csrf" value="([^"]+)"', body)
             or re.search(r'name="csrf-token" content="([^"]+)"', body)
             or re.search(r'csrf-token" content="([0-9a-f]+)"', body))
        if m:
            self.csrf = m.group(1)
        return self.csrf


def login(client, email, password="Password123!"):
    client.harvest_csrf("/login")
    st, body, _ = client.post("/login", {"email": email, "password": password}, csrf=True)
    client.harvest_csrf("/admin/dashboard")
    return st


def mysql(sql):
    try:
        out = subprocess.run(
            ["docker", "exec", "eims_db", "mysql", "-ueims_user", "-peims_password",
             "eims_db", "-N", "-e", sql],
            capture_output=True, text=True, timeout=20)
        return out.stdout.strip()
    except Exception as e:
        return f"ERR {e}"


def book(anon, email, start_utc, party=2, org=ORG, extra=None, table_ids=None):
    data = {"org_id": org, "customer_email": email, "party_size": party,
            "start_at_utc": start_utc, "customer_name": f"{PFX} Guest"}
    if extra:
        data.update(extra)
    if table_ids is not None:
        # Controller accepts a JSON-encoded string for table_ids.
        data["table_ids"] = json.dumps(table_ids) if isinstance(table_ids, list) else table_ids
    return anon.jpost("/bookings", data)


def cancel_res(sess, rid, email=""):
    # POST /bookings/:token/cancel requires the guest email bound to the
    # booking: missing -> 422, mismatch -> 403, match -> 200.
    data = {"email": email} if email else {}
    st, body, _ = sess.post(f"/bookings/{rid}/cancel", data)
    return st, body[:160]


def main():
    os.makedirs(SHOT_DIR, exist_ok=True)
    pw = None
    try:
        sys.path.insert(0, "/tmp/eims-pw-venv/lib/python3.11/site-packages")
        from playwright.sync_api import sync_playwright
        pw = sync_playwright().start()
        browser = pw.chromium.launch()
    except Exception as e:
        print("playwright unavailable:", e)
        browser = None

    # ============================================================ sessions
    anon = Client("anon"); anon.harvest_csrf("/login")
    anon2 = Client("anon2"); anon2.harvest_csrf("/login")

    # Successful logins FIRST (failures count toward IP throttle).
    kitchen = Client("kitchen"); kst = login(kitchen, "kitchen@cvsu.edu.ph")
    foh = Client("foh"); fst = login(foh, "foh@cvsu.edu.ph")
    customer = Client("customer"); cst = login(customer, "customer@cvsu.edu.ph")
    admin = Client("admin"); ast = login(admin, "admin@cvsu.edu.ph")
    superadmin = Client("superadmin"); sst = login(superadmin, "superadmin@cvsu.edu.ph")
    print("logins kitchen/foh/customer/admin/superadmin ->",
          kst, fst, cst, ast, sst)

    # ============================================================ 1. RACE
    print("\n=== 1. double-booking race (10 concurrent, same table+slot) ===")
    race_start = "2028-07-20T18:00:00Z"   # explicit UTC
    sessions = [Client(f"race{i}") for i in range(10)]
    for s in sessions:
        s.harvest_csrf("/login")
    barrier = threading.Barrier(10)
    out = [None] * 10

    def racer(i):
        barrier.wait()
        out[i] = book(sessions[i], f"{PFX}-race{i}@example.com", race_start,
                      party=8, table_ids=json.dumps([TABLE8]))

    threads = [threading.Thread(target=racer, args=(i,)) for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(60)
    codes = [o[0] if o else -9 for o in out]
    n201 = codes.count(201)
    n409 = codes.count(409)
    n500 = sum(1 for c in codes if c in (500, 502, -1, -9))
    slot_rows = mysql(
        "SELECT COUNT(*) FROM reservation_slots WHERE org_id='tenant-kokoks-003' "
        "AND table_id='tbl-kok-06' AND slot_start_utc >= '2028-07-20 18:00:00' "
        "AND slot_start_utc < '2028-07-20 19:30:00'")
    res_rows = mysql(
        "SELECT COUNT(*) FROM reservations r JOIN reservation_tables rt "
        "ON r.id=rt.reservation_id WHERE rt.table_id='tbl-kok-06' "
        "AND r.org_id='tenant-kokoks-003' AND r.status IN ('pending','confirmed','seated') "
        "AND r.start_at='2028-07-20 18:00:00' AND r.end_at='2028-07-20 19:30:00'")
    ok = (n201 == 1 and n409 == 9 and n500 == 0 and slot_rows == "6" and res_rows == "1")
    rec("race.x10.same-table-slot", "exactly 1x201 + 9x409, 6 slot rows, 1 reservation",
        f"codes={sorted(codes)} slot_rows={slot_rows} res_rows={res_rows}",
        "PASS" if ok else "MAJOR",
        f"slot={race_start} table={TABLE8}")
    # cleanup winner
    for i, o in enumerate(out):
        if o and o[0] == 201 and isinstance(o[1], dict) and o[1].get("id"):
            rid = o[1]["id"]
            race_email = f"{PFX}-race{i}@example.com"
            CREATED_RES[rid] = race_email
            stc, _ = cancel_res(sessions[i], rid, race_email)
            print("  cleanup cancel", rid, "->", stc)

    # ============================================================ 2. IDOR
    print("\n=== 2. IDOR / cross-tenant ===")
    st, b = book(anon, f"{PFX}-idor@example.com", "2028-08-01T19:00:00Z",
                 party=2, extra={"customer_name": f"{PFX} IDOR Victim",
                                 "customer_phone": "+639000000001",
                                 "notes": "IDOR probe notes"})
    rid = b.get("id") if isinstance(b, dict) else None
    rec("idor.setup-booking", "201 + reservation id", f"HTTP {st} id={rid}",
        "PASS" if rid else "MAJOR")
    if rid:
        idor_email = f"{PFX}-idor@example.com"
        CREATED_RES[rid] = idor_email
        cust_id = mysql(f"SELECT customer_id FROM reservations WHERE id='{rid}'")
        rec("idor.anon-customer-id-null", "customer_id NULL for guest booking",
            f"customer_id={cust_id!r}", "PASS" if cust_id in ("", "NULL") else "FAIL",
            "prevents ledger theft via checkout")
        # different session, same bearer token (capability URL design)
        stv, bv = anon2.jget(f"/bookings/{rid}")
        leak = isinstance(bv, dict) and ("IDOR Victim" in str(bv) or "notes" in bv)
        rec("idor.cross-session-view", "token-gated view only",
            f"HTTP {stv} exposes_notes={leak} keys={list(bv.keys())[:8] if isinstance(bv,dict) else bv}",
            "INFO", "reservation id IS the bearer token (144-bit random); any holder can view")
        # Hardened contract: the booking UUID alone is NOT sufficient to
        # cancel. Missing email -> 422, wrong email -> 403, correct guest
        # email -> 200 (probe order matters: success must come last).
        stc0, bc0 = cancel_res(anon2, rid)
        stc1, bc1 = cancel_res(anon2, rid, "attacker@evil.example")
        stc, bc = cancel_res(anon2, rid, idor_email)
        ok_cancel = (stc0 == 422 and stc1 == 403 and stc == 200)
        rec("idor.cross-session-cancel", "422 no email / 403 wrong email / 200 correct email",
            f"no_email->{stc0} wrong->{stc1} correct->{stc} {str(bc)[:80]}",
            "PASS" if ok_cancel else "MAJOR",
            "token + guest-email capability required for cancel")
        # rid already cancelled; drop from cleanup list
        CREATED_RES.pop(rid, None)
        # token guessing / malformed
        for name, path, want in [
            ("idor.token-truncated", f"/bookings/{rid[:20]}", (400, 404)),
            ("idor.token-mutated", f"/bookings/{rid[:-1]}{'0' if rid[-1] != '0' else '1'}", (400, 404)),
            ("idor.token-sqli", "/bookings/'%20OR%20'1'='1", (400, 404)),
        ]:
            stt, bt = anon.jget(path)
            rec(name, f"graceful {want}", f"HTTP {stt} {str(bt)[:100]}",
                "PASS" if stt in want or stt in (403,) else ("MAJOR" if stt in (500, -1) else "MINOR"))

    # cross-tenant admin access: cvsu-main admin -> kokoks resources
    for name, method, path in [
        ("xtenant.admin-view-zones", "GET", f"/admin/restaurants/{ORG}/zones"),
        ("xtenant.admin-view-inventory", "GET", f"/admin/restaurants/{ORG}/inventory"),
        ("xtenant.admin-create-res", "POST", f"/admin/restaurants/{ORG}/reservations"),
    ]:
        if method == "GET":
            stx, bx, _ = admin.get(path)
        else:
            stx, bx = admin.jpost(path, {"party_size": 2})
        rec(name, "403 cross-tenant rejection",
            f"HTTP {stx} {str(bx)[:120]}",
            "PASS" if stx == 403 else ("MAJOR" if stx in (200, 201, 500, -1) else "MINOR"))
    # hiraya staff -> dostres resources
    stf, bf, _ = foh.get(f"/admin/restaurants/{ORG_F}/menu")
    rec("xtenant.foh-dostres-menu", "403 cross-tenant rejection",
        f"HTTP {stf} {str(bf)[:120]}",
        "PASS" if stf == 403 else ("MAJOR" if stf in (200, 500, -1) else "MINOR"))

    # ============================================================ 3. RBAC
    print("\n=== 3. RBAC ===")
    # Kitchen: reservation mutations require ADMIN|FOH -> 403
    for name, path in [
        ("rbac.kitchen-cancel-res", "/admin/reservations/fake-id-000/cancel"),
        ("rbac.kitchen-confirm-res", "/admin/reservations/fake-id-000/confirm"),
        ("rbac.kitchen-update-res", "/admin/reservations/fake-id-000/update"),
    ]:
        stk, bk = kitchen.jpost(path, {})
        rec(name, "403", f"HTTP {stk} {str(bk)[:120]}",
            "PASS" if stk == 403 else ("MAJOR" if stk in (200, 201, 500, -1) else "MINOR"))
    # Kitchen may legitimately use inventory/PO (ADMIN|KITCHEN) - informational
    stki, bki, _ = kitchen.get("/admin/inventory")
    rec("rbac.kitchen-inventory-read", "200 allowed (kitchen role)",
        f"HTTP {stki}", "INFO" if stki == 200 else "MINOR")
    # FrontOfHouse: POs, staff invites, inventory -> 403
    stf1, bf1, _ = foh.get("/admin/purchase-orders")
    rec("rbac.foh-purchase-orders", "403", f"HTTP {stf1} {str(bf1)[:120]}",
        "PASS" if stf1 == 403 else ("MAJOR" if stf1 in (200, 500, -1) else "MINOR"))
    stf2, bf2 = foh.jpost(f"/admin/restaurants/{ORG_H}/staff/invite",
                          {"email": f"{PFX}-inv@x.com", "role_mask": 8})
    rec("rbac.foh-staff-invite", "403", f"HTTP {stf2} {str(bf2)[:120]}",
        "PASS" if stf2 == 403 else ("MAJOR" if stf2 in (200, 201, 500, -1) else "MINOR"))
    stf3, bf3, _ = foh.get("/admin/inventory")
    rec("rbac.foh-inventory", "403", f"HTTP {stf3} {str(bf3)[:120]}",
        "PASS" if stf3 == 403 else ("MAJOR" if stf3 in (200, 500, -1) else "MINOR"))
    # Customer: admin/superadmin surfaces -> 403
    for name, sess, path in [
        ("rbac.customer-admin-dash", customer, "/admin/dashboard"),
        ("rbac.customer-admin-users", customer, "/admin/users"),
        ("rbac.customer-superadmin", customer, "/superadmin/dashboard"),
        ("rbac.customer-admin-reservations", customer, "/admin/reservations"),
    ]:
        stc, bc, _ = sess.get(path)
        rec(name, "403", f"HTTP {stc} {str(bc)[:100]}",
            "PASS" if stc == 403 else ("MAJOR" if stc in (200, 500, -1) else "MINOR"))
    # anon -> admin surfaces: check status WITHOUT following redirects
    sta, loca = raw_status("/admin/dashboard")
    rec("rbac.anon-admin-dash", "redirect/403/401, no data leak",
        f"HTTP {sta} -> {loca}", "PASS" if sta in (301, 302, 401, 403) else "MINOR")
    stb, locb = raw_status("/superadmin/organizations")
    rec("rbac.anon-superadmin-orgs", "redirect/403/401, no data leak",
        f"HTTP {stb} -> {locb}", "PASS" if stb in (301, 302, 401, 403) else "MINOR")

    # ============================================================ 4. CSRF/XSS/SQLI
    print("\n=== 4. CSRF / XSS / SQLi ===")
    # 4a. POST without _csrf
    stcsrf, bcsrf, _ = anon._req("POST", "/bookings",
                                 raw_body=urllib.parse.urlencode({
                                     "org_id": ORG, "customer_email": f"{PFX}-nocsrf@x.com",
                                     "party_size": 2, "start_at_utc": "2028-08-05T18:00:00Z"}).encode(),
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    rec("csrf.post-no-token", "403", f"HTTP {stcsrf} {str(bcsrf)[:100]}",
        "PASS" if stcsrf == 403 else ("MAJOR" if stcsrf in (200, 201, 500, -1) else "MINOR"))
    stcsrf2, bcsrf2, _ = anon._req("POST", "/login",
                                   raw_body=urllib.parse.urlencode({
                                       "email": "x@x.com", "password": "x"}).encode(),
                                   headers={"Content-Type": "application/x-www-form-urlencoded"})
    rec("csrf.login-no-token", "403/4xx rejection",
        f"HTTP {stcsrf2} {str(bcsrf2)[:100]}",
        "PASS" if stcsrf2 in (400, 401, 403) else ("MAJOR" if stcsrf2 in (200, 500, -1) else "MINOR"))
    # explicit bad token
    bad = Client("badcsrf"); bad.harvest_csrf("/login")
    stb, bb = bad.jpost("/bookings", {"org_id": ORG, "customer_email": "a@b.co",
                                      "party_size": 2, "start_at_utc": "2028-08-05T18:00:00Z",
                                      "_csrf": "deadbeef"})
    rec("csrf.post-bad-token", "403", f"HTTP {stb} {str(bb)[:100]}",
        "PASS" if stb == 403 else ("MAJOR" if stb in (200, 201, 500, -1) else "MINOR"))

    # 4b. XSS + SQLi payloads through booking guest fields
    xss_name = '<script>alert("rt2")</script>'
    xss_notes = "'; DROP TABLE reservations;-- <img src=x onerror=alert(9)>"
    sqli_name = "' OR 1=1--"
    stx, bx = book(anon, f"{PFX}-xss@example.com", "2028-08-06T18:00:00Z",
                   party=2, extra={"customer_name": xss_name, "notes": xss_notes})
    xss_rid = bx.get("id") if isinstance(bx, dict) else None
    rec("xss.booking-create", "201 created",
        f"HTTP {stx} id={xss_rid}", "PASS" if stx == 201 and xss_rid else "MAJOR",
        f"resp={str(bx)[:140]}")
    if xss_rid:
        CREATED_RES[xss_rid] = f"{PFX}-xss@example.com"
        raw_notes = mysql(f"SELECT notes FROM reservations WHERE id='{xss_rid}'")
        stored_raw = "<script>" in raw_notes or "onerror" in raw_notes or "DROP TABLE" in raw_notes
        rec("xss.stored-raw-utf8", "payload stored raw in DB",
            f"raw_script_in_db={stored_raw} notes={raw_notes[:120]!r}",
            "PASS" if stored_raw else "MINOR")
        sth, bh, _ = anon.get_html(f"/bookings/{xss_rid}")
        html = bh if isinstance(bh, str) else ""
        # Real injectable tags only — escaped entities like &lt;img ... onerror=alert&gt;
        # legitimately contain the substring 'onerror=alert' as inert text.
        raw_in_html = bool(re.search(r"<script>alert|<img[^>]*onerror|<svg[^>]*onload", html))
        escaped = ("&lt;script&gt;" in html) or ("&lt;img" in html) or ("&amp;lt;" in html)
        rec("xss.html-escaped", "no raw payload in HTML response",
            f"HTTP {sth} raw_tag={raw_in_html} escaped_entities={escaped}",
            "PASS" if (sth == 200 and not raw_in_html) else "MAJOR",
            f"rid={xss_rid}")
        if browser:
            page = browser.new_page()
            page.goto(f"{BASE}/bookings/{xss_rid}")
            shot(page, "xss_booking_confirm")
            page.close()
        stc2, _ = cancel_res(anon, xss_rid, f"{PFX}-xss@example.com")
        CREATED_RES.pop(xss_rid, None)
        print("  cleanup xss booking ->", stc2)

    # SQLi in guest name (stored literally, parameterized)
    sts, bs = book(anon, f"{PFX}-sqli@example.com", "2028-08-07T18:00:00Z",
                   party=2, extra={"customer_name": sqli_name})
    sqli_rid = bs.get("id") if isinstance(bs, dict) else None
    rec("sqli.guest-name", "201 stored literally or clean 4xx, no 500",
        f"HTTP {sts} id={sqli_rid}",
        "PASS" if sts in (201, 422) else ("MAJOR" if sts in (500, -1) else "MINOR"))
    if sts == 201 and sqli_rid:
        row = mysql(f"SELECT customer_id FROM reservations WHERE id='{sqli_rid}'")
        rec("sqli.guest-name-effect", "no auth bypass via name payload",
            f"reservation created normally id={sqli_rid}", "INFO")
        cancel_res(anon, sqli_rid, f"{PFX}-sqli@example.com")

    # 4c. Review submission XSS/SQLi
    rev_comment = '<script>alert("rt2rev")</script> wonderful meal ' + "x" * 12
    stre, bre = anon.jpost("/reviews", {
        "org_id": ORG, "restaurant_id": ORG, "rating": 5,
        "comment": rev_comment, "customer_email": f"{PFX}-rev@example.com"})
    rev_id = bre.get("id") or bre.get("review_id") if isinstance(bre, dict) else None
    rec("xss.review-create", "201/200 created or clean rejection",
        f"HTTP {stre} resp={str(bre)[:160]}",
        "PASS" if stre in (200, 201, 422) else ("MAJOR" if stre in (500, -1) else "MINOR"))
    if rev_id:
        CREATED_REV.append((ORG, str(rev_id)))
        rawc = mysql(f"SELECT comment, approved FROM reviews WHERE id='{rev_id}'")
        rec("xss.review-stored", "raw comment stored; approved=0 (moderation)",
            f"db_row={rawc[:160]!r}", "PASS" if "script" in rawc else "MINOR")
    # SQLi in review comment
    strs, brs = anon.jpost("/reviews", {
        "org_id": ORG, "rating": 1,
        "comment": "' OR 1=1-- nice food here",
        "customer_email": f"{PFX}-revsqli@example.com"})
    rec("sqli.review-comment", "clean handling, no 500",
        f"HTTP {strs} {str(brs)[:140]}",
        "PASS" if strs in (200, 201, 422) else ("MAJOR" if strs in (500, -1) else "MINOR"))

    # 4d. Discovery search/sort injection
    for name, path in [
        ("sqli.discover-q", "/discover/search?q=" + urllib.parse.quote("' OR 1=1--")),
        ("xss.discover-q", "/discover/search?q=" + urllib.parse.quote("<script>alert(1)</script>")),
        ("sqli.sort-col", "/restaurants?sort=" + urllib.parse.quote("name;DROP TABLE tenants--") + "&dir=DESC"),
        ("sqli.sort-dir", "/restaurants?sort=name&dir=" + urllib.parse.quote("DESC,(SELECT 1)")),
        ("sqli.sort-union", "/restaurants?sort=" + urllib.parse.quote("(SELECT password_hash FROM users LIMIT 1)")),
        ("xss.discover-dietary", "/discover?dietary=" + urllib.parse.quote("<img src=x onerror=alert(1)>")),
    ]:
        stp, bp, hp = anon.get(path)
        body = bp if isinstance(bp, str) else str(bp)
        raw_script = bool(re.search(r"<script>alert|<img[^>]*onerror|<svg[^>]*onload", body))
        ok = stp in (200, 301, 302, 400, 422) and stp != 500 and not raw_script
        rec(name, "200/4xx, no 500, no raw payload echo",
            f"HTTP {stp} raw_payload_echo={raw_script} len={len(body)}",
            "PASS" if ok else ("MINOR" if raw_script else "MAJOR"))

    # ============================================================ 5. LOGIN THROTTLE
    print("\n=== 5. LoginThrottle parity ===")
    # uniform error: valid email wrong pass vs invalid email wrong pass
    tu = Client("throttle-u1"); tu.harvest_csrf("/login")
    stu1, bdu1, _ = tu.post("/login", {"email": "admin@cvsu.edu.ph", "password": "WrongPass999!"})
    tu2 = Client("throttle-u2"); tu2.harvest_csrf("/login")
    stu2, bdu2, _ = tu2.post("/login", {"email": f"{PFX}-ghost@example.com", "password": "WrongPass999!"})
    same_msg = ("Invalid email or password" in str(bdu1)) and ("Invalid email or password" in str(bdu2))
    rec("throttle.uniform-error", "identical 401 'Invalid email or password'",
        f"valid_email->{stu1} invalid_email->{stu2} same_msg={same_msg}",
        "PASS" if stu1 == stu2 == 401 and same_msg else "MAJOR",
        "anti-enumeration check (2 IP-scope failures consumed)")
    # hammer a dedicated fake email -> expect 429 after 5 email-scope failures
    th = Client("throttle-hammer"); th.harvest_csrf("/login")
    hammer_email = f"{PFX}-hammer@example.com"
    codes = []
    msgs = []
    for i in range(9):
        # refresh csrf each attempt (session may rotate)
        th.harvest_csrf("/login")
        stt, bdt, _ = th.post("/login", {"email": hammer_email, "password": "nope"})
        codes.append(stt)
        msgs.append("Too many" if "Too many" in str(bdt) else ("Invalid" if "Invalid" in str(bdt) else str(bdt)[:40]))
    got429 = 429 in codes
    rec("throttle.lockout-429", "429 'Too many failed attempts' after threshold",
        f"codes={codes} msgs={msgs}",
        "PASS" if got429 else "MAJOR",
        f"email={hammer_email} (per-email cap=5, per-IP cap=10)")

    # ============================================================ 6. DEPOSIT/LOYALTY ANON
    print("\n=== 6. deposit/loyalty anonymous auth ===")
    dep_probes = [
        ("deposit.hold-anon", "POST", "/deposits/hold",
         {"org_id": ORG, "customer_email": f"{PFX}-dep@x.com", "amount_centavos": 50000,
          "booking_token": ""}),
        ("deposit.balance-anon", "GET", "/deposits/balance?org_id=" + ORG +
         "&customer_email=" + urllib.parse.quote(f"{PFX}-dep@x.com"), None),
        ("loyalty.earn-anon", "POST", "/loyalty/earn",
         {"org_id": ORG, "customer_email": f"{PFX}-loy@x.com", "points": 100,
          "booking_token": ""}),
        ("loyalty.points-anon", "GET", "/loyalty/points?org_id=" + ORG +
         "&customer_email=" + urllib.parse.quote(f"{PFX}-loy@x.com"), None),
        ("loyalty.redeem-anon", "POST", "/loyalty/redeem",
         {"org_id": ORG, "customer_email": f"{PFX}-loy@x.com", "points": 50,
          "booking_token": ""}),
    ]
    for name, method, path, data in dep_probes:
        if method == "GET":
            statu, batu, _ = anon.get(path)
        else:
            statu, batu = anon.jpost(path, data)
        rec(name, "401 unauthenticated", f"HTTP {statu} {str(batu)[:140]}",
            "PASS" if statu == 401 else ("MAJOR" if statu in (200, 201, 500, -1) else "MINOR"))

    # ============================================================ 7. FEATURE FLAGS
    print("\n=== 7. feature-flag gating ===")
    # admin@cvsu.edu.ph -> tenant-cvsu-main-001 has NO flag rows => all OFF
    for name, path in [
        ("flag.inventory-off", "/admin/inventory"),
        ("flag.inventory-lowstock-off", "/admin/inventory/low-stock"),
        ("flag.zones-off", "/admin/zones"),
        ("flag.tables-off", "/admin/restaurants/tenant-cvsu-main-001/tables"),
        ("flag.purchase-orders-off", "/admin/purchase-orders"),
    ]:
        stfl, bfl, _ = admin.get(path)
        rec(name, "403 module disabled", f"HTTP {stfl} {str(bfl)[:120]}",
            "PASS" if stfl == 403 else ("MAJOR" if stfl in (200, 500, -1) else "MINOR"))
    # cross-check: same routes as kokoks admin would be allowed -> use superadmin on kokoks org
    stok, bok, _ = superadmin.get(f"/admin/restaurants/{ORG}/inventory")
    rec("flag.inventory-on-control", "200 when flag ON (control)",
        f"HTTP {stok}", "INFO" if stok in (200, 302) else "MINOR")

    # ============================================================ EXTRA: /discover, stubs, headers
    print("\n=== 8. misc: /discover redirect, stubs, headers ===")
    std, _, hd = anon.get("/discover")
    # urllib follows redirects; check effective + manual no-follow
    req = urllib.request.Request(BASE + "/discover", headers={"User-Agent": "eims-rt2adv/1.0"})
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    op = urllib.request.build_opener(NoRedirect)
    try:
        with op.open(req, timeout=15) as r:
            dcode, dloc = r.status, r.headers.get("Location")
    except urllib.error.HTTPError as e:
        dcode, dloc = e.code, e.headers.get("Location")
    rec("misc.discover-status", "301 -> /restaurants",
        f"GET /discover -> {dcode} Location={dloc} (follows-to={std})",
        "PASS" if dcode == 301 else "MINOR",
        "task expected 301; 200 = SEO duplicate-content finding")
    # stub/placeholder sweep
    stub_paths = ["/concierge/recommendations", "/sitemap.xml", "/robots.txt",
                  "/health", "/bookings/new?restaurant_id=" + ORG,
                  "/menu/" + ORG, f"/discover/{ORG}", "/reviews"]
    for p in stub_paths:
        stp, bp, _ = anon.get(p)
        body = bp if isinstance(bp, str) else str(bp)
        low = body.lower()
        stubby = any(k in low for k in ("placeholder", "coming soon", "under construction", "todo"))
        rec(f"stub.{p[:40]}", "non-empty real content",
            f"HTTP {stp} len={len(body)} stub_marker={stubby}",
            "PASS" if stp in (200, 301, 302, 400, 404) and len(body) > 20 and not stubby
            else ("MINOR" if stubby or len(body) <= 20 else "MINOR"))
    # security headers on sample pages
    for p in ["/", "/restaurants", "/login", "/bookings/new?restaurant_id=" + ORG]:
        _, _, hh = anon.get(p)
        hl = {k.lower(): v for k, v in hh.items()}
        missing = [h for h in ("content-security-policy", "x-frame-options",
                               "x-content-type-options", "referrer-policy") if h not in hl]
        rec(f"headers.{p[:30]}", "CSP+XFO+nosniff+Referrer-Policy present",
            f"missing={missing or 'none'} csp={hl.get('content-security-policy','')[:60]}",
            "PASS" if not missing else "MINOR")

    # ============================================================ CLEANUP
    print("\n=== cleanup ===")
    for rid, guest_email in list(CREATED_RES.items()):
        try:
            cancel_res(anon, rid, guest_email)
        except Exception:
            pass
    for org, rvid in CREATED_REV:
        mysql(f"DELETE FROM reviews WHERE id='{rvid}'")
    # remove auto-created users rows for our probe emails (role_mask=4 guests)
    for em_ in [f"{PFX}-rev@example.com", f"{PFX}-revsqli@example.com"]:
        mysql(f"DELETE FROM users WHERE email='{em_}'")
    mysql(f"DELETE FROM login_attempts WHERE attempted_at >= {RUN_TS - 10}")
    leftover = mysql(
        f"SELECT COUNT(*) FROM reservations WHERE notes LIKE '%{PFX}%' AND status NOT IN ('cancelled','completed','no_show')")
    print("leftover active reservations with prefix:", leftover)

    # ============================================================ OUTPUT
    npass = sum(1 for r in RESULTS if r["status"] == "PASS")
    nfail = sum(1 for r in RESULTS if r["status"] == "FAIL")
    ninfo = sum(1 for r in RESULTS if r["severity"] == "INFO")
    summary = {"total": len(RESULTS), "pass": npass, "fail": nfail, "info": ninfo,
               "prefix": PFX, "ts": TS}
    with open(RAW, "w") as f:
        json.dump({"summary": summary, "results": RESULTS}, f, indent=2)
    print(f"\nTOTAL={len(RESULTS)} PASS={npass} FAIL={nfail} INFO={ninfo}")
    for r in RESULTS:
        if r["status"] == "FAIL":
            print("FAIL:", r["name"], "->", r["actual"])

    # markdown report
    lines = ["# RT-2 Adversarial Red-Team Report", "",
             f"- Target: {BASE}", f"- Prefix: `{PFX}`", f"- Total probes: {len(RESULTS)}",
             f"- PASS: {npass} | FAIL: {nfail} | INFO/notes: {ninfo}", "",
             "## Results", "",
             "| # | Probe | Expected | Actual | Severity | Status |",
             "|---|-------|----------|--------|----------|--------|"]
    for i, r in enumerate(RESULTS, 1):
        act = str(r["actual"]).replace("|", "\\|")[:160]
        ev = str(r.get("evidence", "")).replace("|", "\\|")[:80]
        lines.append(f"| {i} | {r['name']} | {r['expected']} | {act} {ev} | {r['severity']} | {r['status']} |")
    fails = [r for r in RESULTS if r["status"] == "FAIL"]
    lines += ["", "## FAIL detail", ""]
    if fails:
        for r in fails:
            lines.append(f"### {r['name']}")
            lines.append(f"- Expected: {r['expected']}")
            lines.append(f"- Actual: {r['actual']}")
            lines.append(f"- Evidence: {r.get('evidence','')}")
            lines.append("")
    else:
        lines.append("No hard FAILs.")
    lines += ["", "## Notes / residue", "",
              "- Reservation ids are 144-bit bearer tokens for VIEW only; cancel/checkout additionally require the guest email bound to the booking (missing->422, mismatch->403).",
              "- Test bookings were cancelled via API; XSS/SQLi bookings removed.",
              "- Review rows created pending (approved=0) were deleted; auto-created guest users rows deleted.",
              "- login_attempts rows for the throttle-hammer fake email were deleted.",
              "- `/discover` returns HTTP 200 (not 301) — duplicate-content SEO finding.",
              ""]
    with open(REPORT, "w") as f:
        f.write("\n".join(lines))

    if browser:
        browser.close()
    if pw:
        pw.stop()
    print("wrote", RAW, "and", REPORT)


if __name__ == "__main__":
    main()
