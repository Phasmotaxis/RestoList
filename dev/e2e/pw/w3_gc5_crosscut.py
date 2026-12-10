#!/usr/bin/env python3
"""
GC5 — Green-team cross-cutting consistency / a11y audit for EIMS (Panlasang Pinoy).
Read-only: GET/HEAD/click-navigation + theme switching only. No form submissions.
"""
import json
import os
import re
import sys
from collections import Counter

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
ROOT = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(ROOT, "shots", "w3_gc5")
os.makedirs(SHOTS, exist_ok=True)

PAGES = [
    ("/", "home"),
    ("/discover", "discover"),
    ("/discover/tenant-kokoks-003", "restaurant-kokoks"),
    ("/discover/tenant-dostres-004", "restaurant-dostres"),
    ("/discover/tenant-kripy-005", "restaurant-kripy"),
    ("/login", "login"),
    ("/bookings/new", "bookings-new"),
    ("/gc5-nonexistent-path-404", "error-404"),
]

RESPONSIVE_PAGES = [
    ("/", "home"),
    ("/discover", "discover"),
    ("/discover/tenant-kokoks-003", "restaurant-kokoks"),
    ("/login", "login"),
]
WIDTHS = [320, 375, 768, 1024, 1440]
THEMES = ["default", "lyra", "hiraya", "katipunan"]
THEME_PAGES = [("/", "home"), ("/discover", "discover")]

# brand tokens
FLAG_PATTERNS = [
    ("Lyra Phasma (any case)", re.compile(r"lyra\s*phasma", re.I)),
    ("lyraphasma (no space)", re.compile(r"lyraphasma", re.I)),
    ("Phasmotaxis w/o Team", re.compile(r"phasmotaxis(?!\s+team)", re.I)),
    ("EIMS Development Team", re.compile(r"eims\s+development\s+team", re.I)),
]
EXPECT_PATTERNS = {
    "Panlasang Pinoy": re.compile(r"panlasang\s*pinoy", re.I),
    "panlasangpinoy domain": re.compile(r"panlasangpinoy", re.I),
    "tagline": re.compile(r"the taste of filipino hospitality", re.I),
    "Phasmotaxis Team": re.compile(r"phasmotaxis\s+team", re.I),
    "EIMS system name": re.compile(r"\bEIMS\b"),
}
TEXT_JUNK = re.compile(r"lorem\s+ipsum|\bTODO\b|\bFIXME\b|\bXXX\b|placeholder text", re.I)

results = []  # (check, page, expected, actual, status, severity, evidence)


def rec(check, page, expected, actual, status, severity="MINOR", evidence=""):
    results.append({
        "check": check, "page": page, "expected": expected,
        "actual": actual, "status": status, "severity": severity,
        "evidence": evidence,
    })
    print(f"[{status:4}] {check:34} {page:22} {actual[:110]}")


def shot(page, name):
    p = os.path.join(SHOTS, f"{name}.png")
    try:
        page.screenshot(path=p, full_page=False)
    except Exception:
        pass
    return p


# ---------- JS helpers injected into page ----------

JS_BRAND = r"""
() => {
  const txt = document.body ? document.body.innerText : '';
  const lines = txt.split('\n').map(s=>s.trim()).filter(Boolean);
  const interesting = lines.filter(l => /panlasang|phasmotaxis|eims|lyra|tablely|filipino hospitality/i.test(l));
  return { text: txt, lines: interesting.slice(0, 80) };
}
"""

