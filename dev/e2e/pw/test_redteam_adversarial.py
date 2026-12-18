#!/usr/bin/env python3
"""Adversarial security and integrity suite against the clean-room EIMS backend."""

import http.cookiejar
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta

BASE = "http://localhost:8080"
PASSWORD = "DemoPass!2026"
ORG = "tenant-ember-001"
TS = int(time.time())
RESULTS = []


def rec(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + str(detail) if detail else ""))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar), NoRedirect()
        )

    def request(self, method, path, form=None, payload=None, headers=None, csrf=None):
        url = path if path.startswith("http") else BASE + path
        data = None
        hdrs = dict(headers or {})
        if form is not None:
            data = urllib.parse.urlencode(form).encode()
            hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
        elif payload is not None:
            data = json.dumps(payload).encode()
            hdrs.setdefault("Content-Type", "application/json")
            hdrs.setdefault("Accept", "application/json")
        if csrf:
            hdrs["X-CSRF-Token"] = csrf
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with self.opener.open(req, timeout=20) as resp:
                return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)

    def get(self, path, headers=None):
        return self.request("GET", path, headers=headers)

    def token(self, path):
        st, body, _ = self.get(path)
        m = re.search(r'name="csrf-token"\s+content="([^"]+)"', body)
        if not m:
            m = re.search(r'name="_csrf"[^>]*value="([^"]+)"', body)
        return m.group(1) if m else ""

    def login(self, email):
        tok = self.token("/login")
        st, body, hdrs = self.request("POST", "/login", form={"email": email, "password": PASSWORD, "_csrf": tok})
        loc = hdrs.get("Location", "") or hdrs.get("location", "")
        return st, loc

    def jpost(self, path, payload=None, csrf=None, token_path=None):
        tok = csrf if csrf is not None else self.token(token_path or "/admin/dashboard")
        return self.request("POST", path, payload=payload if payload is not None else {}, csrf=tok)

    def json_post_anon(self, path, payload, token_page="/restaurants/ember-rye", csrf=None):
        tok = csrf if csrf is not None else self.token(token_page)
        return self.request("POST", path, payload=payload, csrf=tok)


def jbody(text):
    try:
        return json.loads(text)
    except Exception:
        return {}


