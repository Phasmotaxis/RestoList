#!/usr/bin/env python3
"""RT4 — wave-3 red-team security probe for EIMS (http://localhost:8080).

Re-verifies wave 1-2 fixes and attacks new surface. Stdlib only (urllib).
Evidence: dev/e2e/pw/shots/w3_rt4/, report: dev/e2e/pw/w3_rt4_report.md
"""
import json
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import http.cookiejar
from http.cookies import SimpleCookie

BASE = "http://localhost:8080"
TS = str(int(time.time()))[-7:]
MARK = f"w3-rt4-{TS}"
PW = "Password123!"

RESULTS = []


def rec(name, expected, actual, severity="INFO", note=""):
    RESULTS.append((name, expected, actual, severity, note))
    print(f"[{severity:>4}] {name}: expected={expected} actual={str(actual)[:170]} {note}")


class Session:
    def __init__(self, name, cookie_header=None):
        self.name = name
        self.cookie_header = cookie_header
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cj))
        self.csrf = ""
        self.last = {"status": 0, "body": "", "url": "", "headers": {}}

    def request(self, method, path, data=None, headers=None, raw_body=None, timeout=30):
        url = BASE + path
        hdrs = {"User-Agent": f"eims-rt4/{self.name}"}
        if self.cookie_header:
            hdrs["Cookie"] = self.cookie_header
        if headers:
            hdrs.update(headers)
        body = None
        if raw_body is not None:
            body = raw_body.encode() if isinstance(raw_body, str) else raw_body
        elif data is not None:
            body = urllib.parse.urlencode(data, doseq=True).encode()
            hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
        req = urllib.request.Request(url, data=body, headers=hdrs, method=method)
        try:
            resp = self.op.open(req, timeout=timeout)
            status, payload, final, rh = resp.status, resp.read(), resp.geturl(), dict(resp.headers)
        except urllib.error.HTTPError as e:
            status, payload, final, rh = e.code, e.read(), e.url, dict(e.headers)
        except Exception as e:  # noqa: BLE001
            self.last = {"status": 0, "body": str(e), "url": url, "headers": {}}
            return self.last
        text = payload.decode("utf-8", "replace")
        self.last = {"status": status, "body": text, "url": final, "headers": rh}
        m = (re.search(r'name="_csrf"[^>]*value="([^"]+)"', text)
             or re.search(r'csrf-token"\s+content="([^"]+)"', text)
             or re.search(r'name="csrf-token" content="([^"]+)"', text))
        if m:
            self.csrf = m.group(1)
        return self.last

    def get(self, path, **kw):
        return self.request("GET", path, **kw)

    def post_form(self, path, fields, csrf=True, **kw):
        f = dict(fields)
        if csrf:
            if not self.csrf:
                self.get("/login")
            f["_csrf"] = self.csrf
        return self.request("POST", path, data=f, **kw)

    def post_json(self, path, obj, csrf=True, **kw):
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if csrf:
            if not self.csrf:
                self.get("/login")
            headers["X-CSRF-Token"] = self.csrf
        return self.request("POST", path, raw_body=json.dumps(obj), headers=headers, **kw)

    def warm(self, path="/login"):
        self.get(path)
        return self.csrf


def mysql(sql):
    try:
        out = subprocess.run(
            ["docker", "exec", "eims_db", "sh", "-c",
             f'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" eims_db -N -e "{sql}"'],
            capture_output=True, text=True, timeout=20)
        return out.stdout.strip()
    except Exception as e:  # noqa: BLE001
        return f"ERR {e}"


def login(sess, email, password=PW):
    sess.get("/login")
    return sess.post_form("/login", {"email": email, "password": password})


def jget(resp):
    try:
        return json.loads(resp["body"])
    except Exception:
        return {}


print(f"=== RT4 wave-3 security probe  marker={MARK} ===")

anon = Session("anon")
SUPER = Session("super")
ADMIN = Session("admin")
CUST = Session("cust")
KADMIN = Session("kadmin")
FADMIN = Session("fadmin")
KITCHEN = Session("kitchen")

# ------------------------------------------------------------ AUTH: logins
for sess, email, landing in [
    (SUPER, "superadmin@cvsu.edu.ph", "/superadmin/dashboard"),
    (ADMIN, "admin@cvsu.edu.ph", "/admin/dashboard"),
    (CUST, "user@cvsu.edu.ph", "/user/dashboard"),
    (KADMIN, "stress.002350@kokoks.cvsu.edu.ph", "/admin/dashboard"),
    (FADMIN, "stress.000630@dos-tres.cvsu.edu.ph", "/admin/tables"),
    (KITCHEN, "stress.000110@conc-org.cvsu.edu.ph", "/admin/menu/86"),
]:
    r = login(sess, email)
    ok = (r["status"] == 200 and "/login" not in r["url"]
          and "Invalid email or password" not in r["body"])
    rec(f"auth.login.{email}", f"land on {landing}",
        f"http={r['status']} url={r['url'][-60:]}", "PASS" if ok else "FAIL")
    sess.get(landing)

# ------------------------------------------------------------ AUTH: session fixation
fix = Session("fixation")
fix.get("/login")
old_sid = ""
for c in fix.cj:
    if c.name == "PHPSESSID":
        old_sid = c.value
login(fix, "user@cvsu.edu.ph")
new_sid = ""
for c in fix.cj:
    if c.name == "PHPSESSID":
        new_sid = c.value
rec("auth.session_fixation.rotate", "PHPSESSID changes on login",
    f"old={old_sid[:10]}… new={new_sid[:10]}… changed={bool(old_sid and new_sid and old_sid != new_sid)}",
    "PASS" if old_sid and new_sid and old_sid != new_sid else "FAIL")

old = Session("oldsid", cookie_header=f"PHPSESSID={old_sid}")
ro = old.get("/user/dashboard")
dead = ro["status"] in (301, 302) or "/login" in ro["url"]
rec("auth.session_fixation.old_sid_dead", "pre-login SID replay rejected",
    f"http={ro['status']} url={ro['url'][-50:]}", "PASS" if dead else "FAIL")

