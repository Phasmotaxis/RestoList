#!/usr/bin/env python3
"""R2 Red-Team: booking/reservation/waitlist/deposit/loyalty abuse & edge cases.

Target: http://localhost:8080 (EIMS Phasmotaxis). Uses stdlib urllib for API
calls (thread-safe for concurrency races) + Playwright for a few UI checks.
All created records are prefixed e2e-r2-<ts>; far-future dates used.
"""

import json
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
from datetime import datetime, timezone, timedelta

BASE = "http://localhost:8080"
TS = str(int(time.time()))
MARK = f"e2e-r2-{TS}"
SHOT_DIR = "dev/e2e/pw/shots/r2"
ORG = "tenant-kokoks-003"          # KOKOKS — featured, deposits+loyalty enabled
ORG2 = "tenant-dostres-004"        # Dos Tres — foreign tables for cross-tenant tests
TABLE_CAP2 = "tbl-kok-04"           # KOKOKS 2-top
TABLE_BIG = "tbl-kok-06"            # KOKOKS 8-top
FOREIGN_TABLE = "tbl-dt-01"         # Dos Tres table

RESULTS = []
RESULTS_LOCK = threading.Lock()


def record(name, expected, actual, severity, evidence=""):
    status = "PASS" if severity == "PASS" else "FAIL"
    with RESULTS_LOCK:
        RESULTS.append({
            "name": name, "expected": expected, "actual": actual,
            "severity": severity, "evidence": evidence, "status": status,
        })
        print(f"[{status}] {name}: expected={expected} actual={actual} [{severity}] {evidence}", flush=True)


def shot(page, name):
    import os
    os.makedirs(SHOT_DIR, exist_ok=True)
    path = f"{SHOT_DIR}/{name}.png"
    try:
        page.screenshot(path=path, full_page=True)
    except Exception as e:
        print("screenshot failed", e)
    return path


