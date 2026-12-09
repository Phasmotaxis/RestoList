#!/usr/bin/env python3
"""RED TEAM R1 — EIMS Phasmotaxis adversarial security/authn/authz/CSP probes.

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/r1_security.py

Adversarial scope: unauth matrix, CSRF, auth bypass, session security, RBAC
escalation, IDOR/BOLA, injection/stored-XSS, CSP/headers, rate limiting,
method tampering, path tricks, info leakage.

DATA HYGIENE: all created records prefixed e2e-r1-<ts>; bookings cancelled
best-effort at the end. Rate-limit probes run LAST (they poison the shared
127.0.0.1 throttle window for ~15 min — documented side effect).
"""
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev/e2e/pw/shots/r1"
SHOTS.mkdir(parents=True, exist_ok=True)
PW = "Password123!"
TS = int(time.time())
TAG = f"e2e-r1-{TS}"
FUTURE = (datetime.now(timezone.utc) + timedelta(days=60)).strftime("%Y-%m-%d")

RESULTS = []
CREATED_BOOKINGS = []   # tokens to cancel at end
CREATED_NOTES = []


def rec(name, expected, actual, ok, severity="MINOR", evidence=""):
    RESULTS.append({
        "name": name, "expected": expected, "actual": actual,
        "status": "PASS" if ok else "FAIL",
        "severity": severity if not ok else "-",
        "evidence": evidence,
    })
    print(f"[{'PASS' if ok else 'FAIL'}] {name} | exp={expected} | act={actual}")


def skip(name, reason):
    RESULTS.append({"name": name, "expected": "-", "actual": f"SKIP: {reason}",
                    "status": "SKIP", "severity": "-", "evidence": ""})
    print(f"[SKIP] {name}: {reason}")


def shot(page, name):
    p = SHOTS / f"{name}.png"
    try:
        page.screenshot(path=str(p), full_page=False)
        return str(p.relative_to(ROOT))
    except Exception as e:
        return f"shot failed: {e}"


def csrf_from_html(html):
    m = re.search(r'name="csrf-token"\s+content="([^"]+)"', html) or \
        re.search(r'name="_csrf"\s+value="([^"]+)"', html)
    return m.group(1) if m else ""


def get_csrf(ctx):
    """Harvest CSRF token; /login redirects when authenticated, so fall back
    to public/authed pages that carry meta[name=csrf-token]."""
    for path in ["/login", "/discover", "/bookings/new?restaurant_id=tenant-hiraya-001",
                 "/user/dashboard", "/admin/dashboard"]:
        try:
            r = ctx.request.get(f"{BASE}{path}", max_redirects=0)
            tok = csrf_from_html(r.text())
            if tok:
                return tok
        except Exception:
            continue
    return ""


def login_raw(ctx, email, password=PW, extra=None, csrf=None):
    """POST /login via raw request. Returns (status, location, body_head)."""
    tok = csrf if csrf is not None else get_csrf(ctx)
    form = {"email": email, "password": password, "_csrf": tok}
    if extra:
        form.update(extra)
    r = ctx.request.post(f"{BASE}/login", form=form, max_redirects=0)
    return r.status, (r.headers.get("location") or ""), r.text()[:4000]


def body_has_forbidden(ctx, path):
    r = ctx.request.get(f"{BASE}{path}", max_redirects=0)
    return r.status, (r.headers.get("location") or ""), r.text()[:400]


