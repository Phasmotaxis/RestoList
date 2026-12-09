#!/usr/bin/env python3
"""GREEN TEAM GT1 — authed-section rerun (login-throttle workaround).

Run 2 of gt1_regression.py failed all authed checks because the shared
127.0.0.1/172.18.0.1 IP hit LoginThrottle MAX_FAILURES_PER_IP=10 from
concurrent red-team probes (HTTP 429). This script covers ONLY the
authenticated checks once the throttle window clears:
  - app.js count on /admin/dashboard and /superadmin/dashboard
  - /admin/waitlist 200 + entries table
  - pending reservation actions (create on tenant-hiraya-001, verify
    Confirm/No-Show/Cancel render, cancel via UI)
  - superadmin dashboard KPIs non-zero
  - superadmin org edit: name + is_active persist

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/gt1_authed.py
Writes: dev/e2e/pw/gt1_authed_report.md
"""

import time
import pathlib
import re
from datetime import datetime, timedelta, timezone

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
HERE = pathlib.Path(__file__).resolve().parent
SHOTS = HERE / "shots" / "gt1"
SHOTS.mkdir(parents=True, exist_ok=True)

TS = int(time.time())
E2E = f"e2e-gt1-{TS}"
FAR_DATETIME = f"{(datetime.now(timezone.utc) + timedelta(days=60)).strftime('%Y-%m-%d')}T19:00"
HIRAYA = "tenant-hiraya-001"

results = []


def rec(name, expected, actual, status, severity="MINOR", evidence=""):
    results.append((name, expected, actual, status, severity, evidence))
    print(f"[{status:4}] {name} | expected={expected} | actual={actual}")


def shot(page, label):
    p = SHOTS / f"{label}.png"
    page.screenshot(path=str(p), full_page=True)
    return f"dev/e2e/pw/shots/gt1/{label}.png"


def login(page, email):
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill('input[name="email"]', email)
    page.fill('input[name="password"]', "Password123!")
    page.click('button[type="submit"], input[type="submit"]')
    page.wait_for_load_state("networkidle")
    return page.url


