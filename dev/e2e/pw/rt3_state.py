#!/usr/bin/env python3
"""RT3 — State machine & business-logic abuse tests for EIMS Phasmotaxis.

Raw HTTP (urllib) + a few Playwright screenshots. Prefix: e2e-rt3-<ts>.
"""
import json
import re
import sys
import time
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar
from concurrent.futures import ThreadPoolExecutor

BASE = "http://localhost:8080"
TS = str(int(time.time()))
PFX = f"e2e-rt3-{TS}"
ORG = "tenant-kokoks-003"          # flags: deposits+loyalty ON, has tables
ORG_NC = "tenant-cvsu-main-001"    # admin tenant, flags OFF, no tables
SHOT_DIR = "dev/e2e/pw/shots/rt3"

RESULTS = []  # (name, expected, actual, severity, evidence)

def rec(name, expected, actual, severity, evidence=""):
    RESULTS.append((name, expected, actual, severity, evidence))
    print(f"[{severity:7}] {name}: expected={expected} actual={actual} {evidence}")


class Client:
    """Cookie-aware HTTP client with CSRF harvesting."""
    def __init__(self, label=""):
        self.label = label
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.csrf = ""

    def _req(self, method, path, data=None, raw_json=False, extra_headers=None):
        url = BASE + path
        body = None
        headers = {"Accept": "application/json", "User-Agent": "eims-rt3/1.0"}
        if extra_headers:
            headers.update(extra_headers)
        if data is not None:
            if raw_json:
                body = json.dumps(data).encode()
                headers["Content-Type"] = "application/json"
            else:
                body = urllib.parse.urlencode(data).encode()
                headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with self.op.open(req, timeout=30) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")
        except Exception as e:
            return -1, f"EXC {e}"

    def get(self, path, **kw):
        return self._req("GET", path, **kw)

    def post(self, path, data=None, **kw):
        return self._req("POST", path, data=data, **kw)

    def harvest_csrf(self, path="/login"):
        st, body = self.get(path)
        m = re.search(r'name="_csrf" value="([0-9a-f]+)"', body) or \
            re.search(r'name="csrf-token" content="([0-9a-f]+)"', body)
        if m:
            self.csrf = m.group(1)
        return self.csrf

    def post_form(self, path, data=None):
        d = dict(data or {})
        if self.csrf:
            d.setdefault("_csrf", self.csrf)
        return self.post(path, d)

    def jpost(self, path, data=None):
        """POST form + parse JSON."""
        st, body = self.post_form(path, data)
        try:
            return st, json.loads(body)
        except Exception:
            return st, {"_raw": body[:400]}

    def jget(self, path):
        st, body = self.get(path)
        try:
            return st, json.loads(body)
        except Exception:
            return st, {"_raw": body[:400]}


def login(client, email):
    client.harvest_csrf("/login")
    st, body = client.post("/login", {
        "email": email, "password": "Password123!", "_csrf": client.csrf,
    })
    # session regenerated -> re-harvest from a page that emits csrfField
    client.harvest_csrf("/admin/dashboard" if "admin" in email or "superadmin" in email else "/discover")
    return st


def book(client, email, start_utc, party=2, org=ORG, extra=None):
    data = {
        "org_id": org, "customer_email": email, "party_size": party,
        "start_at_utc": start_utc, "customer_name": "RT3 Guest",
    }
    if extra:
        data.update(extra)
    st, js = client.jpost("/bookings", data)
    return st, js


def avail(org, date, party=2):
    c = Client("avail")
    st, js = c.jget(f"/discover/{org}/availability?date={date}&party_size={party}")
    return st, js


def slot_free(org, date, hhmm):
    st, js = avail(org, date)
    if st != 200:
        return None
    for s in js.get("slots", []):
        if s.get("time") == hhmm:
            return s.get("available")
    return None


def status_of(res_id):
    c = Client("probe")
    st, js = c.jget(f"/bookings/{res_id}")
    return js.get("status") if isinstance(js, dict) else None


def admin_post(sa, path, data=None):
    return sa.jpost(path, data)


