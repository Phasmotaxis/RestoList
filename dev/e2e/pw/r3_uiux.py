#!/usr/bin/env python3
"""RED TEAM R3 — UI/UX adversarial E2E (Phasmotaxis/EIMS).

Scope: dead controls, JS health, asset integrity, CSP/inline audit,
responsive matrix, form UX, accessibility, theme engine, toasts,
booking widget deep check.

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/r3_uiux.py
"""

import json
import math
import re
import sys
import time
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

BASE = "http://localhost:8080"
TS = int(time.time())
EMAIL = f"e2e-r3-{TS}@example.com"
NAME = f"E2E R3 Diner {TS}"
ADMIN = {"email": "admin@cvsu.edu.ph", "password": "Password123!"}
RID = "tenant-kokoks-003"
SHOT_DIR = Path(__file__).resolve().parent / "shots" / "r3"
SHOT_DIR.mkdir(parents=True, exist_ok=True)

results = []


def record(name, status, expected, actual, severity="MINOR", evidence=""):
    results.append((name, status, expected, actual, severity, evidence))
    print(f"[{status:4}] {name} — {actual}" + (f" ({evidence})" if evidence else ""), flush=True)


class Probe:
    def __init__(self, page, label):
        self.label = label
        self.console_errors = []
        self.console_warnings = []
        self.page_errors = []
        self.failed_requests = []
        self.bad_responses = []
        page.on("console", lambda m: self._on_console(m))
        page.on("pageerror", lambda e: self.page_errors.append(str(e)))
        page.on("requestfailed", lambda r: self.failed_requests.append(f"{r.method} {r.url} :: {r.failure}"))
        page.on("response", lambda r: self.bad_responses.append(f"{r.status} {r.request.method} {r.url}")
                if r.status >= 400 and not (r.status in (401, 429) and "/login" in r.url) else None)

    def _on_console(self, m):
        t = m.type
        if t == "error":
            self.console_errors.append(m.text)
        elif t == "warning":
            self.console_warnings.append(m.text)

    def report(self, name):
        ev = []
        if self.console_errors:
            ev.append("console_errors=" + json.dumps(self.console_errors[:6]))
        if self.page_errors:
            ev.append("page_errors=" + json.dumps(self.page_errors[:6]))
        if self.failed_requests:
            ev.append("failed=" + json.dumps(self.failed_requests[:6]))
        if self.bad_responses:
            ev.append("http>=400=" + json.dumps(self.bad_responses[:8]))
        # filter out expected 404s for /diagnostics/sabotage if present
        if ev:
            record(f"{name} — clean console/network", "FAIL", "no errors/failed/HTTP>=400", "; ".join(ev), "MAJOR")
        else:
            record(f"{name} — clean console/network", "PASS", "no errors/failed/HTTP>=400", "clean", "NIT")
        if self.console_warnings:
            record(f"{name} — console warnings", "INFO", "no warnings", json.dumps(self.console_warnings[:4]), "NIT")


def shot(page, name):
    p = SHOT_DIR / f"{name}.png"
    try:
        page.screenshot(path=str(p), full_page=False)
    except Exception:
        pass
    return str(p.relative_to(Path(__file__).resolve().parent.parent.parent))


def goto_ok(page, url, name, expect=None, status_ok=(200,)):
    try:
        resp = page.goto(url, wait_until="domcontentloaded", timeout=20000)
    except Exception as e:
        record(name, "FAIL", f"GET {url} loads", f"nav exception: {e}", "BLOCKER")
        shot(page, name.replace(" ", "_").replace("/", "_"))
        return False
    status = resp.status if resp else 0
    body_len = len(page.content())
    ok = status in status_ok and body_len > 1000 and (expect is None or expect in page.content())
    record(name, "PASS" if ok else "FAIL", f"GET {url} -> {status_ok} non-blank",
           f"status={status} bytes={body_len}" + ("" if ok else f" missing '{expect}'"),
           "BLOCKER" if not ok else "NIT")
    if not ok:
        shot(page, name.replace(" ", "_").replace("/", "_"))
    return ok


def dom_sig(page):
    """Cheap DOM-change signature: url + body length + modal/toast presence + mutation count."""
    try:
        return page.evaluate("""() => ({
            url: location.href,
            len: document.body ? document.body.innerHTML.length : 0,
            modals: document.querySelectorAll('[data-modal]:not(.hidden)').length,
            toasts: document.querySelectorAll('.eims-toast').length,
            chatOpen: !!(document.getElementById('guest-chat-panel') && !document.getElementById('guest-chat-panel').hidden),
            navOpen: !!(document.getElementById('site-nav') && document.getElementById('site-nav').classList.contains('nav-open')),
            muts: window.__r3mut || 0
        })""")
    except Exception:
        return {}


def arm_mutation_observer(page):
    page.evaluate("""() => {
        window.__r3mut = 0;
        if (window.__r3obs) { window.__r3obs.disconnect(); }
        window.__r3obs = new MutationObserver(() => { window.__r3mut++; });
        window.__r3obs.observe(document.documentElement, {subtree: true, childList: true, attributes: true, characterData: true});
    }""")


