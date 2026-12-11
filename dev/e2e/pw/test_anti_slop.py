#!/usr/bin/env python3
"""RED TEAM RT-1 — Anti-slop geometry / visual / security probe (EIMS).

Real-measurement checks (no HTTP-200-only assertions):
  1. Element-level horizontal overflow (scrollWidth <= clientWidth + 1)
  2. Sibling bounding-box collision (getBoundingClientRect overlap)
  3. Button/input group alignment (.form-actions/.portal-tabs/.hero-actions/
     .table-actions/.action-group): tops within 2px when horizontal,
     min-height >= 40px, no clipped text
  4. Full-DOM WCAG contrast (text nodes + form controls) across themes
     default / lyra / hiraya / katipunan on desktop AND mobile
  5. Image integrity (<img> + CSS background-image load; rendered aspect
     ratio within 0.4-2.5 of natural ratio)
  6. Element-vs-viewport horizontal overflow (partially visible elements
     clipped by the viewport edge)
  7. Sortable <th> header anchors styled (no default blue underline)
  8. Concierge "Ask us" widget clears ALL interactive elements on
     mobile/tablet viewports
  9. Restaurant-facing residue strings (w3-, Fe22, stress.*, lorem ipsum)
     and UTC labels (PHT expected) — strict mode on public routes

Plus targeted suspected-defect probes:
  - booking confirmation summary-card overflow (long booking_code/email)
  - confirmation CTA label ("Return to Discovery" vs "Browse Restaurants")
  - /bookings/new missing restaurant <select name="org_id">
  - /customer/dashboard rendering discovery instead of a dashboard
  - /waitlist/{slug} Join/Cancel button misalignment
  - KOKOKS hero image wrong/cropped vs Dos Tres

Run: /tmp/eims-pw-venv/bin/python dev/e2e/pw/test_anti_slop.py
"""

import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
TS = int(time.time())
SHOT_DIR = Path(__file__).resolve().parent / "shots" / "anti_slop"
SHOT_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_JSON = Path(__file__).resolve().parent / "test_anti_slop_results.json"
REPORT_MD = Path(__file__).resolve().parent / "test_anti_slop_report.md"

CUSTOMER = {"email": "customer@cvsu.edu.ph", "password": "Password123!"}
MANAGER = {"email": "manager@cvsu.edu.ph", "password": "Password123!"}
KOKOKS_ADMIN = {"email": "admin@kokoks.ph", "password": "Password123!"}
ADMIN_FALLBACK = {"email": "admin@cvsu.edu.ph", "password": "Password123!"}

RID_KOKOKS = "tenant-kokoks-003"

VIEWPORTS = {
    "desktop": {"width": 1440, "height": 900},
    "tablet": {"width": 768, "height": 1024},
    "mobile": {"width": 390, "height": 844},
}
THEMES = ["default", "lyra", "hiraya", "katipunan"]

results = []          # (check, route, viewport, theme, status, detail)
page_load_count = 0


def record(check, route, viewport, theme, status, detail, shot=None):
    results.append({
        "check": check, "route": route, "viewport": viewport,
        "theme": theme, "status": status, "detail": detail, "shot": shot,
    })
    tag = {"PASS": "PASS", "FAIL": "FAIL", "INFO": "INFO", "SKIP": "SKIP"}.get(status, status)
    print(f"[{tag:4}] {check} | {route} | {viewport} | {theme} :: {str(detail)[:220]}", flush=True)


def safe_shot(page, name):
    try:
        p = SHOT_DIR / f"{name}.png"
        page.screenshot(path=str(p), full_page=False)
        return str(p.relative_to(Path(__file__).resolve().parent))
    except Exception as e:
        return f"shot-failed:{e}"


# ---------------------------------------------------------------------------
# Injected JS probes (run inside the page; return JSON-able dicts)
# ---------------------------------------------------------------------------

JS_OVERFLOW = r"""
() => {
  function describe(el){
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#'+el.id;
    const c = (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) || '';
    const cls = String(c).trim().split(/\s+/).filter(x=>x && !x.startsWith('is-')).slice(0,3).join('.');
    if (cls) s += '.'+cls;
    return s;
  }
  const sel = '.card,.stat-card,.metric-card,.badge,.pill-badge,.status-pill,' +
    '[class*="card"],[class*="metric"],[class*="badge"],table,form,' +
    '.formgroup,.form-actions,.action-group,.portal-tabs,.hero-actions,' +
    '.table-actions,.grid-stats,.booking-form,.ref-section,.panel,.widget';
  const seen = new Set(); const out = []; let skippedScroll = 0;
  document.querySelectorAll(sel).forEach(el => {
    if (seen.has(el)) return; seen.add(el);
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse') return;
    if (parseFloat(cs.opacity) === 0) return;
    if (el.scrollWidth <= el.clientWidth + 1) return;
    const ox = cs.overflowX;
    const path = describe(el);
    const item = {sel: path, sw: el.scrollWidth, cw: el.clientWidth,
                  ox, text: (el.innerText || el.textContent || '').replace(/\s+/g,' ').trim().slice(0,100)};
    if (ox === 'auto' || ox === 'scroll') { skippedScroll++; out.push({...item, scrollable:true}); }
    else out.push({...item, scrollable:false});
  });
  const de = document.documentElement;
  const pageOF = de.scrollWidth > de.clientWidth + 1;
  // also body-level
  const bOF = document.body && document.body.scrollWidth > document.documentElement.clientWidth + 1;
  return {offenders: out, pageOverflow: pageOF || bOF,
          pageSW: Math.max(de.scrollWidth, document.body ? document.body.scrollWidth : 0),
          pageCW: document.documentElement.clientWidth, scrollableCount: skippedScroll};
}
"""

JS_COLLISION = r"""
() => {
  function describe(el){
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#'+el.id;
    const c = (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) || '';
    const cls = String(c).trim().split(/\s+/).filter(x=>x && !x.startsWith('is-')).slice(0,3).join('.');
    if (cls) s += '.'+cls;
    return s;
  }
  function vis(el){
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    const cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && cs.visibility !== 'collapse' && parseFloat(cs.opacity) > 0;
  }
  const candSel = 'button,a.btn,input,select,textarea,.card,.stat-card,[class*="card"],' +
    '.badge,.pill-badge,.menu-item,.restaurant-card,.zone-card,.table-card,' +
    '.portal-tab,.nav a,.site-nav a,.footer-col a,.guest-chat-launch,.cta-bar,.sticky-cta';
  const els = Array.from(document.querySelectorAll(candSel)).filter(vis);
  const rects = els.map(el => ({el, r: el.getBoundingClientRect()}));
  const collisions = [];
  // sibling pairs only
  for (let i = 0; i < rects.length; i++) {
    for (let j = i + 1; j < rects.length; j++) {
      const A = rects[i], B = rects[j];
      if (A.el.parentElement !== B.el.parentElement) continue;
      const csA = getComputedStyle(A.el), csB = getComputedStyle(B.el);
      if (csA.position === 'fixed' || csA.position === 'absolute') continue;
      if (csB.position === 'fixed' || csB.position === 'absolute') continue;
      const ox = Math.min(A.r.right, B.r.right) - Math.max(A.r.left, B.r.left);
      const oy = Math.min(A.r.bottom, B.r.bottom) - Math.max(A.r.top, B.r.top);
      if (ox <= 2 || oy <= 2) continue;
      const area = ox * oy;
      const minA = Math.min(A.r.width * A.r.height, B.r.width * B.r.height);
      if (area >= 25 && area >= 0.10 * minA) {
        collisions.push({a: describe(A.el), b: describe(B.el),
          aText: (A.el.innerText||'').replace(/\s+/g,' ').trim().slice(0,60),
          bText: (B.el.innerText||'').replace(/\s+/g,' ').trim().slice(0,60),
          ox: Math.round(ox*10)/10, oy: Math.round(oy*10)/10, area: Math.round(area)});
      }
    }
  }
  // floating concierge widget vs footer links/CTAs
  const widgetHits = [];
  const widgets = Array.from(document.querySelectorAll('.guest-chat-launch,.guest-chat-panel:not([hidden]),.concierge-fab,[class*="chat-launch"],[class*="concierge"]')).filter(vis);
  const widgetSel = '.guest-chat-launch,.guest-chat-panel,.concierge-fab,[class*="chat-launch"],[class*="concierge"]';
  const targets = Array.from(document.querySelectorAll('footer a, footer button, .site-footer a, .site-footer button, .cta-bar a, .cta-bar button, .sticky-cta a, .sticky-cta button')).filter(el => vis(el) && !el.closest(widgetSel));
  for (const w of widgets) {
    const wr = w.getBoundingClientRect();
    for (const t of targets) {
      const tr = t.getBoundingClientRect();
      const ox = Math.min(wr.right, tr.right) - Math.max(wr.left, tr.left);
      const oy = Math.min(wr.bottom, tr.bottom) - Math.max(wr.top, tr.top);
      if (ox > 2 && oy > 2) {
        widgetHits.push({widget: describe(w), target: describe(t),
          tText: (t.innerText||'').replace(/\s+/g,' ').trim().slice(0,60),
          ox: Math.round(ox), oy: Math.round(oy)});
      }
    }
  }
  return {collisions: collisions.slice(0, 40), collisionCount: collisions.length,
          widgetHits: widgetHits.slice(0, 20), widgetHitCount: widgetHits.length};
}
"""

