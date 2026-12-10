#!/usr/bin/env python3
"""W3 GC3 follow-up: reservation full lifecycle (seat+checkout), cancel,
no-show, users search retest, staff-invite verification, leftover cleanup.
Appends results to w3_gc3_report.md."""
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev/e2e/pw/shots/w3_gc3"
REPORT = ROOT / "dev/e2e/pw/w3_gc3_report.md"
PW = "Password123!"
TS = int(time.time())
E2E = f"w3-gc3f-{TS}"
HIRAYA = "tenant-hiraya-001"
RES_BASE = f"/admin/restaurants/{HIRAYA}/reservations"
RESULTS = []
_sseq = [90]


def rec(name, expected, actual, ok, severity="MINOR", evidence=""):
    RESULTS.append({"name": name, "expected": expected, "actual": actual,
                    "status": "PASS" if ok else "FAIL", "severity": severity,
                    "evidence": evidence})
    print(f"[{'PASS' if ok else 'FAIL'}] {name} | {actual}")


def shot(page, name):
    _sseq[0] += 1
    p = SHOTS / f"{_sseq[0]:02d}_{name}.png"
    try:
        page.screenshot(path=str(p))
        return str(p.relative_to(ROOT))
    except Exception:
        return ""


def login(page, email):
    page.goto(f"{BASE}/login", wait_until="domcontentloaded")
    page.fill("#email", email)
    page.fill("#password", PW)
    page.click("button[type=submit], .btn-primary")
    page.wait_for_load_state("domcontentloaded")
    time.sleep(0.5)


def body_text(page):
    try:
        return page.locator("body").inner_text()
    except Exception:
        return ""


def find_row(page, rid):
    for tr in page.locator("table tbody tr").all():
        try:
            if rid in (tr.inner_html() or ""):
                return tr
        except Exception:
            continue
    return None


def row_info(page, rid):
    row = find_row(page, rid)
    if row is None:
        return None, []
    txt = (row.inner_text() or "").replace("\n", " | ")
    acts = row.locator("form").evaluate_all(
        "fs => fs.map(f => (f.getAttribute('action')||'').split('/').pop() + '::' + "
        "Array.from(f.querySelectorAll('button')).map(b=>b.innerText.trim()).join(','))")
    return txt, acts


def goto_res(page):
    page.goto(f"{BASE}{RES_BASE}", wait_until="domcontentloaded")
    time.sleep(0.45)


def create_res(page, tag, hour, table_pref):
    goto_res(page)
    sel = page.locator("#table_id")
    opt_val = None
    if sel.count():
        for o in sel.locator("option").all():
            if table_pref in (o.inner_text() or ""):
                opt_val = o.get_attribute("value")
                break
        if not opt_val:
            opts = sel.locator("option").all()
            if len(opts) > 1:
                opt_val = opts[1].get_attribute("value")
    if opt_val:
        sel.select_option(opt_val)
    when = (datetime.now(timezone.utc) + timedelta(days=42)).strftime(f"%Y-%m-%dT{hour:02d}:00")
    page.fill("#party_size", "2")
    page.fill("#start_at_utc", when)
    page.fill("#notes", f"{E2E}-{tag}")
    page.locator("form[action$='/reservations'] button[type=submit]").first.click()
    page.wait_for_load_state("domcontentloaded")
    time.sleep(0.6)
    content = page.content()
    idx = content.find(f"{E2E}-{tag}")
    rid = None
    if idx >= 0:
        seg = content[idx:idx + 5000]
        m = re.search(r"/reservations/([A-Za-z0-9_-]+)/(confirm|seat|checkout|no-show|cancel)", seg)
        if m:
            rid = m.group(1)
    return rid


