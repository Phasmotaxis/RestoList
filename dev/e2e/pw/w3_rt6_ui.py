#!/usr/bin/env python3
"""RT6 red-team UI/UX wave-3 spec — dead controls, unbounded render, console/network,
overflow, brand leaks, duplicates, form UX, state feedback, consistency/themes.

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/w3_rt6_ui.py
"""
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
ROOT = Path(__file__).resolve().parents[3]
SHOTS = ROOT / "dev/e2e/pw/shots/w3_rt6"
REPORT = ROOT / "dev/e2e/pw/w3_rt6_report.md"
SHOTS.mkdir(parents=True, exist_ok=True)

RESULTS = []
N = [0]


def rec(name, status, expected, actual, severity="NIT", evidence=""):
    N[0] += 1
    RESULTS.append(dict(n=N[0], name=name, status=status, expected=expected,
                        actual=actual, severity=severity, evidence=evidence))
    print(f"[{status}] {name} :: {actual[:160]}", flush=True)


def shot(page, name):
    p = SHOTS / f"w3-rt6-{name}.png"
    try:
        page.screenshot(path=str(p), full_page=False)
        return str(p.relative_to(ROOT))
    except Exception:
        return ""


# ---------- collectors ----------
class Probe:
    def __init__(self, page):
        self.console_errors = []
        self.console_warnings = []
        self.failed_requests = []
        self.http_errors = []
        self.requests_fired = []
        page.on("console", self._console)
        page.on("requestfailed", self._reqfail)
        page.on("response", self._resp)
        page.on("request", self._req)

    def _console(self, msg):
        t = msg.type
        if t == "error":
            self.console_errors.append(msg.text[:300])
        elif t == "warning":
            self.console_warnings.append(msg.text[:300])

    def _reqfail(self, req):
        self.failed_requests.append(f"{req.method} {req.url} :: {req.failure}")

    def _resp(self, resp):
        if resp.status >= 400:
            self.http_errors.append(f"{resp.status} {resp.request.method} {resp.url}")

    def _req(self, req):
        self.requests_fired.append(req.url)

    def reset(self):
        self.console_errors.clear(); self.console_warnings.clear()
        self.failed_requests.clear(); self.http_errors.clear(); self.requests_fired.clear()

    def report(self, label):
        bad = bool(self.console_errors or self.failed_requests or self.http_errors)
        rec(f"{label} — console/network", "FAIL" if bad else "PASS",
            "no console errors, failed requests, or HTTP>=400",
            f"console_err={self.console_errors[:5]} warn={self.console_warnings[:3]} "
            f"failed={self.failed_requests[:5]} http>=400={self.http_errors[:8]}",
            "MAJOR" if bad else "NIT", shot(page_ref[0], f"console_{re.sub(r'[^a-z0-9]+','_',label.lower())[:40]}") if bad else "")


page_ref = [None]


def visit(page, url, label=None, wait_ms=400):
    probe = Probe(page)
    page_ref[0] = page
    t0 = time.time()
    resp = page.goto(url, wait_until="domcontentloaded", timeout=30000)
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    page.wait_for_timeout(wait_ms)
    dt = (time.time() - t0) * 1000
    status = resp.status if resp else 0
    lab = label or url
    rec(f"{lab} load", "PASS" if 200 <= status < 400 else "FAIL",
        "GET 2xx/3xx non-blank",
        f"status={status} ms={dt:.0f} url={page.url}",
        "MAJOR" if not (200 <= status < 400) else "NIT",
        shot(page, re.sub(r"[^a-z0-9]+", "_", lab.lower())[:50]))
    probe.report(lab)
    return status, dt


# ---------- page audits ----------
DANGER = re.compile(r"(sign out|log ?out|delete|remove|deactivate|confirm|checkout|no-?show|"
                    r"settle|receive|notify|revoke|disable|archive|purge|destroy|approve|reject|"
                    r"moderate|toggle|assign|grant|reset password)", re.I)

MUT_SKIP = []


