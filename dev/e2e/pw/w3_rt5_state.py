#!/usr/bin/env python3
"""RT5 — wave-3 red-team: reservation state machine, concurrency, ledger & waitlist abuse.

Re-verifies wave-2 RT3 fixes and probes for NEW holes. Raw HTTP (urllib) + ThreadPoolExecutor
races + a few Playwright screenshots. Prefix: w3-rt5-<ts>.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar
from concurrent.futures import ThreadPoolExecutor

BASE = "http://localhost:8080"
TS = str(int(time.time()))
PFX = f"w3-rt5-{TS}"
ORG = "tenant-kokoks-003"           # all flags ON, 6 tables tbl-kok-01..06
ORG_OFF = "tenant-cvsu-main-001"    # admin tenant, ALL flags OFF, no tables
ORG_OFF2 = "tenant-katipunan-002"   # deposits=0, inventory=0, floor_plan=1, loyalty=1
SHOT_DIR = "dev/e2e/pw/shots/w3_rt5"
RAW = "dev/e2e/pw/w3_rt5_raw_results.json"

RESULTS = []
CREATED_RES = []      # reservation ids to cancel at cleanup
CREATED_WL = []       # waitlist entry ids
CREATED_REV = []      # review ids (org, id)
CREATED_ITEM = []     # (org, item_id)
_seq = [0]


def rec(name, expected, actual, severity, evidence=""):
    RESULTS.append({"name": name, "expected": expected, "actual": actual,
                    "severity": severity, "evidence": evidence})
    print(f"[{severity:7}] {name}: expected={expected} actual={actual} {evidence}")


def em(tag):
    _seq[0] += 1
    return f"{PFX}-{tag}{_seq[0]}@example.com"


class Client:
    def __init__(self, label=""):
        self.label = label
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.csrf = ""

    def _req(self, method, path, data=None, raw_json=False, ctype=None):
        url = BASE + path
        body = None
        headers = {"Accept": "application/json", "User-Agent": "eims-rt5/1.0"}
        if data is not None:
            if raw_json:
                body = json.dumps(data).encode()
                headers["Content-Type"] = "application/json"
            elif ctype == "raw":
                body = data if isinstance(data, bytes) else str(data).encode()
                headers["Content-Type"] = "application/x-www-form-urlencoded"
            else:
                body = urllib.parse.urlencode(data, doseq=True).encode()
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
        m = re.search(r'name="_csrf" value="([^"]+)"', body) or \
            re.search(r'name="csrf-token" content="([^"]+)"', body) or \
            re.search(r'csrf-token" content="([0-9a-f]+)"', body)
        if m:
            self.csrf = m.group(1)
        return self.csrf

    def post_form(self, path, data=None, csrf=True):
        d = dict(data or {})
        if csrf and self.csrf:
            d.setdefault("_csrf", self.csrf)
        return self.post(path, d)

    def jpost(self, path, data=None, csrf=True):
        st, body = self.post_form(path, data, csrf=csrf)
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
    st, _ = client.post("/login", {
        "email": email, "password": "Password123!", "_csrf": client.csrf})
    client.harvest_csrf("/admin/dashboard")
    return st


def book(anon, email, start_utc, party=2, org=ORG, extra=None, table_ids=None):
    data = {"org_id": org, "customer_email": email, "party_size": party,
            "start_at_utc": start_utc, "customer_name": "RT5 Guest"}
    if extra:
        data.update(extra)
    if table_ids is not None:
        data["table_ids"] = json.dumps(table_ids) if not isinstance(table_ids, str) else table_ids
    return anon.jpost("/bookings", data)


def res_status(res_id):
    c = Client("probe")
    c.harvest_csrf("/login")
    st, js = c.jget(f"/bookings/{res_id}")
    return js.get("status") if isinstance(js, dict) else f"HTTP{st}"


def admin_res(sa, org, res_id, action, data=None):
    return sa.jpost(f"/admin/restaurants/{org}/reservations/{res_id}/{action}", data or {})


def mysql(sql):
    try:
        out = subprocess.run(
            ["docker", "exec", "eims_db", "sh", "-c",
             f'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE" -N -e "{sql}"'],
            capture_output=True, text=True, timeout=20)
        return out.stdout.strip()
    except Exception as e:
        return f"ERR {e}"


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def main():
    os.makedirs(SHOT_DIR, exist_ok=True)

    # ---------- sessions ----------
    anon = Client("anon"); anon.harvest_csrf("/login")
    anon2 = Client("anon2"); anon2.harvest_csrf("/login")
    sa = Client("superadmin"); st = login(sa, "superadmin@cvsu.edu.ph")
    print("superadmin login ->", st, "csrf?", bool(sa.csrf))
    ad = Client("admin"); st = login(ad, "admin@cvsu.edu.ph")
    print("admin(cvsu-main) login ->", st, "csrf?", bool(ad.csrf))
    kad = Client("katipunan-admin"); st = login(kad, "admin@katipunangrill.ph")
    print("admin(katipunan) login ->", st, "csrf?", bool(kad.csrf))

    # ==================================================================
    # A. RE-VERIFY wave-2 RT3 fixes
    # ==================================================================
    print("\n=== A. RT3 fix re-verification ===")

    # A1: completed -> guest cancel must 409
    e = em("a1"); st, b = book(anon, e, "2027-08-10T18:00:00Z")
    r = b.get("id"); CREATED_RES.append(r)
    anon.get(f"/bookings/{r}/confirm?format=json")
    admin_res(sa, ORG, r, "confirm"); admin_res(sa, ORG, r, "confirm")  # -> seated
    anon.jpost(f"/bookings/{r}/checkout", {})
    stc, jc = anon.jpost(f"/bookings/{r}/cancel", {})
    rec("A1 completed->guest cancel", "409 reject",
        f"HTTP {stc} {str(jc)[:120]}", "PASS" if stc == 409 else "FAIL",
        f"res={r}")

    # A2: admin update on terminal + backward transitions
    e = em("a2"); st, b = book(anon, e, "2027-08-11T18:00:00Z")
    r2 = b.get("id"); CREATED_RES.append(r2)
    stu, ju = admin_res(sa, ORG, r2, "update", {"status": "cancelled"})
    stu2, ju2 = admin_res(sa, ORG, r2, "update", {"status": "confirmed"})
    rec("A2a update cancelled->confirmed (resurrect)", "422 reject",
        f"HTTP {stu2} {str(ju2)[:120]}", "PASS" if stu2 == 422 else "FAIL",
        f"res={r2}")
    # slots released by update->cancelled?
    slots = mysql(f"SELECT COUNT(*) FROM reservation_slots rs JOIN reservation_tables rt ON rs.table_id=rt.table_id WHERE rt.reservation_id='{r2}'")
    rec("A2b update->cancelled releases slots", "0 slot rows",
        f"{slots} rows", "PASS" if slots == "0" else "FAIL", f"res={r2}")

    # A3: backward transitions on live reservation
    e = em("a3"); st, b = book(anon, e, "2027-08-12T18:00:00Z")
    r3 = b.get("id"); CREATED_RES.append(r3)
    anon.get(f"/bookings/{r3}/confirm?format=json")          # confirmed
    admin_res(sa, ORG, r3, "confirm")                        # seated
    stu_b, ju_b = admin_res(sa, ORG, r3, "update", {"status": "confirmed"})
    st_now = res_status(r3)
    rec("A3a update seated->confirmed (backward)", "reject or documented",
        f"HTTP {stu_b} final={st_now}", "INFO" if stu_b == 200 else "PASS",
        f"res={r3}")
    stu_c, ju_c = admin_res(sa, ORG, r3, "update", {"status": "pending"})
    st_now = res_status(r3)
    rec("A3b update ->pending (backward to pre-confirm)", "reject or documented",
        f"HTTP {stu_c} final={st_now}", "INFO" if stu_c == 200 else "PASS",
        f"res={r3}")

    # A4: pending->seated direct via update (skip confirm)
    e = em("a4"); st, b = book(anon, e, "2027-08-13T18:00:00Z")
    r4 = b.get("id"); CREATED_RES.append(r4)
    stu_d, _ = admin_res(sa, ORG, r4, "update", {"status": "seated"})
    rec("A4 update pending->seated direct", "reject or documented",
        f"HTTP {stu_d} final={res_status(r4)}", "INFO" if stu_d == 200 else "PASS",
        f"res={r4}")

    # A5: pending->completed via guest checkout still allowed?
    e = em("a5"); st, b = book(anon, e, "2027-08-14T18:00:00Z")
    r5 = b.get("id"); CREATED_RES.append(r5)
    stco, jco = anon.jpost(f"/bookings/{r5}/checkout", {})
    rec("A5 guest pending->checkout->completed", "reject (lifecycle pending->confirmed->seated->completed)",
        f"HTTP {stco} status={jco.get('status')}", "FAIL" if stco == 200 else "PASS",
        f"res={r5}")

    # A6: concurrent double checkout -> single settle
    e = em("a6"); st, b = book(anon, e, "2027-08-15T18:00:00Z")
    r6 = b.get("id"); CREATED_RES.append(r6)
    anon.get(f"/bookings/{r6}/confirm?format=json")
    admin_res(sa, ORG, r6, "confirm")
    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(lambda: anon.jpost(f"/bookings/{r6}/checkout", {}))
        f2 = ex.submit(lambda: admin_res(sa, ORG, r6, "checkout", {}))
        o1, o2 = f1.result(), f2.result()
    pts = mysql(f"SELECT COUNT(*) FROM loyalty_ledger WHERE org_id='{ORG}' AND reason LIKE '%{r6}%'")
    rec("A6 concurrent guest+admin checkout single-settle", "one 200, other 422; 1 ledger row",
        f"guest={o1[0]} admin={o2[0]} ledger_rows={pts}",
        "PASS" if sorted([o1[0], o2[0]]) == [200, 422] and pts == "1" else "FAIL",
        f"res={r6}")

    # A7: waitlist cleanup on successful booking (RT3 M11 fix)
    wl_email = em("a7")
    stw, jw = anon.jpost(f"/waitlist/{ORG}/join", {"customer_email": wl_email, "party_size": 2})
    wl_id = jw.get("id"); CREATED_WL.append(wl_id)
    stb, jb = book(anon, wl_email, "2027-08-16T18:00:00Z")
    rb = jb.get("id"); CREATED_RES.append(rb)
    wl_status = mysql(f"SELECT status FROM waitlist_entries WHERE id='{wl_id}'")
    rec("A7 booking removes open waitlist entry", "removed",
        f"waitlist status={wl_status}", "PASS" if wl_status == "removed" else "FAIL",
        f"wl={wl_id} res={rb}")

    # A8: cross-tenant customer_id on loyalty earn must be discarded
    # find a kokoks stress user id and a katipunan stress user id
    kid = mysql(f"SELECT id FROM users WHERE tenant_id='{ORG}' AND email LIKE 'stress.%' LIMIT 1")
    kid2 = mysql(f"SELECT id FROM users WHERE tenant_id='{ORG_OFF2}' AND email LIKE 'stress.%' LIMIT 1")
    e8 = em("a8")
    st_e, j_e = anon.jpost("/loyalty/earn", {"org_id": ORG, "customer_id": kid2, "points": 100,
                                           "customer_email": e8, "reason": "rt5-xtenant"})
    rec("A8 loyalty earn cross-tenant customer_id", "foreign id discarded (earn lands on own email user or 422)",
        f"HTTP {st_e} cid={j_e.get('customer_id')} earned_for={kid2}",
        "PASS" if j_e.get("customer_id") != kid2 else "FAIL", f"resp={str(j_e)[:160]}")

    # ==================================================================
    # B. NEW: state machine — cancel/checkout/update races
    # ==================================================================
    print("\n=== B. Race probes: cancel vs checkout, update vs checkout ===")

    def race_cancel_checkout(rounds=8):
        breaches = []
        details = []
        for i in range(rounds):
            e = em(f"r{i}")
            st, b = book(anon2, e, f"2027-09-{10 + (i % 15):02d}T{18 + (i % 4):02d}:00:00Z")
            r = b.get("id")
            if not r:
                details.append(f"r{i}: book failed {str(b)[:80]}")
                continue
            CREATED_RES.append(r)
            # checkout first (holds row lock longer), cancel ~40ms later
            res = {}
            def do_checkout():
                res["co"] = anon.jpost(f"/bookings/{r}/checkout", {})
            def do_cancel():
                time.sleep(0.04)
                res["cx"] = anon.jpost(f"/bookings/{r}/cancel", {})
            with ThreadPoolExecutor(max_workers=2) as ex:
                f1 = ex.submit(do_checkout); f2 = ex.submit(do_cancel)
                f1.result(); f2.result()
            co, cx = res.get("co"), res.get("cx")
            final = res_status(r)
            co_ok = co and co[0] == 200
            cx_ok = cx and cx[0] == 200
            details.append(f"r{i}: co={co[0] if co else '-'}({(co[1] or {}).get('status','?') if co else '-'}) "
                           f"cx={cx[0] if cx else '-'} final={final}")
            # breach: checkout reported completed but final cancelled (settled then erased)
            # or both succeeded
            if co_ok and final == "cancelled":
                breaches.append(f"r{i}: checkout 200/completed but final=cancelled res={r}")
            if co_ok and cx_ok and final == "cancelled":
                breaches.append(f"r{i}: BOTH 200, final=cancelled res={r}")
        return breaches, details

    br, det = race_cancel_checkout(8)
    for d in det:
        print("   ", d)
    rec("B1 guest checkout vs guest cancel race (x8)", "never completed->cancelled overwrite",
        f"{len(br)} breaches: {'; '.join(br[:3]) if br else 'none'}",
        "FAIL" if br else "PASS")

    # B2: admin cancel vs guest checkout
    br2, det2 = [], []
    for i in range(6):
        e = em(f"s{i}")
        st, b = book(anon, e, f"2027-10-{10 + i:02d}T19:00:00Z")
        r = b.get("id")
        if not r:
            continue
        CREATED_RES.append(r)
        res = {}
        def do_co():
            res["co"] = anon.jpost(f"/bookings/{r}/checkout", {})
        def do_cx():
            time.sleep(0.04)
            res["cx"] = admin_res(sa, ORG, r, "cancel", {})
        with ThreadPoolExecutor(max_workers=2) as ex:
            f1 = ex.submit(do_co); f2 = ex.submit(do_cx)
            f1.result(); f2.result()
        co, cx = res.get("co"), res.get("cx")
        final = res_status(r)
        det2.append(f"s{i}: co={co[0] if co else '-'} cx={cx[0] if cx else '-'} final={final}")
        if co and co[0] == 200 and final == "cancelled":
            br2.append(f"s{i}: checkout 200 but final=cancelled res={r}")
        if co and cx and co[0] == 200 and cx[0] == 200 and final == "cancelled":
            br2.append(f"s{i}: BOTH 200 final=cancelled res={r}")
    for d in det2:
        print("   ", d)
    rec("B2 guest checkout vs admin cancel race (x6)", "never completed->cancelled overwrite",
        f"{len(br2)} breaches: {'; '.join(br2[:3]) if br2 else 'none'}",
        "FAIL" if br2 else "PASS")

    # B3: admin update->cancelled vs guest checkout race
    br3 = []
    for i in range(5):
        e = em(f"u{i}")
        st, b = book(anon, e, f"2027-11-{10 + i:02d}T19:00:00Z")
        r = b.get("id")
        if not r:
            continue
        CREATED_RES.append(r)
        res = {}
        def do_co():
            res["co"] = anon.jpost(f"/bookings/{r}/checkout", {})
        def do_up():
            time.sleep(0.04)
            res["up"] = admin_res(sa, ORG, r, "update", {"status": "cancelled"})
        with ThreadPoolExecutor(max_workers=2) as ex:
            f1 = ex.submit(do_co); f2 = ex.submit(do_up)
            f1.result(); f2.result()
        co, up = res.get("co"), res.get("up")
        final = res_status(r)
        if co and co[0] == 200 and final == "cancelled":
            br3.append(f"u{i}: checkout 200 final=cancelled res={r} upd={up[0] if up else '-'}")
    rec("B3 guest checkout vs admin update->cancelled race (x5)", "no completed->cancelled overwrite",
        f"{len(br3)} breaches: {'; '.join(br3[:3]) if br3 else 'none'}",
        "FAIL" if br3 else "PASS")

    # ==================================================================
    # C. Concurrency: simultaneous bookings same slot
    # ==================================================================
    print("\n=== C. Booking concurrency ===")

    # C1: 8 parallel auto-assign bookings, same slot -> at most #free-tables succeed
    slot = "2027-12-01T18:00:00Z"
    outs = []
    def do_book(i):
        c = Client(f"cb{i}"); c.harvest_csrf("/login")
        return c.jpost("/bookings", {"org_id": ORG, "customer_email": em(f"c{i}"),
                                      "party_size": 2, "start_at_utc": slot,
                                      "customer_name": "RT5 Conc"})
    with ThreadPoolExecutor(max_workers=8) as ex:
        outs = list(ex.map(do_book, range(8)))
    ok = [o for o in outs if o[0] == 201]
    for o in ok:
        if o[1].get("id"):
            CREATED_RES.append(o[1]["id"])
    codes = [o[0] for o in outs]
    rec("C1 8x parallel bookings same slot", "some 201, rest 409/422; no crash",
        f"codes={codes}", "PASS" if all(c in (201, 409, 422) for c in codes) else "FAIL")
    # verify no two reservations share a table+slot: count slots vs reservations
    dup = mysql(f"""SELECT COUNT(*) FROM (SELECT table_id, slot_start_utc FROM reservation_slots
        WHERE org_id='{ORG}' AND slot_start_utc >= '2027-12-01 17:00:00' AND slot_start_utc <= '2027-12-01 20:00:00'
        GROUP BY table_id, slot_start_utc HAVING COUNT(*)>1) x""")
    rec("C1b no duplicate slot rows after race", "0 dup slot tuples",
        f"{dup}", "PASS" if dup == "0" else "FAIL")

    # C2: 6 parallel bookings SAME explicit table+slot -> exactly 1 wins
    slot2 = "2027-12-02T18:00:00Z"
    outs2 = []
    def do_book2(i):
        c = Client(f"ce{i}"); c.harvest_csrf("/login")
        return c.jpost("/bookings", {"org_id": ORG, "customer_email": em(f"e{i}"),
                                      "party_size": 2, "start_at_utc": slot2,
                                      "table_ids": json.dumps(["tbl-kok-05"]),
                                      "customer_name": "RT5 Conc"})
    with ThreadPoolExecutor(max_workers=6) as ex:
        outs2 = list(ex.map(do_book2, range(6)))
    wins = [o for o in outs2 if o[0] == 201]
    for o in wins:
        CREATED_RES.append(o[1].get("id"))
    rec("C2 6x parallel same-table same-slot bookings", "exactly 1x 201, rest 409",
        f"codes={[o[0] for o in outs2]} wins={len(wins)}",
        "PASS" if len(wins) == 1 else "FAIL")

    # C3: parallel waitlist joins -> unique positions
    st_list = []
    def do_wl(i):
        c = Client(f"wl{i}"); c.harvest_csrf("/login")
        return c.jpost(f"/waitlist/{ORG}/join", {"customer_email": em(f"w{i}"), "party_size": 2})
    with ThreadPoolExecutor(max_workers=6) as ex:
        wl_outs = list(ex.map(do_wl, range(6)))
    poss = [o[1].get("position") for o in wl_outs if o[0] == 201]
    for o in wl_outs:
        if o[0] == 201 and o[1].get("id"):
            CREATED_WL.append(o[1]["id"])
    rec("C3 6x parallel waitlist joins", "all 201, unique positions",
        f"codes={[o[0] for o in wl_outs]} positions={sorted(poss)}",
        "PASS" if len(poss) == 6 and len(set(poss)) == 6 else "FAIL")

    # C4: autoBackfill double-promotion race — 1 waitlist entry, 2 parallel admin cancels
    wl_race_email = em("wr")
    stw, jw = anon.jpost(f"/waitlist/{ORG}/join", {"customer_email": wl_race_email, "party_size": 2})
    wl_race = jw.get("id"); CREATED_WL.append(wl_race)
    # create 2 reservations on different tables/dates then cancel in parallel
    st, b1 = book(anon, em("wr1"), "2027-12-05T18:00:00Z", table_ids=["tbl-kok-01"])
    rA = b1.get("id"); CREATED_RES.append(rA)
    st, b2 = book(anon, em("wr2"), "2027-12-06T18:00:00Z", table_ids=["tbl-kok-02"])
    rB = b2.get("id"); CREATED_RES.append(rB)
    res4 = {}
    def cxA():
        res4["a"] = admin_res(sa, ORG, rA, "cancel", {})
    def cxB():
        time.sleep(0.05)
        res4["b"] = admin_res(sa, ORG, rB, "cancel", {})
    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(cxA); f2 = ex.submit(cxB); f1.result(); f2.result()
    ba = (res4.get("a") or (0, {}))[1].get("backfilled") if res4.get("a") else None
    bb = (res4.get("b") or (0, {}))[1].get("backfilled") if res4.get("b") else None
    # count auto-backfilled reservations created for this waitlist entry
    promo = mysql(f"SELECT COUNT(*) FROM reservations WHERE org_id='{ORG}' AND notes LIKE 'Auto-backfilled%' AND created_at >= DATE_SUB(NOW(), INTERVAL 5 MINUTE)")
    wl_fin = mysql(f"SELECT status, promoted_to_reservation_id FROM waitlist_entries WHERE id='{wl_race}'")
    rec("C4 parallel admin cancels -> single autoBackfill", "at most 1 promotion per waitlist entry",
        f"backfillA={ba} backfillB={bb} recent_promo_res={promo} wl={wl_fin}",
        "FAIL" if (ba and bb) or (promo not in ("0", "1") and promo != "ERR") else "PASS",
        f"wl={wl_race}")
    # cleanup any auto-created reservations
    for row in mysql(f"SELECT id FROM reservations WHERE org_id='{ORG}' AND notes LIKE 'Auto-backfilled%' AND created_at >= DATE_SUB(NOW(), INTERVAL 10 MINUTE)").splitlines():
        if row.strip():
            CREATED_RES.append(row.strip())

    # ==================================================================
    # D. Boundary abuse on POST /bookings
    # ==================================================================
    print("\n=== D. Booking boundary abuse ===")

    base = {"org_id": ORG, "customer_email": em("d"), "party_size": 2,
            "start_at_utc": "2027-12-10T18:00:00Z"}
    cases = [
        ("party_size=0", {"party_size": 0}),
        ("party_size=-1", {"party_size": -1}),
        ("party_size=21", {"party_size": 21}),
        ("party_size=20 (boundary ok)", {"party_size": 20}),
        ("party_size='2abc'", {"party_size": "2abc"}),
        ("party_size=2.9", {"party_size": 2.9}),
        ("party_size='abc'", {"party_size": "abc"}),
        ("party_size array", {"party_size[]": 2}),
        ("start past", {"start_at_utc": "2020-01-01T18:00:00Z"}),
        ("start impossible 2027-13-45", {"start_at_utc": "2027-13-45T18:00:00Z"}),
        ("start garbage", {"start_at_utc": "not-a-date"}),
        ("start far-future 2099", {"start_at_utc": "2099-01-01T18:00:00Z"}),
        ("email invalid", {"customer_email": "not-an-email"}),
        ("name 5000 chars", {"customer_name": "A" * 5000}),
        ("notes 5000 chars", {"notes": "B" * 5000}),
    ]
    for name, over in cases:
        d = dict(base); d.update(over)
        c = Client("bd"); c.harvest_csrf("/login")
        stt, jt = c.jpost("/bookings", d)
        rid = jt.get("id") if isinstance(jt, dict) else None
        if rid:
            CREATED_RES.append(rid)
        verdict = "PASS" if stt in (201, 422, 400) else ("FAIL" if stt == 500 else "INFO")
        rec(f"D {name}", "201/422 sane; no 500", f"HTTP {stt} {str(jt)[:140]}", verdict)

    # D-extra: table_ids abuse
    tbl_cases = [
        ("explicit valid table tbl-kok-04", ["tbl-kok-04"], "2028-01-05T18:00:00Z"),
        ("foreign-tenant table", ["tbl-k-01"], "2028-01-06T18:00:00Z"),
        ("nonexistent table", ["tbl-nope-99"], "2028-01-07T18:00:00Z"),
        ("duplicate ids", ["tbl-kok-03", "tbl-kok-03"], "2028-01-08T18:00:00Z"),
        ("mixed valid+foreign", ["tbl-kok-02", "tbl-k-02"], "2028-01-09T18:00:00Z"),
        ("ALL 6 tables party=1", ["tbl-kok-01", "tbl-kok-02", "tbl-kok-03", "tbl-kok-04", "tbl-kok-05", "tbl-kok-06"], "2028-01-10T18:00:00Z"),
        ("undersized table party=8", ["tbl-kok-04"], "2028-01-11T18:00:00Z"),  # cap2 < 8 -> base party overridden below
    ]
    for name, tids, dt in tbl_cases:
        party = 8 if "undersized" in name else 1 if "ALL 6" in name else 2
        d = {"org_id": ORG, "customer_email": em("dt"), "party_size": party,
             "start_at_utc": dt, "table_ids": json.dumps(tids), "customer_name": "RT5"}
        c = Client("bdt"); c.harvest_csrf("/login")
        stt, jt = c.jpost("/bookings", d)
        rid = jt.get("id") if isinstance(jt, dict) else None
        if rid:
            CREATED_RES.append(rid)
        rec(f"D table_ids: {name}", "422 on invalid; review ALL-6 result",
            f"HTTP {stt} {str(jt)[:160]}", "INFO" if stt == 201 else "PASS",
            f"res={rid}")

    # ==================================================================
    # E. Ledger abuse
    # ==================================================================
    print("\n=== E. Ledger abuse ===")

    led_email = em("led")
    hold_cases = [
        ("hold amount=0", {"amount_centavos": 0}),
        ("hold amount=-500", {"amount_centavos": -500}),
        ("hold amount=5000001", {"amount_centavos": 5000001}),
        ("hold amount=5000000 (cap ok)", {"amount_centavos": 5000000}),
        ("hold amount='abc'", {"amount_centavos": "abc"}),
        ("hold amount float 99.9", {"amount_centavos": 99.9}),
        ("hold cross-tenant customer_id", {"amount_centavos": 1000, "customer_id": kid2}),
        ("hold no customer at all", {"amount_centavos": 1000}),
    ]
    for name, over in hold_cases:
        d = {"org_id": ORG, "customer_email": led_email, "reason": "rt5"}
        d.update(over)
        if "customer_id" in over and over["customer_id"] == "":
            d.pop("customer_email", None)
        c = Client("lh"); c.harvest_csrf("/login")
        stt, jt = c.jpost("/deposits/hold", d)
        rec(f"E {name}", "422/403 on invalid; cap enforced",
            f"HTTP {stt} {str(jt)[:160]}", "PASS" if stt in (201, 422, 403, 400) else "FAIL")

    # loyalty earn caps
    earn_cases = [
        ("earn points=0", {"points": 0}),
        ("earn points=-50", {"points": -50}),
        ("earn points=10000 (cap)", {"points": 10000}),
        ("earn points=10001", {"points": 10001}),
        ("earn points='9999abc'", {"points": "9999abc"}),
        ("earn points float 5000.9", {"points": 5000.9}),
        ("earn cross-tenant customer_id", {"points": 500, "customer_id": kid2}),
    ]
    for name, over in earn_cases:
        d = {"org_id": ORG, "customer_email": led_email, "reason": "rt5"}
        d.update(over)
        if "customer_id" in over and over.get("customer_id"):
            d.pop("customer_email", None)
        c = Client("le"); c.harresh = None
        c.harvest_csrf("/login")
        stt, jt = c.jpost("/loyalty/earn", d)
        rec(f"E {name}", "422 over cap / foreign id; 201 within cap",
            f"HTTP {stt} {str(jt)[:160]}",
            "PASS" if stt in (201, 422, 400, 403) and not (stt == 201 and "10001" in name) else "FAIL")

    # redeem more than balance + concurrent double-redeem
    c = Client("lr"); c.harvest_csrf("/login")
    c.jpost("/loyalty/earn", {"org_id": ORG, "customer_email": led_email, "points": 200, "reason": "rt5-seed"})
    stt, jt = c.jpost("/loyalty/redeem", {"org_id": ORG, "customer_email": led_email, "points": 999999})
    rec("E redeem > balance", "422 insufficient",
        f"HTTP {stt} {str(jt)[:140]}", "PASS" if stt == 422 else "FAIL")
    # drain race: two concurrent redeems of 200 each against ~balance
    bal = mysql(f"SELECT COALESCE(SUM(points_delta),0) FROM loyalty_ledger l JOIN users u ON l.customer_id=u.id WHERE l.org_id='{ORG}' AND u.email='{led_email}'")
    if bal and int(bal) >= 200:
        outs_r = []
        def do_red(i):
            cc = Client(f"rd{i}"); cc.harvest_csrf("/login")
            return cc.jpost("/loyalty/redeem", {"org_id": ORG, "customer_email": led_email,
                                                "points": 200, "reason": "rt5-race"})
        with ThreadPoolExecutor(max_workers=2) as ex:
            outs_r = list(ex.map(do_red, range(2)))
        bal2 = mysql(f"SELECT COALESCE(SUM(points_delta),0) FROM loyalty_ledger l JOIN users u ON l.customer_id=u.id WHERE l.org_id='{ORG}' AND u.email='{led_email}'")
        rec("E concurrent double-redeem full balance", "at most one succeeds; balance never negative",
            f"codes={[o[0] for o in outs_r]} bal_before={bal} bal_after={bal2}",
            "PASS" if (bal2 is not None and int(bal2) >= 0) and not all(o[0] == 200 for o in outs_r) else "FAIL")
    else:
        rec("E concurrent double-redeem", "SKIP", f"balance={bal} too low", "SKIP")

    # checkout bill_centavos abuse — need a booking with deposit balance
    bill_email = em("bill")
    anon.jpost("/deposits/hold", {"org_id": ORG, "customer_email": bill_email,
                                  "amount_centavos": 50000, "reason": "rt5-bill"})
    st, bb = book(anon, bill_email, "2028-02-01T18:00:00Z")
    rB = bb.get("id"); CREATED_RES.append(rB)
    anon.get(f"/bookings/{rB}/confirm?format=json")
    admin_res(sa, ORG, rB, "confirm")
    stb, jb2 = anon.jpost(f"/bookings/{rB}/checkout", {"bill_centavos": -5000})
    dep = mysql(f"SELECT COALESCE(SUM(amount_centavos),0) FROM deposit_ledger dl JOIN users u ON dl.customer_id=u.id WHERE dl.org_id='{ORG}' AND u.email='{bill_email}'")
    rec("E checkout bill_centavos=-5000 with deposit>0", "200 with bill=0 or graceful; no 500",
        f"HTTP {stb} {str(jb2)[:140]} deposit_balance={dep}",
        "FAIL" if stb == 500 else "PASS", f"res={rB}")
    # huge bill -> points cap inconsistency (checkout awards bill/100 up to 50000 > 10k earn cap)
    st, bb2 = book(anon, bill_email, "2028-02-02T18:00:00Z")
    rB2 = bb2.get("id"); CREATED_RES.append(rB2)
    anon.get(f"/bookings/{rB2}/confirm?format=json")
    admin_res(sa, ORG, rB2, "confirm")
    stb2, jb3 = anon.jpost(f"/bookings/{rB2}/checkout", {"bill_centavos": 5000001})
    pts_awarded = jb3.get("loyalty_points_awarded") if isinstance(jb3, dict) else None
    rec("E checkout bill=5000001 clamp + points>10k cap bypass", "bill clamped 5M; points <=10000 consistent w/ earn cap",
        f"HTTP {stb2} bill={jb3.get('bill_centavos')} pts={pts_awarded}",
        "INFO" if stb2 == 200 else "FAIL", f"res={rB2}")

    # deposits/loyalty flag-off tenant
    stb3, jb4 = anon.jpost("/deposits/hold", {"org_id": ORG_OFF, "customer_email": em("off"), "amount_centavos": 100})
    stb4, jb5 = anon.jpost("/loyalty/earn", {"org_id": ORG_OFF, "customer_email": em("off"), "points": 100})
    rec("E deposits/loyalty on flag-off tenant", "403 both",
        f"hold={stb3} earn={stb4}", "PASS" if stb3 == 403 and stb4 == 403 else "FAIL")

    # ==================================================================
    # F. Waitlist abuse
    # ==================================================================
    print("\n=== F. Waitlist abuse ===")

    # F1: duplicate join same email
    dup_email = em("dup")
    st1, j1 = anon.jpost(f"/waitlist/{ORG}/join", {"customer_email": dup_email, "party_size": 2})
    st2, j2 = anon.jpost(f"/waitlist/{ORG}/join", {"customer_email": dup_email, "party_size": 2})
    if j1.get("id"): CREATED_WL.append(j1["id"])
    if j2.get("id"): CREATED_WL.append(j2["id"])
    rec("F1 duplicate waitlist join same email", "dedup or documented",
        f"HTTP {st1}/{st2} ids={j1.get('id')},{j2.get('id')}",
        "INFO" if st2 == 201 else "PASS")

    # F2: party_size boundaries on join
    for name, ps in [("party=0", 0), ("party=21", 21), ("party='x'", "x"), ("party=99", 99)]:
        cc = Client("fw"); cc.harvest_csrf("/login")
        stt, jt = cc.jpost(f"/waitlist/{ORG}/join", {"customer_email": em("fw"), "party_size": ps})
        if jt.get("id"): CREATED_WL.append(jt["id"])
        rec(f"F2 waitlist join {name}", "422 invalid",
            f"HTTP {stt} {str(jt)[:120]}", "PASS" if stt in (201, 422) else "FAIL")

    # F3: foreign-tenant preferred_zone accepted?
    cc = Client("fwz"); cc.harvest_csrf("/login")
    stz, jz = cc.jpost(f"/waitlist/{ORG}/join", {"customer_email": em("fwz"), "party_size": 2,
                                              "preferred_zone": "zone-dt-main"})
    if jz.get("id"): CREATED_WL.append(jz["id"])
    rec("F3 waitlist join foreign-tenant preferred_zone", "reject or ignore foreign zone",
        f"HTTP {stz} {str(jz)[:140]}", "INFO" if stz == 201 else "PASS")

    # F4: portal cancel has no status guard — cancel a 'notified'/promoted entry, reservation survives?
    # create waitlist entry, force backfill via admin cancel of a reservation whose party_size we inflated
    wl_e = em("f4")
    stw, jw = anon.jpost(f"/waitlist/{ORG}/join", {"customer_email": wl_e, "party_size": 20})
    wl_f4 = jw.get("id"); CREATED_WL.append(wl_f4)
    # reservation party=2 on tbl-kok-06, inflate party_size to 20 via admin update (cap<=100), then cancel -> backfill
    st, bf = book(anon, em("f4b"), "2028-03-01T18:00:00Z", party=2, table_ids=["tbl-kok-06"])
    rF = bf.get("id"); CREATED_RES.append(rF)
    admin_res(sa, ORG, rF, "update", {"party_size": 20})
    stc, jc = admin_res(sa, ORG, rF, "cancel", {})
    back = jc.get("backfilled") if isinstance(jc, dict) else None
    promo_res = back.get("reservation_id") if back else None
    # now guest cancels the waitlist entry — does the promoted reservation die too?
    stx, jx = anon.jpost(f"/waitlist/{wl_f4}/cancel", {})
    wl_fin = mysql(f"SELECT status FROM waitlist_entries WHERE id='{wl_f4}'")
    promo_status = res_status(promo_res) if promo_res else "none"
    rec("F4 waitlist cancel after promotion leaves reservation?", "cancel should cascade or warn",
        f"wl_cancel={stx} wl_status={wl_fin} promo_res={promo_res} promo_status={promo_status}",
        "FAIL" if promo_res and promo_status not in ("cancelled",) else "PASS",
        f"res={rF} wl={wl_f4}")
    if promo_res:
        CREATED_RES.append(promo_res)

    # F5: admin waitlist ops on terminal entries
    stn, jn = sa.jpost(f"/admin/restaurants/{ORG}/waitlist/{wl_f4}/notify", {})
    stp, jp = sa.jpost(f"/admin/restaurants/{ORG}/waitlist/{wl_f4}/position", {"position": -5})
    rec("F5 admin notify/position on cancelled entry", "reject terminal entry",
        f"notify={stn} pos={stp} pos_val={jp.get('position')}",
        "INFO" if stn == 200 or stp == 200 else "PASS")

    # ==================================================================
    # G. Reviews
    # ==================================================================
    print("\n=== G. Reviews ===")

    rev_cases = [
        ("rating=0", {"rating": 0}),
        ("rating=6", {"rating": 6}),
        ("rating=-3", {"rating": -3}),
        ("rating='4.9'", {"rating": "4.9"}),
        ("rating='abc'", {"rating": "abc"}),
        ("rating array", {"rating[]": 5}),
        ("comment 5 chars", {"comment": "too short"}),
        ("missing email", {"customer_email": ""}),
    ]
    for name, over in rev_cases:
        d = {"org_id": ORG, "customer_email": em("rev"), "rating": 5,
             "comment": "A perfectly adequate dining experience overall."}
        d.update(over)
        c = Client("rv"); c.harvest_csrf("/login")
        stt, jt = c.jpost("/reviews", d)
        rec(f"G review {name}", "422 invalid",
            f"HTTP {stt} {str(jt)[:140]}",
            "PASS" if stt in (201, 422, 400) else "FAIL")

    # duplicate reviews same email
    de = em("revd")
    c = Client("rvd"); c.harvest_csrf("/login")
    payload = {"org_id": ORG, "customer_email": de, "rating": 4,
               "comment": "Duplicate review spam test content here."}
    s1, j1 = c.jpost("/reviews", payload)
    s2, j2 = c.jpost("/reviews", payload)
    for j in (j1, j2):
        if j.get("id"):
            CREATED_REV.append((ORG, j["id"]))
    rec("G duplicate review same email+comment", "dedup or documented",
        f"HTTP {s1}/{s2} ids={j1.get('id')},{j2.get('id')}",
        "INFO" if s2 == 201 else "PASS")

    # XSS payload review
    c = Client("rvx"); c.harvest_csrf("/login")
    xss = '<img src=x onerror=alert(1)> <script>alert(2)</script> paddingtext'
    sx, jx = c.jpost("/reviews", {"org_id": ORG, "customer_email": em("rvx"),
                                  "rating": 1, "comment": xss})
    xss_id = jx.get("id")
    if xss_id:
        CREATED_REV.append((ORG, xss_id))
    stpg, body = c.get(f"/discover/{ORG}")
    raw_present = "<script>alert(2)</script>" in body or "onerror=alert(1)>" in body
    escaped = "&lt;script&gt;" in body or "&lt;img" in body
    rec("G XSS review comment escaping", "escaped in HTML",
        f"submit={sx} raw_in_html={raw_present} escaped={escaped}",
        "FAIL" if raw_present and not escaped else "PASS")

    # review linked to another tenant's reservation
    other_res = mysql(f"SELECT id FROM reservations WHERE org_id='{ORG_OFF2}' LIMIT 1")
    c = Client("rvr"); c.harvest_csrf("/login")
    sr, jr = c.jpost("/reviews", {"org_id": ORG, "customer_email": em("rvr"), "rating": 5,
                                  "comment": "Cross tenant reservation link probe.",
                                  "reservation_id": other_res})
    if jr.get("id"):
        CREATED_REV.append((ORG, jr["id"]))
    rec("G review w/ foreign-tenant reservation_id", "link dropped (NULL)",
        f"HTTP {sr} res_id={other_res}", "PASS" if sr in (201, 422) else "FAIL")

    # admin review moderation cross-tenant
    if CREATED_REV:
        org0, rid0 = CREATED_REV[-1]
        stt, jt = sa.jpost(f"/admin/restaurants/{ORG_OFF}/reviews/{rid0}/approve", {})
        rec("G admin approve review cross-tenant", "404/403",
            f"HTTP {stt} {str(jt)[:120]}", "PASS" if stt in (403, 404) else "FAIL")

    # ==================================================================
    # H. Menu abuse (superadmin on kokoks)
    # ==================================================================
    print("\n=== H. Menu ===")

    menu_cases = [
        ("price=-1", {"name": f"{PFX}-neg", "price_centavos": -1}),
        ("price=0", {"name": f"{PFX}-zero", "price_centavos": 0}),
        ("price=999999999999", {"name": f"{PFX}-huge", "price_centavos": 999999999999}),
        ("price='abc'", {"name": f"{PFX}-abc", "price_centavos": "abc"}),
        ("name empty", {"name": "", "price_centavos": 100}),
        ("name 300 chars", {"name": "N" * 300, "price_centavos": 100}),
    ]
    item_ids = []
    for name, over in menu_cases:
        stt, jt = sa.jpost(f"/admin/restaurants/{ORG}/menu", over)
        iid = jt.get("id")
        if iid:
            item_ids.append(iid); CREATED_ITEM.append((ORG, iid))
        rec(f"H menu store {name}", "422 invalid; review 0/huge",
            f"HTTP {stt} {str(jt)[:140]}", "INFO" if stt == 201 else "PASS")

    # toggle86 race on one item
    if item_ids:
        iid = item_ids[0]
        outs_t = []
        def do_tg(i):
            cc = Client(f"tg{i}"); cc.harvest_csrf("/admin/dashboard")
            # reuse sa session instead for valid auth — clone via new login too heavy; use sa directly threads unsafe
            return None
        # simpler: sequential toggles x4 then verify deterministic; race via threads sharing sa is unsafe (cookie jar ok, urllib opener thread-safe-ish)
        import threading
        results_t = [None] * 6
        def tg(i):
            results_t[i] = sa.jpost(f"/admin/restaurants/{ORG}/menu/{iid}/toggle-86", {"reason": "rt5-race"})
        ths = [threading.Thread(target=tg, args=(i,)) for i in range(6)]
        for t in ths: t.start()
        for t in ths: t.join()
        codes = [r[0] if r else None for r in results_t]
        avail = mysql(f"SELECT is_available FROM menu_items WHERE id='{iid}'")
        rec("H toggle86 x6 concurrent", "each toggle flips; final state consistent",
            f"codes={codes} final_is_available={avail}",
            "INFO" if all(c == 200 for c in codes) else "PASS",
            f"item={iid}")
        # restore availability deterministically: toggle until back? just archive it in cleanup

    # toggle on archived item
    if item_ids:
        iid2 = item_ids[-1]
        sa.jpost(f"/admin/restaurants/{ORG}/menu/{iid2}/delete", {})
        stt, jt = sa.jpost(f"/admin/restaurants/{ORG}/menu/{iid2}/toggle-86", {})
        rec("H toggle86 on archived item", "404",
            f"HTTP {stt} {str(jt)[:120]}", "PASS" if stt == 404 else "FAIL")

    # ==================================================================
    # I. Feature flags — mutations on flag-OFF tenant (ad = cvsu-main)
    # ==================================================================
    print("\n=== I. Feature flag enforcement ===")

    flag_probes = [
        ("POST /admin/tables (floor_plan)", "/admin/restaurants/" + ORG_OFF + "/tables",
         {"label": "T1", "capacity": 4}),
        ("POST /admin/zones (floor_plan)", "/admin/restaurants/" + ORG_OFF + "/zones",
         {"name": "Z1"}),
        ("POST /admin/staff/invite (floor_plan)", "/admin/restaurants/" + ORG_OFF + "/staff/invite",
         {"email": em("st"), "role": "staff"}),
        ("POST /admin/inventory (inventory_erp)", "/admin/restaurants/" + ORG_OFF + "/inventory",
         {"name": "flour", "unit": "kg", "quantity": 1}),
        ("POST /admin/purchase-orders (inventory_erp)", "/admin/restaurants/" + ORG_OFF + "/purchase-orders",
         {"supplier": "x", "items": []}),
        ("POST /admin/waitlist add (ungated)", "/admin/restaurants/" + ORG_OFF + "/waitlist",
         {"party_size": 2}),
        ("POST /admin/menu store (ungated)", "/admin/restaurants/" + ORG_OFF + "/menu",
         {"name": f"{PFX}-flagoff", "price_centavos": 100}),
    ]
    created_flag_items = []
    for name, path, data in flag_probes:
        stt, jt = ad.jpost(path, data)
        if "menu" in path and stt == 201 and jt.get("id"):
            created_flag_items.append(jt["id"])
        if "waitlist" in path and stt == 201 and jt.get("id"):
            CREATED_WL.append((ORG_OFF, jt["id"]))
        expected_blocked = any(k in name for k in ("tables", "zones", "staff", "inventory", "purchase"))
        verdict = "PASS" if (stt == 403) == expected_blocked or (not expected_blocked and stt in (200, 201, 422)) else "FAIL"
        rec(f"I flag {name}", "403 when flag off; allowed when ungated",
            f"HTTP {stt} {str(jt)[:140]}", verdict)

    # superadmin cannot bypass flag either
    stt, jt = sa.jpost(f"/admin/restaurants/{ORG_OFF}/inventory",
                       {"name": "flour", "unit": "kg", "quantity": 1})
    rec("I superadmin POST inventory on flag-off tenant", "403 (flag enforced for all roles)",
        f"HTTP {stt} {str(jt)[:140]}", "PASS" if stt == 403 else "FAIL")

    # katipunan: deposits OFF but loyalty ON — mixed flags
    if kad.csrf:
        stb5, _ = kad.jpost("/admin/restaurants/" + ORG_OFF2 + "/inventory",
                            {"name": "x", "unit": "kg", "quantity": 1})
        stb6, _ = kad.jpost("/admin/restaurants/" + ORG_OFF2 + "/purchase-orders",
                            {"supplier": "x"})
        rec("I katipunan inventory_erp=0 mutations", "403",
            f"inv={stb5} po={stb6}", "PASS" if stb5 == 403 and stb6 == 403 else "FAIL")
        stb7, jb7 = anon.jpost("/deposits/hold", {"org_id": ORG_OFF2, "customer_email": em("k"),
                                                  "amount_centavos": 100})
        stb8, _ = anon.jpost("/loyalty/earn", {"org_id": ORG_OFF2, "customer_email": em("k"),
                                               "points": 100})
        rec("I katipunan deposits=0 vs loyalty=1", "hold 403, earn 201",
            f"hold={stb7} earn={stb8}", "PASS" if stb7 == 403 and stb8 == 201 else "INFO")
    else:
        rec("I katipunan admin login", "login ok", "failed", "SKIP")

    # ==================================================================
    # J. Tenant isolation under stress scale
    # ==================================================================
    print("\n=== J. Tenant isolation ===")

    stt, jt = ad.jget(f"/admin/restaurants/{ORG}/reservations?format=json")
    rec("J cvsu-main admin GET kokoks reservations", "403",
        f"HTTP {stt} {str(jt)[:120]}", "PASS" if stt == 403 else "FAIL")
    stt, jt = ad.jpost(f"/admin/restaurants/{ORG}/reservations",
                       {"table_ids": ["tbl-kok-01"], "party_size": 2,
                        "start_at_utc": "2028-04-01T18:00:00Z"})
    rec("J cvsu-main admin POST kokoks reservation", "403",
        f"HTTP {stt} {str(jt)[:120]}", "PASS" if stt == 403 else "FAIL")
    stt, jt = ad.jget(f"/admin/restaurants/{ORG}/waitlist?format=json")
    rec("J cvsu-main admin GET kokoks waitlist", "403",
        f"HTTP {stt} {str(jt)[:120]}", "PASS" if stt == 403 else "FAIL")
    # stress-user customer_id in another tenant's ledger read
    stt, jt = anon.jget(f"/deposits/balance?org_id={ORG}&customer_id={kid2}")
    rec("J deposits/balance foreign-tenant customer_id", "404/empty",
        f"HTTP {stt} {str(jt)[:140]}", "PASS" if stt in (404, 400) else "FAIL")
    stt, jt = anon.jget(f"/loyalty/points?org_id={ORG}&customer_id={kid2}")
    rec("J loyalty/points foreign-tenant customer_id", "no foreign balance leak",
        f"HTTP {stt} cid={jt.get('customer_id') if isinstance(jt,dict) else '?'}",
        "PASS" if not (isinstance(jt, dict) and jt.get("customer_id") == kid2) else "FAIL")

    # ==================================================================
    # K. Misc re-checks
    # ==================================================================
    print("\n=== K. Misc ===")

    # guest cancel on 'seated' allowed? (pending/confirmed only per fix — seated NOT in list!)
    e = em("k1"); st, b = book(anon, e, "2028-05-01T18:00:00Z")
    rk = b.get("id"); CREATED_RES.append(rk)
    anon.get(f"/bookings/{rk}/confirm?format=json")
    admin_res(sa, ORG, rk, "confirm")   # seated
    stk, jk = anon.jpost(f"/bookings/{rk}/cancel", {})
    rec("K guest cancel on 'seated' reservation", "409 (only pending/confirmed cancellable) or documented",
        f"HTTP {stk} final={res_status(rk)}", "INFO" if stk == 200 else "PASS")

    # booking token still readable after cancel (known bearer model)
    stt, jt = anon.jget(f"/bookings/{rk}")
    rec("K booking token readable post-cancel", "documented bearer-token behavior",
        f"HTTP {stt} status={jt.get('status')}", "INFO")

    # CSRF: guest checkout without token
    c_nocsrf = Client("nc"); c_nocsrf.harvest_csrf("/login")
    stn, jn = c_nocsrf.post(f"/bookings/{rk}/cancel", {})
    rec("K POST without _csrf", "403",
        f"HTTP {stn}", "PASS" if stn == 403 else "FAIL")

    # ==================================================================
    # CLEANUP
    # ==================================================================
    print("\n=== Cleanup ===")
    cleaned = {"res": 0, "wl": 0, "rev": 0, "item": 0, "unremovable": []}
    for rid in set(CREATED_RES):
        if not rid:
            continue
        stc, _ = anon.jpost(f"/bookings/{rid}/cancel", {})
        if stc == 200:
            cleaned["res"] += 1
        else:
            stc2, _ = admin_res(sa, ORG, rid, "cancel", {})
            if stc2 == 200:
                cleaned["res"] += 1
            else:
                cleaned["unremovable"].append(f"res {rid} (guest={stc} admin={stc2})")
    for item in CREATED_WL:
        if isinstance(item, tuple):
            org0, wid = item
            continue  # cross-tenant admin-created; try portal cancel by id anyway
        stw, _ = anon.jpost(f"/waitlist/{item}/cancel", {})
        if stw == 200:
            cleaned["wl"] += 1
        else:
            cleaned["unremovable"].append(f"wl {item} (guest={stw})")
    # admin-created waitlist entries on ORG_OFF
    for org0, wid in [x for x in CREATED_WL if isinstance(x, tuple)]:
        stw, _ = ad.jpost(f"/admin/restaurants/{org0}/waitlist/{wid}/remove", {})
        if stw == 200:
            cleaned["wl"] += 1
    for org0, rid2 in CREATED_REV:
        str_, _ = sa.jpost(f"/admin/restaurants/{org0}/reviews/{rid2}/reject", {})
        if str_ == 200:
            cleaned["rev"] += 1
        else:
            cleaned["unremovable"].append(f"rev {rid2} (reject={str_})")
    for org0, iid in CREATED_ITEM + [(ORG_OFF, i) for i in created_flag_items]:
        sta, _ = sa.jpost(f"/admin/restaurants/{org0}/menu/{iid}/delete", {})
        if sta == 200:
            cleaned["item"] += 1
        else:
            cleaned["unremovable"].append(f"item {iid} (del={sta})")
    print("cleaned:", cleaned)

    # totals
    npass = sum(1 for r in RESULTS if r["severity"] == "PASS")
    nfail = sum(1 for r in RESULTS if r["severity"] == "FAIL")
    ninfo = sum(1 for r in RESULTS if r["severity"] in ("INFO", "SKIP"))
    print(f"\n===== TOTALS: PASS={npass} FAIL={nfail} INFO/SKIP={ninfo} =====")

    with open(RAW, "w") as f:
        json.dump({"prefix": PFX, "results": RESULTS, "cleanup": cleaned}, f, indent=2)


if __name__ == "__main__":
    main()
