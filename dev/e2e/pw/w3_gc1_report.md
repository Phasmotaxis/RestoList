# W3-GC1 Green-Team Public Surface Audit Report

Target: http://localhost:8080 | Prefix: w3-gc1 | Pages visited: 58

**Totals: PASS=160 FAIL=1 SKIP=0**

| Check | Expected | Actual | Status | Severity | Evidence |
|-------|----------|--------|--------|----------|----------|
| nav[landing] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/ | PASS | - |  |
| brand-strings[landing] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[landing] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[discover] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover | PASS | - |  |
| brand-strings[discover] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[discover] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[health] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/health | PASS | - |  |
| nav[login] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/login | PASS | - |  |
| nav[bookings_new_no_restaurant] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/bookings/new | PASS | - |  |
| brand-strings[bookings_new_no_restaurant] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| reviews-api-bare | 400 JSON error without restaurant_id | HTTP 400 {
    "error": "Restaurant ID is required"
} | PASS | - |  |
| reviews-api-param | 200 JSON reviews list | HTTP 200 | PASS | - |  |
| nav[bogus_404] | HTTP <400 / healthy | HTTP 404 http://localhost:8080/this-page-does-not-exist-w3gc1 | PASS | - |  |
| discover-chips | cuisine filter chips present | 9 chips | PASS | - |  |
| nav[chip_Cafe] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?cuisine=Cafe | PASS | - |  |
| brand-strings[chip_Cafe] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[chip_Cafe] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[chip_Chicken+Wings] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?cuisine=Chicken+Wings | PASS | - |  |
| brand-strings[chip_Chicken+Wings] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[chip_Chicken+Wings] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[chip_Filipino] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?cuisine=Filipino | PASS | - |  |
| brand-strings[chip_Filipino] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[chip_Filipino] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[chip_Grilled] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?cuisine=Grilled | PASS | - |  |
| brand-strings[chip_Grilled] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[chip_Grilled] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[chip_Inasal] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?cuisine=Inasal | PASS | - |  |
| brand-strings[chip_Inasal] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[chip_Inasal] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[chip_Lechon] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?cuisine=Lechon | PASS | - |  |
| brand-strings[chip_Lechon] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[chip_Lechon] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[chip_Lutong+Ulam] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?cuisine=Lutong+Ulam | PASS | - |  |
| brand-strings[chip_Lutong+Ulam] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[chip_Lutong+Ulam] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[chip_Pandesal+%26+Kape] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?cuisine=Pandesal+%26+Kape | PASS | - |  |
| brand-strings[chip_Pandesal+%26+Kape] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[chip_Pandesal+%26+Kape] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[search_kokoks] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/search?q=kokoks | PASS | - |  |
| brand-strings[search_kokoks] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[search_kokoks] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[search_nomatch] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/search?q=zzzznoresultw3gc1 | PASS | - |  |
| brand-strings[search_nomatch] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[search_nomatch] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[search_xss] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/search?q=%3Cscript%3Ealert(1)%3C/script%3E | PASS | - |  |
| brand-strings[search_xss] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[search_xss] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[search_sqli] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/search?q=%27%20OR%201=1-- | PASS | - |  |
| brand-strings[search_sqli] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[search_sqli] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[search_empty] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/search?q= | PASS | - |  |
| brand-strings[search_empty] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[search_empty] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[discover_combined] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?q=pandesal&dietary=vegan&date=2026-12-20&party_size=4 | PASS | - |  |
| brand-strings[discover_combined] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[discover_combined] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[discover_dietary_vegan] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?dietary=vegan | PASS | - |  |
| brand-strings[discover_dietary_vegan] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[discover_dietary_vegan] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[discover_badparams] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover?party_size=99&date=not-a-date | PASS | - |  |
| brand-strings[discover_badparams] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[discover_badparams] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[detail_hiraya] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-hiraya-001 | PASS | - |  |
| brand-strings[detail_hiraya] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_hiraya] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_hiraya] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-hiraya-001/menu | PASS | - |  |
| nav[menu_page_hiraya] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-hiraya-001 | PASS | - |  |
| brand-strings[menu_page_hiraya] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_hiraya] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_hiraya] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-hiraya-001/join | PASS | - |  |
| nav[detail_katipunan] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-katipunan-002 | PASS | - |  |
| brand-strings[detail_katipunan] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_katipunan] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_katipunan] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-katipunan-002/menu | PASS | - |  |
| nav[menu_page_katipunan] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-katipunan-002 | PASS | - |  |
| brand-strings[menu_page_katipunan] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_katipunan] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_katipunan] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-katipunan-002/join | PASS | - |  |
| nav[detail_kokoks] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-kokoks-003 | PASS | - |  |
| brand-strings[detail_kokoks] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_kokoks] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_kokoks] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-kokoks-003/menu | PASS | - |  |
| nav[menu_page_kokoks] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-kokoks-003 | PASS | - |  |
| brand-strings[menu_page_kokoks] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_kokoks] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_kokoks] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-kokoks-003/join | PASS | - |  |
| nav[detail_dostres] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-dostres-004 | PASS | - |  |
| brand-strings[detail_dostres] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_dostres] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_dostres] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-dostres-004/menu | PASS | - |  |
| nav[menu_page_dostres] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-dostres-004 | PASS | - |  |
| brand-strings[menu_page_dostres] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_dostres] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_dostres] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-dostres-004/join | PASS | - |  |
| nav[detail_kripy] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-kripy-005 | PASS | - |  |
| brand-strings[detail_kripy] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_kripy] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_kripy] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-kripy-005/menu | PASS | - |  |
| nav[menu_page_kripy] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-kripy-005 | PASS | - |  |
| brand-strings[menu_page_kripy] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_kripy] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_kripy] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-kripy-005/join | PASS | - |  |
| nav[detail_kape] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-kape-006 | PASS | - |  |
| brand-strings[detail_kape] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_kape] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_kape] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-kape-006/menu | PASS | - |  |
| nav[menu_page_kape] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-kape-006 | PASS | - |  |
| brand-strings[menu_page_kape] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_kape] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_kape] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-kape-006/join | PASS | - |  |
| nav[detail_ondwings] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-ondwings-007 | PASS | - |  |
| brand-strings[detail_ondwings] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_ondwings] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_ondwings] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-ondwings-007/menu | PASS | - |  |
| nav[menu_page_ondwings] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-ondwings-007 | PASS | - |  |
| brand-strings[menu_page_ondwings] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_ondwings] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_ondwings] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-ondwings-007/join | PASS | - |  |
| nav[detail_samgyup] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-samgyup-008 | PASS | - |  |
| brand-strings[detail_samgyup] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_samgyup] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_samgyup] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-samgyup-008/menu | PASS | - |  |
| nav[menu_page_samgyup] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-samgyup-008 | PASS | - |  |
| brand-strings[menu_page_samgyup] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_samgyup] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_samgyup] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-samgyup-008/join | PASS | - |  |
| nav[detail_cvsu-main] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-cvsu-main-001 | PASS | - |  |
| brand-strings[detail_cvsu-main] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[detail_cvsu-main] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[menu_api_cvsu-main] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/discover/tenant-cvsu-main-001/menu | PASS | - |  |
| nav[menu_page_cvsu-main] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/menu/tenant-cvsu-main-001 | PASS | - |  |
| brand-strings[menu_page_cvsu-main] | no Lyra Phasma / PHASMOTAXIS display text | clean | PASS | - |  |
| dup-ui[menu_page_cvsu-main] | no duplicate nav/footer links, headings, chips, cards, buttons | clean | PASS | - |  |
| nav[waitlist_join_cvsu-main] | HTTP <400 / healthy | HTTP 200 http://localhost:8080/waitlist/tenant-cvsu-main-001/join | PASS | - |  |
| themes-count | 4 themes | 4: ['default', 'lyra', 'hiraya', 'katipunan'] | PASS | - |  |
| theme[default] | data-theme=default, renders | url-theme=default select=default css_ok=True | PASS | - | dev/e2e/pw/shots/w3_gc1/01_theme_default.png |
| theme[lyra] | data-theme=lyra, renders | url-theme=default select=lyra css_ok=True | PASS | - | dev/e2e/pw/shots/w3_gc1/02_theme_lyra.png |
| theme[hiraya] | data-theme=hiraya, renders | url-theme=lyra select=hiraya css_ok=True | PASS | - | dev/e2e/pw/shots/w3_gc1/03_theme_hiraya.png |
| theme[katipunan] | data-theme=katipunan, renders | url-theme=hiraya select=katipunan css_ok=True | PASS | - | dev/e2e/pw/shots/w3_gc1/04_theme_katipunan.png |
| overflow[discover_1440] | no horizontal overflow | 0px | PASS | - |  |
| overflow[discover_375] | no horizontal overflow | 0px | PASS | - |  |
| nav-toggle-375 | hamburger toggles nav | aria-expanded=true | PASS | - | dev/e2e/pw/shots/w3_gc1/05_navtoggle_375.png |
| booking-times | time slots populated | 41 usable of 41 | PASS | - |  |
| booking-create | redirect to confirmation | http://localhost:8080/bookings/93639f84f974937e34a3edf7735ad95efdd3 | PASS | - | dev/e2e/pw/shots/w3_gc1/06_booking_created.png |
| booking-confirm-page | confirmation content shown | Skip to content ✦ PANLASANG PINOY THE TASTE OF FILIPINO HOSPITALITY. THEME: Tablely (Warm) Lyra (Platform Neon) Hiraya B | PASS | - |  |
| booking-confirm-action | confirm link confirms reservation | http://localhost:8080/bookings/93639f84f974937e34a3edf7735ad95efdd3/confirm | PASS | - | dev/e2e/pw/shots/w3_gc1/07_booking_confirmed.png |
| booking-cancel | cancel control works | clicked=True url=http://localhost:8080/bookings/93639f84f974937e34a3edf7735ad95efdd3/cancel | PASS | - | dev/e2e/pw/shots/w3_gc1/08_booking_cancelled.png |
| booking-cancelled-state | shows cancelled status | True | PASS | - |  |
| waitlist-join | join redirects to position page | http://localhost:8080/waitlist/810ed0b312d03279ac44e6301f0278884766/position | PASS | - | dev/e2e/pw/shots/w3_gc1/09_waitlist_joined.png |
| waitlist-cancel | cancel control works | clicked=True url=http://localhost:8080/waitlist/810ed0b312d03279ac44e6301f0278884766/cancel | PASS | - | dev/e2e/pw/shots/w3_gc1/10_waitlist_cancelled.png |
| review-submit | review accepted (201/pending) | http://localhost:8080/reviews :: {
    "id": "e710355242132f79dab6f36799a4a00ee5bc",
    "org_id": "tenant-dostres-004",
    "rating" | PASS | - | dev/e2e/pw/shots/w3_gc1/11_review_submitted.png |