JS_WIDGET_ONLY = r"""
() => {
  function describe(el){
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#'+el.id;
    const c = (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) || '';
    const cls = String(c).trim().split(/\s+/).filter(x=>x && !x.startsWith('is-')).slice(0,3).join('.');
    if (cls) s += '.'+cls;
    return s;
  }
  function vis(el){
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    const cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && cs.visibility !== 'collapse' && parseFloat(cs.opacity) > 0;
  }
  const widgets = Array.from(document.querySelectorAll('.guest-chat-launch,.guest-chat-panel:not([hidden]),.concierge-fab,[class*="chat-launch"],[class*="concierge"]')).filter(vis);
  const widgetSelOnly = '.guest-chat-launch,.guest-chat-panel,.concierge-fab,[class*="chat-launch"],[class*="concierge"]';
  const targets = Array.from(document.querySelectorAll('footer a, footer button, .site-footer a, .site-footer button, .cta-bar a, .cta-bar button, .sticky-cta a, .sticky-cta button, main a.btn-primary, main button.btn-primary')).filter(el => vis(el) && !el.closest(widgetSelOnly));
  const hits = [];
  for (const w of widgets) {
    const wr = w.getBoundingClientRect();
    for (const t of targets) {
      const tr = t.getBoundingClientRect();
      const ox = Math.min(wr.right, tr.right) - Math.max(wr.left, tr.left);
      const oy = Math.min(wr.bottom, tr.bottom) - Math.max(wr.top, tr.top);
      if (ox > 2 && oy > 2) {
        hits.push({widget: describe(w), target: describe(t),
          tText: (t.innerText||'').replace(/\s+/g,' ').trim().slice(0,60),
          ox: Math.round(ox), oy: Math.round(oy)});
      }
    }
  }
  return {hits: hits.slice(0,20), hitCount: hits.length, scrollY: window.scrollY};
}
"""

JS_ALIGN = r"""
() => {
  function describe(el){
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#'+el.id;
    const c = (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) || '';
    const cls = String(c).trim().split(/\s+/).filter(x=>x && !x.startsWith('is-')).slice(0,3).join('.');
    if (cls) s += '.'+cls;
    return s;
  }
  function vis(el){
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    const cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && parseFloat(cs.opacity) > 0;
  }
  const groups = Array.from(document.querySelectorAll(
    '.form-actions,.portal-tabs,.hero-actions,.table-actions,.action-group,.btn-group,.modal-actions,.booking-action-group,.ref-actions'
  )).filter(vis);
  const out = [];
  for (const g of groups) {
    const kids = Array.from(g.children).filter(vis);
    if (kids.length < 2) continue;
    const items = kids.map(k => {
      const r = k.getBoundingClientRect(); const cs = getComputedStyle(k);
      return {el: k, r, cs, h: r.height, top: r.top, left: r.left,
              text: (k.innerText||k.value||'').replace(/\s+/g,' ').trim().slice(0,50)};
    });
    const tops = items.map(i=>i.top);
    const topSpread = Math.max(...tops) - Math.min(...tops);
    const lefts = items.map(i=>i.left);
    const leftSpread = Math.max(...lefts) - Math.min(...lefts);
    const horiz = topSpread <= 6; // roughly same row
    const probs = [];
    if (horiz && topSpread > 2) probs.push(`top misalignment spread=${topSpread.toFixed(1)}px`);
    for (const it of items) {
      const tag = it.el.tagName.toLowerCase();
      const isCtl = ['button','input','select','textarea','a'].includes(tag) || it.el.matches('button,a,input,select,textarea,[role=button]');
      if (isCtl && it.h < 40) probs.push(`${describe(it.el)} height=${it.h.toFixed(1)}px<40`);
      if (it.el.scrollWidth > it.el.clientWidth + 1 && (it.el.clientWidth > 0)) {
        // clipped text
        const clip = csOverflow(it.el);
        if (clip !== 'auto' && clip !== 'scroll') probs.push(`${describe(it.el)} clipped text sw=${it.el.scrollWidth}>cw=${it.el.clientWidth}`);
      }
    }
    if (probs.length) out.push({group: describe(g), kids: items.length, horiz, topSpread: +topSpread.toFixed(1), problems: probs.slice(0,8)});
  }
  function csOverflow(el){ return getComputedStyle(el).overflowX; }
  return {groups: out};
}
"""

JS_CONTRAST = r"""
async () => {
  function parseRGB(str){
    if (!str) return null;
    const m = str.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(',').map(s=>parseFloat(s));
    return {r:p[0], g:p[1], b:p[2], a: p.length>3 ? p[3] : 1};
  }
  function lum(c){
    const f = v => { v/=255; return v<=0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); };
    return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b);
  }
  function ratio(c1, c2){
    const l1=lum(c1), l2=lum(c2);
    const hi=Math.max(l1,l2), lo=Math.min(l1,l2);
    return (hi+0.05)/(lo+0.05);
  }
  function bgComposite(el){
    // walk ancestors collecting bg colors nearest-first; composite farthest->nearest over white
    const layers=[]; let covered=0; let unknown=false; let node=el;
    let guard=0;
    while (node && node.nodeType===1 && guard++<60){
      const cs=getComputedStyle(node);
      const c=parseRGB(cs.backgroundColor);
      if (cs.backgroundImage && cs.backgroundImage!=='none' && covered<0.98) unknown=true;
      if (c && c.a>0){ layers.push(c); covered = 1-(1-covered)*(1-c.a); }
      node=node.parentElement;
    }
    let base={r:255,g:255,b:255};
    for(let i=layers.length-1;i>=0;i--){
      const c=layers[i];
      base={r:c.r*c.a+base.r*(1-c.a), g:c.g*c.a+base.g*(1-c.a), b:c.b*c.a+base.b*(1-c.a)};
    }
    return {bg:base, unknown, alpha:covered};
  }
  function vis(el){
    const r=el.getBoundingClientRect();
    if(r.width<1||r.height<1) return false;
    const cs=getComputedStyle(el);
    return cs.display!=='none'&&cs.visibility!=='hidden'&&cs.visibility!=='collapse'&&parseFloat(cs.opacity)>0;
  }
  function describe(el){
    let s=el.tagName.toLowerCase();
    if(el.id)s+='#'+el.id;
    const c=(el.className&&el.className.baseVal!==undefined?el.className.baseVal:el.className)||'';
    const cls=String(c).trim().split(/\s+/).filter(x=>x&&!x.startsWith('is-')).slice(0,3).join('.');
    if(cls)s+='.'+cls;
    return s;
  }
  const offenders=[]; let checked=0, skippedUnknown=0, skippedHidden=0;
  const cache=new Map();
  function evalColor(fgStr, el){
    const key=fgStr+'|'+bgKey(el);
    // bgKey cheap: reuse composite per element
    const bg=bgComposite(el);
    if(bg.unknown){skippedUnknown++;return null;}
    const fg=parseRGB(fgStr); if(!fg) {skippedUnknown++; return null;}
    // composite fg over bg if fg has alpha
    const eff={r:fg.r*fg.a+bg.bg.r*(1-fg.a), g:fg.g*fg.a+bg.bg.g*(1-fg.a), b:fg.b*fg.a+bg.bg.b*(1-fg.a)};
    return {fg:eff, bg:bg.bg};
  }
  function bgKey(el){ return el.tagName+'|'+(el.id||'')+'|'+String(el.className||'').slice(0,40); }
  function isLarge(fs, fw){
    const size=parseFloat(fs); const w=parseInt(fw,10)||400;
    return size>=24 || (size>=18.66 && w>=700);
  }
  function testOne(el, text, kind){
    if(!vis(el)){skippedHidden++;return;}
    const cs=getComputedStyle(el);
    const fs=cs.fontSize, fw=cs.fontWeight;
    const comp=evalColor(cs.color, el);
    if(!comp){return;}
    checked++;
    const r=ratio(comp.fg, comp.bg);
    const need=4.5;
    if(r<need){
      offenders.push({kind, sel:describe(el), text:(text||'').replace(/\s+/g,' ').trim().slice(0,60),
        ratio:+r.toFixed(2), need, color:cs.color, bg:`rgb(${Math.round(comp.bg.r)},${Math.round(comp.bg.g)},${Math.round(comp.bg.b)})`,
        fs, fw});
    }
  }
  // text nodes
  const walker=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
    acceptNode(n){
      const t=n.nodeValue; if(!t||!t.trim())return NodeFilter.FILTER_REJECT;
      const p=n.parentElement; if(!p)return NodeFilter.FILTER_REJECT;
      const tag=p.tagName.toLowerCase();
      if(['script','style','noscript','svg','template'].includes(tag))return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    }});
  let n; let count=0;
  while((n=walker.nextNode()) && count<4000){
    count++;
    testOne(n.parentElement, n.nodeValue, 'text');
  }
  // form controls & buttons (their own color vs own bg)
  document.querySelectorAll('input,select,textarea,button,[role=button]').forEach(el=>{
    if(el.type==='hidden')return;
    const cs=getComputedStyle(el);
    testOne(el, el.innerText||el.value||el.placeholder||'', 'control');
  });
  return {offenders: offenders.slice(0,80), offenderCount: offenders.length,
          checked, skippedUnknown, skippedHidden};
}
"""