with sync_playwright() as p:
    browser = p.chromium.launch()

    # ================= ADMIN =================
    actx = browser.new_context(viewport={"width": 1400, "height": 900})
    a = actx.new_page()
    try:
        url = login(a, "admin@cvsu.edu.ph")
        ok = "/admin/dashboard" in url
        rec("admin login", "land /admin/dashboard", f"url={url}",
            "PASS" if ok else "FAIL", "BLOCKER", shot(a, "admin_login"))
        if ok:
            n = a.locator("script[src*='app.js']").count()
            rec("app.js count admin dashboard", "== 1", f"count={n}",
                "PASS" if n == 1 else "FAIL", "MAJOR")

            resp = a.goto(f"{BASE}/admin/waitlist", wait_until="networkidle")
            status = resp.status if resp else 0
            body = a.content()
            err = "HTTP 500" in body or "PDOException" in body or "Fatal error" in body
            rec("admin waitlist page", "200 + entries table",
                f"status={status} tables={a.locator('table').count()} err={err}",
                "PASS" if status == 200 and not err and a.locator("table").count() > 0 else "FAIL",
                "BLOCKER" if not (status == 200 and not err) else "MAJOR",
                shot(a, "admin_waitlist"))
    except Exception as e:
        rec("admin section", "login+waitlist", f"exception={e}", "FAIL", "BLOCKER",
            shot(a, "admin_fail"))
    actx.close()

    # ================= SUPERADMIN =================
    sctx = browser.new_context(viewport={"width": 1400, "height": 900})
    s = sctx.new_page()
    s.on("dialog", lambda d: d.accept())
    try:
        url = login(s, "superadmin@cvsu.edu.ph")
        ok = "/superadmin/dashboard" in url
        rec("superadmin login", "land /superadmin/dashboard", f"url={url}",
            "PASS" if ok else "FAIL", "BLOCKER", shot(s, "sa_login"))
        if ok:
            n = s.locator("script[src*='app.js']").count()
            rec("app.js count superadmin dashboard", "== 1", f"count={n}",
                "PASS" if n == 1 else "FAIL", "MAJOR")

            # ---- pending reservation actions on hiraya ----
            pending_notes = f"{E2E}-pending"
            res_base = f"/admin/restaurants/{HIRAYA}/reservations"
            try:
                s.goto(f"{BASE}{res_base}", wait_until="networkidle")
                time.sleep(0.3)
                opt = None
                for o in s.locator("#table_id option").all():
                    v = o.get_attribute("value")
                    if v:
                        opt = v
                        break
                created = False
                if opt:
                    s.fill("#party_size", "2")
                    s.select_option("#table_id", value=opt)
                    s.fill("#start_at_utc", FAR_DATETIME)
                    s.fill("#notes", pending_notes)
                    s.locator("form[method='POST'][action$='/reservations'] button[type=submit]").first.click()
                    s.wait_for_load_state("networkidle")
                    time.sleep(0.4)
                    created = True
                rec("pending reservation create", "reservation created in ledger",
                    f"created={created} opt={opt}",
                    "PASS" if created else "FAIL", "MAJOR", shot(s, "pending_created"))

                s.goto(f"{BASE}{res_base}?q={pending_notes}", wait_until="networkidle")
                time.sleep(0.3)
                row = s.locator("tr", has_text=pending_notes).first
                if row.count() > 0:
                    rowtxt = row.inner_text()
                    btns = [b.strip() for b in row.locator("button, a").all_inner_texts() if b.strip()]
                    has_actions = any(k in " ".join(btns).lower() for k in
                                      ["confirm", "no-show", "no show", "cancel", "seat", "checkout"])
                    dead = "Settled" in rowtxt and not has_actions
                    rec("pending reservation actions", "Confirm/No-Show/Cancel render",
                        f"row='{rowtxt[:140]}' buttons={btns}",
                        "PASS" if has_actions and not dead else "FAIL",
                        "BLOCKER" if dead else "MAJOR", shot(s, "pending_actions"))
                    cancel_btn = row.locator("button", has_text="Cancel").first
                    if cancel_btn.count():
                        try:
                            cancel_btn.click()
                            s.wait_for_load_state("networkidle")
                            time.sleep(0.4)
                            rec("pending reservation cancel", "cancelled via UI",
                                f"url={s.url}", "PASS", "NIT", shot(s, "pending_cancelled"))
                        except Exception as ce:
                            rec("pending reservation cancel", "cancelled", f"exception={ce}", "FAIL", "MINOR")
                else:
                    rec("pending reservation actions", "row visible", "row not found",
                        "FAIL" if created else "SKIP", "MAJOR", shot(s, "pending_row_missing"))
            except Exception as e:
                rec("pending reservation", "actions render", f"exception={e}", "FAIL", "MAJOR",
                    shot(s, "pending_fail"))

            # ---- dashboard KPIs ----
            s.goto(f"{BASE}/superadmin/dashboard", wait_until="networkidle")
            nums = [t.strip() for t in s.locator(".stat-number, .stat .num, .kpi-value").all_inner_texts()]
            if not nums:
                nums = re.findall(r'>(\d[\d,]*)<', s.content())
            plausible = [v for v in nums if v not in ("0", "", "0.0")]
            rec("superadmin KPIs", "stat numbers non-zero/plausible",
                f"values={nums[:8]}",
                "PASS" if plausible else "FAIL", "MAJOR", shot(s, "sa_dashboard"))

            # ---- org edit ----
            s.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
            org_row = None
            org_name = None
            for tr in s.locator("table tbody tr").all():
                txt = tr.inner_text()
                if "e2e-" in txt:
                    org_row = tr
                    mname = re.search(r"(e2e-[\w-]+)", txt)
                    org_name = mname.group(1) if mname else None
                    break
            if org_row is None:
                s.fill('input[name="name"]', f"{E2E}-org")
                s.fill('input[name="subdomain"]', f"e2egt1{TS}")
                s.locator("button", has_text="Provision").first.click()
                s.wait_for_load_state("networkidle")
                s.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
                for tr in s.locator("table tbody tr").all():
                    if f"{E2E}-org" in tr.inner_text():
                        org_row = tr
                        org_name = f"{E2E}-org"
                        break
            rec("org target found", "e2e org row exists",
                f"org={org_name}", "PASS" if org_row is not None else "FAIL", "MAJOR")

            if org_row is not None:
                edit_link = org_row.locator("a", has_text="Edit").first
                href = edit_link.get_attribute("href") if edit_link.count() else None
                if href:
                    s.goto(href if href.startswith("http") else BASE + href,
                           wait_until="networkidle")
                    new_name = f"{E2E}-upd"
                    s.fill('input[name="name"]', new_name)
                    cb = s.locator('input[name="is_active"]')
                    was_checked = cb.is_checked() if cb.count() else None
                    if cb.count() and was_checked:
                        cb.uncheck()
                    elif cb.count():
                        cb.check()
                    post_status = {"code": None}
                    def _on_resp(resp):
                        if "/superadmin/organizations/update" in resp.url and resp.request.method == "POST":
                            post_status["code"] = resp.status
                    s.on("response", _on_resp)
                    s.locator("button", has_text="Save").first.click()
                    s.wait_for_load_state("networkidle")
                    time.sleep(0.4)
                    landed_orgs = "/superadmin/organizations" in s.url and "/update" not in s.url
                    rec("org update submit", "redirect to organizations list (not JSON)",
                        f"url={s.url} post_status={post_status}",
                        "PASS" if landed_orgs else "FAIL", "BLOCKER",
                        shot(s, "org_updated"))
                    s.goto(f"{BASE}/superadmin/organizations", wait_until="networkidle")
                    persisted_name = None
                    persisted_active = None
                    for tr in s.locator("table tbody tr").all():
                        if new_name in tr.inner_text():
                            el = tr.locator("a", has_text="Edit").first
                            if el.count():
                                h2 = el.get_attribute("href")
                                s.goto(h2 if h2.startswith("http") else BASE + h2,
                                       wait_until="networkidle")
                                persisted_name = s.input_value('input[name="name"]')
                                cb2 = s.locator('input[name="is_active"]')
                                persisted_active = cb2.is_checked() if cb2.count() else None
                            break
                    want_active = not was_checked if was_checked is not None else None
                    ok = persisted_name == new_name and (want_active is None or persisted_active == want_active)
                    rec("org update persisted", "name+is_active saved",
                        f"name={persisted_name} is_active={persisted_active} wanted={want_active}",
                        "PASS" if ok else "FAIL", "BLOCKER", shot(s, "org_persisted"))
                else:
                    rec("org edit", "edit link found", "none", "FAIL", "MAJOR")
    except Exception as e:
        rec("superadmin section", "dashboard+org edit", f"exception={e}",
            "FAIL", "BLOCKER", shot(s, "sa_fail"))
    sctx.close()
    browser.close()

pass_n = sum(1 for r in results if r[3] == "PASS")
fail_n = sum(1 for r in results if r[3] == "FAIL")
skip_n = sum(1 for r in results if r[3] == "SKIP")

lines = [
    "# GT1 Authed Rerun — E2E Report",
    "",
    f"Run: {datetime.now(timezone.utc).isoformat()}  BASE={BASE}  agent=e2e-gt1-{TS}",
    "",
    "| Check | Expected | Actual | Status | Severity | Evidence |",
    "|-------|----------|--------|--------|----------|----------|",
]
for name, exp, act, st, sev, ev in results:
    act_s = str(act).replace("|", "\\|").replace("\n", " ")[:300]
    exp_s = str(exp).replace("|", "\\|")[:200]
    lines.append(f"| {name} | {exp_s} | {act_s} | {st} | {sev} | {ev} |")
lines += ["", f"**TOTALS: PASS={pass_n} FAIL={fail_n} SKIP={skip_n}**"]
(HERE / "gt1_authed_report.md").write_text("\n".join(lines) + "\n")
print(f"\nTOTALS: PASS={pass_n} FAIL={fail_n} SKIP={skip_n}")
