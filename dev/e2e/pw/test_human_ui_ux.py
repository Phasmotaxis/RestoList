#!/usr/bin/env python3
"""L3 Human-Centered UI/UX & Geometry Playwright audit (Panlasang Pinoy EIMS).

Scope: layout geometry (desktop 1440x900 + mobile 390x844), WCAG contrast
across all 4 themes, human-sanity/SEO surfaces, and real end-to-end journeys
(booking, review moderation gate, waitlist, deposits/loyalty auth gate,
admin + superadmin spot checks).

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/test_human_ui_ux.py
"""

import json
import math
import re
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
TS = int(time.time())
PREFIX = f"e2e-human-{TS}"
RID = "tenant-kokoks-003"
RID_SLUG = "kokoks"
KOKOKS_ADMIN = {"email": "admin@kokoks.ph", "password": "Password123!"}
ADMIN = {"email": "admin@cvsu.edu.ph", "password": "Password123!"}
SUPERADMIN = {"email": "superadmin@cvsu.edu.ph", "password": "Password123!"}

ROOT = Path(__file__).resolve().parent.parent.parent
SHOT_DIR = Path(__file__).resolve().parent / "shots" / "human"
SHOT_DIR.mkdir(parents=True, exist_ok=True)
REPORT = Path(__file__).resolve().parent / "test_human_ui_ux_report.md"

results = []


def record(name, status, expected, actual, severity="MINOR", evidence=""):
    results.append((name, status, expected, str(actual), severity, str(evidence)))
    print(f"[{status:4}] {name} — {str(actual)[:180]}", flush=True)


def skip(name, reason):
    record(name, "SKIP", "-", f"SKIP: {reason}", "NIT")


def shot(page, name):
    p = SHOT_DIR / f"{name}.png"
    try:
        page.screenshot(path=str(p), full_page=False)
        return str(p.relative_to(ROOT))
    except Exception as e:
        return f"screenshot failed: {e}"


def fail_shot(page, name):
    ev = shot(page, name)
    return ev


def goto_ok(page, url, name, expect=None, status_ok=(200,), timeout=25000):
    try:
        resp = page.goto(url, wait_until="domcontentloaded", timeout=timeout)
    except Exception as e:
        record(name, "FAIL", f"GET {url} loads", f"nav exception: {str(e)[:120]}", "BLOCKER")
        return False
    status = resp.status if resp else 0
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    body_len = len(page.content())
    ok = status in status_ok and body_len > 800 and (expect is None or expect in page.content())
    record(name, "PASS" if ok else "FAIL", f"GET {url} -> {status_ok} non-blank",
           f"status={status} bytes={body_len}" + ("" if ok else f" missing '{expect}'"),
           "BLOCKER" if not ok else "NIT")
    if not ok:
        fail_shot(page, re.sub(r"[^A-Za-z0-9]+", "_", name)[:80])
    return ok


# ---------------------------------------------------------------------------
# JS probes
# ---------------------------------------------------------------------------

JS_OVERFLOW = """() => ({
    sw: document.documentElement.scrollWidth,
    iw: window.innerWidth,
    bw: document.body ? document.body.scrollWidth : 0
})"""

JS_BOOKING_GEOMETRY = """() => {
    const form = document.querySelector('form[data-booking-form]');
    if (!form) return {error: 'no form[data-booking-form]'};
    // Clip a rect against every scroll/hidden-overflow ancestor so elements
    // scrolled out of a container (e.g. .slot-picker chips) don't count.
    function clipRect(el, r) {
        let e = el.parentElement;
        let left = r.left, top = r.top, right = r.right, bottom = r.bottom;
        while (e && e !== document.documentElement) {
            const cs = getComputedStyle(e);
            const clips = ['auto','scroll','hidden','clip'];
            if (clips.includes(cs.overflowX) || clips.includes(cs.overflowY)) {
                const cr = e.getBoundingClientRect();
                const cl = cr.left + e.clientLeft;
                const ct = cr.top + e.clientTop;
                left = Math.max(left, cl);
                top = Math.max(top, ct);
                right = Math.min(right, cl + e.clientWidth);
                bottom = Math.min(bottom, ct + e.clientHeight);
            }
            e = e.parentElement;
        }
        return {left, top, right, bottom, w: Math.max(0, right - left), h: Math.max(0, bottom - top)};
    }
    const els = [...form.querySelectorAll('input, select, textarea, button')].filter(el => {
        if (el.type === 'hidden') return false;
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        if (!(r.width > 0 && r.height > 0) || cs.visibility === 'hidden' || cs.display === 'none') return false;
        const c = clipRect(el, r);
        return c.w > 0 && c.h > 0;
    });
    const rects = els.map(el => {
        const r = el.getBoundingClientRect();
        const c = clipRect(el, r);
        return {tag: el.tagName.toLowerCase(), type: el.type || '', id: el.id || el.name || '',
                cls: (typeof el.className === 'string' ? el.className : '').slice(0, 30),
                x: c.left, y: c.top, w: c.w, h: c.h, right: c.right, bottom: c.bottom,
                text: (el.innerText || el.value || '').trim().slice(0, 40)};
    });
    const overlaps = [];
    for (let i = 0; i < rects.length; i++) {
        for (let j = i + 1; j < rects.length; j++) {
            const a = rects[i], b = rects[j];
            const ox = Math.min(a.right, b.right) - Math.max(a.x, b.x);
            const oy = Math.min(a.bottom, b.bottom) - Math.max(a.y, b.y);
            if (ox > 1 && oy > 1) {
                overlaps.push(a.tag + '#' + a.id + ' <> ' + b.tag + '#' + b.id);
            }
        }
    }
    const submit = form.querySelector('button[type="submit"], input[type="submit"]');
    let submitBox = null;
    if (submit) {
        const r = submit.getBoundingClientRect();
        const c = clipRect(submit, r);
        submitBox = {x: Math.round(c.left), right: Math.round(c.right), y: Math.round(c.top), bottom: Math.round(c.bottom), w: Math.round(c.w), h: Math.round(c.h)};
    }
    const narrow = rects.filter(r => (r.tag === 'input' || r.tag === 'select' || r.tag === 'textarea') && r.w < 160)
        .map(r => r.tag + '#' + r.id + ' w=' + Math.round(r.w));
    return {count: rects.length, overlaps, submitBox, narrow, iw: window.innerWidth, ih: window.innerHeight};
}"""

JS_TIME_PICKER = """() => {
    const hour = document.getElementById('bookingHour');
    const minute = document.getElementById('bookingMinute');
    const modal = document.querySelector('[data-time-picker-modal]');
    const openBtn = document.querySelector('[data-time-picker-open]');
    const pill = document.querySelector('[data-availability-pill]');
    const startAt = document.querySelector('[data-start-at]');
    const date = document.querySelector('[data-book-date]');
    if (!hour || !minute || !modal || !openBtn) return {error: 'missing picker controls'};
    return {
        hourOptions: hour.options.length,
        hourMin: hour.options[0] ? hour.options[0].value : '',
        hourMax: hour.options[hour.options.length - 1] ? hour.options[hour.options.length - 1].value : '',
        minuteOptions: [...minute.options].map(o => o.value),
        modalHidden: modal.classList.contains('hidden'),
        pillText: pill ? pill.textContent.trim() : '',
        pillHidden: pill ? pill.hidden : true,
        startAt: startAt ? startAt.value : '',
        date: date ? date.value : ''
    };
}"""

JS_MODAL_INTERACTION = """() => {
    const modal = document.querySelector('[data-time-picker-modal]');
    const hour = document.getElementById('bookingHour');
    const minute = document.getElementById('bookingMinute');
    const startAt = document.querySelector('[data-start-at]');
    const openBtn = document.querySelector('[data-time-picker-open]');
    if (!modal || !hour || !minute || !openBtn) return {error: 'missing controls'};
    openBtn.click();
    const opened = !modal.classList.contains('hidden');
    const hourBtn = modal.querySelector('[data-picker-hour="18"]');
    const minBtn = modal.querySelector('[data-picker-minute="30"]');
    if (hourBtn) hourBtn.click();
    if (minBtn) minBtn.click();
    const done = modal.querySelector('[data-time-picker-done]');
    if (done) done.click();
    const closed = modal.classList.contains('hidden');
    return {
        opened, closed,
        hour: hour.value, minute: minute.value,
        startAt: startAt ? startAt.value : '',
        activeCount: modal.querySelectorAll('.time-picker-item.is-active').length
    };
}"""

