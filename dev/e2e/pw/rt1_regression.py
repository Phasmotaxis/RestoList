#!/usr/bin/env python3
"""RT1 wave-2 regression: verify wave-1 fixes hold + hunt bypasses. EIMS @ localhost:8080."""
import json, re, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request as UrlReq, urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
TS = int(time.time())
TAG = f"e2e-rt1-{TS}"
SHOTS = "dev/e2e/pw/shots/rt1"
PW = "/tmp/eims-pw-venv/bin/python"

RESULTS = []  # (name, expected, actual, severity, note)

def rec(name, expected, actual, sev="PASS", note=""):
    RESULTS.append((name, expected, actual, sev, note))
    print(f"[{sev}] {name}: expected={expected} actual={actual} {note}", flush=True)

def shot(page, name):
    try:
        page.screenshot(path=f"{SHOTS}/{name}.png", full_page=False)
    except Exception:
        pass

def get_csrf(page, url):
    """GET url in page, return csrf token from meta or _csrf input."""
    page.goto(url if url.startswith("http") else BASE + url, wait_until="domcontentloaded")
    tok = page.evaluate("""() => {
        const m = document.querySelector('meta[name="csrf-token"]');
        if (m) return m.content;
        const i = document.querySelector('input[name="_csrf"]');
        if (i) return i.value;
        return null;
    }""")
    return tok

def login(browser, email):
    ctx = browser.new_context()
    page = ctx.new_page()
    csrf = get_csrf(page, "/login")
    r = ctx.request.post(f"{BASE}/login", form={
        "email": email, "password": "Password123!", "_csrf": csrf or "",
    }, max_redirects=0)
    # follow redirect manually not needed; check session via dashboard
    ok = False
    try:
        d = ctx.request.get(f"{BASE}/admin/dashboard" if "admin" in email or "superadmin" in email else f"{BASE}/discover", max_redirects=0)
        ok = d.status in (200, 302)
    except Exception:
        pass
    return ctx, page, r.status

def jpost(ctx, url, payload, csrf, accept_json=True):
    headers = {"X-CSRF-Token": csrf or "", "Content-Type": "application/json"}
    if accept_json:
        headers["Accept"] = "application/json"
    return ctx.request.post(url, data=json.dumps(payload), headers=headers)

def jget(ctx, url):
    return ctx.request.get(url, headers={"Accept": "application/json"})

def body_snip(r, n=160):
    try:
        t = r.text()
        return t[:n].replace("\n", " ")
    except Exception:
        return "<no body>"

