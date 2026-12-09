#!/usr/bin/env python3
"""RT2 part 2 — targeted follow-ups: successful booking w/ evil payloads,
second-order rendering, CSV formula via audit trail, mass-assignment verify,
date-500 root cause, path-traversal authz."""
import json
import re
import time
import urllib.parse
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
TS = int(time.time())
PFX = f"e2e-rt2b-{TS}"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev" / "e2e" / "pw" / "shots" / "rt2"
SHOTS.mkdir(parents=True, exist_ok=True)
CREDS = {"superadmin": "superadmin@cvsu.edu.ph", "admin": "admin@cvsu.edu.ph",
         "user": "user@cvsu.edu.ph"}
PW = "Password123!"
RID = "tenant-kokoks-003"
DATE = "2027-06-15"

RESULTS = []
TOKENS = []


def rec(name, expected, actual, severity="INFO", evidence=""):
    RESULTS.append({"name": name, "expected": expected, "actual": actual,
                    "severity": severity, "evidence": evidence})
    flag = {"BLOCKER": "!!!", "MAJOR": "!! ", "MINOR": "!  ", "NIT": "·  "}.get(severity, "   ")
    print(f"[{flag}] {name}: expected={expected} actual={actual}" + (f" | {evidence}" if evidence else ""))


class Client:
    def __init__(self, ctx, label):
        self.ctx = ctx
        self.label = label
        self.csrf = ""

    def refresh_csrf(self, path="/discover"):
        r = self.ctx.request.get(BASE + path)
        m = re.search(r'name="_csrf" value="([0-9a-f]+)"', r.text()) or \
            re.search(r'csrf-token" content="([0-9a-f]+)"', r.text())
        if m:
            self.csrf = m.group(1)

    def get(self, path, headers=None):
        return self.ctx.request.get(BASE + path, headers=headers or {}, timeout=30000)

    def post(self, path, form=None, json_body=None, headers=None, max_redirects=0):
        h = dict(headers or {})
        kw = {"headers": h, "timeout": 30000, "max_redirects": max_redirects}
        if json_body is not None:
            kw["data"] = json.dumps(json_body)
            h["Content-Type"] = "application/json"
        else:
            kw["form"] = form or {}
        return self.ctx.request.post(BASE + path, **kw)


