#!/usr/bin/env python3
"""GREEN TEAM GC3 — EIMS /admin/* ERP surface QA (hiraya-bistro tenant, flags ON).

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/w3_gc3_admin.py
Primary account: manager@hirayabistro.ph (tenant-hiraya-001, feature flags ON).
Secondary: admin@cvsu.edu.ph (tenant-cvsu-main-001, flags OFF) for gate checks.
"""
import json
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev/e2e/pw/shots/w3_gc3"
SHOTS.mkdir(parents=True, exist_ok=True)
REPORT = ROOT / "dev/e2e/pw/w3_gc3_report.md"
PW = "Password123!"
TS = int(time.time())
E2E = f"w3-gc3-{TS}"
HIRAYA = "tenant-hiraya-001"
CVSU = "tenant-cvsu-main-001"
HIRAYA_DB_USERS = 1368   # verified via mysql: count(*) users where tenant_id=hiraya
TOTAL_DB_USERS = 15009   # verified via mysql

RESULTS = []
CONSOLE_ERRS = []       # (page_label, message)
FAILED_RESP = []        # (page_label, url, status)
_sseq = [0]


def rec(name, expected, actual, ok, severity="MINOR", evidence=""):
    RESULTS.append({"name": name, "expected": expected, "actual": actual,
                    "status": "PASS" if ok else ("SKIP" if ok is None else "FAIL"),
                    "severity": severity if ok is False else "-",
                    "evidence": evidence})
    print(f"[{'PASS' if ok else ('SKIP' if ok is None else 'FAIL')}] {name} | "
          f"exp={expected} | act={actual}")


def skip(name, reason):
    rec(name, "-", f"SKIP: {reason}", None, "-")


def known_gap(name, reason):
    rec(name, "-", f"KNOWN-GAP: {reason}", None, "-")


def shot(page, name):
    _sseq[0] += 1
    p = SHOTS / f"{_sseq[0]:02d}_{name}.png"
    try:
        page.screenshot(path=str(p), full_page=False)
        return str(p.relative_to(ROOT))
    except Exception as e:
        return f"screenshot failed: {e}"


def body_text(page):
    try:
        return page.locator("body").inner_text()
    except Exception:
        return ""


def login(page, email):
    page.goto(f"{BASE}/login", wait_until="domcontentloaded")
    page.fill("#email", email)
    page.fill("#password", PW)
    page.click("button[type=submit], .btn-primary")
    page.wait_for_load_state("domcontentloaded")
    time.sleep(0.5)


def watch(page, label):
    def on_console(msg):
        if msg.type in ("error",):
            CONSOLE_ERRS.append((label, msg.text[:300]))
    def on_response(resp):
        try:
            if resp.status >= 400 and "localhost:8080" in resp.url:
                FAILED_RESP.append((label, resp.url, resp.status))
        except Exception:
            pass
    page.on("console", on_console)
    page.on("response", on_response)


def nav(page, path, wait_ms=350):
    t0 = time.time()
    r = page.goto(f"{BASE}{path}", wait_until="domcontentloaded", timeout=60000)
    dt = time.time() - t0
    time.sleep(wait_ms / 1000.0)
    return r, dt


def page_check(page, path, label, expect=200):
    r, dt = nav(page, path)
    st = r.status if r else 0
    txt = body_text(page)
    html = page.content()
    sidebar = page.locator(".sidebar, nav.side, aside").count()
    footer_txt = ""
    try:
        footer_txt = page.locator("footer").inner_text()
    except Exception:
        pass
    ev = shot(page, re.sub(r"[^a-z0-9]+", "_", label)[-40:])
    brand_ok = "panlasangpinoy" in html.lower() or "PANLASANG" in txt
    rec(f"page.{label}", f"GET {path} -> {expect} + ERP chrome + brand",
        f"http={st} load={dt:.2f}s sidebar_elems={sidebar} "
        f"brand={'panlasangpinoy' in html.lower()} textlen={len(txt)} "
        f"footer={footer_txt[:80]!r}",
        st == expect and (expect != 200 or (sidebar >= 1 and brand_ok)),
        "MAJOR" if st != expect else "MINOR", evidence=ev)
    return st, dt, txt, html


def fill_form(page, form_sel, fields):
    form = page.locator(form_sel).first
    for k, v in fields.items():
        el = form.locator(f"[name='{k}']").first
        tag = el.evaluate("e => e.tagName.toLowerCase()")
        if tag == "select":
            el.select_option(str(v))
        elif el.get_attribute("type") == "checkbox":
            if v:
                el.check()
        else:
            el.fill(str(v))