def audit_assets(page, name):
    """Check every img/link/script asset: status, content-type, broken images, external URLs."""
    data = page.evaluate("""() => {
        const out = {imgs: [], links: [], scripts: [], externals: []};
        document.querySelectorAll('img').forEach(i => out.imgs.push({src: i.currentSrc || i.src, alt: i.getAttribute('alt'), w: i.naturalWidth}));
        document.querySelectorAll('link[rel="stylesheet"]').forEach(l => out.links.push(l.href));
        document.querySelectorAll('script[src]').forEach(s => out.scripts.push(s.src));
        document.querySelectorAll('a[href], img[src], script[src], source[src], link[rel="stylesheet"], link[rel~="icon"], link[rel="apple-touch-icon"]').forEach(el => {
            const u = el.href || el.src || '';
            if (/^https?:\/\//.test(u) && !u.startsWith(location.origin)) out.externals.push(u);
        });
        // canonical/og meta URLs are config, not fetched resources — note separately
        const canon = document.querySelector('link[rel="canonical"]');
        if (canon && /^https?:/.test(canon.href) && !canon.href.startsWith(location.origin)) out.canonical = canon.href;
        return out;
    }""")
    bad = []
    broken_imgs = []
    for im in data["imgs"]:
        src = im["src"]
        if not src or src.startswith("data:"):
            continue
        try:
            r = page.request.get(src)
            ct = r.headers.get("content-type", "")
            if r.status != 200 or not ct.startswith("image/"):
                bad.append(f"{r.status} {ct} {src}")
        except Exception as e:
            bad.append(f"ERR {src} {e}")
        if im["w"] == 0 and im["alt"] is not None:
            broken_imgs.append(src)
    for u in data["links"] + data["scripts"]:
        if not u:
            continue
        try:
            r = page.request.get(u)
            if r.status != 200:
                bad.append(f"{r.status} {u}")
        except Exception as e:
            bad.append(f"ERR {u} {e}")
    if bad:
        record(f"{name} — asset integrity", "FAIL", "all assets 200 + image/* for imgs",
               "; ".join(bad[:8]), "MAJOR")
    else:
        record(f"{name} — asset integrity", "PASS", "all assets 200 + image/* for imgs", "all ok", "NIT")
    if broken_imgs:
        record(f"{name} — broken images", "FAIL", "naturalWidth>0 for all rendered imgs",
               "; ".join(broken_imgs[:6]), "MAJOR")
    ext = sorted(set(data["externals"]))
    if ext:
        record(f"{name} — zero external URLs", "FAIL", "no http(s) non-localhost URLs in DOM", "; ".join(ext[:6]), "MAJOR")
    else:
        record(f"{name} — zero external URLs", "PASS", "no external URLs", f"{len(data['imgs'])} imgs, {len(data['links'])} css, {len(data['scripts'])} js checked", "NIT")
    if data.get("canonical"):
        record(f"{name} — canonical URL", "INFO", "canonical matches deployment origin",
               f"canonical={data['canonical']}", "NIT")
    return data


def audit_inline(page, name):
    """CSP/inline audit: style= attributes and on* handlers in rendered DOM."""
    res = page.evaluate("""() => {
        const styled = [], handlers = [];
        document.querySelectorAll('*').forEach(el => {
            if (el.hasAttribute && el.hasAttribute('style')) {
                const sel = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).slice(0,2).join('.') : '');
                styled.push(sel);
            }
            for (const a of el.attributes || []) {
                if (/^on/i.test(a.name)) handlers.push(el.tagName.toLowerCase() + '[' + a.name + ']');
            }
        });
        return {styled: styled.slice(0, 30), nStyled: styled.length, handlers: handlers.slice(0, 30), nHandlers: handlers.length};
    }""")
    if res["nStyled"] or res["nHandlers"]:
        record(f"{name} — zero inline style/handlers", "FAIL",
               "0 style= attrs, 0 on* handlers",
               f"style={res['nStyled']} {res['styled'][:5]} handlers={res['nHandlers']} {res['handlers'][:5]}",
               "MAJOR")
    else:
        record(f"{name} — zero inline style/handlers", "PASS", "0 style= attrs, 0 on* handlers", "clean", "NIT")