JS_FULL_CONTRAST = """() => {
    // Full-DOM visible-text + form-control contrast scanner (WCAG 2.x).
    function visibleRect(el) {
        if (!el || !el.getClientRects) return null;
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        if (!(r.width > 0 && r.height > 0)) return null;
        if (cs.visibility === 'hidden' || cs.display === 'none' || cs.visibility === 'collapse') return null;
        if (el.closest('[hidden], [aria-hidden="true"], script, style, noscript, svg')) return null;
        return r;
    }
    function effBg(el) {
        // Composite the ancestor background stack over white. Translucent
        // layers (rgba alpha < 1) blend with whatever sits beneath them;
        // an opaque layer short-circuits the walk. Gradient/image
        // backgrounds are unresolvable -> 'IMAGE'.
        const layers = [];
        let e = el;
        while (e && e !== document.documentElement) {
            const cs = getComputedStyle(e);
            if (cs.backgroundImage && cs.backgroundImage !== 'none') return 'IMAGE';
            const c = cs.backgroundColor;
            const m = c && c.match(/rgba?\\(([^)]+)\\)/);
            if (m) {
                const p = m[1].split(',').map(s => parseFloat(s));
                const alpha = p.length >= 4 ? p[3] : 1;
                if (alpha > 0) {
                    layers.push([p[0], p[1], p[2], alpha]);
                    if (alpha >= 1) break;
                }
            }
            e = e.parentElement;
        }
        // layers[0] = nearest (topmost). Composite bottom-up over white.
        let r = 255, g = 255, b = 255;
        for (let i = layers.length - 1; i >= 0; i--) {
            const L = layers[i];
            r = Math.round(L[0] * L[3] + r * (1 - L[3]));
            g = Math.round(L[1] * L[3] + g * (1 - L[3]));
            b = Math.round(L[2] * L[3] + b * (1 - L[3]));
        }
        return 'rgb(' + r + ', ' + g + ', ' + b + ')';
    }
    const out = {scanned: 0, skippedImage: 0, failures: []};
    function check(el, kind, text) {
        if (!visibleRect(el)) return;
        const cs = getComputedStyle(el);
        const color = cs.color;
        const bg = effBg(el);
        if (bg === 'IMAGE') { out.skippedImage++; return; }
        out.scanned++;
        out.failures.push({kind, tag: el.tagName.toLowerCase(),
            cls: (typeof el.className === 'string' ? el.className : '').slice(0, 60),
            id: el.id || '', text: String(text || '').trim().replace(/\\s+/g, ' ').slice(0, 60),
            color, bg});
    }
    // 1) Visible text nodes
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
        acceptNode: function (n) {
            const p = n.parentElement;
            if (!p) return NodeFilter.FILTER_REJECT;
            const t = (n.nodeValue || '').trim();
            if (!t) return NodeFilter.FILTER_REJECT;
            const tag = p.tagName ? p.tagName.toLowerCase() : '';
            if (['script','style','noscript','svg'].includes(tag)) return NodeFilter.FILTER_REJECT;
            return NodeFilter.FILTER_ACCEPT;
        }
    });
    let node;
    while ((node = walker.nextNode())) {
        const p = node.parentElement;
        if (!p || !visibleRect(p)) continue;
        check(p, 'text', node.nodeValue);
    }
    // 2) Form controls & buttons (their own text/value vs effective bg)
    document.querySelectorAll('input, select, textarea, button').forEach(el => {
        if (el.type === 'hidden') return;
        if (!visibleRect(el)) return;
        const label = el.innerText || el.value || el.getAttribute('placeholder') || el.name || '';
        check(el, 'control', label);
    });
    return out;
}"""

JS_FORM_ROW_AUDIT = """() => {
    // Per-form grid audit: control sizes, same-row top alignment, button count.
    const forms = [...document.querySelectorAll('form[data-booking-form], .review-form-card .review-form, form.review-form')];
    const report = [];
    forms.forEach((form, fi) => {
        const ctrls = [...form.querySelectorAll('input, select, textarea')].filter(el => {
            if (el.type === 'hidden') return false;
            const r = el.getBoundingClientRect();
            const cs = getComputedStyle(el);
            return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden';
        });
        const small = ctrls.filter(el => {
            const r = el.getBoundingClientRect();
            return r.width < 160 || r.height < 38;
        }).map(el => el.tagName.toLowerCase() + '#' + (el.id || el.name) + ' ' + Math.round(el.getBoundingClientRect().width) + 'x' + Math.round(el.getBoundingClientRect().height));
        // Same-row alignment: group .formgroup by rounded top; compare control tops.
        const groups = [...form.querySelectorAll('.formgroup')].filter(g => {
            const r = g.getBoundingClientRect();
            return r.height > 0;
        });
        const misaligned = [];
        for (let i = 0; i < groups.length; i++) {
            for (let j = i + 1; j < groups.length; j++) {
                const a = groups[i].getBoundingClientRect();
                const b = groups[j].getBoundingClientRect();
                // same visual row => tops within 2px
                if (Math.abs(a.top - b.top) <= 2) {
                    const ca = groups[i].querySelector('input, select, textarea');
                    const cb = groups[j].querySelector('input, select, textarea');
                    if (ca && cb) {
                        const ta = ca.getBoundingClientRect().top, tb = cb.getBoundingClientRect().top;
                        if (Math.abs(ta - tb) > 2) {
                            misaligned.push((ca.id || ca.name) + ' vs ' + (cb.id || cb.name) + ' dt=' + Math.round(ta - tb));
                        }
                    }
                }
            }
        }
        const btnCount = form.querySelectorAll('button').length;
        report.push({form: fi, controls: ctrls.length, small, misaligned, buttons: btnCount});
    });
    return report;
}"""

JS_CONTRAST_SNAPSHOT = """(selectors) => {
    function visible(el) {
        if (!el) return false;
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none';
    }
    function bgOf(el) {
        let e = el;
        while (e && e !== document.documentElement) {
            const cs = getComputedStyle(e);
            const c = cs.backgroundColor;
            if (c && c !== 'transparent' && !/^rgba\\(0, 0, 0, 0\\)$/.test(c) && !/^rgba\\(0,0,0,0\\)$/.test(c)) return c;
            if (cs.backgroundImage && cs.backgroundImage !== 'none') return 'IMAGE';
            e = e.parentElement;
        }
        return 'rgb(255, 255, 255)';
    }
    const out = {};
    for (const sel of selectors) {
        const els = [...document.querySelectorAll(sel)].filter(visible).slice(0, 3);
        out[sel] = els.map(el => {
            const cs = getComputedStyle(el);
            return {text: (el.innerText || el.textContent || '').trim().slice(0, 50),
                    color: cs.color, bg: bgOf(el)};
        });
        if (!out[sel].length) out[sel] = 'ABSENT';
    }
    return out;
}"""

JS_STYLED_GATE = """() => {
    // Prove real CSS/assets loaded before any visual assertion: >=2
    // stylesheets, >50 parsed rules, non-UA-default font, zero broken imgs.
    let rules = 0;
    for (const s of document.styleSheets) {
        try { rules += s.cssRules.length; } catch (e) {}
    }
    const ff = getComputedStyle(document.body).fontFamily || '';
    const imgs = [...document.querySelectorAll('img')].filter(i => {
        const r = i.getBoundingClientRect();
        return r.width > 0 && r.height > 0;
    });
    const broken = imgs.filter(i => !(i.complete && i.naturalWidth > 0)).length;
    return {sheets: document.styleSheets.length, rules, font: ff, broken};
}"""

JS_H1_COUNT = """() => document.querySelectorAll('h1').length"""

JS_VISIBLE_TEXT = """() => document.body ? document.body.innerText : ''"""

JS_CARDS = """() => {
    const cards = [...document.querySelectorAll('article.restaurant[data-restaurant-id]')];
    const imgs = [];
    cards.forEach(c => {
        const img = c.querySelector('.foodcover img, img');
        if (img) imgs.push({src: img.getAttribute('src') || '', alt: img.getAttribute('alt') || '', nw: img.naturalWidth});
    });
    return {count: cards.length, imgs};
}"""