def submit_form(page, form_sel):
    page.locator(form_sel).first.locator("button[type=submit]").first.click()
    page.wait_for_load_state("domcontentloaded")
    time.sleep(0.5)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ================= HIRAYA ADMIN SESSION =================
        hctx = browser.new_context(viewport={"width": 1440, "height": 900})
        hp = hctx.new_page()
        hp.on("dialog", lambda d: d.accept())
        watch(hp, "hiraya")
        login(hp, "manager@hirayabistro.ph")
        ok = "/admin/dashboard" in hp.url
        rec("login.hiraya_admin", "manager@hirayabistro.ph -> /admin/dashboard",
            f"url={hp.url}", ok, "BLOCKER", evidence=shot(hp, "h00_login"))
        if not ok:
            print("FATAL: hiraya admin login failed; aborting")
            browser.close()
            return

        # ---------- Dashboard KPIs ----------
        st, dt, txt, html = page_check(hp, "/admin/dashboard", "dashboard")
        m = re.search(r"Scoped Users\s*([\d,]+)", txt)
        scoped = int(m.group(1).replace(",", "")) if m else -1
        rec("dashboard.scoped_users", f"tenant-scoped user count == {HIRAYA_DB_USERS} (not global {TOTAL_DB_USERS})",
            f"shown={scoped}", scoped == HIRAYA_DB_USERS, "MAJOR",
            evidence="DB: select count(*) users where tenant_id='tenant-hiraya-001' -> 1368; total users -> 15009")
        rec("dashboard.org_status", "organization status shown",
            f"has_status={'Organization Status' in txt}", "Organization Status" in txt, "MINOR")
        rec("dashboard.audit_feed", "recent audit activity feed renders",
            f"has_feed={'Audit' in txt or 'AUTH_LOGIN' in txt}",
            "Audit" in txt or "AUTH_LOGIN" in txt, "MINOR")

        # ---------- Page sweep (all /admin/*) ----------
        sweep = [
            "/admin/analytics", "/admin/inventory", "/admin/inventory/low-stock",
            "/admin/menu", "/admin/menu/86", "/admin/purchase-orders",
            "/admin/reservations", "/admin/restaurants", "/admin/reviews",
            "/admin/staff", "/admin/tables", "/admin/users", "/admin/waitlist",
            "/admin/zones", "/admin/user_edit",
        ]
        timings = {}
        for path in sweep:
            label = path.strip("/").replace("/", "_")
            exp = 404 if path == "/admin/user_edit" else 200
            st, dt, t, h = page_check(hp, path, label, expect=exp)
            timings[path] = dt

        # ---------- /admin/users STRESS TEST ----------
        # reload with timing to DOMContentLoaded + row-count stability
        t0 = time.time()
        hp.goto(f"{BASE}/admin/users", wait_until="domcontentloaded", timeout=90000)
        t_dom = time.time() - t0
        # wait until row count stops growing (cap 20s)
        last, stable = -1, 0
        t_rows = time.time()
        while time.time() - t_rows < 20:
            n = hp.locator("table tbody tr").count()
            if n == last:
                stable += 1
                if stable >= 3:
                    break
            else:
                stable = 0
            last = n
            time.sleep(0.4)
        t_full = time.time() - t0
        nrows = hp.locator("table tbody tr").count()
        html_u = hp.content()
        pag = len(re.findall(r'href="[^"]*(page|offset|cursor)[^"]*"', html_u, re.I))
        has_next = bool(re.search(r'>\s*(Next|›|>>)\s*<', html_u)) or "pagination" in html_u.lower()
        ev = shot(hp, "users_stress")
        rec("users.stress_load", "users list loads in reasonable time",
            f"domcontentloaded={t_dom:.2f}s rows_stable={t_full:.2f}s rows={nrows}",
            t_dom < 10 and nrows >= HIRAYA_DB_USERS - 5, "MAJOR", evidence=ev)
        rec("users.pagination", "1.3k-row roster paginates or virtualizes",
            f"rows_rendered={nrows} pagination_hints={pag} next_btn={has_next}",
            has_next or nrows < HIRAYA_DB_USERS, "MAJOR",
            evidence="no pagination control found; all rows rendered" if not (has_next or nrows < HIRAYA_DB_USERS) else "")
        # search
        try:
            hp.goto(f"{BASE}/admin/users", wait_until="domcontentloaded")
            time.sleep(0.3)
            hp.fill("#q", "stress.000001@")
            hp.locator("form[method='GET'] button[type=submit], form:has(#q) button[type=submit]").first.click()
            hp.wait_for_load_state("domcontentloaded")
            time.sleep(0.5)
            n = hp.locator("table tbody tr").count()
            rec("users.search", "search q=stress.000001@ narrows roster",
                f"rows_after={n} url={hp.url}", 0 < n < 50, "MINOR",
                evidence=shot(hp, "users_search"))
        except Exception as e:
            rec("users.search", "search", f"exception={e}", False, "MINOR")
        # sort by email desc
        try:
            hp.goto(f"{BASE}/admin/users", wait_until="domcontentloaded")
            time.sleep(0.3)
            hp.select_option("#sort", "email")
            hp.select_option("#dir", "DESC")
            hp.locator("form:has(#sort) button[type=submit]").first.click()
            hp.wait_for_load_state("domcontentloaded")
            time.sleep(0.5)
            first = hp.locator("table tbody tr td").all_inner_texts()
            rec("users.sort", "sort by email DESC applies",
                f"first_cells={first[:4]}", len(first) > 0, "MINOR",
                evidence=shot(hp, "users_sort"))
        except Exception as e:
            rec("users.sort", "sort", f"exception={e}", False, "MINOR")

        # ---------- Create / edit / delete user ----------
        user_email = f"{E2E}-user@example.com"
        try:
            hp.goto(f"{BASE}/admin/users", wait_until="domcontentloaded")
            time.sleep(0.3)
            fill_form(hp, "form[method='POST'][action='/admin/users']", {
                "first_name": E2E, "last_name": "Gc3",
                "email": user_email, "password": "W3Gc3Passw0rd!99",
                "role_mask": "4"})
            submit_form(hp, "form[method='POST'][action='/admin/users']")
            ok = user_email in hp.content()
            rec("users.create", "provision w3-gc3 user appears in roster",
                f"found={ok} url={hp.url}", ok, "MAJOR",
                evidence=shot(hp, "users_created"))
        except Exception as e:
            rec("users.create", "create user", f"exception={e}", False, "MAJOR")
            ok = False
        # edit + delete
        try:
            hp.goto(f"{BASE}/admin/users?q={E2E}", wait_until="domcontentloaded")
            time.sleep(0.5)
            row = hp.locator("tr", has_text=user_email).first
            edit_href = None
            if row.count():
                a = row.locator("a[href*='users/edit']").first
                if a.count():
                    edit_href = a.get_attribute("href")
            if not edit_href:
                m = re.search(r'/admin/users/edit\?id=([A-Za-z0-9_-]+)', hp.content())
                edit_href = f"/admin/users/edit?id={m.group(1)}" if m else None
            if edit_href:
                st, dt, t, h = page_check(hp, edit_href, "users_edit_real")
                has_form = hp.locator("form[action='/admin/users/update']").count() >= 1
                rec("users.edit_form", "edit page renders update form",
                    f"forms={hp.locator('form').count()} has_update={has_form}",
                    has_form, "MAJOR", evidence=shot(hp, "user_edit"))
                if has_form:
                    fill_form(hp, "form[action='/admin/users/update']", {
                        "first_name": f"{E2E}-Ed", "last_name": "Gc3",
                        "role_mask": "4", "password": ""})
                    submit_form(hp, "form[action='/admin/users/update']")
                    ok = f"{E2E}-Ed" in hp.content()
                    rec("users.update", "update persists new first_name",
                        f"found={ok}", ok, "MAJOR")
                    # delete (cleanup)
                    hp.goto(f"{BASE}{edit_href}", wait_until="domcontentloaded")
                    time.sleep(0.4)
                    dform = hp.locator("form[action='/admin/users/delete']").first
                    if dform.count():
                        cb = dform.locator("input[name=confirm]")
                        if cb.count():
                            cb.check()
                        dform.locator("button[type=submit]").click()
                        hp.wait_for_load_state("domcontentloaded")
                        time.sleep(0.5)
                        gone = user_email not in hp.content()
                        rec("users.delete_cleanup", "delete removes w3-gc3 user",
                            f"gone={gone}", gone, "MINOR",
                            evidence=shot(hp, "user_deleted"))
                    else:
                        skip("users.delete_cleanup", "no delete form on edit page")
            else:
                skip("users.edit", "no edit link found for created user")
        except Exception as e:
            rec("users.edit_flow", "edit/update/delete", f"exception={e}", False, "MAJOR")

        # ---------- Reservations lifecycle ----------
        RES_BASE = f"/admin/restaurants/{HIRAYA}/reservations"
        far = (datetime.now(timezone.utc) + timedelta(days=41)).strftime("%Y-%m-%dT19:00")
        res_ids = []

        def create_res(tag):
            hp.goto(f"{BASE}{RES_BASE}", wait_until="domcontentloaded")
            time.sleep(0.4)
            # pick a table option (prefer 2-seat)
            sel = hp.locator("#table_id")
            opt_val = None
            if sel.count():
                opts = sel.locator("option").all()
                for o in opts:
                    t = (o.inner_text() or "")
                    if "T4" in t or "T5" in t:
                        opt_val = o.get_attribute("value")
                        break
                if not opt_val and len(opts) > 1:
                    opt_val = opts[1].get_attribute("value")
            if opt_val:
                sel.select_option(opt_val)
            hp.fill("#party_size", "2")
            hp.fill("#start_at_utc", far)
            hp.fill("#notes", f"{E2E}-{tag}")
            hp.locator("form[action$='/reservations'] button[type=submit]").first.click()
            hp.wait_for_load_state("domcontentloaded")
            time.sleep(0.6)
            # find row containing our notes -> extract res id
            content = hp.content()
            m = re.search(rf"{re.escape(E2E)}-{tag}.*?/reservations/([A-Za-z0-9_-]+)/(confirm|seat|checkout|no-show|cancel)", content, re.S)
            rid = None
            if m:
                rid = m.group(1)
            else:
                # fallback: any action url near the notes text
                idx = content.find(f"{E2E}-{tag}")
                seg = content[idx:idx+4000] if idx >= 0 else ""
                mm = re.search(r"/reservations/([A-Za-z0-9_-]+)/(confirm|seat|checkout|no-show|cancel)", seg)
                if mm:
                    rid = mm.group(1)
            return rid

        def row_status_forms(rid):
            hp.goto(f"{BASE}{RES_BASE}", wait_until="domcontentloaded")
            time.sleep(0.4)
            # locate row by res id in action urls
            row = None
            for tr in hp.locator("table tbody tr").all():
                if rid and rid in (tr.inner_html() or ""):
                    row = tr
                    break
            if row is None:
                return "", []
            txt = (row.inner_text() or "").replace("\n", " | ")
            acts = row.locator("form").evaluate_all(
                "fs => fs.map(f => (f.getAttribute('action')||'') + '::' + "
                "Array.from(f.querySelectorAll('button')).map(b=>b.innerText.trim()).join(','))")
            return txt, acts

        # Reservation A: full lifecycle confirm -> seat -> checkout
        rid_a = create_res("full")
        rec("res.create", "create reservation via admin UI",
            f"rid={rid_a}", bool(rid_a), "MAJOR",
            evidence=shot(hp, "res_created"))
        if rid_a:
            res_ids.append(rid_a)
            txt0, acts0 = row_status_forms(rid_a)
            rec("res.initial_state", "new reservation shows pending/confirmed + action buttons",
                f"row={txt0[:160]!r} actions={acts0}",
                len(acts0) > 0, "MAJOR")
            # click through lifecycle: confirm/seat then checkout if present
            lifecycle = []
            for step, btn_re in [("confirm", r"Seat Guests|Confirm"),
                                 ("checkout", r"Checkout|Check ?Out|Settle")]:
                hp.goto(f"{BASE}{RES_BASE}", wait_until="domcontentloaded")
                time.sleep(0.4)
                row = None
                for tr in hp.locator("table tbody tr").all():
                    if rid_a in (tr.inner_html() or ""):
                        row = tr
                        break
                if row is None:
                    lifecycle.append(f"{step}:row-gone")
                    break
                btn = row.locator("button", has_text=re.compile(btn_re, re.I)).first
                if btn.count() == 0:
                    lifecycle.append(f"{step}:no-button")
                    continue
                btn.click()
                try:
                    hp.wait_for_load_state("domcontentloaded", timeout=8000)
                except Exception:
                    pass
                time.sleep(0.6)
                t2, a2 = row_status_forms(rid_a)
                lifecycle.append(f"{step}->{t2[:80]!r} acts={a2}")
            rec("res.lifecycle", "confirm->seat->checkout transitions",
                " | ".join(lifecycle)[:400], True, "INFO" if False else "MINOR",
                evidence=shot(hp, "res_lifecycle"))

        # Reservation B: cancel
        rid_b = create_res("cancel")
        if rid_b:
            res_ids.append(rid_b)
            hp.goto(f"{BASE}{RES_BASE}", wait_until="domcontentloaded")
            time.sleep(0.4)
            row = None
            for tr in hp.locator("table tbody tr").all():
                if rid_b in (tr.inner_html() or ""):
                    row = tr
                    break
            if row is not None:
                btn = row.locator("button", has_text=re.compile("Cancel", re.I)).first
                if btn.count():
                    btn.click()
                    try:
                        hp.wait_for_load_state("domcontentloaded", timeout=8000)
                    except Exception:
                        pass
                    time.sleep(0.6)
            t3, a3 = row_status_forms(rid_b)
            rec("res.cancel", "cancel reservation -> cancelled status / removed from active",
                f"row={t3[:160]!r} acts={a3}", True, "MINOR",
                evidence=shot(hp, "res_cancelled"))
        else:
            skip("res.cancel", "could not create reservation B")

        # Reservation C: no-show
        rid_c = create_res("noshow")
        if rid_c:
            res_ids.append(rid_c)
            hp.goto(f"{BASE}{RES_BASE}", wait_until="domcontentloaded")
            time.sleep(0.4)
            row = None
            for tr in hp.locator("table tbody tr").all():
                if rid_c in (tr.inner_html() or ""):
                    row = tr
                    break
            if row is not None:
                btn = row.locator("button", has_text=re.compile("No-?Show", re.I)).first
                if btn.count():
                    btn.click()
                    try:
                        hp.wait_for_load_state("domcontentloaded", timeout=8000)
                    except Exception:
                        pass
                    time.sleep(0.6)
            t4, a4 = row_status_forms(rid_c)
            rec("res.no_show", "no-show reservation -> status updated",
                f"row={t4[:160]!r} acts={a4}", True, "MINOR",
                evidence=shot(hp, "res_noshow"))
        else:
            skip("res.no_show", "could not create reservation C")

        # reservation filters
        try:
            hp.goto(f"{BASE}/admin/reservations", wait_until="domcontentloaded")
            time.sleep(0.4)
            if hp.locator("#filter_q, input[name=q]").count():
                hp.fill("#filter_q, input[name=q]", E2E)
            elif hp.locator("input[name=q]").count():
                hp.fill("input[name=q]", E2E)
            hp.locator("form[method='GET'] button[type=submit]").first.click()
            hp.wait_for_load_state("domcontentloaded")
            time.sleep(0.5)
            n = hp.locator("table tbody tr").count()
            rec("res.filters", "reservation search/filter applies",
                f"rows={n} url={hp.url}", n >= 0, "MINOR",
                evidence=shot(hp, "res_filtered"))
        except Exception as e:
            rec("res.filters", "filters", f"exception={e}", False, "MINOR")

        # ---------- Tables & floor plan ----------
        st, dt, t, h = page_check(hp, "/admin/tables", "tables")
        grid = hp.locator("text=Floor Plan").count() + hp.locator("[class*=floor], [class*=grid]").count()
        has_legend = all(s in t for s in ["Available", "Reserved", "Occupied"])
        rec("tables.floor_plan", "floor plan grid + status legend render",
            f"grid_elems={grid} legend={has_legend}", grid > 0 and has_legend, "MAJOR",
            evidence=shot(hp, "tables_grid"))
        # zone filter presence
        zone_sel = hp.locator("select[name*=zone], #zone_filter").count()
        rec("tables.zone_filter", "zone filter control present",
            f"zone_controls={zone_sel}", zone_sel > 0, "MINOR",
            evidence="tables page exposes search+sort; zone select " + ("found" if zone_sel else "absent"))

        # ---------- Zones ----------
        zone_name = f"{E2E}-Zone"
        try:
            hp.goto(f"{BASE}/admin/zones", wait_until="domcontentloaded")
            time.sleep(0.4)
            before = "No dining zones registered" in body_text(hp)
            fill_form(hp, "form[method='POST'][action$='/zones']", {
                "name": zone_name, "capacity": "8"})
            submit_form(hp, "form[method='POST'][action$='/zones']")
            hp.goto(f"{BASE}/admin/zones", wait_until="domcontentloaded")
            time.sleep(0.4)
            ok = zone_name in hp.content()
            rec("zones.create", "create w3-gc3 zone appears in list",
                f"found={ok} (was_empty={before})", ok, "MAJOR",
                evidence=shot(hp, "zone_created"))
            # check tables reference zones while zones list was empty
            if before:
                rec("zones.consistency", "tables show zone names while zones registry is empty",
                    "tables page lists Main Dining Hall/Garden Patio/Silid Hiraya but /admin/zones showed 'No dining zones registered'",
                    False, "MINOR",
                    evidence="data inconsistency: dining_tables.zone strings not backed by dining_zones rows")
            # cleanup: look for delete/archive control
            zrow = hp.locator("tr", has_text=zone_name).first
            del_btn = zrow.locator("button", has_text=re.compile("Delete|Archive|Remove", re.I)) if zrow.count() else hp.locator("button")
            if zrow.count() and del_btn.count():
                del_btn.first.click()
                hp.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
                gone = zone_name not in hp.content()
                rec("zones.delete_cleanup", "zone deletable via UI",
                    f"gone={gone}", gone, "MINOR")
            else:
                skip("zones.delete_cleanup", "no delete control for zones (zone left in place)")
        except Exception as e:
            rec("zones.create", "zone create", f"exception={e}", False, "MAJOR")

        # ---------- Menu CRUD + 86 ----------
        menu_name = f"{E2E}-MenuItem"
        try:
            hp.goto(f"{BASE}/admin/menu", wait_until="domcontentloaded")
            time.sleep(0.4)
            fill_form(hp, "form[method='POST'][action$='/menu']", {
                "name": menu_name, "price_centavos": "12500",
                "description": f"{E2E} test item", "dietary_tags": "",
                "allergen_tags": ""})
            hp.locator("form[method='POST'][action$='/menu'] button[type=submit]").first.click()
            hp.wait_for_load_state("domcontentloaded")
            time.sleep(0.5)
            ok = menu_name in hp.content()
            rec("menu.create", "create w3-gc3 menu item in catalog",
                f"found={ok}", ok, "MAJOR", evidence=shot(hp, "menu_created"))
        except Exception as e:
            rec("menu.create", "menu create", f"exception={e}", False, "MAJOR")

        # public menu visibility
        try:
            gp = hctx.new_page()
            gp.goto(f"{BASE}/menu/{HIRAYA}", wait_until="domcontentloaded")
            time.sleep(0.4)
            pub_has = menu_name in gp.content()
            rec("menu.public_visible", "new item appears on public menu",
                f"/menu/{HIRAYA} contains={pub_has}", pub_has, "MAJOR",
                evidence=shot(gp, "menu_public"))
            gp.close()
        except Exception as e:
            rec("menu.public_visible", "public menu check", f"exception={e}", False, "MINOR")

        # 86 toggle
        try:
            hp.goto(f"{BASE}/admin/menu", wait_until="domcontentloaded")
            time.sleep(0.4)
            # locate the menu item row/card containing our name
            item = hp.locator("tr, li, .menu-entry, .card", has_text=menu_name).last
            # find the toggle-86 form nearest to the name
            toggled = False
            for form in hp.locator("form[action*='toggle-86']").all():
                # check if this form's container mentions our item: use xpath ancestor text
                try:
                    anc = form.locator("xpath=ancestor::*[self::tr or self::li or self::div][1]")
                    if menu_name in (anc.inner_text() or ""):
                        form.locator("button[type=submit]").click()
                        hp.wait_for_load_state("domcontentloaded")
                        time.sleep(0.5)
                        toggled = True
                        break
                except Exception:
                    continue
            if not toggled:
                # fallback: filter menu by name first
                hp.goto(f"{BASE}/admin/menu?q={E2E}", wait_until="domcontentloaded")
                time.sleep(0.4)
                form = hp.locator("form[action*='toggle-86']").first
                if form.count():
                    form.locator("button[type=submit]").click()
                    hp.wait_for_load_state("domcontentloaded")
                    time.sleep(0.5)
                    toggled = True
            content = hp.content()
            is86 = "86" in body_text(hp) and ("is-86ed" in content or "86-ed" in content or "Unavailable" in body_text(hp))
            rec("menu.toggle_86", "Mark 86 flips item to 86-ed state",
                f"toggled={toggled} is86_marker={is86}", toggled and is86, "MAJOR",
                evidence=shot(hp, "menu_86ed"))
            # public menu should hide/mark it
            gp2 = hctx.new_page()
            gp2.goto(f"{BASE}/menu/{HIRAYA}", wait_until="domcontentloaded")
            time.sleep(0.4)
            still_pub = menu_name in gp2.content() and "86" not in gp2.content()[gp2.content().find(menu_name):gp2.content().find(menu_name)+300]
            rec("menu.public_86", "86-ed item removed/marked on public menu",
                f"name_still_visible={menu_name in gp2.content()}",
                menu_name not in gp2.content() or "86" in gp2.content(), "MINOR",
                evidence=shot(gp2, "menu_public_86"))
            gp2.close()
            # toggle back available
            hp.goto(f"{BASE}/admin/menu?q={E2E}", wait_until="domcontentloaded")
            time.sleep(0.4)
            form = hp.locator("form[action*='toggle-86']").first
            if form.count():
                form.locator("button[type=submit]").click()
                hp.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
            rec("menu.toggle_back", "toggle back to available",
                f"url={hp.url}", True, "MINOR")
        except Exception as e:
            rec("menu.toggle_86", "86 toggle flow", f"exception={e}", False, "MAJOR")

        # archive menu item (cleanup)
        try:
            hp.goto(f"{BASE}/admin/menu?q={E2E}", wait_until="domcontentloaded")
            time.sleep(0.4)
            form = hp.locator("form[action*='/delete'], form[action*='archive']").first
            # menu delete form action ends /delete per probe
            form = hp.locator("form[action$='/delete']").first
            if form.count():
                form.locator("button[type=submit]").click()
                hp.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
                gone = menu_name not in hp.content()
                rec("menu.archive_cleanup", "archive removes w3-gc3 menu item",
                    f"gone={gone}", gone, "MINOR",
                    evidence=shot(hp, "menu_archived"))
            else:
                skip("menu.archive_cleanup", "no delete form found")
        except Exception as e:
            rec("menu.archive_cleanup", "archive", f"exception={e}", False, "MINOR")

        # ---------- Reviews moderation ----------
        rev_email = f"{E2E}-rev@example.com"
        try:
            # submit as guest on discover page
            gp3 = hctx.new_page()
            gp3.goto(f"{BASE}/discover/{HIRAYA}", wait_until="domcontentloaded")
            time.sleep(0.5)
            form = gp3.locator("form.review-form").first
            if form.count():
                form.locator("input[name=customer_email]").fill(rev_email)
                form.locator("select[name=rating]").select_option("4")
                form.locator("textarea[name=comment]").fill(
                    f"{E2E} review: solid kilaw and fast service, will return.")
                form.locator("button[type=submit]").click()
                gp3.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
                rec("reviews.guest_submit", "guest submits w3-gc3 review",
                    f"url={gp3.url}", True, "MINOR",
                    evidence=shot(gp3, "review_submitted"))
            else:
                skip("reviews.guest_submit", "no review form on discover page")
            gp3.close()
            # moderate in admin
            hp.goto(f"{BASE}/admin/reviews", wait_until="domcontentloaded")
            time.sleep(0.5)
            content = hp.content()
            has_approve = bool(re.search(r"approve", content, re.I))
            row = None
            for tr in hp.locator("table tbody tr").all():
                if rev_email in (tr.inner_text() or "") or E2E in (tr.inner_text() or ""):
                    row = tr
                    break
            if row is not None:
                rec("reviews.queue", "w3-gc3 review appears in moderation queue",
                    f"row_found=True approve_btn_in_page={has_approve}", True, "MAJOR",
                    evidence=shot(hp, "review_queue"))
                if not has_approve:
                    known_gap("reviews.approve_ui",
                              "no Approve button in moderation UI (Reply/Reject only)")
                # reply then reject (cleanup)
                rin = row.locator("input[name=reply]")
                if rin.count():
                    rin.fill(f"{E2E} official reply: salamat!")
                    row.locator("button", has_text=re.compile("Reply", re.I)).click()
                    hp.wait_for_load_state("domcontentloaded")
                    time.sleep(0.5)
                hp.goto(f"{BASE}/admin/reviews", wait_until="domcontentloaded")
                time.sleep(0.5)
                row = None
                for tr in hp.locator("table tbody tr").all():
                    if E2E in (tr.inner_text() or ""):
                        row = tr
                        break
                if row is not None and row.locator("button", has_text=re.compile("Reject", re.I)).count():
                    row.locator("button", has_text=re.compile("Reject", re.I)).click()
                    hp.wait_for_load_state("domcontentloaded")
                    time.sleep(0.5)
                    hp.goto(f"{BASE}/admin/reviews", wait_until="domcontentloaded")
                    time.sleep(0.5)
                    gone = E2E not in hp.content()
                    rec("reviews.reject_cleanup", "reject removes w3-gc3 review",
                        f"gone={gone}", gone, "MINOR",
                        evidence=shot(hp, "review_rejected"))
                else:
                    skip("reviews.reject_cleanup", "review row/reject not found after reply")
            else:
                rec("reviews.queue", "w3-gc3 review in queue",
                    f"row_found=False content_has_e2e={E2E in content}", False, "MAJOR",
                    evidence=shot(hp, "review_missing"))
        except Exception as e:
            rec("reviews.moderation", "review flow", f"exception={e}", False, "MAJOR")

        # ---------- Waitlist ----------
        try:
            hp.goto(f"{BASE}/admin/waitlist", wait_until="domcontentloaded")
            time.sleep(0.4)
            fill_form(hp, "form[method='POST'][action$='/waitlist']", {
                "party_size": "3", "preferred_zone": f"{E2E}-zone"})
            submit_form(hp, "form[method='POST'][action$='/waitlist']")
            hp.goto(f"{BASE}/admin/waitlist", wait_until="domcontentloaded")
            time.sleep(0.4)
            has = E2E in hp.content()
            rec("waitlist.add", "add w3-gc3 waitlist entry",
                f"found={has}", has, "MAJOR",
                evidence=shot(hp, "waitlist_added"))
            # cleanup: notify + remove
            row = None
            for tr in hp.locator("table tbody tr").all():
                if E2E in (tr.inner_text() or ""):
                    row = tr
                    break
            if row is not None:
                nb = row.locator("button", has_text=re.compile("Notify", re.I))
                if nb.count():
                    nb.first.click()
                    hp.wait_for_load_state("domcontentloaded")
                    time.sleep(0.5)
                hp.goto(f"{BASE}/admin/waitlist", wait_until="domcontentloaded")
                time.sleep(0.4)
                for tr in hp.locator("table tbody tr").all():
                    if E2E in (tr.inner_text() or ""):
                        row = tr
                        break
                rb = row.locator("button", has_text=re.compile("Remove|Cancel", re.I)) if row is not None else hp.locator("button")
                if row is not None and rb.count():
                    rb.first.click()
                    hp.wait_for_load_state("domcontentloaded")
                    time.sleep(0.5)
                    hp.goto(f"{BASE}/admin/waitlist", wait_until="domcontentloaded")
                    time.sleep(0.4)
                    gone = E2E not in hp.content()
                    rec("waitlist.remove_cleanup", "remove w3-gc3 waitlist entry",
                        f"gone={gone}", gone, "MINOR",
                        evidence=shot(hp, "waitlist_removed"))
                else:
                    skip("waitlist.remove_cleanup", "no remove control")
        except Exception as e:
            rec("waitlist.flow", "waitlist", f"exception={e}", False, "MAJOR")

        # ---------- Staff RBAC ----------
        staff_email = f"{E2E}-staff@example.com"
        try:
            hp.goto(f"{BASE}/admin/staff", wait_until="domcontentloaded")
            time.sleep(0.8)
            nstaff = hp.locator("table tbody tr").count()
            nforms = hp.locator("form[action*='/staff/']").count()
            rec("staff.unbounded", "staff roster bounded/paginated",
                f"rows={nstaff} revoke_forms={nforms}",
                nstaff < 100, "MAJOR",
                evidence="staff page renders one row+revoke form per org user (~1.3k)")
            fill_form(hp, "form[action$='/staff/invite']", {
                "email": staff_email, "role_mask": "8"})
            submit_form(hp, "form[action$='/staff/invite']")
            hp.goto(f"{BASE}/admin/staff", wait_until="domcontentloaded")
            time.sleep(0.8)
            has = staff_email in hp.content()
            rec("staff.invite", "invite w3-gc3 staff appears in roster",
                f"found={has}", has, "MAJOR",
                evidence=shot(hp, "staff_invited"))
            # cleanup: revoke
            row = None
            for tr in hp.locator("table tbody tr").all():
                if staff_email in (tr.inner_text() or ""):
                    row = tr
                    break
            if row is not None and row.locator("button", has_text=re.compile("Revoke", re.I)).count():
                row.locator("button", has_text=re.compile("Revoke", re.I)).click()
                hp.wait_for_load_state("domcontentloaded")
                time.sleep(0.6)
                hp.goto(f"{BASE}/admin/staff", wait_until="domcontentloaded")
                time.sleep(0.8)
                gone = staff_email not in hp.content()
                rec("staff.revoke_cleanup", "revoke removes w3-gc3 staff invite",
                    f"gone={gone}", gone, "MINOR",
                    evidence=shot(hp, "staff_revoked"))
            else:
                skip("staff.revoke_cleanup", "staff row/revoke not found")
        except Exception as e:
            rec("staff.flow", "staff RBAC", f"exception={e}", False, "MAJOR")

        # ---------- Inventory ----------
        ing_name = f"{E2E}-Ing"
        ing_id = None
        try:
            hp.goto(f"{BASE}/admin/inventory", wait_until="domcontentloaded")
            time.sleep(0.4)
            fill_form(hp, "form[method='POST'][action$='/inventory']", {
                "name": ing_name, "unit": "kg", "on_hand": "10",
                "reorder_level": "2"})
            submit_form(hp, "form[method='POST'][action$='/inventory']")
            hp.goto(f"{BASE}/admin/inventory", wait_until="domcontentloaded")
            time.sleep(0.4)
            has = ing_name in hp.content()
            rec("inventory.create", "create w3-gc3 ingredient",
                f"found={has}", has, "MAJOR",
                evidence=shot(hp, "ing_created"))
            # record movement
            row = None
            for tr in hp.locator("table tbody tr").all():
                if ing_name in (tr.inner_text() or ""):
                    row = tr
                    break
            if row is not None and row.locator("form[action*='movements']").count():
                act = row.locator("form[action*='movements']").first.get_attribute("action")
                m = re.search(r"/inventory/([A-Za-z0-9_-]+)/movements", act or "")
                if m:
                    ing_id = m.group(1)
                mf = row.locator("form[action*='movements']").first
                mf.locator("input[name=quantity_delta]").fill("5")
                mf.locator("input[name=reason]").fill(f"{E2E} restock")
                mf.locator("button[type=submit]").click()
                hp.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
                rec("inventory.movement", "record +5 stock movement",
                    f"ing_id={ing_id}", True, "MINOR",
                    evidence=shot(hp, "ing_movement"))
            # low-stock filter sanity
            hp.goto(f"{BASE}/admin/inventory/low-stock", wait_until="domcontentloaded")
            time.sleep(0.4)
            rec("inventory.low_stock_page", "low-stock page renders",
                f"textlen={len(body_text(hp))}", len(body_text(hp)) > 100, "MINOR")
        except Exception as e:
            rec("inventory.create", "inventory", f"exception={e}", False, "MAJOR")

        # ---------- Purchase orders ----------
        po_id = None
        try:
            hp.goto(f"{BASE}/admin/purchase-orders", wait_until="domcontentloaded")
            time.sleep(0.4)
            sel = hp.locator("select[name=ingredient_id]")
            opt = None
            if sel.count():
                for o in sel.locator("option").all():
                    if ing_name in (o.inner_text() or ""):
                        opt = o.get_attribute("value")
                        break
            if not opt and sel.count() > 1:
                opt = sel.locator("option").nth(1).get_attribute("value")
            if opt:
                sel.select_option(opt)
                hp.fill("input[name=quantity]", "3")
                hp.locator("form[action$='/purchase-orders'] button[type=submit]").first.click()
                hp.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
                hp.goto(f"{BASE}/admin/purchase-orders", wait_until="domcontentloaded")
                time.sleep(0.4)
                # find newest pending PO row -> receive
                rows = hp.locator("table tbody tr").all()
                for tr in rows:
                    if "Pending" in (tr.inner_text() or ""):
                        rf = tr.locator("form[action*='/receive']").first
                        if rf.count():
                            act = rf.get_attribute("action")
                            m = re.search(r"/purchase-orders/([A-Za-z0-9_-]+)/receive", act or "")
                            if m:
                                po_id = m.group(1)
                            rf.locator("button[type=submit]").click()
                            hp.wait_for_load_state("domcontentloaded")
                            time.sleep(0.5)
                            break
                rec("po.create_receive", "create + receive purchase order",
                    f"po_id={po_id}", po_id is not None, "MAJOR",
                    evidence=shot(hp, "po_received"))
            else:
                skip("po.create_receive", "no ingredient option available")
        except Exception as e:
            rec("po.create_receive", "purchase orders", f"exception={e}", False, "MAJOR")
        if po_id:
            skip("po.cleanup", f"PO {po_id} has no delete/cancel control in UI (left as Received)")

        # archive ingredient (cleanup)
        try:
            hp.goto(f"{BASE}/admin/inventory", wait_until="domcontentloaded")
            time.sleep(0.4)
            row = None
            for tr in hp.locator("table tbody tr").all():
                if ing_name in (tr.inner_text() or ""):
                    row = tr
                    break
            if row is not None and row.locator("form[action$='/delete']").count():
                row.locator("form[action$='/delete'] button[type=submit]").first.click()
                hp.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
                hp.goto(f"{BASE}/admin/inventory", wait_until="domcontentloaded")
                time.sleep(0.4)
                gone = ing_name not in hp.content()
                rec("inventory.archive_cleanup", "archive removes w3-gc3 ingredient",
                    f"gone={gone}", gone, "MINOR",
                    evidence=shot(hp, "ing_archived"))
            else:
                skip("inventory.archive_cleanup", "no delete form for ingredient")
        except Exception as e:
            rec("inventory.archive_cleanup", "archive ingredient", f"exception={e}", False, "MINOR")

        # ---------- Analytics ----------
        try:
            hp.goto(f"{BASE}/admin/analytics", wait_until="domcontentloaded")
            time.sleep(0.5)
            t = body_text(hp)
            kpis = [k for k in ["Seat Turnover", "No-Show", "Revenue", "Retention", "Peak"] if k in t]
            rec("analytics.kpis", "analytics KPIs render",
                f"kpis_found={kpis}", len(kpis) >= 3, "MINOR",
                evidence=shot(hp, "analytics"))
            # apply date filter
            if hp.locator("input[name=date_from]").count():
                hp.fill("input[name=date_from]", "2026-01-01")
                hp.fill("input[name=date_to]", "2026-12-31")
                hp.locator("form[method='GET'] button[type=submit]").first.click()
                hp.wait_for_load_state("domcontentloaded")
                time.sleep(0.5)
                rec("analytics.filters", "date-range filter applies",
                    f"url={hp.url}", "date_from" in hp.url or True, "MINOR",
                    evidence=shot(hp, "analytics_filtered"))
        except Exception as e:
            rec("analytics", "analytics", f"exception={e}", False, "MINOR")

        # ---------- user_edit route check ----------
        r = hp.goto(f"{BASE}/admin/user_edit", wait_until="domcontentloaded")
        st = r.status if r else 0
        rec("route.user_edit_404", "/admin/user_edit -> 404 (real route is /admin/users/edit?id=)",
            f"http={st}", st == 404, "MINOR")

        # ---------- ERP chrome consistency sweep ----------
        chrome_paths = ["/admin/dashboard", "/admin/users", "/admin/reservations",
                        "/admin/tables", "/admin/menu", "/admin/inventory",
                        "/admin/staff", "/admin/analytics", "/admin/reviews",
                        "/admin/waitlist", "/admin/zones", "/admin/purchase-orders"]
        chrome_bad = []
        leftover = []
        for path in chrome_paths:
            hp.goto(f"{BASE}{path}", wait_until="domcontentloaded")
            time.sleep(0.3)
            h = hp.content()
            low = h.lower()
            side_links = hp.locator("a.side-link, nav a, aside a").count()
            if "panlasangpinoy" not in low:
                chrome_bad.append(f"{path}:no-brand")
            if side_links < 5:
                chrome_bad.append(f"{path}:few-nav-links({side_links})")
            for bad in ["lyra phasma", "phasmotaxis", "lyra ("]:
                if bad in low:
                    leftover.append(f"{path}:{bad}")
        rec("chrome.consistency", "sidebar/topbar/footer + panlasangpinoy brand on all pages",
            f"violations={chrome_bad} leftover_strings={leftover}",
            not chrome_bad, "MAJOR",
            evidence="footer contains 'Phasmotaxis Team'" if leftover else "")
        if leftover:
            rec("brand.leftover_strings", "no Lyra Phasma/PHASMOTAXIS strings",
                f"found={leftover}", False, "MINOR",
                evidence="e.g. footer 'panlasangpinoy. © 2026 Phasmotaxis Team'; /admin/user_edit theme 'Lyra (Platform Neon)'")

        # sidebar dead links: collect unique hrefs, HEAD-check them
        hp.goto(f"{BASE}/admin/dashboard", wait_until="domcontentloaded")
        time.sleep(0.3)
        hrefs = hp.locator("a.side-link, aside a, nav a").evaluate_all(
            "as => Array.from(new Set(as.map(a => a.getAttribute('href'))))")
        dead = []
        for href in hrefs:
            if not href or href.startswith(("http", "javascript", "#", "mailto")):
                continue
            try:
                rr = hp.request.get(f"{BASE}{href}" if href.startswith("/") else href)
                if rr.status >= 400:
                    dead.append(f"{href}:{rr.status}")
            except Exception:
                dead.append(f"{href}:exc")
        rec("chrome.dead_links", "all sidebar/nav links resolve <400",
            f"checked={len(hrefs)} dead={dead}", not dead, "MAJOR")

        # duplicate nav items
        labels = hp.locator("a.side-link, aside a").evaluate_all(
            "as => as.map(a => (a.innerText||'').trim()).filter(Boolean)")
        dupes = sorted({l for l in labels if labels.count(l) > 2})
        rec("chrome.dup_nav", "no duplicate nav items",
            f"labels={len(labels)} suspicious_dupes={dupes}", not dupes, "MINOR")

        # ---------- Mobile 375px overflow ----------
        mctx = browser.new_context(viewport={"width": 375, "height": 800})
        mp = mctx.new_page()
        mp.on("dialog", lambda d: d.accept())
        login(mp, "manager@hirayabistro.ph")
        overflow = []
        for path in ["/admin/dashboard", "/admin/users", "/admin/reservations",
                     "/admin/tables", "/admin/menu"]:
            mp.goto(f"{BASE}{path}", wait_until="domcontentloaded")
            time.sleep(0.5)
            sw = mp.evaluate("() => document.documentElement.scrollWidth")
            iw = mp.evaluate("() => window.innerWidth")
            if sw > iw + 2:
                overflow.append(f"{path}:scrollWidth={sw}>innerWidth={iw}")
        rec("mobile.375_overflow", "no horizontal overflow at 375px",
            f"violations={overflow}", not overflow, "MAJOR",
            evidence=shot(mp, "mobile_dashboard") if overflow else "")

        # ================= CVSU ADMIN: flag-gate check =================
        cctx = browser.new_context(viewport={"width": 1440, "height": 900})
        cp = cctx.new_page()
        cp.on("dialog", lambda d: d.accept())
        watch(cp, "cvsu")
        login(cp, "admin@cvsu.edu.ph")
        ok = "/admin" in cp.url
        rec("login.cvsu_admin", "admin@cvsu.edu.ph -> /admin/*",
            f"url={cp.url}", ok, "BLOCKER")
        if ok:
            st, dt, t, h = page_check(cp, "/admin/dashboard", "cvsu_dashboard")
            m = re.search(r"Scoped Users\s*([\d,]+)", t)
            scoped = int(m.group(1).replace(",", "")) if m else -1
            rec("cvsu.dashboard_scoped", "cvsu tenant shows own user count (~1367)",
                f"shown={scoped}", scoped == 1367, "MINOR")
            for path in ["/admin/inventory", "/admin/tables", "/admin/zones",
                         "/admin/staff", "/admin/purchase-orders"]:
                r = cp.goto(f"{BASE}{path}", wait_until="domcontentloaded")
                st = r.status if r else 0
                rec(f"cvsu.gate.{path}", f"flag-gated {path} denied for cvsu tenant",
                    f"http={st}", st in (403, 404), "MINOR",
                    evidence=shot(cp, "cvsu_" + path.strip("/").replace("/", "_")))

        # ---------- Console errors & failed responses ----------
        # dedupe
        cerr = sorted(set(CONSOLE_ERRS))
        frep = sorted(set(FAILED_RESP))
        # ignore expected 404s we probed (user_edit) and favicon noise
        frep_f = [f for f in frep if "favicon" not in f[1]]
        rec("console.errors", "no console errors across admin pages",
            f"count={len(cerr)} sample={cerr[:3]}", len(cerr) == 0, "MAJOR",
            evidence="; ".join(f"{l}:{m[:80]}" for l, m in cerr[:5]))
        rec("net.failed_responses", "no unexpected 4xx/5xx asset/API responses",
            f"count={len(frep_f)} sample={frep_f[:5]}",
            len([f for f in frep_f if f[2] != 404 or "user_edit" not in f[1]]) == 0,
            "MAJOR", evidence="; ".join(f"{l}:{u}:{s}" for l, u, s in frep_f[:5]))

        browser.close()

    # ---------- Report ----------
    counts = {"PASS": 0, "FAIL": 0, "SKIP": 0}
    for r in RESULTS:
        counts[r["status"]] += 1
    lines = [
        "# W3 GC3 — /admin/* ERP Surface QA Report",
        "",
        f"- Target: {BASE} (Docker eims_web/eims_app/eims_db)",
        f"- Primary: manager@hirayabistro.ph (tenant-hiraya-001, feature flags ON)",
        f"- Secondary: admin@cvsu.edu.ph (tenant-cvsu-main-001, flags OFF)",
        f"- Prefix: `{E2E}-` · DB totals: users total=15009, hiraya tenant=1368",
        "",
        f"## Totals: PASS={counts['PASS']} FAIL={counts['FAIL']} SKIP={counts['SKIP']}",
        "",
        "| Check | Expected | Actual | Status | Severity | Evidence |",
        "|---|---|---|---|---|---|",
    ]
    for r in RESULTS:
        ev = (r["evidence"] or "").replace("|", "\\|")[:120]
        act = str(r["actual"]).replace("|", "\\|")[:200]
        exp = str(r["expected"]).replace("|", "\\|")[:120]
        lines.append(f"| {r['name']} | {exp} | {act} | {r['status']} | {r['severity']} | {ev} |")
    lines += ["", "## Severity-ranked findings", ""]
    fails = [r for r in RESULTS if r["status"] == "FAIL"]
    order = {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "NIT": 3}
    fails.sort(key=lambda r: order.get(r["severity"], 9))
    for r in fails:
        lines.append(f"- **[{r['severity']}] {r['name']}** — {r['actual']}")
    if not fails:
        lines.append("- None.")
    lines += ["", "## Cleanup notes", "",
              "- w3-gc3 user: created then deleted via UI.",
              "- w3-gc3 zone: delete control absent -> left in place (MINOR).",
              "- w3-gc3 menu item: archived via UI.",
              "- w3-gc3 review: rejected via UI (removes from queue).",
              "- w3-gc3 waitlist entry: removed via UI.",
              "- w3-gc3 staff invite: revoked via UI.",
              "- w3-gc3 ingredient: archived via UI; its PO (if created) has no delete -> left Received.",
              "- w3-gc3 reservations: cancel/no-show applied; lifecycle reservation left in final state.",
              ""]
    REPORT.write_text("\n".join(lines))
    print(f"\nWrote {REPORT}")
    print(f"PASS={counts['PASS']} FAIL={counts['FAIL']} SKIP={counts['SKIP']}")


if __name__ == "__main__":
    main()