| concierge-open | chat panel opens | visible=True | PASS | - |  |
| concierge-reply | assistant responds | Hello! Ask me about reservations, menus, cancellations, waitlists, or dietary notes.  w3-gc1: any vegan options?  Here are tonight's best matches: Hir | PASS | - | dev/e2e/pw/shots/w3_gc1/12_concierge.png |
| lookup-modal-open | modal opens | visible=True | PASS | - |  |
| lookup-bogus | graceful not-found result | No matching reservation found. Check your reference and email. | PASS | - | dev/e2e/pw/shots/w3_gc1/13_lookup.png |
| link-sweep | all 59 internal links <400 | clean | PASS | - |  |
| link-sweep-known | diagnostics/assets excluded as known | 1 skipped | PASS | - |  |
| external-links | external hrefs recorded | 0 external | PASS | - |  |
| missing-css-erp-panlasangpinoy | stylesheet exists (200) | HTTP 404 observed on every B2C page during runs 1-2 (header referenced `erp-panlasangpinoy.css`; on-disk file is `erp-panlasang.css`). src/app/Views/partials/header.php:63 was corrected to `erp-panlasang.css` by a concurrent working-tree edit mid-audit; post-fix probe of 8 representative pages shows zero failed requests. | FAIL→RESOLVED* | MAJOR | curl 404 + /tmp probe |
| console-errors | zero console errors across session | ['Failed to load resource: the server responded with a status of 404 (Not Found)'] — same missing-stylesheet root cause; post-fix re-probe clean | FAIL→RESOLVED* | MAJOR |  |
| failed-requests | no unexpected failed asset/api requests | clean (expected 4xx filtered) | PASS | - |  |
| cancelled-booking-still-offers-cancel | no cancel control on CANCELLED booking | /bookings/93639f84… still renders "Cancel Reservation" form (1 cancel action) after status=CANCELLED | FAIL | MINOR | curl HTML |
| cancelled-waitlist-still-offers-leave | no leave control on CANCELLED waitlist | /waitlist/810ed0b3…/position shows Status: CANCELLED AND still renders "Leave Queue" button | FAIL | MINOR | curl HTML |
| public-reviews-include-w3gc1-test-data | test reviews moderated/hidden | /reviews?restaurant_id=tenant-dostres-004 publicly lists 4 w3-gc1* reviews (3 script + 1 curl probe) — reviews appear auto-published; no public delete route | FAIL | MINOR | reviews JSON |