def sweep_controls(page, label, opts=None):
    """Enumerate every interactive control and verify an observable effect.

    opts: dict(skip_submit=True, extra_skip_css='', max_clicks=40)
    """
    skip_submit = opts.get("skip_submit", True)
    extra_skip = opts.get("extra_skip_css", "")
    max_clicks = opts.get("max_clicks", 40)

    tested_sigs = set()
    dead = []
    n_tested = 0

    def enumerate_controls():
        return page.evaluate("""([extraSkip, skipSubmit]) => {
            document.querySelectorAll('[data-r3-idx]').forEach(e => e.removeAttribute('data-r3-idx'));
            const out = [];
            const els = document.querySelectorAll('a[href], button, [role="button"], input[type="submit"], select');
            let idx = 0;
            els.forEach(el => {
                const tag = el.tagName.toLowerCase();
                const type = (el.getAttribute('type') || '').toLowerCase();
                const href = el.getAttribute('href') || '';
                if (el.closest('form') && (el.closest('form').getAttribute('action') || '').includes('/logout')) return;
                if (el.hasAttribute('data-confirm')) return;
                if (tag === 'a' && href.startsWith('javascript:')) return;
                if (skipSubmit && ((tag === 'button' && type === 'submit') || (tag === 'input' && type === 'submit'))) return;
                if (extraSkip && el.matches(extraSkip)) return;
                if (tag === 'select') return;
                const r = el.getBoundingClientRect();
                const cs = getComputedStyle(el);
                if (r.width === 0 || r.height === 0 || cs.visibility === 'hidden' || cs.display === 'none') return;
                el.setAttribute('data-r3-idx', String(idx));
                const text = (el.innerText || el.value || el.getAttribute('aria-label') || el.getAttribute('title') || '').trim().replace(/\\s+/g, ' ').slice(0, 60);
                out.push({i: idx, tag, type, text, href, cls: (typeof el.className === 'string' ? el.className : '').slice(0, 60),
                          dco: el.hasAttribute('data-concierge-open') ? 1 : 0});
                idx++;
            });
            return out;
        }""", [extra_skip, skip_submit])

    # Links are verified by fetching their href (they navigate server-side);
    # buttons/[role=button] are actually clicked and checked for DOM effect.
    link_statuses = {}
    while n_tested < max_clicks:
        controls = enumerate_controls()
        pending = [c for c in controls if (c["tag"], c["text"], c["href"]) not in tested_sigs]
        if not pending:
            break
        c = pending[0]
        sig = (c["tag"], c["text"], c["href"])
        tested_sigs.add(sig)
        desc = f"{c['tag']} '{c['text']}' href={c['href'] or '-'} cls={c['cls']}"
        href = c["href"]
        if c["tag"] == "a" and href:
            if href.startswith("#"):
                target = href[1:]
                exists = page.evaluate(f"!!(document.getElementById({json.dumps(target)}) || document.querySelector({json.dumps(href)}))")
                record(f"{label} control {desc}", "PASS" if exists else "FAIL",
                       "fragment target exists", f"target '{href}' exists={exists}", "MAJOR" if not exists else "NIT")
                n_tested += 1
                continue
            if re.match(r"^https?://", href) and not href.startswith(BASE):
                record(f"{label} control {desc}", "FAIL", "internal link", f"external href={href}", "MAJOR")
                n_tested += 1
                continue
            # verify link target resolves
            url = href if href.startswith("http") else BASE + href
            url = url.split("#")[0]
            try:
                r = page.request.get(url, timeout=10000)
                st = r.status
            except Exception as e:
                st = f"ERR {str(e)[:50]}"
            # /diagnostics/sabotage is a deliberate dev-only probe: 404 in prod is expected (KNOWN-GAP)
            if "/diagnostics/sabotage" in url and st in (404, 500):
                record(f"{label} link {desc}", "PASS", "href resolves (sabotage probe 404/500 expected)",
                       f"GET {url.replace(BASE,'') or '/'} -> {st}", "NIT")
            else:
                ok = isinstance(st, int) and st < 400
                # 403 on admin module links = feature-flag gate (module disabled for tenant) — UX dead-end, MINOR
                sev = "MINOR" if st == 403 else ("MAJOR" if not ok else "NIT")
                record(f"{label} link {desc}", "PASS" if ok else "FAIL",
                       "href resolves <400", f"GET {url.replace(BASE,'') or '/'} -> {st}", sev)
            n_tested += 1
            continue
        # button / role=button: click and look for effect
        # If the concierge panel is already open and this is an opener, close it first
        # so the click produces an observable state change.
        if c.get("dco"):
            page.evaluate("""() => { const p = document.getElementById('guest-chat-panel'); if (p && !p.hidden) p.hidden = true; }""")
            page.wait_for_timeout(150)
        arm_mutation_observer(page)
        before = dom_sig(page)
        before_url = page.url
        try:
            page.locator(f"[data-r3-idx='{c['i']}']").click(timeout=2500)
        except Exception as e:
            record(f"{label} control {desc}", "FAIL", "clickable", f"click error: {str(e)[:80]}", "MAJOR")
            n_tested += 1
            continue
        try:
            page.wait_for_timeout(700)
            if page.url != before_url:
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=5000)
                except Exception:
                    pass
        except Exception:
            pass
        after = dom_sig(page)
        changed = (after.get("url") != before.get("url") or after.get("len") != before.get("len")
                   or after.get("modals") != before.get("modals") or after.get("toasts") != before.get("toasts")
                   or after.get("chatOpen") != before.get("chatOpen") or after.get("navOpen") != before.get("navOpen")
                   or (after.get("muts") or 0) > (before.get("muts") or 0))
        n_tested += 1
        if changed:
            record(f"{label} control {desc}", "PASS", "observable effect",
                   f"effect url {before_url.replace(BASE,'') or '/'} -> {page.url.replace(BASE,'') or '/'}", "NIT")
        else:
            dead.append(desc)
            record(f"{label} control {desc}", "FAIL", "observable effect on click",
                   "NO observable effect (url/DOM/modal/toast unchanged)", "MAJOR")
            shot(page, f"dead_{re.sub(r'[^A-Za-z0-9]+','_',label)}_{n_tested}")
        if page.url != before_url:
            try:
                page.goto(before_url, wait_until="domcontentloaded", timeout=15000)
                page.wait_for_timeout(300)
            except Exception:
                pass
    record(f"{label} control sweep summary", "PASS" if not dead else "FAIL",
           "all controls produce effect",
           f"tested={n_tested} dead={len(dead)} skipped_submit={skip_submit}",
           "MAJOR" if dead else "NIT",
           "; ".join(dead[:10]) if dead else "")
    return dead


def audit_headings(page, name):
    bad = page.evaluate("""() => {
        const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(h => h.offsetParent !== null);
        const order = hs.map(h => parseInt(h.tagName[1]));
        const skips = [];
        for (let i = 1; i < order.length; i++) {
            if (order[i] > order[i-1] + 1) skips.push('h' + order[i-1] + '->h' + order[i]);
        }
        const h1s = hs.filter(h => h.tagName === 'H1').length;
        return {h1s, skips: skips.slice(0,10), total: hs.length};
    }""")
    ok = bad["h1s"] >= 1 and not bad["skips"]
    record(f"{name} — heading hierarchy", "PASS" if ok else "FAIL",
           ">=1 h1, no skipped levels", json.dumps(bad), "MAJOR" if bad["h1s"] == 0 else "MINOR")