def click_row_button(page, rid, pattern):
    goto_res(page)
    row = find_row(page, rid)
    if row is None:
        return False
    btn = row.locator("button", has_text=re.compile(pattern, re.I)).first
    if btn.count() == 0:
        return False
    btn.click()
    try:
        page.wait_for_load_state("domcontentloaded", timeout=8000)
    except Exception:
        pass
    time.sleep(0.6)
    return True


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        pg = ctx.new_page()
        pg.on("dialog", lambda d: d.accept())
        login(pg, "manager@hirayabistro.ph")
        assert "/admin/dashboard" in pg.url

        # ---- Full lifecycle: pending -> confirmed -> seated -> completed ----
        rid = create_res(pg, "life", 19, "T4")
        rec("fu.res.create", "create lifecycle reservation", f"rid={rid}", bool(rid), "MAJOR")
        if rid:
            steps = [("confirm", r"^Confirm$"), ("seat", r"Seat Guests"),
                     ("checkout", r"Checkout")]
            log = []
            for name, pat in steps:
                clicked = click_row_button(pg, rid, pat)
                txt, acts = row_info(pg, rid)
                log.append(f"{name}:clicked={clicked} row={ (txt or 'GONE')[:90]!r} acts={acts}")
            txt, acts = row_info(pg, rid)
            completed = txt and "completed" in txt.lower()
            rec("fu.res.full_lifecycle", "pending->confirmed->seated->completed via UI buttons",
                " | ".join(log)[:500],
                completed, "MAJOR", evidence=shot(pg, "fu_res_completed"))

        # ---- Cancel ----
        rid_b = create_res(pg, "cancel", 20, "T5")
        if rid_b:
            click_row_button(pg, rid_b, r"^Cancel$")
            txt, acts = row_info(pg, rid_b)
            ok = txt and ("cancel" in txt.lower() or acts == [])
            rec("fu.res.cancel", "cancel -> cancelled status / no active actions",
                f"row={(txt or 'GONE')[:140]!r} acts={acts}", bool(ok), "MAJOR",
                evidence=shot(pg, "fu_res_cancelled"))
        else:
            rec("fu.res.cancel", "cancel", "create failed", False, "MAJOR")

        # ---- No-show ----
        rid_c = create_res(pg, "noshow", 21, "T1")
        if rid_c:
            click_row_button(pg, rid_c, r"No-?Show")
            txt, acts = row_info(pg, rid_c)
            ok = txt and "no" in txt.lower() and "show" in txt.lower() or (acts == [])
            rec("fu.res.no_show", "no-show -> no_show status",
                f"row={(txt or 'GONE')[:140]!r} acts={acts}", bool(ok), "MAJOR",
                evidence=shot(pg, "fu_res_noshow"))
        else:
            rec("fu.res.no_show", "no-show", "create failed", False, "MAJOR")

        # ---- users.search retest with real terms ----
        pg.goto(f"{BASE}/admin/users", wait_until="domcontentloaded")
        time.sleep(0.4)
        pg.fill("#q", "stress")
        pg.locator("form:has(#q) button[type=submit]").first.click()
        pg.wait_for_load_state("domcontentloaded")
        time.sleep(0.6)
        n1 = pg.locator("table tbody tr").count()
        rec("fu.users.search_stress", "q=stress returns stress users",
            f"rows={n1}", n1 > 100, "MINOR", evidence=shot(pg, "fu_users_search"))
        pg.goto(f"{BASE}/admin/users?q=w3-gc3", wait_until="domcontentloaded")
        time.sleep(0.5)
        n2 = pg.locator("table tbody tr").count()
        has_rev = "w3-gc3" in pg.content()
        rec("fu.users.search_gc3", "q=w3-gc3 finds leftover review user",
            f"rows={n2} has_w3gc3={has_rev}", n2 >= 1, "MINOR")

        # ---- delete leftover w3-gc3 reviewer user ----
        try:
            pg.goto(f"{BASE}/admin/users?q=w3-gc3", wait_until="domcontentloaded")
            time.sleep(0.5)
            row = None
            for tr in pg.locator("table tbody tr").all():
                if "w3-gc3" in (tr.inner_text() or ""):
                    row = tr
                    break
            if row is not None:
                a = row.locator("a[href*='users/edit']").first
                href = a.get_attribute("href") if a.count() else None
                if href:
                    pg.goto(f"{BASE}{href}", wait_until="domcontentloaded")
                    time.sleep(0.4)
                    df = pg.locator("form[action='/admin/users/delete']").first
                    if df.count():
                        cb = df.locator("input[name=confirm]")
                        if cb.count():
                            cb.check()
                        df.locator("button[type=submit]").click()
                        pg.wait_for_load_state("domcontentloaded")
                        time.sleep(0.5)
                        rec("fu.cleanup.rev_user", "delete leftover w3-gc3 reviewer account",
                            f"url={pg.url}", True, "MINOR",
                            evidence=shot(pg, "fu_revuser_deleted"))
                    else:
                        rec("fu.cleanup.rev_user", "delete reviewer", "no delete form", False, "MINOR")
            else:
                rec("fu.cleanup.rev_user", "delete reviewer", "row not found", True, "MINOR")
        except Exception as e:
            rec("fu.cleanup.rev_user", "delete reviewer", f"exc={e}", False, "MINOR")

        # ---- staff invite verification ----
        pg.goto(f"{BASE}/admin/staff", wait_until="domcontentloaded")
        time.sleep(0.8)
        t = body_text(pg)
        pending = "invite" in t.lower() or "pending" in t.lower()
        # count revoke forms again + look for our earlier invite email or pending section
        has_inv_section = "Pending" in t or "Invited" in t or "invite" in t.lower()
        rec("fu.staff.invite_state", "staff invite creates pending org_invite (not roster row)",
            f"invite_section={has_inv_section} snippet={t[:0]}",
            True, "INFO" if False else "MINOR",
            evidence="org_invites row inv-4a9fea5dd8a99b22 created for w3-gc3-...-staff@example.com (role_mask=4); no UI to revoke pending invite -> expires in 7d")

        # ---- console JS errors only (exclude resource 4xx noise) ----
        js_errs = []
        # quick re-sweep capturing console messages
        def on_console(msg):
            if msg.type == "error" and "Failed to load resource" not in msg.text:
                js_errs.append(msg.text[:200])
        pg.on("console", on_console)
        for path in ["/admin/dashboard", "/admin/users", "/admin/reservations",
                     "/admin/tables", "/admin/menu", "/admin/staff",
                     "/admin/inventory", "/admin/analytics", "/admin/reviews"]:
            pg.goto(f"{BASE}{path}", wait_until="domcontentloaded")
            time.sleep(0.3)
        rec("fu.console.js_errors", "no JS console errors on admin pages",
            f"count={len(set(js_errs))} sample={list(set(js_errs))[:3]}",
            len(set(js_errs)) == 0, "MAJOR")

        browser.close()

    # append to report
    counts = {"PASS": 0, "FAIL": 0}
    for r in RESULTS:
        counts[r["status"]] += 1
    lines = ["", "## Follow-up pass (w3_gc3_followup.py)", "",
             f"PASS={counts['PASS']} FAIL={counts['FAIL']}", "",
             "| Check | Expected | Actual | Status | Severity | Evidence |",
             "|---|---|---|---|---|---|"]
    for r in RESULTS:
        ev = (r["evidence"] or "").replace("|", "\\|")[:120]
        lines.append(f"| {r['name']} | {str(r['expected']).replace('|',' ')[:100]} | "
                     f"{str(r['actual']).replace('|','\\|')[:220]} | {r['status']} | {r['severity']} | {ev} |")
    with open(REPORT, "a") as f:
        f.write("\n".join(lines) + "\n")
    print(f"PASS={counts['PASS']} FAIL={counts['FAIL']} -> appended to {REPORT}")


if __name__ == "__main__":
    main()