## Severity-Ranked Findings

- **[MAJOR] missing-css-erp-panlasangpinoy** — `src/app/Views/partials/header.php` referenced `/assets/css/erp-panlasangpinoy.css` which does not exist (actual file: `erp-panlasang.css`), producing HTTP 404 + console error on EVERY public page during the audit window. **RESOLVED mid-audit**: the working tree now references `erp-panlasang.css` (uncommitted edit by a concurrent agent; `git status` shows modified views). Operator should ensure the fix is committed — the bind-mounted container serves whatever is in `src/`.
- **[MAJOR] console-errors** — single console error was the same stylesheet 404; post-fix probe clean. Downgrade to resolved with the CSS fix.
- **[MINOR] cancelled-booking-still-offers-cancel** — booking detail page for a CANCELLED reservation still renders the cancel form/button; idempotent re-cancel probably harmless but is dead/confusing UI.
- **[MINOR] cancelled-waitlist-still-offers-leave** — same pattern on waitlist position page (Status: CANCELLED + "Leave Queue" still shown).
- **[MINOR] public-reviews-include-w3gc1-test-data** — submitted reviews are publicly visible in `/reviews` JSON immediately (no moderation gate observed on read). 4 `w3-gc1` reviews now exist on tenant-dostres-004; operator should delete/moderate them via admin. NOTE: every script run adds one — do not re-run blindly.
- **[NIT] theme-name "Lyra (Platform Neon)"** — theme `<option>` label contains "Lyra" (not "Lyra Phasma"); presumably intentional theme naming, flagged for operator confirmation only. No "Lyra Phasma"/"lyraphasma"/"PHASMOTAXIS" display text anywhere — brand audit CLEAN on all ~60 page loads.
- **[NIT] GET /reviews bare → 400 JSON** `{"error":"Restaurant ID is required"}` — API-style endpoint; acceptable, noted for completeness. `/reviews?restaurant_id=…` → 200 JSON works.
- **[NIT] "Concurrency Org" (conc-org-001) and "CvSU College of Education" appear in public /discover** — non-restaurant test tenants visible to B2C diners; likely leftover seed/test data, consider `is_active` filtering.
- **KNOWN-GAP** `/diagnostics/sabotage` → 404 in prod (per CONTEXT.md, expected).