JS_IMAGES = r"""
async () => {
  function describe(el){
    let s=el.tagName.toLowerCase();
    if(el.id)s+='#'+el.id;
    const c=(el.className&&el.className.baseVal!==undefined?el.className.baseVal:el.className)||'';
    const cls=String(c).trim().split(/\s+/).filter(x=>x&&!x.startsWith('is-')).slice(0,3).join('.');
    if(cls)s+='.'+cls;
    return s;
  }
  function vis(el){
    const r=el.getBoundingClientRect();
    if(r.width<1||r.height<1)return false;
    const cs=getComputedStyle(el);
    return cs.display!=='none'&&cs.visibility!=='hidden'&&parseFloat(cs.opacity)>0;
  }
  const broken=[], distorted=[], okImgs=[];
  // <img> tags
  const imgs=Array.from(document.querySelectorAll('img')).filter(vis);
  for(const im of imgs){
    const src=im.currentSrc||im.src||'';
    if(!im.complete || !im.naturalWidth){
      broken.push({sel:describe(im), src:src.slice(0,120), reason:'not loaded / naturalWidth=0'});
      continue;
    }
    const r=im.getBoundingClientRect();
    if(r.width<2||r.height<2){broken.push({sel:describe(im),src:src.slice(0,120),reason:'zero rendered size'});continue;}
    const nat=im.naturalWidth/im.naturalHeight;
    const ren=r.width/r.height;
    const ratio=ren/nat;
    const of=getComputedStyle(im).objectFit||'fill';
    if(ratio<0.4||ratio>2.5){
      distorted.push({sel:describe(im),src:src.slice(0,120),nat:`${im.naturalWidth}x${im.naturalHeight}`,
        ren:`${Math.round(r.width)}x${Math.round(r.height)}`,ratio:+ratio.toFixed(2),objectFit:of});
    } else {
      okImgs.push({sel:describe(im),src:src.slice(0,120)});
    }
  }
  // CSS background-images: load check via Image()
  const bgUrls=new Map(); // url -> [describes]
  document.querySelectorAll('body *').forEach(el=>{
    if(!vis(el))return;
    const bi=getComputedStyle(el).backgroundImage;
    if(!bi||bi==='none')return;
    const m=bi.match(/url\(["']?([^"')]+)["']?\)/g)||[];
    for(const u of m){
      const url=u.replace(/^url\(["']?/,'').replace(/["']?\)$/,'');
      if(url.startsWith('data:'))continue;
      if(!bgUrls.has(url))bgUrls.set(url,[]);
      bgUrls.get(url).push(describe(el));
    }
  });
  const bgBroken=[], bgOk=[];
  for(const [url,els] of bgUrls){
    try{
      const im=new Image();
      const loaded=await new Promise(res=>{
        im.onload=()=>res(true); im.onerror=()=>res(false);
        im.src=url; setTimeout(()=>res(im.complete&&im.naturalWidth>0),4000);
      });
      if(loaded&&im.naturalWidth>0) bgOk.push({url:url.slice(0,120),on:els.slice(0,3)});
      else bgBroken.push({url:url.slice(0,120),on:els.slice(0,3),reason:'load failed'});
    }catch(e){bgBroken.push({url:url.slice(0,120),on:els.slice(0,3),reason:String(e)});}
  }
  return {brokenImgs:broken, distortedImgs:distorted, imgCount:imgs.length,
          bgBroken:bgBroken, bgOkCount:bgOk.length, bgCount:bgUrls.size};
}
"""

JS_HERO = r"""
() => {
  function describe(el){
    let s=el.tagName.toLowerCase();
    if(el.id)s+='#'+el.id;
    const c=(el.className&&el.className.baseVal!==undefined?el.className.baseVal:el.className)||'';
    const cls=String(c).trim().split(/\s+/).slice(0,3).join('.');
    if(cls)s+='.'+cls;
    return s;
  }
  const heroes=Array.from(document.querySelectorAll(
    '.hero img,.hero-banner img,[class*="hero"] img,.restaurant-hero img,.cover-img,.page-hero img,.ref-hero img,img[class*="hero"],section[class*="hero"] img'
  ));
  const out=[];
  for(const im of heroes){
    const r=im.getBoundingClientRect();
    if(r.width<2)return out;
    const cs=getComputedStyle(im);
    if(cs.display==='none'||cs.visibility==='hidden')continue;
    out.push({sel:describe(im),src:(im.currentSrc||im.src||'').slice(0,160),
      natural:im.naturalWidth+'x'+im.naturalHeight,
      rendered:Math.round(r.width)+'x'+Math.round(r.height),
      objectFit:cs.objectFit,objectPosition:cs.objectPosition});
  }
  // fallback: first large visible img on page
  if(!out.length){
    const imgs=Array.from(document.querySelectorAll('img')).filter(im=>{
      const r=im.getBoundingClientRect();return r.width>300&&r.height>150&&im.naturalWidth>0;
    });
    for(const im of imgs.slice(0,3)){
      const r=im.getBoundingClientRect();
      out.push({sel:describe(im),src:(im.currentSrc||im.src||'').slice(0,160),
        natural:im.naturalWidth+'x'+im.naturalHeight,
        rendered:Math.round(r.width)+'x'+Math.round(r.height),
        objectFit:getComputedStyle(im).objectFit,objectPosition:getComputedStyle(im).objectPosition,fallback:true});
    }
  }
  return out;
}
"""