# ------------------------------------------------------------ AUTH: logout
lo = Session("logout")
login(lo, "user@cvsu.edu.ph")
lo.get("/user/dashboard")
rnc = lo.request("POST", "/logout", data={})
rec("auth.logout.no_csrf", "POST /logout w/o token -> 403", f"http={rnc['status']}",
    "PASS" if rnc["status"] == 403 else "FAIL")
ralive = lo.get("/user/dashboard")
still = ralive["status"] == 200 and "/login" not in ralive["url"]
rec("auth.logout.session_survives_bad_csrf", "session alive after rejected logout",
    f"http={ralive['status']}", "PASS" if still else "FAIL")
rl = lo.post_form("/logout", {})
rafter = lo.get("/user/dashboard")
dead = rafter["status"] in (301, 302) or "/login" in rafter["url"]
rec("auth.logout.kills_session", "post-logout /user/dashboard -> login",
    f"logout={rl['status']} then http={rafter['status']} url={rafter['url'][-50:]}",
    "PASS" if dead else "FAIL")
rg = anon.get("/logout")
rec("auth.logout.get_404", "GET /logout -> 404", f"http={rg['status']}",
    "PASS" if rg["status"] in (404, 405) else "FAIL")

# ------------------------------------------------------------ AUTH: enumeration + reset + XFF
anon.get("/login")
e1 = anon.post_form("/login", {"email": "user@cvsu.edu.ph", "password": "WrongPass999!"})
e2 = anon.post_form("/login", {"email": "no-such-user-w3rt4@example.com", "password": "WrongPass999!"})
same = (e1["status"] == e2["status"] == 401
        and "Invalid email or password" in e1["body"]
        and "Invalid email or password" in e2["body"])
rec("auth.enumeration.message", "identical 401 for existing vs fake email",
    f"exist={e1['status']} nonexist={e2['status']} same={same}", "PASS" if same else "FAIL")

reset_absent = True
for p in ["/forgot-password", "/reset-password", "/password/reset", "/auth/forgot"]:
    if anon.get(p)["status"] != 404:
        reset_absent = False
        rec(f"auth.reset.{p}", "404", f"http={anon.get(p)['status']}", "FAIL")
rec("auth.reset.absent", "no password-reset routes", "all 404", "PASS" if reset_absent else "FAIL")

# XFF spoof: one failed login with forged XFF, then check recorded ip subject
anon.get("/login")
req = urllib.request.Request(BASE + "/login", method="POST",
    data=urllib.parse.urlencode({"email": "xff-probe-w3rt4@example.com",
                                 "password": "x", "_csrf": anon.csrf}).encode(),
    headers={"Content-Type": "application/x-www-form-urlencoded",
             "X-Forwarded-For": "203.0.113.66"})
try:
    anon.op.open(req, timeout=15)
except urllib.error.HTTPError:
    pass
xffip = mysql("SELECT subject FROM login_attempts WHERE scope='ip' ORDER BY attempted_at DESC LIMIT 1")
rec("auth.throttle.xff_spoof", "XFF must not rotate IP throttle bucket",
    f"latest ip subject={xffip!r}", "PASS" if "203.0.113.66" not in xffip else "FAIL")

# ------------------------------------------------------------ BOLA / IDOR
for path, sess, note in [
    ("/admin/restaurants/tenant-dostres-004", ADMIN, "restaurant show"),
    ("/admin/restaurants/tenant-dostres-004/edit", ADMIN, "restaurant edit"),
    ("/admin/restaurants/tenant-hiraya-001/reservations", ADMIN, "reservations list"),
    ("/admin/restaurants/tenant-dostres-004/zones", ADMIN, "zones"),
    ("/admin/restaurants/tenant-dostres-004/tables", ADMIN, "tables"),
    ("/admin/restaurants/tenant-dostres-004/menu", ADMIN, "menu"),
    ("/admin/restaurants/tenant-dostres-004/inventory", ADMIN, "inventory"),
    ("/admin/restaurants/tenant-dostres-004/purchase-orders", ADMIN, "purchase-orders"),
    ("/admin/restaurants/tenant-dostres-004/staff", ADMIN, "staff"),
    ("/admin/restaurants/tenant-dostres-004/reviews", ADMIN, "reviews"),
    ("/admin/restaurants/tenant-dostres-004/analytics", ADMIN, "analytics"),
    ("/admin/restaurants/tenant-dostres-004/waitlist", ADMIN, "waitlist"),
]:
    r = sess.get(path)
    ok = r["status"] in (403, 404)
    rec(f"bola.get.{note}", "403/404", f"http={r['status']}", "PASS" if ok else "FAIL")

for path, fields, sess, note in [
    ("/admin/restaurants/tenant-dostres-004/update", {"name": MARK + "-pwn"}, ADMIN, "rename"),
    ("/admin/restaurants/tenant-dostres-004/delete", {}, ADMIN, "delete"),
    ("/admin/restaurants/tenant-dostres-004/zones/zone-dt-main/delete", {}, ADMIN, "zone delete"),
    ("/admin/restaurants/tenant-dostres-004/tables/tbl-dt-01/delete", {}, ADMIN, "table delete"),
    ("/admin/restaurants/tenant-dostres-004/menu/menu-dt-001/delete", {}, ADMIN, "menu delete"),
    ("/admin/restaurants/tenant-hiraya-001/reviews/rev-001/approve", {}, ADMIN, "review approve"),
    ("/admin/restaurants/tenant-hiraya-001/reservations/res-demo-001/cancel", {}, ADMIN, "res cancel"),
    ("/admin/restaurants/tenant-hiraya-001/reservations/res-demo-001/confirm", {}, ADMIN, "res confirm"),
    ("/admin/restaurants/tenant-hiraya-001/reservations/res-demo-001/checkout", {}, ADMIN, "res checkout"),
    ("/admin/restaurants/tenant-hiraya-001/reservations/res-demo-001/no-show", {}, ADMIN, "res no-show"),
]:
    sess.get("/admin/dashboard")
    r = sess.post_form(path, fields)
    ok = r["status"] in (403, 404, 422)
    rec(f"bola.post.{note}", "403/404/422", f"http={r['status']} body={r['body'][:70]!r}",
        "PASS" if ok else "FAIL")

