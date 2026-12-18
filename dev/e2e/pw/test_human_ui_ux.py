#!/usr/bin/env python3
"""Human-centered UI/UX audit: accessibility structure, labels, contrast, tap targets."""

import sys
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
PASSWORD = "DemoPass!2026"
RESULTS = []


def rec(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + str(detail) if detail else ""))


def login(page, email):
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill('input[name="email"]', email)
    page.fill('input[name="password"]', PASSWORD)
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")


JS_STRUCTURE = """() => {
    const q = (s) => document.querySelector(s);
    const skip = q('a.skip-link');
    const skipTarget = skip ? document.querySelector(skip.getAttribute('href') || '') : null;
    const deadLinks = Array.from(document.querySelectorAll('a[href]'))
        .filter(a => { const h = a.getAttribute('href').trim(); return h === '' || h === '#' || h.toLowerCase().startsWith('javascript:'); })
        .map(a => a.outerHTML.slice(0, 80));
    const imgsNoAlt = Array.from(document.images).filter(i => !i.hasAttribute('alt')).map(i => i.src);
    return {
        lang: document.documentElement.lang || '',
        title: (document.title || '').trim(),
        h1: document.querySelectorAll('h1').length,
        main: !!q('main'),
        skip: !!skip,
        skipTarget: !!skipTarget,
        deadLinks: deadLinks.slice(0, 5),
        imgsNoAlt: imgsNoAlt.slice(0, 5),
    };
}"""

JS_LABELS = """() => {
    function visible(el) {
        const r = el.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) return false;
        const cs = getComputedStyle(el);
        return cs.display !== 'none' && cs.visibility !== 'hidden';
    }
    const missing = [];
    for (const el of document.querySelectorAll('input, select, textarea')) {
        const type = (el.getAttribute('type') || '').toLowerCase();
        if (['hidden', 'submit', 'button', 'reset', 'image'].includes(type)) continue;
        if (el.tagName === 'INPUT' && (type === 'checkbox' || type === 'radio')) {
            if (visible(el)) { /* label check below still applies */ }
        }
        if (!visible(el)) continue;
        const hasLabel = (el.labels && el.labels.length > 0)
            || el.getAttribute('aria-label')
            || el.getAttribute('aria-labelledby')
            || el.getAttribute('title')
            || !!el.closest('label');
        if (!hasLabel) {
            missing.push((el.tagName + '#' + (el.id || el.name || '?')).slice(0, 80));
        }
    }
    return missing.slice(0, 15);
}"""

JS_CONTRAST = """() => {
    function rgb(str) {
        const m = str.match(/rgba?\\(([^)]+)\\)/);
        if (!m) return null;
        const p = m[1].split(',').map(x => parseFloat(x.trim()));
        return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1];
    }
    function blend(fg, bg) {
        const a = fg[3] + bg[3] * (1 - fg[3]);
        if (a === 0) return [255, 255, 255, 0];
        return [
            (fg[0] * fg[3] + bg[0] * bg[3] * (1 - fg[3])) / a,
            (fg[1] * fg[3] + bg[1] * bg[3] * (1 - fg[3])) / a,
            (fg[2] * fg[3] + bg[2] * bg[3] * (1 - fg[3])) / a,
            a,
        ];
    }
    function lum(c) {
        const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
        return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
    }
    function bgFor(el) {
        let bg = [255, 255, 255, 1];
        const chain = [];
        let e = el;
        while (e && e.nodeType === 1) { chain.push(e); e = e.parentElement; }
        for (let i = chain.length - 1; i >= 0; i--) {
            const c = rgb(getComputedStyle(chain[i]).backgroundColor);
            if (c && c[3] > 0) bg = blend(c, bg);
        }
        return bg;
    }
    function visible(el) {
        const r = el.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) return false;
        if (r.right < 0 || r.bottom < 0 || r.left > window.innerWidth) return false;
        const cs = getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
        if (el.closest('.sr-only') || el.classList.contains('sr-only') || el.closest('.skip-link')) return false;
        if (el.closest('[hidden]') || el.closest('[aria-hidden="true"]')) return false;
        return true;
    }
    const fails = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
        const txt = node.nodeValue.replace(/\\s+/g, ' ').trim();
        if (!txt) continue;
        const el = node.parentElement;
        if (!el || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'OPTION', 'TITLE'].includes(el.tagName)) continue;
        if (!visible(el)) continue;
        const cs = getComputedStyle(el);
        const fg = rgb(cs.color);
        if (!fg) continue;
        const bg = bgFor(el);
        const fgc = blend(fg, bg);
        const l1 = lum(fgc), l2 = lum(bg);
        const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
        const size = parseFloat(cs.fontSize);
        const weight = parseInt(cs.fontWeight, 10) || 400;
        const large = size >= 24 || (size >= 18.66 && weight >= 700);
        const need = large ? 3 : 4.5;
        if (ratio + 0.02 < need) {
            const desc = el.tagName.toLowerCase() + (el.className && typeof el.className === 'string'
                ? '.' + el.className.split(/\\s+/).slice(0, 2).join('.') : '');
            fails.push(`${desc} [${txt.slice(0, 30)}] ratio=${ratio.toFixed(2)} need=${need}`);
        }
    }
    return fails.slice(0, 15);
}"""