def sweep_controls(page, label):
    """Click every non-mutating control; detect dead ones."""
    page.evaluate("""() => { window.__mut = 0; new MutationObserver(() => window.__mut++).observe(document.body, {childList:true, subtree:true, attributes:true, characterData:true}); }""")
    MARK_JS = """() => {
        document.querySelectorAll('[data-rt6-idx]').forEach(e=>e.removeAttribute('data-rt6-idx'));
        document.querySelectorAll('a[href], button, [role="button"], summary').forEach((el, i) => {
            const r = el.getBoundingClientRect();
            if (r.width === 0 && r.height === 0) return;
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden') return;
            el.setAttribute('data-rt6-idx', String(i));
        });
    }"""
    page.evaluate(MARK_JS)
    controls = page.evaluate("""() => {
        const out = [];
        document.querySelectorAll('a[href], button, [role="button"], summary').forEach((el, i) => {
            const r = el.getBoundingClientRect();
            if (r.width === 0 && r.height === 0) return;
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden') return;
            el.setAttribute('data-rt6-idx', String(i));
            const txt = (el.innerText || el.getAttribute('aria-label') || el.getAttribute('title') || '').trim().replace(/\\s+/g,' ').slice(0,80);
            const href = el.getAttribute('href') || '';
            out.push({i, tag: el.tagName.toLowerCase(), txt, href,
                      type: el.getAttribute('type') || '', cls: (el.className||'').toString().slice(0,60)});
        });
        return out;
    }""")
    dead, tested, skipped = [], 0, []
    for c in controls:
        txt = c["txt"]
        href = c["href"]
        # skip mutating/dangerous
        if DANGER.search(txt):
            skipped.append(f"{c['tag']}:{txt[:40]}")
            continue
        # skip form submit buttons (tested separately via form-ux checks)
        if c["tag"] == "button" and c["type"] in ("submit", "") :
            in_form = page.evaluate("""(idx) => {
                const el = document.querySelector('[data-rt6-idx="'+idx+'"]');
                return el ? !!el.closest('form') : false;}""", str(c["i"]))
            if in_form:
                skipped.append(f"submit:{txt[:40]}")
                continue
        # skip pure anchor links — verified by href resolution separately
        if c["tag"] == "a" and href and not href.startswith("javascript"):
            continue
        if href.startswith("javascript:") or href.startswith("mailto:") or href.startswith("tel:"):
            skipped.append(f"{c['tag']}:{txt[:40]} ({href[:30]})")
            continue
        # click via marker attribute
        try:
            loc = page.locator(f'[data-rt6-idx="{c["i"]}"]')
            before_url = page.url
            before_mut = page.evaluate("() => window.__mut || 0")
            before_scroll = page.evaluate("() => window.scrollY")
            before_overlay = page.evaluate("""() => [...document.querySelectorAll('[class*=panel],[class*=drawer],[class*=modal],[role=dialog],[class*=chat],[class*=toast]')].filter(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>50&&r.height>50&&cs.visibility!=='hidden'&&cs.display!=='none'}).length""")
            loc.click(timeout=3000)
            page.wait_for_timeout(600)
            after_url = page.url
            after_mut = page.evaluate("() => window.__mut || 0")
            after_scroll = page.evaluate("() => window.scrollY")
            after_overlay = page.evaluate("""() => [...document.querySelectorAll('[class*=panel],[class*=drawer],[class*=modal],[role=dialog],[class*=chat],[class*=toast]')].filter(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>50&&r.height>50&&cs.visibility!=='hidden'&&cs.display!=='none'}).length""")
            tested += 1
            if (after_url == before_url and after_mut == before_mut
                    and after_scroll == before_scroll and after_overlay == before_overlay):
                dead.append(f"{c['tag']} '{txt}' cls={c['cls']}")
            # close any overlay the click opened so it can't mask later controls
            try:
                page.keyboard.press("Escape")
                page.evaluate("""() => { document.querySelectorAll('[data-modal]:not(.hidden),#guest-chat-panel:not([hidden])').forEach(m=>{m.classList.add('hidden'); if(m.id==='guest-chat-panel') m.hidden=true;}); }""")
                page.wait_for_timeout(150)
            except Exception:
                pass
            # navigate back if we left the page, then re-mark controls
            if page.url != before_url and before_url.startswith(BASE):
                try:
                    page.goto(before_url, wait_until="domcontentloaded", timeout=15000)
                    page.wait_for_timeout(300)
                    page.evaluate(MARK_JS)
                    page.evaluate("""() => { window.__mut = 0; new MutationObserver(() => window.__mut++).observe(document.body, {childList:true, subtree:true, attributes:true, characterData:true}); }""")
                except Exception:
                    pass
        except Exception as e:
            dead.append(f"{c['tag']} '{txt}' click-error: {str(e)[:80]}")
    status = "FAIL" if dead else "PASS"
    sev = "MAJOR" if dead else "NIT"
    rec(f"{label} control sweep", status,
        "every visible non-mutating control produces an observable effect",
        f"tested={tested} dead={len(dead)} skipped_mutating={len(skipped)} dead_list={dead[:12]}",
        sev, shot(page, f"sweep_{re.sub(r'[^a-z0-9]+','_',label.lower())[:40]}"))
    if skipped:
        rec(f"{label} sweep skips", "SKIP", "n/a", f"{len(skipped)} mutating/form controls not clicked: {skipped[:10]}", "NIT")