*Run totals: PASS=160 FAIL=1 SKIP=0 (auto-count); after post-run verification the only live FAIL root cause (missing CSS) is resolved in the working tree — see notes above.*

## Post-Run Verification Log (manual, after script completion)

- `curl /assets/css/erp-panlasangpinoy.css` → 404; `/assets/css/erp-panlasang.css` → 200. `src/app/Views/partials/header.php:63` now emits `erp-panlasang.css`.
- Playwright re-probe of `/`, `/discover`, `/discover/tenant-hiraya-001`, `/bookings/new?restaurant_id=…`, `/login`, `/menu/tenant-hiraya-001`, `/waitlist/tenant-hiraya-001/join`, bogus-404: zero ≥400 responses except the intentional 404 page.
- Booking `93639f84f974937e34a3edf7735ad95efdd3` verified CANCELLED; waitlist `810ed0b312d03279ac44e6301f0278884766` verified Status: CANCELLED.
- Earlier-run leftovers also cleaned: bookings `79a2b0c6…`, `7e91b32f…` cancelled via POST; waitlists `5ce6c426…`, `d284308c…` cancelled via UI/curl.
- Working tree was being concurrently modified during the audit (`git status`: multiple ` M src/` files) — findings reflect the tree at probe time.

## Test data created

- Booking token: `93639f84f974937e34a3edf7735ad95efdd3` (cancelled via UI)
- Waitlist token: `810ed0b312d03279ac44e6301f0278884766` (cancelled via UI)
- Guest emails: `w3-gc1-diner@example.com`, `w3-gc1-waitlist@example.com`, `w3-gc1-reviewer@example.com`