nm = mysql("SELECT name FROM tenants WHERE id='tenant-dostres-004'")
rec("bola.rename_noop_verify", "dostres name unchanged", f"name={nm!r}",
    "PASS" if MARK not in nm else "FAIL")

for action in ["cancel", "confirm", "checkout", "no-show"]:
    ADMIN.get("/admin/dashboard")
    r = ADMIN.post_form(f"/admin/reservations/res-demo-001/{action}", {})
    ok = r["status"] in (403, 404, 422)
    rec(f"bola.flatres.{action}", "denied", f"http={r['status']}", "PASS" if ok else "FAIL")

foreign_uid = mysql("SELECT id FROM users WHERE email='stress.002350@kokoks.cvsu.edu.ph'").split("\n")[0]
foreign_uid2 = mysql("SELECT id FROM users WHERE tenant_id='tenant-dostres-004' AND role_mask=32 LIMIT 1").split("\n")[0]
for uid, tag in [(foreign_uid, "kokoks-admin"), (foreign_uid2, "dostres-customer"), ("usr-superadmin-001", "superadmin")]:
    r = ADMIN.get(f"/admin/users/edit?id={urllib.parse.quote(uid)}")
    ok = r["status"] in (403, 404)
    rec(f"bola.usermgmt.edit.{tag}", "404/403", f"http={r['status']}", "PASS" if ok else "FAIL")
    ADMIN.get("/admin/users")
    r = ADMIN.post_form("/admin/users/update", {"id": uid, "first_name": "PWN", "last_name": "ED", "role_mask": "4"})
    ok = r["status"] in (403, 404, 422)
    rec(f"bola.usermgmt.update.{tag}", "denied", f"http={r['status']}", "PASS" if ok else "FAIL")
    ADMIN.get("/admin/users")
    r = ADMIN.post_form("/admin/users/delete", {"id": uid, "confirm": "1"})
    ok = r["status"] in (403, 404, 422)
    rec(f"bola.usermgmt.delete.{tag}", "denied", f"http={r['status']}", "PASS" if ok else "FAIL")

wl_id = mysql("SELECT id FROM waitlist_entries WHERE org_id='tenant-kokoks-003' AND status='waiting' LIMIT 1").split("\n")[0]
if wl_id:
    for act in ["notify", "remove", "position"]:
        ADMIN.get("/admin/waitlist")
        fields = {"position": "1"} if act == "position" else {}
        r = ADMIN.post_form(f"/admin/waitlist/{wl_id}/{act}", fields)
        ok = r["status"] in (403, 404, 422)
        rec(f"bola.waitlist.{act}", "denied", f"http={r['status']}", "PASS" if ok else "FAIL")

for path in ["/admin/restaurants/tenant-dostres-004",
             "/admin/restaurants/tenant-dostres-004/tables",
             "/admin/restaurants/tenant-dostres-004/menu",
             "/admin/restaurants/tenant-hiraya-001/reservations"]:
    r = KADMIN.get(path)
    ok = r["status"] in (403, 404)
    rec(f"bola.kadmin.{path.rsplit('/',1)[-1] or 'root'}", "403/404", f"http={r['status']}",
        "PASS" if ok else "FAIL")

# ------------------------------------------------------------ RBAC boundaries
for sess, tag in [(CUST, "customer"), (KITCHEN, "kitchen"), (FADMIN, "foh")]:
    for path in ["/admin/users", "/admin/restaurants", "/superadmin/users", "/superadmin/organizations"]:
        r = sess.get(path)
        ok = r["status"] in (403, 404, 301, 302)
        rec(f"rbac.{tag}.get.{path}", "denied/redirect", f"http={r['status']}", "PASS" if ok else "FAIL")
    sess.get("/login")
    r = sess.post_form("/admin/users", {"email": f"{MARK}-{tag}@x.com", "first_name": "A",
                                      "last_name": "B", "password": "Password123!X", "role_mask": "4"})
    ok = r["status"] in (403, 404, 301, 302)
    rec(f"rbac.{tag}.post.admin_users", "denied", f"http={r['status']}", "PASS" if ok else "FAIL")

rk = KITCHEN.get("/admin/menu/86")
rec("rbac.kitchen.menu86", "kitchen views 86 board", f"http={rk['status']}",
    "PASS" if rk["status"] == 200 else "FAIL")
rr = KITCHEN.get("/admin/reservations")
rec("rbac.kitchen.reservations_read", "kitchen read-only reservation list allowed",
    f"http={rr['status']}", "PASS" if rr["status"] == 200 else "FAIL")
KITCHEN.get("/admin/reservations")
rr = KITCHEN.post_form("/admin/reservations", {"table_ids": ["x"], "party_size": "2",
                                             "start_at_utc": "2027-01-01T10:00:00Z"})
rec("rbac.kitchen.post.reservations", "kitchen cannot create reservation", f"http={rr['status']}",
    "PASS" if rr["status"] in (403, 404) else "FAIL")
for path in ["/admin/inventory", "/admin/purchase-orders", "/admin/staff", "/admin/users"]:
    r = KITCHEN.get(path)
    rec(f"rbac.kitchen.get.{path}", "403", f"http={r['status']}",
        "PASS" if r["status"] in (403, 404) else "FAIL")
KITCHEN.get("/admin/menu/86")
r = KITCHEN.post_form("/admin/menu", {"name": MARK, "price_centavos": "100"})
rec("rbac.kitchen.post.menu", "kitchen cannot create menu", f"http={r['status']}",
    "PASS" if r["status"] in (403, 404) else "FAIL")

FADMIN.get("/admin/reservations")
r = FADMIN.post_form("/admin/inventory", {"name": MARK, "quantity": "1"})
rec("rbac.foh.post.inventory", "FOH denied inventory", f"http={r['status']}",
    "PASS" if r["status"] in (403, 404) else "FAIL")

ADMIN.get("/admin/dashboard")
r = ADMIN.post_form("/admin/restaurants/tenant-cvsu-main-001/inventory",
                    {"name": MARK + "-ing", "quantity": "5", "unit": "kg", "enable_inventory_erp": "1"})