def link_check(page, label, max_links=400):
    """Resolve every distinct internal href <400 via fetch (no navigation)."""
    hrefs = page.evaluate("""() => [...new Set([...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>h && !h.startsWith('#') && !h.startsWith('javascript') && !h.startsWith('mailto')))]""")
    bad, checked, known = [], 0, []
    for h in hrefs[:max_links]:
        url = urljoin(BASE, h)
        if urlparse(url).netloc != urlparse(BASE).netloc:
            continue
        try:
            r = page.request.get(url, timeout=15000, max_redirects=5)
            checked += 1
            if r.status == 404 and "/diagnostics/sabotage" in url:
                known.append(f"404 {h} (KNOWN-GAP: sabotage probe 404 in prod)")
            elif r.status >= 400:
                bad.append(f"{r.status} {h}")
        except Exception as e:
            bad.append(f"ERR {h} {str(e)[:60]}")
    rec(f"{label} link integrity", "FAIL" if bad else "PASS",
        "all internal links resolve <400",
        f"checked={checked} bad={bad[:15]}" + (f" known_gap={known}" if known else ""),
        "MAJOR" if bad else "NIT")


def page_audit(page, label, do_sweep=True):
    """Static audits: brand leaks, dupes, h1, overflow metrics, DOM size."""
    info = page.evaluate("""() => {
        const text = document.body ? document.body.innerText : '';
        const leaks = [];
        const re = /(lyra phasma|lyraphasma|phasmotaxis|eims development team)/gi;
        let m; while ((m = re.exec(text)) && leaks.length < 20) leaks.push(text.slice(Math.max(0,m.index-40), m.index+60).replace(/\\s+/g,' '));
        const h1s = [...document.querySelectorAll('h1')].map(h=>h.innerText.trim());
        const navs = [...document.querySelectorAll('.site-nav a, .erp-side a, nav a, footer a, .site-footer a')].map(a=>(a.innerText||'').trim()+'|'+a.getAttribute('href'));
        const dupNav = navs.filter((v,i)=>navs.indexOf(v)!==i);
        const foot = [...document.querySelectorAll('.site-footer a, footer a')].map(a=>(a.innerText||'').trim()+'|'+a.getAttribute('href'));
        const dupFoot = foot.filter((v,i)=>foot.indexOf(v)!==i);
        const rows = [...document.querySelectorAll('tbody tr')].map(tr=>tr.innerText.replace(/\\s+/g,' ').trim());
        const rowCount = {}; rows.forEach(r=>rowCount[r]=(rowCount[r]||0)+1);
        const dupRows = Object.entries(rowCount).filter(([k,v])=>v>1 && k.length>10);
        return {leaks, h1s, nNav:navs.length, dupNav:[...new Set(dupNav)], nFoot:foot.length,
                dupFoot:[...new Set(dupFoot)], nRows:rows.length, nDupRows:dupRows.length,
                dupRowSample:dupRows.slice(0,5).map(d=>d[0].slice(0,80)+' x'+d[1]),
                domNodes: document.getElementsByTagName('*').length,
                scrollW: document.documentElement.scrollWidth, clientW: document.documentElement.clientWidth};
    }""")
    leaks = [l for l in info["leaks"]]
    # allowed: footer copyright 'Phasmotaxis Team' only
    real_leaks = [l for l in leaks if not re.search(r"phasmotaxis\s+team", l, re.I)]
    rec(f"{label} brand leaks", "FAIL" if real_leaks else "PASS",
        "no visible Lyra Phasma/lyraphasma/PHASMOTAXIS/EIMS Development Team text",
        f"leaks={real_leaks[:8]} (allowed-context={len(leaks)-len(real_leaks)})",
        "MAJOR" if real_leaks else "NIT", shot(page, f"brand_{re.sub(r'[^a-z0-9]+','_',label.lower())[:40]}") if real_leaks else "")
    rec(f"{label} duplicates", "FAIL" if (info["dupNav"] or info["dupFoot"] or info["nDupRows"]>3) else "PASS",
        "no duplicate nav/footer links or table rows",
        f"dupNav={info['dupNav'][:6]} dupFoot={info['dupFoot'][:6]} dupRows={info['nDupRows']} sample={info['dupRowSample'][:3]}",
        "MINOR" if (info["dupNav"] or info["dupFoot"] or info["nDupRows"]>3) else "NIT")
    rec(f"{label} h1 present", "PASS" if len(info["h1s"]) >= 1 else "FAIL",
        ">=1 h1", f"h1s={info['h1s'][:4]}", "MINOR" if not info["h1s"] else "NIT")
    rec(f"{label} render size", "INFO", "n/a",
        f"domNodes={info['domNodes']} rows={info['nRows']} scrollW={info['scrollW']} clientW={info['clientW']}", "NIT")
    if do_sweep:
        sweep_controls(page, label)
        link_check(page, label)