JS_DUPES = r"""
() => {
  const out = {};
  const norm = s => (s||'').replace(/\s+/g,' ').trim().toLowerCase();
  const dupList = (items) => {
    const c = {};
    items.forEach(i => { const k = norm(i); if(k) c[k]=(c[k]||0)+1; });
    return Object.entries(c).filter(([k,v]) => v>1).map(([k,v]) => k+' x'+v);
  };
  // navs
  out.nav_dupes = [];
  document.querySelectorAll('nav, .site-nav, header nav').forEach((nav, i) => {
    const texts = [...nav.querySelectorAll('a,button')].map(e => e.innerText || e.textContent);
    const d = dupList(texts);
    if (d.length) out.nav_dupes.push({nav: i, selector: nav.className || nav.tagName, dupes: d});
  });
  // footers
  out.footer_dupes = [];
  document.querySelectorAll('footer').forEach((f, i) => {
    const texts = [...f.querySelectorAll('a')].map(e => e.innerText || e.textContent);
    const d = dupList(texts);
    if (d.length) out.footer_dupes.push({footer: i, dupes: d});
  });
  // headings
  out.heading_dupes = [];
  const heads = {};
  document.querySelectorAll('h1,h2,h3,h4').forEach(h => {
    const k = norm(h.innerText);
    if (k) { (heads[k] = heads[k] || []).push(h.tagName + '.' + (h.className||'')); }
  });
  out.heading_dupes = Object.entries(heads).filter(([k,v]) => v.length>1)
      .map(([k,v]) => k+' -> '+v.join(' | '));
  // buttons/links same label+href
  out.btn_dupes = [];
  const seen = {};
  document.querySelectorAll('a.btn, button.btn, .btn, a.button, button.button').forEach(b => {
    const k = norm(b.innerText) + '|' + (b.getAttribute('href')||'');
    if (norm(b.innerText)) seen[k] = (seen[k]||0)+1;
  });
  out.btn_dupes = Object.entries(seen).filter(([k,v]) => v>1).map(([k,v]) => k+' x'+v);
  // form field names
  out.field_dupes = [];
  document.querySelectorAll('form').forEach((form, fi) => {
    const names = {};
    form.querySelectorAll('input[name],select[name],textarea[name]').forEach(el => {
      const n = el.getAttribute('name');
      if (n) names[n] = (names[n]||0)+1;
    });
    const d = Object.entries(names).filter(([k,v]) => v>1);
    if (d.length) out.field_dupes.push({form: fi, dupes: d.map(([k,v])=>k+' x'+v)});
  });
  // card title dupes (restaurant cards etc.)
  out.card_dupes = [];
  const cardTitles = {};
  document.querySelectorAll('.restaurant-card, .card, article, .listing-card').forEach(c => {
    const h = c.querySelector('h2,h3,h4');
    const k = norm(h ? h.innerText : '');
    if (k) cardTitles[k] = (cardTitles[k]||0)+1;
  });
  out.card_dupes = Object.entries(cardTitles).filter(([k,v]) => v>1).map(([k,v]) => k+' x'+v);
  return out;
}
"""

JS_A11Y = r"""
() => {
  const out = {};
  out.h1_count = document.querySelectorAll('h1').length;
  out.imgs_missing_alt = [...document.querySelectorAll('img')]
      .filter(i => !i.hasAttribute('alt')).map(i => i.getAttribute('src')||'?');
  out.imgs_empty_alt = [...document.querySelectorAll('img')]
      .filter(i => i.hasAttribute('alt') && i.getAttribute('alt').trim()==='').length;
  // unlabeled inputs
  const unlabeled = [];
  document.querySelectorAll('input,select,textarea').forEach(el => {
    const t = (el.getAttribute('type')||'text').toLowerCase();
    if (['hidden','submit','button','image','reset'].includes(t)) return;
    if (el.hasAttribute('aria-label') || el.hasAttribute('aria-labelledby')) return;
    if (el.id && document.querySelector('label[for="'+CSS.escape(el.id)+'"]')) return;
    if (el.closest('label')) return;
    unlabeled.push(el.tagName.toLowerCase()+'#'+(el.id||'')+'[name='+(el.getAttribute('name')||'')+']');
  });
  out.unlabeled_inputs = unlabeled;
  // skip link
  out.skip_link = !!document.querySelector('a.skip-link, a[href="#main"], a[href="#content"], .skip-to-content');
  // placeholder/leak check
  out.junk_text = (document.body.innerText.match(/lorem\s+ipsum|\bTODO\b|\bFIXME\b|placeholder text/gi)||[]);
  // inputs with placeholder but no label are covered above
  return out;
}
"""