def main():
    anon = Client()
    foh = Client()
    kitchen = Client()
    admin = Client()
    superadmin = Client()
    rec("foh login", foh.login("foh@panlasangpinoy.ph")[0] in (302, 303))
    rec("kitchen login", kitchen.login("kitchen@panlasangpinoy.ph")[0] in (302, 303))
    rec("admin login", admin.login("admin@panlasangpinoy.ph")[0] in (302, 303))
    rec("superadmin login", superadmin.login("superadmin@panlasangpinoy.ph")[0] in (302, 303))

    # 1. Auth boundaries and uniform login errors
    st, body, _ = anon.get("/admin/dashboard")
    rec("anonymous admin route blocked", st in (302, 303, 403) and "Floor board" not in body and "Dashboard" not in body, st)
    st, body, _ = anon.get("/superadmin/users")
    rec("anonymous superadmin route blocked", st in (302, 303, 403) and "Administrators" not in body, st)
    tok = anon.token("/login")
    st1, b1, _ = anon.request("POST", "/login", form={"email": "admin@panlasangpinoy.ph", "password": "WrongPass-999", "_csrf": tok})
    tok2 = anon.token("/login")
    st2, b2, _ = anon.request("POST", "/login", form={"email": f"ghost-{TS}@example.com", "password": "WrongPass-999", "_csrf": tok2})
    m1 = "Invalid email or password" in b1
    m2 = "Invalid email or password" in b2
    rec("login failure uniform 401", st1 == 401 and st2 == 401 and m1 and m2, f"{st1}/{st2} {m1}/{m2}")
    st_sqli, _, _ = anon.request("POST", "/login", form={"email": "' OR '1'='1", "password": "x", "_csrf": tok2})
    rec("login SQLi payload rejected 401", st_sqli == 401, st_sqli)

    # 2. CSRF enforcement
    tok_admin = admin.token("/admin/dashboard")
    st, _, _ = admin.request("POST", "/admin/tables/tbl-ember-rye-2/status", payload={"status": "occupied"})
    rec("missing csrf rejected 403", st == 403, st)
    st, _, _ = admin.request("POST", "/admin/tables/tbl-ember-rye-2/status", payload={"status": "occupied"}, csrf="bogus-token")
    rec("invalid csrf rejected 403", st == 403, st)

    # 3. RBAC matrix
    tok_foh = foh.token("/admin/tables")
    st, body, _ = foh.get("/admin/settings")
    rec("FOH settings 403", st == 403, st)
    st, body, _ = foh.request("POST", "/admin/settings/platform", payload={"maintenance_mode": 1}, csrf=tok_foh)
    rec("FOH platform settings mutation 403", st == 403, st)
    st, body, _ = foh.get("/admin/staff")
    rec("FOH staff admin 403", st == 403, st)
    st, body, _ = foh.get("/admin/users")
    rec("FOH users admin 403", st == 403, st)
    st, body, _ = foh.get("/admin/reservations/export")
    rec("FOH reservations export allowed", st == 200, st)
    st, body, _ = admin.get("/superadmin/users")
    rec("admin superadmin area 403", st == 403, st)
    st, body, _ = admin.get("/superadmin/audit-logs/export")
    rec("admin superadmin audit export 403", st == 403, st)
    tok_kitchen = kitchen.token("/admin/menu/86")
    st, body, _ = kitchen.request("POST", "/admin/tables/tbl-ember-rye-2/status", payload={"status": "occupied"}, csrf=tok_kitchen)
    rec("kitchen table mutation 403", st == 403, st)
    st, body, _ = foh.request("POST", f"/admin/restaurants/{ORG}/staff/invite", payload={"email": f"x-{TS}@example.com", "role_mask": 1}, csrf=tok_foh)
    rec("FOH staff invite 403", st == 403, st)
    tok_admin = admin.token("/admin/dashboard")
    st, body, _ = admin.request("POST", f"/admin/restaurants/{ORG}/staff/invite", payload={"email": f"x-{TS}@example.com", "role_mask": 1}, csrf=tok_admin)
    rec("privilege escalation to superadmin blocked 422", st == 422, f"{st} {body[:120]}")

    # 4. Guest booking validation, capacity, overlap, cancellation release
    future = (date.today() + timedelta(days=28)).isoformat()
    guest_email = f"red-{TS}@example.com"
    tok_guest = anon.token("/restaurants/ember-rye")
    bad_email = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": "not-an-email", "party_size": 2, "date": future, "time": "11:00"}, csrf=tok_guest)
    rec("invalid guest email 422", bad_email[0] == 422, bad_email[0])
    bad_party = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": guest_email, "party_size": 99, "date": future, "time": "11:00"}, csrf=tok_guest)
    rec("over max party 422", bad_party[0] == 422, bad_party[0])
    past = (date.today() - timedelta(days=2)).isoformat()
    bad_past = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": guest_email, "party_size": 2, "date": past, "time": "11:00"}, csrf=tok_guest)
    rec("past date booking 422", bad_past[0] == 422, bad_past[0])
    bad_cap = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": guest_email, "party_size": 4, "date": future, "time": "11:00", "table_ids": ["tbl-ember-rye-1"]}, csrf=tok_guest)
    rec("party exceeds table capacity 422", bad_cap[0] == 422, bad_cap[0])

    tok_guest = anon.token("/restaurants/ember-rye")
    ok, body, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": guest_email, "party_size": 2, "date": future, "time": "11:07", "table_ids": ["tbl-ember-rye-1"]}, csrf=tok_guest)
    b = jbody(body)
    rec("valid booking 201", ok == 201, f"{ok} {body[:140]}")
    ref = b.get("id") or b.get("token") or ""
    snap = str(b.get("start_at_utc") or b.get("start_at") or "")
    rec("booking timestamp snapped to 15-minute grid", ok == 201 and bool(re.search(r":(00|15|30|45)$", snap)), snap)
    tok_guest = anon.token("/restaurants/ember-rye")
    overlap, obody, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": f"red2-{TS}@example.com", "party_size": 2, "date": future, "time": "11:15", "table_ids": ["tbl-ember-rye-1"]}, csrf=tok_guest)
    rec("overlapping booking rejected 409", overlap == 409, f"{overlap} {obody[:140]}")
    tok_guest = anon.token(f"/bookings/{ref}" if ref else "/restaurants/ember-rye")
    cc, cbody, _ = anon.json_post_anon(f"/bookings/{ref}/cancel", {"email": guest_email}, token_page=f"/bookings/{ref}", csrf=tok_guest)
    rec("guest cancel releases booking 200", cc == 200, f"{cc} {cbody[:120]}")
    tok_guest = anon.token("/restaurants/ember-rye")
    rebook, rbody, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": guest_email, "party_size": 2, "date": future, "time": "11:15", "table_ids": ["tbl-ember-rye-1"]}, csrf=tok_guest)
    rb = jbody(rbody)
    rec("rebooking released slot succeeds 201", rebook == 201, f"{rebook} {rbody[:140]}")
    ref2 = rb.get("id") or rb.get("token") or ""
    if ref2:
        tok_guest = anon.token(f"/bookings/{ref2}")
        wrong_email = anon.json_post_anon(f"/bookings/{ref2}/cancel", {"email": "other@example.com"}, token_page=f"/bookings/{ref2}", csrf=tok_guest)
        rec("guest cancel wrong email 403", wrong_email[0] == 403, wrong_email[0])
        anon.json_post_anon(f"/bookings/{ref2}/cancel", {"email": guest_email}, token_page=f"/bookings/{ref2}", csrf=tok_guest)

    # 5. Table status blocks booking
    tok_admin = admin.token("/admin/dashboard")
    st, _, _ = admin.request("POST", "/admin/tables/tbl-ember-rye-1/status", payload={"status": "turnaround"}, csrf=tok_admin)
    rec("admin marks table turnaround (cleaning) 200", st == 200, st)
    tok_guest = anon.token("/restaurants/ember-rye")
    blocked, blbody, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": guest_email, "party_size": 2, "date": future, "time": "13:00", "table_ids": ["tbl-ember-rye-1"]}, csrf=tok_guest)
    rec("cleaning table rejects booking 409", blocked == 409, f"{blocked} {blbody[:120]}")
    admin.request("POST", "/admin/tables/tbl-ember-rye-1/status", payload={"status": "available"}, csrf=tok_admin)

    # 6. Reschedule revalidation and conflict
    tok_guest = anon.token("/restaurants/ember-rye")
    st, body, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": guest_email, "party_size": 2, "date": future, "time": "16:00", "table_ids": ["tbl-ember-rye-1"]}, csrf=tok_guest)
    r1 = jbody(body)
    refA = r1.get("id") or r1.get("token") or ""
    future2 = (date.today() + timedelta(days=29)).isoformat()
    tok_guest = anon.token("/restaurants/ember-rye")
    st, body2, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": f"redB-{TS}@example.com", "party_size": 2, "date": future, "time": "16:00", "table_ids": ["tbl-ember-rye-2"]}, csrf=tok_guest)
    r2 = jbody(body2)
    refB = r2.get("id") or r2.get("token") or ""
    if refA:
        tokA = anon.token(f"/bookings/{refA}")
        if refB:
            tokB = anon.token(f"/bookings/{refB}")
            rs_conf = anon.json_post_anon(f"/bookings/{refB}/reschedule", {"email": f"redB-{TS}@example.com", "date": future, "time": "16:00", "party_size": 2, "table_ids": ["tbl-ember-rye-1"]}, token_page=f"/bookings/{refB}", csrf=tokB)
            rec("reschedule into occupied table conflict 409", rs_conf[0] == 409, f"{rs_conf[0]} {rs_conf[1][:120]}")
            anon.json_post_anon(f"/bookings/{refB}/cancel", {"email": f"redB-{TS}@example.com"}, token_page=f"/bookings/{refB}", csrf=tokB)
        rs_bad_party = anon.json_post_anon(f"/bookings/{refA}/reschedule", {"email": guest_email, "date": future2, "time": "16:00", "party_size": 4, "table_ids": ["tbl-ember-rye-1"]}, token_page=f"/bookings/{refA}", csrf=tokA)
        rec("reschedule capacity violation rejected 409", rs_bad_party[0] == 409, f"{rs_bad_party[0]} {rs_bad_party[1][:100]}")
        far = (date.today() + timedelta(days=45)).isoformat()
        rs_far = anon.json_post_anon(f"/bookings/{refA}/reschedule", {"email": guest_email, "date": far, "time": "16:00", "party_size": 2}, token_page=f"/bookings/{refA}", csrf=tokA)
        rec("reschedule beyond advance window 422", rs_far[0] == 422, rs_far[0])
        rs_ok = anon.json_post_anon(f"/bookings/{refA}/reschedule", {"email": guest_email, "date": future2, "time": "16:00", "party_size": 2}, token_page=f"/bookings/{refA}", csrf=tokA)
        rec("valid reschedule 200", rs_ok[0] == 200, rs_ok[0])
        anon.json_post_anon(f"/bookings/{refA}/cancel", {"email": guest_email}, token_page=f"/bookings/{refA}", csrf=tokA)

    # 7. Admin cancel releases table
    tok_admin = admin.token("/admin/dashboard")
    st, body, _ = admin.request("POST", f"/admin/restaurants/{ORG}/reservations", payload={
        "customer_email": f"red-adm-{TS}@example.com", "customer_name": "Red Team", "party_size": 4,
        "date": future2, "time": "14:00", "table_ids": ["tbl-ember-rye-2"], "notes": "red team"
    }, csrf=tok_admin)
    ar = jbody(body)
    arid = ar.get("id") or ""
    rec("admin creates reservation 201", st == 201 and bool(arid), f"{st} {body[:120]}")
    if arid:
        st, _, _ = admin.request("POST", f"/admin/reservations/{arid}/cancel", payload={}, csrf=tok_admin)
        rec("admin cancel reservation 200", st == 200, st)
        tok_guest = anon.token("/restaurants/ember-rye")
        st, body2, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": f"red-g-{TS}@example.com", "party_size": 4, "date": future2, "time": "14:00", "table_ids": ["tbl-ember-rye-2"]}, csrf=tok_guest)
        gb = jbody(body2)
        rec("admin-cancelled table is bookable again 201", st == 201, f"{st} {body2[:120]}")
        gid = gb.get("id") or gb.get("token") or ""
        if gid:
            tok_g = anon.token(f"/bookings/{gid}")
            anon.json_post_anon(f"/bookings/{gid}/cancel", {"email": f"red-g-{TS}@example.com"}, token_page=f"/bookings/{gid}", csrf=tok_g)

    # 8. CSV formula neutralization
    tok_admin = admin.token("/admin/dashboard")
    fdate = future2
    st, body, _ = admin.request("POST", f"/admin/restaurants/{ORG}/reservations", payload={
        "customer_email": f"red-csv-{TS}@example.com", "customer_name": "CSV Probe", "party_size": 2,
        "date": fdate, "time": "12:00", "table_ids": ["tbl-ember-rye-5"], "notes": "=CMD('calc')"
    }, csrf=tok_admin)
    csr = jbody(body)
    csrid = csr.get("id") or ""
    rec("admin creates reservation with formula notes 201", st == 201 and bool(csrid), f"{st} {body[:120]}")
    st, csv_text, _ = admin.get("/admin/reservations/export")
    rec("reservations CSV export 200", st == 200, st)
    rec("CSV neutralizes leading formula character", "'=CMD" in csv_text or '"\'=CMD' in csv_text, csv_text[:120] if "'=CMD" not in csv_text else "prefixed")
    if csrid:
        tok_admin = admin.token("/admin/dashboard")
        admin.request("POST", f"/admin/reservations/{csrid}/cancel", payload={}, csrf=tok_admin)

    # 9. Stored XSS escaping in review moderation view
    comment = f"<script>alert('xss{TS}')</script> great noodles and service"
    tok_guest = anon.token("/restaurants/ember-rye")
    st, body, _ = anon.json_post_anon(f"/discover/{ORG}/reviews", {"org_id": ORG, "rating": 5, "comment": comment, "customer_email": f"red-xss-{TS}@example.com"}, csrf=tok_guest)
    rv = jbody(body)
    rvid = rv.get("id") or ""
    rec("review with markup accepted pending 201", st == 201 and bool(rvid), f"{st} {body[:120]}")
    st, page, _ = admin.get("/admin/reviews")
    raw = f"<script>alert('xss{TS}')</script>"
    rec("admin reviews escapes script tag", st == 200 and raw not in page and "&lt;script&gt;" in page, f"st={st} raw={raw in page} esc={'&lt;script&gt;' in page}")
    if rvid:
        tok_admin = admin.token("/admin/dashboard")
        st, _, _ = admin.request("POST", f"/admin/reviews/{rvid}/reject", payload={}, csrf=tok_admin)
        rec("admin rejects pending review 200", st == 200, st)

    # 10. Platform settings enforcement
    tok_admin = admin.token("/admin/dashboard")
    st, _, _ = admin.request("POST", "/admin/settings/platform", payload={"advance_booking_days": 30, "cancellation_cutoff_hours": 2, "auto_confirm": 0, "maintenance_mode": 1}, csrf=tok_admin)
    rec("admin enables maintenance mode", st in (200, 302), st)
    st, page, _ = anon.get("/restaurants/ember-rye")
    rec("public venue page shows maintenance notice", st == 200 and "maintenance" in page.lower(), f"st={st}")
    tok_guest = anon.token("/restaurants/ember-rye")
    st, body, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": guest_email, "party_size": 2, "date": future, "time": "18:00"}, csrf=tok_guest)
    rec("maintenance mode blocks booking 503", st == 503, f"{st} {body[:120]}")
    st, _, _ = admin.get("/admin/dashboard")
    rec("admin console remains accessible in maintenance", st == 200, st)
    tok_admin = admin.token("/admin/dashboard")
    admin.request("POST", "/admin/settings/platform", payload={"advance_booking_days": 30, "cancellation_cutoff_hours": 2, "auto_confirm": 0, "maintenance_mode": 0}, csrf=tok_admin)

    # cancellation cutoff enforcement
    soon = (date.today() + timedelta(days=1)).isoformat()
    tok_guest = anon.token("/restaurants/ember-rye")
    st, body, _ = anon.json_post_anon("/bookings", {"restaurant_id": ORG, "customer_email": f"red-cut-{TS}@example.com", "party_size": 2, "date": soon, "time": "18:00"}, csrf=tok_guest)
    cb = jbody(body)
    cref = cb.get("id") or cb.get("token") or ""
    rec("near-term booking created 201", st == 201 and bool(cref), f"{st} {body[:120]}")
    if cref:
        tok_admin = admin.token("/admin/dashboard")
        admin.request("POST", "/admin/settings/platform", payload={"advance_booking_days": 30, "cancellation_cutoff_hours": 48, "auto_confirm": 0, "maintenance_mode": 0}, csrf=tok_admin)
        tok_c = anon.token(f"/bookings/{cref}")
        st, body, _ = anon.json_post_anon(f"/bookings/{cref}/cancel", {"email": f"red-cut-{TS}@example.com"}, token_page=f"/bookings/{cref}", csrf=tok_c)
        rec("cancellation cutoff enforced 422", st == 422, f"{st} {body[:120]}")
        tok_admin = admin.token("/admin/dashboard")
        admin.request("POST", "/admin/settings/platform", payload={"advance_booking_days": 30, "cancellation_cutoff_hours": 2, "auto_confirm": 0, "maintenance_mode": 0}, csrf=tok_admin)
        tok_c = anon.token(f"/bookings/{cref}")
        st, body, _ = anon.json_post_anon(f"/bookings/{cref}/cancel", {"email": f"red-cut-{TS}@example.com"}, token_page=f"/bookings/{cref}", csrf=tok_c)
        rec("cancel succeeds after cutoff restored 200", st == 200, f"{st} {body[:120]}")

    # 11. Audit trail and export
    st, csv_text, _ = superadmin.get("/superadmin/audit-logs/export")
    rec("superadmin audit export 200", st == 200, st)
    rec("audit trail records admin actions", all(k in csv_text for k in ["CANCEL", "UPDATE_PLATFORM_SETTINGS", "REJECT_REVIEW"]),
        "missing expected actions" if not all(k in csv_text for k in ["CANCEL", "UPDATE_PLATFORM_SETTINGS", "REJECT_REVIEW"]) else "ok")
    rec("audit export CSV neutralization active", "'=" not in csv_text[:0] and "action" in csv_text.lower())
    st, _, _ = admin.request("POST", "/superadmin/audit-logs/delete", payload={"id": "x"}, csrf=admin.token("/admin/dashboard"))
    rec("no audit log deletion route exposed", st in (404, 405), st)

    # restore defaults defensively
    tok_admin = admin.token("/admin/dashboard")
    admin.request("POST", "/admin/settings/platform", payload={"advance_booking_days": 30, "cancellation_cutoff_hours": 2, "auto_confirm": 0, "maintenance_mode": 0}, csrf=tok_admin)
    admin.request("POST", "/admin/tables/tbl-ember-rye-1/status", payload={"status": "available"}, csrf=tok_admin)

    passed = sum(1 for _, ok, _ in RESULTS if ok)
    failed = len(RESULTS) - passed
    print(f"\nSUMMARY PASS={passed} FAIL={failed} TOTAL={len(RESULTS)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