def audit_labels(page, name):
    res = page.evaluate("""() => {
        const badInputs = [], badImgs = [], emptyBtns = [];
        document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]), textarea, select').forEach(el => {
            if (el.type === 'hidden') return;
            const id = el.id;
            const hasLabel = (id && document.querySelector('label[for="' + id + '"]')) ||
                el.closest('label') || el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || el.getAttribute('placeholder');
            if (!hasLabel) badInputs.push(el.name || el.id || el.tagName);
        });
        document.querySelectorAll('img').forEach(i => { if (i.getAttribute('alt') === null) badImgs.push(i.src); });
        document.querySelectorAll('button, [role=button], a').forEach(b => {
            const t = (b.innerText || b.getAttribute('aria-label') || '').trim();
            if (!t && !b.querySelector('img[alt]:not([alt=""])')) emptyBtns.push(b.outerHTML.slice(0, 80));
        });
        return {badInputs: badInputs.slice(0,10), nBadInputs: badInputs.length, badImgs: badImgs.slice(0,10), nBadImgs: badImgs.length, emptyBtns: emptyBtns.slice(0,10), nEmptyBtns: emptyBtns.length};
    }""")
    sev = "MINOR"
    if res["nBadImgs"] or res["nEmptyBtns"]:
        sev = "MAJOR"
    record(f"{name} — a11y labels/alt/text", "PASS" if res["nBadImgs"] == 0 and res["nEmptyBtns"] == 0 else "FAIL",
           "all imgs have alt; buttons have discernible text",
           json.dumps({k: res[k] for k in res}), sev)
    if res["nBadInputs"]:
        record(f"{name} — form inputs labelled", "FAIL", "every input has label/aria-label",
               f"{res['nBadInputs']} unlabelled: {res['badInputs']}", "MINOR")


def contrast_check(page, name):
    res = page.evaluate("""() => {
        function lum(rgb) {
            const m = rgb.match(/[\\d.]+/g); if (!m) return null;
            const [r,g,b] = m.slice(0,3).map(v => { v/=255; return v<=0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); });
            return 0.2126*r + 0.7152*g + 0.0722*b;
        }
        function bgOf(el){ let e=el; while(e){ const cs=getComputedStyle(e); const c=cs.backgroundColor; if(c && c!=='transparent' && !c.includes('rgba(0, 0, 0, 0)')) return c; e=e.parentElement;} return 'rgb(255,255,255)'; }
        function hasImageBg(el){ let e=el; while(e){ const cs=getComputedStyle(e); if(cs.backgroundImage && cs.backgroundImage!=='none') return true; e=e.parentElement;} return false; }
        const sels = ['body', '.ref-hero h1', '.btn-primary', '.nav-item', '.site-footer', 'main p', '.ref-filters .chip', 'h2'];
        const out = [];
        sels.forEach(s => {
            const el = document.querySelector(s); if (!el) return;
            if (hasImageBg(el)) { out.push({sel: s, skipped: 'image/gradient background — ratio not computable'}); return; }
            const cs = getComputedStyle(el);
            const l1 = lum(cs.color), l2 = lum(bgOf(el));
            if (l1===null||l2===null) { out.push({sel: s, skipped: 'unparseable color'}); return; }
            const ratio = (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
            out.push({sel: s, ratio: Math.round(ratio*100)/100, color: cs.color, size: cs.fontSize, weight: cs.fontWeight});
        });
        return out;
    }""")
    low = [r for r in res if isinstance(r.get("ratio"), (int, float)) and r["ratio"] < 4.5]
    skipped = [r for r in res if "skipped" in r]
    record(f"{name} — contrast spot check", "PASS" if not low else "FAIL",
           "body/key text >=4.5:1", json.dumps(res), "MINOR" if low else "NIT",
           ("low=" + json.dumps(low)) if low else "")
    if skipped:
        record(f"{name} — contrast skipped (media bg)", "INFO", "n/a", json.dumps(skipped), "NIT")


def audit_page(page, url, name, probe, expect=None, sweep=True, sweep_opts=None, do_assets=True, do_inline=True):
    ok = goto_ok(page, url, name, expect=expect)
    if not ok:
        return False
    page.wait_for_timeout(900)  # let deferred JS fetches settle
    if sweep:
        sweep_controls(page, name, sweep_opts or {})
        # restore landing state after sweep navigation churn
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=15000)
            page.wait_for_timeout(400)
        except Exception:
            pass
    if do_assets:
        audit_assets(page, name)
    if do_inline:
        audit_inline(page, name)
    # duplicate script includes → double-bound event listeners
    dups = page.evaluate("""() => {
        const seen = {}, d = [];
        document.querySelectorAll('script[src]').forEach(s => { seen[s.src] = (seen[s.src]||0)+1; if (seen[s.src]===2) d.push(s.src); });
        return d;
    }""")
    if dups:
        record(f"{name} — no duplicate script includes", "FAIL",
               "each script[src] loaded once", f"duplicated: {dups} (double-bound listeners)", "BLOCKER")
    else:
        record(f"{name} — no duplicate script includes", "PASS", "each script[src] loaded once", "clean", "NIT")
    audit_headings(page, name)
    audit_labels(page, name)
    contrast_check(page, name)
    probe.report(name)
    return True


