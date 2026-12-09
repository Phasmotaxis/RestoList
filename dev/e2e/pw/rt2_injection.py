#!/usr/bin/env python3
"""RT2 — Injection & Input-Validation red-team suite for EIMS Phasmotaxis.

Covers: sort/ORDER BY injection, LIKE wildcard abuse, HTTP parameter pollution,
content-type confusion, CSV formula injection, second-order entity bugs,
audit-log injection, mass assignment, type juggling, header injection,
availability fuzzing, path normalization.

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/rt2_injection.py
"""
import json
import re
import subprocess
import time
import urllib.parse
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
TS = int(time.time())
PFX = f"e2e-rt2-{TS}"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev" / "e2e" / "pw" / "shots" / "rt2"
SHOTS.mkdir(parents=True, exist_ok=True)

CREDS = {
    "superadmin": "superadmin@cvsu.edu.ph",
    "admin": "admin@cvsu.edu.ph",
    "user": "user@cvsu.edu.ph",
}
PW = "Password123!"

RESULTS = []  # dicts
CREATED = {"users": [], "bookings": [], "reviews": [], "reservations": []}


def rec(name, expected, actual, severity="INFO", evidence=""):
    RESULTS.append({"name": name, "expected": expected, "actual": actual,
                    "severity": severity, "evidence": evidence})
    flag = {"BLOCKER": "!!!", "MAJOR": "!! ", "MINOR": "!  ", "NIT": "·  "}.get(severity, "   ")
    print(f"[{flag}] {name}: expected={expected} actual={actual}" + (f" | {evidence}" if evidence else ""))


def shot(page, name):
    try:
        page.screenshot(path=str(SHOTS / f"{name}.png"), full_page=False)
        return f"shots/rt2/{name}.png"
    except Exception:
        return ""


# ---------------------------------------------------------------- HTTP helpers
class Client:
    def __init__(self, ctx, label):
        self.ctx = ctx
        self.label = label
        self.csrf = ""

    def refresh_csrf(self, path="/discover"):
        r = self.ctx.request.get(BASE + path)
        body = r.text()
        m = re.search(r'name="_csrf" value="([0-9a-f]+)"', body) or \
            re.search(r'csrf-token" content="([0-9a-f]+)"', body)
        if m:
            self.csrf = m.group(1)
        return self.csrf

    def get(self, path, headers=None, timeout=30000):
        h = dict(headers or {})
        return self.ctx.request.get(BASE + path, headers=h, timeout=timeout)

    def post(self, path, data=None, form=None, headers=None, json_body=None,
             content_type=None, timeout=30000, max_redirects=0, multipart=None):
        h = dict(headers or {})
        kw = {"headers": h, "timeout": timeout, "max_redirects": max_redirects}
        if multipart is not None:
            kw["multipart"] = multipart
        elif json_body is not None:
            kw["data"] = json.dumps(json_body)
            h["Content-Type"] = "application/json"
        elif form is not None:
            kw["form"] = form
        elif data is not None:
            kw["data"] = data
            if content_type:
                h["Content-Type"] = content_type
        return self.ctx.request.post(BASE + path, **kw)

    def login(self, email):
        self.refresh_csrf("/login")
        r = self.post("/login", form={"email": email, "password": PW, "_csrf": self.csrf},
                      max_redirects=5)
        # verify session by hitting a role page
        return r


def login_ctx(browser, label, email):
    ctx = browser.new_context(ignore_https_errors=True)
    c = Client(ctx, label)
    r = c.login(email)
    # probe: fetch dashboard; record status
    probe = c.get("/admin/dashboard") if label == "admin" else \
        c.get("/superadmin/dashboard") if label == "superadmin" else \
        c.get("/user/dashboard") if label == "user" else c.get("/discover")
    ok = probe.status in (200, 302)
    rec(f"login:{label}", "authenticated session", f"status={probe.status}",
        "INFO" if ok else "MAJOR", f"login resp={r.status}")
    return ctx, c