JS_SPECIFIC = r"""
() => {
  const res = {};
  // booking confirmation CTA label
  const cta = document.querySelector('.action-group a.btn-primary, .action-group a[href*="/restaurants"], a.btn-primary');
  res.ctaText = cta ? (cta.innerText||'').replace(/\s+/g,' ').trim() : null;
  res.ctaHref = cta ? cta.getAttribute('href') : null;
  // stat cards overflow detail
  const cards = Array.from(document.querySelectorAll('.stat-card,[class*="stat-card"],.grid-stats > *'));
  res.statCards = cards.map(c=>{
    const r=c.getBoundingClientRect();
    return {sel:c.tagName.toLowerCase()+'.'+String(c.className||'').split(' ')[0],
      sw:c.scrollWidth, cw:c.clientWidth, text:(c.innerText||'').replace(/\s+/g,' ').trim().slice(0,80)};
  });
  // booking code element
  const code = document.querySelector('code.stat-number, code, [class*="booking-code"], [class*="reference"]');
  res.bookingCode = code ? {text:(code.innerText||'').trim().slice(0,80), sw:code.scrollWidth, cw:code.clientWidth} : null;
  // restaurant select on booking form
  res.orgSelects = document.querySelectorAll('select[name="org_id"],select[name="restaurant_id"]').length;
  res.hiddenRestaurant = (()=>{const h=document.querySelector('input[name="restaurant_id"],input[name="org_id"]');return h?{name:h.name,value:h.value.slice(0,40)}:null;})();
  // customer dashboard markers
  res.discoveryCards = document.querySelectorAll('[class*="restaurant-card"],.restaurant-card,.discover-card,[class*="discover"] article,article[class*="card"]').length;
  res.dashMarkers = Array.from(document.querySelectorAll('h1,h2,.card-header,h3')).map(e=>(e.innerText||'').trim()).filter(t=>/book|reserv|dashboard|account|order|profile|history/i.test(t)).slice(0,10);
  res.bodyHasDiscoveryText = /discover|browse|restaurants/i.test(document.body.innerText.slice(0,3000));
  // waitlist buttons
  const wlBtns = Array.from(document.querySelectorAll('.action-group button,.action-group a,.waitlist-form button,.waitlist-form a,form[action*="waitlist"] button,form[action*="waitlist"] a'));
  res.waitlistButtons = wlBtns.map(b=>{const r=b.getBoundingClientRect();return{tag:b.tagName.toLowerCase(),text:(b.innerText||'').trim().slice(0,40),top:Math.round(r.top),left:Math.round(r.left),h:Math.round(r.height)};});
  return res;
}
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def set_theme(context, theme):
    context.add_cookies([{
        "name": "theme", "value": theme, "url": BASE + "/",
    }])


def login(page, email, pw):
    page.goto(f"{BASE}/login", wait_until="domcontentloaded", timeout=25000)
    if page.locator("#email").count() == 0:
        # Already authenticated: GET /login redirects to a dashboard, so the
        # credential form is absent. Log out, then return to the login form.
        csrf = page.evaluate(
            "() => (document.querySelector('meta[name=csrf-token]')||{}).content || "
            "(document.querySelector('input[name=_csrf]')||{}).value || ''")
        page.request.post(f"{BASE}/logout", form={"_csrf": csrf})
        page.goto(f"{BASE}/login", wait_until="domcontentloaded", timeout=25000)
        page.wait_for_timeout(400)
    page.fill("#email", email)
    page.fill("#password", pw)
    page.click("button[type=submit]")
    try:
        page.wait_for_load_state("domcontentloaded", timeout=15000)
        page.wait_for_timeout(600)
    except Exception:
        pass


JS_DOM_HYGIENE = r"""
({extraPatterns = []} = {}) => {
  const inlineStyles = document.querySelectorAll('[style]').length;
  const styleTags = document.querySelectorAll('style').length;
  const onHandlers = [];
  document.querySelectorAll('*').forEach(el => {
    for (const attr of el.attributes) {
      if (/^on[a-z]+$/i.test(attr.name)) {
        onHandlers.push(`${el.tagName.toLowerCase()}[${attr.name}]`);
      }
    }
  });
  const text = (document.body ? document.body.innerText : '') || '';
  const placeholders = Array.from(document.querySelectorAll('input[placeholder], textarea[placeholder]'))
    .map(el => el.getAttribute('placeholder') || '').join(' ');
  const combined = text + ' ' + placeholders;
  const dollarCurrencyLeaks = combined.match(/\$\d[\d,.]*/g) || [];
  const templateDollarLeaks = combined.match(/\{\$[a-zA-Z_][a-zA-Z0-9_]*/g) || [];
  const spamMatches = [];
  const spamPatterns = [/\blorem ipsum\b/i, /\btest_spam\b/i, /\bXSS-PROBE\b/i, /\be2e-[a-z0-9-]+/i, /\brt2adv-[0-9]+/i, /\bAntiSlop Probe\b/i];
  for (const pat of spamPatterns) {
    const m = combined.match(pat);
    if (m) spamMatches.push(m[0]);
  }
  // strict restaurant-facing residue patterns (passed from Python)
  const residueMatches = [];
  for (const src of extraPatterns) {
    try {
      const re = new RegExp(src, 'i');
      const m = combined.match(re);
      if (m) residueMatches.push(m[0]);
    } catch (e) { /* ignore bad pattern */ }
  }
  // UTC labels where Philippine Time (PHT) is expected on diner-facing pages
  const utcLabels = (combined.match(/\bUTC\b/g) || []).length;
  return {
    inlineStyles,
    styleTags,
    onHandlers: onHandlers.slice(0, 10),
    onHandlerCount: onHandlers.length,
    dollarLeaks: [...dollarCurrencyLeaks, ...templateDollarLeaks].slice(0, 10),
    dollarLeakCount: dollarCurrencyLeaks.length + templateDollarLeaks.length,
    spamMatches: spamMatches.slice(0, 10),
    spamCount: spamMatches.length,
    residueMatches: residueMatches.slice(0, 10),
    residueCount: residueMatches.length,
    utcLabels,
  };
}
"""

# Extra residue patterns enforced only on restaurant-facing (public) routes.
RESIDUE_PATTERNS = [
    r"\bw3-",                 # W3.CSS framework residue
    r"\bFe22\b",              # stale template/asset codename residue
    r"\bstress\.\d+",         # seeded stress-account identifiers
    r"\blorem ipsum\b",       # placeholder copy (also in generic spam)
]

JS_VIEWPORT_OVERFLOW = r"""
() => {
  const vw = document.documentElement.clientWidth;
  const offenders = [];
  const skipSel = 'aside,nav,[class*="sidebar"],[class*="drawer"],[class*="offcanvas"],' +
                  '[class*="off-canvas"],[class*="mobile-menu"],[class*="hamburger"],script,style,template';
  document.querySelectorAll('body *').forEach(el => {
    if (offenders.length >= 25) return;
    if (el.closest(skipSel)) return;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    // only partially visible elements clipped by the viewport edge
    const clippedRight = r.right > vw + 1 && r.left < vw - 1;
    const clippedLeft = r.left < -1 && r.right > 1;
    if (!clippedRight && !clippedLeft) return;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse') return;
    if (parseFloat(cs.opacity) === 0) return;
    // skip elements legitimately clipped/scrolled by an ancestor container
    // (e.g. .tablewrap{overflow-x:auto} holding a wide .erp-table)
    let p = el.parentElement;
    let clippedByAncestor = false;
    while (p && p !== document.body && p !== document.documentElement) {
      const ox = getComputedStyle(p).overflowX;
      if (ox === 'auto' || ox === 'scroll' || ox === 'hidden') { clippedByAncestor = true; break; }
      p = p.parentElement;
    }
    if (clippedByAncestor) return;
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    const c = (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) || '';
    const cls = String(c).trim().split(/\s+/).filter(x => x && !x.startsWith('is-')).slice(0, 3).join('.');
    if (cls) s += '.' + cls;
    offenders.push({
      sel: s,
      left: Math.round(r.left), right: Math.round(r.right), vw,
      text: (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60),
    });
  });
  return {offenders, vw, count: offenders.length};
}
"""

JS_TH_SORTABLE = r"""
() => {
  function describe(el){
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#'+el.id;
    const c = (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) || '';
    const cls = String(c).trim().split(/\s+/).filter(x=>x && !x.startsWith('is-')).slice(0,3).join('.');
    if (cls) s += '.'+cls;
    return s;
  }
  function parseRGB(str){
    const m = (str||'').match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(',').map(s=>parseFloat(s));
    return {r:p[0], g:p[1], b:p[2], a: p.length>3 ? p[3] : 1};
  }
  // sortable headers: <th> containing an anchor (sort link) or marked sortable
  const ths = Array.from(document.querySelectorAll('th')).filter(th => {
    if (th.querySelector('a[href]')) return true;
    const cl = String(th.className||'');
    return /sort/i.test(cl) || th.hasAttribute('data-sort');
  });
  const offenders = []; let checked = 0;
  for (const th of ths) {
    const r = th.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue;
    const cs = getComputedStyle(th);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const link = th.querySelector('a[href]');
    const target = link || th;
    const tcs = getComputedStyle(target);
    const deco = tcs.textDecorationLine || '';
    const col = parseRGB(tcs.color);
    checked++;
    const underlined = /underline/.test(deco);
    // browser-default link blue is roughly rgb(0,0,238)
    const blueish = col && col.b > col.r + 30 && col.b > 120 && col.a > 0.5;
    if (underlined && blueish) {
      offenders.push({
        sel: describe(th), link: link ? (link.getAttribute('href')||'').slice(0,60) : null,
        text: (th.innerText||'').replace(/\s+/g,' ').trim().slice(0,40),
        deco, color: tcs.color,
      });
    }
  }
  return {offenders: offenders.slice(0,20), offenderCount: offenders.length, checked};
}
"""

JS_WIDGET_INTERACTIVE = r"""
() => {
  function describe(el){
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#'+el.id;
    const c = (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) || '';
    const cls = String(c).trim().split(/\s+/).filter(x=>x && !x.startsWith('is-')).slice(0,3).join('.');
    if (cls) s += '.'+cls;
    return s;
  }
  function vis(el){
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    const cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && cs.visibility !== 'collapse' && parseFloat(cs.opacity) > 0;
  }
  const widgets = Array.from(document.querySelectorAll('.guest-chat-launch,.guest-chat-panel:not([hidden]),.concierge-fab,[class*="chat-launch"],[class*="concierge"]')).filter(vis);
  if (!widgets.length) return {hits: [], hitCount: 0, widgetCount: 0};
  const widgetSel = '.guest-chat-launch,.guest-chat-panel,.concierge-fab,[class*="chat-launch"],[class*="concierge"]';
  const targets = Array.from(document.querySelectorAll(
    'a[href],button,input,select,textarea,summary,[role="button"],[role="link"],label'
  )).filter(el => vis(el) && !el.closest(widgetSel));
  const hits = [];
  for (const w of widgets) {
    const wr = w.getBoundingClientRect();
    for (const t of targets) {
      const tr = t.getBoundingClientRect();
      const ox = Math.min(wr.right, tr.right) - Math.max(wr.left, tr.left);
      const oy = Math.min(wr.bottom, tr.bottom) - Math.max(wr.top, tr.top);
      if (ox <= 2 || oy <= 2) continue;
      const area = ox * oy;
      const minArea = Math.min(wr.width * wr.height, tr.width * tr.height);
      // only count substantial covering (>=25% of the smaller element)
      if (minArea > 0 && area >= 0.25 * minArea) {
        hits.push({widget: describe(w), target: describe(t),
          tText: (t.innerText||t.value||t.getAttribute('aria-label')||'').replace(/\s+/g,' ').trim().slice(0,60),
          ox: Math.round(ox), oy: Math.round(oy)});
      }
    }
  }
  return {hits: hits.slice(0,20), hitCount: hits.length, widgetCount: widgets.length};
}
"""


def check_sidebar_logout_visibility(page, route, viewport, theme):
    """Enforce sidebar Logout visibility on authenticated pages."""
    try:
        logout_el = page.locator('a[href*="logout"], form[action*="logout"] button, a:has-text("Logout"), button:has-text("Logout"), .sidebar a[href*="logout"], .nav-logout')
        count = logout_el.count()
        if count > 0:
            box = logout_el.first.bounding_box()
            if box and box["width"] > 0 and box["height"] > 0:
                record("sidebar-logout-visible", route, viewport, theme, "PASS", f"logout element visible at ({box['x']}, {box['y']})")
            else:
                record("sidebar-logout-visible", route, viewport, theme, "FAIL", "logout element present but zero size / hidden")
        else:
            record("sidebar-logout-visible", route, viewport, theme, "FAIL", "no logout link/button found in sidebar/nav")
    except Exception as e:
        record("sidebar-logout-visible", route, viewport, theme, "FAIL", f"probe error: {e}")


def check_php_source_anti_slop():
    """Static analysis across PHP/HTML view and public files for zero style=, <style>, on*=, $ leaks, test spam."""
    repo_root = Path(__file__).resolve().parent.parent.parent.parent
    scan_dirs = [repo_root / "src" / "app" / "Views", repo_root / "src" / "public"]
    files = []
    for d in scan_dirs:
        if d.exists():
            files.extend(d.glob("**/*.php"))
            files.extend(d.glob("**/*.html"))
    if not files:
        record("php-source-anti-slop", "src/app/Views", "static", "default", "FAIL", "no PHP/HTML files found to scan")
        return
    import re
    violations = 0
    for pf in files:
        content = pf.read_text(encoding="utf-8", errors="ignore")
        rel = str(pf.relative_to(repo_root))
        # 1. inline style=
        if re.search(r'\bstyle\s*=\s*["\']', content, re.IGNORECASE):
            violations += 1
            record("php-source-style-attr", rel, "static", "default", "FAIL", "contains inline style= attribute")
        # 2. <style> tag
        if re.search(r'<style\b', content, re.IGNORECASE):
            violations += 1
            record("php-source-style-tag", rel, "static", "default", "FAIL", "contains <style> tag")
        # 3. on*= event handlers (any inline handler attribute)
        if re.search(r'\bon[a-z]+\s*=', content, re.IGNORECASE):
            violations += 1
            record("php-source-on-handler", rel, "static", "default", "FAIL", "contains inline event handler on*=")
        # 4. $ leaks (currency $ or unparsed {$ template syntax). The brace
        # must IMMEDIATELY precede the dollar — '\{\s*\$' false-positives on
        # ordinary PHP blocks like 'try {\n    $var'.
        if re.search(r'\{\$|\$\d[\d,.]*', content):
            violations += 1
            record("php-source-dollar-leak", rel, "static", "default", "FAIL", "contains $ currency or template leak")
        # 5. test spam strings
        for spam in ["TODO", "FIXME", "test_spam_placeholder", "lorem ipsum"]:
            if re.search(re.escape(spam), content, re.IGNORECASE):
                violations += 1
                record("php-source-test-spam", rel, "static", "default", "FAIL", f"contains test spam string: {spam}")
    if violations == 0:
        record("php-source-anti-slop", "src/app/Views + src/public", "static", "default", "PASS", f"All {len(files)} PHP/HTML files passed zero-style, zero-on*, zero-$ leaks, zero test spam checks")


def run_checks(page, route, viewport, theme, strict_residue=False):
    """Run all measurement probes on the current page.

    strict_residue=True enforces restaurant-facing invariants: zero residue
    strings (w3-, Fe22, stress.*, lorem ipsum) and zero UTC labels (PHT).
    """
    global page_load_count
    page_load_count += 1

    # 0. DOM hygiene (zero style=, <style>, on*=, $ leaks, test spam strings)
    try:
        hygiene_arg = {"extraPatterns": RESIDUE_PATTERNS} if strict_residue else {}
        dh = page.evaluate(JS_DOM_HYGIENE, hygiene_arg)
        if dh["inlineStyles"] > 0 or dh["styleTags"] > 0 or dh["onHandlerCount"] > 0:
            record("dom-hygiene-styles-handlers", route, viewport, theme, "FAIL",
                   f"style={dh['inlineStyles']}, <style>={dh['styleTags']}, on*={dh['onHandlerCount']} {dh['onHandlers']}")
        else:
            record("dom-hygiene-styles-handlers", route, viewport, theme, "PASS",
                   "0 inline style=, 0 <style>, 0 on*= handlers")
        if dh["dollarLeakCount"] > 0:
            record("dom-dollar-leaks", route, viewport, theme, "FAIL",
                   f"{dh['dollarLeakCount']} $ leak(s): {dh['dollarLeaks']}")
        else:
            record("dom-dollar-leaks", route, viewport, theme, "PASS", "0 $ leaks")
        if dh["spamCount"] > 0:
            record("dom-test-spam", route, viewport, theme, "FAIL",
                   f"{dh['spamCount']} test spam string(s): {dh['spamMatches']}")
        else:
            record("dom-test-spam", route, viewport, theme, "PASS", "0 test spam strings")
        if strict_residue:
            if dh.get("residueCount", 0) > 0:
                record("dom-residue-strings", route, viewport, theme, "FAIL",
                       f"{dh['residueCount']} residue string(s): {dh['residueMatches']}")
            else:
                record("dom-residue-strings", route, viewport, theme, "PASS",
                       "0 w3-/Fe22/stress./lorem residue strings")
            if dh.get("utcLabels", 0) > 0:
                record("dom-utc-labels", route, viewport, theme, "FAIL",
                       f"{dh['utcLabels']} 'UTC' label(s) rendered where PHT is expected")
            else:
                record("dom-utc-labels", route, viewport, theme, "PASS", "0 UTC labels (PHT expected)")
    except Exception as e:
        record("dom-hygiene", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 1. overflow
    try:
        ov = page.evaluate(JS_OVERFLOW)
        hard = [o for o in ov["offenders"] if not o.get("scrollable")]
        soft = [o for o in ov["offenders"] if o.get("scrollable")]
        if ov["pageOverflow"]:
            record("overflow", route, viewport, theme, "FAIL",
                   f"page-level horizontal overflow sw={ov['pageSW']} cw={ov['pageCW']}")
            record("overflow-page", route, viewport, theme, "FAIL",
                   f"document scrollWidth {ov['pageSW']} > clientWidth {ov['pageCW']}")
        if hard:
            detail = "; ".join(f"{o['sel']} sw={o['sw']}>cw={o['cw']} '{o['text'][:40]}'" for o in hard[:6])
            record("overflow", route, viewport, theme, "FAIL",
                   f"{len(hard)} non-scroll container(s) overflow: {detail}",
                   shot=safe_shot(page, f"overflow_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        else:
            record("overflow", route, viewport, theme, "PASS",
                   f"no hard overflow ({len(ov['offenders'])} scrollable, pageSW={ov['pageSW']})")
        for o in soft[:4]:
            record("overflow-scrollable", route, viewport, theme, "INFO",
                   f"scroll container overflows: {o['sel']} sw={o['sw']} cw={o['cw']} '{o['text'][:40]}'")
    except Exception as e:
        record("overflow", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 1b. element-vs-viewport horizontal clipping (partially visible elements
    # extending past the viewport edge)
    try:
        vo = page.evaluate(JS_VIEWPORT_OVERFLOW)
        if vo["count"]:
            detail = "; ".join(f"{o['sel']} [{o['left']}..{o['right']}] vw={o['vw']} '{o['text'][:35]}'" for o in vo["offenders"][:6])
            record("viewport-overflow", route, viewport, theme, "FAIL",
                   f"{vo['count']} element(s) clipped by viewport edge: {detail}",
                   shot=safe_shot(page, f"vpover_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        else:
            record("viewport-overflow", route, viewport, theme, "PASS",
                   f"no elements clipped by viewport (vw={vo['vw']})")
    except Exception as e:
        record("viewport-overflow", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 2. collision
    try:
        col = page.evaluate(JS_COLLISION)
        if col["collisionCount"]:
            detail = "; ".join(f"{c['a']}×{c['b']} {c['ox']}x{c['oy']}px" for c in col["collisions"][:5])
            record("collision", route, viewport, theme, "FAIL",
                   f"{col['collisionCount']} sibling overlap(s): {detail}",
                   shot=safe_shot(page, f"collision_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        else:
            record("collision", route, viewport, theme, "PASS", "no sibling rect collisions")
        if col["widgetHitCount"]:
            detail = "; ".join(f"widget {w['widget']} over {w['target']} '{w['tText'][:30]}'" for w in col["widgetHits"][:4])
            record("collision-widget", route, viewport, theme, "FAIL",
                   f"{col['widgetHitCount']} concierge-widget overlap(s): {detail}",
                   shot=safe_shot(page, f"widget_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        elif any("guest-chat" in c.get("a", "") or "guest-chat" in c.get("b", "") for c in col["collisions"]):
            pass
        else:
            record("collision-widget", route, viewport, theme, "PASS", "widget clears footer/CTAs")
    except Exception as e:
        record("collision", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 2b. concierge widget vs footer/CTAs while scrolled to bottom
    try:
        page.evaluate("() => window.scrollTo(0, document.body ? document.body.scrollHeight : 0)")
        page.wait_for_timeout(350)
        wb = page.evaluate(JS_WIDGET_ONLY)
        shot_path = safe_shot(page, f"widgetbot_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}")
        page.evaluate("() => window.scrollTo(0, 0)")
        page.wait_for_timeout(150)
        if wb["hitCount"]:
            detail = "; ".join(f"{w['widget']} over {w['target']} '{w['tText'][:30]}' ({w['ox']}x{w['oy']}px)" for w in wb["hits"][:4])
            record("collision-widget-bottom", route, viewport, theme, "FAIL",
                   f"{wb['hitCount']} overlap(s) at scrollY={wb['scrollY']}: {detail}",
                   shot=shot_path)
        else:
            record("collision-widget-bottom", route, viewport, theme, "PASS",
                   f"widget clears footer/CTAs at bottom (scrollY={wb['scrollY']})")
    except Exception as e:
        record("collision-widget-bottom", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 2c. concierge widget vs ALL interactive elements (mobile/tablet only)
    if viewport in ("mobile", "tablet"):
        try:
            wi = page.evaluate(JS_WIDGET_INTERACTIVE)
            if wi["hitCount"]:
                detail = "; ".join(f"{w['widget']} covers {w['target']} '{w['tText'][:30]}' ({w['ox']}x{w['oy']}px)" for w in wi["hits"][:4])
                record("collision-widget-interactive", route, viewport, theme, "FAIL",
                       f"{wi['hitCount']} interactive element(s) covered by concierge widget: {detail}",
                       shot=safe_shot(page, f"widgetint_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
            elif wi["widgetCount"]:
                record("collision-widget-interactive", route, viewport, theme, "PASS",
                       f"'Ask us' widget clears all interactive elements ({wi['widgetCount']} widget node(s))")
            else:
                record("collision-widget-interactive", route, viewport, theme, "PASS", "no concierge widget on page")
        except Exception as e:
            record("collision-widget-interactive", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 3. alignment
    try:
        al = page.evaluate(JS_ALIGN)
        bad = al["groups"]
        if bad:
            detail = "; ".join(f"{g['group']}({g['kids']} kids): {'; '.join(g['problems'][:3])}" for g in bad[:4])
            record("alignment", route, viewport, theme, "FAIL",
                   f"{len(bad)} action group(s) defective: {detail}",
                   shot=safe_shot(page, f"align_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        else:
            record("alignment", route, viewport, theme, "PASS", "all action groups aligned/min-height/clip-clean")
    except Exception as e:
        record("alignment", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 3b. sortable <th> header anchors must not render as default blue underline links
    try:
        th = page.evaluate(JS_TH_SORTABLE)
        if th["offenderCount"]:
            detail = "; ".join(f"{o['sel']} '{o['text'][:25]}' deco={o['deco']} color={o['color']}" for o in th["offenders"][:5])
            record("th-sortable-style", route, viewport, theme, "FAIL",
                   f"{th['offenderCount']} sortable <th> link(s) with default blue underline of {th['checked']} checked: {detail}",
                   shot=safe_shot(page, f"thsort_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        else:
            record("th-sortable-style", route, viewport, theme, "PASS",
                   f"{th['checked']} sortable <th> header(s) styled (no default blue underline)" if th["checked"]
                   else "no sortable <th> headers on page")
    except Exception as e:
        record("th-sortable-style", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 4. contrast
    try:
        ct = page.evaluate(JS_CONTRAST)
        if ct["offenderCount"]:
            detail = "; ".join(f"{o['kind']} {o['sel']} '{o['text'][:30]}' {o['ratio']}:1<{o['need']}" for o in ct["offenders"][:5])
            record("contrast", route, viewport, theme, "FAIL",
                   f"{ct['offenderCount']} low-contrast element(s) of {ct['checked']} checked "
                   f"(skippedUnknownBg={ct['skippedUnknown']}): {detail}",
                   shot=safe_shot(page, f"contrast_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        else:
            record("contrast", route, viewport, theme, "PASS",
                   f"{ct['checked']} elements pass WCAG (skippedUnknownBg={ct['skippedUnknown']}, hidden={ct['skippedHidden']})")
        if ct["skippedUnknown"] > ct["checked"] * 0.5 and ct["checked"] > 20:
            record("contrast-coverage", route, viewport, theme, "INFO",
                   f"high unknown-bg skip rate: {ct['skippedUnknown']} skipped vs {ct['checked']} checked")
    except Exception as e:
        record("contrast", route, viewport, theme, "FAIL", f"probe error: {e}")

    # 5. images
    try:
        im = page.evaluate(JS_IMAGES)
        probs = []
        if im["brokenImgs"]:
            probs.append(f"{len(im['brokenImgs'])} broken <img>: " +
                         "; ".join(f"{b['sel']} {b['src'][:50]}" for b in im["brokenImgs"][:3]))
        if im["distortedImgs"]:
            probs.append(f"{len(im['distortedImgs'])} distorted <img>: " +
                         "; ".join(f"{d['sel']} ratio={d['ratio']} nat={d['nat']} ren={d['ren']}" for d in im["distortedImgs"][:3]))
        if im["bgBroken"]:
            probs.append(f"{len(im['bgBroken'])} broken CSS bg: " +
                         "; ".join(b["url"][:60] for b in im["bgBroken"][:3]))
        if probs:
            record("images", route, viewport, theme, "FAIL", " | ".join(probs),
                   shot=safe_shot(page, f"img_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        else:
            record("images", route, viewport, theme, "PASS",
                   f"{im['imgCount']} imgs ok, {im['bgOkCount']}/{im['bgCount']} css bg ok")
    except Exception as e:
        record("images", route, viewport, theme, "FAIL", f"probe error: {e}")


def crawl(page, route, viewport, theme, expect_status=200, strict_residue=False):
    global page_load_count
    url = route if route.startswith("http") else BASE + route
    try:
        resp = page.goto(url, wait_until="domcontentloaded", timeout=30000)
        status = resp.status if resp else 0
    except Exception as e:
        record("page-load", route, viewport, theme, "FAIL", f"navigation error: {e}")
        return None
    page_load_count += 1
    if status != expect_status:
        record("page-load", route, viewport, theme, "FAIL",
               f"HTTP {status} (expected {expect_status})", shot=safe_shot(page, f"load_{route.strip('/').replace('/','_') or 'home'}_{viewport}_{theme}"))
        return status
    try:
        page.wait_for_load_state("networkidle", timeout=6000)
    except Exception:
        pass
    page.wait_for_timeout(400)
    run_checks(page, route, viewport, theme, strict_residue=strict_residue)
    return status


def specific_probes(page, route, viewport, theme):
    """Targeted suspected-defect assertions."""
    try:
        sp = page.evaluate(JS_SPECIFIC)
    except Exception as e:
        record("specific", route, viewport, theme, "FAIL", f"probe error: {e}")
        return sp if 'sp' in dir() else {}

    import re as _re
    is_confirmation = _re.match(r"^/bookings/[0-9a-f]{16,}$", route.split("?")[0]) is not None
    if is_confirmation:
        # confirmation page probes
        hard_over = [c for c in sp.get("statCards", []) if c["sw"] > c["cw"] + 1]
        if hard_over:
            record("defect-confirmation-overflow", route, viewport, theme, "FAIL",
                   f"summary cards overflow: " + "; ".join(f"{c['sel']} sw={c['sw']}>cw={c['cw']} '{c['text'][:50]}'" for c in hard_over),
                   shot=safe_shot(page, f"confirm_overflow_{viewport}_{theme}"))
        else:
            record("defect-confirmation-overflow", route, viewport, theme, "PASS",
                   f"{len(sp.get('statCards', []))} stat cards fit")
        cta = sp.get("ctaText")
        if cta is None:
            record("defect-confirmation-cta", route, viewport, theme, "FAIL", "no primary CTA found")
        elif cta.strip().lower() != "browse restaurants":
            record("defect-confirmation-cta", route, viewport, theme, "FAIL",
                   f"CTA says '{cta}' (expected 'Browse Restaurants'), href={sp.get('ctaHref')}",
                   shot=safe_shot(page, f"confirm_cta_{viewport}_{theme}"))
        else:
            record("defect-confirmation-cta", route, viewport, theme, "PASS", f"CTA='{cta}'")

    if route.startswith("/bookings/new"):
        if sp.get("orgSelects", 0) == 0:
            hid = sp.get("hiddenRestaurant") or {}
            record("defect-booking-no-restaurant-select", route, viewport, theme,
                   "FAIL" if hid.get("value", "") == "" else "INFO",
                   f"no <select name=org_id/restaurant_id>; hidden restaurant_id='{hid.get('value','')}' "
                   f"(empty => guest cannot pick a restaurant)",
                   shot=safe_shot(page, f"booking_noselect_{viewport}_{theme}"))
        else:
            record("defect-booking-no-restaurant-select", route, viewport, theme, "PASS",
                   f"{sp['orgSelects']} restaurant select(s) present")

    if route.startswith("/customer"):
        disc = sp.get("discoveryCards", 0)
        dash = sp.get("dashMarkers", [])
        # /customer/dashboard must render a customer dashboard, not the
        # public discovery directory (no Views/customer/dashboard.php exists
        # and CustomerController::dashboard() delegates to discovery->index()).
        if route.split("?")[0] == "/customer/dashboard" and disc > 0:
            record("defect-customer-dashboard-is-discovery", route, viewport, theme, "FAIL",
                   f"dashboard route renders discovery grid ({disc} restaurant cards); "
                   f"matched headings={dash[:4]}", shot=safe_shot(page, f"custdash_{viewport}_{theme}"))
        elif route.split("?")[0] == "/customer" and disc > 0:
            record("defect-customer-dashboard-is-discovery", route, viewport, theme, "INFO",
                   f"/customer index delegates to discovery by design ({disc} cards)")
        else:
            record("defect-customer-dashboard-is-discovery", route, viewport, theme, "PASS",
                   f"discoveryCards={disc} dashMarkers={dash[:4]}")

    if "/waitlist/" in route and "/join" in route:
        btns = sp.get("waitlistButtons", [])
        if len(btns) >= 2:
            # group into rows by top position (within half a button height)
            rows = []
            for b in sorted(btns, key=lambda x: x["top"]):
                placed = False
                for row in rows:
                    if abs(b["top"] - row[0]["top"]) <= max(8, min(x["h"] for x in row) * 0.5):
                        row.append(b); placed = True; break
                if not placed:
                    rows.append([b])
            problems = []
            for ri, row in enumerate(rows):
                tops = [b["top"] for b in row]
                hs = [b["h"] for b in row]
                if len(row) > 1:
                    if max(tops) - min(tops) > 2:
                        problems.append(f"row{ri} top spread={max(tops)-min(tops):.0f}px tops={tops}")
                    if max(hs) - min(hs) > 4:
                        problems.append(f"row{ri} height spread={max(hs)-min(hs):.0f}px hs={hs}")
                if min(hs) < 40:
                    problems.append(f"row{ri} height<40: {hs}")
            detail = f"{len(btns)} buttons in {len(rows)} row(s): " + "; ".join(
                f"row{ri} tops={[b['top'] for b in row]} hs={[b['h'] for b in row]} texts={[b['text'][:20] for b in row]}"
                for ri, row in enumerate(rows))
            if problems:
                record("defect-waitlist-buttons", route, viewport, theme, "FAIL",
                       detail + " | " + "; ".join(problems),
                       shot=safe_shot(page, f"waitlist_btns_{viewport}_{theme}"))
            else:
                record("defect-waitlist-buttons", route, viewport, theme, "PASS", detail)
        else:
            record("defect-waitlist-buttons", route, viewport, theme, "INFO",
                   f"only {len(btns)} action buttons found: {btns}")


def hero_probe(page, route, viewport, theme):
    try:
        heroes = page.evaluate(JS_HERO)
    except Exception as e:
        record("hero-image", route, viewport, theme, "FAIL", f"probe error: {e}")
        return []
    return heroes


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    check_php_source_anti_slop()

    public_routes = [
        "/", "/restaurants", "/restaurants/kokoks", "/restaurants/dos-tres",
        "/discover", "/bookings/new", "/bookings/new?restaurant_id=" + RID_KOKOKS,
        "/waitlist/" + RID_KOKOKS + "/join", "/customer/dashboard", "/login",
    ]
    authed_customer_routes = ["/customer/dashboard", "/customer", "/discover"]
    authed_admin_routes = [
        "/admin/dashboard", "/admin/restaurants",
        "/admin/restaurants/" + RID_KOKOKS + "/tables",
        "/admin/restaurants/" + RID_KOKOKS + "/inventory",
        "/admin/restaurants/" + RID_KOKOKS + "/analytics",
        "/admin/restaurants/" + RID_KOKOKS + "/reservations",
        "/admin/waitlist",
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # ---- Phase A: full matrix, default theme (public routes = strict residue) ----
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, ignore_https_errors=True)
            set_theme(ctx, "default")
            page = ctx.new_page()
            for route in public_routes:
                st = crawl(page, route, vp_name, "default", strict_residue=True)
                if st == 200:
                    specific_probes(page, route, vp_name, "default")
            ctx.close()

        # ---- Phase B: theme sweep on desktop for public routes ----
        for theme in ["lyra", "hiraya", "katipunan"]:
            ctx = browser.new_context(viewport=VIEWPORTS["desktop"], ignore_https_errors=True)
            set_theme(ctx, theme)
            page = ctx.new_page()
            for route in public_routes:
                st = crawl(page, route, "desktop", theme, strict_residue=True)
                if st == 200:
                    specific_probes(page, route, "desktop", theme)
            ctx.close()

        # ---- Phase B2: theme sweep on mobile for key public routes ----
        # Enforces full-DOM contrast + hygiene across all 4 themes x mobile.
        theme_mobile_routes = ["/", "/discover", "/restaurants/kokoks", "/login"]
        for theme in ["default", "lyra", "hiraya", "katipunan"]:
            ctx = browser.new_context(viewport=VIEWPORTS["mobile"], ignore_https_errors=True)
            set_theme(ctx, theme)
            page = ctx.new_page()
            for route in theme_mobile_routes:
                crawl(page, route, "mobile", theme, strict_residue=True)
            ctx.close()

        # ---- Phase C: create a real booking -> confirmation page ----
        confirm_route = None
        ctx = browser.new_context(viewport=VIEWPORTS["desktop"], ignore_https_errors=True)
        set_theme(ctx, "default")
        page = ctx.new_page()
        try:
            tomorrow = (date.today() + timedelta(days=1)).isoformat()
            page.goto(f"{BASE}/bookings/new?restaurant_id={RID_KOKOKS}",
                      wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(800)
            try:
                page.fill("#book-date", tomorrow)
            except Exception:
                page.evaluate("""(d)=>{const el=document.querySelector('#book-date');el.value=d;el.dispatchEvent(new Event('change',{bubbles:true}));}""", tomorrow)
            try:
                page.select_option("#book-party", "2")
            except Exception:
                pass
            try:
                page.select_option("#bookingHour", "19")
            except Exception:
                pass
            try:
                page.select_option("#bookingMinute", "00")
            except Exception:
                pass
            page.fill("#book-name", "Maria Santos")
            page.fill("#book-email", f"maria.santos.{TS}@example.com")
            page.fill("#book-phone", "+639171234567")
            page.click(".booking-submit, button[type=submit].btn-primary")
            page.wait_for_load_state("domcontentloaded", timeout=20000)
            page.wait_for_timeout(800)
            if "/bookings/" in page.url and "/new" not in page.url:
                path = "/" + page.url.split("localhost:8080")[-1].lstrip("/")
                path = "/" + path.split("?")[0].lstrip("/")
                confirm_route = path if path.startswith("/bookings/") else None
            record("booking-create", "POST /bookings", "desktop", "default",
                   "PASS" if confirm_route else "FAIL",
                   f"landed on {page.url}")
        except Exception as e:
            record("booking-create", "POST /bookings", "desktop", "default", "FAIL", f"error: {e}")
        ctx.close()

        if confirm_route:
            # crawl confirmation on all viewports (default) + desktop themes
            for vp_name, vp in VIEWPORTS.items():
                ctx = browser.new_context(viewport=vp, ignore_https_errors=True)
                set_theme(ctx, "default")
                page = ctx.new_page()
                st = crawl(page, confirm_route, vp_name, "default", strict_residue=True)
                if st == 200:
                    specific_probes(page, confirm_route, vp_name, "default")
                ctx.close()
            for theme in ["lyra", "hiraya", "katipunan"]:
                ctx = browser.new_context(viewport=VIEWPORTS["desktop"], ignore_https_errors=True)
                set_theme(ctx, theme)
                page = ctx.new_page()
                st = crawl(page, confirm_route, "desktop", theme, strict_residue=True)
                if st == 200:
                    specific_probes(page, confirm_route, "desktop", theme)
                ctx.close()
            # Best-effort cleanup: cancel the booking via confirmation page cancel form
            try:
                ctx = browser.new_context(viewport=VIEWPORTS["desktop"], ignore_https_errors=True)
                page = ctx.new_page()
                page.goto(f"{BASE}{confirm_route}", wait_until="domcontentloaded", timeout=15000)
                cancel_btn = page.locator('form[action*="/cancel"] button[type="submit"]')
                if cancel_btn.count() > 0:
                    cancel_btn.first.click()
                    page.wait_for_timeout(400)
                ctx.close()
            except Exception:
                pass
        else:
            record("booking-create", "POST /bookings", "desktop", "default", "SKIP",
                   "no confirmation route obtained")

        # ---- Phase D: hero image comparison KOKOKS vs DOS TRES ----
        hero_data = {}
        ctx = browser.new_context(viewport=VIEWPORTS["desktop"], ignore_https_errors=True)
        set_theme(ctx, "default")
        page = ctx.new_page()
        for slug in ["kokoks", "dos-tres"]:
            try:
                page.goto(f"{BASE}/restaurants/{slug}", wait_until="domcontentloaded", timeout=30000)
                page.wait_for_timeout(600)
                hs = hero_probe(page, f"/restaurants/{slug}", "desktop", "default")
                hero_data[slug] = hs
                record("hero-image", f"/restaurants/{slug}", "desktop", "default",
                       "INFO", json.dumps(hs)[:300])
            except Exception as e:
                record("hero-image", f"/restaurants/{slug}", "desktop", "default", "FAIL", str(e))
        # compare
        try:
            k = hero_data.get("kokoks", [])
            d = hero_data.get("dos-tres", [])
            ksrc = {h.get("src") for h in k}
            dsrc = {h.get("src") for h in d}
            if ksrc & dsrc:
                record("defect-hero-kokoks-image", "/restaurants/kokoks", "desktop", "default", "FAIL",
                       f"KOKOKS hero reuses Dos Tres image(s): {sorted(ksrc & dsrc)}")
            else:
                record("defect-hero-kokoks-image", "/restaurants/kokoks", "desktop", "default", "PASS",
                       f"distinct hero srcs; kokoks={list(ksrc)[:1]} dos-tres={list(dsrc)[:1]}")
        except Exception as e:
            record("defect-hero-kokoks-image", "/restaurants/kokoks", "desktop", "default", "INFO", str(e))
        ctx.close()

        # ---- Phase E: authed customer ----
        ctx = browser.new_context(viewport=VIEWPORTS["desktop"], ignore_https_errors=True)
        set_theme(ctx, "default")
        page = ctx.new_page()
        login(page, CUSTOMER["email"], CUSTOMER["password"])
        if "/login" not in page.url:
            record("auth-customer", "/login", "desktop", "default", "PASS", f"landed {page.url}")
            for route in authed_customer_routes:
                st = crawl(page, route, "desktop", "default")
                if st == 200:
                    specific_probes(page, route, "desktop", "default")
                    check_sidebar_logout_visibility(page, route, "desktop", "default")
            # mobile customer dashboard too
            ctx2 = browser.new_context(viewport=VIEWPORTS["mobile"], ignore_https_errors=True)
            set_theme(ctx2, "default")
            page2 = ctx2.new_page()
            # copy cookies
            for c in ctx.cookies():
                try:
                    ctx2.add_cookies([c])
                except Exception:
                    pass
            st = crawl(page2, "/customer/dashboard", "mobile", "default")
            if st == 200:
                specific_probes(page2, "/customer/dashboard", "mobile", "default")
            ctx2.close()
        else:
            record("auth-customer", "/login", "desktop", "default", "FAIL",
                   f"login failed, still at {page.url}", shot=safe_shot(page, "login_fail_customer"))
            for route in authed_customer_routes:
                record("auth-required", route, "desktop", "default", "SKIP", "customer login failed")
        ctx.close()

        # ---- Phase F: authed admin (manager probe, then KOKOKS org admin) ----
        ctx = browser.new_context(viewport=VIEWPORTS["desktop"], ignore_https_errors=True)
        set_theme(ctx, "default")
        page = ctx.new_page()
        login(page, MANAGER["email"], MANAGER["password"])
        manager_ok = "/login" not in page.url
        record("auth-manager", "/login", "desktop", "default",
               "PASS" if manager_ok else "FAIL",
               f"manager@cvsu.edu.ph {'landed ' + page.url if manager_ok else 'login rejected (still /login)'}",
               shot=None if manager_ok else safe_shot(page, "login_fail_manager"))
        # The admin crawl targets the KOKOKS tenant (RID_KOKOKS routes below);
        # manager@cvsu.edu.ph belongs to cvsu-main and would correctly 403 on
        # cross-tenant routes. Authenticate as the KOKOKS tenant admin for the
        # crawl, falling back to manager then admin@cvsu.edu.ph.
        who = None
        login(page, KOKOKS_ADMIN["email"], KOKOKS_ADMIN["password"])
        if "/login" not in page.url:
            who = "kokoks-admin"
            record("auth-admin-crawl", "/login", "desktop", "default", "INFO",
                   f"crawling authed admin routes as {KOKOKS_ADMIN['email']} -> {page.url}")
        else:
            record("auth-kokoks-admin", "/login", "desktop", "default", "FAIL",
                   f"{KOKOKS_ADMIN['email']} login rejected (still /login)",
                   shot=safe_shot(page, "login_fail_kokoks_admin"))
            if manager_ok:
                login(page, MANAGER["email"], MANAGER["password"])
                if "/login" not in page.url:
                    who = "manager"
            if who is None:
                login(page, ADMIN_FALLBACK["email"], ADMIN_FALLBACK["password"])
                if "/login" not in page.url:
                    who = "admin-fallback"
                    record("auth-manager", "/login", "desktop", "default", "INFO",
                           f"using {ADMIN_FALLBACK['email']} -> {page.url}")
        if who:
            for route in authed_admin_routes:
                st = crawl(page, route, "desktop", "default")
                if st == 200:
                    specific_probes(page, route, "desktop", "default")
                    check_sidebar_logout_visibility(page, route, "desktop", "default")
            # tablet + mobile spot checks on heavy admin pages
            for vp_name in ["tablet", "mobile"]:
                ctx2 = browser.new_context(viewport=VIEWPORTS[vp_name], ignore_https_errors=True)
                set_theme(ctx2, "default")
                for c in ctx.cookies():
                    try:
                        ctx2.add_cookies([c])
                    except Exception:
                        pass
                page2 = ctx2.new_page()
                for route in ["/admin/dashboard", "/admin/restaurants/" + RID_KOKOKS + "/tables", "/admin/restaurants/" + RID_KOKOKS + "/analytics"]:
                    st = crawl(page2, route, vp_name, "default")
                    if st == 200:
                        specific_probes(page2, route, vp_name, "default")
                ctx2.close()
        else:
            record("auth-required", "/admin/*", "desktop", "default", "SKIP",
                   "all admin logins failed")
            for route in authed_admin_routes:
                record("auth-required", route, "desktop", "default", "SKIP", "admin login failed")
        ctx.close()

        browser.close()

    # ---- report ----
    total = len(results)
    fails = [r for r in results if r["status"] == "FAIL"]
    passes = [r for r in results if r["status"] == "PASS"]
    infos = [r for r in results if r["status"] == "INFO"]
    skips = [r for r in results if r["status"] == "SKIP"]

    RESULTS_JSON.write_text(json.dumps(results, indent=2))

    lines = [
        "# RT-1 Anti-Slop Probe Report",
        "",
        f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')} | page loads: {page_load_count}",
        f"Total checks: {total} | PASS: {len(passes)} | FAIL: {len(fails)} | INFO: {len(infos)} | SKIP: {len(skips)}",
        "",
        "## FAILURES",
        "",
    ]
    if not fails:
        lines.append("_None._")
    for f in fails:
        lines.append(f"- **{f['check']}** — `{f['route']}` @ {f['viewport']}/{f['theme']}: {f['detail']}")
        if f.get("shot"):
            lines.append(f"  - screenshot: `{f['shot']}`")
    lines += ["", "## INFO", ""]
    for i in infos[:60]:
        lines.append(f"- {i['check']} — `{i['route']}` @ {i['viewport']}/{i['theme']}: {i['detail']}")
    if len(infos) > 60:
        lines.append(f"- ... {len(infos)-60} more INFO rows in JSON")
    lines += ["", "## SKIP", ""]
    for s in skips:
        lines.append(f"- {s['check']} — `{s['route']}` @ {s['viewport']}/{s['theme']}: {s['detail']}")
    REPORT_MD.write_text("\n".join(lines))

    print(f"\n=== DONE: {total} checks, {len(passes)} PASS, {len(fails)} FAIL, {len(infos)} INFO, {len(skips)} SKIP ===")
    print(f"JSON: {RESULTS_JSON}")
    print(f"Report: {REPORT_MD}")


if __name__ == "__main__":
    main()
