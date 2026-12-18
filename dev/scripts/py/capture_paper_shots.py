#!/usr/bin/env python3
"""Capture viewport-only JPEG specimens for the LaTeX paper gallery.

Reuses the canonical route matrix, credentials, and theme-seeding logic from
screenshot_routes.py, but captures the viewport fold only (full_page=False)
and emits JPEGs sized for print embedding under paper/assets/specimens/.

Output naming matches the PNG specimen suite:
    <route>_<viewport>_<theme>.jpg
"""

import importlib.util
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
OUT_DIR = REPO_ROOT / "paper" / "assets" / "specimens"

spec = importlib.util.spec_from_file_location(
    "screenshot_routes", Path(__file__).resolve().parent / "screenshot_routes.py"
)
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    sessions = {}
    for role, (email, pw) in sr.CREDENTIALS.items():
        try:
            opener, cj = sr.create_session(email, pw)
            sessions[role] = (opener, cj)
        except Exception as e:
            print(f"[WARN] Could not authenticate {role}: {e}")

    from playwright.sync_api import sync_playwright

    failures = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for route in sr.ROUTES:
                path = route["path"]
                name = route["name"]
                role = route.get("auth")
                url = f"{sr.BASE_URL}{path}"
                cookies = sr.jar_to_playwright_cookies(sessions.get(role, (None, None))[1])

                for vp in sr.VIEWPORTS:
                    for theme in sr.THEMES:
                        dest = OUT_DIR / f"{name}_{vp['name']}_{theme}.jpg"
                        context = browser.new_context(
                            viewport={"width": vp["width"], "height": vp["height"]}
                        )
                        try:
                            context.add_init_script(
                                "try {"
                                f"localStorage.setItem('theme', '{theme}');"
                                f"localStorage.setItem('eims_theme', '{theme}');"
                                "} catch (e) {}"
                            )
                            if cookies:
                                context.add_cookies(cookies)
                            page = context.new_page()
                            page.goto(url, wait_until="networkidle", timeout=45000)
                            # Settle lazy images before the fold capture.
                            page.evaluate(
                                "() => { document.querySelectorAll('img[loading=\"lazy\"]').forEach(i => { i.loading = 'eager'; }); window.scrollTo(0, 0); }"
                            )
                            try:
                                page.evaluate(
                                    "() => { window.__eimsImgsDecoded = false;"
                                    " Promise.all(Array.from(document.images).map(i => i.decode().catch(() => {})))"
                                    "   .then(() => { window.__eimsImgsDecoded = true; }); }"
                                )
                                page.wait_for_function("() => window.__eimsImgsDecoded === true", timeout=20000)
                            except Exception:
                                pass
                            # Viewport fold only: the paper gallery shows the
                            # above-the-fold render at each device width.
                            data = page.screenshot(type="jpeg", quality=82, full_page=False)
                            dest.write_bytes(data)
                            print(f"[PASS] {dest.name}")
                        except Exception as e:
                            failures += 1
                            print(f"[FAIL] {name}_{vp['name']}_{theme}: {e}", file=sys.stderr)
                        finally:
                            context.close()
        finally:
            browser.close()

    expected = len(sr.ROUTES) * len(sr.VIEWPORTS) * len(sr.THEMES)
    actual = len(list(OUT_DIR.glob("*.jpg")))
    print(f"[DONE] {actual}/{expected} paper specimens in {OUT_DIR.relative_to(REPO_ROOT)}")
    return 1 if failures or actual != expected else 0


if __name__ == "__main__":
    sys.exit(main())
