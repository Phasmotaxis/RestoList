#!/usr/bin/env python3
"""Capture clean-room UI specimens across desktop, tablet, and mobile viewports."""

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8080")
REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SPECIMENS_DIR = REPO_ROOT / "docs" / "specimens" / "screenshots"
HTML_DIR = SPECIMENS_DIR / "html"
PNG_DIR = SPECIMENS_DIR / "png"

VIEWPORTS = [
    ("desktop", 1440, 900),
    ("tablet", 768, 1024),
    ("mobile", 390, 844),
]

ROUTES = [
    ("01_public_landing", "/", None),
    ("02_restaurants_directory", "/restaurants", None),
    ("03_venue_ember_rye", "/restaurants/ember-rye", None),
    ("04_venue_reserve_tab", "/restaurants/ember-rye?tab=reserve", None),
    ("05_waitlist_join", "/waitlist/tenant-ember-001/join", None),
    ("06_auth_login", "/login", None),
    ("07_admin_dashboard", "/admin/dashboard", "admin@panlasangpinoy.ph"),
    ("08_admin_tables", "/admin/tables", "admin@panlasangpinoy.ph"),
    ("09_admin_reservations", "/admin/reservations", "admin@panlasangpinoy.ph"),
    ("10_admin_waitlist", "/admin/waitlist", "admin@panlasangpinoy.ph"),
    ("11_admin_menu", "/admin/menu", "admin@panlasangpinoy.ph"),
    ("12_admin_menu_86", "/admin/menu/86", "admin@panlasangpinoy.ph"),
    ("13_admin_staff", "/admin/staff", "admin@panlasangpinoy.ph"),
    ("14_admin_reviews", "/admin/reviews", "admin@panlasangpinoy.ph"),
    ("15_admin_settings", "/admin/settings", "admin@panlasangpinoy.ph"),
    ("16_admin_users", "/admin/users", "admin@panlasangpinoy.ph"),
    ("17_admin_zones", "/admin/zones", "admin@panlasangpinoy.ph"),
    ("18_admin_analytics", "/admin/analytics", "admin@panlasangpinoy.ph"),
    ("19_admin_inventory", "/admin/inventory", "admin@panlasangpinoy.ph"),
    ("20_admin_purchase_orders", "/admin/purchase-orders", "admin@panlasangpinoy.ph"),
    ("21_admin_restaurants", "/admin/restaurants", "admin@panlasangpinoy.ph"),
    ("22_superadmin_dashboard", "/superadmin/dashboard", "superadmin@panlasangpinoy.ph"),
    ("23_superadmin_organizations", "/superadmin/organizations", "superadmin@panlasangpinoy.ph"),
    ("24_superadmin_users", "/superadmin/users", "superadmin@panlasangpinoy.ph"),
    ("25_superadmin_audit_logs", "/superadmin/audit-logs", "superadmin@panlasangpinoy.ph"),
    ("26_customer_dashboard", "/customer/dashboard", "diner1@example.com"),
]

PASSWORD = os.environ.get("E2E_PASSWORD", "DemoPass!2026")


def login(page, email):
    page.goto(f"{BASE_URL}/login", wait_until="networkidle")
    page.fill('input[name="email"]', email)
    page.fill('input[name="password"]', PASSWORD)
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")


def main():
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    failures = []
    captured = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for vp_name, width, height in VIEWPORTS:
            context = browser.new_context(viewport={"width": width, "height": height})
            page = context.new_page()
            console_errors = []
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            current_user = None
            for name, path, email in ROUTES:
                if email != current_user:
                    context.clear_cookies()
                    if email:
                        login(page, email)
                    current_user = email
                console_errors.clear()
                resp = page.goto(f"{BASE_URL}{path}", wait_until="networkidle")
                status = resp.status if resp else 0
                if status >= 400:
                    failures.append(f"{vp_name} {path}: HTTP {status}")
                    continue
                overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                if overflow:
                    failures.append(f"{vp_name} {path}: horizontal overflow")
                broken = page.evaluate(
                    "Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).map(i => i.src)"
                )
                if broken:
                    failures.append(f"{vp_name} {path}: broken images {broken}")
                if console_errors:
                    failures.append(f"{vp_name} {path}: console errors {console_errors[:2]}")
                if vp_name == "desktop":
                    (HTML_DIR / f"{name}_{vp_name}.html").write_text(page.content(), encoding="utf-8")
                page.screenshot(path=str(PNG_DIR / f"{name}_{vp_name}.png"), full_page=True)
                captured += 1
            context.close()
        browser.close()
    print(f"captured={captured} failures={len(failures)}")
    for f in failures:
        print("FAIL:", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