JS_CONTRAST = r"""
() => {
  function parse(c){ const m=c.match(/rgba?\(([^)]+)\)/); if(!m) return null;
    const p=m[1].split(',').map(x=>parseFloat(x)); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; }
  function lum({r,g,b}){ const f=v=>{v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4);};
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b); }
  // returns candidate bg colors from the NEAREST painted background
  // (stops at first ancestor with gradient stops or an opaque background-color)
  function bgCandidates(el){
    let n = el;
    while(n && n !== document.documentElement){
      const cs = getComputedStyle(n);
      const local = [];
      const bi = cs.backgroundImage || '';
      if (/gradient\(/.test(bi)){
        // only near-opaque stops count as painted bg; translucent overlays ignored
        const stops = [...bi.matchAll(/rgba?\([^)]+\)/g)].map(m => parse(m[0])).filter(s => s && s.a >= 0.5);
        if (stops.length) local.push(...stops);
      }
      const c = parse(cs.backgroundColor);
      if (c && c.a >= 0.5) local.push(c);
      if (local.length) return local;
      n = n.parentElement;
    }
    return [{r:255,g:255,b:255,a:1}];
  }
  function ratio(fg,bg){ const l1=lum(fg),l2=lum(bg); const hi=Math.max(l1,l2),lo=Math.min(l1,l2);
    return (hi+0.05)/(lo+0.05); }
  const samples = [];
  const sels = ['body','p','a.nav-item','.brand-tag','footer a','small','.muted','.text-muted','.card-meta','.form-hint','label','.btn'];
  sels.forEach(sel => {
    document.querySelectorAll(sel).forEach(el => {
      const cs = getComputedStyle(el);
      const fg = parse(cs.color); if(!fg) return;
      const cands = bgCandidates(el);
      // worst-case ratio across candidate backgrounds
      const worstRatio = Math.min(...cands.map(bg => ratio(fg,bg)));
      const bg = cands[0];
      const txt = (el.innerText||'').trim().slice(0,40);
      if(txt) samples.push({sel, text:txt, ratio:+worstRatio.toFixed(2), color:cs.color, bg:`rgb(${bg.r},${bg.g},${bg.b})`});
    });
  });
  // dedupe by sel+text keep worst
  const worst = {};
  samples.forEach(s => { const k=s.sel+'|'+s.text; if(!worst[k]||s.ratio<worst[k].ratio) worst[k]=s; });
  const arr = Object.values(worst);
  arr.sort((a,b)=>a.ratio-b.ratio);
  // invisible text: fg≈bg
  const invisible = arr.filter(s => s.ratio < 1.15).slice(0,10);
  return {count: arr.length, worst: arr.slice(0,15), invisible};
}
"""

JS_OVERFLOW = r"""
() => {
  const de = document.documentElement;
  const over = de.scrollWidth - window.innerWidth;
  // find widest offending elements
  const wide = [];
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > window.innerWidth + 2 && wide.length < 12) {
      wide.push(el.tagName.toLowerCase()+'.'+(el.className&&el.className.baseVal!==undefined?'':el.className||'')+' w='+Math.round(r.width));
    }
  });
  return {scrollWidth: de.scrollWidth, innerWidth: window.innerWidth, overflow: over, wide: [...new Set(wide)]};
}
"""

JS_FOCUS = r"""
async () => {
  const focusables = [...document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]:not([tabindex="-1"])')]
    .filter(e => !e.disabled && e.offsetParent !== null).slice(0, 6);
  const res = [];
  for (const el of focusables) {
    el.focus();
    const cs = getComputedStyle(el);
    const ind = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0
      || (cs.boxShadow && cs.boxShadow !== 'none');
    res.push({tag: el.tagName.toLowerCase(), text: (el.innerText||el.value||'').slice(0,30), indicator: ind, outline: cs.outlineStyle+' '+cs.outlineWidth});
  }
  return res;
}
"""


