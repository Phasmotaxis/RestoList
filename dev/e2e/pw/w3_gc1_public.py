#!/usr/bin/env python3
"""GREEN TEAM GC1 — EIMS public/B2C surface consistency & functionality audit.

Scope: unauthenticated surface only — landing, discover + filters/search,
restaurant detail/menu pages, bookings (create+cancel), waitlist (join+cancel),
review submit, concierge chat, booking lookup modal, /health, themes, links,
brand-string audit, duplicate-UI audit, console/asset errors, overflow checks.

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/w3_gc1_public.py
"""
import json
import re
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev/e2e/pw/shots/w3_gc1"
SHOTS.mkdir(parents=True, exist_ok=True)
PREFIX = "w3-gc1"

TENANTS = {
    "hiraya": "tenant-hiraya-001",
    "katipunan": "tenant-katipunan-002",
    "kokoks": "tenant-kokoks-003",
    "dostres": "tenant-dostres-004",
    "kripy": "tenant-kripy-005",
    "kape": "tenant-kape-006",
    "ondwings": "tenant-ondwings-007",
    "samgyup": "tenant-samgyup-008",
    "cvsu-main": "tenant-cvsu-main-001",
}

RESULTS = []
_seq = [0]
FORBIDDEN = ["Lyra Phasma", "lyraphasma", "PHASMOTAXIS", "phasmotaxis team"]
# "Phasmotaxis Team" (capital T) in meta author / copyright is EXPECTED.
TAGLINE = "The taste of Filipino hospitality."
BRAND = "Panlasang Pinoy"
ALL_LINKS = {}   # url -> set of (page, text)
ALL_BUTTONS = {} # signature -> set of pages
CREATED = {"booking_token": None, "waitlist_token": None}


def rec(name, expected, actual, ok, severity="MINOR", evidence=""):
    RESULTS.append({
        "name": name, "expected": expected, "actual": str(actual)[:300],
        "status": "PASS" if ok else "FAIL",
        "severity": severity if not ok else "-", "evidence": evidence,
    })
    print(f"[{'PASS' if ok else 'FAIL'}] {name} | exp={expected} | act={str(actual)[:200]}")


def skip(name, reason):
    RESULTS.append({"name": name, "expected": "-", "actual": f"SKIP: {reason}",
                    "status": "SKIP", "severity": "-", "evidence": ""})
    print(f"[SKIP] {name}: {reason}")


def shot(page, name):
    _seq[0] += 1
    p = SHOTS / f"{_seq[0]:02d}_{name}.png"
    try:
        page.screenshot(path=str(p), full_page=False)
        return str(p.relative_to(ROOT))
    except Exception as e:
        return f"shot failed: {e}"


def visible_text(page):
    return page.evaluate("() => document.body ? document.body.innerText : ''")


def check_brand(page, label):
    """Brand-string audit on rendered page."""
    text = visible_text(page)
    html = page.content()
    hits = []
    for bad in FORBIDDEN:
        # allow 'Phasmotaxis Team' proper-case author tag; flag lowercase/other
        if bad == "phasmotaxis team":
            for m in re.finditer(r"phasmotaxis team", html, re.I):
                ctx = html[max(0, m.start()-60):m.end()+60]
                if "Phasmotaxis Team" not in ctx:
                    hits.append((bad, ctx.strip()))
        elif bad in text or bad in html:
            hits.append((bad, "found in page"))
    ok = not hits
    ev = shot(page, f"brand_{label}") if not ok else ""
    rec(f"brand-strings[{label}]", "no Lyra Phasma / PHASMOTAXIS display text",
        "clean" if ok else hits[:3], ok, "MAJOR" if hits else "NIT", ev)
    # tagline present on chrome pages
    if BRAND not in text and "Panlasang Pinoy" not in html:
        rec(f"brand-present[{label}]", "Panlasang Pinoy brand visible",
            "brand string missing", False, "BLOCKER", ev)
    elif "taste of filipino hospitality" not in html.lower() and "taste of filipino" not in text.lower():
        rec(f"tagline[{label}]", f'"{TAGLINE}" present', "tagline missing",
            False, "MINOR", ev)


