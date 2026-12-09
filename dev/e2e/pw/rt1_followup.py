#!/usr/bin/env python3
"""RT1 follow-up: own-tenant admin lifecycle, floor-plan flag tenants, nested-array 500 repro, throttle tail."""
import json, time
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
TS = int(time.time())
TAG = f"e2e-rt1f-{TS}"
SHOTS = "dev/e2e/pw/shots/rt1"
RESULTS = []

def rec(name, expected, actual, sev="PASS", note=""):
    RESULTS.append((name, expected, actual, sev, note))
    print(f"[{sev}] {name}: expected={expected} actual={actual} {note}", flush=True)

def get_csrf(page, url):
    page.goto(BASE + url, wait_until="domcontentloaded")
    return page.evaluate("""() => {
        const m = document.querySelector('meta[name="csrf-token"]');
        if (m) return m.content;
        const i = document.querySelector('input[name="_csrf"]');
        return i ? i.value : null;
    }""")

def login(browser, email):
    ctx = browser.new_context()
    page = ctx.new_page()
    csrf = get_csrf(page, "/login")
    r = ctx.request.post(f"{BASE}/login", form={"email": email, "password": "Password123!", "_csrf": csrf or ""}, max_redirects=0)
    return ctx, page, r.status

def jpost(ctx, url, payload, csrf):
    return ctx.request.post(url, data=json.dumps(payload), headers={
        "X-CSRF-Token": csrf or "", "Content-Type": "application/json", "Accept": "application/json"})

def jget(ctx, url):
    return ctx.request.get(url, headers={"Accept": "application/json"})

def snip(r, n=180):
    try:
        return r.text()[:n].replace("\n", " ")
    except Exception:
        return "<nobody>"

