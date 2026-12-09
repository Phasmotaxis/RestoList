#!/usr/bin/env python3
"""RT3 follow-up: retests with correct CSRF/routes + race repeats."""
import json, re, time, urllib.request, urllib.parse, urllib.error, http.cookiejar
from concurrent.futures import ThreadPoolExecutor

BASE = "http://localhost:8080"
TS = str(int(time.time()))
PFX = f"e2e-rt3b-{TS}"
ORG = "tenant-kokoks-003"
RESULTS = []

def rec(name, expected, actual, severity, evidence=""):
    RESULTS.append((name, expected, actual, severity, evidence))
    print(f"[{severity:7}] {name}: exp={expected} act={actual} {evidence}")

class Client:
    def __init__(self, label=""):
        self.label = label
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.csrf = ""
    def _req(self, method, path, data=None):
        headers = {"Accept": "application/json", "User-Agent": "eims-rt3b/1.0"}
        body = None
        if data is not None:
            body = urllib.parse.urlencode(data).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = urllib.request.Request(BASE + path, data=body, headers=headers, method=method)
        try:
            with self.op.open(req, timeout=30) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")
        except Exception as e:
            return -1, f"EXC {e}"
    def get(self, p): return self._req("GET", p)
    def post(self, p, d=None): return self._req("POST", p, d)
    def harvest(self, path="/login"):
        st, body = self.get(path)
        m = re.search(r'name="_csrf" value="([0-9a-f]+)"', body) or re.search(r'csrf-token" content="([0-9a-f]+)"', body)
        if m: self.csrf = m.group(1)
        return self.csrf
    def post_form(self, path, data=None):
        d = dict(data or {})
        if self.csrf: d.setdefault("_csrf", self.csrf)
        return self.post(path, d)
    def jpost(self, path, data=None):
        st, body = self.post_form(path, data)
        try: return st, json.loads(body)
        except Exception: return st, {"_raw": body[:300]}
    def jget(self, path):
        st, body = self.get(path)
        try: return st, json.loads(body)
        except Exception: return st, {"_raw": body[:300]}

def login(c, email):
    c.harvest("/login")
    c.post("/login", {"email": email, "password": "Password123!", "_csrf": c.csrf})
    c.harvest("/admin/dashboard" if "admin" in email or "superadmin" in email else "/discover")

def book(c, email, start):
    return c.jpost("/bookings", {"org_id": ORG, "customer_email": email, "party_size": 2,
                                 "start_at_utc": start, "customer_name": "RT3B"})

def status_of(rid):
    c = Client(); st, j = c.jget(f"/bookings/{rid}")
    return j.get("status") if isinstance(j, dict) else None

anon = Client("anon"); anon.harvest("/login")
sa = Client("sa"); login(sa, "superadmin@cvsu.edu.ph")
print("sa csrf", bool(sa.csrf))

# --- 1. loyalty earn WITH session CSRF (no auth) ---
le = f"{PFX}-loy@example.com"
st, jl = anon.jpost("/loyalty/earn", {"org_id": ORG, "customer_email": le,
                                      "points": 250000, "reason": "RT3 self-earn w/ csrf"})
rec("loyalty earn arbitrary (with csrf, unauth)", "reject/auth",
    f"HTTP {st} {jl}", "MAJOR" if st == 201 else "PASS")
st, pts = anon.jget(f"/loyalty/points?org_id={ORG}&customer_email={urllib.parse.quote(le)}")
cust = pts.get("customer_id") if isinstance(pts, dict) else None
bal = pts.get("balance_points") if isinstance(pts, dict) else None
rec("loyalty balance after self-earn", "0", f"balance={bal} cust={cust}", "INFO")
# cross-session redeem of that balance
if cust and bal:
    st, jr = Client("thief").jpost("/loyalty/redeem", {
        "org_id": ORG, "customer_id": cust, "points": bal, "reason": "RT3 thief redeem"})
    # thief has no csrf harvested -> will 403; give it one
    if st == 403:
        t = Client("thief2"); t.harvest("/login")
        st, jr = t.jpost("/loyalty/redeem", {"org_id": ORG, "customer_id": cust,
                                             "points": bal, "reason": "RT3 thief redeem"})
    rec("redeem arbitrary customer_id cross-session", "reject (ownership)",
        f"HTTP {st} {jr}", "MAJOR" if st == 200 else "PASS")
    st, jr2 = anon.jpost("/loyalty/redeem", {"org_id": ORG, "customer_id": cust,
                                             "points": 10, "reason": "post-redeem"})
    rec("redeem after drain", "422 insufficient", f"HTTP {st} {jr2}",
        "PASS" if st == 422 else "MINOR")
# earn for another tenant's user id? try customer_id of admin user (cross-tenant pollution)
st, jl = anon.jpost("/loyalty/earn", {"org_id": ORG, "customer_id": "usr-admin-002",
                                      "points": 500, "reason": "cross-tenant probe"})
rec("loyalty earn arbitrary user id", "reject/404", f"HTTP {st} {jl}",
    "MINOR" if st in (200, 201) else "PASS")

# --- 2. admin waitlist via restaurant-scoped routes ---
we = f"{PFX}-wl@example.com"
st, w = anon.jpost(f"/waitlist/{ORG}/join", {"customer_email": we, "party_size": 2})
wid = w.get("id")
st, jn = sa.jpost(f"/admin/restaurants/{ORG}/waitlist/{wid}/notify", {})
rec("admin notify (scoped route)", "200 notified", f"HTTP {st} {jn}",
    "PASS" if st == 200 else "MINOR")
