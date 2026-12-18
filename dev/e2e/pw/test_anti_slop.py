#!/usr/bin/env python3
"""Static hygiene and visual integrity checks for the clean-room interface."""

import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
PASSWORD = "DemoPass!2026"
ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src"
RESULTS = []


def rec(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + str(detail) if detail else ""))


def strip_js_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(?m)//.*$", "", text)


def static_checks():
    view_files = list((SRC / "app" / "Views").rglob("*.php")) + [SRC / "public" / "index.php"]
    bad_style = []
    bad_event = []
    bad_style_tag = []
    for p in view_files:
        txt = p.read_text(encoding="utf-8")
        if re.search(r"\bstyle\s*=", txt):
            bad_style.append(str(p.relative_to(ROOT)))
        if re.search(r"\bon(click|submit|change|input|load|error|focus|blur|keyup|keydown)\s*=", txt, re.I):
            bad_event.append(str(p.relative_to(ROOT)))
        if re.search(r"<style[\s>]", txt, re.I):
            bad_style_tag.append(str(p.relative_to(ROOT)))
    rec("zero inline style attributes in views", not bad_style, bad_style[:5])
    rec("zero inline event attributes in views", not bad_event, bad_event[:5])
    rec("zero inline style blocks in views", not bad_style_tag, bad_style_tag[:5])

    js = (SRC / "public" / "assets" / "js" / "eims.js").read_text(encoding="utf-8")
    js_code = strip_js_comments(js)
    native = re.findall(r"(?<![\w.])(prompt|confirm|alert)\s*\(", js_code)
    rec("zero native browser dialogs in js", not native, native[:5])

    ext = []
    for p in list((SRC / "app" / "Views").rglob("*.php")) + list((SRC / "public" / "assets").rglob("*")):
        if not p.is_file() or p.suffix not in {".php", ".css", ".js"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"https?://[^\s\"'<>)]+", txt):
            url = m.group(0)
            if "www.w3.org/2000/svg" in url or "www.w3.org/1999/xlink" in url:
                continue
            ext.append(f"{p.relative_to(ROOT)}:{url}")
    rec("zero external CDN or asset URLs", not ext, ext[:5])

    css = (SRC / "public" / "assets" / "css" / "eims.css").read_text(encoding="utf-8")
    required_tokens = ["#F8F9FA", "#FFFFFF", "#E2E5EA", "#EEF1F5", "#0F1419", "#52606D", "#C93B2B", "#A82E20",
                       "#0F766E", "#CCFBF1", "#4338CA", "#E0E7FF", "#B45309", "#FEF3C7", "#475569", "#E2E8F0",
                       "#BE123C", "#FFE4E6"]
    missing = [tok for tok in required_tokens if tok not in css]
    rec("design token palette present in css", not missing, missing)
    rec("no serif display font in css", "georgia" not in css.lower() and "times new roman" not in css.lower())
    rec("tabular numerals via mono font token", "tabular-nums" in css and "--font-mono" in css)


def login(page, email):
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill('input[name="email"]', email)
    page.fill('input[name="password"]', PASSWORD)
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")


def runtime_checks(browser):
    inspect = """() => {
        const de = document.documentElement;
        const styleAttrs = Array.from(document.querySelectorAll('[style]')).map(e => e.tagName + '.' + e.className);
        const eventAttrs = Array.from(document.querySelectorAll('*')).flatMap(e =>
            Array.from(e.attributes).filter(a => /^on/i.test(a.name)).map(a => e.tagName + ':' + a.name));
        const imgs = Array.from(document.images);
        const broken = imgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.src);
        const noAlt = imgs.filter(i => !i.hasAttribute('alt')).map(i => i.src);
        return {
            overflow: de.scrollWidth > window.innerWidth + 1,
            sw: de.scrollWidth, iw: window.innerWidth,
            styleAttrs: styleAttrs.slice(0, 10), eventAttrs: eventAttrs.slice(0, 10),
            broken: broken.slice(0, 10), noAlt: noAlt.slice(0, 10),
        };
    }"""
    public_routes = ["/", "/restaurants", "/restaurants/ember-rye", "/login", "/restaurants/ember-rye?tab=reserve"]
    for vp, w, h in [("desktop", 1440, 900), ("mobile", 390, 844)]:
        ctx = browser.new_context(viewport={"width": w, "height": h})
        page = ctx.new_page()
        errs = []
        external = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: errs.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
        page.on("request", lambda r: external.append(r.url) if not r.url.startswith(BASE) and not r.url.startswith("data:") else None)
        for route in public_routes:
            errs.clear()
            page.goto(f"{BASE}{route}", wait_until="networkidle")
            data = page.evaluate(inspect)
            ok = (not data["overflow"] and not data["styleAttrs"] and not data["eventAttrs"]
                  and not data["broken"] and not data["noAlt"] and not errs and not external)
            rec(f"anti-slop public {vp} {route}", ok,
                f"ov={data['overflow']} style={data['styleAttrs'][:2]} events={data['eventAttrs'][:2]} "
                f"broken={data['broken'][:2]} alt={data['noAlt'][:2]} errs={errs[:2]} ext={external[:2]}")
        ctx.close()

    admin_views = {
        "admin@panlasangpinoy.ph": ["/admin/dashboard", "/admin/tables", "/admin/reservations", "/admin/waitlist",
                                    "/admin/menu", "/admin/staff", "/admin/reviews", "/admin/settings", "/admin/users"],
        "superadmin@panlasangpinoy.ph": ["/superadmin/dashboard", "/superadmin/organizations", "/superadmin/users",
                                         "/superadmin/audit-logs"],
    }
    for email, routes in admin_views.items():
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        login(page, email)
        errs = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: errs.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
        for route in routes:
            errs.clear()
            page.goto(f"{BASE}{route}", wait_until="networkidle")
            data = page.evaluate(inspect)
            ok = (not data["overflow"] and not data["styleAttrs"] and not data["eventAttrs"]
                  and not data["broken"] and not data["noAlt"] and not errs)
            rec(f"anti-slop console {email.split('@')[0]} {route}", ok,
                f"ov={data['overflow']} style={data['styleAttrs'][:2]} events={data['eventAttrs'][:2]} "
                f"broken={data['broken'][:2]} alt={data['noAlt'][:2]} errs={errs[:2]}")
        ctx.close()


def main():
    static_checks()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        runtime_checks(browser)
        browser.close()
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    failed = len(RESULTS) - passed
    print(f"\nSUMMARY PASS={passed} FAIL={failed} TOTAL={len(RESULTS)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