def contrast_sample(page, label):
    res = page.evaluate("""() => {
        function lum(c){const [r,g,b]=c.map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)});return 0.2126*r+0.7152*g+0.0722*b;}
        function parse(col){const m=col.match(/rgba?\\(([^)]+)\\)/);if(!m)return null;const p=m[1].split(',').map(s=>parseFloat(s));return {rgb:p.slice(0,3),a:p[3]===undefined?1:p[3]};}
        function bgOf(el){let e=el;while(e&&e!==document.documentElement){const cs=getComputedStyle(e);const bi=cs.backgroundImage;if(bi&&bi!=='none')return 'media';const c=parse(cs.backgroundColor);if(c&&c.a>0.5)return c.rgb;e=e.parentElement;}return [255,255,255];}
        const sels=['body','main p','.muted,.text-muted,.erp-page-sub,.site-footer','h1','h2','.btn-primary','table td'];
        const out=[];const skipped=[];
        for(const s of sels){const el=document.querySelector(s);if(!el)continue;const cs=getComputedStyle(el);const fg=parse(cs.color);if(!fg)continue;const bg=bgOf(el);if(bg==='media'){skipped.push(s);continue;}const L1=lum(fg.rgb),L2=lum(bg);const ratio=(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);out.push({sel:s,ratio:+ratio.toFixed(2),color:cs.color,size:cs.fontSize});}
        return {out,skipped};}""")
    ratios = res["out"]
    skipped = res["skipped"]
    low = [r for r in ratios if r["ratio"] < 4.5]
    rec(f"{label} contrast", "FAIL" if low else "PASS",
        "key text >=4.5:1", f"low={low} skipped_media={skipped} all={ratios[:8]}",
        "MINOR" if low else "NIT")


def mobile_check(page, url, label):
    for w in (320, 375):
        page.set_viewport_size({"width": w, "height": 800})
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(800)
            m = page.evaluate("""() => ({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,
                over:[...document.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();if(r.right<=document.documentElement.clientWidth+2||e.children.length>0)return false;let a=e.parentElement;while(a){const ox=getComputedStyle(a).overflowX;if(ox==='auto'||ox==='scroll')return false;a=a.parentElement;}return true}).slice(0,5).map(e=>e.tagName+'.'+(e.className||'').toString().slice(0,40))})""")
            # settle re-read to avoid layout-race false positives
            page.wait_for_timeout(400)
            sw2 = page.evaluate("() => document.documentElement.scrollWidth")
            sw = min(m["sw"], sw2)
            ok = sw <= m["cw"] + 1
            rec(f"{label} @{w}px overflow", "PASS" if ok else "FAIL",
                "scrollWidth <= clientWidth", f"sw={m['sw']} cw={m['cw']} offenders={m['over']}",
                "MINOR" if not ok else "NIT", shot(page, f"m{w}_{re.sub(r'[^a-z0-9]+','_',label.lower())[:40]}") if not ok else "")
        except Exception as e:
            rec(f"{label} @{w}px overflow", "FAIL", "page loads", f"err={str(e)[:100]}", "MAJOR")
    page.set_viewport_size({"width": 1280, "height": 900})