JS_TAP_TARGETS = """() => {
    const small = [];
    for (const el of document.querySelectorAll('a[href], button, input, select, textarea, summary')) {
        const type = (el.getAttribute('type') || '').toLowerCase();
        if (type === 'hidden') continue;
        let target = el;
        if (el.tagName === 'INPUT' && (type === 'checkbox' || type === 'radio')) {
            target = el.closest('label') || el;
        }
        const r = target.getBoundingClientRect();
        const cs = getComputedStyle(target);
        if (r.width === 0 || r.height === 0 || cs.visibility === 'hidden') continue;
        if (el.closest('.sr-only') || el.classList.contains('skip-link') || el.closest('[hidden]')) continue;
        if (r.width < 43.5 || r.height < 43.5) {
            const label = (el.innerText || el.value || el.getAttribute('aria-label') || el.name || el.tagName).trim().slice(0, 30);
            small.push(`${el.tagName.toLowerCase()}.${(el.className || '').toString().split(/\\s+/)[0]} "${label}" ${Math.round(r.width)}x${Math.round(r.height)}`);
        }
    }
    return small.slice(0, 15);
}"""


def audit_route(page, route, label, check_contrast=True):
    page.goto(f"{BASE}{route}", wait_until="networkidle")
    st = page.evaluate(JS_STRUCTURE)
    struct_ok = (st["lang"].startswith("en") and bool(st["title"]) and st["h1"] == 1 and st["main"]
                 and st["skip"] and st["skipTarget"] and not st["deadLinks"] and not st["imgsNoAlt"])
    rec(f"structure {label} {route}", struct_ok, str(st))
    missing = page.evaluate(JS_LABELS)
    rec(f"form labels {label} {route}", not missing, missing)
    if check_contrast:
        cfail = page.evaluate(JS_CONTRAST)
        rec(f"wcag contrast {label} {route}", not cfail, cfail[:6])
    tap = page.evaluate(JS_TAP_TARGETS)
    rec(f"tap targets 390px {label} {route}", not tap, tap[:6])


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        public_routes = ["/", "/restaurants", "/restaurants/ember-rye", "/login"]
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        for route in public_routes:
            audit_route(page, route, "public-mobile")
        page.goto(f"{BASE}/", wait_until="networkidle")
        page.keyboard.press("Tab")
        focused = page.evaluate("() => { const a = document.activeElement; if (!a) return null; const r = a.getBoundingClientRect(); return {cls: a.className, left: Math.round(r.left), visible: r.left >= 0}; }")
        rec("skip link receives first keyboard focus and becomes visible",
            focused and "skip-link" in (focused.get("cls") or "") and focused.get("visible"), str(focused))
        ctx.close()

        for email, routes, label in [
            ("admin@panlasangpinoy.ph", ["/admin/dashboard", "/admin/tables", "/admin/reservations", "/admin/waitlist",
                                         "/admin/menu", "/admin/staff", "/admin/reviews", "/admin/settings"], "admin"),
            ("superadmin@panlasangpinoy.ph", ["/superadmin/dashboard", "/superadmin/organizations", "/superadmin/users",
                                              "/superadmin/audit-logs"], "superadmin"),
        ]:
            ctx = browser.new_context(viewport={"width": 390, "height": 844})
            page = ctx.new_page()
            login(page, email)
            for route in routes:
                audit_route(page, route, f"{label}-mobile")
            ctx.close()
        browser.close()
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    failed = len(RESULTS) - passed
    print(f"\nSUMMARY PASS={passed} FAIL={failed} TOTAL={len(RESULTS)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
