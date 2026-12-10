# GC5 — Cross-Cutting Consistency / A11y Audit (Panlasang Pinoy / EIMS)

- **Agent**: GC5 (green-team consistency/a11y)
- **Target**: `http://localhost:8080` (live Docker stack, `main` working tree)
- **Spec**: `dev/e2e/pw/w3_gc5_crosscut.py` · **Raw results**: `dev/e2e/pw/w3_gc5_results.json`
- **Screenshots**: `dev/e2e/pw/shots/w3_gc5/` (8 page shots + 6 theme shots + authed dashboard)
- **Mode**: read-only — GET/HEAD + in-page theme switching only; no data-creating submissions. `src/` untouched.
- **Pages crawled**: `/`, `/discover`, `/discover/tenant-kokoks-003`, `/discover/tenant-dostres-004`, `/discover/tenant-kripy-005`, `/login`, `/bookings/new`, `/gc5-nonexistent-path-404` (HTTP 404). Authenticated spot-check: `admin@cvsu.edu.ph` → `/admin/dashboard`.

## Verdict: **PASS=153 · FAIL=25 · SKIP=0 · INFO=8**

Brand rebrand is essentially complete — **zero forbidden leftovers** ("Lyra Phasma"/"lyraphasma"/"LYRA PHASMA", stray "Phasmotaxis", "EIMS Development Team") on any public page or the admin dashboard. Remaining issues are asset/a11y/theme-contrast defects, not branding.

---

## Findings (severity-ranked)

### MAJOR

| # | Check | Page(s) | Finding | Evidence |
|---|-------|---------|---------|----------|
| M1 | assets-http | **all 8 pages** | Stylesheet `/assets/css/erp-panlasangpinoy.css` returns **404** on every page. On-disk file is `src/public/assets/css/erp-panlasang.css` (200). Root cause: `src/app/Views/layouts/header.php:63` and `src/app/Views/layouts/auth-header.php` link the wrong filename — ERP stylesheet silently never loads on public/auth pages. | `page-*.png`; curl: `erp-panlasangpinoy.css`=404, `erp-panlasang.css`=200 |
| M2 | a11y-contrast (themes) | `/` under **lyra** & **katipunan** | `.examiner-note .subtitle` "(Interception by ErrorHandler visual shield)" measures **1.63:1** (lyra) and **2.5:1** (katipunan) — effectively unreadable. Root cause: B2C palette vars `--card-cream:#fffdf7`, `--field-ivory:#f1eee2`, `--cream-b2c:#fbf8ee`, `--muted:#5f6a63` are hardcoded in `:root` (`src/public/assets/css/app.css:386-400`) and do **not** adapt to dark themes, while `--text-muted` does (lyra `#dec1cf`, katipunan `#9ca3af`) → light muted text on an always-cream card. Same hardcoded palette affects `.ref-booking` / `.ref-field` hero widgets. | `theme-home-lyra.png`, `theme-home-katipunan.png` |
| M3 | a11y-h1 | error-404 | 404 page has **0 `<h1>`** — error title rendered as `<h2 class="error-title">404 Page Not Found</h2>`. Every other page has exactly one h1. | `page-error-404.png` |
| M4 | brand-expected:tagline | `/login` | Tagline "The taste of Filipino hospitality." **absent** — auth layout uses ERP tagline instead: "One workspace for reservations, floor plans, menu control, inventory, and staff access — built for Filipino restaurants that run on heart and hustle." Brand wordmark `panlasangpinoy.` is present and correct. Inconsistent brand voice on a top-level page. | `page-login.png` |

### MINOR

| # | Check | Page(s) | Finding |
|---|-------|---------|---------|
| m1 | a11y-skip-link | **all 8 pages** | No skip-to-content link anywhere (checked `a.skip-link`, `a[href="#main"]`, `a[href="#content"]`, `.skip-to-content`). |
| m2 | a11y-contrast | `/` (all themes) | Hero booking-widget labels `.ref-field label` ("PARTY SIZE", "DATE", "TIME", "FIND A PLACE") = **#78816f on #f1eee2 ≈ 3.5:1**; review-card timestamp `<small>` (e.g. "2026-12-09 06:52:29") ≈ **3.27:1**. Both below WCAG AA 4.5:1 for small text. (`app.css:744` `.ref-field label`; `.ref-review-card small`.) |
| m3 | dup-heading | restaurant pages, `/bookings/new` | Visually-hidden `<h1>` and visible `<h2>` share the same text ("KOKOKS", "DOS TRES", "KRIPYPAPI", "RESERVE A TABLE"). Intentional a11y pattern (h1 for AT, h2 for sighted) — flagged as NIT-level duplication, **not a defect**; noted for completeness. |