def unbounded_check(page, url, label, max_ok_rows=200):
    """Measure DOM rows / nodes / timing / pagination presence on heavy list pages."""
    t0 = time.time()
    resp = page.goto(url, wait_until="domcontentloaded", timeout=60000)
    try:
        page.wait_for_load_state("networkidle", timeout=10000)
    except Exception:
        pass
    page.wait_for_timeout(600)
    dt = (time.time() - t0) * 1000
    m = page.evaluate("""() => ({
        tbodyRows: document.querySelectorAll('tbody tr').length,
        allRows: document.querySelectorAll('tr').length,
        domNodes: document.getElementsByTagName('*').length,
        pagLinks: [...document.querySelectorAll('a')].filter(a=>/page=|\\bnext\\b|\\bprev(ious)?\\b/i.test((a.innerText||'')+' '+(a.getAttribute('href')||''))).length,
        hasPager: !!document.querySelector('.pagination, .pager, [class*=pagin]'),
        bodyLen: (document.body.innerText||'').length})""")
    status = resp.status if resp else 0
    over = m["tbodyRows"] > max_ok_rows
    rec(f"{label} unbounded render", "FAIL" if (over or m["domNodes"] > 30000) else "PASS",
        f"<={max_ok_rows} body rows and bounded DOM",
        f"status={status} ms={dt:.0f} tbodyRows={m['tbodyRows']} domNodes={m['domNodes']} bodyLen={m['bodyLen']} pagerLinks={m['pagLinks']} hasPager={m['hasPager']}",
        "MAJOR" if (over or m["domNodes"] > 30000) else ("MINOR" if m["tbodyRows"] > 60 else "NIT"),
        shot(page, f"unbounded_{re.sub(r'[^a-z0-9]+','_',label.lower())[:40]}"))
    return m


def login(page, email, password="Password123!"):
    page.goto(f"{BASE}/login", wait_until="domcontentloaded")
    page.wait_for_timeout(300)
    page.fill('input[name="email"]', email)
    page.fill('input[name="password"]', password)
    page.click('button[type="submit"], form button')
    try:
        page.wait_for_url(re.compile(r"/(admin|superadmin|user|discover|$)"), timeout=10000)
    except Exception:
        pass
    page.wait_for_timeout(600)
    return page.url


def block_mutations(page):
    """Abort all non-GET requests so control clicks can't mutate data."""
    def handler(route):
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS"):
            route.continue_()
        else:
            route.fulfill(status=200, content_type="application/json", body='{"blocked":"rt6"}')
    page.route("**/*", handler)


def form_ux(page, url, label, submit_sel="button[type='submit'], form button"):
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(300)
    statuses = []
    page.on("response", lambda r: statuses.append(r.status) if r.request.method == "POST" else None)
    # fill obviously-invalid-but-nonempty values where fields exist, to test server validation too
    try:
        for sel, val in (("input[name='email']", "not-an-email"),
                         ("input[name='q']", "")):
            el = page.locator(sel)
            if el.count():
                el.first.fill(val)
    except Exception:
        pass
    try:
        page.click(submit_sel, timeout=3000)
        page.wait_for_timeout(1000)
    except Exception as e:
        rec(f"{label} empty submit", "SKIP", "submit clickable", f"click err {str(e)[:80]}", "NIT")
        return
    st = page.evaluate("""() => ({
        text: document.body.innerText.slice(0,6000),
        invalid: [...document.querySelectorAll('input,select,textarea')].filter(e=>!e.checkValidity()).map(e=>e.name||e.id),
        errBlocks: [...document.querySelectorAll('.alert-error,[class*=error],[role=alert],.field-error')].map(e=>e.innerText.trim().slice(0,120)).filter(Boolean).slice(0,6),
        retained: [...document.querySelectorAll('input[name=email],input[name=first_name],input[name=q]')].map(e=>e.name+'='+e.value).slice(0,6)})""")
    has_err = bool(st["errBlocks"]) or bool(re.search(
        r"(required|invalid|error|must|please|empty|missing|enter|select|choose|valid email)",
        st["text"], re.I)) or bool(st["invalid"])
    http500 = any(s >= 500 for s in statuses)
    rec(f"{label} invalid submit", "FAIL" if http500 or not has_err else "PASS",
        "validation feedback, no 5xx, values retained",
        f"post_statuses={statuses} err_blocks={st['errBlocks'][:3]} html5_invalid={st['invalid']} retained={st['retained']} url={page.url}",
        "MAJOR" if http500 else ("MINOR" if not has_err else "NIT"),
        shot(page, f"form_{re.sub(r'[^a-z0-9]+','_',label.lower())[:40]}"))