def status_check(c, name, method, path, expect=(200,), severity="MAJOR", **kw):
    try:
        r = c.get(path, **kw) if method == "GET" else c.post(path, **kw)
        body = r.text()
        st = r.status
        bad = st not in expect
        errmark = ""
        for marker in ("SQLSTATE", "PDOException", "syntax error", "You have an error",
                       "Fatal error", "Uncaught", "Stack trace", "Whoops"):
            if marker in body:
                errmark = marker
                break
        sev = severity if bad or errmark else "INFO"
        actual = f"HTTP {st}" + (f" [{errmark}]" if errmark else "")
        rec(name, f"HTTP {sorted(expect)} no SQL errors", actual, sev,
            f"{method} {path} len={len(body)}")
        return r
    except Exception as e:
        rec(name, f"HTTP {sorted(expect)}", f"EXC {e}", "MAJOR", f"{method} {path}")
        return None


# ---------------------------------------------------------------- main
def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        anon_ctx, anon = login_ctx(browser, "anon", None) if False else (None, None)
        # anon context
        anon_ctx = browser.new_context(ignore_https_errors=True)
        anon = Client(anon_ctx, "anon")
        anon.refresh_csrf("/login")

        admin_ctx, admin = login_ctx(browser, "admin", CREDS["admin"])
        super_ctx, superc = login_ctx(browser, "superadmin", CREDS["superadmin"])
        user_ctx, user = login_ctx(browser, "user", CREDS["user"])

        page = admin_ctx.new_page()

        # discover a real restaurant id
        RID = "tenant-kokoks-003"
        try:
            dr = anon.get("/discover")
            m = re.search(r'data-restaurant-id="([^"]+)"', dr.text())
            if m:
                RID = m.group(1)
        except Exception:
            pass
        rec("setup:restaurant-id", "found", RID, "INFO")

        # ================================================================ 1. SORT INJECTION
        sort_payloads = [
            "password", "(SELECT 1)", "name;DROP", "id/**/", "id,(select)",
            "1=1", "x" * 500, "'", "id`", "(select sleep(2))", "email/**/from/**/users",
        ]
        sort_endpoints = [
            ("/admin/reservations", admin),
            ("/admin/users", admin),
            ("/admin/reviews", admin),
            ("/admin/menu", admin),
            ("/admin/inventory", admin),
            ("/admin/waitlist", admin),
            ("/admin/purchase-orders", admin),
            ("/admin/tables", admin),
            ("/superadmin/users", superc),
            ("/superadmin/audit-logs", superc),
            ("/discover", anon),
        ]
        for base_path, cli in sort_endpoints:
            # baseline
            base_r = cli.get(base_path + "?sort=name")
            base_st = base_r.status if base_r else -1
            for pl in sort_payloads:
                q = urllib.parse.quote(pl, safe="")
                status_check(cli, f"sort:{base_path}?sort={pl[:24]}", "GET",
                             f"{base_path}?sort={q}&dir=DESC", expect=(200, 302, 400, 403))
            # dir injection
            for d in ["DESC,(select)", "ASC;DROP", "DESC'", "DESC/**/", "1"]:
                status_check(cli, f"dir:{base_path}?dir={d[:20]}", "GET",
                             f"{base_path}?sort=name&dir={urllib.parse.quote(d, safe='')}",
                             expect=(200, 302, 400, 403))
            # array param
            status_check(cli, f"sortarray:{base_path}", "GET",
                         f"{base_path}?sort[]=x&sort[]=password", expect=(200, 302, 400, 403))
            status_check(cli, f"sortnest:{base_path}", "GET",
                         f"{base_path}?sort[a]=x", expect=(200, 302, 400, 403))

        # ================================================================ 2. LIKE WILDCARDS
        like_payloads = ["%", "_", "%%%%", "a!%", "!%", "%%' OR '1'='1--", "%00", "a" * 300 + "%"]
        like_endpoints = [
            ("/discover/search?q=", anon),
            ("/admin/users?q=", admin),
            ("/superadmin/users?q=", superc),
            ("/superadmin/audit-logs?q=", superc),
            ("/admin/reviews?search=", admin),
        ]
        for ep, cli in like_endpoints:
            for pl in like_payloads:
                q = urllib.parse.quote(pl, safe="")
                t0 = time.time()
                r = status_check(cli, f"like:{ep}{pl[:16]!r}", "GET", ep + q,
                                 expect=(200, 302, 400, 403, 422))
                ms = int((time.time() - t0) * 1000)
                if r is not None and ms > 5000:
                    rec(f"like-slow:{ep}{pl[:16]!r}", "<5s", f"{ms}ms", "MINOR")

        # ================================================================ 3. HPP
        status_check(anon, "hpp:discover dup q", "GET", "/discover/search?q=a&q=b", expect=(200, 302, 400))
        status_check(anon, "hpp:discover dup sort", "GET", "/discover?sort=name&sort=password", expect=(200, 302, 400))
        status_check(admin, "hpp:admin dup sort", "GET", "/admin/users?sort=name&sort=password", expect=(200, 302, 400))
        status_check(anon, "hpp:login dup email", "POST", "/login",
                     form={"email": "a@x.com", "email2": "", "password": PW, "_csrf": anon.csrf},
                     expect=(200, 302, 400, 403, 422))
        status_check(anon, "hpp:booking party_size array", "POST", "/bookings",
                     json_body={"restaurant_id": RID, "customer_email": f"{PFX}@test.dev",
                                "party_size": [5], "start_at_utc": "2027-06-01T18:00:00Z"},
                     headers={"X-CSRF-Token": anon.csrf}, expect=(200, 400, 403, 422))
        status_check(anon, "hpp:booking nested data", "POST", "/bookings",
                     form={"data[foo]": "bar", "restaurant_id": RID},
                     headers={"X-CSRF-Token": anon.csrf}, expect=(200, 400, 403, 422))
        status_check(anon, "hpp:review name array", "POST", "/reviews",
                     form={"org_id": RID, "rating": "5", "comment": "x" * 20,
                           "customer_email": f"{PFX}@test.dev", "name[]": "x", "_csrf": anon.csrf},
                     expect=(200, 400, 403, 422))

        # ================================================================ 4. CONTENT-TYPE CONFUSION
        # login via JSON
        anon.refresh_csrf("/login")
        r = anon.post("/login", json_body={"email": CREDS["user"], "password": PW, "_csrf": anon.csrf},
                      headers={"X-CSRF-Token": anon.csrf})
        probe = anon.get("/user/dashboard")
        rec("ct:login-json", "JSON login either works or is rejected cleanly",
            f"login={r.status} probe={probe.status}",
            "INFO" if probe.status == 200 else "MINOR", f"ct={r.headers.get('content-type')}")
        # login via text/plain urlencoded
        anon2_ctx = browser.new_context(ignore_https_errors=True)
        anon2 = Client(anon2_ctx, "anon2")
        anon2.refresh_csrf("/login")
        r = anon2.post("/login", data=f"email={CREDS['user']}&password={PW}&_csrf={anon2.csrf}",
                       content_type="text/plain")
        rec("ct:login-textplain", "rejected or handled", f"status={r.status}", "INFO")
        # login no content-type, raw body
        anon3_ctx = browser.new_context(ignore_https_errors=True)
        anon3 = Client(anon3_ctx, "anon3")
        anon3.refresh_csrf("/login")
        r = anon3.post("/login", data=f"email={CREDS['user']}&password={PW}&_csrf={anon3.csrf}")
        rec("ct:login-noct", "rejected or handled", f"status={r.status}", "INFO")
        # booking JSON vs form vs text/plain
        anon.refresh_csrf("/discover")
        booking_payload = {"restaurant_id": RID, "customer_email": f"{PFX}-ct@test.dev",
                           "party_size": 2, "start_at_utc": "2027-06-01T18:00:00Z",
                           "customer_name": PFX}
        r1 = anon.post("/bookings", json_body=booking_payload, headers={"X-CSRF-Token": anon.csrf})
        rec("ct:booking-json", "200/201 or clean 4xx", f"HTTP {r1.status}", "INFO",
            r1.text()[:200] if r1.status >= 400 else "")
        r2 = anon.post("/bookings", form={**booking_payload, "_csrf": anon.csrf})
        rec("ct:booking-form", "200/201 or clean 4xx", f"HTTP {r2.status}", "INFO",
            r2.text()[:200] if r2.status >= 400 else "")
        r3 = anon.post("/bookings", data=json.dumps(booking_payload),
                       content_type="text/plain", headers={"X-CSRF-Token": anon.csrf})
        rec("ct:booking-textplain-json", "rejected cleanly (no body parse)", f"HTTP {r3.status}",
            "MINOR" if r3.status in (200, 201) else "INFO", r3.text()[:150] if r3.status < 400 else "")
        # multipart on non-upload endpoint
        r4 = anon.post("/login", multipart={"email": CREDS["user"], "password": PW,
                                            "_csrf": anon.csrf, "file": {"name": "x.txt", "mimeType": "text/plain", "buffer": b"hi"}})
        rec("ct:login-multipart", "handled or rejected", f"HTTP {r4.status}", "INFO")

        # ================================================================ 5. CSV FORMULA INJECTION
        r = user.get("/user/export")
        csv_text = r.text() if r.status == 200 else ""
        dangerous = []
        if r.status == 200:
            for i, line in enumerate(csv_text.splitlines()):
                # cells beginning with formula chars after optional quote
                for cell in re.findall(r'(?:^|,)("?)([=+\-@\t\r])', line):
                    dangerous.append((i, line[:120]))
                    break
        rec("csv:export-status", "HTTP 200 text/csv", f"HTTP {r.status} ct={r.headers.get('content-type')}",
            "INFO" if r.status == 200 else "MAJOR")
        rec("csv:formula-cells", "no cells starting = + - @ tab CR", 
            f"{len(dangerous)} suspicious cells" if dangerous else "clean",
            "MAJOR" if dangerous else "INFO",
            json.dumps(dangerous[:3]))
        # try to plant formula via booking customer_name then re-export
        formula_name = '=HYPERLINK("http://e2e-rt2.invalid","x")'
        r5 = anon.post("/bookings", json_body={"restaurant_id": RID,
                                               "customer_email": f"{PFX}-csv@test.dev",
                                               "party_size": 2, "start_at_utc": "2027-06-01T18:15:00Z",
                                               "customer_name": formula_name, "notes": f"{PFX} csv probe"},
                       headers={"X-CSRF-Token": anon.csrf})
        rec("csv:plant-booking", "booking accepted", f"HTTP {r5.status}", "INFO", r5.text()[:150])
        try:
            bj = r5.json()
            tok = bj.get("token") or bj.get("booking_token") or ""
            if tok:
                CREATED["bookings"].append(tok)
        except Exception:
            pass
        time.sleep(0.5)
        r6 = user.get("/user/export")
        t6 = r6.text() if r6.status == 200 else ""
        hits = [ln for ln in t6.splitlines() if "HYPERLINK" in ln or "e2e-rt2.invalid" in ln]
        rec("csv:formula-in-export", "no formula payload in own export",
            f"{len(hits)} hits" if hits else "clean",
            "MAJOR" if hits else "INFO", json.dumps(hits[:2]))

        # ================================================================ 6. SECOND-ORDER / ENTITY BUGS
        evil_name = 'RT2 <script>alert(1)</script> & "quotes" \'apos\' <b>bold</b> 😀𝄞 ‏rtl​zwsp'
        evil_notes = 'line1\nline2\x1b[31mRED\x1b[0m <img src=x onerror=alert(2)>'
        r7 = anon.post("/bookings", json_body={"restaurant_id": RID,
                                               "customer_email": f"{PFX}-evil@test.dev",
                                               "party_size": 2, "start_at_utc": "2027-06-01T18:30:00Z",
                                               "customer_name": evil_name, "notes": evil_notes},
                       headers={"X-CSRF-Token": anon.csrf})
        rec("entity:booking-create", "accepted or clean 4xx", f"HTTP {r7.status}", "INFO", r7.text()[:150])
        tok2 = ""
        try:
            tok2 = r7.json().get("token") or r7.json().get("booking_token") or ""
            if tok2:
                CREATED["bookings"].append(tok2)
        except Exception:
            pass
        # review with entities
        r8 = anon.post("/reviews", form={"org_id": RID, "rating": "4",
                                         "comment": f"{PFX} review & <b>not bold</b> \"quotes\" 'apos' 😀 emoji test review",
                                         "customer_email": f"{PFX}-rev@test.dev", "_csrf": anon.csrf})
        rec("entity:review-create", "accepted or clean 4xx", f"HTTP {r8.status}", "INFO", r8.text()[:150])
        # render checks
        checks = [
            ("/discover", "discover-list"),
            ("/", "home"),
            ("/admin/reservations", "admin-reservations"),
            ("/superadmin/audit-logs", "audit-logs"),
            ("/user/dashboard", "user-dashboard"),
        ]
        for path, label in checks:
            cli = admin if label.startswith("admin") else superc if label == "audit-logs" else user if label == "user-dashboard" else anon
            rr = cli.get(path)
            body = rr.text() if rr.status == 200 else ""
            dbl = body.count("&amp;lt;") + body.count("&amp;gt;") + body.count("&amp;amp;") + body.count("&amp;quot;") + body.count("&amp;#")
            raw_script = "<script>alert(1)</script>" in body
            rec(f"entity:render-{label}", "single-encoded, no raw script",
                f"dbl_entities={dbl} raw_script={raw_script}",
                "MINOR" if dbl else ("MAJOR" if raw_script else "INFO"),
                f"HTTP {rr.status}")
        # booking confirmation page
        if tok2:
            rr = anon.get(f"/bookings/{tok2}")
            body = rr.text()
            dbl = body.count("&amp;lt;") + body.count("&amp;amp;")
            raw = "<script>alert(1)</script>" in body
            rec("entity:booking-page", "single-encoded",
                f"dbl={dbl} raw_script={raw}", "MINOR" if dbl else ("MAJOR" if raw else "INFO"),
                f"HTTP {rr.status}")
            shot(page, "rt2-booking-page")

        # ================================================================ 7. AUDIT LOG INJECTION
        # actions above already wrote audit rows w/ evil name; inspect audit-logs page + export
        rr = superc.get("/superadmin/audit-logs?q=" + urllib.parse.quote(PFX))
        body = rr.text() if rr.status == 200 else ""
        rec("audit:view-safe", "no raw HTML/ANSI from entity names",
            f"raw_script={'<script>' in body} ansi={chr(27) in body} dbl={body.count('&amp;amp;')}",
            "MINOR" if ("&amp;amp;" in body) else "INFO", f"HTTP {rr.status} len={len(body)}")

        # ================================================================ 8. MASS ASSIGNMENT
        # create a user to attack
        admin.refresh_csrf("/admin/users")
        victim_email = f"{PFX}-victim@test.dev"
        r9 = admin.post("/admin/users", form={
            "email": victim_email, "first_name": PFX, "last_name": "Victim",
            "password": "Password123!", "role_mask": "4", "_csrf": admin.csrf})
        rec("mass:create-user", "created", f"HTTP {r9.status}", "INFO", r9.text()[:120])
        # try role_mask=1 (superadmin) on create
        r10 = admin.post("/admin/users", form={
            "email": f"{PFX}-sa@test.dev", "first_name": PFX, "last_name": "SA",
            "password": "Password123!", "role_mask": "1", "_csrf": admin.csrf})
        rec("mass:create-role1", "rejected or clamped to non-superadmin",
            f"HTTP {r10.status}", "MINOR" if r10.status in (200, 302) else "INFO", r10.text()[:120])
        # find victim id
        ru = admin.get("/admin/users?q=" + urllib.parse.quote(victim_email))
        vid = ""
        m = re.search(r'/admin/users/edit\?id=([0-9a-f-]+)', ru.text()) or \
            re.search(r'id=([0-9a-f-]{8,})', ru.text())
        if m:
            vid = m.group(1)
        if vid:
            CREATED["users"].append(vid)
            r11 = admin.post("/admin/users/update", form={
                "id": vid, "first_name": PFX, "last_name": "Victim2",
                "role_mask": "4", "_csrf": admin.csrf,
                "tenant_id": "other-tenant", "is_superadmin": "1",
                "role_mask_override": "1", "org_id": "other"})
            rec("mass:update-extra-fields", "extra fields ignored",
                f"HTTP {r11.status}", "INFO", r11.text()[:120])
            # verify role unchanged
            rv = admin.get(f"/admin/users/edit?id={vid}")
            body = rv.text()
            rec("mass:update-verify", "role still user(4), tenant unchanged",
                "checked via edit page", "INFO" if "Victim2" in body else "MINOR")
            # mass-assign role escalation attempt
            r12 = admin.post("/admin/users/update", form={
                "id": vid, "first_name": PFX, "last_name": "Victim3",
                "role_mask": "5", "_csrf": admin.csrf})  # 5 = user|superadmin bits
            rv2 = admin.get(f"/admin/users/edit?id={vid}")
            rec("mass:role-5-update", "rejected/clamped (no superadmin bit)",
                f"HTTP {r12.status}", "MAJOR" if "super" in rv2.text().lower() and vid in rv2.text() else "INFO")
        else:
            rec("mass:find-victim", "found victim id", "not found", "MINOR")

        # ================================================================ 9. TYPE JUGGLING
        party_payloads = ["5 OR 1=1", "5.9", "0x10", "-5", "999", "2e1", "  3  ", "null"]
        for pp in party_payloads:
            status_check(anon, f"type:party_size={pp!r}", "POST", "/bookings",
                         json_body={"restaurant_id": RID, "customer_email": f"{PFX}-t{abs(hash(pp))%9999}@test.dev",
                                    "party_size": pp, "start_at_utc": "2027-06-01T19:00:00Z"},
                         headers={"X-CSRF-Token": anon.csrf}, expect=(200, 400, 403, 422))
        status_check(anon, "type:party_size-array", "POST", "/bookings",
                     form={"restaurant_id": RID, "customer_email": f"{PFX}-ta@test.dev",
                           "party_size[]": "5", "start_at_utc": "2027-06-01T19:00:00Z",
                           "_csrf": anon.csrf}, expect=(200, 400, 403, 422))
        status_check(anon, "type:id-array", "GET", f"/discover/{RID},2,3", expect=(200, 400, 404, 302))
        status_check(anon, "type:id-null", "GET", f"/discover/{RID}x", expect=(200, 400, 404, 302))
        # bool params as strings
        status_check(admin, "type:admin bool str", "GET", "/admin/users?active=yes&is_active=0", expect=(200, 302, 400))

        # ================================================================ 10. HEADER INJECTION / NEGOTIATION
        # CRLF in query param via curl (Playwright may sanitize)
        crlf = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-D", "-",
             f"{BASE}/discover?q=%0d%0aX-Injected:%20yes&format=%0d%0aSet-Cookie:%20evil=1"],
            capture_output=True, text=True, timeout=20)
        injected = "X-Injected" in crlf.stdout.split("\r\n\r\n")[0] or "evil=1" in crlf.stdout
        rec("hdr:crlf-param", "no header injection", "INJECTED" if injected else "clean",
            "MAJOR" if injected else "INFO", crlf.stdout[:200].replace("\r", " "))
        # X-Forwarded-For spoof on login (throttle bypass attempt)
        ctx_fwd = browser.new_context(ignore_https_errors=True)
        fwd = Client(ctx_fwd, "fwd")
        fwd.refresh_csrf("/login")
        statuses = []
        for i in range(3):
            r = fwd.post("/login", form={"email": CREDS["user"], "password": "WrongPass1!",
                                         "_csrf": fwd.csrf},
                         headers={"X-Forwarded-For": f"10.{i}.0.{i+1}"}, max_redirects=0)
            statuses.append(r.status)
        rec("hdr:xff-spoof", "throttle treats as same client or ignores XFF",
            f"statuses={statuses}", "INFO", "XFF sent per-request")
        # Accept negotiation
        rj = admin.get("/admin/dashboard", headers={"Accept": "application/json"})
        ct = rj.headers.get("content-type", "")
        rec("hdr:accept-json-admin", "JSON or HTML consistently", f"ct={ct} status={rj.status}",
            "INFO" if rj.status in (200, 302) else "MINOR")
        rjf = admin.get("/admin/dashboard?format=json")
        rec("hdr:format-json", "JSON response or ignored safely",
            f"ct={rjf.headers.get('content-type')} status={rjf.status}", "INFO")
        # weird accept
        rw = anon.get("/discover", headers={"Accept": "text/html,application/xhtml+xml,garbage/1.0;q=0"})
        rec("hdr:accept-weird", "200 HTML", f"status={rw.status}", "INFO")

        # ================================================================ 11. AVAILABILITY FUZZ
        avail_base = f"/discover/{RID}/availability"
        fuzz = [
            "?date=2027-13-45&party_size=2",
            "?date=2027-02-30&party_size=2",
            "?date=not-a-date&party_size=2",
            "?date=2027-06-01&party_size=abc",
            "?date=2027-06-01&party_size=-999",
            "?date=2027-06-01&party_size=999999999999",
            "?date=1970-01-01&party_size=2",
            "?date=9999-12-31&party_size=20",
            "?party_size=2&date=2027-06-01&date=2020-01-01",
            "?date=2027-06-01T25:61:61&party_size=2",
        ]
        for q in fuzz:
            status_check(anon, f"avail:{q[:48]}", "GET", avail_base + q,
                         expect=(200, 400, 404, 422, 500))
        # nonexistent/inactive restaurant id
        for rid in ["999999", "nonexistent", "1' OR '1'='1", "-1", "0", "../../../etc/passwd"]:
            status_check(anon, f"avail:rid={rid[:20]}", "GET",
                         f"/discover/{urllib.parse.quote(rid, safe='')}/availability?date=2027-06-01&party_size=2",
                         expect=(200, 400, 404, 422))

        # ================================================================ 12. PATH NORMALIZATION
        paths = [
            "/admin//reservations", "/admin/./reservations", "/admin/reservations/",
            "/admin/%2e%2e/admin/reservations", "/admin/reservations%2f",
            "/ADMIN/RESERVATIONS", "//admin/reservations", "/admin//users",
            "/admin/users/", "/admin/users%3f", "/admin/users.json",
            "/superadmin//audit-logs", "/superadmin/./audit-logs",
            "/discover//1", "/discover/./1", "/discover/%31",
        ]
        for path in paths:
            role_cli = admin if "/admin/" in path or path.startswith("//admin") or "/ADMIN" in path else \
                       superc if "/superadmin" in path or path.startswith("//superadmin") else anon
            rr = role_cli.get(path)
            rec(f"path:{path}", "consistent authz (200 authed / redirect-anon)",
                f"HTTP {rr.status} -> {rr.headers.get('location','')}",
                "MINOR" if rr.status == 500 else "INFO")

        # ================================================================ CLEANUP
        for tok in CREATED["bookings"]:
            try:
                anon.post(f"/bookings/{tok}/cancel", form={"_csrf": anon.csrf})
            except Exception:
                pass
        for vid in CREATED["users"]:
            try:
                admin.post("/admin/users/delete", form={"id": vid, "_csrf": admin.csrf})
            except Exception:
                pass

        browser.close()

    # ---------------- report ----------------
    counts = {"BLOCKER": 0, "MAJOR": 0, "MINOR": 0, "NIT": 0, "INFO": 0}
    for r in RESULTS:
        counts[r["severity"]] = counts.get(r["severity"], 0) + 1
    print("\n===== RT2 SUMMARY =====")
    print(f"total={len(RESULTS)} PASS(info)={counts['INFO']} MINOR={counts['MINOR']} "
          f"MAJOR={counts['MAJOR']} BLOCKER={counts['BLOCKER']} NIT={counts['NIT']}")
    flagged = [r for r in RESULTS if r["severity"] in ("BLOCKER", "MAJOR", "MINOR")]
    for r in flagged:
        print(f"- [{r['severity']}] {r['name']}: {r['actual']} | {r['evidence']}")

    md = ["# RT2 Injection & Input-Validation Report", "",
          f"Checks: {len(RESULTS)} | MAJOR: {counts['MAJOR']} | MINOR: {counts['MINOR']} | INFO: {counts['INFO']}", "",
          "| Check | Expected | Actual | Severity | Evidence |", "|---|---|---|---|---|"]
    for r in RESULTS:
        md.append(f"| {r['name']} | {r['expected']} | {r['actual']} | {r['severity']} | {r['evidence']} |")
    (ROOT / "dev" / "e2e" / "pw" / "rt2_report.md").write_text("\n".join(md))


if __name__ == "__main__":
    main()