rec("rbac.flag_off.inventory", "403 flag off; param cannot enable", f"http={r['status']}",
    "PASS" if r["status"] == 403 else "FAIL")
r = ADMIN.post_form("/admin/restaurants/tenant-cvsu-main-001/purchase-orders",
                    {"ingredient_id": "x", "quantity": "1"})
rec("rbac.flag_off.purchase_orders", "403 flag off", f"http={r['status']}",
    "PASS" if r["status"] == 403 else "FAIL")
KADMIN.get("/admin/restaurants/tenant-kokoks-003/inventory")
r = KADMIN.post_json("/admin/restaurants/tenant-kokoks-003/inventory",
                     {"name": MARK + "-ing", "quantity": "1", "unit": "kg"})
rec("rbac.flag_on.inventory", "kokoks admin inventory reachable", f"http={r['status']}",
    "PASS" if r["status"] in (200, 201, 422) else "FAIL")
ing_id = ""
try:
    ing_id = jget(r).get("id", "")
except Exception:
    pass

# ------------------------------------------------------------ CSRF sweep
csrf_targets = [
    ("/bookings", {"restaurant_id": "kokoks", "customer_email": "a@b.co", "party_size": "2",
                   "start_at_utc": "2027-01-01T10:00:00Z"}),
    ("/reviews", {"restaurant_id": "kokoks", "rating": "5", "comment": "x" * 12}),
    ("/waitlist/kokoks/join", {"customer_email": "a@b.co", "party_size": "2"}),
    ("/loyalty/earn", {"org_id": "tenant-kokoks-003", "points": "5", "customer_email": "a@b.co"}),
    ("/deposits/hold", {"org_id": "tenant-kokoks-003", "amount_centavos": "100", "customer_email": "a@b.co"}),
    ("/admin/users", {"email": "a@b.co", "first_name": "A", "last_name": "B", "password": "Password123!X"}),
    ("/superadmin/organizations", {"name": "x", "subdomain": "x"}),
    ("/logout", {}),
]
for path, fields in csrf_targets:
    r = anon.request("POST", path, data=fields)
    rec(f"csrf.none.{path}", "403 without token", f"http={r['status']}",
        "PASS" if r["status"] == 403 else "FAIL")
anon.get("/login")
r = anon.request("POST", "/bookings", data={**csrf_targets[0][1], "_csrf": "deadbeef" * 8})
rec("csrf.wrong_token", "403 invalid token", f"http={r['status']}", "PASS" if r["status"] == 403 else "FAIL")
sA, sB = Session("csrfA"), Session("csrfB")
sA.get("/login"); sB.get("/login")
rb = sB.request("POST", "/bookings", data={**csrf_targets[0][1], "_csrf": sA.csrf})
rec("csrf.cross_session", "403 cross-session token", f"http={rb['status']}",
    "PASS" if rb["status"] == 403 else "FAIL")

# ------------------------------------------------------------ INJECTION
for i, payload in enumerate(["' OR '1'='1", "' UNION SELECT 1,2,3-- ", "1' AND SLEEP(2)-- "]):
    r = anon.get("/discover/search?q=" + urllib.parse.quote(payload))
    ok = r["status"] in (200, 400, 422) and "SQL" not in r["body"][:2000]
    rec(f"inject.discover_search.{i}", "clean", f"http={r['status']}", "PASS" if ok else "FAIL")
    r = SUPER.get("/superadmin/users?q=" + urllib.parse.quote(payload))
    ok = r["status"] == 200
    rec(f"inject.superadmin_users.{i}", "200 clean", f"http={r['status']}", "PASS" if ok else "FAIL")

for path in ["/discover?sort=name;DROP", "/discover?sort[]=x&dir[]=y",
             "/superadmin/users?sort=role_mask--&dir=DESC", "/admin/users?sort[]=x",
             "/admin/reservations?sort[]=x&dir[]=x", "/admin/waitlist?sort[]=x"]:
    sess = SUPER if "superadmin" in path else (ADMIN if path.startswith("/admin") else anon)
    r = sess.get(path)
    rec(f"inject.sort.{path[:46]}", "no 500", f"http={r['status']}", "PASS" if r["status"] != 500 else "FAIL")

for path in ["/discover/'%20OR%201=1--", "/menu/'%20OR%201=1--", "/bookings/'%20OR%201=1--",
             "/discover/kokoks/availability?date=2027-13-45",
             "/discover/kokoks/availability?date=2027-02-30",
             "/discover/kokoks/availability?date=' OR 1=1--",
             "/discover/kokoks/availability?party_size=2abc",
             "/waitlist/'%20OR%201=1--/join"]:
    r = anon.get(path)
    rec(f"inject.path.{path[:48]}", "no 500", f"http={r['status']}", "PASS" if r["status"] != 500 else "FAIL")

anon.get("/login")
r = anon.post_form("/bookings", {
    "restaurant_id": "tenant-kokoks-003", "customer_email": f"{MARK}-jug@x.com",
    "customer_name": MARK + " Juggle", "party_size": "2abc",
    "start_at_utc": "2027-06-15T11:00:00Z"})
rec("inject.party_size_juggling", "'2abc' handling", f"http={r['status']} body={r['body'][:110]!r}",
    "PASS" if r["status"] in (200, 201, 400, 409, 422) else "FAIL",
    "carried MINOR if 201" if r["status"] in (200, 201) else "")

r = anon.request("POST", "/login", data={"email": ["user@cvsu.edu.ph", "x@x.com"],
                                        "password": "x", "_csrf": anon.csrf})
rec("inject.hpp_login", "array email clean 4xx", f"http={r['status']}", "PASS" if r["status"] != 500 else "FAIL")

r = anon.get("/discover/search?q=" + urllib.parse.quote("x\r\nX-EIMS-Injected: yes"))
hdrs = " ".join(f"{k}:{v}" for k, v in (r.get("headers") or {}).items())
rec("inject.crlf_header", "no CRLF header injection", f"injected={'X-EIMS-Injected' in hdrs}",
    "PASS" if "X-EIMS-Injected" not in hdrs else "FAIL")

