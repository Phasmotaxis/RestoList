#!/usr/bin/env python3
"""RT1 final: phantom-commit verify via superadmin reservation create on KOKOKS + cleanup of e2e zone/table/res."""
import json
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
KOK = "tenant-kokoks-003"
ZONE = "zone-4a065869b8e59d89"
TBL = "tbl-f9a490b13d07edfb"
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
    lr = ctx.request.post(f"{BASE}/login", form={"email": "superadmin@cvsu.edu.ph", "password": "Password123!", "_csrf": t or ""}, max_redirects=0)
    tok = csrf(page, "/superadmin/dashboard")
    print("login", lr.status, "csrf", bool(tok), flush=True)

    # phantom commit: reservation store (was 500 setHeader bug)
    ra = jp(ctx, f"{BASE}/admin/restaurants/{KOK}/reservations", {
        "table_ids": ["tbl-kok-02"], "party_size": 2, "start_at_utc": "2027-04-13T18:00:00Z",
        "customer_email": "e2e-rt1f-final@example.com", "notes": "e2e-rt1f"}, tok)
    rid = None
    try: rid = ra.json().get("id")
    except Exception: pass
    rec("phantom.res-store", "201 clean JSON no 500", f"http={ra.status} rid={rid} {snip(ra)}",
        "PASS" if ra.status == 201 else ("BLOCKER" if ra.status >= 500 else "MINOR"))

    # cleanup reservation
    if rid:
        rc = jp(ctx, f"{BASE}/admin/restaurants/{KOK}/reservations/{rid}/cancel", {}, tok)
        rec("cleanup.res-cancel", "200/302", f"http={rc.status} {snip(rc)}", "PASS" if rc.status in (200,302) else "MINOR")

    # cleanup zone + table
    rz = jp(ctx, f"{BASE}/admin/restaurants/{KOK}/zones/{ZONE}/delete", {}, tok)
    rec("cleanup.zone-delete", "200/302/404", f"http={rz.status} {snip(rz)}", "PASS" if rz.status in (200,302,404) else "MINOR")
    rt2 = jp(ctx, f"{BASE}/admin/restaurants/{KOK}/tables/{TBL}/delete", {}, tok)
    rec("cleanup.table-delete", "200/302/404", f"http={rt2.status} {snip(rt2)}", "PASS" if rt2.status in (200,302,404) else "MINOR")
    b.close()

p_=sum(1 for r in RESULTS if r[3]=="PASS"); f_=sum(1 for r in RESULTS if r[3] in ("BLOCKER","MAJOR","MINOR"))
print(f"TOTALS: PASS={p_} FAIL={f_} checks={len(RESULTS)}")