### NIT / INFO

- **Brand inventory** (INFO): public pages consistently show `PANLASANG PINOY` wordmark, tagline "THE TASTE OF FILIPINO HOSPITALITY.", footer "Lasang Pinoy. Sarap Pinoy. Sama-sama. · Panlasang Pinoy", "© 2026 Panlasang Pinoy · Cavite State University · DCIT24 Information Management". Public footer credits the **brand**, not "Phasmotaxis Team" (which appears only in `erp-footer.php` for staff portals) — acceptable per brief. "EIMS" appears only as system name (`<title>404 Not Found - EIMS</title>`).
- **assets-external**: PASS — no fetched external resources. Only non-fetching `<link rel="canonical" href="https://eims-cvsu.lyra-on.top">` meta link points off-domain (intentional production canonical; not a runtime dependency).
- **Favicon**: present on all pages (`/assets/images/icons/logo.png`, `rel="icon"` + apple-touch-icon).

## Check-by-check results

| Area | Result |
|------|--------|
| Page loads | PASS — `/`, `/discover`, 3 restaurant pages, `/login`, `/bookings/new` all HTTP 200; unknown path correctly returns HTTP 404 with styled error page. |
| Brand leftovers | **PASS** — no "Lyra Phasma"/"lyraphasma"/"LYRA PHASMA"/stray "Phasmotaxis"/"EIMS Development Team" in visible text on any page incl. `/admin/dashboard`. |
| Expected brand tokens | PASS except tagline missing on `/login` (M4). "Panlasang Pinoy" + tagline present on `/`, `/discover`, all restaurant pages, `/bookings/new`, 404 page. |
| Duplicate UI entries | PASS — no duplicated nav items, footer links, buttons, form fields, or cards. Only the intentional hidden-h1/visible-h2 pattern (m3). |
| Themes (default/lyra/hiraya/katipunan) | Partial — `data-theme` switches correctly on `/` and `/discover`, persists across reload via cookie+localStorage (verified `katipunan` survives reload on both pages). No invisible text (fg≈bg) in any theme. **FAIL**: dark themes break contrast on hardcoded-cream B2C cards on `/` (M2). Discover page passes all 4 themes (worst 4.92:1). `/login` has no theme switcher but `data-theme` still applies via engine. |
| Responsive (320/375/768/1024/1440) | **PASS** — `scrollWidth == innerWidth` (0px overflow) on `/`, `/discover`, restaurant page, `/login` at every width; no clipped nav observed. |
| A11y | Mixed — exactly 1 h1 on all pages except 404 (M3); all `<img>` have `alt`; all inputs/selects labeled; focus-visible indicator present on 6/6 probed controls per page; **no skip-link** (m1); muted-text contrast good on discover/bookings/404/login (~4.9–8.8:1) but sub-AA on home widgets (m2, M2). |
| Text hygiene | PASS — no lorem ipsum, TODO, FIXME, or placeholder leakage in visible text on any page. |
| Asset integrity | **FAIL** — one 404 stylesheet on every page (M1); otherwise all img/script/css responses <400; favicon present; no external runtime URLs. |
| Auth spot-check | PASS — admin login lands on `/admin/dashboard`; brand clean; 1 h1; no overflow at 1440px. |

## Suggested fixes (for parent agent / dev team)

1. Rename link target or file: change `erp-panlasangpinoy.css` → `erp-panlasang.css` in `src/app/Views/layouts/header.php:63` and `auth-header.php` (or rename the file).
2. Make B2C surface vars theme-aware: move `--card-cream`/`--field-ivory`/`--cream-b2c`/`--muted` (app.css `:root` ~L386-400) into per-theme overrides or derive from `--bg-secondary`/`--bg-surface`/`--text-muted` so dark themes don't pair light text with cream cards.
3. Error template: promote `404 Page Not Found` to `<h1>` (demote page chrome heading or add visually-hidden h1).
4. Add skip-link (`<a class="skip-link" href="#main">`) to `layouts/header.php` + `auth-header.php`.
5. Raise `.ref-field label` (#78816f→darker) and review `small` timestamp color to ≥4.5:1 on `--field-ivory`/`--card-cream`.
6. Optional: align `/login` tagline with consumer-facing "The taste of Filipino hospitality." or document the intentional ERP tagline split.