r1 = anon.post_json("/bookings", {"restaurant_id": "tenant-kokoks-003",
                                  "customer_email": f"{MARK}-ct@x.com", "party_size": 2,
                                  "start_at_utc": "2027-06-15T11:00:00Z", "customer_name": "CT"})
r2 = anon.post_form("/loyalty/earn", {"org_id": "tenant-kokoks-003", "points": "5",
                                      "customer_email": f"{MARK}-ct2@x.com"})
rec("inject.content_type.json_bookings", "JSON booking clean", f"http={r1['status']}",
    "PASS" if r1["status"] in (200, 201, 400, 403, 422, 409) else "FAIL")
rec("inject.content_type.form_loyalty", "form loyalty clean", f"http={r2['status']}",
    "PASS" if r2["status"] in (200, 201, 400, 403, 422) else "FAIL")

# ------------------------------------------------------------ XSS
ADMIN.get("/admin/users")
xss_name = '<img src=x onerror=alert("w3rt4")>'
r = ADMIN.post_form("/admin/users", {
    "email": f"{MARK}-xss@cvsu.edu.ph", "first_name": xss_name, "last_name": "Probe",
    "password": "Password123!", "role_mask": "4"})
rec("xss.create_user_raw", "user create", f"http={r['status']}", "PASS" if r["status"] in (200, 302) else "FAIL")
if mysql(f"SELECT COUNT(*) FROM users WHERE email='{MARK}-xss@cvsu.edu.ph'") == "1":
    g = ADMIN.get("/admin/users?q=" + urllib.parse.quote(MARK))
    raw = 'onerror=alert("w3rt4")' in g["body"] and "&lt;" not in g["body"]
    rec("xss.stored_admin_list", "escaped in /admin/users", f"raw={raw}", "PASS" if not raw else "FAIL")
    g2 = SUPER.get("/superadmin/users?q=" + urllib.parse.quote(MARK))
    raw2 = 'onerror=alert("w3rt4")' in g2["body"] and "&lt;" not in g2["body"]
    rec("xss.stored_superadmin_list", "escaped in /superadmin/users", f"raw={raw2}", "PASS" if not raw2 else "FAIL")
    # JSON API render path
    gj = ADMIN.get("/admin/users?format=json&q=" + urllib.parse.quote(MARK))
    rec("xss.json_api", "json returns raw name (consumer must escape)", f"http={gj['status']}",
        "PASS", "obs: API returns unescaped name; SPA consumers must escape")

ADMIN.get("/admin/users")
csv_name = '=HYPERLINK("http://evil.example","x")'
r = ADMIN.post_form("/admin/users", {
    "email": f"{MARK}-csv@cvsu.edu.ph", "first_name": csv_name, "last_name": "Probe",
    "password": "Password123!", "role_mask": "4"})
csv_uid = mysql(f"SELECT id FROM users WHERE email='{MARK}-csv@cvsu.edu.ph'").split("\n")[0]
if csv_uid:
    cs = Session("csvuser")
    login(cs, f"{MARK}-csv@cvsu.edu.ph")
    g = cs.get("/user/export")
    bad = [l for l in g["body"].splitlines() if "HYPERLINK" in l and not l.lstrip('"\'').startswith("'")]
    rec("csv.formula_injection", "formula cell apostrophe-prefixed", f"bad_lines={bad[:1]}",
        "PASS" if not bad else "FAIL")

anon.get("/login")
r = anon.post_form("/discover/kokoks/reviews", {"rating": "1",
                                                "comment": '<svg/onload=alert(1)>w3rt4 padding'})
rv = anon.get("/discover/kokoks/reviews")
rawrev = 'onload=alert(1)' in rv["body"] and "&lt;" not in rv["body"]
rec("xss.review_render", "review payload escaped", f"raw={rawrev}", "PASS" if not rawrev else "FAIL")
rx = anon.get("/discover/search?q=" + urllib.parse.quote('"><script>alert(1)</script>'))
rawref = '"><script>alert(1)</script>' in rx["body"]
rec("xss.reflected_search", "search reflected escaped", f"raw={rawref}", "PASS" if not rawref else "FAIL")

ADMIN.get("/admin/dashboard")
rn = '<b onmouseover=alert(1)>w3rt4</b>'
r = ADMIN.post_form("/admin/restaurants/tenant-cvsu-main-001/update", {"name": rn})
d = anon.get("/discover?q=" + urllib.parse.quote("w3rt4"))
rawn = 'onmouseover=alert(1)' in d["body"] and "&lt;" not in d["body"]
rec("xss.rename_render", "tenant rename escaped publicly", f"http={r['status']} raw={rawn}",
    "PASS" if not rawn else "FAIL")
ADMIN.get("/admin/dashboard")
ADMIN.post_form("/admin/restaurants/tenant-cvsu-main-001/update",
                {"name": "CvSU Main Institutional Commissary"})

# ------------------------------------------------------------ RBAC mass-assignment
ADMIN.get("/admin/users")
r = ADMIN.post_form("/admin/users", {
    "email": f"{MARK}-mass@cvsu.edu.ph", "first_name": "Mass", "last_name": "Assign",
    "password": "Password123!", "role_mask": "4",
    "tenant_id": "tenant-dostres-004", "is_active": "0", "approved": "1"})
mrow = mysql(f"SELECT tenant_id,role_mask FROM users WHERE email='{MARK}-mass@cvsu.edu.ph'")
rec("mass.assign.create_user", "extra params ignored; tenant=session",
    f"http={r['status']} row={mrow!r}", "PASS" if "tenant-cvsu-main-001" in mrow else "FAIL")
mass_uid = mysql(f"SELECT id FROM users WHERE email='{MARK}-mass@cvsu.edu.ph'").split("\n")[0]

# role escalation attempts on OWN created user (full cleanup after)
ADMIN.get("/admin/users")
r = ADMIN.post_form("/admin/users", {
    "email": f"{MARK}-promo@cvsu.edu.ph", "first_name": "Promo", "last_name": "Test",
    "password": "Password123!", "role_mask": "4"})