def main():
    import os
    os.makedirs(SHOTS, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ---------- auth contexts ----------
        gctx = browser.new_context()           # guest
        gpage = gctx.new_page()
        guest_csrf = get_csrf(gpage, "/login")

        sctx, spage, s_login = login(browser, "superadmin@cvsu.edu.ph")
        rec("auth.superadmin-login", "session established", f"login_http={s_login}", "PASS" if s_login in (200,302,303) else "MAJOR")

        actx, apage, a_login = login(browser, "admin@cvsu.edu.ph")
        rec("auth.admin-login", "session established", f"login_http={a_login}", "PASS" if a_login in (200,302,303) else "BLOCKER")

        # ---------- discover tenants via superadmin ----------
        r = jget(sctx, f"{BASE}/admin/restaurants")
        tenants = []
        try:
            tenants = r.json().get("data", [])
        except Exception:
            pass
        tmap = {t.get("id"): t.get("name", "") for t in tenants if isinstance(t, dict)}
        print("tenants:", tmap, flush=True)
        own = "tenant-cvsu-main-001"
        foreign = [t for t in tmap if t not in (own,)]
        f1 = "tenant-hiraya-001" if "tenant-hiraya-001" in tmap else (foreign[0] if foreign else None)
        f2 = "tenant-dostres-004" if "tenant-dostres-004" in tmap else (foreign[1] if len(foreign) > 1 else None)
        # find real admin tenant if 'tenant-cvsu-main-001' not present: probe each
        if own not in tmap:
            # admin's tenant: try each tenant via admin show until 200
            for tid in tmap:
                rr = actx.request.get(f"{BASE}/admin/restaurants/{tid}", headers={"Accept": "application/json"})
                if rr.status == 200:
                    own = tid
                    break
        rec("setup.tenants", "own+2 foreign identified", f"own={own} f1={f1} f2={f2} n={len(tmap)}")

        # pick a B2C restaurant for public probes (KOKOKS)
        pub = "tenant-kokoks-003"
        # verify via discover
        rd = gctx.request.get(f"{BASE}/discover/{pub}")
        rec("setup.discover-restaurant", "200", f"http={rd.status}", "PASS" if rd.status == 200 else "MAJOR")

        # get admin csrf (from an admin page containing csrfField)
        admin_csrf = get_csrf(apage, "/admin/reservations/create")
        super_csrf = get_csrf(spage, "/superadmin/dashboard")

        # ============ PROBE 1: BOLA ============
        if f1:
            r1 = actx.request.get(f"{BASE}/admin/restaurants/{f1}", headers={"Accept": "application/json"})
            rec("bola.show-f1", "403", f"http={r1.status} {body_snip(r1)}", "PASS" if r1.status == 403 else "BLOCKER")
        if f2:
            r2 = actx.request.get(f"{BASE}/admin/restaurants/{f2}", headers={"Accept": "application/json"})
            rec("bola.show-f2", "403", f"http={r2.status} {body_snip(r2)}", "PASS" if r2.status == 403 else "BLOCKER")
            r3 = jpost(actx, f"{BASE}/admin/restaurants/{f2}/update", {"name": TAG + "-pwn"}, admin_csrf)
            rec("bola.update-f2", "403", f"http={r3.status} {body_snip(r3)}", "PASS" if r3.status == 403 else "BLOCKER")
        # own tenant still works
        ro = actx.request.get(f"{BASE}/admin/restaurants/{own}", headers={"Accept": "application/json"})
        rec("bola.show-own", "200", f"http={ro.status}", "PASS" if ro.status == 200 else "BLOCKER", "over-block check")
        # superadmin positive control
        rs = sctx.request.get(f"{BASE}/admin/restaurants/{f2 or f1}", headers={"Accept": "application/json"})
        rec("bola.show-superadmin", "200", f"http={rs.status}", "PASS" if rs.status == 200 else "MAJOR")

        # ============ PROBE 10a: tenantAllowed bypass attempts ============
        bypass_targets = []
        if f1:
            bypass_targets = [
                ("upper", f1.upper()),
                ("trail-space", f1 + "%20"),
                ("null-byte", f1 + "%00"),
                ("dot-seg", f1 + "/."),
                ("semicolon", f1 + ";"),
                ("double-slash", "//" + f1),
                ("enc-slash", f1.replace("-", "%2F") if False else f1 + "%2F"),
            ]
        for label, tid in bypass_targets:
            rr = actx.request.get(f"{BASE}/admin/restaurants/{tid}", headers={"Accept": "application/json"}, max_redirects=0)
            rec(f"bypass.show-{label}", "403/404 (not 200 foreign data)", f"http={rr.status} {body_snip(rr,100)}",
                "PASS" if rr.status in (403, 404) else ("MAJOR" if rr.status == 200 else "NIT"))
        # path vs query param confusion: ?id=own on foreign path, and vice versa
        if f1:
            rq = actx.request.get(f"{BASE}/admin/restaurants/{f1}?id={own}", headers={"Accept": "application/json"})
            rec("bypass.path-vs-query", "403 (path param wins)", f"http={rq.status} {body_snip(rq,100)}",
                "PASS" if rq.status == 403 else "MAJOR")
            rq2 = actx.request.get(f"{BASE}/admin/restaurants?id={f1}", headers={"Accept": "application/json"})
            rec("bypass.index-id-param", "200 own-only list (ignores ?id)", f"http={rq2.status} {body_snip(rq2,120)}",
                "PASS" if rq2.status == 200 else "NIT")
        # other admin sub-controllers BOLA spot checks on foreign tenant
        for sub in ["menu", "inventory", "analytics", "reservations", "tables", "zones", "staff", "waitlist", "reviews"]:
            if not f1:
                break
            rr = actx.request.get(f"{BASE}/admin/restaurants/{f1}/{sub}", headers={"Accept": "application/json"}, max_redirects=0)
            ok = rr.status in (403, 404)
            rec(f"bola.subroute-{sub}", "403/404", f"http={rr.status} {body_snip(rr,100)}",
                "PASS" if ok else ("BLOCKER" if rr.status == 200 else "NIT"))

        # ============ PROBE 2: discover search ============
        for q, label in [("test", "plain"), ("%27%20OR%201%3D1--", "sqli"), ("<script>alert(1)</script>", "xss"), ("%00", "null")]:
            rr = gctx.request.get(f"{BASE}/discover?q={q}")
            leak = "error" in body_snip(rr, 400).lower() and rr.status >= 500
            rec(f"discover.q-{label}", "200 clean", f"http={rr.status}", "PASS" if rr.status == 200 else ("MAJOR" if rr.status >= 500 else "NIT"))
        rr = gctx.request.get(f"{BASE}/discover/search?q=test")
        rec("discover.search-route", "200/3xx/404-not-500", f"http={rr.status}", "PASS" if rr.status < 500 else "MAJOR")

        # ============ table ids for booking probes ============
        # get KOKOKS tables via superadmin
        tbl_small, tbl_big, tbl_ids = None, None, []
        rt = sctx.request.get(f"{BASE}/admin/restaurants/{pub}/tables", headers={"Accept": "application/json"})
        try:
            tj = rt.json()
            tables = tj.get("tables") or tj.get("data") or []
            for t in tables:
                if isinstance(t, dict) and t.get("id"):
                    tbl_ids.append((t["id"], int(t.get("capacity") or 0)))
            tbl_ids.sort(key=lambda x: x[1])
            if tbl_ids:
                tbl_small = tbl_ids[0]
                tbl_big = tbl_ids[-1]
        except Exception as e:
            print("tables parse fail", e, body_snip(rt), flush=True)
        print("tables:", tbl_ids[:8], flush=True)
        # foreign table id (Dos Tres)
        ftable = None
        if f2:
            rf = sctx.request.get(f"{BASE}/admin/restaurants/{f2}/tables", headers={"Accept": "application/json"})
            try:
                fj = rf.json()
                fts = fj.get("tables") or fj.get("data") or []
                ftable = fts[0].get("id") if fts else "tbl-dt-01"
            except Exception:
                ftable = "tbl-dt-01"
        if not ftable:
            ftable = "tbl-dt-01"

        FUTURE = "2027-04-12T18:00:00Z"
        base_booking = {
            "org_id": pub, "customer_email": f"{TAG}-guest@example.com",
            "customer_name": "RT1 Guest", "party_size": 2, "start_at_utc": FUTURE,
        }

        def post_booking(payload):
            return jpost(gctx, f"{BASE}/bookings", payload, guest_csrf)

        # ============ PROBE 3: table_ids validation ============
        if tbl_small:
            small_id, small_cap = tbl_small
            # foreign-tenant table
            r = post_booking({**base_booking, "customer_email": f"{TAG}-b1@example.com",
                              "table_ids": [ftable], "party_size": 2})
            rec("tableids.foreign", "422", f"http={r.status} {body_snip(r)}",
                "PASS" if r.status == 422 else "BLOCKER")
            # nonexistent
            r = post_booking({**base_booking, "customer_email": f"{TAG}-b2@example.com",
                              "table_ids": ["tbl-nonexistent-rt1"], "party_size": 2})
            rec("tableids.nonexistent", "422", f"http={r.status} {body_snip(r)}",
                "PASS" if r.status == 422 else "BLOCKER")
            # capacity too small: party = small_cap+1 (<=20)
            ps = min(small_cap + 1, 20)
            if ps > small_cap:
                r = post_booking({**base_booking, "customer_email": f"{TAG}-b3@example.com",
                                  "table_ids": [small_id], "party_size": ps})
                rec("tableids.undersized", "422", f"http={r.status} {body_snip(r)} cap={small_cap} ps={ps}",
                    "PASS" if r.status == 422 else "BLOCKER")
            # party 20 on 2-top (use smallest table)
            if small_cap <= 4:
                r = post_booking({**base_booking, "customer_email": f"{TAG}-b4@example.com",
                                  "table_ids": [small_id], "party_size": 20})
                rec("tableids.party20-2top", "422", f"http={r.status} {body_snip(r)}",
                    "PASS" if r.status == 422 else "BLOCKER")
        else:
            rec("tableids.*", "skipped", "no tables discovered", "SKIP")

        # ============ PROBE 10b: table_ids type juggling ============
        if tbl_small:
            sid = tbl_small[0]
            variants = [
                ("json-string", json.dumps([sid])),                      # 'JSON string' -> decoded -> should validate OK or 409/422 (legit)
                ("nested-array", [[sid]]),
                ("null-byte-id", [sid + "%00"]),
                ("int-id", [12345]),
                ("null-id", [None]),
                ("object-id", {"a": sid}),
                ("bool-id", [True]),
                ("empty-string", [""]),
            ]
            for label, val in variants:
                r = post_booking({**base_booking, "customer_email": f"{TAG}-j-{label}@example.com",
                                  "table_ids": val, "party_size": 2})
                accepted = r.status in (200, 201)
                rec(f"juggle.tableids-{label}", "422/409 (not silent accept of garbage)",
                    f"http={r.status} {body_snip(r,140)}",
                    "PASS" if not accepted else ("MAJOR" if label != "json-string" else "NIT"),
                    "json-string of valid ids is legit" if label == "json-string" else "")
            # form-encoded table_ids[0]
            r = gctx.request.post(f"{BASE}/bookings", form={
                "org_id": pub, "customer_email": f"{TAG}-j-form@example.com",
                "customer_name": "RT1", "party_size": "2", "start_at_utc": FUTURE,
                "table_ids[0]": sid, "_csrf": guest_csrf or "",
            }, headers={"Accept": "application/json"})
            rec("juggle.tableids-form-encoded", "201 w/ valid table or 422 (not crash)",
                f"http={r.status} {body_snip(r,140)}",
                "PASS" if r.status in (200,201,409,422) else "MAJOR")
            # party_size juggling
            for label, pv in [("alpha", "2abc"), ("float", "2.9"), ("sci", "1e1"), ("neg", "-3"), ("zero", "0")]:
                r = post_booking({**base_booking, "customer_email": f"{TAG}-p-{label}@example.com",
                                  "party_size": pv})
                accepted = r.status in (200, 201)
                rec(f"juggle.party-{label}", "422 for garbage", f"http={r.status} {body_snip(r,120)}",
                    ("PASS" if not accepted else "MINOR"), "type-juggle accepted" if accepted else "")

        # ============ PROBE 4: oversize inputs ============
        big_name = "A" * 10240
        big_email = "e" * 280 + "@example.com"
        big_notes = "N" * 5120
        r = post_booking({**base_booking, "customer_email": f"{TAG}-ok1@example.com",
                          "customer_name": big_name})
        rec("oversize.name-10kb", "422", f"http={r.status}", "PASS" if r.status == 422 else ("BLOCKER" if r.status >= 500 else "MINOR"))
        r = post_booking({**base_booking, "customer_email": big_email})
        rec("oversize.email-300", "422", f"http={r.status}", "PASS" if r.status == 422 else ("BLOCKER" if r.status >= 500 else "MINOR"))
        r = post_booking({**base_booking, "customer_email": f"{TAG}-ok3@example.com", "notes": big_notes})
        rec("oversize.notes-5kb", "422", f"http={r.status}", "PASS" if r.status == 422 else ("BLOCKER" if r.status >= 500 else "MINOR"))

        # ============ PROBE 5a: guest status machine ============
        rb = post_booking({**base_booking, "customer_email": f"{TAG}-sm@example.com",
                           "customer_name": "RT1 SM"})
        tok = None
        if rb.status in (200, 201):
            try:
                tok = rb.json().get("token") or rb.json().get("id")
            except Exception:
                pass
        rec("statemachine.guest-booking", "201 + token", f"http={rb.status} tok={tok}", "PASS" if tok else "MAJOR", body_snip(rb, 120))
        if tok:
            rc = gctx.request.post(f"{BASE}/bookings/{tok}/cancel", headers={"X-CSRF-Token": guest_csrf or "", "Accept": "application/json"})
            rec("statemachine.guest-cancel", "200 cancelled", f"http={rc.status} {body_snip(rc,120)}",
                "PASS" if rc.status == 200 else "MAJOR")
            rcf = gctx.request.get(f"{BASE}/bookings/{tok}/confirm")
            rec("statemachine.confirm-after-cancel", "409", f"http={rcf.status} {body_snip(rcf,140)}",
                "PASS" if rcf.status == 409 else "BLOCKER")
            rco = gctx.request.post(f"{BASE}/bookings/{tok}/checkout", data="{}", headers={
                "X-CSRF-Token": guest_csrf or "", "Content-Type": "application/json", "Accept": "application/json"})
            rec("statemachine.checkout-cancelled", "422", f"http={rco.status} {body_snip(rco,140)}",
                "PASS" if rco.status == 422 else "BLOCKER")
            # verify still cancelled
            rview = gctx.request.get(f"{BASE}/bookings/{tok}")
            rec("statemachine.still-cancelled", "view shows cancelled", f"http={rview.status} {'cancelled' in rview.text().lower()}",
                "PASS" if "cancelled" in rview.text().lower() else "MAJOR")
        else:
            rec("statemachine.*", "skipped", "no booking token", "SKIP")

        # ============ PROBE 6+7+5b: admin reservation lifecycle ============
        if tbl_small:
            sid, cap = tbl_small
            ra = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations", {
                "table_ids": [sid], "party_size": 2, "start_at_utc": FUTURE,
                "customer_email": f"{TAG}-adminres@example.com", "notes": TAG,
            }, admin_csrf)
            rid = None
            try:
                rid = ra.json().get("id")
            except Exception:
                pass
            rec("admin.create-reservation", "201/redirect no 500", f"http={ra.status} rid={rid} {body_snip(ra,140)}",
                "PASS" if ra.status in (200, 201, 302) else ("BLOCKER" if ra.status >= 500 else "MINOR"))

            # phantom commits: zone + table create
            rz = jpost(actx, f"{BASE}/admin/restaurants/{own}/zones", {
                "name": TAG + "-zone", "capacity": 8}, admin_csrf)
            zid = None
            try:
                zid = rz.json().get("id")
            except Exception:
                pass
            rec("admin.create-zone", "201 no 500", f"http={rz.status} zid={zid} {body_snip(rz,140)}",
                "PASS" if rz.status in (200, 201, 302) else ("BLOCKER" if rz.status >= 500 else "MINOR"))
            rt2 = jpost(actx, f"{BASE}/admin/restaurants/{own}/tables", {
                "label": TAG + "-tbl", "capacity": 4, "zone_id": zid, "x_coord": 5, "y_coord": 5}, admin_csrf)
            rec("admin.create-table", "201 no 500", f"http={rt2.status} {body_snip(rt2,160)}",
                "PASS" if rt2.status in (200, 201, 302) else ("BLOCKER" if rt2.status >= 500 else "MINOR"))
            tid2 = None
            try:
                tid2 = rt2.json().get("id")
            except Exception:
                pass

            if rid:
                # garbage update
                ru = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/update", {
                    "status": "garbage", "party_size": -7, "notes": "x"}, admin_csrf)
                rec("admin.update-garbage", "422", f"http={ru.status} {body_snip(ru,140)}",
                    "PASS" if ru.status == 422 else "BLOCKER")
                # cancel then confirm
                rcan = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/cancel", {}, admin_csrf)
                rec("admin.cancel-res", "200/302", f"http={rcan.status} {body_snip(rcan,120)}",
                    "PASS" if rcan.status in (200, 302) else "MAJOR")
                rconf = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/confirm", {}, admin_csrf)
                rec("admin.confirm-after-cancel", "422", f"http={rconf.status} {body_snip(rconf,140)}",
                    "PASS" if rconf.status == 422 else "BLOCKER")
                # cleanup: leave cancelled (already terminal)
            else:
                rec("admin.*", "skipped", "reservation create failed", "SKIP")
        else:
            rec("admin.*", "skipped", "no tables", "SKIP")

        # ============ PROBE 8: waitlist race ============
        wl_rest = pub
        # get guest session cookie + csrf for raw threads
        cookies = gctx.cookies(BASE)
        cookie_hdr = "; ".join(f"{c['name']}={c['value']}" for c in cookies)
        def wl_join(i):
            email = f"{TAG}-wl{i}@example.com"
            payload = json.dumps({"customer_email": email, "party_size": 2}).encode()
            req = UrlReq(f"{BASE}/waitlist/{wl_rest}/join?format=json", data=payload, method="POST",
                         headers={"Content-Type": "application/json", "Accept": "application/json",
                                  "Cookie": cookie_hdr, "X-CSRF-Token": guest_csrf or ""})
            try:
                with urlopen(req, timeout=30) as resp:
                    return resp.status, json.loads(resp.read().decode())
            except HTTPError as e:
                try:
                    return e.code, json.loads(e.read().decode())
                except Exception:
                    return e.code, {}
            except Exception as e:
                return -1, {"err": str(e)}
        with ThreadPoolExecutor(max_workers=6) as ex:
            wl_results = list(ex.map(wl_join, range(6)))
        positions = []
        entry_ids = []
        codes = []
        for st, js in wl_results:
            codes.append(st)
            if isinstance(js, dict):
                if js.get("position"):
                    positions.append(js["position"])
                if js.get("id"):
                    entry_ids.append(js["id"])
        uniq = len(set(positions)) == len(positions) and len(positions) == 6
        rec("waitlist.race-6", "6x201 unique positions", f"codes={codes} positions={sorted(positions)}",
            "PASS" if uniq and all(c == 201 for c in codes) else ("MAJOR" if len(set(positions)) != len(positions) else "MINOR"))
        # cleanup waitlist entries
        for eid in entry_ids:
            try:
                req = UrlReq(f"{BASE}/waitlist/{eid}/cancel", data=b"{}", method="POST",
                             headers={"Content-Type": "application/json", "Accept": "application/json",
                                      "Cookie": cookie_hdr, "X-CSRF-Token": guest_csrf or ""})
                urlopen(req, timeout=15)
            except Exception:
                pass

        # ============ PROBE 9: throttle (<=8 attempts) ============
        tctx = browser.new_context()
        tpage = tctx.new_page()
        tcsrf = get_csrf(tpage, "/login")
        fake = f"{TAG}-throttle@example.com"
        codes = []
        for i in range(5):
            rr = tctx.request.post(f"{BASE}/login", form={
                "email": fake, "password": "WrongPass123!", "_csrf": tcsrf or ""}, max_redirects=0)
            codes.append(rr.status)
            bodyl = rr.text().lower()
            if "too many" in bodyl:
                break
        rec("throttle.fake-email", "429 within <=5 fails", f"codes={codes}",
            "PASS" if 429 in codes else ("MINOR" if max(codes) < 500 else "MAJOR"))
        tctx.close()

        browser.close()

    # ---------- report ----------
    p_ = sum(1 for r in RESULTS if r[3] == "PASS")
    f_ = sum(1 for r in RESULTS if r[3] in ("BLOCKER", "MAJOR", "MINOR"))
    s_ = sum(1 for r in RESULTS if r[3] == "SKIP")
    n_ = sum(1 for r in RESULTS if r[3] == "NIT")
    print(f"\nTOTALS: PASS={p_} FAIL={f_} SKIP={s_} NIT={n_} checks={len(RESULTS)}")
    with open("dev/e2e/pw/rt1_report.md", "w") as fh:
        fh.write(f"# RT1 Wave-2 Regression Report — {TAG}\n\n")
        fh.write(f"BASE={BASE} date={time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        fh.write("| # | Check | Expected | Actual | Severity | Note |\n|---|-------|----------|--------|----------|------|\n")
        for i, (name, exp, act, sev, note) in enumerate(RESULTS, 1):
            act_s = str(act).replace("|", "\\|")[:220]
            fh.write(f"| {i} | {name} | {exp} | {act_s} | {sev} | {note} |\n")
        fh.write(f"\n## Totals\nPASS={p_} FAIL={f_} SKIP={s_} NIT={n_} total={len(RESULTS)}\n")

if __name__ == "__main__":
    main()