def theme_check(page, url, label="home"):
    results = {}
    for theme in ("default", "lyra", "hiraya", "katipunan"):
        ctx = page.context
        ctx.add_cookies([{"name": "theme", "value": theme, "url": BASE}])
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(300)
        dt = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
        col = page.evaluate("""() => {const e=document.querySelector('main p, .erp-page-sub, body');return e?getComputedStyle(e).color:null}""")
        results[theme] = {"data-theme": dt, "color": col}
    rec(f"{label} themes", "PASS" if all(v["data-theme"] == k for k, v in results.items()) else "FAIL",
        "all 4 themes apply via cookie", json.dumps(results), "MINOR")
    page.context.clear_cookies()


# ================= MAIN =================
def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1280, "height": 900},
                                  ignore_https_errors=True)
        ctx.on("dialog", lambda d: d.accept())
        page = ctx.new_page()
        page_ref[0] = page
        page.on("dialog", lambda d: d.accept())

        # ---------- PUBLIC ----------
        public_pages = [
            ("/", "home"),
            ("/discover", "discover"),
            ("/discover/tenant-hiraya-001", "restaurant"),
            ("/login", "login"),
            ("/bookings/new", "booking-new"),
            ("/health", "health"),
        ]
        for path, label in public_pages:
            status, _ = visit(page, BASE + path, label)
            if status >= 400:
                rec(f"{label} page", "FAIL", "200", f"status={status}", "BLOCKER")
                continue
            if label != "health":
                page_audit(page, label, do_sweep=True)
            if label == "login":
                form_ux(page, BASE + "/login", "login", "form[action='/login'] button[type='submit']")
            if label == "booking-new":
                form_ux(page, BASE + "/bookings/new", "booking", "form[action='/bookings'] button[type='submit']")
            contrast_sample(page, label)
            if label in ("home", "discover", "restaurant", "login", "booking-new"):
                mobile_check(page, BASE + path, label)

        # waitlist join page (public form)
        visit(page, f"{BASE}/waitlist/tenant-hiraya-001/join", "waitlist-join")
        page_audit(page, "waitlist-join")

        # reviews endpoint (JSON API — 400 without params is acceptable)
        rstat, _ = visit(page, f"{BASE}/reviews?restaurant_id=tenant-hiraya-001", "reviews")
        if rstat >= 400 or page.evaluate("() => (document.body.innerText||'').trim().startsWith('{') or (document.body.innerText||'').trim().startsWith('[')"):
            rec("reviews page", "INFO", "200 JSON API or param-required 4xx", f"status={rstat}", "NIT")
        else:
            page_audit(page, "reviews")

        # ---------- THEME SPOT CHECK (2 pages x 4 themes) ----------
        theme_check(page, BASE + "/", "home")
        theme_check(page, BASE + "/discover", "discover")

        # ---------- STATE FEEDBACK INFRA ----------
        fb = page.evaluate("""() => ({
            toastFn: typeof window.eimsToast === 'function' || document.documentElement.innerHTML.includes('eims-toast'),
            confirmForms: document.querySelectorAll('form[data-confirm]').length,
            modalCount: document.querySelectorAll('[data-modal]').length,
            bookingForm: !!document.querySelector('[data-booking-form]')})""")
        rec("state-feedback infra (public)", "PASS" if (fb["toastFn"] or fb["modalCount"] or fb["bookingForm"]) else "FAIL",
            "toast/modal/booking-form JS hooks present", json.dumps(fb), "MINOR")

        # ---------- ADMIN ----------
        url = login(page, "admin@cvsu.edu.ph")
        rec("admin login", "PASS" if "/admin" in url else "FAIL",
            "land /admin/*", f"url={url}", "BLOCKER" if "/admin" not in url else "NIT",
            shot(page, "admin_login"))

        # admin unbounded prime suspect
        ub = unbounded_check(page, f"{BASE}/admin/users", "admin-users")
        if ub["tbodyRows"] > 200 or ub["domNodes"] > 30000:
            rec("admin-users unbounded", "FAIL", "paginated/bounded render",
                f"tbodyRows={ub['tbodyRows']} domNodes={ub['domNodes']} pagerLinks={ub['pagLinks']}",
                "MAJOR", shot(page, "admin_users_unbounded"))
        page_audit(page, "admin-users", do_sweep=True)
        contrast_sample(page, "admin-users")
        mobile_check(page, f"{BASE}/admin/users", "admin-users")

        # discover admin pages from sidebar + known routes
        admin_pages = [
            "/admin/dashboard", "/admin/analytics", "/admin/reservations",
            "/admin/waitlist", "/admin/menu", "/admin/menu/86",
            "/admin/inventory", "/admin/purchase-orders", "/admin/staff",
            "/admin/users", "/admin/reviews", "/admin/restaurants",
            "/admin/tables", "/admin/zones",
        ]
        # restaurant-scoped pages for admin's tenant (CvSU Main Institutional Commissary)
        rid = "tenant-cvsu-main-001"
        for sub in ("analytics", "menu", "menu/86", "inventory", "inventory/low-stock",
                    "purchase-orders", "reservations", "reservations/create",
                    "reviews", "staff", "staff/create", "tables", "tables/create",
                    "zones", "zones/create", "waitlist"):
            admin_pages.append(f"/admin/restaurants/{rid}/{sub}")
        admin_pages += [f"/admin/restaurants/{rid}", f"/admin/restaurants/{rid}/edit",
                        "/admin/restaurants/create", "/admin/users/edit?id=usr-user-003"]
        rec("admin restaurant scope", "INFO", "n/a", f"rid={rid} scoped pages added", "NIT")

        block_mutations(page)
        for path in admin_pages:
            if path == "/admin/users":
                continue  # already done
            label = "admin" + re.sub(r"[^a-z0-9]+", "-", path).strip("-")[:60]
            try:
                status, _ = visit(page, BASE + path, label, wait_ms=300)
                if status >= 400:
                    rec(f"{label} page", "FAIL", "<400", f"status={status}",
                        "MAJOR" if status != 403 else "MINOR")
                    continue
                is_json = page.evaluate("() => (document.body.innerText||'').trim().startsWith('{')")
                if is_json:
                    rec(f"{label} page", "INFO", "HTML page or documented JSON endpoint",
                        "endpoint returns JSON (no HTML shell)", "NIT")
                    continue
                page_audit(page, label, do_sweep=True)
                contrast_sample(page, label)
            except Exception as e:
                rec(f"{label} page", "FAIL", "loads", str(e)[:120], "MAJOR")

        mobile_check(page, f"{BASE}/admin/dashboard", "admin-dashboard")
        mobile_check(page, f"{BASE}/admin/reservations", "admin-reservations")

        # admin create-user form invalid submit (validation only, no insert).
        # Lift the mutation blocker so the real 422 re-render can be observed.
        try:
            page.unroute_all()
            form_ux(page, f"{BASE}/admin/users", "admin-user-create",
                    "form[action='/admin/users'] button[type='submit']")
        except Exception as e:
            rec("admin-user-create form", "SKIP", "n/a", str(e)[:100], "NIT")

        # ---------- SUPERADMIN ----------
        ctx2 = browser.new_context(viewport={"width": 1280, "height": 900},
                                   ignore_https_errors=True)
        ctx2.on("dialog", lambda d: d.accept())
        page2 = ctx2.new_page()
        page2.on("dialog", lambda d: d.accept())
        page_ref[0] = page2

        url = login(page2, "superadmin@cvsu.edu.ph")
        rec("superadmin login", "PASS" if "/superadmin" in url else "FAIL",
            "land /superadmin/*", f"url={url}", "BLOCKER" if "/superadmin" not in url else "NIT",
            shot(page2, "sa_login"))
        block_mutations(page2)

        sa_pages = [
            "/superadmin/dashboard", "/superadmin/organizations",
            "/superadmin/users", "/superadmin/audit-logs",
        ]
        for path in sa_pages:
            label = "sa" + re.sub(r"[^a-z0-9]+", "-", path).strip("-")[:60]
            status, _ = visit(page2, BASE + path, label, wait_ms=500)
            if status >= 400:
                rec(f"{label} page", "FAIL", "<400", f"status={status}", "MAJOR")
                continue
            page_audit(page2, label, do_sweep=True)
            contrast_sample(page2, label)

        # organization edit page — discover real edit href from org list
        try:
            page2.goto(f"{BASE}/superadmin/organizations", wait_until="domcontentloaded")
            page2.wait_for_timeout(400)
            oe = page2.evaluate("""() => [...document.querySelectorAll('a[href*="organizations/edit"]')].map(a=>a.getAttribute('href'))""")
            if oe:
                label = "sa-org-edit"
                status, _ = visit(page2, urljoin(BASE, oe[0]), label, wait_ms=400)
                if status < 400:
                    page_audit(page2, label, do_sweep=True)
                    contrast_sample(page2, label)
                else:
                    rec(f"{label} page", "FAIL", "<400", f"status={status} href={oe[0]}", "MAJOR")
            else:
                rec("sa-org-edit discovery", "FAIL", "edit link on /superadmin/organizations", "no edit hrefs found", "MAJOR")
        except Exception as e:
            rec("sa-org-edit", "SKIP", "n/a", str(e)[:100], "NIT")

        # unbounded render prime suspects
        for path, lab in [("/superadmin/users", "sa-users"),
                          ("/superadmin/audit-logs", "sa-audit-logs"),
                          ("/superadmin/audit-logs?page=499", "sa-audit-logs-p499")]:
            m = unbounded_check(page2, f"{BASE}{path}", lab)
            if lab == "sa-audit-logs" and m["hasPager"] is False and m["tbodyRows"] <= 60:
                # check whether any control can reach page 2
                has_nav = page2.evaluate("""() => [...document.querySelectorAll('a,button')].some(e=>/page=1|next|›|→/i.test((e.innerText||'')+' '+(e.getAttribute('href')||'')))""")
                rec("sa-audit-logs pagination UI", "FAIL" if not has_nav else "PASS",
                    "visible control to reach page>=1 of ~25k logs",
                    f"hasPager={m['hasPager']} pagLinks={m['pagLinks']} canReachP1={has_nav}",
                    "MAJOR" if not has_nav else "NIT", shot(page2, "sa_audit_pagination"))

        # superadmin users pagination check (LIMIT 100 server-side)
        m = page2.evaluate("""() => ({pag:[...document.querySelectorAll('a')].filter(a=>/page=|next/i.test((a.innerText||'')+' '+(a.getAttribute('href')||''))).length})""")
        rec("sa-users pagination", "INFO", "n/a",
            f"pagerLinks={m['pag']} (server LIMIT 100; ~15k users => >99% unreachable)", "MINOR")

        mobile_check(page2, f"{BASE}/superadmin/users", "sa-users")
        mobile_check(page2, f"{BASE}/superadmin/audit-logs", "sa-audit")
        mobile_check(page2, f"{BASE}/superadmin/organizations", "sa-orgs")

        browser.close()

    # ---------- REPORT ----------
    counts = {}
    for r in RESULTS:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    lines = [
        "# W3 RT6 UI/UX Red-Team Report",
        "",
        f"BASE={BASE} | checks={N[0]}",
        "",
        f"**PASS={counts.get('PASS',0)} FAIL={counts.get('FAIL',0)} SKIP={counts.get('SKIP',0)} INFO={counts.get('INFO',0)}**",
        "",
        "| # | Check | Status | Expected | Actual | Severity | Evidence |",
        "|---|-------|--------|----------|--------|----------|----------|",
    ]
    for r in RESULTS:
        ev = (r["evidence"] or "").replace("|", "\\|")
        lines.append(f"| {r['n']} | {r['name']} | {r['status']} | {r['expected']} | "
                     f"{str(r['actual']).replace('|','/')} | {r['severity']} | {ev} |")
    REPORT.write_text("\n".join(lines) + "\n")
    print(f"\nDONE PASS={counts.get('PASS',0)} FAIL={counts.get('FAIL',0)} "
          f"SKIP={counts.get('SKIP',0)} INFO={counts.get('INFO',0)} -> {REPORT}")


if __name__ == "__main__":
    main()