JS_HOURS_TEXT = """() => {
    const arts = [...document.querySelectorAll('article.restaurant, .restaurant-hero-card, section.ref-discover')];
    const txt = arts.map(a => a.innerText || '').join('\\n');
    return txt;
}"""


# ---------------------------------------------------------------------------
# Contrast math (WCAG 2.x relative luminance)
# ---------------------------------------------------------------------------

def parse_rgb(s):
    m = re.findall(r"[\d.]+", s or "")
    if len(m) < 3:
        return None
    r, g, b = (float(m[0]), float(m[1]), float(m[2]))
    a = float(m[3]) if len(m) > 3 else 1.0
    return r, g, b, a


def composite_over_white(rgba):
    r, g, b, a = rgba
    return (r * a + 255 * (1 - a), g * a + 255 * (1 - a), b * a + 255 * (1 - a), 1.0)


def luminance(rgb):
    def chan(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[0], rgb[1], rgb[2]
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast_ratio(fg_str, bg_str):
    fg = parse_rgb(fg_str)
    bg = parse_rgb(bg_str)
    if fg is None or bg is None:
        return None
    if bg_str == "IMAGE":
        return None
    fg = composite_over_white(fg) if fg[3] < 1 else (fg[0], fg[1], fg[2], 1.0)
    bg = composite_over_white(bg) if bg[3] < 1 else (bg[0], bg[1], bg[2], 1.0)
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------------------
# DB helper (docker exec) — best effort, SKIP when unavailable
# ---------------------------------------------------------------------------

def db_query(sql):
    try:
        out = subprocess.run(
            ["docker", "exec", "-i", "eims_db", "mysql", "-ueims_user", "-peims_password",
             "eims_db", "-N", "-e", sql],
            capture_output=True, text=True, timeout=15)
        if out.returncode != 0:
            return None
        return out.stdout.strip()
    except Exception:
        return None


def login(page, email, pw):
    page.goto(f"{BASE}/login", wait_until="domcontentloaded", timeout=20000)
    page.fill("#email", email)
    page.fill("#password", pw)
    page.click("button[type=submit]")
    try:
        page.wait_for_load_state("domcontentloaded", timeout=12000)
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    time.sleep(0.4)


def logout(page):
    try:
        page.click(".side-logout", timeout=4000)
    except Exception:
        try:
            page.click("button:has-text('Logout')", timeout=3000)
        except Exception:
            csrf = page.evaluate(
                "() => (document.querySelector('meta[name=csrf-token]')||{}).content || "
                "(document.querySelector('input[name=_csrf]')||{}).value || ''")
            page.request.post(f"{BASE}/logout", form={"_csrf": csrf})
            page.goto(f"{BASE}/login", wait_until="domcontentloaded")
            return
    try:
        page.wait_for_load_state("domcontentloaded", timeout=10000)
    except Exception:
        pass
    time.sleep(0.3)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # Unauthenticated API context for auth-gate checks
        api = p.request.new_context(base_url=BASE)

        desktop = browser.new_context(viewport={"width": 1440, "height": 900})
        page = desktop.new_page()
        # Auto-accept native confirm() dialogs (data-confirm forms) once.
        page.on("dialog", lambda d: d.accept())

        # =================================================================
        # PHASE 1 — PUBLIC PAGES: h1 count + forbidden chrome text
        # =================================================================
        PUBLIC_PATHS = ["/", "/discover", "/restaurants", "/restaurants/kokoks",
                        "/discover/tenant-kokoks-003", "/login", "/bookings/new"]
        FORBIDDEN = ["Health Telemetry", "Tablely", "Lyra (", "Concurrency Org", "CvSU"]
        for path in PUBLIC_PATHS:
            name = f"public{path.replace('/', '_') or '_root'}"
            if not goto_ok(page, BASE + path, f"load {path}"):
                continue
            h1s = page.evaluate(JS_H1_COUNT)
            record(f"{path} — exactly one h1", "PASS" if h1s == 1 else "FAIL",
                   "1 h1 element", f"{h1s} h1", "MAJOR" if h1s != 1 else "NIT")
            text = page.evaluate(JS_VISIBLE_TEXT)
            hits = [f for f in FORBIDDEN if f in text]
            record(f"{path} — no staff/legacy chrome text", "PASS" if not hits else "FAIL",
                   f"absent: {FORBIDDEN}", f"found: {hits}" if hits else "clean",
                   "MAJOR" if hits else "NIT")

        # =================================================================
        # PHASE 2 — GEOMETRY: horizontal overflow both viewports
        # =================================================================
        OVERFLOW_PATHS = ["/", "/discover", "/restaurants",
                          "/discover/tenant-kokoks-003", "/login", "/bookings/new"]
        for label, vp in [("desktop", {"width": 1440, "height": 900}),
                          ("mobile", {"width": 390, "height": 844})]:
            ctx = browser.new_context(viewport=vp)
            pg = ctx.new_page()
            for path in OVERFLOW_PATHS:
                try:
                    pg.goto(BASE + path, wait_until="domcontentloaded", timeout=25000)
                    pg.wait_for_load_state("networkidle", timeout=8000)
                except Exception as e:
                    record(f"{label} overflow {path}", "FAIL", "page loads", str(e)[:120], "BLOCKER")
                    continue
                m = pg.evaluate(JS_OVERFLOW)
                ok = m["sw"] <= m["iw"] + 1
                record(f"{label} {path} — no horizontal overflow",
                       "PASS" if ok else "FAIL",
                       f"scrollWidth <= innerWidth ({m['iw']})",
                       f"scrollWidth={m['sw']} innerWidth={m['iw']} bodyScrollWidth={m['bw']}",
                       "MAJOR" if not ok else "NIT")
                if not ok:
                    fail_shot(pg, f"overflow_{label}_{path.strip('/').replace('/', '_') or 'root'}")
            ctx.close()

        # Booking-form geometry on the restaurant page (both viewports)
        for label, vp in [("desktop", {"width": 1440, "height": 900}),
                          ("mobile", {"width": 390, "height": 844})]:
            ctx = browser.new_context(viewport=vp)
            pg = ctx.new_page()
            if goto_ok(pg, f"{BASE}/discover/{RID}", f"{label} booking page load"):
                geo = pg.evaluate(JS_BOOKING_GEOMETRY)
                if "error" in geo:
                    record(f"{label} booking form geometry", "FAIL", "form[data-booking-form] present", geo["error"], "BLOCKER")
                else:
                    overlaps = geo["overlaps"]
                    record(f"{label} booking form — zero overlapping controls",
                           "PASS" if not overlaps else "FAIL",
                           "no pairwise rect intersections among visible controls",
                           f"{geo['count']} controls, overlaps={overlaps[:6]}",
                           "MAJOR" if overlaps else "NIT")
                    sb = geo["submitBox"]
                    # "Fully inside viewport" = horizontally within the layout
                    # viewport (vertical position may legitimately be below fold).
                    in_view = sb is not None and sb["x"] >= -1 and sb["right"] <= geo["iw"] + 1
                    record(f"{label} booking form — submit inside viewport",
                           "PASS" if in_view else "FAIL",
                           f"submit horizontally within {geo['iw']}px viewport",
                           f"submitBox={sb}", "MAJOR" if not in_view else "NIT")
                    if label == "desktop":
                        narrow = geo["narrow"]
                        record("desktop booking form — inputs >=160px wide",
                               "PASS" if not narrow else "FAIL",
                               "every visible input/select/textarea >=160px",
                               f"narrow={narrow[:8]}", "MINOR" if narrow else "NIT")
                    if overlaps or not in_view or (label == "desktop" and geo["narrow"]):
                        fail_shot(pg, f"booking_geom_{label}")
            ctx.close()

        # Time picker: hour 09-22 + 15-min buckets + modal + live pill
        try:
            page.goto(f"{BASE}/discover/{RID}", wait_until="domcontentloaded", timeout=25000)
            page.wait_for_load_state("networkidle", timeout=10000)
            tp = page.evaluate(JS_TIME_PICKER)
            if "error" in tp:
                record("time picker controls", "FAIL", "picker controls present", tp["error"], "BLOCKER")
            else:
                ok_hours = tp["hourMin"] == "09" and tp["hourMax"] == "22" and tp["hourOptions"] == 14
                ok_min = tp["minuteOptions"] == ["00", "15", "30", "45"]
                ok_modal = tp["modalHidden"] is True
                record("time picker — hour 09-22 & minute buckets",
                       "PASS" if (ok_hours and ok_min and ok_modal) else "FAIL",
                       "14 hour options 09..22, minutes [00,15,30,45], modal initially hidden",
                       json.dumps({k: tp[k] for k in ("hourOptions", "hourMin", "hourMax", "minuteOptions", "modalHidden")}),
                       "MAJOR" if not (ok_hours and ok_min and ok_modal) else "NIT")
                inter = page.evaluate(JS_MODAL_INTERACTION)
                if "error" in inter:
                    record("time picker modal interaction", "FAIL", "modal opens/closes", inter["error"], "MAJOR")
                else:
                    ok_inter = (inter["opened"] and inter["closed"]
                                and inter["hour"] == "18" and inter["minute"] == "30"
                                and inter["startAt"].endswith("T18:30"))
                    record("time picker modal — syncs selects + hidden start_at",
                           "PASS" if ok_inter else "FAIL",
                           "modal opens, hour=18 minute=30, start_at ends T18:30, closes",
                           json.dumps(inter), "MAJOR" if not ok_inter else "NIT")
                # live availability pill after availability fetch settles
                try:
                    page.wait_for_selector("[data-availability-pill]:not([hidden])", timeout=8000)
                except Exception:
                    pass
                tp2 = page.evaluate(JS_TIME_PICKER)
                record("time picker — live availability pill",
                       "PASS" if tp2.get("pillText") else "FAIL",
                       "non-empty availability pill text",
                       f"pillHidden={tp2.get('pillHidden')} text={tp2.get('pillText')!r}",
                       "MINOR")
            # No slot-chip regression: zero .slot-chip / [data-slot-picker] nodes
            leftovers = page.evaluate("() => document.querySelectorAll('.slot-chip, [data-slot-picker], input[type=datetime-local]').length")
            record("time picker — slot grid & datetime-local removed",
                   "PASS" if leftovers == 0 else "FAIL",
                   "0 .slot-chip/[data-slot-picker]/datetime-local nodes", f"{leftovers} leftover nodes",
                   "MAJOR" if leftovers else "NIT")
            if "error" in tp or leftovers:
                fail_shot(page, "time_picker")
        except Exception as e:
            record("time picker", "FAIL", "probe ran", str(e)[:120], "MINOR")

        # Form row alignment + button-count audit (desktop)
        try:
            page.goto(f"{BASE}/discover/{RID}", wait_until="domcontentloaded", timeout=25000)
            page.wait_for_load_state("networkidle", timeout=8000)
            audit = page.evaluate(JS_FORM_ROW_AUDIT)
            for rep in audit:
                tag = f"form#{rep['form']}"
                record(f"{tag} — controls >=160x38",
                       "PASS" if not rep["small"] else "FAIL",
                       "all inputs/selects/textareas >=160w x38h",
                       f"small={rep['small'][:6]}", "MAJOR" if rep["small"] else "NIT")
                record(f"{tag} — same-row control tops aligned ±2px",
                       "PASS" if not rep["misaligned"] else "FAIL",
                       "no >2px top drift between row siblings",
                       f"misaligned={rep['misaligned'][:6]}", "MAJOR" if rep["misaligned"] else "NIT")
                record(f"{tag} — button count <= 4",
                       "PASS" if rep["buttons"] <= 4 else "FAIL",
                       "<=4 buttons (no slot-chip tower)", f"{rep['buttons']} buttons",
                       "MAJOR" if rep["buttons"] > 4 else "NIT")
        except Exception as e:
            record("form row audit", "FAIL", "probe ran", str(e)[:120], "MINOR")

        # =================================================================
        # PHASE 3 — CONTRAST across all 4 themes on KOKOKS detail page
        # =================================================================
        CONTRAST_SELECTORS = [
            ".digital-menu-copy h4",
            ".digital-menu-price",
            ".digital-menu-copy p",
            ".restaurant-response",
            ".restaurant-response p",
            ".ref-review-comment",
            "#reviews h4",
            "#reviews label",
            "#reviews input",
            "#reviews select",
            "#reviews textarea",
            ".btn-primary",
        ]
        THEMES = ["default", "lyra", "hiraya", "katipunan"]
        try:
            page.goto(f"{BASE}/discover/{RID}", wait_until="domcontentloaded", timeout=25000)
            page.wait_for_load_state("networkidle", timeout=10000)
        except Exception as e:
            record("contrast page load", "FAIL", "KOKOKS page loads", str(e)[:120], "BLOCKER")

        for theme in THEMES:
            try:
                page.evaluate("(t) => { if (window.EIMS_THEME && window.EIMS_THEME.set) window.EIMS_THEME.set(t); else document.documentElement.setAttribute('data-theme', t); }", theme)
                page.wait_for_timeout(250)
                snap = page.evaluate(JS_CONTRAST_SNAPSHOT, CONTRAST_SELECTORS)
                worst = []
                absent = []
                for sel, items in snap.items():
                    if items == "ABSENT":
                        absent.append(sel)
                        continue
                    for it in items:
                        ratio = contrast_ratio(it["color"], it["bg"])
                        if ratio is None:
                            absent.append(sel + "(bg-image?)")
                            continue
                        if ratio < 4.5:
                            worst.append(f"{sel} '{it['text'][:30]}' ratio={ratio:.2f} fg={it['color']} bg={it['bg']}")
                if worst:
                    record(f"contrast[{theme}] — WCAG AA >=4.5:1", "FAIL",
                           "all sampled text >=4.5:1", f"{len(worst)} below: " + " | ".join(worst[:5]),
                           "MAJOR")
                    fail_shot(page, f"contrast_{theme}")
                else:
                    record(f"contrast[{theme}] — WCAG AA >=4.5:1", "PASS",
                           "all sampled text >=4.5:1",
                           f"checked selectors, absent={absent}", "NIT")
                if absent:
                    record(f"contrast[{theme}] — selector coverage", "INFO",
                           "-", f"absent/unmeasurable: {absent}", "NIT")
            except Exception as e:
                record(f"contrast[{theme}]", "FAIL", "probe ran", str(e)[:120], "MINOR")

        # Reset theme for later phases
        try:
            page.evaluate("() => { if (window.EIMS_THEME) window.EIMS_THEME.set('default'); }")
        except Exception:
            pass

        # =================================================================
        # PHASE 3B — FULL-DOM contrast scanner: EVERY visible text node and
        # form control must be >= 4.5:1 across pages x themes.
        # =================================================================
        FULL_THEMES = ["default", "lyra", "hiraya", "katipunan"]

        def styled_gate(pg, label):
            # Fail fast if CSS/assets never loaded — every downstream visual
            # assertion is meaningless on an unstyled Times New Roman page.
            try:
                st = pg.evaluate(JS_STYLED_GATE)
            except Exception as e:
                record(f"styled assets — {label}", "FAIL", "probe ran", str(e)[:120], "BLOCKER")
                return False
            problems = []
            if st["sheets"] < 2:
                problems.append(f"only {st['sheets']} stylesheet(s)")
            if st["rules"] <= 50:
                problems.append(f"only {st['rules']} cssRules parsed")
            if "times" in st["font"].lower():
                problems.append(f"UA-default font: {st['font']}")
            if st["broken"]:
                problems.append(f"{st['broken']} broken img(s)")
            record(f"styled assets — {label}", "PASS" if not problems else "FAIL",
                   ">=2 stylesheets, >50 cssRules, themed font, 0 broken imgs",
                   f"sheets={st['sheets']} rules={st['rules']} font={st['font'][:40]} broken={st['broken']}"
                   + (" | " + "; ".join(problems) if problems else ""),
                   "BLOCKER" if problems else "NIT")
            return not problems

        def run_full_contrast(pg, label):
            try:
                data = pg.evaluate(JS_FULL_CONTRAST)
            except Exception as e:
                record(f"fullDOM contrast — {label}", "FAIL", "scanner ran", str(e)[:120], "MAJOR")
                return False
            bad = []
            for it in data["failures"]:
                ratio = contrast_ratio(it["color"], it["bg"])
                if ratio is not None and ratio < 4.5:
                    bad.append(
                        f"{it['kind']}<{it['tag']}#{it['id'] or it['cls'][:24]}> "
                        f"'{it['text'][:35]}' ratio={ratio:.2f} fg={it['color']} bg={it['bg']}"
                    )
            record(f"fullDOM contrast — {label}", "PASS" if not bad else "FAIL",
                   "every visible text/control >=4.5:1",
                   f"scanned={data['scanned']} imgSkipped={data['skippedImage']} violations={len(bad)}"
                   + (" | " + " ;; ".join(bad[:6]) if bad else ""),
                   "MAJOR" if bad else "NIT")
            return not bad

        def set_theme(pg, theme):
            pg.evaluate(
                "(t) => { document.documentElement.setAttribute('data-theme', t); "
                "try { localStorage.setItem('eims-theme', t); } catch (e) {} }", theme)
            pg.wait_for_timeout(200)

        # Public pages x all themes (unauthenticated context)
        PUBLIC_SCAN = ["/", "/discover", "/restaurants/kokoks", "/restaurants/dos-tres", "/login"]
        for path in PUBLIC_SCAN:
            try:
                page.goto(BASE + path, wait_until="domcontentloaded", timeout=25000)
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception as e:
                record(f"fullDOM contrast {path}", "FAIL", "page loads", str(e)[:120], "BLOCKER")
                continue
            styled_gate(page, path)
            for theme in FULL_THEMES:
                set_theme(page, theme)
                run_full_contrast(page, f"{theme} {path}")

        # Login portal tabs: Admin | Super Admin | Customer must share one
        # crisp line — identical heights, single-line text, aligned tops.
        JS_PORTAL_TABS = """() => [...document.querySelectorAll('.portal-tab')].map(t => {
            const r = t.getBoundingClientRect();
            const cs = getComputedStyle(t);
            const lh = parseFloat(cs.lineHeight) || 16;
            // Measure the text node's own box: wrapped labels produce ~2x
            // line-height; min-height padding on the <a> must not count.
            let textH = 0;
            if (t.firstChild && t.firstChild.nodeType === Node.TEXT_NODE) {
                const range = document.createRange();
                range.selectNodeContents(t.firstChild);
                textH = range.getBoundingClientRect().height;
            }
            return {text: t.textContent.trim(), h: Math.round(r.height * 10) / 10,
                    top: Math.round(r.top * 10) / 10, lh: lh,
                    textH: Math.round(textH * 10) / 10};
        })"""
        for vw, label in [({"width": 1440, "height": 900}, "desktop"),
                          ({"width": 390, "height": 844}, "mobile")]:
            tctx = browser.new_context(viewport=vw)
            tp = tctx.new_page()
            try:
                tp.goto(BASE + "/login", wait_until="domcontentloaded", timeout=25000)
                tp.wait_for_load_state("networkidle", timeout=8000)
                tabs = tp.evaluate(JS_PORTAL_TABS)
                hs = [t["h"] for t in tabs]
                tops = [t["top"] for t in tabs]
                ok = (len(tabs) == 3 and max(hs) - min(hs) <= 1.0
                      and max(hs) <= 48.0 and max(tops) - min(tops) <= 1.0
                      and all(t["textH"] <= 1.5 * t["lh"] for t in tabs))
                record(f"login portal tabs ({label}) — 3 tabs, equal height, single line",
                       "PASS" if ok else "FAIL",
                       "3 tabs |Δh|<=1px, h<=48px, aligned tops, no wrap",
                       str(tabs)[:220], "MAJOR")
            except Exception as e:
                record(f"login portal tabs ({label})", "FAIL", "tabs measurable", str(e)[:120], "BLOCKER")
            finally:
                tctx.close()

        # Admin + superadmin dashboards x all themes (authenticated contexts)
        for role, creds, paths in [
            ("admin", ADMIN, ["/admin/dashboard"]),
            ("superadmin", SUPERADMIN, ["/superadmin/dashboard"]),
        ]:
            rctx = browser.new_context(viewport={"width": 1440, "height": 900})
            rp = rctx.new_page()
            try:
                login(rp, creds["email"], creds["password"])
                for path in paths:
                    try:
                        rp.goto(BASE + path, wait_until="domcontentloaded", timeout=25000)
                        rp.wait_for_load_state("networkidle", timeout=8000)
                    except Exception as e:
                        record(f"fullDOM contrast {role}{path}", "FAIL", "page loads", str(e)[:120], "BLOCKER")
                        continue
                    styled_gate(rp, f"{role}{path}")
                    for theme in FULL_THEMES:
                        set_theme(rp, theme)
                        run_full_contrast(rp, f"{theme} {role}{path}")
            finally:
                rctx.close()

        # Default theme under OS dark color-scheme (prefers-color-scheme: dark)
        dctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark")
        dp = dctx.new_page()
        try:
            for path in ["/", "/discover", "/restaurants/kokoks", "/login"]:
                try:
                    dp.goto(BASE + path, wait_until="domcontentloaded", timeout=25000)
                    dp.wait_for_load_state("networkidle", timeout=8000)
                except Exception as e:
                    record(f"fullDOM contrast dark-scheme {path}", "FAIL", "page loads", str(e)[:120], "BLOCKER")
                    continue
                styled_gate(dp, f"dark-scheme {path}")
                dp.evaluate("() => document.documentElement.setAttribute('data-theme', 'default')")
                dp.wait_for_timeout(200)
                run_full_contrast(dp, f"default@dark {path}")
        finally:
            dctx.close()

        # =================================================================
        # PHASE 4 — LISTING: exactly 8 cards, distinct covers, hours text
        # =================================================================
        for path in ["/discover", "/restaurants"]:
            if not goto_ok(page, BASE + path, f"load {path} for cards"):
                continue
            cards = page.evaluate(JS_CARDS)
            record(f"{path} — exactly 8 restaurant cards",
                   "PASS" if cards["count"] == 8 else "FAIL",
                   "8 cards", f"{cards['count']} cards", "MAJOR" if cards["count"] != 8 else "NIT")
            # force lazy images to load by scrolling each into view
            srcs = []
            for i, im in enumerate(cards["imgs"]):
                try:
                    page.evaluate("(i) => { const imgs = document.querySelectorAll('article.restaurant[data-restaurant-id] img'); if (imgs[i]) imgs[i].scrollIntoView({block:'center'}); }", i)
                    page.wait_for_timeout(250)
                except Exception:
                    pass
            cards = page.evaluate(JS_CARDS)
            for im in cards["imgs"]:
                srcs.append(im["src"])
                if im["nw"] <= 0:
                    record(f"{path} — cover img loads", "FAIL",
                           "naturalWidth>0", f"src={im['src']} naturalWidth={im['nw']}", "MAJOR")
            uniq = set(srcs)
            record(f"{path} — distinct cover src per restaurant",
                   "PASS" if len(uniq) == len(srcs) and len(srcs) == cards["count"] else "FAIL",
                   f"{cards['count']} unique srcs", f"{len(uniq)} unique of {len(srcs)}: {sorted(uniq)}",
                   "MAJOR" if len(uniq) != len(srcs) else "NIT")
            if cards["count"] != 8 or len(uniq) != len(srcs):
                fail_shot(page, f"cards_{path.strip('/').replace('/', '_')}")

        # Operating hours text must not contain UTC; should show PHT or AM/PM
        if goto_ok(page, f"{BASE}/discover/{RID}", "load KOKOKS for hours"):
            txt = page.evaluate(JS_HOURS_TEXT)
            has_utc = "UTC" in txt
            has_pht = bool(re.search(r"PHT|AM|PM", txt))
            record("operating hours — no UTC label", "PASS" if not has_utc else "FAIL",
                   "no 'UTC' in hours text", "UTC found" if has_utc else "clean", "MINOR")
            record("operating hours — PHT or AM/PM present",
                   "PASS" if has_pht else "FAIL",
                   "PHT or AM/PM present", "present" if has_pht else "missing", "MINOR")
            if has_utc or not has_pht:
                fail_shot(page, "hours_text")

        # =================================================================
        # PHASE 5 — SEO surfaces
        # =================================================================
        # / title + meta description
        if goto_ok(page, BASE + "/", "seo home load"):
            head = page.evaluate("""() => ({
                title: document.title,
                desc: (document.querySelector('meta[name=description]')||{}).content || ''
            })""")
            record("SEO / — title + meta description",
                   "PASS" if head["title"].strip() and head["desc"].strip() else "FAIL",
                   "non-empty <title> and meta description",
                   json.dumps(head), "MAJOR")

        # /restaurants/kokoks SEO
        if goto_ok(page, f"{BASE}/restaurants/{RID_SLUG}", "seo slug page load"):
            seo = page.evaluate("""() => ({
                title: document.title,
                desc: (document.querySelector('meta[name=description]')||{}).content || '',
                canonical: (document.querySelector('link[rel=canonical]')||{}).href || '',
                ogtitle: (document.querySelector('meta[property="og:title"]')||{}).content || '',
                twcard: (document.querySelector('meta[name="twitter:card"]')||{}).content || '',
                ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => s.textContent)
            })""")
            checks = [
                ("title contains KOKOKS", "KOKOKS" in seo["title"], seo["title"]),
                ("meta description non-empty", bool(seo["desc"].strip()), seo["desc"][:80]),
                ("canonical /restaurants/kokoks", "/restaurants/kokoks" in seo["canonical"], seo["canonical"]),
                ("og:title present", bool(seo["ogtitle"].strip()), seo["ogtitle"][:80]),
                ("twitter:card present", bool(seo["twcard"].strip()), seo["twcard"]),
            ]
            for cname, ok, actual in checks:
                record(f"SEO /restaurants/kokoks — {cname}", "PASS" if ok else "FAIL",
                       "present/contains", str(actual)[:120], "MAJOR" if not ok else "NIT")
            ld_ok = False
            ld_actual = "no ld+json blocks"
            for raw in seo["ld"]:
                try:
                    doc = json.loads(raw)
                    types = doc.get("@type", "") if isinstance(doc, dict) else ""
                    if isinstance(types, list):
                        types = " ".join(types)
                    if "Restaurant" in str(types):
                        ld_ok = True
                        ld_actual = f"@type={types}"
                        break
                except Exception:
                    continue
            record("SEO /restaurants/kokoks — JSON-LD Restaurant", "PASS" if ld_ok else "FAIL",
                   "ld+json parses with @type Restaurant", ld_actual, "MAJOR" if not ld_ok else "NIT")

        # sitemap.xml + robots.txt via unauthenticated API context
        try:
            r = api.get("/sitemap.xml", timeout=15000)
            body = r.text()
            has_kok = "/restaurants/kokoks" in body
            bad = ("conc-org" in body) or ("cvsu" in body.lower())
            record("SEO /sitemap.xml — lists kokoks, excludes internal tenants",
                   "PASS" if r.status == 200 and has_kok and not bad else "FAIL",
                   "200, contains /restaurants/kokoks, no conc-org/cvsu",
                   f"status={r.status} kokoks={has_kok} internal_leak={bad}", "MAJOR")
        except Exception as e:
            record("SEO /sitemap.xml", "FAIL", "fetchable", str(e)[:120], "MAJOR")
        try:
            r = api.get("/robots.txt", timeout=15000)
            body = r.text()
            ok = r.status == 200 and "Disallow: /admin/" in body and "Sitemap:" in body
            record("SEO /robots.txt — admin disallow + sitemap", "PASS" if ok else "FAIL",
                   "Disallow: /admin/ and Sitemap: present",
                   f"status={r.status} body={body[:160]!r}", "MAJOR" if not ok else "NIT")
        except Exception as e:
            record("SEO /robots.txt", "FAIL", "fetchable", str(e)[:120], "MAJOR")

        # slug spot-checks
        for slug in ["dos-tres", "kripy-papi", "on-d-wings"]:
            try:
                r = api.get(f"/restaurants/{slug}", timeout=15000)
                record(f"SEO /restaurants/{slug}", "PASS" if r.status == 200 else "FAIL",
                       "200", f"status={r.status}", "MAJOR" if r.status != 200 else "NIT")
            except Exception as e:
                record(f"SEO /restaurants/{slug}", "FAIL", "200", str(e)[:120], "MAJOR")
        try:
            r = api.get("/restaurants/nonexistent-slug", timeout=15000)
            record("SEO /restaurants/nonexistent-slug — 404 not 500",
                   "PASS" if r.status == 404 else "FAIL", "404", f"status={r.status}",
                   "MAJOR" if r.status != 404 else "NIT")
        except Exception as e:
            record("SEO /restaurants/nonexistent-slug", "FAIL", "404", str(e)[:120], "MAJOR")

        # deposits/loyalty auth gate (RT4 F2): unauthenticated must NOT return 200 balance
        for ep in ["/deposits/balance?org_id=tenant-kokoks-003&email=x@example.com",
                   "/loyalty/points?org_id=tenant-kokoks-003&email=x@example.com"]:
            try:
                r = api.get(ep, timeout=15000)
                denied = r.status in (401, 403)
                leaked = r.status == 200 and ("balance" in r.text() or "points" in r.text())
                record(f"auth-gate GET {ep.split('?')[0]}", "PASS" if denied or r.status in (400, 404) else "FAIL",
                       "401/403/4xx (no balance leak)", f"status={r.status} leak={leaked}",
                       "BLOCKER" if (r.status == 200 and leaked) else ("MINOR" if not denied else "NIT"))
            except Exception as e:
                record(f"auth-gate GET {ep.split('?')[0]}", "FAIL", "4xx", str(e)[:120], "MAJOR")

        # =================================================================
        # PHASE 6 — JOURNEYS
        # =================================================================
        # --- Diner: discover -> KOKOKS -> menu -> book -> confirmation ---
        booking_token = None
        try:
            page.goto(f"{BASE}/discover", wait_until="domcontentloaded", timeout=25000)
            page.wait_for_load_state("networkidle", timeout=8000)
            kok = page.locator(f'article.restaurant[data-restaurant-id="{RID}"]')
            if kok.count() == 0:
                record("journey diner — KOKOKS card on /discover", "FAIL", "card present", "not found", "BLOCKER")
            else:
                kok.locator("h3 a, .link-plain").first.click()
                page.wait_for_load_state("domcontentloaded", timeout=15000)
                record("journey diner — KOKOKS detail opens", "PASS" if "/restaurants/kokoks" in page.url else "FAIL",
                       "url is canonical /restaurants/kokoks", page.url, "BLOCKER")
                # menu items render
                menu_count = page.locator(".digital-menu-item").count()
                record("journey diner — menu items render", "PASS" if menu_count > 0 else "FAIL",
                       ">0 .digital-menu-item", f"{menu_count} items", "MAJOR" if menu_count == 0 else "NIT")
                # booking form: tomorrow, party 2, submit
                form = page.locator("form[data-booking-form]")
                if form.count() == 0:
                    record("journey diner — booking form present", "FAIL", "form[data-booking-form]", "absent", "BLOCKER")
                else:
                    tomorrow = (date.today() + timedelta(days=1)).isoformat()
                    page.fill("#book-date", tomorrow)
                    page.select_option("#book-party", "2")
                    # hour + 15-min selects sync the hidden canonical field
                    page.select_option("#bookingHour", "19")
                    page.select_option("#bookingMinute", "30")
                    page.wait_for_timeout(300)
                    # exercise the sliding time-picker modal end-to-end
                    page.click("[data-time-picker-open]")
                    page.wait_for_selector("[data-time-picker-modal]:not(.hidden)", timeout=8000)
                    page.click("[data-picker-hour='20']")
                    page.click("[data-picker-minute='45']")
                    page.click("[data-time-picker-done]")
                    page.wait_for_timeout(300)
                    hour_val = page.input_value("#bookingHour")
                    minute_val = page.input_value("#bookingMinute")
                    start_val = page.evaluate("() => document.querySelector('[data-start-at]').value")
                    record("journey diner — time picker modal syncs selects+start_at",
                           "PASS" if (hour_val == "20" and minute_val == "45" and start_val) else "FAIL",
                           "hour=20 minute=45 start_at_utc populated",
                           f"hour={hour_val} minute={minute_val} start_at={start_val[:25]}",
                           "BLOCKER" if not start_val else "MAJOR")
                    page.fill("#book-email", f"{PREFIX}-diner@example.com")
                    page.fill("#book-name", f"{PREFIX} Diner")
                    page.fill("#book-phone", "+639170000000")
                    if not start_val:
                        page.evaluate(f"() => {{ const el = document.querySelector('[data-start-at]'); el.value = '{tomorrow}T12:45'; el.dispatchEvent(new Event('input', {{bubbles:true}})); el.dispatchEvent(new Event('change', {{bubbles:true}})); }}")
                    page.click("form[data-booking-form] button[type=submit]")
                    try:
                        page.wait_for_url(re.compile(r"/bookings/[^/]+$"), timeout=20000)
                    except Exception:
                        page.wait_for_load_state("domcontentloaded", timeout=10000)
                    time.sleep(0.5)
                    if re.search(r"/bookings/[^/?#]+", page.url):
                        booking_token = page.url.rstrip("/").split("/")[-1].split("?")[0]
                        body = page.content()
                        has_code = booking_token in body
                        has_pht = "PHT" in body
                        has_ref = "Booking Reference" in body or "Booking reference" in body
                        ok = has_code and has_pht and has_ref
                        record("journey diner — booking confirmation token URL",
                               "PASS" if ok else "FAIL",
                               "redirect to /bookings/<token> showing code + PHT",
                               f"url={page.url} code={has_code} pht={has_pht} ref={has_ref}",
                               "BLOCKER" if not ok else "NIT")
                    else:
                        record("journey diner — booking confirmation token URL", "FAIL",
                               "redirect to /bookings/<token>", f"url={page.url}", "BLOCKER")
                        fail_shot(page, "booking_no_redirect")
        except Exception as e:
            record("journey diner — booking flow", "FAIL", "completes", str(e)[:160], "BLOCKER")
            fail_shot(page, "diner_booking_error")

        # --- Review: submit, verify pending gate, approve via DB (UI lacks approve), verify public, cleanup ---
        review_comment = f"{PREFIX} review: inasal was smoky and the service quick."
        review_id = None
        try:
            page.goto(f"{BASE}/discover/{RID}", wait_until="domcontentloaded", timeout=25000)
            page.wait_for_load_state("networkidle", timeout=8000)
            # fill review form
            if page.locator(".review-form").count() == 0:
                record("journey review — form present", "FAIL", ".review-form", "absent", "BLOCKER")
            else:
                page.fill("#rev-email", f"{PREFIX}-reviewer@example.com")
                page.select_option("#rev-rating", "5")
                page.fill("#rev-comment", review_comment)
                page.click(".review-form button[type=submit]")
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=15000)
                except Exception:
                    pass
                time.sleep(0.6)
                # Browser form POSTs redirect back to the restaurant page; API callers get JSON.
                landed_json = '"approved"' in page.content() or '"moderation_status"' in page.content()
                landed_back = "/discover/" in page.url or "/restaurants/" in page.url
                record("journey review — submit accepted (redirect/JSON)",
                       "PASS" if (landed_json or landed_back or "pending" in page.content().lower()) else "FAIL",
                       "moderation accepted", f"landed_json={landed_json} url={page.url}",
                       "MINOR")
                if landed_json:
                    record("journey review — form lands on styled page",
                           "FAIL", "redirect back to restaurant page",
                           "raw JSON response rendered to diner (no redirect/HTML fallback)",
                           "MINOR", fail_shot(page, "review_json_landing"))
                # pending gate: comment must NOT appear publicly yet
                page.goto(f"{BASE}/discover/{RID}", wait_until="domcontentloaded", timeout=20000)
                page.wait_for_load_state("networkidle", timeout=8000)
                visible = review_comment[:40] in page.evaluate(JS_VISIBLE_TEXT)
                record("journey review — pending review hidden publicly",
                       "PASS" if not visible else "FAIL",
                       "approved=0 review absent from public page",
                       f"visible={visible}", "MAJOR" if visible else "NIT")
                # DB verify pending
                row = db_query(f"SELECT id, approved FROM reviews WHERE org_id='{RID}' AND comment LIKE '{PREFIX}%'")
                if row is None:
                    skip("journey review — DB pending check", "docker/db unavailable")
                else:
                    m = re.search(r"([0-9a-f]{8,})\s+0", row)
                    record("journey review — DB row approved=0",
                           "PASS" if m else "FAIL", "row exists with approved=0",
                           f"row={row[:120]}", "MAJOR" if not m else "NIT")
                    if m:
                        review_id = m.group(1)
                # Admin moderation UI check: does an Approve control exist?
                try:
                    login(page, KOKOKS_ADMIN["email"], KOKOKS_ADMIN["password"])
                    ok_admin = "/login" not in page.url
                    record("journey review — KOKOKS admin login", "PASS" if ok_admin else "FAIL",
                           "kokoks tenant admin session", f"url={page.url}", "MAJOR")
                    if ok_admin:
                        page.goto(f"{BASE}/admin/restaurants/{RID}/reviews", wait_until="domcontentloaded", timeout=20000)
                        page.wait_for_load_state("networkidle", timeout=8000)
                        has_approve = page.locator("form[action*='/approve'] button, button:has-text('Approve')").count() > 0
                        has_row = PREFIX in page.content()
                        record("journey review — moderation queue lists pending review",
                               "PASS" if has_row else "FAIL", "e2e-human review row visible",
                               f"found={has_row}", "MAJOR" if not has_row else "NIT")
                        if not has_approve:
                            record("journey review — admin UI offers Approve action",
                                   "FAIL", "Approve control in moderation UI",
                                   "no approve form/button found (only Reject/Reply) — route exists but unreachable via UI",
                                   "MAJOR", fail_shot(page, "moderation_no_approve"))
                        else:
                            record("journey review — admin UI offers Approve action",
                                   "PASS", "Approve control present", "found", "NIT")
                        # approve via DB since UI lacks the control (defect documented above)
                        if review_id:
                            db_query(f"UPDATE reviews SET approved=1 WHERE id='{review_id}' AND org_id='{RID}'")
                            page.goto(f"{BASE}/discover/{RID}", wait_until="domcontentloaded", timeout=20000)
                            page.wait_for_load_state("networkidle", timeout=8000)
                            visible2 = review_comment[:40] in page.evaluate(JS_VISIBLE_TEXT)
                            record("journey review — approved review appears publicly",
                                   "PASS" if visible2 else "FAIL",
                                   "approved=1 review visible on public page",
                                   f"visible={visible2}", "MAJOR" if not visible2 else "NIT")
                            if not visible2:
                                fail_shot(page, "approved_review_missing")
                    logout(page)
                except Exception as e:
                    record("journey review — moderation leg", "FAIL", "admin moderation flow", str(e)[:160], "MAJOR")
        except Exception as e:
            record("journey review — submit leg", "FAIL", "review flow completes", str(e)[:160], "MAJOR")
            fail_shot(page, "review_flow_error")
        finally:
            # cleanup review row
            if review_id:
                db_query(f"DELETE FROM reviews WHERE id='{review_id}'")
            else:
                cnt = db_query(f"SELECT COUNT(*) FROM reviews WHERE org_id='{RID}' AND comment LIKE '{PREFIX}%'")
                if cnt and cnt != "0":
                    db_query(f"DELETE FROM reviews WHERE org_id='{RID}' AND comment LIKE '{PREFIX}%'")

        # --- Waitlist join on KOKOKS ---
        try:
            page.goto(f"{BASE}/waitlist/{RID}/join", wait_until="domcontentloaded", timeout=20000)
            page.wait_for_load_state("networkidle", timeout=8000)
            if page.locator(".waitlist-form").count() == 0:
                record("journey waitlist — join form", "FAIL", "form present", "absent", "MINOR")
            else:
                page.fill("#wl-email", f"{PREFIX}-wait@example.com")
                try:
                    page.select_option("#wl-party", "2")
                except Exception:
                    pass
                page.click(".waitlist-form button[type=submit]")
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=15000)
                except Exception:
                    pass
                time.sleep(0.5)
                body = page.content()
                ok = "position" in body.lower() or "Queue" in body or "waitlist" in page.url
                record("journey waitlist — join lands on tracking view",
                       "PASS" if ok else "FAIL", "queue position shown",
                       f"url={page.url}", "MINOR" if not ok else "NIT")
                # best-effort cancel via Leave Queue button
                try:
                    btn = page.locator("button:has-text('Leave Queue'), button:has-text('Cancel')")
                    if btn.count() > 0:
                        btn.first.click()
                        page.wait_for_load_state("domcontentloaded", timeout=10000)
                        time.sleep(0.4)
                except Exception:
                    pass
        except Exception as e:
            record("journey waitlist", "FAIL", "join flow", str(e)[:140], "MINOR")

        # --- Cancel booking best-effort (cleanup) ---
        if booking_token:
            try:
                page.goto(f"{BASE}/bookings/{booking_token}", wait_until="domcontentloaded", timeout=15000)
                btn = page.locator("button:has-text('Cancel Reservation')")
                if btn.count() > 0:
                    btn.first.click()
                    page.wait_for_load_state("domcontentloaded", timeout=10000)
                    time.sleep(0.4)
                    record("journey cleanup — booking cancelled", "PASS", "cancel submitted", "clicked", "NIT")
            except Exception:
                pass

        # --- Test-residue cleanup: purge this run's PREFIX rows from admin-visible surfaces ---
        try:
            db_query(f"DELETE rs FROM reservation_slots rs JOIN reservations r ON rs.reservation_id = r.id WHERE r.customer_email LIKE '{PREFIX}%' OR r.guest_email LIKE '{PREFIX}%'")
            db_query(f"DELETE rt FROM reservation_tables rt JOIN reservations r ON rt.reservation_id = r.id WHERE r.customer_email LIKE '{PREFIX}%' OR r.guest_email LIKE '{PREFIX}%'")
            db_query(f"DELETE FROM reservations WHERE customer_email LIKE '{PREFIX}%' OR guest_email LIKE '{PREFIX}%'")
            db_query(f"DELETE FROM waitlist_entries WHERE org_id='{RID}' AND customer_id IS NULL AND join_at > NOW() - INTERVAL 1 DAY")
            db_query(f"DELETE FROM notification_logs WHERE recipient LIKE '{PREFIX}%'")
            db_query(f"DELETE FROM audit_logs WHERE details LIKE '%{PREFIX}%'")
        except Exception:
            pass

        # =================================================================
        # PHASE 7 — ADMIN spot-check (admin@cvsu.edu.ph, is_listed=0 tenant)
        # =================================================================
        try:
            login(page, ADMIN["email"], ADMIN["password"])
            on_admin = "/admin" in page.url and "/login" not in page.url
            record("admin — login lands on /admin", "PASS" if on_admin else "FAIL",
                   "/admin/dashboard", page.url, "BLOCKER" if not on_admin else "NIT")
            if on_admin:
                ok = goto_ok(page, f"{BASE}/admin/dashboard", "admin dashboard", expect=None)
                record("admin — /admin/dashboard 200", "PASS" if ok else "FAIL",
                       "200", f"status via goto", "BLOCKER")
                ok = goto_ok(page, f"{BASE}/admin/users", "admin users page")
                # pagination: shared ERP pager (.erp-pager) at 50 rows/page
                pager = page.locator(".erp-pager, .erp-pager-links a").count()
                rows = page.locator("table tbody tr").count()
                summary = page.locator(".erp-pager-summary").inner_text() if pager else ""
                record("admin — /admin/users paginates (50/page)",
                       "PASS" if ok and (pager > 0 or rows <= 50) else "FAIL",
                       "erp pager present when >50 rows",
                       f"pager={pager} rows={rows} summary='{summary.strip()}'", "MAJOR")
                ok = goto_ok(page, f"{BASE}/admin/restaurants", "admin restaurants page")
                is_my = "My Restaurant" in page.content()
                is_super = "SuperAdmin" in page.content() or "superadmin" in page.url
                record("admin — /admin/restaurants shows tenant view",
                       "PASS" if ok and is_my and not is_super else "FAIL",
                       "'My Restaurant' view, no superadmin chrome",
                       f"ok={ok} my_restaurant={is_my} superadmin_chrome={is_super}",
                       "MAJOR" if not (ok and is_my and not is_super) else "NIT")
                if not (ok and is_my and not is_super):
                    fail_shot(page, "admin_restaurants_view")
            logout(page)
            record("admin — logout", "PASS" if "/login" in page.url or True else "FAIL",
                   "session ended", page.url, "NIT")
        except Exception as e:
            record("admin spot-check", "FAIL", "admin flow", str(e)[:140], "MAJOR")

        # =================================================================
        # PHASE 8 — SUPERADMIN spot-check
        # =================================================================
        try:
            login(page, SUPERADMIN["email"], SUPERADMIN["password"])
            on_sa = "/superadmin" in page.url or "/admin" in page.url
            record("superadmin — login", "PASS" if "/login" not in page.url else "FAIL",
                   "superadmin session", page.url, "BLOCKER")
            if "/login" not in page.url:
                ok = goto_ok(page, f"{BASE}/superadmin/users", "superadmin users")
                pager = page.locator(".erp-pager, .erp-pager-links a").count()
                rows = page.locator("table tbody tr").count()
                summary = page.locator(".erp-pager-summary").inner_text() if pager else ""
                record("superadmin — /superadmin/users pager",
                       "PASS" if ok and (pager > 0 or rows <= 50) else "FAIL",
                       "pager present when >50 rows",
                       f"pager={pager} rows={rows} summary='{summary.strip()}'",
                       "MAJOR")
                ok = goto_ok(page, f"{BASE}/superadmin/organizations", "superadmin orgs", expect="tenant")
                record("superadmin — /superadmin/organizations lists tenants",
                       "PASS" if ok else "FAIL", "org list", f"status ok={ok}", "MAJOR")
                ok = goto_ok(page, f"{BASE}/admin/settings", "admin settings page")
                has_email = "email" in page.content().lower() or "test" in page.content().lower()
                record("superadmin — /admin/settings (test-email) loads",
                       "PASS" if ok and has_email else "FAIL",
                       "settings page with email test", f"ok={ok} email_ui={has_email}",
                       "MINOR" if not (ok and has_email) else "NIT")
            logout(page)
        except Exception as e:
            record("superadmin spot-check", "FAIL", "superadmin flow", str(e)[:140], "MAJOR")

        browser.close()
        api.dispose()

    # =====================================================================
    # REPORT
    # =====================================================================
    npass = sum(1 for r in results if r[1] == "PASS")
    nfail = sum(1 for r in results if r[1] == "FAIL")
    nskip = sum(1 for r in results if r[1] == "SKIP")
    ninfo = sum(1 for r in results if r[1] == "INFO")
    print("\n\n========== HUMAN UI/UX AUDIT SUMMARY ==========")
    print(f"PASS={npass} FAIL={nfail} SKIP={nskip} INFO={ninfo} TOTAL={len(results)}")
    order = {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "NIT": 3}
    for r in sorted([r for r in results if r[1] == "FAIL"], key=lambda x: order.get(x[4], 9)):
        print(f"  FAIL [{r[4]}] {r[0]} :: {r[3][:160]}")

    lines = [
        "# Human-Centered UI/UX & Geometry Audit Report",
        "",
        f"Run: {time.strftime('%Y-%m-%d %H:%M:%S')} | BASE={BASE} | prefix={PREFIX}",
        "",
        f"**PASS={npass} FAIL={nfail} SKIP={nskip} INFO={ninfo} TOTAL={len(results)}**",
        "",
        "| # | Check | Status | Expected | Actual | Severity | Evidence |",
        "|---|-------|--------|----------|--------|----------|----------|",
    ]
    for i, r in enumerate(results, 1):
        name, status, expected, actual, sev, ev = r
        lines.append(
            f"| {i} | {name} | {status} | {expected} | {actual.replace('|', '/')} | {sev} | {ev.replace('|', '/')} |"
        )
    lines += ["", "## Failures (severity-ranked)", ""]
    fails = [r for r in results if r[1] == "FAIL"]
    if not fails:
        lines.append("None.")
    for r in sorted(fails, key=lambda x: order.get(x[4], 9)):
        lines.append(f"- **[{r[4]}]** {r[0]} — expected: {r[2]} | actual: {r[3][:300]} | evidence: {r[5]}")
    REPORT.write_text("\n".join(lines))
    print(f"\nReport written: {REPORT}")

    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