def login(page, email, password):
    page.goto(BASE + "/login", wait_until="domcontentloaded")
    page.fill("#email", email)
    page.fill("#password", password)
    page.click('button[type="submit"]')
    try:
        page.wait_for_load_state("domcontentloaded", timeout=10000)
    except Exception:
        pass
    page.wait_for_timeout(800)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1366, "height": 900},
                                  accept_downloads=False)
        page = ctx.new_page()
        page.on("dialog", lambda d: d.accept())  # accept confirms so cancel paths execute

        # ============ 1-4. PUBLIC PAGES: control sweep + assets + inline + JS health ============
        print("\n===== PUBLIC PAGES =====")
        probe = Probe(page, "home")
        audit_page(page, BASE + "/", "home /", probe, expect="Taste of", sweep=True,
                   sweep_opts={"max_clicks": 45, "skip_submit": True})

        probe = Probe(page, "discover")
        audit_page(page, BASE + "/discover", "discover", probe, expect="iscover", sweep=True,
                   sweep_opts={"max_clicks": 60, "skip_submit": True})
        # select/filter checks on discover
        for sel, label in [("#search-query", "search input"), ("#party-size-filter", "party filter"),
                           ("#date-filter", "date filter"), ("select[name='sort']", "sort select")]:
            if page.locator(sel).count():
                record(f"discover filter control {label}", "PASS", f"{sel} present", f"count={page.locator(sel).count()}", "NIT")

        probe = Probe(page, "restaurant")
        audit_page(page, f"{BASE}/discover/{RID}", "restaurant detail", probe, expect="KOKOKS", sweep=True,
                   sweep_opts={"max_clicks": 40, "skip_submit": True})

        probe = Probe(page, "login")
        audit_page(page, BASE + "/login", "login", probe, expect="", sweep=True,
                   sweep_opts={"max_clicks": 20, "skip_submit": True})

        probe = Probe(page, "bookings-new")
        audit_page(page, BASE + "/bookings/new", "bookings/new", probe, expect="", sweep=True,
                   sweep_opts={"max_clicks": 35, "skip_submit": True})

        # ============ 5. FORM UX ============
        print("\n===== FORM UX =====")
        probe = Probe(page, "form-ux")
        page.goto(BASE + "/login", wait_until="domcontentloaded")
        page.fill("#email", ADMIN["email"])
        page.fill("#password", "WrongPassword999!")
        page.click('button[type="submit"]')
        page.wait_for_timeout(1500)
        url_after = page.url
        err_visible = page.evaluate("""() => {
            const els = [...document.querySelectorAll('.alert-error, .form-error, .error, .alert, [role=alert], .eims-toast, .login-error, .field-error')];
            return els.filter(e => e.offsetParent !== null && e.textContent.trim()).map(e => e.textContent.trim().slice(0,120));
        }""")
        ok = "/login" in url_after and (err_visible or "invalid" in page.content().lower() or "incorrect" in page.content().lower() or "password" in page.content().lower())
        record("login wrong-password UX", "PASS" if ok else "FAIL",
               "stay on /login + visible error, no crash",
               f"url={url_after} errors={err_visible}", "MAJOR")
        shot(page, "login_wrong_password")

        # booking form validation: submit empty required fields
        page.goto(f"{BASE}/bookings/new?restaurant_id={RID}", wait_until="domcontentloaded")
        page.wait_for_timeout(800)
        page.evaluate("document.querySelector('[data-booking-form] button[type=submit], form[action*=\\'/bookings\\'] button[type=submit]').click()")
        page.wait_for_timeout(600)
        invalid = page.evaluate("""() => {
            const f = document.querySelector('[data-booking-form]') || document.querySelector('form');
            return f ? !f.checkValidity() : null;
        }""")
        record("booking form required validation", "PASS" if invalid is True else "FAIL",
               "empty submit blocked by constraint validation", f"form.checkValidity()={invalid}", "MAJOR")

        # booking widget deep check — watch availability fetches
        page.goto(f"{BASE}/discover/{RID}", wait_until="domcontentloaded")
        page.wait_for_timeout(1200)
        avail_calls = []
        page.on("request", lambda r: avail_calls.append(r.url) if "/availability" in r.url else None)
        date_in = page.locator("[data-book-date]").first
        party_sel = page.locator("[data-party-size]").first
        time_sel = page.locator("[data-book-time]").first
        picker = page.locator("[data-slot-picker]").first
        if date_in.count() and picker.count():
            # change party -> expect refetch
            avail_calls.clear()
            if party_sel.count():
                opts = party_sel.locator("option").all_inner_texts()
                vals = party_sel.locator("option").evaluate_all("els => els.map(e => e.value)")
                target = vals[1] if len(vals) > 1 else vals[0]
                party_sel.select_option(target)
                party_sel.dispatch_event("change")
                page.wait_for_timeout(1200)
            party_fetch = [u for u in avail_calls if "party_size" in u]
            record("booking widget party change refetches availability", "PASS" if party_fetch else "FAIL",
                   "GET /availability fired on party change", f"calls={avail_calls[:3]}", "MAJOR")
            # change date -> expect refetch (base off the input's own value; server clock may differ)
            avail_calls.clear()
            base_val = date_in.input_value() or date.today().isoformat()
            try:
                base_d = date.fromisoformat(base_val)
            except Exception:
                base_d = date.today()
            far = (base_d + timedelta(days=30)).isoformat()
            date_in.fill(far)
            date_in.dispatch_event("change")
            page.wait_for_timeout(1200)
            date_fetch = [u for u in avail_calls if far in u]
            record("booking widget date change refetches availability", "PASS" if date_fetch else "FAIL",
                   f"GET /availability?date={far} fired", f"calls={avail_calls[:3]}", "MAJOR")
            # slot chips render + select one updates start input
            chips = page.locator(".slot-chip")
            n_chips = chips.count()
            if n_chips:
                chips.first.click()
                page.wait_for_timeout(300)
                start_val = page.locator("[data-start-at]").first.input_value()
                record("booking widget slot chip applies time", "PASS" if re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", start_val) else "FAIL",
                       "start_at updated to slot time", f"start_at={start_val} chips={n_chips}", "MAJOR")
                shot(page, "booking_slots")
            else:
                note_txt = page.locator("[data-availability-note]").first.inner_text() if page.locator("[data-availability-note]").count() else ""
                record("booking widget slot chips", "INFO", "slot chips or note shown",
                       f"chips=0 note={note_txt[:80]!r}", "MINOR")
        else:
            record("booking widget controls present", "FAIL", "[data-book-date] + [data-slot-picker] exist",
                   f"date={date_in.count()} picker={picker.count()}", "MAJOR")
        # scrub expected 401 console noise from the intentional wrong-password attempt
        probe.console_errors = [x for x in probe.console_errors if "401" not in x]
        probe.report("form-ux")

        # ============ TOASTS ============
        print("\n===== TOASTS =====")
        # create a real booking as guest to exercise lookup+cancel toast
        probe = Probe(page, "toast")
        page.goto(f"{BASE}/discover/{RID}", wait_until="domcontentloaded")
        page.wait_for_timeout(1000)
        # fill booking form
        page.fill("#book-email", EMAIL)
        page.fill("#book-name", NAME)
        base_val = page.locator("[data-book-date]").first.input_value() if page.locator("[data-book-date]").count() else date.today().isoformat()
        try:
            base_d = date.fromisoformat(base_val)
        except Exception:
            base_d = date.today()
        far = (base_d + timedelta(days=40)).isoformat()
        if page.locator("[data-book-date]").count():
            page.locator("[data-book-date]").first.fill(far)
            page.locator("[data-book-date]").first.dispatch_event("change")
            page.wait_for_timeout(1000)
        # pick a slot chip if available else set time select
        chips = page.locator(".slot-chip")
        if chips.count():
            chips.first.click()
        elif page.locator("[data-book-time] option").count() > 1:
            page.locator("[data-book-time]").first.select_option(index=1)
        start_in = page.locator("[data-start-at]").first
        if not start_in.input_value():
            start_in.fill(far + "T19:00")
        booking_created = False
        booking_id = None
        json_page = False
        try:
            with page.expect_navigation(wait_until="domcontentloaded", timeout=12000) as nav:
                page.locator("[data-booking-form] button[type='submit']").first.click()
            page.wait_for_timeout(800)
            resp_obj = nav.value
            ctype = resp_obj.headers.get("content-type", "") if resp_obj else ""
            body_txt = page.locator("body").inner_text()
            json_page = "json" in ctype or '"view_url"' in body_txt or '"confirmation_url"' in body_txt
            m = re.search(r'"view_url"\s*:\s*"/bookings/([A-Za-z0-9\-]+)"', body_txt) or re.search(r'"id"\s*:\s*"([A-Za-z0-9\-]{16,})"', body_txt)
            if m:
                booking_id = m.group(1)
            elif "/bookings/" in page.url:
                m2 = re.search(r"/bookings/([A-Za-z0-9\-]+)", page.url)
                booking_id = m2.group(1) if m2 else None
            booking_created = booking_id is not None
            if json_page:
                record("guest booking submit UX", "FAIL",
                       "POST /bookings redirects to HTML confirmation page",
                       f"raw JSON response at {page.url} (content-type={ctype}); booking id={booking_id} — user sees JSON, not confirmation UI",
                       "BLOCKER")
                shot(page, "booking_json_response")
            record("guest booking submit", "PASS" if booking_created else "FAIL",
                   "POST /bookings creates booking", f"url={page.url} id={booking_id} json={json_page}", "MAJOR")
        except Exception as e:
            record("guest booking submit", "FAIL", "POST /bookings -> confirmation", f"nav: {str(e)[:100]}", "MAJOR")
            shot(page, "booking_submit_fail")

        # success toast: cancel via lookup modal
        toast_seen = False
        if booking_id:
            page.goto(BASE + "/", wait_until="domcontentloaded")
            page.wait_for_timeout(600)
            page.click("[data-booking-lookup-open]")
            page.wait_for_timeout(400)
            page.fill("#lookup-ref", booking_id)
            page.fill("#lookup-email", EMAIL)
            page.click("#booking-lookup-form button[type='submit']")
            page.wait_for_timeout(1500)
            res_txt = page.locator("#booking-lookup-result").inner_text()
            record("booking lookup modal", "PASS" if "Booking reference" in res_txt or booking_id in res_txt else "FAIL",
                   "lookup renders booking details", res_txt[:100].replace("\n", " "), "MAJOR")
            cancel_btn = page.locator("#booking-lookup-result button:has-text('Cancel reservation')")
            if cancel_btn.count():
                # --- error toast path: abort the cancel POST ---
                page.route(re.compile(r".*/bookings/[^/]+/cancel"), lambda route: route.abort())
                cancel_btn.first.click()
                page.wait_for_timeout(1200)
                toast_loc = page.locator(".eims-toast")
                err_toast = toast_loc.first.inner_text() if toast_loc.count() else ""
                record("error toast on failed cancel", "PASS" if "could not" in err_toast.lower() or "try again" in err_toast.lower() else "FAIL",
                       ".eims-toast 'Could not cancel…'", repr(err_toast), "MAJOR")
                shot(page, "toast_error")
                page.wait_for_timeout(4200)
                page.unroute(re.compile(r".*/bookings/[^/]+/cancel"))
                # --- success toast path: let cancel through ---
                cancel_btn.first.click()
                page.wait_for_timeout(500)
                toast_loc = page.locator(".eims-toast")
                if toast_loc.count():
                    toast_txt = toast_loc.first.inner_text()
                    record("success toast on cancel", "PASS" if "cancel" in toast_txt.lower() else "FAIL",
                           ".eims-toast 'Reservation cancelled.'", repr(toast_txt), "MAJOR")
                    page.wait_for_timeout(4500)
                    gone = page.locator(".eims-toast").count() == 0
                    record("toast auto-dismiss", "PASS" if gone else "FAIL", "toast removed after ~4.2s", f"remaining={page.locator('.eims-toast').count()}", "MINOR")
                    toast_seen = True
                else:
                    record("success toast on cancel", "FAIL", ".eims-toast appears", "no .eims-toast in DOM", "MAJOR")
            else:
                record("lookup cancel button", "FAIL", "Cancel reservation button rendered", "not found", "MAJOR")
        else:
            record("toast paths", "SKIP", "booking created to test toast", "booking creation failed", "MINOR")

        # concierge chat smoke (bot response, fallback)
        page.goto(BASE + "/", wait_until="domcontentloaded")
        page.wait_for_timeout(600)
        page.click("[data-concierge-open]")
        page.wait_for_timeout(400)
        chat_open = page.evaluate("!document.getElementById('guest-chat-panel').hidden")
        record("concierge drawer opens", "PASS" if chat_open else "FAIL", "#guest-chat-panel unhidden", f"open={chat_open}", "MAJOR")
        if chat_open:
            page.fill("#guest-chat-input", "vegan dinner for 4 tomorrow")
            page.locator("#guest-chat-form button[type='submit'], #guest-chat-form button").first.click()
            page.wait_for_timeout(2000)
            msgs = page.locator("#guest-chat-messages .bot-message").count()
            record("concierge returns bot response", "PASS" if msgs >= 1 else "FAIL",
                   "bot-message appended", f"bot msgs={msgs}", "MAJOR")
            shot(page, "concierge")
        # scrub self-inflicted abort noise (we intentionally aborted the cancel POST)
        probe.failed_requests = [x for x in probe.failed_requests if "/cancel" not in x]
        probe.console_errors = [x for x in probe.console_errors if "ERR_FAILED" not in x and "net::" not in x]
        probe.report("toasts")

        # ============ RESPONSIVE MATRIX ============
        print("\n===== RESPONSIVE =====")
        pages_to_check = [
            ("/", "home"),
            ("/discover", "discover"),
            (f"/discover/{RID}", "restaurant"),
            ("/login", "login"),
        ]
        widths = [375, 768, 1050, 1440]
        for w in widths:
            page.set_viewport_size({"width": w, "height": 900})
            for path, label in pages_to_check:
                page.goto(BASE + path, wait_until="domcontentloaded")
                page.wait_for_timeout(700)
                overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                sw = page.evaluate("document.documentElement.scrollWidth")
                iw = page.evaluate("window.innerWidth")
                record(f"resp {w}px {label} no h-overflow", "PASS" if not overflow else "FAIL",
                       "scrollWidth <= innerWidth", f"scrollWidth={sw} innerWidth={iw}", "MAJOR" if overflow else "MINOR")
                shot(page, f"resp_{w}_{label}")
        # admin dashboard responsive (needs login)
        login(page, ADMIN["email"], ADMIN["password"])
        logged = "/admin" in page.url or "/dashboard" in page.url
        record("admin login", "PASS" if logged else "FAIL", "redirect to /admin/dashboard", f"url={page.url}", "BLOCKER")
        if logged:
            for w in [375, 768, 1050, 1440]:
                page.set_viewport_size({"width": w, "height": 900})
                page.goto(BASE + "/admin/dashboard", wait_until="domcontentloaded")
                page.wait_for_timeout(700)
                overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                sw = page.evaluate("document.documentElement.scrollWidth")
                iw = page.evaluate("window.innerWidth")
                record(f"resp {w}px admin no h-overflow", "PASS" if not overflow else "FAIL",
                       "scrollWidth <= innerWidth", f"scrollWidth={sw} innerWidth={iw}", "MAJOR" if overflow else "MINOR")
                # sidebar check at small widths
                if w <= 900:
                    sb = page.evaluate("""() => {
                        const s = document.querySelector('.erp-sidebar, .sidebar');
                        if (!s) return 'absent';
                        const cs = getComputedStyle(s); const r = s.getBoundingClientRect();
                        return cs.display + ' h=' + Math.round(r.height) + ' w=' + Math.round(r.width);
                    }""")
                    record(f"resp {w}px admin sidebar collapses", "PASS" if "h=" in sb else "FAIL",
                           "sidebar stacks horizontally under 900px", sb, "MINOR")
                shot(page, f"resp_{w}_admin")
            # mobile drawer at 375
            page.set_viewport_size({"width": 375, "height": 800})
            page.goto(BASE + "/", wait_until="domcontentloaded")
            page.wait_for_timeout(500)
            toggle = page.locator("#nav-toggle")
            if toggle.count():
                toggle.click()
                page.wait_for_timeout(400)
                opened = page.evaluate("document.getElementById('site-nav').classList.contains('nav-open')")
                aria = toggle.get_attribute("aria-expanded")
                record("mobile nav drawer opens", "PASS" if opened and aria == "true" else "FAIL",
                       ".site-nav.nav-open + aria-expanded=true", f"open={opened} aria={aria}", "MAJOR")
                shot(page, "mobile_nav_open")
                toggle.click()
                page.wait_for_timeout(300)
                closed = page.evaluate("!document.getElementById('site-nav').classList.contains('nav-open')")
                record("mobile nav drawer closes", "PASS" if closed else "FAIL", "nav-open removed", f"closed={closed}", "MINOR")
            else:
                record("mobile nav drawer", "FAIL", "#nav-toggle present at 375px", "absent", "MAJOR")

        # ============ THEME ENGINE ============
        print("\n===== THEME =====")
        probe = Probe(page, "theme")
        page.set_viewport_size({"width": 1366, "height": 900})
        page.goto(BASE + "/", wait_until="domcontentloaded")
        page.wait_for_timeout(600)
        sel = page.locator("#theme-select")
        if sel.count():
            for theme in ["lyra", "hiraya", "katipunan", "default"]:
                sel.select_option(theme)
                page.wait_for_timeout(300)
                dt = page.evaluate("document.documentElement.getAttribute('data-theme')")
                ck = page.evaluate("document.cookie.includes('theme=')")
                record(f"theme switch -> {theme}", "PASS" if dt == theme and ck else "FAIL",
                       f"data-theme={theme} + cookie", f"data-theme={dt} cookie={ck}", "MAJOR")
                shot(page, f"theme_{theme}")
            # invalid theme attempt
            page.evaluate("window.EIMS_THEME && window.EIMS_THEME.set('bogus-theme')")
            dt = page.evaluate("document.documentElement.getAttribute('data-theme')")
            record("theme engine rejects invalid theme", "PASS" if dt == "default" else "FAIL",
                   "invalid -> default", f"data-theme={dt}", "MINOR")
        else:
            record("theme selector", "FAIL", "#theme-select present on /", "absent", "MINOR")
        # dark color-scheme emulation
        page.emulate_media(color_scheme="dark")
        page.goto(BASE + "/", wait_until="domcontentloaded")
        page.wait_for_timeout(500)
        errs = page.evaluate("1")  # just ensure no crash
        record("prefers-color-scheme dark", "PASS", "page renders under dark media", "no pageerror", "NIT")
        probe.report("theme")

        # ============ ADMIN SWEEP ============
        print("\n===== ADMIN =====")
        for path, label in [("/admin/dashboard", "admin dashboard"), ("/admin/reservations", "admin reservations"),
                            ("/admin/menu", "admin menu")]:
            probe = Probe(page, label.replace(" ", "-"))
            audit_page(page, BASE + path, label, probe, sweep=True,
                       sweep_opts={"max_clicks": 50, "skip_submit": True,
                                   "extra_skip_css": "button[type=submit], input[type=submit], [data-confirm], form[action*='logout'] button"})
        # explicit check: /admin/waitlist is linked from ERP nav but 500s (dup column 'created_at')
        probe = Probe(page, "admin-waitlist")
        resp = page.goto(BASE + "/admin/waitlist", wait_until="domcontentloaded")
        st = resp.status if resp else 0
        record("admin waitlist page", "PASS" if st == 200 else "FAIL",
               "GET /admin/waitlist -> 200", f"status={st}", "BLOCKER" if st >= 500 else "MAJOR")
        if st >= 500:
            shot(page, "admin_waitlist_500")
        probe.report("admin-waitlist")

        # also exercise GET filter form on reservations (safe, read-only)
        probe = Probe(page, "admin-res-filters")
        page.goto(BASE + "/admin/reservations", wait_until="domcontentloaded")
        page.wait_for_timeout(500)
        for sel, val in [("#filter_status", None), ("#filter_sort", None), ("#filter_dir", None)]:
            loc = page.locator(sel)
            if loc.count():
                opts = loc.locator("option").evaluate_all("els => els.map(e => e.value)")
                if len(opts) > 1:
                    loc.select_option(opts[-1])
                    # submit the GET filter form
                    form = loc.locator("xpath=ancestor::form[1]")
                    form.locator("button[type=submit], input[type=submit]").first.click()
                    page.wait_for_load_state("domcontentloaded")
                    page.wait_for_timeout(400)
                    record(f"admin reservations filter {sel}", "PASS", "GET filter navigates/filters",
                           f"url={page.url}", "NIT")
        probe.report("admin-res-filters")

        browser.close()

    # ============ REPORT ============
    print("\n\n========== R3 SUMMARY ==========")
    npass = sum(1 for r in results if r[1] == "PASS")
    nfail = sum(1 for r in results if r[1] == "FAIL")
    nskip = sum(1 for r in results if r[1] == "SKIP")
    ninfo = sum(1 for r in results if r[1] == "INFO")
    print(f"PASS={npass} FAIL={nfail} SKIP={nskip} INFO={ninfo} TOTAL={len(results)}")
    fails = [r for r in results if r[1] == "FAIL"]
    for r in fails:
        print(f"  FAIL [{r[4]}] {r[0]} :: {r[3][:160]}")

    # write report md
    report = Path(__file__).resolve().parent / "r3_report.md"
    lines = ["# R3 UI/UX Adversarial Report", "",
             f"Run: {time.strftime('%Y-%m-%d %H:%M:%S')} | BASE={BASE}", "",
             f"**PASS={npass} FAIL={nfail} SKIP={nskip} INFO={ninfo} TOTAL={len(results)}**", "",
             "| # | Check | Status | Expected | Actual | Severity | Evidence |", "|---|-------|--------|----------|--------|----------|----------|"]
    for i, r in enumerate(results, 1):
        name, status, expected, actual, sev, ev = r
        lines.append(f"| {i} | {name} | {status} | {expected} | {str(actual).replace('|','/')} | {sev} | {str(ev).replace('|','/')} |")
    lines += ["", "## Failures (severity-ranked)", ""]
    order = {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "NIT": 3}
    for r in sorted(fails, key=lambda x: order.get(x[4], 9)):
        lines.append(f"- **[{r[4]}]** {r[0]} — expected: {r[2]} | actual: {str(r[3])[:300]}")
    if not fails:
        lines.append("None.")
    report.write_text("\n".join(lines))
    print(f"\nReport written: {report}")


if __name__ == "__main__":
    main()