def main():
    import os
    os.makedirs(SHOTS, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        gctx = browser.new_context(); gpage = gctx.new_page()
        guest_csrf = get_csrf(gpage, "/login")
        sctx, spage, _ = login(browser, "superadmin@cvsu.edu.ph")
        actx, apage, _ = login(browser, "admin@cvsu.edu.ph")
        admin_csrf = get_csrf(apage, "/admin/reservations/create")
        super_csrf = get_csrf(spage, "/superadmin/dashboard")
        own = "tenant-cvsu-main-001"
        FUTURE = "2027-04-12T19:00:00Z"

        # own-tenant tables for admin
        rt = jget(actx, f"{BASE}/admin/restaurants/{own}/tables")
        own_tables = []
        try:
            tj = rt.json()
            for t in (tj.get("tables") or tj.get("data") or []):
                if isinstance(t, dict) and t.get("id"):
                    own_tables.append((t["id"], int(t.get("capacity") or 0)))
        except Exception:
            pass
        print("own tables:", own_tables[:10], "http", rt.status, snip(rt, 120), flush=True)
        sid = own_tables[0][0] if own_tables else None
        scap = own_tables[0][1] if own_tables else 0

        # ---- nested-array 500 repro (guest) ----
        pub = "tenant-kokoks-003"
        r = jpost(gctx, f"{BASE}/bookings", {
            "org_id": pub, "customer_email": f"{TAG}-nest@example.com",
            "customer_name": "RT1", "party_size": 2, "start_at_utc": FUTURE,
            "table_ids": [["tbl-kok-04"]]}, guest_csrf)
        rec("repro.nested-array-500", "422 clean", f"http={r.status} {snip(r)}",
            "BLOCKER" if r.status >= 500 else "PASS")
        # deeper nesting + mixed
        r = jpost(gctx, f"{BASE}/bookings", {
            "org_id": pub, "customer_email": f"{TAG}-nest2@example.com",
            "customer_name": "RT1", "party_size": 2, "start_at_utc": FUTURE,
            "table_ids": [{"x": "tbl-kok-04"}]}, guest_csrf)
        rec("repro.array-of-objects", "422/201 clean", f"http={r.status} {snip(r)}",
            "BLOCKER" if r.status >= 500 else "PASS")
        # admin-side nested table_ids
        if sid:
            ra = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations", {
                "table_ids": [[sid]], "party_size": 2, "start_at_utc": FUTURE,
                "customer_email": f"{TAG}-adm@example.com"}, admin_csrf)
            rec("repro.admin-nested-tableids", "422 clean", f"http={ra.status} {snip(ra)}",
                "BLOCKER" if ra.status >= 500 else "PASS")

        # ---- admin reservation lifecycle on OWN tenant ----
        rid = None
        if sid:
            ra = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations", {
                "table_ids": [sid], "party_size": min(2, scap), "start_at_utc": FUTURE,
                "customer_email": f"{TAG}-adminres@example.com", "notes": TAG}, admin_csrf)
            try:
                rid = ra.json().get("id")
            except Exception:
                pass
            rec("admin.create-reservation-own", "201 no 500", f"http={ra.status} rid={rid} {snip(ra)}",
                "PASS" if ra.status in (200, 201, 302) else ("BLOCKER" if ra.status >= 500 else "MINOR"))
        else:
            rec("admin.create-reservation-own", "skipped", "no own tables (floor-plan flag?)", "SKIP")

        if rid:
            ru = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/update", {
                "status": "garbage", "party_size": -7, "notes": "x"}, admin_csrf)
            rec("admin.update-garbage", "422", f"http={ru.status} {snip(ru)}",
                "PASS" if ru.status == 422 else "BLOCKER")
            # also party_size=-7 alone (valid status path?) and status=garbage alone
            ru2 = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/update", {
                "party_size": -7}, admin_csrf)
            rec("admin.update-neg-party", "422", f"http={ru2.status} {snip(ru2)}",
                "PASS" if ru2.status == 422 else "BLOCKER")
            ru3 = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/update", {
                "status": "garbage"}, admin_csrf)
            rec("admin.update-bad-status", "422", f"http={ru3.status} {snip(ru3)}",
                "PASS" if ru3.status == 422 else "BLOCKER")
            # valid update sanity (no over-block): set notes only
            ru4 = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/update", {
                "notes": TAG + "-note"}, admin_csrf)
            rec("admin.update-valid", "200", f"http={ru4.status} {snip(ru4)}",
                "PASS" if ru4.status == 200 else "MINOR")
            rcan = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/cancel", {}, admin_csrf)
            rec("admin.cancel-res", "200/302", f"http={rcan.status} {snip(rcan)}",
                "PASS" if rcan.status in (200, 302) else "MAJOR")
            rconf = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/confirm", {}, admin_csrf)
            rec("admin.confirm-after-cancel", "422", f"http={rconf.status} {snip(rconf)}",
                "PASS" if rconf.status == 422 else "BLOCKER")
            # checkout on cancelled admin-side
            rco = jpost(actx, f"{BASE}/admin/restaurants/{own}/reservations/{rid}/checkout", {}, admin_csrf)
            rec("admin.checkout-cancelled", "422/4xx", f"http={rco.status} {snip(rco)}",
                "PASS" if 400 <= rco.status < 500 else "BLOCKER")

        # ---- phantom commits: zone/table via superadmin on KOKOKS (flag likely on) ----
        kok = "tenant-kokoks-003"
        rz = jpost(sctx, f"{BASE}/admin/restaurants/{kok}/zones", {"name": TAG + "-zone", "capacity": 8}, super_csrf)
        zid = None
        try:
            zid = rz.json().get("id")
        except Exception:
            pass
        rec("admin.create-zone-super-kokoks", "201 no 500", f"http={rz.status} zid={zid} {snip(rz)}",
            "PASS" if rz.status in (200, 201, 302) else ("BLOCKER" if rz.status >= 500 else "MINOR"))
        rt2 = jpost(sctx, f"{BASE}/admin/restaurants/{kok}/tables", {
            "label": TAG + "-tbl", "capacity": 4, "zone_id": zid, "x_coord": 9, "y_coord": 6}, super_csrf)
        rec("admin.create-table-super-kokoks", "201 no 500", f"http={rt2.status} {snip(rt2)}",
            "PASS" if rt2.status in (200, 201, 302) else ("BLOCKER" if rt2.status >= 500 else "MINOR"))
        # also via non-scoped routes /admin/zones, /admin/tables as admin (own tenant, flag off -> expect 403)
        rz2 = jpost(actx, f"{BASE}/admin/zones", {"name": TAG + "-zone2", "capacity": 8}, admin_csrf)
        rec("admin.create-zone-flat", "201 or clean deny", f"http={rz2.status} {snip(rz2)}",
            "PASS" if rz2.status in (200, 201, 302, 403, 422) else ("BLOCKER" if rz2.status >= 500 else "MINOR"))

        # ---- throttle tail: up to 3 more fails (total <=8) ----
        tctx = browser.new_context(); tpage = tctx.new_page()
        tcsrf = get_csrf(tpage, "/login")
        fake = f"e2e-rt1-{TS}-throttle@example.com"
        codes = []
        for i in range(3):
            rr = tctx.request.post(f"{BASE}/login", form={
                "email": fake, "password": "WrongPass123!", "_csrf": tcsrf or ""}, max_redirects=0)
            codes.append(rr.status)
            if "too many" in rr.text().lower():
                break
        rec("throttle.tail", "429 by attempt <=8", f"codes={codes}",
            "PASS" if 429 in codes else ("MINOR" if max(codes) < 500 else "MAJOR"))
        tctx.close()
        browser.close()

    p_ = sum(1 for r in RESULTS if r[3] == "PASS")
    f_ = sum(1 for r in RESULTS if r[3] in ("BLOCKER", "MAJOR", "MINOR"))
    s_ = sum(1 for r in RESULTS if r[3] == "SKIP")
    n_ = sum(1 for r in RESULTS if r[3] == "NIT")
    print(f"\nTOTALS: PASS={p_} FAIL={f_} SKIP={s_} NIT={n_} checks={len(RESULTS)}")
    with open("dev/e2e/pw/rt1_followup_results.md", "w") as fh:
        fh.write(f"# RT1 follow-up — {TAG}\n\n| Check | Expected | Actual | Severity | Note |\n|---|---|---|---|---|\n")
        for name, exp, act, sev, note in RESULTS:
            fh.write(f"| {name} | {exp} | {str(act).replace('|','/')[:200]} | {sev} | {note} |\n")
        fh.write(f"\nTOTALS: PASS={p_} FAIL={f_} SKIP={s_} NIT={n_}\n")

if __name__ == "__main__":
    main()