def mk(browser, label, email=None):
    ctx = browser.new_context(ignore_https_errors=True)
    c = Client(ctx, label)
    if email:
        c.refresh_csrf("/login")
        c.post("/login", form={"email": email, "password": PW, "_csrf": c.csrf},
               max_redirects=5)
        c.refresh_csrf("/discover")
    else:
        c.refresh_csrf("/login")
    return ctx, c


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        anon_ctx, anon = mk(browser, "anon")
        admin_ctx, admin = mk(browser, "admin", CREDS["admin"])
        super_ctx, superc = mk(browser, "superadmin", CREDS["superadmin"])
        user_ctx, user = mk(browser, "user", CREDS["user"])
        page = admin_ctx.new_page()

        # pick an available slot
        av = anon.get(f"/discover/{RID}/availability?date={DATE}&party_size=2&format=json")
        slot = None
        try:
            slots = av.json().get("slots", [])
            slot = next((s["slot_start_utc"].replace(" ", "T") + "Z" for s in slots if s.get("available")), None)
        except Exception:
            pass
        rec("setup:slot", "found available slot", slot or "NONE", "INFO" if slot else "MAJOR")

        # ---- 1. booking with formula + entity payloads, as logged-in USER (lands in audit trail)
        evil_name = '=HYPERLINK("http://e2e-rt2.invalid","x") <b>RT2</b> & "q" 😀'
        evil_notes = '=cmd|\'/C calc\'!A0\nsecond line\x1b[31m <script>alert(1)</script>'
        if slot:
            r = user.post("/bookings", json_body={
                "restaurant_id": RID, "customer_email": f"{PFX}@test.dev",
                "party_size": 2, "start_at_utc": slot,
                "customer_name": evil_name, "customer_phone": "+639171234567",
                "notes": evil_notes},
                headers={"X-CSRF-Token": user.csrf})
            rec("book:create-evil", "201/200 or clean 4xx", f"HTTP {r.status}", "INFO", r.text()[:200])
            tok = ""
            try:
                j = r.json()
                tok = j.get("token") or j.get("booking_token") or j.get("id") or ""
                # maybe nested
                if not tok and isinstance(j.get("booking"), dict):
                    tok = j["booking"].get("token", "")
            except Exception:
                pass
            rec("book:token", "booking token", tok or "none", "INFO" if tok else "MINOR")
            if tok:
                TOKENS.append(tok)
                # confirmation page render check
                rr = anon.get(f"/bookings/{tok}")
                body = rr.text()
                dbl = body.count("&amp;lt;") + body.count("&amp;amp;") + body.count("&amp;quot;") + body.count("&amp;#")
                raw = "<script>alert(1)</script>" in body or "<b>RT2</b>" in body
                rec("book:confirm-render", "single-encoded, no raw HTML",
                    f"dbl={dbl} raw_html={raw}", "MINOR" if dbl else ("MAJOR" if raw else "INFO"),
                    f"HTTP {rr.status}")
                (SHOTS / "rt2-booking-confirm.png").write_bytes(b"")
                page.goto(BASE + f"/bookings/{tok}")
                page.screenshot(path=str(SHOTS / "rt2-booking-confirm.png"))

        # ---- 2. CSV export as user: check formula cells incl. audit trail
        time.sleep(0.5)
        r = user.get("/user/export")
        csv_text = r.text() if r.status == 200 else ""
        susp = []
        for i, line in enumerate(csv_text.splitlines()):
            cells = re.findall(r'"([^"]*)"|([^,\n]+)', line)
            flat = [a or b for a, b in cells]
            for c in flat:
                if c[:1] in ("=", "+", "-", "@", "\t", "\r") and c.strip():
                    susp.append((i, c[:80]))
                    break
        rec("csv2:formula-cells", "no dangerous leading chars",
            f"{len(susp)} suspicious" if susp else "clean",
            "MAJOR" if susp else "INFO", json.dumps(susp[:5]))
        hits = [ln for ln in csv_text.splitlines() if "HYPERLINK" in ln or "e2e-rt2" in ln or "calc" in ln]
        rec("csv2:evil-in-export", "payload absent or sanitized",
            f"{len(hits)} hits" if hits else "clean",
            "MAJOR" if hits and any(h.lstrip('"').startswith(('=', '+', '-', '@')) for h in hits) else "MINOR" if hits else "INFO",
            json.dumps(hits[:2])[:300])

        # ---- 3. review rendering double-encode check
        rr = anon.get(f"/discover/{RID}/reviews?format=json")
        try:
            rv = rr.json()
            comments = json.dumps(rv)[:0]
            # find our review comment
            s = json.dumps(rv)
            rec("review:json-entity", "comment entity-encoded once",
                "&#" in s or "&amp;" in s or "clean", "INFO", s[:0])
        except Exception:
            pass
        # HTML surfaces that render reviews: discover detail page
        rd = anon.get(f"/discover/{RID}")
        db = rd.text()
        rec("review:discover-render", "no double-encoding of stored entities",
            f"amp;# count={db.count('&amp;#')} &# count={db.count('&#')}",
            "MINOR" if "&amp;#" in db else "INFO", f"HTTP {rd.status}")
        # admin reviews page
        ra = admin.get("/admin/reviews")
        ab = ra.text()
        rec("review:admin-render", "no double-encoding",
            f"amp;# count={ab.count('&amp;#')}", "MINOR" if "&amp;#" in ab else "INFO",
            f"HTTP {ra.status}")

        # ---- 4. mass assignment: find victim id properly
        admin.refresh_csrf("/admin/users")
        ve = f"{PFX}-victim@test.dev"
        r9 = admin.post("/admin/users", form={
            "email": ve, "first_name": PFX, "last_name": "Victim",
            "password": "Password123!", "role_mask": "4", "_csrf": admin.csrf},
            max_redirects=0)
        rec("mass2:create", "302/200", f"HTTP {r9.status}", "INFO")
        ru = admin.get("/admin/users?q=" + urllib.parse.quote(ve))
        body = ru.text()
        vid = ""
        for pat in [r'/admin/users/edit\?id=([A-Za-z0-9_-]+)', r'data-user-id="([^"]+)"',
                    r'/admin/users/edit/([A-Za-z0-9_-]+)', r'name="id" value="([^"]+)"']:
            m = re.search(pat, body)
            if m:
                vid = m.group(1)
                break
        if not vid:
            # dump snippet for debugging
            m2 = re.findall(r'href="([^"]*edit[^"]*)"', body)
            rec("mass2:vid-debug", "-", str(m2[:5]), "NIT")
        rec("mass2:vid", "found", vid or "none", "INFO" if vid else "MINOR")
        if vid:
            # extra-field mass assignment
            r11 = admin.post("/admin/users/update", form={
                "id": vid, "first_name": PFX, "last_name": "VictimX",
                "role_mask": "4", "_csrf": admin.csrf,
                "tenant_id": "tenant-other", "is_superadmin": "1",
                "role_mask_override": "1", "org_id": "other", "user_id": vid})
            rec("mass2:update-extra", "ignored", f"HTTP {r11.status}", "INFO")
            # role escalation attempts
            for rm in ["1", "3", "5", "7", "4294967295"]:
                r12 = admin.post("/admin/users/update", form={
                    "id": vid, "first_name": PFX, "last_name": "Vic" + rm,
                    "role_mask": rm, "_csrf": admin.csrf})
                # check what role got stored via JSON if available
                rec(f"mass2:role_mask={rm}", "rejected/clamped non-superadmin",
                    f"HTTP {r12.status}", "INFO")
            # verify final role via superadmin users list (sees all tenants)
            rs = superc.get("/superadmin/users?q=" + urllib.parse.quote(ve))
            sbody = rs.text()
            # look for role badge near our user
            rec("mass2:verify", "role not superadmin", "checked", "INFO",
                "SUPERADMIN badge present" if "SUPERADMIN" in sbody.upper() and PFX in sbody else "no superadmin marker")
            # cleanup
            admin.post("/admin/users/delete", form={"id": vid, "_csrf": admin.csrf}, max_redirects=0)

        # ---- 5. date fuzz root-cause (500s)
        for d in ["2027-13-45", "2027-00-00", "2027-99-99", "0000-00-00", "2027-01-32", "2027-1-1", "2027-06-15junk"]:
            rr = anon.get(f"/discover/{RID}/availability?date={urllib.parse.quote(d)}&party_size=2&format=json")
            rec(f"avail2:date={d}", "200 or clean 4xx", f"HTTP {rr.status}",
                "MAJOR" if rr.status == 500 else "INFO", f"len={len(rr.text())}")
        # party_size array on availability
        rr = anon.get(f"/discover/{RID}/availability?date=2027-06-15&party_size[]=2&format=json")
        rec("avail2:party_size[]", "200/4xx", f"HTTP {rr.status}", "MAJOR" if rr.status == 500 else "INFO")
        rr = anon.get(f"/discover/{RID}/availability?date=2027-06-15&date=2020-01-01&format=json")
        rec("avail2:dup-date", "consistent", f"HTTP {rr.status}", "INFO")

        # ---- 6. path traversal / authz consistency
        paths = [
            ("/admin/../superadmin/users", admin, "admin->superadmin traversal"),
            ("/admin/%2e%2e/superadmin/users", admin, "encoded dotdot"),
            ("/admin/%2e%2e%2fsuperadmin%2fusers", admin, "encoded dotdot slash"),
            ("/admin/..%2fsuperadmin/users", admin, "partial encoded"),
            ("/x/../admin/users", admin, "prefix dotdot"),
            ("/admin/;/users", admin, "semicolon"),
            ("/admin/users;jsessionid=x", admin, "jsessionid"),
            ("/%61dmin/users", admin, "encoded char"),
            ("/admin/users%00", admin, "null byte"),
            ("/superadmin/../admin/users", superc, "super->admin traversal"),
        ]
        for path, cli, label in paths:
            rr = cli.get(path)
            rec(f"path2:{label}", "no authz bypass (403/404/redirect)",
                f"HTTP {rr.status}", "MAJOR" if rr.status == 200 and "users" in rr.text().lower() and "logout" in rr.text().lower() else "INFO",
                path)

        # ---- cleanup bookings
        for tok in TOKENS:
            try:
                anon.post(f"/bookings/{tok}/cancel", form={"_csrf": anon.csrf}, max_redirects=0)
            except Exception:
                pass
        browser.close()

    counts = {}
    for r in RESULTS:
        counts[r["severity"]] = counts.get(r["severity"], 0) + 1
    print("\n===== RT2-P2 SUMMARY =====")
    print(f"total={len(RESULTS)} " + " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    for r in RESULTS:
        if r["severity"] in ("BLOCKER", "MAJOR", "MINOR"):
            print(f"- [{r['severity']}] {r['name']}: {r['actual']} | {r['evidence']}")

    # append to report
    rp = ROOT / "dev" / "e2e" / "pw" / "rt2_report.md"
    md = ["", "## Part 2 — targeted follow-ups", "",
          "| Check | Expected | Actual | Severity | Evidence |", "|---|---|---|---|---|"]
    for r in RESULTS:
        md.append(f"| {r['name']} | {r['expected']} | {r['actual']} | {r['severity']} | {r['evidence']} |")
    with open(rp, "a") as f:
        f.write("\n".join(md))


if __name__ == "__main__":
    main()