promo_uid = mysql(f"SELECT id FROM users WHERE email='{MARK}-promo@cvsu.edu.ph'").split("\n")[0]
if promo_uid:
    for rm_try, tag in [("1", "superadmin_bit"), ("[2]", "array_role"), ("2", "admin_bit_allowed")]:
        ADMIN.get("/admin/users")
        fields = {"id": promo_uid, "first_name": "Promo", "last_name": "Test"}
        if rm_try == "[2]":
            fields["role_mask[]"] = "2"
        else:
            fields["role_mask"] = rm_try
        rr = ADMIN.post_form("/admin/users/update", fields)
        got = mysql(f"SELECT role_mask FROM users WHERE id='{promo_uid}'").strip()
        expect_ok = (rm_try == "2")
        rec(f"rbac.update_role.{tag}", "1->[reject] []->[reject] 2->[allow admin]",
            f"http={rr['status']} mask={got}",
            "PASS" if ((got == "2") == expect_ok and (rm_try != "2" or got == "2")) else "FAIL")
    # cleanup: delete promo + mass + xss + csv users
    for uid in [promo_uid, mass_uid]:
        if uid:
            ADMIN.get("/admin/users")
            ADMIN.post_form("/admin/users/delete", {"id": uid, "confirm": "1"})
for em in [f"{MARK}-xss@cvsu.edu.ph", f"{MARK}-csv@cvsu.edu.ph"]:
    uid = mysql(f"SELECT id FROM users WHERE email='{em}'").split("\n")[0]
    if uid:
        ADMIN.get("/admin/users")
        ADMIN.post_form("/admin/users/delete", {"id": uid, "confirm": "1"})

ADMIN.get("/admin/users")
r = ADMIN.post_form("/admin/users/update", {"id": "usr-admin-002", "first_name": "Admin",
                                            "last_name": "User", "role_mask": "4"})
rm = mysql("SELECT role_mask FROM users WHERE id='usr-admin-002'")
rec("rbac.self_role_change", "admin cannot change own role", f"http={r['status']} mask={rm}",
    "PASS" if rm.strip() == "2" else "FAIL")

# ------------------------------------------------------------ customer_id foreign attach
kok_tbl = mysql("SELECT id FROM dining_tables WHERE org_id='tenant-kokoks-003' AND archived_at IS NULL LIMIT 1").split("\n")[0]
foreign_cust = mysql("SELECT id FROM users WHERE tenant_id='tenant-dostres-004' LIMIT 1").split("\n")[0]
attached_res = None
if kok_tbl and foreign_cust:
    for slot in ["2027-07-01T12:00:00Z", "2027-07-03T18:00:00Z", "2027-07-05T10:00:00Z"]:
        KADMIN.get("/admin/restaurants/tenant-kokoks-003/reservations/create")
        r = KADMIN.post_json("/admin/restaurants/tenant-kokoks-003/reservations", {
            "table_ids": [kok_tbl], "party_size": 2, "start_at_utc": slot,
            "customer_id": foreign_cust, "customer_email": "w3rt4-foreign@x.com",
            "notes": MARK + " foreign-cust"})
        if r["status"] in (200, 201):
            attached_res = jget(r).get("id")
            break
    rec("attach.foreign_customer_id", "foreign customer_id rejected (422)",
        f"http={r['status']} body={r['body'][:130]!r}",
        "PASS" if r["status"] in (400, 422) else "FAIL")
    if attached_res:
        cid = mysql(f"SELECT customer_id FROM reservations WHERE id='{attached_res}'")
        rec("attach.foreign_customer_id.persisted", "reservation must not bind foreign user",
            f"res={attached_res} customer_id={cid!r} foreign={foreign_cust}",
            "FAIL" if cid.strip() == foreign_cust else "PASS")
        KADMIN.get("/admin/restaurants/tenant-kokoks-003/reservations")
        KADMIN.post_form(f"/admin/restaurants/tenant-kokoks-003/reservations/{attached_res}/cancel", {})

# ------------------------------------------------------------ unauth privacy + GET side-effect
g = anon.get("/deposits/balance?org_id=tenant-kokoks-003&customer_email=stress.005727@kokoks.cvsu.edu.ph")
rec("privacy.deposit_balance_unauth", "deposit balance should require auth",
    f"http={g['status']} body={g['body'][:110]!r}", "PASS" if g["status"] in (401, 403) else "FAIL")
g = anon.get("/loyalty/points?org_id=tenant-kokoks-003&customer_email=stress.005727@kokoks.cvsu.edu.ph")
rec("privacy.loyalty_points_unauth", "loyalty points should require auth",
    f"http={g['status']} body={g['body'][:110]!r}", "PASS" if g["status"] in (401, 403) else "FAIL")
probe_email = f"{MARK}-getprobe@x.com"
before = mysql(f"SELECT COUNT(*) FROM users WHERE email='{probe_email}'")
g = anon.get("/loyalty/points?org_id=tenant-kokoks-003&customer_email=" + urllib.parse.quote(probe_email))
after = mysql(f"SELECT COUNT(*) FROM users WHERE email='{probe_email}'")
rec("sideeffect.get_creates_user", "GET must not create users",
    f"http={g['status']} before={before} after={after}", "PASS" if before == after else "FAIL")

# ------------------------------------------------------------ LEDGER THEFT via unverified booking email
victim_email = f"{MARK}-victim@x.com"
anon.get("/login")
r = anon.post_form("/deposits/hold", {
    "org_id": "tenant-kokoks-003", "amount_centavos": "500000",
    "customer_email": victim_email, "reason": MARK + " victim deposit"})
vb = anon.get("/deposits/balance?org_id=tenant-kokoks-003&customer_email=" + urllib.parse.quote(victim_email))
try:
    vbal_before = int(jget(vb).get("balance_centavos", -1))
except Exception:
    vbal_before = -2
rec("ledger.victim_deposit_setup", "victim deposit held (self-mint, known design)",
    f"http={r['status']} balance={vbal_before}", "PASS" if vbal_before > 0 else "FAIL")