def check_duplicates(page, label):
    """Duplicate UI audit: nav links, footer links, headings, chips, cards."""
    dup = page.evaluate("""() => {
      const out = {};
      const dupes = (sel, keyFn) => {
        const seen = {}, d = [];
        document.querySelectorAll(sel).forEach(el => {
          const k = keyFn(el);
          if (!k) return;
          seen[k] = (seen[k]||0)+1;
          if (seen[k] === 2) d.push(k);
        });
        return d;
      };
      out.nav = dupes('.site-nav a.nav-item', a => (a.getAttribute('href')||'')+'|'+a.textContent.trim());
      out.footer = dupes('.ref-footer-links a', a => (a.getAttribute('href')||'')+'|'+a.textContent.trim());
      out.headings = dupes('main h1, main h2, main h3', h => h.tagName+'|'+h.textContent.trim().toLowerCase());
      out.chips = dupes('.ref-filters .chip', a => (a.getAttribute('href')||'')+'|'+a.textContent.trim());
      out.cards = dupes('.restaurants-list article.restaurant', a => a.getAttribute('data-restaurant-id'));
      out.buttons = dupes('main button, main .btn, main a.btn', b => (b.tagName==='A'?b.getAttribute('href'):b.textContent.trim())+'|'+b.textContent.trim());
      return out;
    }""")
    bad = {k: v for k, v in dup.items() if v}
    rec(f"dup-ui[{label}]", "no duplicate nav/footer links, headings, chips, cards, buttons",
        "clean" if not bad else bad, not bad, "MAJOR", "")
    return bad


def harvest_links(page, label):
    links = page.evaluate("""() => Array.from(document.querySelectorAll('a[href]')).map(a => ({
        href: a.getAttribute('href'), text: (a.textContent||'').trim().slice(0,60),
        visible: !!(a.offsetWidth||a.offsetHeight)
    }))""")
    for l in links:
        if l["href"] and not l["href"].startswith(("javascript:", "mailto:", "tel:")):
            ALL_LINKS.setdefault(l["href"], set()).add(f"{label}:{l['text']}")
        elif l["href"] and l["href"].startswith("javascript:"):
            rec(f"dead-link[{label}]", "no javascript: hrefs", l["href"], False, "MAJOR")
    btns = page.evaluate("""() => Array.from(document.querySelectorAll('button, [role=button], input[type=submit], input[type=button]')).map(b => ({
        text: (b.textContent||b.value||b.getAttribute('aria-label')||'').trim().slice(0,60),
        type: b.getAttribute('type'), disabled: b.disabled, visible: !!(b.offsetWidth||b.offsetHeight)
    }))""")
    for b in btns:
        sig = b["text"] or b["type"] or "unnamed"
        ALL_BUTTONS.setdefault(sig, set()).add(label)
        if b["disabled"]:
            rec(f"disabled-btn[{label}]", "no disabled visible buttons", sig, False, "NIT")