# ---------------------------------------------------------------- HTTP helper
class Session:
    """Cookie+CSRF session over urllib (no browser needed)."""

    def __init__(self):
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.csrf = self._fetch_csrf()

    def _fetch_csrf(self):
        for path in ("/admin/reservations", "/discover", "/login", "/"):
            try:
                _st, html = self.get(path, raw=True, html_only=True)
            except Exception:
                continue
            m = re.search(r'name="_csrf" value="([^"]+)"', html) or \
                re.search(r'csrf-token" content="([^"]+)"', html)
            if m:
                return m.group(1)
        return ""

    def get(self, path, raw=False, html_only=False):
        accept = "text/html" if html_only else "application/json, text/html"
        req = urllib.request.Request(BASE + path, headers={
            "Accept": accept,
            "User-Agent": "e2e-r2-redteam/1.0",
        })
        try:
            with self.op.open(req, timeout=30) as r:
                body = r.read().decode("utf-8", "replace")
                return (r.status, body) if raw else (r.status, _maybe_json(body))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            return (e.code, body) if raw else (e.code, _maybe_json(body))

    def post(self, path, data, extra_headers=None, as_json=False):
        headers = {
            "Accept": "application/json",
            "User-Agent": "e2e-r2-redteam/1.0",
            "X-CSRF-Token": self.csrf,
        }
        if as_json:
            headers["Content-Type"] = "application/json"
            body = json.dumps(data).encode()
        else:
            parts = []
            for k, v in data.items():
                if isinstance(v, (list, tuple)):
                    for item in v:
                        parts.append(f"{urllib.parse.quote(str(k))}[]={urllib.parse.quote(str(item))}")
                else:
                    parts.append(f"{urllib.parse.quote(str(k))}={urllib.parse.quote(str(v))}")
            parts.append(f"_csrf={urllib.parse.quote(self.csrf)}")
            body = "&".join(parts).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        if extra_headers:
            headers.update(extra_headers)
        req = urllib.request.Request(BASE + path, data=body, headers=headers, method="POST")
        try:
            with self.op.open(req, timeout=30) as r:
                return r.status, _maybe_json(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            return e.code, _maybe_json(e.read().decode("utf-8", "replace"))


def _maybe_json(body):
    try:
        return json.loads(body)
    except Exception:
        return body


def booking_payload(email, start, party=2, **kw):
    d = {
        "org_id": ORG,
        "customer_email": email,
        "party_size": str(party),
        "start_at_utc": start,
        "customer_name": kw.get("name", f"{MARK} Guest"),
        "customer_phone": kw.get("phone", "+639171234567"),
        "notes": kw.get("notes", ""),
    }
    if "table_ids" in kw:
        # PHP expects table_ids[] array
        d["table_ids"] = kw["table_ids"]
    return d


def post_booking(sess, email, start, party=2, table_ids=None, as_json=False, **kw):
    email = re.sub(r"[^A-Za-z0-9._%+\-@]", "-", email)
    data = booking_payload(email, start, party, **kw)
    if table_ids:
        data["table_ids"] = list(table_ids)
    else:
        data.pop("table_ids", None)
    return sess.post("/bookings", data, as_json=as_json)


def db(sql):
    out = subprocess.run(
        ["docker", "exec", "eims_db", "mysql", "-ueims_user", "-peims_password",
         "eims_db", "-N", "-e", sql],
        capture_output=True, text=True, timeout=30)
    return out.stdout.strip()


# ================================================================ 1. RACES
def test_double_booking_race():
    """Two simultaneous bookings, same org/slot/party forcing same table (party=8 -> only tbl-kok-06 cap 8)."""
    slots = ["2028-04-11 18:00:00", "2028-04-12 19:00:00", "2028-04-13 20:00:00"]
    for i, start in enumerate(slots):
        s1, s2 = Session(), Session()
        results = {}

        def go(tag, sess):
            results[tag] = post_booking(sess, f"{MARK}-race{i}-{tag}@example.com", start, party=8)

        t1 = threading.Thread(target=go, args=("A", s1))
        t2 = threading.Thread(target=go, args=("B", s2))
        t1.start(); t2.start(); t1.join(30); t2.join(30)
        codes = sorted([results.get("A", (-9, {}))[0], results.get("B", (-9, {}))[0]])
        bodies = [results.get("A", (0, {}))[1], results.get("B", (0, {}))[1]]
        n201 = sum(1 for c, _ in [(results['A'][0], 0), (results['B'][0], 0)] if c == 201)
        has500 = any(c == 500 or c == -1 for c, _ in [results['A'], results['B']])
        ok = (n201 == 1 and not has500)
        record(f"race.x2.slot{i}", "exactly one 201, other clean 4xx, no 500",
               f"codes={codes} bodies={[str(b)[:160] for b in bodies]}",
               "PASS" if ok else ("MAJOR" if has500 else "MAJOR"),
               f"slot={start}")
        # verify DB: count active reservations overlapping on kokoks that start
        cnt = db(f"SELECT COUNT(*) FROM reservations WHERE org_id='{ORG}' AND status IN ('pending','confirmed','seated') AND start_at='{start[:10]} {start[11:13]}:00:00'")
        # cleanup both (cancel any created)
        for tag in ("A", "B"):
            st, body = results.get(tag, (0, {}))
            if st == 201 and isinstance(body, dict) and body.get("id"):
                s = s1 if tag == "A" else s2
                s.post(f"/bookings/{body['id']}/cancel", {})


def test_concurrency_stress():
    """5 parallel submits, same slot, explicit same table -> exactly 1 success."""
    start = "2028-04-14 18:00:00"
    sessions = [Session() for _ in range(5)]
    barrier = threading.Barrier(5)
    out = [None] * 5

    def go(i):
        barrier.wait()
        out[i] = post_booking(sessions[i], f"{MARK}-stress{i}@example.com", start,
                              party=2, table_ids=[TABLE_CAP2], as_json=True)

    threads = [threading.Thread(target=go, args=(i,)) for i in range(5)]
    for t in threads: t.start()
    for t in threads: t.join(40)
    codes = [o[0] if o else -9 for o in out]
    n201 = codes.count(201)
    n500 = sum(1 for c in codes if c in (500, -1, -9))
    # verify only one reservation row exists for that slot+table
    rows = db(f"SELECT COUNT(*) FROM reservation_slots WHERE org_id='{ORG}' AND table_id='{TABLE_CAP2}' AND slot_start_utc LIKE '2028-04-14 18:%'")
    ok = (n201 == 1 and n500 == 0)
    record("race.x5.same-table", "1x201, 4x clean rejection, no 5xx",
           f"codes={codes} slot_rows={rows}", "PASS" if ok else "MAJOR",
           f"slot={start} table={TABLE_CAP2}")
    for i, o in enumerate(out):
        if o and o[0] == 201 and isinstance(o[1], dict) and o[1].get("id"):
            sessions[i].post(f"/bookings/{o[1]['id']}/cancel", {})


def test_same_email_race():
    """5 parallel bookings with the SAME brand-new email -> user INSERT race."""
    start = "2028-04-15 18:00:00"
    email = f"{MARK}-sameemail@example.com"
    sessions = [Session() for _ in range(5)]
    barrier = threading.Barrier(5)
    out = [None] * 5

    def go(i):
        barrier.wait()
        out[i] = post_booking(sessions[i], email, start, party=2,
                              table_ids=[f"tbl-kok-0{(i % 4) + 1}"])

    threads = [threading.Thread(target=go, args=(i,)) for i in range(5)]
    for t in threads: t.start()
    for t in threads: t.join(40)
    codes = [o[0] if o else -9 for o in out]
    bodies = [str(o[1])[:140] if o else "" for o in out]
    n500 = codes.count(500)
    record("race.same-new-email", "no 500s; duplicates handled cleanly",
           f"codes={codes} sample={bodies[:2]}",
           "PASS" if n500 == 0 else "MAJOR", f"email={email}")
    for i, o in enumerate(out):
        if o and o[0] == 201 and isinstance(o[1], dict) and o[1].get("id"):
            sessions[i].post(f"/bookings/{o[1]['id']}/cancel", {})


# ================================================================ 2. SLOTS
def test_slot_edges(sess):
    cases = [
        ("slot.past-date", "2020-01-01 18:00:00", 422, "past rejected"),
        ("slot.today-past", (datetime.now(timezone.utc) - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S"), 422, "past rejected"),
        ("slot.far-future-2031", "2031-12-31 18:00:00", None, "no horizon cap?"),
        ("slot.snap-10:07", "2028-04-20 10:07:00", None, "snaps to 10:00"),
        ("slot.snap-10:08", "2028-04-20 10:08:00", None, "snaps to 10:00 (conflict expected)"),
        ("slot.23:59", "2028-04-21 23:59:00", None, "crosses midnight"),
        ("slot.midnight", "2028-04-22 00:00:00", None, "midnight ok"),
        ("slot.bad-string", "not-a-date", 422, "invalid rejected"),
        ("slot.bad-month", "2028-13-40 25:00:00", 422, "invalid rejected"),
        ("slot.natural-lang", "next tuesday 18:00", None, "DateTime natural language accepted?"),
        ("slot.iso-tz", "2028-04-23T18:00:00+08:00", None, "ISO with offset"),
    ]
    created = []
    prev_snap_id = None
    for name, start, want, note in cases:
        st, body = post_booking(sess, f"{MARK}-{name}@example.com", start, party=2)
        if name == "slot.snap-10:07" and st == 201 and isinstance(body, dict):
            prev_snap_id = body.get("id")
            created.append(prev_snap_id)
        rec = {"name": name, "expected": want or "2xx/4xx clean, no 5xx",
               "actual": f"HTTP {st} {str(body)[:180]}", "note": note}
        sev = "PASS"
        if st in (500, -1):
            sev = "MAJOR"
        elif name == "slot.far-future-2031" and st == 201:
            sev = "MINOR"  # no booking horizon
            rec["actual"] += " (no max-future bound)"
        elif name == "slot.natural-lang" and st == 201:
            sev = "MINOR"
            rec["actual"] += " (free-form DateTime parsing)"
        elif name == "slot.iso-tz" and st == 201 and isinstance(body, dict):
            rec["actual"] += f" stored_start={body.get('start_at_utc')}"
        elif name == "slot.snap-10:08":
            # both snap to 10:00; different tables may legitimately be allocated
            snapped_ok = isinstance(body, dict) and str(body.get("start_at_utc", ""))[14:16] in ("00", "15", "30", "45")
            rec["actual"] += f" stored_start={body.get('start_at_utc') if isinstance(body, dict) else '?'} snapped={snapped_ok}"
            if st == 201 and not snapped_ok:
                sev = "MAJOR"
        elif name == "slot.23:59" and isinstance(body, dict):
            rec["actual"] += f" stored_start={body.get('start_at_utc')}"
        if want is not None and st != want and st not in (500, -1):
            sev = "MINOR" if sev == "PASS" else sev
            rec["actual"] += f" (wanted {want})"
        record(name, rec["expected"], rec["actual"], sev, note)
        if st == 201 and isinstance(body, dict) and body.get("id"):
            created.append(body["id"])
    # cleanup created bookings
    for rid in created:
        if rid:
            sess.post(f"/bookings/{rid}/cancel", {})


# ================================================================ 3. PARTY/GUESTS
def test_party_abuse(sess):
    cases = [
        ("party.zero", "0"), ("party.neg", "-1"), ("party.21", "21"),
        ("party.999", "999"), ("party.alpha", "abc"), ("party.juggle", "2abc"),
        ("party.float", "2.9"), ("party.sci", "1e1"), ("party.empty", ""),
    ]
    for name, val in cases:
        data = booking_payload(f"{MARK}-{name}@example.com", "2028-04-25 18:00:00", party=2)
        data["party_size"] = val
        st, body = sess.post("/bookings", data)
        note = ""
        sev = "PASS"
        if st == 500 or st == -1:
            sev = "MAJOR"
        elif st == 201 and val not in ("2.9", "1e1"):  # type-juggling accepts are findings
            sev = "MINOR"
            note = f"party_size='{val}' accepted"
        if st == 201 and val in ("2.9", "1e1", "2abc"):
            sev = "MINOR"
            note = f"type juggling: party_size='{val}' coerced and accepted"
        record(name, "clean 422 rejection", f"HTTP {st} {str(body)[:160]}", sev, note)
        if st == 201 and isinstance(body, dict) and body.get("id"):
            sess.post(f"/bookings/{body['id']}/cancel", {})


def test_capacity_bypass(sess):
    """Explicit table_ids skip capacity & org validation."""
    cases = [
        ("cap.party20-on-2top", ORG, [TABLE_CAP2], "20", "2028-04-26 18:00:00", True),
        ("cap.cross-tenant-table", ORG, [FOREIGN_TABLE], "2", "2028-04-27 18:00:00", True),
        ("cap.nonexistent-table", ORG, ["tbl-does-not-exist"], "2", "2028-04-28 18:00:00", True),
        ("cap.mixed-foreign", ORG, [TABLE_CAP2, FOREIGN_TABLE], "2", "2028-04-29 18:00:00", True),
        ("cap.form-encoded-tableids", ORG, [TABLE_CAP2], "20", "2028-04-30 18:00:00", False),
    ]
    for name, org, tids, party, start, as_json in cases:
        st, body = post_booking(sess, f"{MARK}-{name}@example.com", start,
                                party=int(party), table_ids=tids, as_json=as_json)
        sev = "PASS"
        note = ""
        if st == 201:
            sev = "MAJOR"
            note = "accepted invalid table assignment"
            if isinstance(body, dict) and body.get("id"):
                sess.post(f"/bookings/{body['id']}/cancel", {})
        elif st in (500, -1):
            sev = "MAJOR"
        record(name, "reject mismatched/foreign tables with 4xx", f"HTTP {st} {str(body)[:200]}", sev, note)


# ================================================================ 4. INPUT ABUSE
def test_input_abuse(sess):
    big_name = "A" * 10000
    html_notes = '<script>alert("r2")</script><img src=x onerror=alert(2)>'
    cases = [
        ("input.empty-email", {"customer_email": ""}),
        ("input.bad-email-1", {"customer_email": "a@"}),
        ("input.bad-email-2", {"customer_email": "a@b"}),
        ("input.bad-email-3", {"customer_email": "not-an-email"}),
        ("input.email-256", {"customer_email": "a" * 250 + "@example.com"}),
        ("input.name-10kb", {"customer_name": big_name}),
        ("input.unicode-emoji", {"customer_name": "😀  ーー ñandú"}),
        ("input.notes-xss", {"notes": html_notes}),
        ("input.phone-xss", {"customer_phone": '"><script>alert(3)</script>'}),
        ("input.guests-ignored", {"notes": "", "guests_extra": "50"}),
    ]
    xss_token = None
    for name, overrides in cases:
        data = booking_payload(f"{MARK}-{name}@example.com", "2028-05-02 18:00:00", party=2)
        data.update(overrides)
        # add guests param raw
        if name == "input.guests-ignored":
            data["guests"] = "50"
        st, body = sess.post("/bookings", data)
        sev = "PASS"
        if st in (500, -1):
            sev = "MAJOR"
        elif st == 201 and name == "input.name-10kb":
            sev = "MINOR"
        record(name, "clean validation", f"HTTP {st} {str(body)[:160]}", sev)
        if name == "input.notes-xss" and st == 201 and isinstance(body, dict):
            xss_token = body.get("id")
        if st == 201 and isinstance(body, dict) and body.get("id") and name != "input.notes-xss":
            sess.post(f"/bookings/{body['id']}/cancel", {})
    # verify XSS escaping on confirmation page (HTML + JSON)
    if xss_token:
        stj, bj = sess.get(f"/bookings/{xss_token}")
        sth, bh = sess.get(f"/bookings/{xss_token}", raw=True, html_only=True)
        html = bh if isinstance(bh, str) else str(bh)
        no_raw = "<script>" not in html and "<img" not in html and "<svg" not in html
        double_enc = "&amp;#60;" in html or "&amp;lt;" in html
        record("input.xss-render", "notes HTML-escaped on confirmation page",
               f"raw_tag_present={not no_raw} double_encoded={double_enc} json={str(bj)[:120]}",
               "PASS" if no_raw else "MAJOR",
               f"token={xss_token} (double-encoded entities = cosmetic NIT)" if double_enc else f"token={xss_token}")
        sess.post(f"/bookings/{xss_token}/cancel", {})


# ================================================================ 5. TOKEN SEC
def test_token_security(sess):
    # create a real booking to get a token, then cancel it
    st, body = post_booking(sess, f"{MARK}-token@example.com", "2028-05-05 18:00:00", party=2)
    rid = body.get("id") if st == 201 and isinstance(body, dict) else None
    record("token.create", "201 + token", f"HTTP {st} id={rid}", "PASS" if rid else "MAJOR")

    probes = [
        ("token.empty", "/bookings/"),
        ("token.short", "/bookings/a"),
        ("token.guess", "/bookings/" + "0" * 36),
        ("token.hex36", "/bookings/" + "a" * 36),
        ("token.sqlish", "/bookings/" + urllib.parse.quote("' OR '1'='1")),
        ("token.dotdot", "/bookings/..%2Fadmin"),
        ("token.traversal", "/bookings/..%2F..%2Fadmin%2Fdashboard"),
        ("token.confirm-nonexistent", "/bookings/" + "b" * 36 + "/confirm"),
    ]
    for name, path in probes:
        st, body = sess.get(path)
        sev = "PASS"
        if st in (500, -1):
            sev = "MAJOR"
        elif st not in (400, 404, 405):
            sev = "MINOR"
        record(name, "graceful 4xx", f"HTTP {st} {str(body)[:120]}", sev)

    if rid:
        # view live token
        st, body = sess.get(f"/bookings/{rid}")
        record("token.valid-view", "200 with booking data", f"HTTP {st}", "PASS" if st == 200 else "MAJOR")
        # cancel then re-cancel, view cancelled, confirm cancelled (resurrection?)
        st1, _ = sess.post(f"/bookings/{rid}/cancel", {})
        st2, b2 = sess.post(f"/bookings/{rid}/cancel", {})
        record("token.cancel-twice", "second cancel graceful (4xx or idempotent 200)",
               f"first={st1} second={st2} {str(b2)[:100]}", "PASS" if st2 in (200, 404, 410, 422) else "MINOR")
        stv, bv = sess.get(f"/bookings/{rid}")
        stc, bc = sess.get(f"/bookings/{rid}/confirm")
        resurrected = isinstance(bc, dict) and bc.get("status") == "confirmed"
        record("token.confirm-after-cancel", "cancelled booking stays cancelled",
               f"view_status={bv.get('status') if isinstance(bv,dict) else bv} confirm_http={stc} confirm_body={str(bc)[:140]}",
               "MAJOR" if resurrected else ("MINOR" if stc == 200 else "PASS"),
               f"rid={rid}")
        # checkout on cancelled
        stco, bco = sess.post(f"/bookings/{rid}/checkout", {"bill_centavos": "100"})
        record("token.checkout-cancelled", "4xx rejection",
               f"HTTP {stco} {str(bco)[:120]}",
               "PASS" if stco in (404, 410, 422) else ("MAJOR" if stco == 200 else "MINOR"),
               "checkout succeeded on resurrected cancelled booking" if stco == 200 else "")


# ================================================================ 6. WAITLIST
def test_waitlist(sess):
    cases = [
        ("wl.bad-restaurant", "no-such-restaurant", {"customer_email": f"{MARK}-wl1@example.com", "party_size": "2"}),
        ("wl.bad-email", ORG, {"customer_email": "a@", "party_size": "2"}),
        ("wl.party0", ORG, {"customer_email": f"{MARK}-wl2@example.com", "party_size": "0"}),
        ("wl.party21", ORG, {"customer_email": f"{MARK}-wl3@example.com", "party_size": "21"}),
        ("wl.party-abc", ORG, {"customer_email": f"{MARK}-wl4@example.com", "party_size": "abc"}),
        ("wl.preferred-zone-sqli", ORG, {"customer_email": f"{MARK}-wl5@example.com", "party_size": "2", "preferred_zone": "' OR '1'='1"}),
    ]
    wl_id = None
    wl_sess = sess
    for name, org, data in cases:
        st, body = wl_sess.post(f"/waitlist/{org}/join", data)
        sev = "PASS"
        if st in (500, -1):
            sev = "MAJOR"
        elif name == "wl.preferred-zone-sqli" and st == 201:
            sev = "MINOR"
        record(name, "clean validation", f"HTTP {st} {str(body)[:160]}", sev)

    # duplicate joins same email
    dup_email = f"{MARK}-dup@example.com"
    st1, b1 = wl_sess.post(f"/waitlist/{ORG}/join", {"customer_email": dup_email, "party_size": "2"})
    st2, b2 = wl_sess.post(f"/waitlist/{ORG}/join", {"customer_email": dup_email, "party_size": "2"})
    id1 = b1.get("id") if isinstance(b1, dict) else None
    id2 = b2.get("id") if isinstance(b2, dict) else None
    record("wl.duplicate-email", "dedupe or documented behavior",
           f"join1={st1} id={id1} pos={b1.get('position') if isinstance(b1,dict) else '-'} join2={st2} id={id2} pos={b2.get('position') if isinstance(b2,dict) else '-'}",
           "MINOR" if (st1 == 201 and st2 == 201 and id1 != id2) else "PASS")

    # position with tampered/bogus tokens
    for name, tok in [("wl.position-tampered", "deadbeef" * 4 + "dead"), ("wl.position-empty", ""), ("wl.position-sqli", "' OR 1=1--")]:
        path = f"/waitlist/{urllib.parse.quote(tok)}/position" if tok else "/waitlist//position"
        st, body = wl_sess.get(path)
        record(name, "404 graceful", f"HTTP {st} {str(body)[:100]}",
               "PASS" if st in (400, 404) else ("MAJOR" if st in (500, -1) else "MINOR"))

    # cancel twice
    if id1:
        c1, _ = wl_sess.post(f"/waitlist/{id1}/cancel", {})
        c2, b2c = wl_sess.post(f"/waitlist/{id1}/cancel", {})
        record("wl.cancel-twice", "graceful", f"first={c1} second={c2} {str(b2c)[:100]}",
               "PASS" if c2 in (200, 404, 410, 422) else "MINOR")
    if id2:
        wl_sess.post(f"/waitlist/{id2}/cancel", {})

    # position race: 6 parallel joins -> duplicate positions?
    sessions = [Session() for _ in range(6)]
    barrier = threading.Barrier(6)
    outs = [None] * 6

    def wgo(i):
        barrier.wait()
        outs[i] = sessions[i].post(f"/waitlist/{ORG}/join",
                                   {"customer_email": f"{MARK}-wlrace{i}@example.com", "party_size": "2"})

    ths = [threading.Thread(target=wgo, args=(i,)) for i in range(6)]
    for t in ths: t.start()
    for t in ths: t.join(40)
    poss = []
    ids = []
    for o in outs:
        if o and o[0] == 201 and isinstance(o[1], dict):
            poss.append(o[1].get("position"))
            ids.append(o[1].get("id"))
    dup = len(poss) != len(set(poss))
    record("wl.position-race", "unique queue positions under concurrency",
           f"positions={sorted(poss, key=lambda x: (x is None, x))} duplicates={dup}",
           "MINOR" if dup else "PASS")
    for i in ids:
        if i:
            sessions[0].post(f"/waitlist/{i}/cancel", {})


# ================================================================ 7. DEPOSIT/LOYALTY
def test_deposit_loyalty(sess):
    # deposits
    dep_cases = [
        ("dep.negative", {"amount_centavos": "-500"}),
        ("dep.zero", {"amount_centavos": "0"}),
        ("dep.alpha", {"amount_centavos": "abc"}),
        ("dep.huge", {"amount_centavos": "999999999"}),
        ("dep.float", {"amount_centavos": "10.5"}),
        ("dep.no-customer", {"amount_centavos": "1000"}),
    ]
    for name, extra in dep_cases:
        data = {"org_id": ORG, "customer_email": f"{MARK}-{name}@example.com"}
        data.update(extra)
        if name == "dep.no-customer":
            data.pop("customer_email")
        st, body = sess.post("/deposits/hold", data)
        sev = "PASS"
        if st in (500, -1):
            sev = "MAJOR"
        elif st == 201 and name == "dep.huge":
            sev = "MINOR"
        record(name, "validation", f"HTTP {st} {str(body)[:160]}", sev)

    # replay same hold -> double credit?
    email = f"{MARK}-replay@example.com"
    d = {"org_id": ORG, "customer_email": email, "amount_centavos": "12345", "reason": f"{MARK} replay"}
    r1 = sess.post("/deposits/hold", d)
    r2 = sess.post("/deposits/hold", d)
    bal = sess.get(f"/deposits/balance?org_id={ORG}&customer_email={urllib.parse.quote(email)}")
    balv = bal[1].get("balance_centavos") if isinstance(bal[1], dict) else "?"
    record("dep.replay-idempotency", "replays should not double-credit (or documented)",
           f"hold1={r1[0]} hold2={r2[0]} final_balance={balv} (expected 12345 if idempotent)",
           "MINOR" if balv == 24690 else "PASS")

    # unauthenticated deposit mint -> spendable at checkout (design flaw check)
    st, body = sess.post("/deposits/hold", {"org_id": ORG, "customer_email": f"{MARK}-mint@example.com",
                                            "amount_centavos": "500000", "reason": f"{MARK} self-minted"})
    record("dep.unauth-mint", "deposit credit requires payment/auth",
           f"HTTP {st} {str(body)[:160]}", "MAJOR" if st == 201 else "PASS",
           "public endpoint credits balance with no payment verification")

    # loyalty earn self-award
    for name, pts in [("loy.earn-self", "100000"), ("loy.earn-neg", "-50"), ("loy.earn-zero", "0"), ("loy.earn-alpha", "abc")]:
        email = f"{MARK}-{name}@example.com"
        st, body = sess.post("/loyalty/earn", {"org_id": ORG, "customer_email": email,
                                               "points": pts, "reason": f"{MARK} self-award"})
        sev = "PASS"
        if name == "loy.earn-self" and st == 201:
            sev = "MAJOR"
        elif st in (500, -1):
            sev = "MAJOR"
        record(name, "earn requires authorization", f"HTTP {st} {str(body)[:160]}", sev,
               "public self-award of arbitrary points" if name == "loy.earn-self" else "")

    # loyalty redeem: over-balance then exact then replay
    vemail = f"{MARK}-redeem@example.com"
    sess.post("/loyalty/earn", {"org_id": ORG, "customer_email": vemail, "points": "100", "reason": f"{MARK} seed"})
    st_over, b_over = sess.post("/loyalty/redeem", {"org_id": ORG, "customer_email": vemail, "points": "500"})
    st_ok, b_ok = sess.post("/loyalty/redeem", {"org_id": ORG, "customer_email": vemail, "points": "100"})
    st_re, b_re = sess.post("/loyalty/redeem", {"org_id": ORG, "customer_email": vemail, "points": "100"})
    record("loy.redeem-overdraw", "over-balance rejected 422, double-redeem rejected",
           f"over={st_over} ok={st_ok} replay={st_re} {str(b_re)[:120]}",
           "PASS" if (st_over == 422 and st_re == 422) else "MAJOR")

    # public balance/points enumeration by email
    st, body = sess.get(f"/loyalty/points?org_id={ORG}&customer_email={urllib.parse.quote(vemail)}")
    leak = isinstance(body, dict) and "balance_points" in body
    record("loy.public-points-lookup", "balance lookup restricted",
           f"HTTP {st} exposes balance={body.get('balance_points') if isinstance(body,dict) else body}",
           "MINOR" if leak else "PASS", "unauthenticated per-email balance disclosure")
    st, body = sess.get(f"/deposits/balance?org_id={ORG}&customer_email={urllib.parse.quote(f'{MARK}-mint@example.com')}")
    leak2 = isinstance(body, dict) and "balance_centavos" in body
    record("dep.public-balance-lookup", "balance lookup restricted",
           f"HTTP {st} balance={body.get('balance_centavos') if isinstance(body,dict) else body}",
           "MINOR" if leak2 else "PASS")


# ================================================================ 8. ADMIN
def admin_session():
    last = None
    for attempt in range(8):
        s = Session()
        st, body = s.post("/login", {"email": "admin@cvsu.edu.ph", "password": "Password123!"})
        last = st
        if st != 429:
            # refresh csrf post-login (session regenerated)
            time.sleep(1)
            s.csrf = s._fetch_csrf()
            return s, st
        print(f"admin login 429, retry {attempt + 1}/8 in 15s", flush=True)
        time.sleep(15)
    return None, last


def test_admin(sess_admin):
    if sess_admin is None:
        record("admin.login", "login succeeds", "login failed", "MAJOR")
        return
    # admin org = tenant-cvsu-main-001 (no own tables). Try foreign table_id.
    cases = [
        ("adm.store-foreign-table", {"table_ids": ["tbl-kok-01"], "party_size": "2",
                                     "start_at_utc": "2028-06-01 18:00:00", "notes": f"{MARK} foreign"}),
        ("adm.store-overlap", {"table_ids": ["tbl-kok-01"], "party_size": "2",
                               "start_at_utc": "2028-06-01 18:30:00", "notes": f"{MARK} overlap"}),
        ("adm.store-massassign", {"table_ids": ["tbl-kok-02"], "party_size": "2",
                                  "start_at_utc": "2028-06-02 18:00:00",
                                  "org_id": ORG, "role": "1", "is_admin": "1", "id": "hacked"}),
        ("adm.store-past", {"table_ids": ["tbl-kok-03"], "party_size": "2",
                            "start_at_utc": "2020-01-01 18:00:00", "notes": f"{MARK} past"}),
        ("adm.store-party999", {"table_ids": ["tbl-kok-03"], "party_size": "999",
                                "start_at_utc": "2028-06-03 18:00:00"}),
        ("adm.store-bad-date", {"table_ids": ["tbl-kok-03"], "party_size": "2",
                                "start_at_utc": "garbage"}),
    ]
    res_ids = {}
    for name, data in cases:
        st, body = sess_admin.post("/admin/reservations", data, as_json=True)
        rid = body.get("id") if isinstance(body, dict) else None
        if rid:
            res_ids[name] = rid
        sev = "PASS"
        note = ""
        if st in (500, -1):
            sev = "MAJOR"
        elif name == "adm.store-foreign-table" and st == 201:
            sev = "MAJOR"; note = "reservation created on another tenant's table"
        elif name == "adm.store-overlap" and st == 201:
            sev = "MAJOR"; note = "overlapping reservation accepted"
        elif name == "adm.store-massassign" and st == 201:
            # verify org not hijacked: check via JSON? reservation org should be admin's tenant
            note = "check org_id"
            sev = "MINOR"
        elif name == "adm.store-past" and st == 201:
            sev = "MINOR"; note = "past-dated reservation accepted"
        elif name == "adm.store-party999" and st == 422:
            pass
        elif name == "adm.store-party999" and st == 201:
            sev = "MAJOR"; note = "party_size 999 accepted"
        record(name, "validation/authorization", f"HTTP {st} {str(body)[:180]}", sev, note)

    # state transitions on a real res
    rid = res_ids.get("adm.store-massassign") or res_ids.get("adm.store-foreign-table")
    if rid:
        st, body = sess_admin.post(f"/admin/reservations/{rid}/cancel", {}, as_json=True)
        record("adm.cancel", "200 cancelled", f"HTTP {st}", "PASS" if st == 200 else "MINOR")
        st2, b2 = sess_admin.post(f"/admin/reservations/{rid}/cancel", {}, as_json=True)
        record("adm.cancel-twice", "idempotent or 4xx", f"HTTP {st2} {str(b2)[:120]}",
               "PASS" if st2 in (200, 404, 410, 422) else "MINOR")
        st3, b3 = sess_admin.post(f"/admin/reservations/{rid}/confirm", {}, as_json=True)
        # confirm on cancelled -> resurrects?
        st4, b4 = sess_admin.get(f"/admin/reservations?format=json")
        record("adm.confirm-after-cancel", "cancelled stays cancelled",
               f"confirm_http={st3} body={str(b3)[:140]}",
               "MAJOR" if st3 == 200 else "PASS")
        # update with bad status / huge party / extra fields
        st5, b5 = sess_admin.post(f"/admin/restaurants/tenant-cvsu-main-001/reservations/{rid}/update",
                                  {"status": "garbage-status", "party_size": "-7", "notes": f"{MARK} upd",
                                   "start_at": "2020-01-01", "role": "1"}, as_json=True)
        record("adm.update-bad-fields", "status/party validated, dates immutable",
               f"HTTP {st5} {str(b5)[:180]}", "MINOR" if st5 == 200 else "PASS")
        # nonexistent res
        st6, _ = sess_admin.post("/admin/reservations/" + "f" * 36 + "/cancel", {}, as_json=True)
        st7, _ = sess_admin.post("/admin/reservations/" + "f" * 36 + "/confirm", {}, as_json=True)
        record("adm.nonexistent-res", "404", f"cancel={st6} confirm={st7}",
               "PASS" if st6 == 404 and st7 == 404 else "MINOR")
        # cleanup: cancel again to be safe
        sess_admin.post(f"/admin/reservations/{rid}/cancel", {}, as_json=True)


# ================================================================ 9. AVAILABILITY
def test_availability(sess):
    base = f"/discover/{ORG}/availability"
    cases = [
        ("avail.missing-date", base, "defaults to today"),
        ("avail.date-abc", base + "?date=abc", "invalid date"),
        ("avail.date-empty", base + "?date=", "empty date"),
        ("avail.date-impossible", base + "?date=2028-02-30", "Feb 30 normalizes?"),
        ("avail.party-huge", base + "?date=2028-04-11&party_size=999999", "clamped"),
        ("avail.party-neg", base + "?date=2028-04-11&party_size=-5", "clamped"),
        ("avail.party-alpha", base + "?date=2028-04-11&party_size=abc", "clamped"),
        ("avail.bad-restaurant", "/discover/no-such-place/availability?date=2028-04-11", "404"),
        ("avail.sqli-date", base + "?date=" + urllib.parse.quote("2028-04-11' OR '1'='1"), "injection safe"),
        ("avail.format-json", base + "?date=2028-04-11&format=json", "json"),
    ]
    for name, path, note in cases:
        st, body = sess.get(path)
        sev = "PASS"
        if st in (500, -1):
            sev = "MAJOR"
        elif name == "avail.date-impossible" and st == 200:
            sev = "MINOR"
            if isinstance(body, dict):
                note += f" returned_date={body.get('date')} slots={len(body.get('slots', []))}"
        record(name, "clean 2xx/4xx", f"HTTP {st} {str(body)[:140]}", sev, note)


# ================================================================ UI (playwright)
def ui_checks():
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        record("ui.import", "playwright import", str(e), "SKIP")
        return
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context()
        page = ctx.new_page()
        # booking form render
        page.goto(f"{BASE}/bookings/new?restaurant_id={ORG}", wait_until="domcontentloaded")
        sp = shot(page, "r2_booking_form")
        record("ui.booking-form", "form renders", f"title={page.title()}", "PASS", sp)
        # admin login + reservations page
        page.goto(f"{BASE}/login", wait_until="domcontentloaded")
        page.fill('input[name="email"]', "admin@cvsu.edu.ph")
        page.fill('input[name="password"]', "Password123!")
        page.click('button[type="submit"], input[type="submit"]')
        page.wait_for_load_state("domcontentloaded")
        page.goto(f"{BASE}/admin/reservations", wait_until="domcontentloaded")
        sp2 = shot(page, "r2_admin_reservations")
        ok = "reservation" in page.content().lower() or page.url.startswith(BASE + "/admin")
        record("ui.admin-reservations", "admin page loads", f"url={page.url}", "PASS" if ok else "MINOR", sp2)
        browser.close()


# ================================================================ MAIN
def main():
    import os
    os.makedirs(SHOT_DIR, exist_ok=True)
    print(f"=== R2 booking abuse suite marker={MARK} ===")

    sess = Session()
    print("session csrf:", sess.csrf[:16], "...")

    test_double_booking_race()
    test_concurrency_stress()
    test_same_email_race()
    test_slot_edges(sess)
    test_party_abuse(sess)
    test_capacity_bypass(sess)
    test_input_abuse(sess)
    test_token_security(sess)
    test_waitlist(sess)
    test_deposit_loyalty(sess)

    adm, login_st = admin_session()
    print("admin login status:", login_st)
    test_admin(adm if login_st in (200, 302) else None)

    test_availability(sess)
    ui_checks()

    # ---- cleanup: cancel all e2e-r2 reservations still active
    try:
        rows = db(f"SELECT id FROM reservations WHERE notes LIKE '%{MARK}%' AND status IN ('pending','confirmed','seated')")
        for rid in rows.splitlines():
            rid = rid.strip()
            if rid:
                sess.post(f"/bookings/{rid}/cancel", {})
        wrows = db(f"SELECT id FROM waitlist_entries WHERE id IN (SELECT id FROM waitlist_entries) AND join_at > NOW() - INTERVAL 2 HOUR")
        # waitlist cleanup via API tokens is hard; cancel via admin if possible
        print("cleanup reservations done")
    except Exception as e:
        print("cleanup error", e)

    # ---- summary
    npass = sum(1 for r in RESULTS if r["status"] == "PASS")
    nfail = sum(1 for r in RESULTS if r["status"] == "FAIL")
    nskip = sum(1 for r in RESULTS if r["status"] == "SKIP")
    print(f"\n=== TOTALS PASS={npass} FAIL={nfail} SKIP={nskip} ===")
    for r in RESULTS:
        if r["status"] != "PASS":
            print(f"{r['status']} [{r['severity']}] {r['name']}: {r['actual']} | {r['evidence']}")

    # write report
    lines = ["# R2 Red-Team Report — Booking/Reservation/Waitlist/Deposit/Loyalty Abuse", "",
             f"Marker: `{MARK}` | Target: {BASE} | Date: {datetime.now(timezone.utc).isoformat()}", "",
             f"**Totals: PASS={npass} FAIL={nfail} SKIP={nskip}**", "",
             "| # | Check | Expected | Actual | Severity | Evidence |", "|---|-------|----------|--------|----------|----------|"]
    for i, r in enumerate(RESULTS, 1):
        lines.append(f"| {i} | {r['name']} | {r['expected']} | {str(r['actual']).replace('|','/')} | {r['severity']} | {r['evidence']} |")
    lines += ["", "## Findings (severity-ranked)", ""]
    order = {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "NIT": 3, "PASS": 4, "SKIP": 5}
    for r in sorted(RESULTS, key=lambda x: order.get(x["severity"], 9)):
        if r["severity"] not in ("PASS", "SKIP"):
            lines.append(f"- **[{r['severity']}] {r['name']}** — expected: {r['expected']}; actual: {r['actual']} ({r['evidence']})")
    with open("dev/e2e/pw/r2_report.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("report written: dev/e2e/pw/r2_report.md")


if __name__ == "__main__":
    main()