st, pj = anon.jget(f"/waitlist/{wid}/position?format=json")
rec("notified entry guest view", "status=notified", f"{pj}", "INFO")
st, jp = sa.jpost(f"/admin/restaurants/{ORG}/waitlist/{wid}/position", {"position": 1})
rec("admin position override", "200", f"HTTP {st} {jp}", "INFO")
st, jp2 = sa.jpost(f"/admin/restaurants/{ORG}/waitlist/{wid}/position", {"position": -3})
rec("admin negative position", "clamped/reject", f"HTTP {st} {jp2}", "MINOR")
# does notified entry get backfilled? trigger a cancel
st, bt = book(anon, f"{PFX}-trig@example.com", "2027-09-01T18:00:00Z")
rt = bt.get("id")
sa.jpost(f"/admin/restaurants/{ORG}/reservations/{rt}/cancel", {})
st, pj2 = anon.jget(f"/waitlist/{wid}/position?format=json")
rec("notified entry after cancel-backfill", "promoted or stays",
    f"status={pj2.get('status')}", "INFO")

# --- 3. guest checkout vs admin cancel race WITH csrf (3 rounds) ---
outs = []
for i in range(3):
    e = f"{PFX}-race{i}@example.com"
    st, b = book(anon, e, f"2027-09-0{i+2}T18:00:00Z")
    rid = b.get("id")
    anon.get(f"/bookings/{rid}/confirm?format=json")
    sa.jpost(f"/admin/restaurants/{ORG}/reservations/{rid}/confirm", {})
    def gc():
        c = Client(); c.harvest("/login")
        return c.jpost(f"/bookings/{rid}/checkout", {"bill_centavos": 5000})
    def ac():
        c = Client(); login(c, "superadmin@cvsu.edu.ph")
        return c.jpost(f"/admin/restaurants/{ORG}/reservations/{rid}/cancel", {})
    with ThreadPoolExecutor(2) as ex:
        g = ex.submit(gc); a = ex.submit(ac)
        gr, ar = g.result(), a.result()
    outs.append((gr[0], ar[0], status_of(rid)))
rec("guest checkout vs admin cancel x3", "consistent terminal, no 500",
    str(outs), "MAJOR" if any(o[2] is None for o in outs) else "MINOR")

# --- 4. admin checkout directly from pending (skip confirm+seat) ---
st, b = book(anon, f"{PFX}-pendco@example.com", "2027-09-10T18:00:00Z")
rp = b.get("id")
st, jc = sa.jpost(f"/admin/restaurants/{ORG}/reservations/{rp}/checkout", {"bill_centavos": 9000})
rec("admin checkout pending->completed", "reject (must seat first?)",
    f"HTTP {st} {jc}", "MAJOR" if st == 200 else "PASS")

# --- 5. guest confirm on seated (double-confirm via GET) ---
st, b = book(anon, f"{PFX}-dbl@example.com", "2027-09-11T18:00:00Z")
rd = b.get("id")
sa.jpost(f"/admin/restaurants/{ORG}/reservations/{rd}/confirm", {})  # pending->confirmed
sa.jpost(f"/admin/restaurants/{ORG}/reservations/{rd}/confirm", {})  # confirmed->seated
st, body = anon.get(f"/bookings/{rd}/confirm?format=json")
rec("guest confirm on seated", "409", f"HTTP {st} {body[:200]}", "PASS" if st == 409 else "MINOR")

# --- 6. deposit: hold->checkout->hold->checkout on SAME reservation impossible;
#        but verify apply can't exceed balance across rapid double-hold ---
de = f"{PFX}-dep@example.com"
for amt in (100000, 100000):
    anon.jpost("/deposits/hold", {"org_id": ORG, "customer_email": de, "amount_centavos": amt})
st, bal = anon.jget(f"/deposits/balance?org_id={ORG}&customer_email={urllib.parse.quote(de)}")
rec("deposit balance after 2 holds", "200000", f"{bal.get('balance_centavos') if isinstance(bal,dict) else bal}", "INFO")
# checkout huge bill drains entire minted balance
st, b = book(anon, de, "2027-09-12T18:00:00Z")
rx = b.get("id")
anon.get(f"/bookings/{rx}/confirm?format=json")
sa.jpost(f"/admin/restaurants/{ORG}/reservations/{rx}/confirm", {})
st, jc = anon.jpost(f"/bookings/{rx}/checkout", {"bill_centavos": 10**12})
rec("checkout drains minted deposit", "applied<=real funds",
    f"HTTP {st} applied={jc.get('deposit_applied_centavos')} pts={jc.get('loyalty_points_awarded')}",
    "MAJOR")
st, bal2 = anon.jget(f"/deposits/balance?org_id={ORG}&customer_email={urllib.parse.quote(de)}")
rec("deposit balance after drain", "0", f"{bal2.get('balance_centavos') if isinstance(bal2,dict) else bal2}", "INFO")

print("\n=== RT3B SUMMARY ===")
counts = {}
for r in RESULTS: counts[r[3]] = counts.get(r[3], 0) + 1
print(counts, "total", len(RESULTS))
for r in RESULTS:
    if r[3] in ("BLOCKER", "MAJOR", "MINOR"):
        print(f"{r[3]:7} | {r[0]} | {r[1]} | {r[2]} | {r[4]}")
with open("dev/e2e/pw/rt3b_raw_results.json", "w") as f:
    json.dump([{"name": r[0], "expected": r[1], "actual": r[2], "severity": r[3], "evidence": r[4]} for r in RESULTS], f, indent=2)
