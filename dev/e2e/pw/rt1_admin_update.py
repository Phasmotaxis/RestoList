#!/usr/bin/env python3
"""RT1 probe: admin reservation update state-machine bypass on existing cancelled res."""
import json
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
RES = "952559db70211ae7cb94a854edf820c8c40b"  # own-tenant cancelled reservation
RESULTS = []

def rec(n, e, a, s="PASS", note=""):
    RESULTS.append((n, e, a, s, note)); print(f"[{s}] {n}: exp={e} act={a} {note}", flush=True)

def csrf(page, url):
    page.goto(BASE + url, wait_until="domcontentloaded")
    return page.evaluate("()=>{const m=document.querySelector('meta[name=csrf-token]');if(m)return m.content;const i=document.querySelector('input[name=_csrf]');return i?i.value:null}")

def jp(ctx, url, payload, tok):
    return ctx.request.post(url, data=json.dumps(payload), headers={
        "X-CSRF-Token": tok, "Content-Type": "application/json", "Accept": "application/json"})

def snip(r, n=160):
    try: return r.text()[:n].replace("\n", " ")
    except Exception: return "<nobody>"

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(); page = ctx.new_page()
    t = csrf(page, "/login")
    ctx.request.post(f"{BASE}/login", form={"email": "admin@cvsu.edu.ph", "password": "Password123!", "_csrf": t or ""}, max_redirects=0)
    tok = csrf(page, "/admin/reservations")

    up = lambda payload: jp(ctx, f"{BASE}/admin/restaurants/tenant-cvsu-main-001/reservations/{RES}/update", payload, tok)
    cn = lambda: jp(ctx, f"{BASE}/admin/restaurants/tenant-cvsu-main-001/reservations/{RES}/cancel", {}, tok)
    cf = lambda: jp(ctx, f"{BASE}/admin/restaurants/tenant-cvsu-main-001/reservations/{RES}/confirm", {}, tok)

    # baseline: garbage + negative
    r = up({"status": "garbage", "party_size": -7})
    rec("upd.garbage-neg", "422", f"http={r.status} {snip(r)}", "PASS" if r.status == 422 else "BLOCKER")
    r = up({"party_size": -7})
    rec("upd.neg-party-only", "422", f"http={r.status} {snip(r)}", "PASS" if r.status == 422 else "BLOCKER")
    r = up({"status": "garbage"})
    rec("upd.bad-status-only", "422", f"http={r.status} {snip(r)}", "PASS" if r.status == 422 else "BLOCKER")

    # resurrection attempts on cancelled res
    r = up({"status": "confirmed"})
    rec("upd.cancelled->confirmed", "denied (4xx) — state machine", f"http={r.status} {snip(r)}",
        "BLOCKER" if r.status == 200 else "MAJOR" if r.status < 500 else "MINOR")
    # check actual status via edit GET
    g = ctx.request.get(f"{BASE}/admin/restaurants/tenant-cvsu-main-001/reservations/{RES}/edit", headers={"Accept": "application/json"})
    st = "?"
    try:
        st = g.json().get("data", g.json()).get("status", "?")
    except Exception:
        st = snip(g, 80)
    rec("upd.status-after", "cancelled", f"edit_status={st}", "BLOCKER" if st == "confirmed" else "PASS")

    r = up({"status": "completed"})
    rec("upd.cancelled->completed", "denied", f"http={r.status} {snip(r)}",
        "BLOCKER" if r.status == 200 else "MAJOR" if r.status < 500 else "MINOR")
    g = ctx.request.get(f"{BASE}/admin/restaurants/tenant-cvsu-main-001/reservations/{RES}/edit", headers={"Accept": "application/json"})
    try: st = g.json().get("data", g.json()).get("status", "?")
    except Exception: st = snip(g, 80)
    rec("upd.status-after2", "cancelled", f"edit_status={st}", "BLOCKER" if st == "completed" else "PASS")

    # admin confirm endpoint on cancelled
    r = cf()
    rec("adm.confirm-cancelled", "422", f"http={r.status} {snip(r)}", "PASS" if r.status == 422 else "BLOCKER")
    r = jp(ctx, f"{BASE}/admin/restaurants/tenant-cvsu-main-001/reservations/{RES}/checkout", {}, tok)
    rec("adm.checkout-cancelled", "422/4xx", f"http={r.status} {snip(r)}", "PASS" if 400 <= r.status < 500 else "BLOCKER")

    # restore cancelled (idempotent)
    r = up({"status": "cancelled"})
    rec("upd.restore-cancelled", "200", f"http={r.status} {snip(r)}", "PASS" if r.status == 200 else "MINOR")
    b.close()

p_=sum(1 for r in RESULTS if r[3]=="PASS"); f_=sum(1 for r in RESULTS if r[3] in ("BLOCKER","MAJOR","MINOR"))
print(f"TOTALS: PASS={p_} FAIL={f_} checks={len(RESULTS)}")
