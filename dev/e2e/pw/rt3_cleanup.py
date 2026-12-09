#!/usr/bin/env python3
"""RT3 cleanup: cancel all non-terminal e2e-rt3* reservations + free leaked slots."""
import json, re, urllib.request, urllib.parse, urllib.error, http.cookiejar, subprocess

BASE = "http://localhost:8080"
ORG = "tenant-kokoks-003"

class Client:
    def __init__(self):
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.csrf = ""
    def req(self, method, path, data=None):
        h = {"Accept": "application/json", "User-Agent": "eims-rt3-cleanup"}
        body = None
        if data is not None:
            body = urllib.parse.urlencode(data).encode()
            h["Content-Type"] = "application/x-www-form-urlencoded"
        r = urllib.request.Request(BASE + path, data=body, headers=h, method=method)
        try:
            with self.op.open(r, timeout=30) as resp:
                return resp.status, resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")
    def post(self, p, d=None): return self.req("POST", p, d)
    def get(self, p): return self.req("GET", p)

sa = Client()
st, body = sa.get("/login")
m = re.search(r'name="_csrf" value="([0-9a-f]+)"', body)
sa.csrf = m.group(1)
sa.post("/login", {"email": "superadmin@cvsu.edu.ph", "password": "Password123!", "_csrf": sa.csrf})
st, body = sa.get("/admin/dashboard")
m = re.search(r'name="_csrf" value="([0-9a-f]+)"', body)
if m: sa.csrf = m.group(1)

# reservations still holding slots (pending/confirmed/seated) for e2e-rt3 emails
sql = ("SELECT r.id FROM reservations r JOIN users u ON r.customer_id=u.id "
       "WHERE u.email LIKE 'e2e-rt3%' AND r.status IN ('pending','confirmed','seated')")
out = subprocess.run(["docker", "exec", "eims_db", "mysql", "-ueims_user",
                      "-peims_password", "eims_db", "-N", "-e", sql],
                     capture_output=True, text=True)
ids = [l.strip() for l in out.stdout.splitlines() if l.strip()]
print("active e2e-rt3 reservations:", len(ids))
ok = fail = 0
for rid in ids:
    st, body = sa.post(f"/admin/restaurants/{ORG}/reservations/{rid}/cancel", {"_csrf": sa.csrf})
    if st == 200:
        ok += 1
    else:
        fail += 1
        print("cancel fail", rid, st, body[:150])
# also free slots leaked by update()->cancelled (res already 'cancelled' but slots remain)
sql2 = ("SELECT DISTINCT rt.reservation_id FROM reservation_slots rs "
        "JOIN reservation_tables rt ON rs.table_id = rt.table_id "
        "JOIN reservations r ON r.id = rt.reservation_id "
        "JOIN users u ON r.customer_id = u.id "
        "WHERE u.email LIKE 'e2e-rt3%' AND r.status = 'cancelled'")
out2 = subprocess.run(["docker", "exec", "eims_db", "mysql", "-ueims_user",
                       "-peims_password", "eims_db", "-N", "-e", sql2],
                      capture_output=True, text=True)
leaked = [l.strip() for l in out2.stdout.splitlines() if l.strip()]
print("cancelled-but-slot-holding:", len(leaked))
for rid in leaked:
    st, body = sa.post(f"/admin/restaurants/{ORG}/reservations/{rid}/cancel", {"_csrf": sa.csrf})
    print("re-cancel", rid[:12], st)

# NOTE: waitlist_entries store no email (customer_id often NULL) and auto-expire
# after 24h, so they are left to expire rather than risk touching other agents' rows.
print("cleanup done", ok, "cancelled,", fail, "failed")