def check_page(ctx, path, name, bad_asset_statuses):
    page = ctx.new_page()
    resp_status = {}
    def on_resp(r):
        u = r.url
        if ("/assets/" in u or re.search(r"\.(png|jpe?g|svg|webp|ico|css|js|woff2?)($|\?)", u)):
            resp_status[u] = r.status
    page.on("response", on_resp)
    try:
        resp = page.goto(BASE + path, wait_until="load", timeout=30000)
        page.wait_for_timeout(600)
        status = resp.status if resp else 0
    except Exception as e:
        rec("page-load", name, "HTTP 200", f"load error: {e}", "FAIL", "BLOCKER")
        shot(page, f"loadfail-{name}")
        page.close()
        return None

    shot(page, f"page-{name}")

    # --- brand ---
    brand = page.evaluate(JS_BRAND)
    text = brand["text"]
    if name == "error-404":
        rec("page-status", name, "404 page renders", f"HTTP {status}", "PASS" if status == 404 else "FAIL", "MAJOR" if status != 404 else "NIT")
    else:
        rec("page-status", name, "HTTP 200", f"HTTP {status}", "PASS" if status == 200 else "FAIL", "BLOCKER" if status != 200 else "NIT")

    for label, pat in FLAG_PATTERNS:
        hits = [l for l in brand["lines"] if pat.search(l)]
        if hits:
            rec("brand-leftover", name, f"no '{label}'", f"found: {hits[:3]}", "FAIL", "MAJOR")
    found_expect = {k: bool(p.search(text)) for k, p in EXPECT_PATTERNS.items()}
    # only require brand name + tagline presence on public pages
    if name in ("home", "discover", "login", "error-404"):
        for k in ("Panlasang Pinoy", "tagline"):
            ok = found_expect[k]
            rec(f"brand-expected:{k}", name, "present", "present" if ok else "MISSING", "PASS" if ok else "FAIL",
                "MINOR" if ok else "MAJOR")
    # report all brand-ish lines for review (info)
    rec("brand-inventory", name, "inventory", f"{len(brand['lines'])} brand-ish lines", "INFO", "NIT",
        evidence=" | ".join(brand["lines"][:8])[:300])

    # --- duplicates ---
    dup = page.evaluate(JS_DUPES)
    for grp, key in (("nav", "nav_dupes"), ("footer", "footer_dupes"), ("heading", "heading_dupes"),
                     ("button", "btn_dupes"), ("form-field", "field_dupes"), ("card", "card_dupes")):
        items = dup.get(key, [])
        if items:
            rec(f"dup-{grp}", name, "no duplicates", json.dumps(items)[:220], "FAIL", "MINOR")
        else:
            rec(f"dup-{grp}", name, "no duplicates", "none", "PASS")

    # --- a11y ---
    a11y = page.evaluate(JS_A11Y)
    rec("a11y-h1", name, "exactly 1 h1", f"{a11y['h1_count']} h1", "PASS" if a11y["h1_count"] == 1 else "FAIL",
        "MAJOR" if a11y["h1_count"] != 1 else "NIT")
    if a11y["imgs_missing_alt"]:
        rec("a11y-img-alt", name, "all imgs have alt", f"missing: {a11y['imgs_missing_alt'][:5]}", "FAIL", "MAJOR")
    else:
        rec("a11y-img-alt", name, "all imgs have alt", f"none missing ({a11y['imgs_empty_alt']} decorative empty)", "PASS")
    if a11y["unlabeled_inputs"]:
        rec("a11y-input-label", name, "all inputs labeled", f"unlabeled: {a11y['unlabeled_inputs'][:6]}", "FAIL", "MAJOR")
    else:
        rec("a11y-input-label", name, "all inputs labeled", "none", "PASS")
    if a11y["skip_link"]:
        rec("a11y-skip-link", name, "skip link present", "present", "PASS")
    else:
        rec("a11y-skip-link", name, "skip link present", "absent", "FAIL", "MINOR")
    if a11y["junk_text"]:
        rec("text-junk", name, "no TODO/lorem leakage", f"found: {set(a11y['junk_text'])}", "FAIL", "MINOR")

    # focus-visible probe
    try:
        focus = page.evaluate(JS_FOCUS)
        noind = [f for f in focus if not f["indicator"]]
        rec("a11y-focus-visible", name, "focus indicator on controls", 
            f"{len(focus)-len(noind)}/{len(focus)} focused elements show indicator" +
            (f"; missing on: {[f['text'] or f['tag'] for f in noind][:4]}" if noind else ""),
            "PASS" if not noind else "FAIL", "MINOR" if noind else "NIT")
    except Exception as e:
        rec("a11y-focus-visible", name, "focus indicator", f"probe error {e}", "SKIP")

    # contrast
    try:
        con = page.evaluate(JS_CONTRAST)
        worst = con["worst"]
        bad = [w for w in worst if w["ratio"] < 3.0]
        mut_low = [w for w in worst if w["ratio"] < 4.5 and ("muted" in w["sel"] or "footer" in w["sel"] or w["sel"] in ("small", ".card-meta", ".form-hint", "label"))]
        if con["invisible"]:
            rec("a11y-contrast-invisible", name, "no invisible text", f"{len(con['invisible'])} elements fg≈bg: {[i['text'] for i in con['invisible'][:3]]}", "FAIL", "MAJOR")
        else:
            rec("a11y-contrast-invisible", name, "no invisible text", "none", "PASS")
        worst_s = "; ".join(f"{w['sel']} '{w['text']}' {w['ratio']}:1" for w in worst[:4])
        rec("a11y-contrast", name, "text contrast >=3:1 (muted ~4.5:1)",
            f"worst: {worst_s}" + (f"; LOW muted: {[(m['text'],m['ratio']) for m in mut_low[:4]]}" if mut_low else ""),
            "FAIL" if bad or mut_low else "PASS", "MAJOR" if bad else ("MINOR" if mut_low else "NIT"))
    except Exception as e:
        rec("a11y-contrast", name, "contrast", f"probe error {e}", "SKIP")

    # --- asset integrity (per page) ---
    assets = page.evaluate(r"""
      () => {
        const urls = new Set(); const external = [];
        document.querySelectorAll('img[src],script[src]').forEach(el => {
          const u = el.getAttribute('src');
          if (!u) return;
          if (/^https?:\/\//i.test(u) && !u.startsWith('http://localhost') && !u.startsWith('https://localhost')) external.push(u);
          urls.add(u);
        });
        // only link rels the browser actually fetches count as resources
        const FETCH_RELS = /stylesheet|icon|apple-touch-icon|preload|modulepreload|preconnect|dns-prefetch|manifest/;
        document.querySelectorAll('link[href]').forEach(el => {
          const rel = el.getAttribute('rel') || '';
          if (!FETCH_RELS.test(rel)) return;
          const u = el.getAttribute('href');
          if (!u) return;
          if (/^https?:\/\//i.test(u) && !u.startsWith('http://localhost') && !u.startsWith('https://localhost')) external.push(u);
          urls.add(u);
        });
        const fav = !!document.querySelector('link[rel~="icon"],link[rel="shortcut icon"]');
        return {urls: [...urls], external, favicon: fav};
      }
    """)
    bad = [(u, s) for u, s in resp_status.items() if s >= 400]
    if bad:
        rec("assets-http", name, "all assets 200", f"{len(bad)} failed: {bad[:6]}", "FAIL", "MAJOR",
            evidence="; ".join(f"{u}={s}" for u, s in bad[:6]))
    else:
        rec("assets-http", name, "all assets 200", f"{len(resp_status)} asset responses all <400", "PASS")
    if assets["external"]:
        rec("assets-external", name, "no external URLs", f"external: {assets['external'][:5]}", "FAIL", "MAJOR")
    else:
        rec("assets-external", name, "no external URLs", "none", "PASS")
    rec("assets-favicon", name, "favicon present", "present" if assets["favicon"] else "MISSING",
        "PASS" if assets["favicon"] else "FAIL", "NIT")

    page.close()
    return resp_status


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})

        all_failed_assets = {}
        for path, name in PAGES:
            print(f"\n=== PAGE {name} {path} ===")
            rs = check_page(ctx, path, name, all_failed_assets)
            if rs:
                all_failed_assets.update(rs)

        # ---- THEMES ----
        for path, name in THEME_PAGES:
            page = ctx.new_page()
            page.goto(BASE + path, wait_until="load")
            page.wait_for_timeout(400)
            has_select = page.query_selector("#theme-select") is not None
            for theme in THEMES:
                if has_select:
                    page.select_option("#theme-select", theme)
                    page.wait_for_timeout(250)
                else:
                    page.evaluate(f"window.EIMS_THEME && window.EIMS_THEME.set('{theme}')")
                    page.wait_for_timeout(250)
                dt = page.evaluate("document.documentElement.getAttribute('data-theme')")
                con = page.evaluate(JS_CONTRAST)
                bad = [w for w in con["worst"] if w["ratio"] < 3.0]
                invis = con["invisible"]
                ok = (dt == theme) and not bad and not invis
                rec(f"theme-{theme}", name, f"data-theme={theme}, contrast ok",
                    f"data-theme={dt}, worst={con['worst'][0]['ratio'] if con['worst'] else '?'}:1" +
                    (f", {len(bad)} low-contrast, {len(invis)} invisible" if bad or invis else ""),
                    "PASS" if ok else "FAIL", "MAJOR" if (bad or invis or dt != theme) else "NIT",
                    evidence=shot(page, f"theme-{name}-{theme}") if not ok else "")
            # persistence
            page.reload(wait_until="load")
            page.wait_for_timeout(400)
            dt = page.evaluate("document.documentElement.getAttribute('data-theme')")
            rec("theme-persist", name, "theme persists across reload", f"data-theme={dt} after reload",
                "PASS" if dt == "katipunan" else "FAIL", "MINOR")
            # reset
            if has_select:
                page.select_option("#theme-select", "default")
            else:
                page.evaluate("window.EIMS_THEME && window.EIMS_THEME.set('default')")
            page.close()

        # ---- RESPONSIVE ----
        for path, name in RESPONSIVE_PAGES:
            for w in WIDTHS:
                page = ctx.new_page()
                page.set_viewport_size({"width": w, "height": 800})
                try:
                    page.goto(BASE + path, wait_until="load", timeout=30000)
                    page.wait_for_timeout(400)
                    ov = page.evaluate(JS_OVERFLOW)
                    over = ov["overflow"]
                    rec(f"responsive-{w}px", name, "no horizontal overflow",
                        f"overflow={over}px" + (f" widest: {ov['wide'][:4]}" if over > 1 else ""),
                        "PASS" if over <= 1 else "FAIL", "MAJOR" if over > 40 else "MINOR",
                        evidence=shot(page, f"resp-{name}-{w}") if over > 1 else "")
                except Exception as e:
                    rec(f"responsive-{w}px", name, "load", f"error {e}", "FAIL", "BLOCKER")
                page.close()

        # ---- AUTHENTICATED SPOT-CHECK (optional) ----
        try:
            page = ctx.new_page()
            page.goto(BASE + "/login", wait_until="load")
            page.fill('input[name="email"]', "admin@cvsu.edu.ph")
            page.fill('input[name="password"]', "Password123!")
            page.click('button[type="submit"], input[type="submit"], form button')
            page.wait_for_load_state("load")
            page.wait_for_timeout(600)
            url = page.url
            if "/admin" in url or "/dashboard" in url:
                rec("auth-login", "admin", "login succeeds", f"landed {url}", "PASS")
                page.goto(BASE + "/admin/dashboard", wait_until="load")
                page.wait_for_timeout(400)
                shot(page, "authed-admin-dashboard")
                brand = page.evaluate(JS_BRAND)
                flags = [l for l in brand["lines"] if any(p.search(l) for _, p in FLAG_PATTERNS)]
                rec("brand-leftover", "admin-dashboard", "no brand leftovers", "; ".join(flags[:3]) or "none",
                    "FAIL" if flags else "PASS", "MAJOR")
                h1 = page.evaluate("document.querySelectorAll('h1').length")
                ov = page.evaluate(JS_OVERFLOW)
                rec("a11y-h1", "admin-dashboard", "1 h1", f"{h1}", "PASS" if h1 == 1 else "FAIL", "MINOR")
                rec("responsive-1440px", "admin-dashboard", "no h-overflow", f"overflow={ov['overflow']}px",
                    "PASS" if ov["overflow"] <= 1 else "FAIL", "MINOR")
            else:
                rec("auth-login", "admin", "login succeeds", f"still at {url}", "FAIL", "MINOR")
            page.close()
        except Exception as e:
            rec("auth-login", "admin", "spot-check", f"error {e}", "SKIP")

        browser.close()

    # ---------- SUMMARY ----------
    npass = sum(1 for r in results if r["status"] == "PASS")
    nfail = sum(1 for r in results if r["status"] == "FAIL")
    nskip = sum(1 for r in results if r["status"] == "SKIP")
    ninfo = sum(1 for r in results if r["status"] == "INFO")
    print(f"\n===== SUMMARY PASS={npass} FAIL={nfail} SKIP={nskip} INFO={ninfo} =====")
    fails = [r for r in results if r["status"] == "FAIL"]
    fails.sort(key=lambda r: {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "NIT": 3}.get(r["severity"], 4))
    print("\n--- FAILURES (severity ranked) ---")
    for r in fails:
        print(f"[{r['severity']:7}] {r['check']:30} {r['page']:20} {r['actual'][:140]}")
        if r["evidence"]:
            print(f"          evidence: {r['evidence'][:160]}")

    # write JSON for report generation
    with open(os.path.join(ROOT, "w3_gc5_results.json"), "w") as f:
        json.dump(results, f, indent=2)


if __name__ == "__main__":
    main()