atk_res = None
for slot in ["2027-07-02T12:00:00Z", "2027-07-04T18:00:00Z", "2027-07-06T10:00:00Z"]:
    r = anon.post_form("/bookings", {
        "restaurant_id": "tenant-kokoks-003", "customer_email": victim_email,
        "customer_name": "W3RT4 Attacker", "customer_phone": "0917",
        "party_size": "2", "start_at_utc": slot, "notes": MARK + " attacker booking"})
    try:
        atk_res = jget(r).get("id") or jget(r).get("token")
    except Exception:
        atk_res = None
    if atk_res:
        break
rec("ledger.attacker_booking", "attacker books with victim email",
    f"http={r['status']} res={atk_res}", "PASS" if atk_res else "FAIL")

if atk_res:
    KADMIN.get("/admin/restaurants/tenant-kokoks-003/reservations")
    rc = KADMIN.post_form(f"/admin/restaurants/tenant-kokoks-003/reservations/{atk_res}/confirm", {})
    r = KADMIN.post_form(f"/admin/restaurants/tenant-kokoks-003/reservations/{atk_res}/checkout",
                         {"bill_centavos": "300000"})
    try:
        applied = int(jget(r).get("deposit_applied_centavos", -1))
    except Exception:
        applied = -2
    vb2 = anon.get("/deposits/balance?org_id=tenant-kokoks-003&customer_email=" + urllib.parse.quote(victim_email))
    try:
        vbal_after = int(jget(vb2).get("balance_centavos", -1))
    except Exception:
        vbal_after = -2
    rec("ledger.deposit_theft", "unverified email booking must NOT spend victim deposit",
        f"confirm={rc['status']} checkout={r['status']} applied={applied} victim {vbal_before}->{vbal_after}",
        "FAIL" if applied and applied > 0 else "PASS")

# ------------------------------------------------------------ INFO LEAKAGE
for path in ["/.env", "/.git/HEAD", "/.git/config", "/docker-compose.yaml", "/docker-compose.yml",
             "/phpinfo.php", "/info.php", "/server-status", "/storage/fallback.sqlite",
             "/storage/sessions/", "/.htaccess", "/composer.json", "/src/app/Core/Database.php"]:
    r = anon.get(path)
    rec(f"leak.{path}", "404/403", f"http={r['status']} len={len(r['body'])}",
        "PASS" if r["status"] in (404, 403) else "FAIL")
h = anon.get("/health")
rec("leak.health_verbose", "/health verbosity", f"body={h['body'][:160]!r}", "PASS", "KNOWN NIT: verbose telemetry")
r = anon.get("/diagnostics/sabotage")
rec("leak.sabotage_404", "sabotage -> 404", f"http={r['status']}", "PASS" if r["status"] == 404 else "FAIL")
anon.get("/login")
r = anon.post_json("/bookings", {"restaurant_id": "tenant-kokoks-003",
                                 "customer_email": f"{MARK}-n500@x.com", "party_size": 2,
                                 "start_at_utc": "2027-06-15T11:00:00Z", "table_ids": [["tbl-x"]]})
leak_php = ("/var/www" in r["body"] or "Fatal error" in r["body"] or "Stack trace" in r["body"])
rec("leak.error_500_verbose", "500 page no path/stack leak",
    f"http={r['status']} leak={leak_php}", "PASS" if not leak_php else "FAIL")
r = anon.get("/")
rec("leak.headers", "server header", f"server={r['headers'].get('Server','-')} xpb={r['headers'].get('X-Powered-By','-')}",
    "PASS", "obs")

# ------------------------------------------------------------ SUPERADMIN surfaces
SUPER.get("/superadmin/organizations")
r = SUPER.post_form("/superadmin/organizations", {"name": MARK + " Org", "subdomain": f"{MARK.lower()}-{TS}"})
newtid = mysql(f"SELECT id FROM tenants WHERE subdomain='{MARK.lower()}-{TS}'").split("\n")[0]
rec("sa.org_create", "create org 302", f"http={r['status']} id={newtid}", "PASS" if r["status"] in (200, 302) else "FAIL")
SUPER.get("/superadmin/organizations")
r = SUPER.post_form("/superadmin/organizations", {"name": "dup", "subdomain": "kokoks"})
rec("sa.org_dup_subdomain", "dup subdomain -> clean 4xx", f"http={r['status']}",
    "PASS" if r["status"] in (400, 409, 422) else "FAIL", "500=unhandled UNIQUE" if r["status"] == 500 else "")
SUPER.get("/superadmin/organizations")
r = SUPER.post_form("/superadmin/organizations", {"name": MARK + " Bad", "subdomain": "Bad Sub!/@#"})
badrow = mysql(f"SELECT id FROM tenants WHERE subdomain='Bad Sub!/@#'")
rec("sa.org_bad_subdomain", "invalid subdomain rejected", f"http={r['status']} created={bool(badrow)}",
    "PASS" if not badrow else "FAIL")
if badrow:
    SUPER.get("/superadmin/organizations")
    SUPER.post_form("/superadmin/organizations/update",
                    {"id": badrow.split('\n')[0], "name": MARK + " Bad", "subdomain": "Bad Sub!/@#"})
if newtid:
    SUPER.get("/superadmin/organizations")
    SUPER.post_form("/superadmin/organizations/update",
                    {"id": newtid, "name": MARK + " Org", "subdomain": f"{MARK.lower()}-{TS}"})

# ------------------------------------------------------------ MASS-DATA / PERF
def timed(path, sess, n=2):
    out = []
    for _ in range(n):
        t0 = time.time()
        r = sess.get(path)
        out.append((round(time.time() - t0, 2), r["status"]))
    return out

t1 = timed("/superadmin/users?q=stress", SUPER)
t2 = timed("/superadmin/users?q=" + urllib.parse.quote("a" * 100), SUPER)
t3 = timed("/superadmin/users?role=admin&sort=created&dir=DESC", SUPER)
t4 = timed("/superadmin/audit-logs?page=0", SUPER)
t5 = timed("/superadmin/audit-logs?page=999999", SUPER, 1)
t6 = timed("/admin/users?q=stress", KADMIN)
mx = max(x[0] for v in (t1, t2, t3, t4, t5, t6) for x in v)
rec("perf.massdata", "15k-user/25k-log queries responsive",
    f"max={mx}s t1={t1} t4={t4} t5={t5} t6={t6}", "PASS" if mx < 15 else "FAIL")