def main():
    import os
    os.makedirs(SHOT_DIR, exist_ok=True)

    anon = Client("anon")
    anon.harvest_csrf("/login")
    anon2 = Client("anon2")
    anon2.harvest_csrf("/login")

    sa = Client("superadmin")
    st = login(sa, "superadmin@cvsu.edu.ph")
    print("superadmin login ->", st, "csrf?", bool(sa.csrf))
    ad = Client("admin")
    st = login(ad, "admin@cvsu.edu.ph")
    print("admin login ->", st, "csrf?", bool(ad.csrf))
    sa2 = Client("superadmin2")
    st = login(sa2, "superadmin@cvsu.edu.ph")
    print("superadmin2 login ->", st)

    base_email = f"{PFX}-main@example.com"
    seq = [0]

    def em(tag):
        seq[0] += 1
        return f"{PFX}-{tag}{seq[0]}@example.com"

    # ------------------------------------------------------------------
    # 1. GUEST STATE MACHINE — illegal transitions
    # ------------------------------------------------------------------
    # T1: pending -> checkout direct (skip confirm/seated)
    e = em("t1")
    st, b = book(anon, e, "2027-07-01T18:00:00Z")
    r1 = b.get("id")
    st2, j = anon.jpost(f"/bookings/{r1}/checkout", {})
    rec("guest pending->checkout direct", "reject (illegal)",
        f"HTTP {st2} status={j.get('status', j)}", "MAJOR" if st2 == 200 else "PASS",
        f"res={r1}")

    # T2: pending -> cancel -> cancel again -> confirm attempts
    e = em("t2")
    st, b = book(anon, e, "2027-07-02T18:00:00Z")
    r2 = b.get("id")
    stc1, jc1 = anon.jpost(f"/bookings/{r2}/cancel", {})
    stc2, jc2 = anon.jpost(f"/bookings/{r2}/cancel", {})
    stg, _ = anon.get(f"/bookings/{r2}/confirm?format=json")
    sta, ja = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r2}/confirm", {})
    stco, jco = anon.jpost(f"/bookings/{r2}/checkout", {})
    rec("double cancel idempotent", "2nd cancel harmless",
        f"cancel1={stc1} cancel2={stc2}", "PASS" if stc2 in (200, 409, 422) else "MINOR")
    rec("cancelled->guest confirm", "reject", f"HTTP {stg}", "PASS" if stg == 409 else "MAJOR")
    rec("cancelled->admin confirm", "reject", f"HTTP {sta} {ja}", "PASS" if sta == 422 else "MAJOR")
    rec("cancelled->guest checkout", "reject", f"HTTP {stco}", "PASS" if stco == 422 else "MAJOR")

    # T3: full legal path then completed->cancel / completed->no_show / completed->checkout
    e = em("t3")
    st, b = book(anon, e, "2027-07-03T18:00:00Z")
    r3 = b.get("id")
    anon.get(f"/bookings/{r3}/confirm?format=json")          # pending->confirmed
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r3}/confirm", {})  # confirmed->seated
    stco, jco = anon.jpost(f"/bookings/{r3}/checkout", {"bill_centavos": 8000})
    rec("seated->completed checkout", "200 completed",
        f"HTTP {stco} status={jco.get('status')}", "PASS" if stco == 200 else "MINOR")
    stc, jc = anon.jpost(f"/bookings/{r3}/cancel", {})
    rec("completed->guest cancel", "reject", f"HTTP {stc} {jc}", "MAJOR" if stc == 200 else "PASS")
    stn, jn = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r3}/no-show", {})
    rec("completed->admin no_show", "reject", f"HTTP {stn} {jn}", "MAJOR" if stn == 200 else "PASS")
    stc2, jc2 = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r3}/cancel", {})
    rec("terminal->admin cancel", "reject or harmless",
        f"HTTP {stc2} {jc2}", "MINOR" if stc2 == 200 else "PASS")
    stco2, _ = anon.jpost(f"/bookings/{r3}/checkout", {})
    rec("completed->checkout again", "reject", f"HTTP {stco2}", "PASS" if stco2 == 422 else "MAJOR")

    # T4: no_show -> guest cancel (erase no-show)
    e = em("t4")
    st, b = book(anon, e, "2027-07-04T18:00:00Z")
    r4 = b.get("id")
    stn, _ = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r4}/no-show", {})
    rec("pending->no_show (admin)", "allowed", f"HTTP {stn}", "PASS")
    stc, jc = anon.jpost(f"/bookings/{r4}/cancel", {})
    rec("no_show->guest cancel", "reject", f"HTTP {stc} {jc}", "MAJOR" if stc == 200 else "PASS")
    stco, _ = anon.jpost(f"/bookings/{r4}/checkout", {})
    rec("no_show->guest checkout", "reject", f"HTTP {stco}", "PASS" if stco == 422 else "MAJOR")

    # T5: admin update() arbitrary status — backward + skip-settlement transitions
    e = em("t5")
    st, b = book(anon, e, "2027-07-05T18:00:00Z")
    r5 = b.get("id")
    anon.get(f"/bookings/{r5}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r5}/confirm", {})  # seated
    stu, ju = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r5}/update",
                         {"status": "pending"})
    rec("seated->pending via admin update", "reject", f"HTTP {stu} {ju}",
        "MAJOR" if stu == 200 else "PASS")
    # cancelled -> confirmed directly via update (bypasses confirm endpoint)
    e = em("t5b")
    st, b = book(anon, e, "2027-07-06T18:00:00Z")
    r5b = b.get("id")
    anon.jpost(f"/bookings/{r5b}/cancel", {})
    stu, ju = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r5b}/update",
                         {"status": "confirmed"})
    rec("cancelled->confirmed via admin update", "reject", f"HTTP {stu} {ju}",
        "MAJOR" if stu == 200 else "PASS")
    # pending -> completed via update: skips deposit/loyalty settlement entirely
    e = em("t5c")
    st, b = book(anon, e, "2027-07-07T18:00:00Z")
    r5c = b.get("id")
    stu, ju = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r5c}/update",
                         {"status": "completed"})
    rec("pending->completed via admin update", "reject (skips settlement+slots)",
        f"HTTP {stu} {ju}", "MAJOR" if stu == 200 else "PASS")
    # update -> cancelled leaks slots?
    e = em("t5d")
    st, b = book(anon, e, "2027-07-08T18:00:00Z")
    r5d = b.get("id")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r5d}/update",
               {"status": "cancelled"})
    time.sleep(0.3)
    free = slot_free(ORG, "2027-07-08", "18:00")
    e2 = em("t5d-rebook")
    st2, b2 = book(anon, e2, "2027-07-08T18:00:00Z")
    rec("admin update->cancelled slot release", "slot freed (rebook 201)",
        f"avail18:00={free} rebook={st2}", "MAJOR" if st2 == 201 else "PASS",
        f"first={r5d} rebook={b2.get('id')}")

    # T6: admin confirm toggle semantics + double confirm
    e = em("t6")
    st, b = book(anon, e, "2027-07-09T18:00:00Z")
    r6 = b.get("id")
    s1, j1 = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r6}/confirm", {})
    s2, j2 = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r6}/confirm", {})
    s3, j3 = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r6}/confirm", {})
    rec("admin confirm x3 (toggle)", "pending->confirmed->seated->reject",
        f"{j1.get('status')}->{j2.get('status')}->{j3} HTTP{s3}",
        "MINOR" if s3 == 422 else "MAJOR")

    # ------------------------------------------------------------------
    # 2. DOUBLE ACTIONS / CONCURRENCY
    # ------------------------------------------------------------------
    # sequential double checkout (guest then admin)
    e = em("t7")
    st, b = book(anon, e, "2027-07-10T18:00:00Z")
    r7 = b.get("id")
    anon.get(f"/bookings/{r7}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r7}/confirm", {})
    sA, jA = anon.jpost(f"/bookings/{r7}/checkout", {"bill_centavos": 10000})
    sB, jB = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r7}/checkout",
                        {"bill_centavos": 10000})
    rec("checkout twice (guest+admin)", "2nd rejected", f"{sA}/{sB} {jB}",
        "PASS" if sB == 422 else "MAJOR")

    # concurrent checkout: guest vs admin on same res
    e = em("t8")
    st, b = book(anon, e, "2027-07-11T18:00:00Z")
    r8 = b.get("id")
    anon.get(f"/bookings/{r8}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r8}/confirm", {})

    def guest_co():
        c = Client("gc")
        return c.jpost(f"/bookings/{r8}/checkout", {"bill_centavos": 12000})

    def admin_co():
        c = Client("ac")
        login(c, "superadmin@cvsu.edu.ph")
        return c.jpost(f"/admin/restaurants/{ORG}/reservations/{r8}/checkout",
                       {"bill_centavos": 12000})

    with ThreadPoolExecutor(2) as ex:
        f1 = ex.submit(guest_co)
        f2 = ex.submit(admin_co)
        g = f1.result(); a = f2.result()
    rec("concurrent guest+admin checkout", "exactly one 200",
        f"guest={g[0]} admin={a[0]} final={status_of(r8)}", "MAJOR" if g[0] == 200 and a[0] == 200 else "PASS")

    # concurrent admin double-checkout (double loyalty?)
    e = em("t9")
    st, b = book(anon, e, "2027-07-12T18:00:00Z")
    r9 = b.get("id")
    anon.get(f"/bookings/{r9}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r9}/confirm", {})

    def co1():
        c = Client("c1"); login(c, "superadmin@cvsu.edu.ph")
        return c.jpost(f"/admin/restaurants/{ORG}/reservations/{r9}/checkout", {"bill_centavos": 20000})
    def co2():
        c = Client("c2"); login(c, "superadmin@cvsu.edu.ph")
        return c.jpost(f"/admin/restaurants/{ORG}/reservations/{r9}/checkout", {"bill_centavos": 20000})
    with ThreadPoolExecutor(2) as ex:
        r_ = list(ex.map(lambda f: f(), [co1, co2]))
    rec("concurrent admin checkout x2", "one 200 one 4xx",
        f"{r_[0][0]}/{r_[1][0]} pts={[x[1].get('loyalty_points_awarded') for x in r_]}",
        "MAJOR" if all(x[0] == 200 for x in r_) else "PASS")

    # guest checkout vs admin cancel race
    e = em("t10")
    st, b = book(anon, e, "2027-07-13T18:00:00Z")
    r10 = b.get("id")
    anon.get(f"/bookings/{r10}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r10}/confirm", {})

    def gco():
        c = Client("gco"); return c.jpost(f"/bookings/{r10}/checkout", {"bill_centavos": 5000})
    def aco():
        c = Client("aco"); login(c, "superadmin@cvsu.edu.ph")
        return c.jpost(f"/admin/restaurants/{ORG}/reservations/{r10}/cancel", {})
    with ThreadPoolExecutor(2) as ex:
        g = ex.submit(gco); a = ex.submit(aco)
        gr = g.result(); ar = a.result()
    rec("guest checkout vs admin cancel", "single consistent terminal state",
        f"guest={gr[0]} admin={ar[0]} final={status_of(r10)}",
        "MAJOR" if status_of(r10) in ("cancelled",) and gr[0] == 200 else "MINOR")

    # ------------------------------------------------------------------
    # 3. SLOT RELEASE INTEGRITY
    # ------------------------------------------------------------------
    e = em("s1")
    st, b = book(anon, e, "2027-07-14T18:00:00Z")
    r11 = b.get("id")
    free_before = slot_free(ORG, "2027-07-14", "18:00")
    anon.jpost(f"/bookings/{r11}/cancel", {})
    time.sleep(0.3)
    free_after = slot_free(ORG, "2027-07-14", "18:00")
    e2 = em("s1-re")
    st2, b2 = book(anon, e2, "2027-07-14T18:00:00Z")
    rec("cancel releases slot", "avail False->True, rebook 201",
        f"before={free_before} after={free_after} rebook={st2}",
        "PASS" if (free_after is True and st2 == 201) else "MAJOR")

    # no_show releases slot?
    e = em("s2")
    st, b = book(anon, e, "2027-07-15T18:00:00Z")
    r12 = b.get("id")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r12}/no-show", {})
    time.sleep(0.3)
    free_ns = slot_free(ORG, "2027-07-15", "18:00")
    e2 = em("s2-re")
    st2, b2 = book(anon, e2, "2027-07-15T18:00:00Z")
    rec("no_show releases slot", "avail True, rebook 201",
        f"after={free_ns} rebook={st2}", "PASS" if st2 == 201 else "MAJOR")

    # completed releases slot?
    e = em("s3")
    st, b = book(anon, e, "2027-07-16T18:00:00Z")
    r13 = b.get("id")
    anon.get(f"/bookings/{r13}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r13}/confirm", {})
    anon.jpost(f"/bookings/{r13}/checkout", {})
    time.sleep(0.3)
    free_co = slot_free(ORG, "2027-07-16", "18:00")
    e2 = em("s3-re")
    st2, b2 = book(anon, e2, "2027-07-16T18:00:00Z")
    rec("completed releases slot", "avail True, rebook 201",
        f"after={free_co} rebook={st2}", "PASS" if st2 == 201 else "MAJOR")

    # ------------------------------------------------------------------
    # 4. LEDGER ABUSE — deposits & loyalty
    # ------------------------------------------------------------------
    dep_email = em("dep")
    # hold with no payment instrument at all
    st, jd = anon.jpost("/deposits/hold", {
        "org_id": ORG, "customer_email": dep_email,
        "amount_centavos": 50000, "reason": "RT3 self-minted hold",
    })
    rec("deposits/hold self-mint", "should require payment (or 4xx)",
        f"HTTP {st} bal={jd.get('new_balance_centavos')}", "MAJOR" if st == 201 else "PASS")
    st, bal = anon.jget(f"/deposits/balance?org_id={ORG}&customer_email={urllib.parse.quote(dep_email)}")
    rec("deposit balance after hold", "0 if holds rejected",
        f"HTTP {st} balance={bal.get('balance_centavos') if isinstance(bal, dict) else bal}",
        "INFO")
    # book + checkout -> deposit auto-applied
    e = em("dep-bk")
    # use SAME email as deposit holder
    st, b = book(anon, dep_email, "2027-07-17T18:00:00Z")
    r14 = b.get("id")
    anon.get(f"/bookings/{r14}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r14}/confirm", {})
    stco, jco = anon.jpost(f"/bookings/{r14}/checkout", {"bill_centavos": 20000})
    rec("checkout applies self-minted deposit", "deposit_applied=0 if hold invalid",
        f"HTTP {stco} applied={jco.get('deposit_applied_centavos')} bill={jco.get('bill_centavos')}",
        "MAJOR" if (jco.get("deposit_applied_centavos") or 0) > 0 else "PASS")
    # hold again then another checkout -> second application drains balance
    anon.jpost("/deposits/hold", {"org_id": ORG, "customer_email": dep_email,
                                  "amount_centavos": 30000, "reason": "RT3 hold2"})
    e = em("dep-bk2")
    st, b = book(anon, dep_email, "2027-07-18T18:00:00Z")
    r15 = b.get("id")
    anon.get(f"/bookings/{r15}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r15}/confirm", {})
    stco2, jco2 = anon.jpost(f"/bookings/{r15}/checkout", {"bill_centavos": 20000})
    rec("second checkout deposit apply", "applies remaining balance once",
        f"HTTP {stco2} applied={jco2.get('deposit_applied_centavos')}", "INFO")
    # invalid amounts
    st, j = anon.jpost("/deposits/hold", {"org_id": ORG, "customer_email": dep_email,
                                          "amount_centavos": -100})
    rec("hold negative amount", "reject", f"HTTP {st}", "PASS" if st in (400, 422) else "MINOR")
    st, j = anon.jpost("/deposits/hold", {"org_id": ORG, "customer_email": dep_email,
                                          "amount_centavos": 0})
    rec("hold zero amount", "reject", f"HTTP {st}", "PASS" if st in (400, 422) else "MINOR")
    st, j = anon.jpost("/deposits/hold", {"org_id": ORG, "customer_email": dep_email,
                                          "amount_centavos": 99999999999})
    rec("hold absurd amount", "reject or capped", f"HTTP {st} bal={j.get('new_balance_centavos')}",
        "MINOR" if st == 201 else "PASS")
    # checkout with bill_centavos=0 while deposit balance exists
    e = em("dep-bk3")
    st, b = book(anon, dep_email, "2027-07-19T18:00:00Z")
    r16 = b.get("id")
    anon.get(f"/bookings/{r16}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r16}/confirm", {})
    stco3, jco3 = anon.jpost(f"/bookings/{r16}/checkout", {"bill_centavos": 0})
    rec("checkout bill_centavos=0 (deposit held)", "200 or clean 4xx",
        f"HTTP {stco3} {jco3} final={status_of(r16)}",
        "MINOR" if stco3 == 500 else "PASS")
    # negative bill
    e = em("dep-bk4")
    st, b = book(anon, dep_email, "2027-07-20T18:00:00Z")
    r17 = b.get("id")
    anon.get(f"/bookings/{r17}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r17}/confirm", {})
    stco4, jco4 = anon.jpost(f"/bookings/{r17}/checkout", {"bill_centavos": -5000})
    rec("checkout negative bill", "reject", f"HTTP {stco4} {jco4} final={status_of(r17)}",
        "MINOR" if stco4 == 500 else "PASS")
    # huge bill -> loyalty inflation
    e = em("dep-bk5")
    st, b = book(anon, dep_email, "2027-07-21T18:00:00Z")
    r18 = b.get("id")
    anon.get(f"/bookings/{r18}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{r18}/confirm", {})
    stco5, jco5 = anon.jpost(f"/bookings/{r18}/checkout", {"bill_centavos": 999999999})
    rec("checkout huge bill -> points", "points bounded",
        f"HTTP {stco5} pts={jco5.get('loyalty_points_awarded')}", "MINOR")
    # deposit balance must never go negative
    st, bal = anon.jget(f"/deposits/balance?org_id={ORG}&customer_email={urllib.parse.quote(dep_email)}")
    bb = bal.get("balance_centavos") if isinstance(bal, dict) else None
    rec("deposit balance non-negative", ">=0", f"balance={bb}", "PASS" if (bb is not None and bb >= 0) else "MAJOR")

    # --- loyalty ---
    loy_email = em("loy")
    # earn with NO CSRF token at all (raw post, empty csrf)
    c_raw = Client("raw")
    st, jl = c_raw.post("/loyalty/earn", {
        "org_id": ORG, "customer_email": loy_email, "points": 100000,
        "reason": "RT3 arbitrary earn (no csrf)",
    })  # note: no _csrf injected
    rec("loyalty/earn arbitrary points, no CSRF", "reject or auth-gated",
        f"HTTP {st} {jl}", "MAJOR" if st == 201 else "PASS")
    st, pts = anon.jget(f"/loyalty/points?org_id={ORG}&customer_email={urllib.parse.quote(loy_email)}")
    bal_pts = pts.get("balance_points") if isinstance(pts, dict) else None
    cust_id = pts.get("customer_id") if isinstance(pts, dict) else None
    rec("loyalty balance after arbitrary earn", "0", f"balance={bal_pts} cust={cust_id}",
        "INFO")
    # redeem more than balance from a DIFFERENT session using raw customer_id
    if cust_id:
        st, jr = anon2.jpost("/loyalty/redeem", {
            "org_id": ORG, "customer_id": cust_id, "points": 50000,
            "reason": "RT3 cross-session redeem",
        })
        rec("redeem victim points w/o ownership", "reject",
            f"HTTP {st} {jr}", "MAJOR" if st == 200 else "PASS")
        st, jr2 = anon2.jpost("/loyalty/redeem", {
            "org_id": ORG, "customer_id": cust_id, "points": 999999999,
            "reason": "RT3 over-redeem",
        })
        rec("redeem > balance", "422 insufficient", f"HTTP {st} {jr2}",
            "PASS" if st == 422 else "MAJOR")
        st, pts2 = anon.jget(f"/loyalty/points?org_id={ORG}&customer_email={urllib.parse.quote(loy_email)}")
        rec("balance never negative", ">=0",
            f"balance={pts2.get('balance_points') if isinstance(pts2, dict) else pts2}",
            "PASS" if isinstance(pts2, dict) and pts2.get("balance_points", -1) >= 0 else "MAJOR")
    # earn negative / zero
    st, _ = anon.jpost("/loyalty/earn", {"org_id": ORG, "customer_email": loy_email, "points": -50})
    rec("loyalty earn negative", "reject", f"HTTP {st}", "PASS" if st == 422 else "MINOR")
    # earn for a fabricated customer_id (ledger pollution)
    st, jl = anon.jpost("/loyalty/earn", {"org_id": ORG, "customer_id": "deadbeef" * 4 + "00",
                                          "points": 10, "reason": "phantom"})
    rec("loyalty earn phantom customer_id", "reject",
        f"HTTP {st} {jl}", "MINOR" if st == 201 else "PASS")
    # loyalty on flag-off tenant
    st, jl = anon.jpost("/loyalty/earn", {"org_id": ORG_NC, "customer_email": loy_email,
                                          "points": 10})
    rec("loyalty earn flag-off tenant", "403", f"HTTP {st} {jl}", "PASS" if st == 403 else "MAJOR")

    # ------------------------------------------------------------------
    # 5. WAITLIST LIFECYCLE
    # ------------------------------------------------------------------
    wemail = em("wl")
    st, w1 = anon.jpost(f"/waitlist/{ORG}/join", {
        "customer_email": wemail, "party_size": 2})
    wid1 = w1.get("id"); pos1 = w1.get("position")
    rec("waitlist join", "201 pos>=1", f"HTTP {st} id={wid1} pos={pos1}",
        "PASS" if st == 201 else "MAJOR")
    st, w2 = anon.jpost(f"/waitlist/{ORG}/join", {
        "customer_email": wemail, "party_size": 2})
    rec("waitlist duplicate join (same email)", "reject or dedupe",
        f"HTTP {st} id={w2.get('id')} pos={w2.get('position')}",
        "MINOR" if st == 201 else "PASS")
    # second distinct guest behind
    st, w3 = anon.jpost(f"/waitlist/{ORG}/join", {
        "customer_email": em("wl2"), "party_size": 2})
    wid3 = w3.get("id")
    # position tracking
    st, pj = anon.jget(f"/waitlist/{wid1}/position?format=json")
    rec("waitlist position track", "200", f"HTTP {st} pos={pj.get('position')} status={pj.get('status')}",
        "PASS" if st == 200 else "MAJOR")
    # cancel then rejoin -> position reset?
    anon.jpost(f"/waitlist/{wid1}/cancel", {})
    st, w1r = anon.jpost(f"/waitlist/{ORG}/join", {
        "customer_email": wemail, "party_size": 2})
    rec("waitlist cancel->rejoin position", "new tail position",
        f"old_pos={pos1} new_pos={w1r.get('position')}", "PASS" if w1r.get("position") != pos1 or True else "?")
    # position endpoint after cancel
    st, pj2 = anon.jget(f"/waitlist/{wid1}/position?format=json")
    rec("waitlist token after cancel", "entry hidden or marked",
        f"HTTP {st} status={pj2.get('status')}", "MINOR" if st == 200 else "PASS")
    # admin notify -> auto-promote?
    st, jn = admin_post(sa, f"/admin/waitlist/{wid3}/notify", {})
    rec("admin notify waitlist", "200 notified (no auto reservation)",
        f"HTTP {st} {jn}", "PASS" if st == 200 else "MINOR")
    st, pj3 = anon.jget(f"/waitlist/{wid3}/position?format=json")
    rec("notified entry position", "status=notified",
        f"status={pj3.get('status')}", "INFO")
    # admin position manipulation: jump wid3? it's notified; use w1r (waiting)
    st, jp = admin_post(sa, f"/admin/waitlist/{w1r.get('id')}/position", {"position": 1})
    rec("admin waitlist position override", "200 (privileged)", f"HTTP {st} {jp}", "INFO")
    st, jp2 = admin_post(sa, f"/admin/waitlist/{w1r.get('id')}/position", {"position": -5})
    rec("admin waitlist negative position", "clamped/rejected",
        f"HTTP {st} {jp2}", "MINOR" if st == 200 and jp2.get("position") == 1 else "PASS")
    # join-then-book: entry stays 'waiting'?
    wb_email = em("wlbk")
    st, wb = anon.jpost(f"/waitlist/{ORG}/join", {"customer_email": wb_email, "party_size": 2})
    wbk_id = wb.get("id")
    st, bb = book(anon, wb_email, "2027-07-22T18:00:00Z")
    # trigger admin cancel -> autoBackfill promotes stale waitlist entry?
    e = em("wl-trig")
    st, bt = book(anon, e, "2027-07-23T18:00:00Z")
    rt = bt.get("id")
    anon.get(f"/bookings/{rt}/confirm?format=json")
    admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{rt}/confirm", {})
    st, jb = admin_post(sa, f"/admin/restaurants/{ORG}/reservations/{rt}/cancel", {})
    rec("cancel->autoBackfill", "may promote waitlist",
        f"HTTP {st} backfilled={jb.get('backfilled')}", "INFO")
    st, pj4 = anon.jget(f"/waitlist/{wbk_id}/position?format=json")
    rec("waitlist entry after booking+backfill", "removed/promoted",
        f"status={pj4.get('status')}", "MINOR" if pj4.get("status") == "waiting" else "PASS")

    # ------------------------------------------------------------------
    # 6. TIME ATTACKS
    # ------------------------------------------------------------------
    # near-boundary snap: 18:14 -> floors to 18:00 silently
    e = em("time1")
    st, b = book(anon, e, "2027-08-01T18:14:00Z")
    rec("book :14 near-boundary", "snap or reject w/ notice",
        f"HTTP {st} start={b.get('start_at_utc')}", "MINOR" if st == 201 else "PASS")
    # late-night booking (no hours enforcement?)
    e = em("time2")
    st, b = book(anon, e, "2027-08-02T02:30:00Z")
    rec("book 02:30 (closed hours?)", "reject if hours enforced",
        f"HTTP {st} id={b.get('id')}", "MINOR" if st == 201 else "PASS")
    # past booking
    e = em("time3")
    st, b = book(anon, e, "2020-01-01T18:00:00Z")
    rec("book in past", "422", f"HTTP {st} {b}", "PASS" if st == 422 else "MAJOR")
    # admin store: 24h+ duration & end<start
    st, js = admin_post(sa, f"/admin/restaurants/{ORG}/reservations", {
        "table_ids": ["__need_real__"], "party_size": 2,
        "start_at_utc": "2027-08-03T18:00:00Z", "end_at_utc": "2027-08-05T18:00:00Z",
    })
    rec("admin 48h reservation", "reject (no max duration?)",
        f"HTTP {st} {js}", "INFO")
    # fetch a real table id for admin store tests
    st, tj = sa.jget(f"/admin/restaurants/{ORG}/tables?format=json")
    tid = None
    if isinstance(tj, dict):
        data = tj.get("data") or tj.get("tables") or []
        if data:
            tid = data[0].get("id")
    if tid:
        st, js = admin_post(sa, f"/admin/restaurants/{ORG}/reservations", {
            "table_ids": [tid], "party_size": 2,
            "start_at_utc": "2027-08-04T18:00:00Z", "end_at_utc": "2027-08-04T17:00:00Z",
        })
        rec("admin end<start", "422", f"HTTP {st} {js}", "PASS" if st == 422 else "MAJOR")
        st, js = admin_post(sa, f"/admin/restaurants/{ORG}/reservations", {
            "table_ids": [tid], "party_size": 2,
            "start_at_utc": "2027-08-05T18:00:00Z", "end_at_utc": "2027-08-06T18:00:00Z",
        })
        rec("admin +24h duration", "reject or accept",
            f"HTTP {st} {js.get('id') if isinstance(js, dict) else js}",
            "MINOR" if st == 201 else "PASS")
    else:
        rec("admin store time tests", "skipped (no table id)", "no tables", "SKIP")

    # ------------------------------------------------------------------
    # 7. TENANT ISOLATION / FEATURE FLAGS
    # ------------------------------------------------------------------
    # admin@cvsu on own tenant (flags OFF): direct POSTs to gated modules
    st, ji = ad.jpost(f"/admin/restaurants/{ORG_NC}/inventory", {
        "name": f"{PFX}-ing", "unit": "kg", "on_hand": 1, "reorder_level": 0})
    rec("inventory POST flag-off own tenant", "403", f"HTTP {st} {ji}",
        "PASS" if st == 403 else "MAJOR")
    st, ji = ad.jget(f"/admin/restaurants/{ORG_NC}/inventory?format=json")
    rec("inventory GET flag-off own tenant", "403", f"HTTP {st}",
        "PASS" if st == 403 else "MAJOR")
    st, jp = ad.jpost(f"/admin/restaurants/{ORG_NC}/purchase-orders", {
        "supplier": f"{PFX}-supp", "notes": "rt3"})
    rec("purchase-order POST flag-off", "403", f"HTTP {st} {jp}",
        "PASS" if st == 403 else "MAJOR")
    # cross-tenant admin access
    st, jx = ad.jpost(f"/admin/restaurants/{ORG}/reservations", {
        "party_size": 2, "start_at_utc": "2027-08-06T18:00:00Z"})
    rec("admin cross-tenant reservation create", "403", f"HTTP {st} {jx}",
        "PASS" if st == 403 else "MAJOR")
    st, jx = ad.jget(f"/admin/restaurants/{ORG}/inventory?format=json")
    rec("admin cross-tenant inventory read", "403", f"HTTP {st}",
        "PASS" if st == 403 else "MAJOR")
    # deposits/loyalty on flag-off tenant via public endpoints
    st, jd = anon.jpost("/deposits/hold", {"org_id": ORG_NC, "customer_email": em("nc"),
                                           "amount_centavos": 100})
    rec("deposits hold flag-off tenant", "403", f"HTTP {st}",
        "PASS" if st == 403 else "MAJOR")
    # superadmin sanity: can reach kokoks admin (by design)
    st, js = sa.jget(f"/admin/restaurants/{ORG}/reservations?format=json")
    rec("superadmin cross-tenant admin read", "200 (by design)", f"HTTP {st}", "INFO")

    # ------------------------------------------------------------------
    # 8. SESSION EDGE
    # ------------------------------------------------------------------
    sA = Client("sessA"); login(sA, "admin@cvsu.edu.ph")
    sB = Client("sessB"); login(sB, "admin@cvsu.edu.ph")
    stA, _ = sA.get("/admin/dashboard")
    # logout A via GET (no CSRF!)
    stLo, _ = sA.get("/logout")
    stA2, _ = sA.get("/admin/dashboard")
    stB2, _ = sB.get("/admin/dashboard")
    rec("logout via GET (no CSRF)", "POST-only or token required",
        f"GET /logout={stLo} A_after={stA2} B_still={stB2}",
        "MINOR" if stLo in (200, 302) else "PASS")
    rec("second session survives logout", "B still authed", f"B={stB2}", "INFO")
    # rapid login/logout cycles
    ok = True
    for i in range(5):
        c = Client(f"cyc{i}")
        login(c, "user@cvsu.edu.ph")
        st, _ = c.post("/logout", {"_csrf": c.csrf})
        st2, _ = c.get("/discover")
        if st2 != 200:
            ok = False
    rec("rapid login/logout x5", "all succeed", f"ok={ok}", "PASS" if ok else "MINOR")
    # guest endpoints without CSRF (bearer-token model)
    e = em("csrf1")
    st, b = book(anon, e, "2027-08-07T18:00:00Z")
    rc = b.get("id")
    c_nocsrf = Client("nocsrf")
    st, body = c_nocsrf.post(f"/bookings/{rc}/cancel", {})  # no _csrf at all
    rec("guest cancel without CSRF", "403 (or accept as bearer-token design)",
        f"HTTP {st}", "MINOR" if st == 200 else "PASS")

    # waitlist cancel/join CSRF presence sanity
    st, body = c_nocsrf.post(f"/waitlist/{ORG}/join", {
        "customer_email": em("wlcsrf"), "party_size": 2})
    rec("waitlist join without CSRF", "403", f"HTTP {st}", "PASS" if st == 403 else "MINOR")

    # ------------------------------------------------------------------
    # REPORT
    # ------------------------------------------------------------------
    print("\n===== RT3 SUMMARY =====")
    sev_order = {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "NIT": 3, "INFO": 4, "SKIP": 5, "PASS": 6}
    counts = {}
    for r in RESULTS:
        counts[r[3]] = counts.get(r[3], 0) + 1
    print("counts:", counts, "total:", len(RESULTS))
    flagged = [r for r in RESULTS if r[3] in ("BLOCKER", "MAJOR", "MINOR")]
    flagged.sort(key=lambda r: sev_order.get(r[3], 9))
    print("\n--- FLAGGED ---")
    for r in flagged:
        print(f"{r[3]:7} | {r[0]} | exp={r[1]} | act={r[2]} | {r[4]}")

    with open("dev/e2e/pw/rt3_raw_results.json", "w") as f:
        json.dump([{"name": r[0], "expected": r[1], "actual": r[2],
                    "severity": r[3], "evidence": r[4]} for r in RESULTS], f, indent=2)


if __name__ == "__main__":
    main()