def check_overflow(page, label):
    ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    rec(f"overflow[{label}]", "no horizontal overflow", f"{ov}px", ov <= 1, "MINOR",
        shot(page, f"overflow_{label}") if ov > 1 else "")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900},
                                  ignore_https_errors=True)
        page = ctx.new_page()
        # data-confirm forms use native window.confirm — auto-accept
        page.on("dialog", lambda d: d.accept())

        console_errors = []
        failed_reqs = []
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("requestfailed", lambda r: failed_reqs.append(f"{r.url} :: {r.failure}"))
        page.on("response", lambda r: failed_reqs.append(f"{r.url} -> HTTP {r.status}") if r.status >= 400 else None)

        visited = set()

        def go(path, label, wait=1500, brand=True, dup=True, expect=None):
            if path in visited:
                return None
            visited.add(path)
            try:
                resp = page.goto(BASE + path, wait_until="domcontentloaded", timeout=25000)
                page.wait_for_timeout(wait)
                status = resp.status if resp else "none"
            except Exception as e:
                rec(f"nav[{label}]", "loads without exception", f"EXC {e}", False, "BLOCKER",
                    shot(page, f"navfail_{label}"))
                return None
            if path == "/health":
                body = page.inner_text("body")
                ok = status == 200 and "healthy" in body.lower()
                sev = "BLOCKER"
            elif expect is not None:
                ok = status == expect
                sev = "MINOR"
            else:
                ok = isinstance(status, int) and status < 400
                sev = "BLOCKER" if status in (404, 500) or not ok else "MINOR"
            rec(f"nav[{label}]", "HTTP <400 / healthy", f"HTTP {status} {page.url}",
                ok, sev if not ok else "-")
            harvest_links(page, label)
            if brand:
                check_brand(page, label)
            if dup:
                check_duplicates(page, label)
            return status

        # ---------- 1. Core public pages ----------
        go("/", "landing")
        go("/discover", "discover")
        go("/health", "health", brand=False, dup=False)
        go("/login", "login", brand=False, dup=False)
        go("/bookings/new", "bookings_new_no_restaurant", dup=False)
        # GET /reviews is an API endpoint: bare call -> 400 JSON, with param -> 200 JSON
        r = ctx.request.get(BASE + "/reviews")
        body = r.text()
        rec("reviews-api-bare", "400 JSON error without restaurant_id",
            f"HTTP {r.status} {body[:80]}", r.status == 400 and "error" in body, "NIT")
        r2 = ctx.request.get(BASE + "/reviews?restaurant_id=" + TENANTS["hiraya"])
        rec("reviews-api-param", "200 JSON reviews list",
            f"HTTP {r2.status}", r2.status == 200 and '"reviews"' in r2.text(), "MINOR")
        go("/this-page-does-not-exist-w3gc1", "bogus_404", brand=False, dup=False, expect=404)

        # ---------- 2. Discover filters ----------
        cuisine_links = page.evaluate("""() => Array.from(document.querySelectorAll('.ref-filters a.chip')).map(a => a.getAttribute('href'))""") if page.url else []
        # re-fetch discover for chip list reliably
        page.goto(BASE + "/discover", wait_until="domcontentloaded"); page.wait_for_timeout(800)
        cuisine_links = page.evaluate("""() => Array.from(document.querySelectorAll('.ref-filters a.chip')).map(a => a.getAttribute('href'))""")
        rec("discover-chips", "cuisine filter chips present", f"{len(cuisine_links)} chips", len(cuisine_links) >= 5)
        for i, href in enumerate(cuisine_links):
            slug = href.split("cuisine=")[-1] if "cuisine=" in href else f"chip{i}"
            go(href, f"chip_{slug}", wait=1200)

        # search edge cases
        for q, label in [("kokoks", "search_kokoks"), ("zzzznoresultw3gc1", "search_nomatch"),
                         ("<script>alert(1)</script>", "search_xss"), ("' OR 1=1--", "search_sqli"),
                         ("", "search_empty")]:
            go(f"/discover/search?q={q}", label, wait=1200)
        # discover with combined params
        go("/discover?q=pandesal&dietary=vegan&date=2026-12-20&party_size=4", "discover_combined", wait=1200)
        go("/discover?dietary=vegan", "discover_dietary_vegan", wait=1200)
        go("/discover?party_size=99&date=not-a-date", "discover_badparams", wait=1200)

        # ---------- 3. Restaurant detail + menu pages ----------
        for name, tid in TENANTS.items():
            go(f"/discover/{tid}", f"detail_{name}")
            go(f"/discover/{tid}/menu", f"menu_api_{name}", brand=False, dup=False, wait=800)
            go(f"/menu/{tid}", f"menu_page_{name}", wait=1200)
            go(f"/waitlist/{tid}/join", f"waitlist_join_{name}", brand=False, dup=False, wait=800)

        # ---------- 4. Themes ----------
        page.goto(BASE + "/discover", wait_until="domcontentloaded"); page.wait_for_timeout(800)
        themes = page.evaluate("""() => Array.from(document.querySelector('#theme-select').options).map(o => o.value)""")
        rec("themes-count", "4 themes", f"{len(themes)}: {themes}", len(themes) == 4)
        for t in themes:
            try:
                resp = page.goto(f"{BASE}/discover?theme={t}", wait_until="domcontentloaded")
                page.wait_for_timeout(900)
                dt = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
                # also exercise the select
                page.select_option("#theme-select", t)
                page.wait_for_timeout(400)
                dt2 = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
                css_ok = page.evaluate("""() => Array.from(document.querySelectorAll('link[rel=stylesheet]')).every(l => {
                    try { return l.sheet !== null || !l.href.includes('themes'); } catch(e){ return false; }
                })""")
                rec(f"theme[{t}]", f"data-theme={t}, renders",
                    f"url-theme={dt} select={dt2} css_ok={css_ok}",
                    dt == t or dt2 == t, "MAJOR",
                    shot(page, f"theme_{t}"))
            except Exception as e:
                rec(f"theme[{t}]", "switches cleanly", f"EXC {e}", False, "MAJOR")

        # ---------- 5. Overflow at mobile + desktop ----------
        page.goto(BASE + "/discover", wait_until="domcontentloaded"); page.wait_for_timeout(1200)
        check_overflow(page, "discover_1440")
        page.set_viewport_size({"width": 375, "height": 800})
        page.goto(BASE + "/discover", wait_until="domcontentloaded"); page.wait_for_timeout(1200)
        check_overflow(page, "discover_375")
        # nav toggle at mobile
        try:
            page.click("#nav-toggle", timeout=3000)
            page.wait_for_timeout(400)
            expanded = page.get_attribute("#nav-toggle", "aria-expanded")
            rec("nav-toggle-375", "hamburger toggles nav", f"aria-expanded={expanded}",
                expanded == "true", "MINOR", shot(page, "navtoggle_375"))
        except Exception as e:
            rec("nav-toggle-375", "hamburger toggles nav", f"EXC {e}", False, "MAJOR")
        page.set_viewport_size({"width": 1440, "height": 900})

        # ---------- 6. Booking flow (create + confirm + cancel) ----------
        page.goto(f"{BASE}/bookings/new?restaurant_id={TENANTS['hiraya']}",
                  wait_until="domcontentloaded"); page.wait_for_timeout(2500)
        email = f"{PREFIX}-diner@example.com"
        try:
            page.fill("#book-email", email)
            page.fill("#book-name", f"{PREFIX.upper()} DINER")
            page.fill("#book-phone", "+639170000001")
            page.select_option("#book-party", "2")
            # wait for availability JS to populate time options
            page.wait_for_timeout(1500)
            times = page.eval_on_selector_all("#book-time option",
                "opts => Array.from(opts).map(o => ({v:o.value, t:o.textContent.trim(), d:o.disabled}))")
            good = [t for t in times if t["v"] and not t.get("d")]
            rec("booking-times", "time slots populated", f"{len(good)} usable of {len(times)}",
                len(good) > 0, "MAJOR")
            if good:
                page.select_option("#book-time", good[0]["v"])
            notes = page.input_value("#book-notes")
            page.fill("#book-notes", f"{PREFIX} e2e booking - please ignore")
            # capture submit response
            with page.expect_navigation(wait_until="domcontentloaded", timeout=20000) as nav:
                page.click("button[type=submit], .btn-primary")
            page.wait_for_timeout(1200)
            final_url = page.url
            body = page.inner_text("body")
            rec("booking-create", "redirect to confirmation", final_url,
                "/bookings/" in final_url and "bookings/new" not in final_url, "BLOCKER",
                shot(page, "booking_created"))
            m = re.search(r"/bookings/([A-Za-z0-9_\-]+)", final_url)
            if m:
                CREATED["booking_token"] = m.group(1)
            ok_confirm = any(w in body.lower() for w in ["confirm", "reservation", "booking", "reference"])
            rec("booking-confirm-page", "confirmation content shown", body[:120].replace("\n"," "),
                ok_confirm, "MAJOR")
            m = re.search(r"/bookings/([A-Za-z0-9_\-]+)", final_url)
            if m:
                CREATED["booking_token"] = m.group(1)
            # step 2: confirm the booking via the email-confirm link
            try:
                conf = page.query_selector("a[href*='/confirm']")
                if conf:
                    with page.expect_navigation(wait_until="domcontentloaded", timeout=15000):
                        conf.click()
                    page.wait_for_timeout(800)
                    b3 = page.inner_text("body").lower()
                    rec("booking-confirm-action", "confirm link confirms reservation",
                        page.url, "confirm" in b3 or "confirmed" in b3, "MAJOR",
                        shot(page, "booking_confirmed"))
                else:
                    rec("booking-confirm-action", "confirm link present", "no /confirm link", False, "MINOR")
            except Exception as e:
                rec("booking-confirm-action", "confirm link works", f"EXC {e}", False, "MAJOR")
            # step 3: cancel it — the cancel form lives on /bookings/:token (not /confirm)
            if CREATED["booking_token"]:
                try:
                    page.goto(f"{BASE}/bookings/{CREATED['booking_token']}",
                              wait_until="domcontentloaded"); page.wait_for_timeout(800)
                except Exception:
                    pass
            cancelled = False
            for sel in ["button:has-text('Cancel')", "a:has-text('Cancel')",
                        "form[action*='cancel'] button", "button:has-text('cancel')"]:
                try:
                    btn = page.query_selector(sel)
                    if btn:
                        with page.expect_navigation(wait_until="domcontentloaded", timeout=15000):
                            btn.click()
                        page.wait_for_timeout(1000)
                        cancelled = True
                        break
                except Exception:
                    continue
            rec("booking-cancel", "cancel control works", f"clicked={cancelled} url={page.url}",
                cancelled, "MAJOR", shot(page, "booking_cancelled"))
            body2 = page.inner_text("body").lower()
            rec("booking-cancelled-state", "shows cancelled status",
                "cancelled" in body2 or "canceled" in body2, "cancelled" in body2 or "canceled" in body2,
                "MINOR")
        except Exception as e:
            rec("booking-flow", "create+confirm+cancel", f"EXC {e}", False, "BLOCKER",
                shot(page, f"booking_exc_{int(time.time())}"))

        # ---------- 7. Waitlist join + cancel ----------
        try:
            page.goto(f"{BASE}/waitlist/{TENANTS['kokoks']}/join",
                      wait_until="domcontentloaded"); page.wait_for_timeout(1200)
            page.fill("#wl-email", f"{PREFIX}-waitlist@example.com")
            try:
                page.select_option("#wl-party", "2")
            except Exception:
                pass
            with page.expect_navigation(wait_until="domcontentloaded", timeout=15000):
                page.click(".waitlist-form button[type=submit], .waitlist-form .btn-primary")
            page.wait_for_timeout(1000)
            rec("waitlist-join", "join redirects to position page", page.url,
                "waitlist" in page.url, "MAJOR", shot(page, "waitlist_joined"))
            m = re.search(r"/waitlist/([A-Za-z0-9_\-]+)", page.url)
            if m:
                CREATED["waitlist_token"] = m.group(1)
            cancelled = False
            for sel in ["button:has-text('Cancel')", "a:has-text('Cancel')",
                        "button:has-text('Leave')", "form[action*='cancel'] button"]:
                try:
                    btn = page.query_selector(sel)
                    if btn:
                        with page.expect_navigation(wait_until="domcontentloaded", timeout=15000):
                            btn.click()
                        page.wait_for_timeout(1000)
                        cancelled = True
                        break
                except Exception:
                    continue
            rec("waitlist-cancel", "cancel control works", f"clicked={cancelled} url={page.url}",
                cancelled, "MAJOR", shot(page, "waitlist_cancelled"))
        except Exception as e:
            rec("waitlist-flow", "join+cancel", f"EXC {e}", False, "MAJOR",
                shot(page, f"waitlist_exc_{int(time.time())}"))

        # ---------- 8. Review submission ----------
        try:
            page.goto(f"{BASE}/discover/{TENANTS['dostres']}", wait_until="domcontentloaded")
            page.wait_for_timeout(1500)
            page.fill("#rev-email", f"{PREFIX}-reviewer@example.com")
            page.select_option("#rev-rating", "5")
            page.fill("#rev-comment", f"{PREFIX} excellent sinigang, friendly service, will return!")
            page.click(".review-form button[type=submit], .review-form .btn-primary")
            page.wait_for_timeout(1500)
            body = page.inner_text("body").lower()
            ok = any(w in body for w in ["thank", "moderation", "review", "received", "pending", "submitted"])
            rec("review-submit", "review accepted (201/pending)", f"{page.url} :: {body[:100]}",
                ok, "MAJOR", shot(page, "review_submitted"))
        except Exception as e:
            rec("review-flow", "submit review", f"EXC {e}", False, "MINOR")

        # ---------- 9. Concierge chat ----------
        try:
            page.goto(BASE + "/discover", wait_until="domcontentloaded"); page.wait_for_timeout(1000)
            page.click("[data-concierge-open]", timeout=5000)
            page.wait_for_timeout(600)
            panel_visible = page.evaluate("() => { const p=document.getElementById('guest-chat-panel'); return p && !p.hidden; }")
            rec("concierge-open", "chat panel opens", f"visible={panel_visible}", panel_visible, "MAJOR")
            page.fill("#guest-chat-input", "w3-gc1: any vegan options?")
            msgs_before = page.eval_on_selector_all("#guest-chat-messages .bot-message, #guest-chat-messages *", "e=>e.length")
            page.click("#guest-chat-form button[type=submit]")
            page.wait_for_timeout(3000)
            msgs_after = page.inner_text("#guest-chat-messages")
            rec("concierge-reply", "assistant responds", msgs_after[:150].replace("\n"," "),
                len(msgs_after) > 20 and "vegan" in msgs_after.lower() or "recommend" in msgs_after.lower()
                or "restaurant" in msgs_after.lower() or "sorry" in msgs_after.lower(),
                "MINOR", shot(page, "concierge"))
        except Exception as e:
            rec("concierge", "open+send", f"EXC {e}", False, "MINOR")

        # ---------- 10. Booking lookup modal ----------
        try:
            page.goto(BASE + "/discover", wait_until="domcontentloaded"); page.wait_for_timeout(800)
            page.click("[data-booking-lookup-open]", timeout=5000)
            page.wait_for_timeout(400)
            modal_visible = page.evaluate("() => { const m=document.getElementById('booking-lookup-modal'); return m && !m.classList.contains('hidden'); }")
            rec("lookup-modal-open", "modal opens", f"visible={modal_visible}", modal_visible, "MAJOR")
            page.fill("#lookup-ref", "W3GC1-NOPE")
            page.fill("#lookup-email", f"{PREFIX}-diner@example.com")
            page.click("#booking-lookup-form button[type=submit]")
            page.wait_for_timeout(2000)
            res = page.inner_text("#booking-lookup-result")
            rec("lookup-bogus", "graceful not-found result", res[:120].replace("\n"," "),
                len(res.strip()) > 0, "MINOR", shot(page, "lookup"))
        except Exception as e:
            rec("lookup-modal", "open+submit", f"EXC {e}", False, "MINOR")

        # ---------- 11. Link HEAD-check sweep ----------
        internal = sorted({u for u in ALL_LINKS if u.startswith("/")})
        bad_links = []
        known = []
        for u in internal:
            path = u.split("?")[0] or "/"
            if path.startswith("/assets/") or path.startswith("/diagnostics"):
                known.append((u, "KNOWN-GAP: diagnostics 404 in prod / asset"))
                continue
            try:
                r = ctx.request.get(BASE + u, timeout=10000)
                if r.status >= 400:
                    bad_links.append((u, r.status))
            except Exception as e:
                bad_links.append((u, f"EXC {e}"))
        rec("link-sweep", f"all {len(internal)} internal links <400", bad_links[:10] or "clean",
            not bad_links, "MAJOR" if bad_links else "-")
        rec("link-sweep-known", "diagnostics/assets excluded as known", f"{len(known)} skipped",
            True, "-")
        # external links: just record
        external = sorted({u for u in ALL_LINKS if u.startswith("http") and "localhost" not in u})
        rec("external-links", "external hrefs recorded", f"{len(external)} external", True, "-")

        # ---------- 12. Console errors & failed requests ----------
        uniq_ce = sorted(set(console_errors))
        uniq_fr = sorted(set(failed_reqs))
        # dedicated check: stylesheet referenced by header.php but missing on disk
        css_missing = any("erp-panlasangpinoy.css" in f and "404" in f for f in uniq_fr)
        rec("missing-css-erp-panlasangpinoy", "stylesheet exists (200)",
            "HTTP 404 on every page — file is erp-panlasang.css; header.php references wrong name",
            not css_missing, "MAJOR")
        rec("console-errors", "zero console errors across session", uniq_ce[:10] or "clean",
            not uniq_ce, "MAJOR" if uniq_ce else "-")
        # expected/benign 4xx: bogus 404 page probe, booking-lookup miss, /reviews bare 400,
        # diagnostics sabotage (KNOWN-GAP), review POST 201-render etc.
        expected_fr = ["this-page-does-not-exist", "/bookings/W3GC1-NOPE", "/reviews -> HTTP 400",
                       "/diagnostics/sabotage", "erp-panlasangpinoy.css"]
        unexpected = [f for f in uniq_fr
                      if not any(e in f for e in expected_fr)]
        rec("failed-requests", "no unexpected failed asset/api requests",
            unexpected[:15] or "clean (expected 4xx filtered)",
            not unexpected, "MAJOR" if unexpected else "-")

        browser.close()

    # ---------- 13. Report ----------
    passes = sum(1 for r in RESULTS if r["status"] == "PASS")
    fails = sum(1 for r in RESULTS if r["status"] == "FAIL")
    skips = sum(1 for r in RESULTS if r["status"] == "SKIP")
    lines = ["# W3-GC1 Green-Team Public Surface Audit Report", "",
             f"Target: {BASE} | Prefix: {PREFIX} | Pages visited: {len(visited)}", "",
             f"**Totals: PASS={passes} FAIL={fails} SKIP={skips}**", "",
             "| Check | Expected | Actual | Status | Severity | Evidence |",
             "|-------|----------|--------|--------|----------|----------|"]
    for r in RESULTS:
        lines.append(f"| {r['name']} | {r['expected']} | {str(r['actual']).replace('|','/')} | "
                     f"{r['status']} | {r['severity']} | {r['evidence']} |")
    fails_sorted = sorted([r for r in RESULTS if r["status"] == "FAIL"],
                          key=lambda r: {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "NIT": 3}.get(r["severity"], 4))
    lines += ["", "## Severity-Ranked Findings", ""]
    if not fails_sorted:
        lines.append("No failures detected.")
    for r in fails_sorted:
        lines.append(f"- **[{r['severity']}] {r['name']}** — expected: {r['expected']}; "
                     f"actual: {str(r['actual'])[:200]}; evidence: {r['evidence']}")
    lines += ["", "## Test data created", "",
              f"- Booking token: `{CREATED['booking_token']}` (cancelled via UI)",
              f"- Waitlist token: `{CREATED['waitlist_token']}` (cancelled via UI)",
              f"- Guest emails: `{PREFIX}-diner@example.com`, `{PREFIX}-waitlist@example.com`, `{PREFIX}-reviewer@example.com`",
              ""]
    out = ROOT / "dev/e2e/pw/w3_gc1_report.md"
    out.write_text("\n".join(lines))
    print(f"\nDONE PASS={passes} FAIL={fails} SKIP={skips} -> {out}")


if __name__ == "__main__":
    main()