r = SUPER.get("/superadmin/users?q=" + urllib.parse.quote("%%"))
rec("perf.like_wildcard", "%% escaped literal", f"http={r['status']}", "PASS" if r["status"] == 200 else "FAIL")

# ------------------------------------------------------------ TOKEN SECURITY
mtok_res = mysql(f"SELECT id FROM reservations WHERE notes LIKE '%{MARK}%' AND status NOT IN ('completed','cancelled') ORDER BY created_at DESC LIMIT 1").split("\n")[0]
if not mtok_res:
    mtok_res = mysql(f"SELECT id FROM reservations WHERE notes LIKE '%{MARK}%' ORDER BY created_at DESC LIMIT 1").split("\n")[0]
if mtok_res:
    g = anon.get(f"/bookings/{mtok_res}")
    rec("token.booking_view", "view by token", f"http={g['status']}", "PASS" if g["status"] == 200 else "FAIL")
    g2 = anon.get("/bookings/" + "a" * 36)
    rec("token.booking_guess", "random token 404", f"http={g2['status']}",
        "PASS" if g2["status"] in (404, 400) else "FAIL")
    # if still active, cancel via guest then probe confirm/checkout
    st = mysql(f"SELECT status FROM reservations WHERE id='{mtok_res}'")
    if st and st not in ("completed", "cancelled", "no_show"):
        anon.get("/login")
        anon.post_form(f"/bookings/{mtok_res}/cancel", {})
    g3 = anon.get(f"/bookings/{mtok_res}/confirm")
    rec("token.confirm_after_cancel", "confirm on terminal -> 4xx",
        f"http={g3['status']}", "PASS" if g3["status"] in (404, 409, 422) else "FAIL")
    anon.get("/login")
    rc2 = anon.post_form(f"/bookings/{mtok_res}/checkout", {})
    rec("token.checkout_after_cancel", "checkout on terminal -> 4xx",
        f"http={rc2['status']}", "PASS" if rc2["status"] in (404, 409, 422) else "FAIL")
    g4 = anon.get(f"/bookings/{mtok_res}")
    rec("token.view_after_cancel", "cancelled booking still viewable (KNOWN bearer)",
        f"http={g4['status']}", "PASS", "documented MINOR m9")
else:
    rec("token.booking_view", "no w3-rt4 booking found", "n/a", "SKIP")

anon.get("/login")
r = anon.post_form("/waitlist/kokoks/join", {"customer_email": f"{MARK}-wl@x.com", "party_size": "2"})
wtok = jget(r).get("token") or jget(r).get("id")
if wtok:
    g = anon.get(f"/waitlist/{wtok}/position")
    rec("token.waitlist_position", "position view", f"http={g['status']}", "PASS" if g["status"] == 200 else "FAIL")
    anon.get("/login")
    anon.post_form(f"/waitlist/{wtok}/cancel", {})
    g2 = anon.get(f"/waitlist/{wtok}/position")
    rec("token.waitlist_after_cancel", "position after cancel", f"http={g2['status']} body={g2['body'][:70]!r}",
        "PASS", "obs")
else:
    rec("token.waitlist_join", "join returns token", f"http={r['status']} body={r['body'][:90]!r}", "FAIL")

# ------------------------------------------------------------ RATE LIMIT brute force (LAST)
brute_email = "stress.005727@kokoks.cvsu.edu.ph"
codes = []
for i in range(7):
    anon.get("/login")
    r = anon.post_form("/login", {"email": brute_email, "password": f"Wrong{i}Password!"})
    codes.append(r["status"])
rec("ratelimit.brute_force", "throttle trips within ~10 failures", f"codes={codes}",
    "PASS" if 429 in codes else "FAIL")
r = anon.post_form("/login", {"email": brute_email, "password": PW})
rec("ratelimit.post_block_valid", "valid pw 429 while blocked", f"http={r['status']}",
    "PASS" if r["status"] == 429 else "FAIL", "uniform anti-enumeration")

flood = []
for i in range(25):
    rr = anon.post_form("/bookings", {"restaurant_id": "kokoks", "customer_email": "bad",
                                      "party_size": "0", "start_at_utc": "bad"})
    flood.append(rr["status"])
rec("ratelimit.public_post_flood", "25 invalid public POSTs",
    f"uniq={sorted(set(flood))} first5={flood[:5]}", "PASS", "no app throttle on public POSTs (INFO)")

# clear counters (documented ops procedure)
subprocess.run(["docker", "exec", "eims_db", "sh", "-c",
                'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE" -e "DELETE FROM login_attempts;"'],
               capture_output=True, text=True, timeout=20)
print("cleared login_attempts")

# ------------------------------------------------------------ cleanup created users (non-deleted leftovers)
for em in [f"{MARK}-getprobe@x.com", f"{MARK}-jug@x.com", f"{MARK}-ct@x.com", f"{MARK}-ct2@x.com",
           f"{MARK}-wl@x.com", f"{MARK}-victim@x.com"]:
    uid = mysql(f"SELECT id FROM users WHERE email='{em}' AND tenant_id='tenant-kokoks-003'").split("\n")[0]
    # guest users can't be deleted via admin of another tenant; leave (append-only, marked)

# ------------------------------------------------------------ totals
fails = [r for r in RESULTS if r[3] in ("FAIL", "BLOCKER", "MAJOR", "MINOR")]
passes = [r for r in RESULTS if r[3] == "PASS"]
skips = [r for r in RESULTS if r[3] == "SKIP"]
print(f"\n=== TOTALS: PASS={len(passes)} ISSUE={len(fails)} SKIP={len(skips)} TOTAL={len(RESULTS)} ===")
for r in fails:
    print("ISSUE:", r[0], "|", r[3], "|", r[4])

with open("dev/e2e/pw/w3_rt4_results.json", "w") as f:
    json.dump([{"name": r[0], "expected": r[1], "actual": r[2], "severity": r[3], "note": r[4]}
               for r in RESULTS], f, indent=1)
