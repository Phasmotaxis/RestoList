#!/usr/bin/env python3
"""G3 probe: login as admin, enumerate admin GET pages + form fields."""
import time
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
PW = "Password123!"

PATHS = [
    "/admin/dashboard", "/admin/analytics", "/admin/inventory",
    "/admin/inventory/low-stock", "/admin/menu", "/admin/menu/86",
    "/admin/purchase-orders", "/admin/reservations", "/admin/restaurants",
    "/admin/restaurants/create", "/admin/reviews", "/admin/staff",
    "/admin/tables", "/admin/users", "/admin/users/edit", "/admin/waitlist",
    "/admin/zones",
]

def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context()
        pg = ctx.new_page()
        pg.goto(f"{BASE}/login", wait_until="domcontentloaded")
        pg.fill("#email", "admin@cvsu.edu.ph")
        pg.fill("#password", PW)
        pg.click("button[type=submit], .btn-primary")
        pg.wait_for_load_state("domcontentloaded")
        time.sleep(0.5)
        print("LANDED:", pg.url)
        # find restaurant links
        pg.goto(f"{BASE}/admin/restaurants", wait_until="domcontentloaded")
        time.sleep(0.3)
        links = pg.eval_on_selector_all("a[href*='/admin/restaurants/']", "els => els.map(e => e.getAttribute('href'))")
        print("RESTAURANT LINKS:", sorted(set(links))[:20])
        body = pg.content()
        import re
        m = re.findall(r'tenant-[a-z0-9-]+', body)
        print("TENANT IDS:", sorted(set(m))[:20])
        for path in PATHS:
            r = pg.goto(f"{BASE}{path}", wait_until="domcontentloaded")
            time.sleep(0.25)
            status = r.status if r else "?"
            title = pg.title()
            forms = pg.eval_on_selector_all("form", "els => els.map(f => ({action: f.getAttribute('action'), method: f.getAttribute('method'), fields: [...f.querySelectorAll('input,select,textarea')].map(i => i.name || i.id).filter(Boolean)}))")
            err = "403" in pg.content()[:3000] or "Forbidden" in pg.content()[:4000]
            print(f"== {path} -> {status} title={title!r} forbidden={err}")
            for f in forms:
                print("   FORM", f)
        b.close()

main()