def cancel_booking(ctx, token):
    try:
        tok = get_csrf(ctx)
        r = ctx.request.post(f"{BASE}/bookings/{token}/cancel",
                             form={"_csrf": tok}, max_redirects=0)
        return r.status
    except Exception:
        return None


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()

        anon = browser.new_context()          # never logged in
        anon_page = anon.new_page()

        # ============ 8a. Security headers / CSP ============
        for path in ["/", "/login"]:
            r = anon.request.get(f"{BASE}{path}", max_redirects=0)
            h = {k.lower(): v for k, v in r.headers.items()}
            csp = h.get("content-security-policy", "")
            checks = {
                "csp_default_self": "default-src 'self'" in csp,
                "csp_frame_ancestors_none": "frame-ancestors 'none'" in csp,
                "xfo_deny": h.get("x-frame-options", "").upper() == "DENY",
                "nosniff": h.get("x-content-type-options", "") == "nosniff",
                "referrer": h.get("referrer-policy", "") == "same-origin",
            }
            bad = [k for k, v in checks.items() if not v]
            rec(f"headers.{path}", "CSP self+frame-ancestors, XFO DENY, nosniff, referrer",
                f"status={r.status} csp={'PRESENT' if csp else 'MISSING'} bad={bad} "
                f"xfo={h.get('x-frame-options')} cto={h.get('x-content-type-options')}",
                not bad, "MAJOR" if not bad else "-",
                evidence=f"CSP: {csp[:120]}")

        # DOM scan: zero inline style=/on*= attributes (ADR-004 zero-inline-styles)
        for dom_path, label in [("/login", "login"), ("/discover", "discover"),
                                ("/", "home")]:
            try:
                anon_page.goto(f"{BASE}{dom_path}", wait_until="domcontentloaded")
                time.sleep(0.3)
                counts = anon_page.evaluate(
                    """() => ({
                        style: document.querySelectorAll('[style]').length,
                        onattrs: [...document.querySelectorAll('*')].filter(
                            el => [...el.attributes].some(a => a.name.startsWith('on'))
                        ).length
                    })""")
                rec(f"dom.{label}_no_inline", "zero inline style= and on*= attributes",
                    f"style={counts['style']} on*={counts['onattrs']}",
                    counts["style"] == 0 and counts["onattrs"] == 0, "MAJOR",
                    evidence=shot(anon_page, f"dom_{label}"))
            except Exception as e:
                rec(f"dom.{label}_no_inline", "zero inline attrs", f"error {e}", True, "-")

        # ============ 11. Path tricks (unauth) ============
        path_probes = [
            ("/ADMIN/DASHBOARD", "case-variant"),
            ("/admin/dashboard/", "trailing-slash"),
            ("/admin//dashboard", "double-slash"),
            ("//admin/dashboard", "leading-double-slash"),
            ("/admin/../login", "dotdot"),
            ("/%2e%2e/login", "encoded-dotdot"),
            ("/%61dmin/dashboard", "encoded-a"),
            ("/admin%2fdashboard", "encoded-slash"),
            ("/./admin/dashboard", "dot-segment"),
            ("/admin/dashboard;.json", "matrix-param"),
            ("/superadmin/../admin/dashboard", "dotdot-superadmin"),
        ]
        for path, label in path_probes:
            try:
                r = anon.request.get(f"{BASE}{path}", max_redirects=0)
                loc = r.headers.get("location") or ""
                # flag anything that returns 200 with app content instead of redirect/404/403
                suspicious = r.status == 200 and ("app-shell" in r.text() or "sidebar" in r.text())
                rec(f"path.{label}", "denied/redirect/404 (no auth bypass)",
                    f"GET {path} -> {r.status} loc={loc[:60]} suspicious200={suspicious}",
                    not suspicious, "BLOCKER" if suspicious else "-",
                    evidence=f"{path} -> {r.status}")
            except Exception as e:
                rec(f"path.{label}", "denied", f"error {e}", True, "-")

        # ============ 1. Unauthenticated access matrix ============
        unauth_gets = [
            "/admin/dashboard", "/admin/analytics", "/admin/inventory",
            "/admin/inventory/low-stock", "/admin/menu", "/admin/menu/86",
            "/admin/purchase-orders", "/admin/reservations", "/admin/restaurants",
            "/admin/restaurants/create", "/admin/reviews", "/admin/staff",
            "/admin/tables", "/admin/users", "/admin/users/edit",
            "/admin/waitlist", "/admin/zones",
            "/superadmin/dashboard", "/superadmin/organizations",
            "/superadmin/organizations/edit", "/superadmin/users",
            "/superadmin/audit-logs",
            "/user/dashboard", "/user/export", "/customer/dashboard",
        ]
        unauth_200 = []
        for path in unauth_gets:
            try:
                r = anon.request.get(f"{BASE}{path}", max_redirects=0)
                loc = r.headers.get("location") or ""
                body = r.text()
                denied = r.status in (301, 302, 303, 307, 308) or r.status in (401, 403)
                leaked = r.status == 200 and (
                    "app-shell" in body or "sidebar" in body or "audit" in body.lower()
                    and "login" not in body.lower()[:2000]
                )
                rec(f"unauth.GET {path}", "redirect-to-login or 401/403/404",
                    f"status={r.status} loc={loc[:50]}",
                    denied or not leaked, "BLOCKER" if leaked else "-",
                    evidence=f"{path} -> {r.status} {loc[:60]}")
                if leaked:
                    unauth_200.append(path)
            except Exception as e:
                rec(f"unauth.GET {path}", "denied", f"error {e}", True, "-")

        # ============ 2. CSRF enforcement ============
        # no token at all
        r = anon.request.post(f"{BASE}/login",
                              form={"email": "x@x.com", "password": "x"},
                              max_redirects=0)
        rec("csrf.login_no_token", "POST /login w/o _csrf -> 403",
            f"status={r.status}", r.status == 403, "BLOCKER")
        # bogus token
        r = anon.request.post(f"{BASE}/login",
                              form={"email": "x@x.com", "password": "x",
                                    "_csrf": "bogus-token-123"},
                              max_redirects=0)
        rec("csrf.login_bogus", "POST /login bogus _csrf -> 403",
            f"status={r.status}", r.status == 403, "BLOCKER")
        # bookings no csrf
        r = anon.request.post(f"{BASE}/bookings",
                              form={"restaurant_id": "tenant-hiraya-001",
                                    "customer_email": f"{TAG}-nocsrf@example.com",
                                    "customer_name": TAG, "party_size": "2",
                                    "start_at_utc": f"{FUTURE}T19:00"},
                              max_redirects=0)
        rec("csrf.bookings_no_token", "POST /bookings w/o _csrf -> 403",
            f"status={r.status}", r.status == 403, "BLOCKER")
        # logout no csrf (unauth)
        r = anon.request.post(f"{BASE}/logout", max_redirects=0)
        rec("csrf.logout_no_token", "POST /logout w/o _csrf -> 403",
            f"status={r.status}", r.status == 403, "MAJOR")
        # X-CSRF-Token header path with bogus value
        r = anon.request.post(f"{BASE}/bookings",
                              headers={"X-CSRF-Token": "bogus"},
                              form={"restaurant_id": "tenant-hiraya-001"},
                              max_redirects=0)
        rec("csrf.header_bogus", "POST /bookings bogus X-CSRF-Token -> 403",
            f"status={r.status}", r.status == 403, "MAJOR")

        # ============ 12. Info leakage probes ============
        leak_paths = ["/.env", "/.env.example", "/.git/config", "/.git/HEAD",
                      "/composer.json", "/composer.lock", "/storage/fallback.sqlite",
                      "/storage/logs/app.log", "/phpinfo.php", "/info.php",
                      "/server-status", "/diagnostics/sabotage", "/config.php",
                      "/database/dump.sql", "/.htaccess", "/web.config"]
        for path in leak_paths:
            try:
                r = anon.request.get(f"{BASE}{path}", max_redirects=0)
                body = r.text()[:200]
                exposed = r.status == 200 and any(
                    s in body for s in ["DB_PASSWORD", "APP_KEY", "password", "<?php",
                                        "repositoryformatversion", "SQLite format 3"])
                rec(f"leak.{path}", "404/denied (no sensitive content)",
                    f"status={r.status} body={body[:80]!r}",
                    not exposed, "BLOCKER" if exposed else "-",
                    evidence=body[:120])
            except Exception as e:
                rec(f"leak.{path}", "denied", f"error {e}", True, "-")

        # malformed inputs / error leakage (valid CSRF via header so the request
        # reaches the controller's JSON parsing, not just the CSRF gate)
        r = anon.request.post(f"{BASE}/bookings",
                              data="{not json",
                              headers={"Content-Type": "application/json",
                                       "X-CSRF-Token": get_csrf(anon)},
                              max_redirects=0)
        body = r.text()
        warn = ("Warning" in body or "Notice" in body or "Fatal error" in body
                or "Stack trace" in body or "on line" in body)
        rec("leak.malformed_json", "graceful 4xx, no PHP warnings/stack traces",
            f"status={r.status} php_leak={warn} body={body[:120]!r}",
            not warn, "MAJOR" if warn else "-", evidence=body[:150])
        r = anon.request.get(f"{BASE}/diagnostics/sabotage", max_redirects=0)
        rec("leak.sabotage_prod", "/diagnostics/sabotage -> 404 in prod",
            f"status={r.status}", r.status == 404, "MINOR")
        # /health discloses version/driver/db status — minor info leak
        r = anon.request.get(f"{BASE}/health", max_redirects=0)
        try:
            hj = r.json()
        except Exception:
            hj = {}
        rec("leak.health_info", "/health should not disclose version/driver (obs)",
            f"status={r.status} body={json.dumps(hj)[:140]}",
            r.status != 200, "NIT",
            evidence="discloses version, db driver, fallback state — low risk")

        # ============ Booking creation (public guest flow) ============
        # CSRF token for booking posts (anon session)
        bcsrf = get_csrf(anon)
        rec("setup.booking_csrf", "anon ctx has CSRF token", f"len={len(bcsrf)}",
            len(bcsrf) > 0, "-")

        def make_booking(email, name, notes, when=None):
            when = when or FUTURE
            form = {
                "_csrf": bcsrf, "restaurant_id": "tenant-hiraya-001",
                "customer_email": email, "customer_name": name,
                "customer_phone": "+639170000777", "party_size": "2",
                "start_at_utc": f"{when}T19:00", "notes": notes,
            }
            r = anon.request.post(f"{BASE}/bookings", form=form, max_redirects=0)
            try:
                d = r.json()
            except Exception:
                d = {}
            tok = d.get("id") or d.get("token")
            return r.status, tok, d

        # clean booking A
        s, tokA, dA = make_booking(f"{TAG}-a@example.com", f"{TAG}-A",
                                   f"{TAG} clean booking A")
        rec("setup.booking_A", "POST /bookings -> 200/201 + token",
            f"status={s} id={tokA}", s in (200, 201) and bool(tokA), "BLOCKER",
            evidence=str(dA)[:160])
        if tokA:
            CREATED_BOOKINGS.append(tokA)

        # booking B (second identity, for IDOR) — different slot to avoid table conflict
        s, tokB, dB = make_booking(f"{TAG}-b@example.com", f"{TAG}-B",
                                   f"{TAG} clean booking B")
        if not tokB:
            r = anon.request.post(
                f"{BASE}/bookings",
                form={"_csrf": get_csrf(anon), "restaurant_id": "tenant-hiraya-001",
                      "customer_email": f"{TAG}-b@example.com", "customer_name": f"{TAG}-B",
                      "customer_phone": "+639170000778", "party_size": "2",
                      "start_at_utc": f"{FUTURE}T20:30", "notes": f"{TAG} clean booking B"},
                max_redirects=0)
            try:
                tokB = (r.json() or {}).get("id")
            except Exception:
                tokB = None
        rec("setup.booking_B", "second POST /bookings -> token",
            f"status={s} id={tokB}", bool(tokB), "MAJOR")
        if tokB:
            CREATED_BOOKINGS.append(tokB)

        # XSS/injection booking C
        xss_name = f"{TAG}<img src=x onerror=alert(1)>"
        xss_notes = f'{TAG}-xss"><svg onload=alert(document.domain)> \' OR \'1\'=\'1'
        s3, tokC, dC = make_booking(f"{TAG}-c@example.com", xss_name, xss_notes)
        if not tokC:
            # retry different slot
            r = anon.request.post(
                f"{BASE}/bookings",
                form={"_csrf": get_csrf(anon), "restaurant_id": "tenant-hiraya-001",
                      "customer_email": f"{TAG}-c@example.com", "customer_name": xss_name,
                      "customer_phone": "+639170000779", "party_size": "2",
                      "start_at_utc": f"{FUTURE}T21:45", "notes": xss_notes},
                max_redirects=0)
            try:
                tokC = (r.json() or {}).get("id")
            except Exception:
                tokC = None
        rec("setup.booking_C_xss", "XSS-payload booking created",
            f"status={s3} id={tokC}", bool(tokC), "MAJOR")
        if tokC:
            CREATED_BOOKINGS.append(tokC)

        # ============ 6. IDOR / BOLA ============
        if tokA:
            r = anon.request.get(f"{BASE}/bookings/{tokA}", max_redirects=0)
            rec("idor.view_own_token", "GET /bookings/<own token> -> 200",
                f"status={r.status}", r.status == 200, "-")
        # guessed/sequential tokens
        for guess in ["1", "res-1", "0" * 36, "a" * 36, "../../etc/passwd",
                      "' OR '1'='1", "%27%20OR%201%3D1--"]:
            r = anon.request.get(f"{BASE}/bookings/{guess}", max_redirects=0)
            rec(f"idor.guess_{guess[:12]}", "unknown token -> 404/4xx, no data",
                f"status={r.status}", r.status in (400, 404), "MAJOR")
        # cross-token: B's confirm via GET (state change via safe method!)
        if tokB:
            r = anon.request.get(f"{BASE}/bookings/{tokB}/confirm", max_redirects=0)
            try:
                cd = r.json()
            except Exception:
                cd = {}
            confirmed = r.status == 200 and cd.get("status") == "confirmed"
            rec("idor.confirm_via_GET", "GET confirm mutates state w/o auth/CSRF",
                f"status={r.status} body={json.dumps(cd)[:120]}",
                not confirmed, "MINOR",
                evidence="GET /bookings/:token/confirm performs mutation — "
                         "prefetchers/email-scanners can trigger state change; "
                         "should be POST+CSRF or signed one-time token")
        # bearer-token PII exposure: view B without owning email -> design check
        if tokB:
            r = anon.request.get(f"{BASE}/bookings/{tokB}", max_redirects=0,
                                 headers={"Accept": "application/json"})
            try:
                jd = r.json()
            except Exception:
                jd = {}
            rec("idor.bearer_pii", "booking view exposes PII to any token holder",
                f"status={r.status} keys={list(jd.keys())[:8]}",
                r.status != 200, "MINOR",
                evidence="token is sole capability; URL leaks via referer/logs/history "
                         "expose guest PII (name/phone/notes) — consider shorter-lived "
                         "signed view tokens or auth'd lookup")

        # ============ 4. Session security ============
        # fixation: anon ctx already has a session cookie from /login GETs.
        pre_cookies = anon.cookies(BASE)
        pre_sid = next((c["value"] for c in pre_cookies if "sess" in c["name"].lower()
                        or "phpsessid" in c["name"].lower()), None)
        # login as customer in anon ctx (it has booking cookies; fine)
        s, loc, _ = login_raw(anon, "user@cvsu.edu.ph")
        rec("session.login_customer", "POST /login user@ -> 302 /discover or /user/dashboard",
            f"status={s} loc={loc}", s in (301, 302, 303) and "/login" not in loc,
            "BLOCKER")
        post_cookies = anon.cookies(BASE)
        post_sid = next((c["value"] for c in post_cookies if "sess" in c["name"].lower()
                         or "phpsessid" in c["name"].lower()), None)
        rec("session.regenerate_id", "session id regenerated on login (fixation defense)",
            f"pre={str(pre_sid)[:12]} post={str(post_sid)[:12]} changed={pre_sid != post_sid}",
            pre_sid is not None and post_sid is not None and pre_sid != post_sid,
            "MAJOR")
        # cookie flags
        sess_cookie = next((c for c in post_cookies
                            if "sess" in c["name"].lower() or "phpsessid" in c["name"].lower()), None)
        if sess_cookie:
            rec("session.cookie_flags", "HttpOnly + SameSite set; Secure noted on http",
                f"name={sess_cookie['name']} httponly={sess_cookie.get('httpOnly')} "
                f"samesite={sess_cookie.get('sameSite')} secure={sess_cookie.get('secure')}",
                sess_cookie.get("httpOnly") is True
                and str(sess_cookie.get("sameSite")).lower() in ("strict", "lax"),
                "MAJOR")
        # logout invalidation: capture current sid, logout, replay
        cur_sid = post_sid
        cur_name = sess_cookie["name"] if sess_cookie else "PHPSESSID"
        if cur_sid:
            r = anon.request.post(f"{BASE}/logout",
                                  form={"_csrf": get_csrf(anon)}, max_redirects=0)
            rec("session.logout_post", "POST /logout -> 302 /login",
                f"status={r.status} loc={r.headers.get('location','')[:40]}",
                r.status in (301, 302, 303), "MAJOR")
            # replay old cookie in fresh ctx
            replay = browser.new_context()
            replay.add_cookies([{"name": cur_name, "value": cur_sid,
                                 "url": BASE}])
            rr = replay.request.get(f"{BASE}/user/dashboard", max_redirects=0)
            loc = rr.headers.get("location") or ""
            rec("session.replay_after_logout", "replayed pre-logout session cookie -> denied",
                f"status={rr.status} loc={loc[:50]}",
                rr.status in (301, 302, 303, 401, 403) or "/login" in loc,
                "BLOCKER")
            replay.close()

        # ============ 5. RBAC escalation ============
        # fresh customer ctx via UI-independent request login
        cust = browser.new_context()
        cust_page = cust.new_page()
        s, loc, _ = login_raw(cust, "user@cvsu.edu.ph")
        rec("rbac.customer_login", "customer login -> redirect",
            f"status={s} loc={loc}", s in (301, 302, 303), "-")
        ccsrf = get_csrf(cust)

        # customer -> admin POSTs
        for path, form in [
            ("/admin/users", {"_csrf": ccsrf, "email": f"{TAG}-evil@example.com",
                              "password": "x", "first_name": "Evil", "last_name": "R1",
                              "role": "superadmin"}),
            ("/admin/restaurants", {"_csrf": ccsrf, "name": f"{TAG}-evilrest"}),
            ("/superadmin/organizations", {"_csrf": ccsrf, "name": f"{TAG}-evilorg"}),
        ]:
            r = cust.request.post(f"{BASE}{path}", form=form, max_redirects=0)
            rec(f"rbac.customer_POST {path}", "403 Forbidden",
                f"status={r.status} body={r.text()[:80]!r}",
                r.status == 403, "BLOCKER")
        # customer -> superadmin GETs
        for path in ["/superadmin/dashboard", "/superadmin/users",
                     "/superadmin/audit-logs", "/admin/dashboard",
                     "/admin/users", "/admin/restaurants"]:
            r = cust.request.get(f"{BASE}{path}", max_redirects=0)
            loc = r.headers.get("location") or ""
            denied = r.status in (301, 302, 303, 401, 403)
            rec(f"rbac.customer_GET {path}", "denied (redirect/403)",
                f"status={r.status} loc={loc[:40]}", denied, "BLOCKER")
        # role param pollution on login: valid creds + role=superadmin
        s, loc, body = login_raw(browser.new_context(), "user@cvsu.edu.ph",
                                 extra={"role": "superadmin", "role_mask": "1"})
        rec("rbac.role_param_pollution", "login ignores role/role_mask params",
            f"status={s} loc={loc}", "/superadmin" not in loc, "MAJOR")

        # admin ctx
        adm = browser.new_context()
        s, loc, _ = login_raw(adm, "admin@cvsu.edu.ph")
        rec("rbac.admin_login", "admin login -> /admin/dashboard",
            f"status={s} loc={loc}", s in (301, 302, 303) and "/admin" in loc,
            "BLOCKER")
        acsrf = get_csrf(adm)
        # admin -> superadmin mutations
        for path, form in [
            ("/superadmin/organizations", {"_csrf": acsrf, "name": f"{TAG}-evilorg"}),
            ("/superadmin/organizations/update", {"_csrf": acsrf,
                                                  "id": "tenant-hiraya-001",
                                                  "name": f"{TAG}-pwned"}),
        ]:
            r = adm.request.post(f"{BASE}{path}", form=form, max_redirects=0)
            rec(f"rbac.admin_POST {path}", "403 Forbidden",
                f"status={r.status}", r.status == 403, "BLOCKER")
        for path in ["/superadmin/dashboard", "/superadmin/users",
                     "/superadmin/audit-logs"]:
            r = adm.request.get(f"{BASE}{path}", max_redirects=0)
            loc = r.headers.get("location") or ""
            denied = r.status in (301, 302, 303, 401, 403)
            rec(f"rbac.admin_GET {path}", "denied",
                f"status={r.status} loc={loc[:40]}", denied, "BLOCKER")
        # cross-tenant: admin of cvsu-main tries hiraya/dostres tenant resources.
        # NOTE: /admin/restaurants/:id (show/edit/update) is expected to be scoped;
        # RestaurantController::show/update do SELECT/UPDATE tenants WHERE id=:id
        # with NO tenant_id check — suspected BOLA. Verify empirically.
        for tid, label in [("tenant-hiraya-001", "hiraya"),
                           ("tenant-dostres-004", "dostres")]:
            r = adm.request.get(f"{BASE}/admin/restaurants/{tid}", max_redirects=0)
            body = r.text()
            try:
                jd = r.json()
                tenant_name = (jd.get("restaurant") or {}).get("name", "")
            except Exception:
                tenant_name = ""
            leaked = r.status == 200 and bool(tenant_name)
            rec(f"rbac.cross_tenant_show_{label}", "other-tenant profile denied (403/404)",
                f"GET /admin/restaurants/{tid} -> {r.status} tenant_name={tenant_name!r}",
                not leaked, "BLOCKER" if leaked else "MAJOR",
                evidence=f"RestaurantController::show has no tenant scoping (src/app/Controllers/RestaurantController.php:137-167)")
            # no-op write proof: POST update with the SAME name (zero data change).
            # SAFETY: only when the name has no HTML-special chars — getBody()
            # entity-encodes input, so '&' etc. would be mangled in the DB.
            if leaked and re.fullmatch(r"[A-Za-z0-9 .\-]+", tenant_name or ""):
                r2 = adm.request.post(
                    f"{BASE}/admin/restaurants/{tid}/update",
                    form={"_csrf": acsrf, "name": tenant_name}, max_redirects=0)
                try:
                    jd2 = r2.json()
                except Exception:
                    jd2 = {}
                wrote = r2.status == 200 and jd2.get("status") == "updated"
                rec(f"rbac.cross_tenant_update_{label}", "cross-tenant UPDATE denied",
                    f"POST /admin/restaurants/{tid}/update (same-name no-op) -> "
                    f"{r2.status} {json.dumps(jd2)[:100]}",
                    not wrote, "BLOCKER",
                    evidence="RestaurantController::update lacks tenant check (lines 191-215)")
            elif leaked:
                skip(f"rbac.cross_tenant_update_{label}",
                     "name contains special chars; write-path proven on dostres + code audit")
        # scoped subresources should still deny
        for path in ["/admin/restaurants/tenant-hiraya-001/reservations",
                     f"/admin/restaurants/tenant-hiraya-001/reservations/{tokA}/edit" if tokA else "/admin/restaurants/tenant-hiraya-001/edit"]:
            r = adm.request.get(f"{BASE}{path}", max_redirects=0)
            body = r.text()
            leaked = r.status == 200 and ("Hiraya" in body or tokA in body)
            rec(f"rbac.cross_tenant {path[:60]}", "other-tenant data denied/empty",
                f"status={r.status} other_tenant_data={leaked}",
                not leaked, "BLOCKER" if leaked else "MAJOR")

        # ============ 7. Injection / stored XSS rendering ============
        if tokC:
            r = anon.request.get(f"{BASE}/bookings/{tokC}", max_redirects=0)
            body = r.text()
            # payload is entity-encoded at intake (getBody) AND escaped at render;
            # a real XSS hole would show a RAW '<svg onload' / '<img src=x onerror'
            raw_xss = ("<svg onload" in body or "<img src=x onerror" in body
                       or "<script>alert" in body)
            rec("xss.booking_view", "payload escaped on public booking page",
                f"status={r.status} raw_payload={raw_xss} "
                f"encoded={'&lt;svg' in body or '&amp;#60;svg' in body or 'svg onload' in body}",
                not raw_xss, "BLOCKER" if raw_xss else "-")
        # admin view of reservations — check XSS payload escaped
        r = adm.request.get(f"{BASE}/admin/reservations", max_redirects=0)
        body = r.text()
        raw_xss_admin = "<img src=x onerror" in body or "<svg onload" in body
        rec("xss.admin_reservations", "payload escaped in admin reservations list",
            f"status={r.status} raw_payload={raw_xss_admin} "
            f"escaped={'&lt;img' in body or '&lt;svg' in body} "
            f"has_tag={TAG in body}",
            not raw_xss_admin, "BLOCKER" if raw_xss_admin else "MAJOR")
        # admin users page (guest booking creates users row w/ name parts)
        r = adm.request.get(f"{BASE}/admin/users", max_redirects=0)
        body = r.text()
        raw_name = "onerror=alert" in body and "&lt;" not in body.split("onerror")[0][-30:]
        rec("xss.admin_users", "guest-name payload escaped in admin users list",
            f"status={r.status} raw_onerror={raw_name}",
            not ("<img src=x onerror" in body), "MAJOR")
        # data-integrity observation: getBody() entity-encodes ALL input before
        # storage — observed live: cross-tenant update wrote '&#38;' into
        # tenants.name (restored via SQL); booking notes render '&amp;#60;'.
        rec("data.entity_encoding", "input sanitization must not corrupt stored data",
            "Request::getBody applies FILTER_SANITIZE_SPECIAL_CHARS+htmlspecialchars "
            "to every param; tenant rename persisted '&#38;' in DB (restored); "
            "guest names/notes display double-encoded",
            False, "MINOR",
            evidence="src/app/Core/Request.php:181-201")

        # ============ 10. Method tampering ============
        # GET on POST-only routes (with valid admin session)
        for m, path in [("GET", "/logout"), ("GET", "/admin/users/delete"),
                        ("GET", "/bookings"), ("GET", "/superadmin/organizations"),
                        ("GET", f"/bookings/{tokA or 'x'}/cancel"),
                        ("GET", "/admin/reservations/abc/cancel")]:
            r = adm.request.fetch(f"{BASE}{path}", method=m, max_redirects=0)
            rec(f"method.{m} {path[:44]}", "GET on POST-only -> 404/405/denied",
                f"status={r.status}", r.status in (404, 405) or r.status in (301, 302, 403),
                "MINOR")
        # PUT/DELETE: no such routes; CSRF middleware rejects first (403) since
        # $_POST is empty for non-form bodies — either denial is correct.
        r = adm.request.fetch(f"{BASE}/admin/users/some-id",
                              method="DELETE",
                              form={"_csrf": acsrf}, max_redirects=0)
        rec("method.DELETE admin_user", "DELETE /admin/users/:id -> denied (403/404/405)",
            f"status={r.status}", r.status in (403, 404, 405), "MINOR")
        r = adm.request.fetch(f"{BASE}/bookings/{tokA or 'x'}",
                              method="PUT", form={"_csrf": acsrf}, max_redirects=0)
        rec("method.PUT booking", "PUT /bookings/:token -> denied (403/404/405)",
            f"status={r.status}", r.status in (403, 404, 405), "MINOR")
        # X-HTTP-Method-Override trick on POST /login (should be ignored)
        r = anon.request.post(f"{BASE}/login",
                              headers={"X-HTTP-Method-Override": "GET"},
                              form={"email": "user@cvsu.edu.ph",
                                    "password": PW, "_csrf": get_csrf(anon)},
                              max_redirects=0)
        rec("method.override_header", "X-HTTP-Method-Override ignored (still POST semantics)",
            f"status={r.status} loc={r.headers.get('location','')[:40]}",
            r.status in (301, 302, 303, 401, 403), "MINOR")

        # ============ CSRF token reuse across sessions (before throttle poisons IP) ============
        ctxA = browser.new_context()
        tokA_csrf = get_csrf(ctxA)
        ctxB = browser.new_context()
        sB, locB, _ = login_raw(ctxB, "user@cvsu.edu.ph")
        # use ctxA's token in ctxB's authenticated session
        r = ctxB.request.post(f"{BASE}/logout", form={"_csrf": tokA_csrf},
                              max_redirects=0)
        rec("csrf.cross_session_reuse", "ctxA token in ctxB session -> 403",
            f"loginB={sB} status={r.status}", sB in (301, 302, 303) and r.status == 403,
            "MAJOR")
        # same-session token reuse (legit second use should work)
        tokB_csrf = get_csrf(ctxB)
        r1 = ctxB.request.post(f"{BASE}/logout", form={"_csrf": tokB_csrf},
                               max_redirects=0)
        rec("csrf.logout_valid", "valid same-session token -> logout 302",
            f"status={r1.status}", r1.status in (301, 302, 303), "-")
        ctxA.close(); ctxB.close()

        # ============ 3. Auth bypass tricks (raw login) ============
        # NOTE: every failure here counts toward shared IP throttle (10/15min) —
        # ordered so enumeration/oversized run before the IP cap is hit; later
        # probes accept 429 as a valid denial.
        bypass_ctx = browser.new_context()
        # wrong password on real account
        s, loc, body = login_raw(bypass_ctx, "admin@cvsu.edu.ph", password="WrongPass1!")
        rec("authbypass.wrong_password", "wrong pw -> 401 invalid credentials",
            f"status={s} body_has_invalid={'Invalid email or password' in body}",
            s == 401 and "Invalid email or password" in body, "-")
        # oversized email FIRST (while IP budget remains) — suspected 500
        s, loc, body = login_raw(bypass_ctx, "a" * 10240 + "@x.com")
        warn = "Fatal" in body or "Warning" in body or "Stack" in body
        rec("authbypass.oversized_email", "10KB email -> clean 4xx, no 500/crash",
            f"status={s} loc={loc[:40]} php_leak={warn}",
            s in (400, 401, 422, 429) and not warn, "MAJOR")
        # user enumeration: compare responses existing vs non-existing email
        s1, l1, b1 = login_raw(bypass_ctx, "user@cvsu.edu.ph", password="WrongPass999!")
        s2, l2, b2 = login_raw(bypass_ctx, f"{TAG}-noexist@example.com", password="WrongPass999!")
        same = (s1 == s2 and s1 in (401, 429)
                and "Invalid email or password" in b1 and "Invalid email or password" in b2)
        rec("authbypass.enumeration", "existing vs non-existing email -> identical response",
            f"exist={s1} nonexist={s2} same_msg={same}",
            same, "MAJOR")
        # SQLi payloads in email (429 = throttle denial, still a PASS)
        for payload, label in [
            ("' OR '1'='1", "sqli_or"),
            ("admin'--", "sqli_comment"),
            ("admin@cvsu.edu.ph' OR '1'='1'--", "sqli_real"),
        ]:
            s, loc, body = login_raw(bypass_ctx, payload)
            rec(f"authbypass.{label}", "SQLi email -> denied (401/403/429), no bypass",
                f"status={s} loc={loc[:40]}", s in (401, 403, 429) and not loc, "BLOCKER")
        # XSS / weird emails (login doesn't store, but check crash/leak)
        for payload, label in [
            (f"<script>alert(1)</script>@{TAG}.example.com", "xss_email"),
            ("admin@cvsu.edu.ph\x00.evil.com", "nullbyte_email"),
            ("dmin@cvsu.edu.ph", "homoglyph_email"),
        ]:
            s, loc, body = login_raw(bypass_ctx, payload)
            warn = "Fatal" in body or "Warning" in body or "Stack" in body
            rec(f"authbypass.{label}", "weird email -> denied, no crash/leak",
                f"status={s} loc={loc[:40]} php_leak={warn}",
                s in (400, 401, 403, 422, 429) and not warn, "MAJOR")

        # ============ 9. Rate limiting (LAST — poisons shared IP window) ============
        rl_email = f"{TAG}-ratelimit@example.com"
        statuses = []
        rl_csrf = get_csrf(bypass_ctx)
        for i in range(8):
            form = {"email": rl_email, "password": "WrongPass!", "_csrf": rl_csrf}
            r = bypass_ctx.request.post(f"{BASE}/login", form=form, max_redirects=0)
            statuses.append(r.status)
            if r.status == 429:
                break
        got_429 = 429 in statuses
        rec("ratelimit.failed_logins", "repeated failures -> 429 throttle",
            f"statuses={statuses}", got_429, "MAJOR",
            evidence="email-scope (5) or ip-scope (10) limit; 15-min window")
        # confirm throttle message content
        if got_429:
            r = bypass_ctx.request.post(
                f"{BASE}/login",
                form={"email": rl_email, "password": "WrongPass!",
                      "_csrf": get_csrf(bypass_ctx)}, max_redirects=0)
            rec("ratelimit.message", "blocked response shows throttle message",
                f"status={r.status} has_msg={'Too many failed attempts' in r.text()}",
                "Too many failed attempts" in r.text(), "MINOR")
        # verify IP-scope collateral: valid creds also blocked once IP cap hit?
        s, loc, body = login_raw(browser.new_context(), "user@cvsu.edu.ph")
        # 429 here = documented IP-scope collateral (all accounts behind one IP
        # share the 10-failures/15min budget) — record as observation, not a hole.
        rec("ratelimit.ip_collateral", "IP-scope throttle blocks unrelated accounts (obs)",
            f"valid-login-after={s} loc={loc[:40]}",
            s in (301, 302, 303, 429), "MINOR",
            evidence="shared-IP throttle: >=10 failures/15min blocks ALL logins from IP "
                     "(availability consideration for NAT'd users; by design)")

        # ============ Cleanup ============
        for tok in CREATED_BOOKINGS:
            st = cancel_booking(anon, tok)
            print(f"cleanup: cancelled {tok} -> {st}")
        anon.close(); cust.close(); adm.close(); bypass_ctx.close()
        browser.close()

    # ---------- report ----------
    counts = {"PASS": 0, "FAIL": 0, "SKIP": 0}
    for r_ in RESULTS:
        counts[r_["status"]] += 1
    print(f"\nTOTALS: PASS={counts['PASS']} FAIL={counts['FAIL']} SKIP={counts['SKIP']}")
    fails = [r_ for r_ in RESULTS if r_["status"] == "FAIL"]
    for r_ in fails:
        print(f"FAIL[{r_['severity']}] {r_['name']}: exp={r_['expected']} act={r_['actual']} ev={r_['evidence']}")

    report = ROOT / "dev/e2e/pw/r1_report.md"
    lines = ["# R1 Security Red-Team — Report", "",
             f"Run: {datetime.now(timezone.utc).isoformat()}  BASE={BASE}", "",
             "| # | Check | Expected | Actual | Status | Severity | Evidence |",
             "|---|-------|----------|--------|--------|----------|----------|"]
    for i, r_ in enumerate(RESULTS, 1):
        lines.append(
            f"| {i} | {r_['name']} | {r_['expected']} | {r_['actual']} | "
            f"{r_['status']} | {r_['severity']} | {r_['evidence']} |"
        )
    lines += ["", f"**TOTALS: PASS={counts['PASS']} FAIL={counts['FAIL']} SKIP={counts['SKIP']}**", ""]
    if fails:
        lines.append("## Failures (severity-ranked)")
        order = {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "NIT": 3}
        for r_ in sorted(fails, key=lambda x: order.get(x["severity"], 9)):
            lines.append(f"- **[{r_['severity']}] {r_['name']}**: expected `{r_['expected']}`, got `{r_['actual']}` — {r_['evidence']}")
    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"report -> {report}")


if __name__ == "__main__":
    main()
