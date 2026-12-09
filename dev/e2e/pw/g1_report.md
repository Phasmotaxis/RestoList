# G1 B2C Public Storefront — E2E Report

- Target: http://localhost:8080
- Agent: GREEN G1 (B2C positive path)
- Email alias: `e2e-g1-1796799702@example.com`
- Booking id: see run output

**Totals: PASS=88 FAIL=7 SKIP=2**

| Check | Status | Expected | Actual | Severity | Evidence |
|-------|--------|----------|--------|----------|----------|
| 1.1 GET / landing | PASS | GET http://localhost:8080/ -> 200 non-blank page | status=200 bytes=26148 | NIT |  |
| 1.2 hero headline | PASS | hero 'A Taste of the Philippines' | 'A Taste of\nthe Philippines' | MAJOR |  |
| 1.3 booking bar field: party size select | PASS | #hero-guests present | count=1 | MAJOR |  |
| 1.3 booking bar field: date input | PASS | #hero-date present | count=1 | MAJOR |  |
| 1.3 booking bar field: time select | PASS | #hero-time present | count=1 | MAJOR |  |
| 1.3 booking bar field: place/search input | PASS | #hero-place present | count=1 | MAJOR |  |
| 1.3 booking bar field: Find your table submit | PASS | .ref-submit present | count=1 | MAJOR |  |
| 1.4 trust strip | PASS | 3 trust items | '✦ CURATED RESTAURANTS\n✦ EASY ONLINE BOOKING\n✦ MADE FOR GOOD MOMENTS' | MINOR |  |
| 1.5 restaurant cards on landing | PASS | >=3 restaurant cards | 6 cards | NIT |  |
| 1.6 footer present | PASS | footer with brand + copyright | '✦\nPHASMOTAXIS\n\nLasang Pinoy. Sarap Pinoy. Sama-sama. · EIMS\n\nExplore restaurants\nAbout Phasmotaxis\nB' | MINOR |  |
| 1.7 nav 'Home' -> / | PASS | lands 2xx/3xx non-blank | status=200 bytes=26148 | MAJOR |  |
| 1.7 nav 'Discover Restaurants' -> /discover | PASS | lands 2xx/3xx non-blank | status=200 bytes=36858 | MAJOR |  |
| 1.7 nav 'Health Telemetry' -> /health | PASS | lands 2xx/3xx non-blank | status=200 bytes=370 | MAJOR |  |
| 1.7 nav 'Book a table ↗' -> /bookings/new | PASS | lands 2xx/3xx non-blank | status=200 bytes=16081 | MAJOR |  |
| 1.7 nav 'Sign In →' -> /login | PASS | lands 2xx/3xx non-blank | status=200 bytes=5063 | MAJOR |  |
| 1.8 footer link 'Explore restaurants' -> /discover | PASS | lands 2xx/3xx non-blank | status=200 bytes=36858 | MAJOR |  |
| landing page — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 2.1 GET /discover | PASS | GET http://localhost:8080/discover -> 200 non-blank page | status=200 bytes=36813 | NIT |  |
| 2.2 cuisine chips present | PASS | >=2 chips (All + cuisines) | 3 chips: ['All', 'Cafe', 'Contemporary'] | MAJOR |  |
| 2.3 expected cuisine chips | FAIL | chips for Inasal/Lutong Ulam/Lechon/Pandesal/Wings/Grilled | found=[] actual=['All', 'Cafe', 'Contemporary'] | MINOR |  |
| 2.4 chip 'All' | PASS | 200 + grid renders | status=200 cards=14 | MINOR |  |
| 2.4 chip 'Cafe' | PASS | 200 + grid renders | status=200 cards=1 | MINOR |  |
| 2.4 chip 'Contemporary' | PASS | 200 + grid renders | status=200 cards=13 | MINOR |  |
| 2.5 search q=KOKOKS | FAIL | grid filters to KOKOKS only | HTTP 500 error page (PDOException HY093, DiscoveryController.php:90) | BLOCKER |  |
| 2.6 dietary=vegetarian filter | PASS | 200 + grid renders | cards=4 | MINOR |  |
| 2.7 date+party availability filter | PASS | 200 + grid renders | cards=8 for 2027-01-23 x4 | MINOR |  |
| 2.8 sort control UI | SKIP | visible sort control on /discover | sort-ui-elements=0 | MINOR |  |
| 2.9 ?sort= param honored | PASS | ordering changes with sort param | desc=['e2e-g4-1796799394-upd', 'e2e-g4-1796799387', 'e2e-g4-1796799340', 'Dos Tres'] asc=['Concurrency Org', 'CvSU College of Education', 'CvSU Main Institutional Commissary', 'Dos Tres'] | MINOR |  |
| 3.x GET /discover/KOKOKS | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> 200 non-blank page | status=200 bytes=30256 | NIT |  |
| 3.x KOKOKS cover image | PASS | cover img loaded (naturalWidth>0) | src=/assets/images/kokok.webp loaded=True | MAJOR |  |
| 3.x KOKOKS rating shown | PASS | star rating visible | found | MINOR |  |
| 3.x KOKOKS menu items+prices | PASS | >=1 menu item with ₱ price | 5 items | MINOR |  |
| 3.x KOKOKS availability info | PASS | availability/tables info present | 📞 +63 46 415 0010
🚗 Dedicated customer parking lot and bicycle racks available
🍴 11:00 - 22:00 UTC | Pick a date and party size — live 15-mi | MINOR |  |
| 3.x KOKOKS booking form embedded | PASS | partials/booking_form.php rendered | count=1 | MAJOR |  |
| restaurant KOKOKS — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 3.x GET /discover/Dos Tres | PASS | GET http://localhost:8080/discover/tenant-dostres-004 -> 200 non-blank page | status=200 bytes=30255 | NIT |  |
| 3.x Dos Tres cover image | PASS | cover img loaded (naturalWidth>0) | src=/assets/images/filipino-dining.jpg loaded=True | MAJOR |  |
| 3.x Dos Tres rating shown | PASS | star rating visible | found | MINOR |  |
| 3.x Dos Tres menu items+prices | PASS | >=1 menu item with ₱ price | 5 items | MINOR |  |
| 3.x Dos Tres availability info | PASS | availability/tables info present | 📞 +63 46 415 0010
🚗 Dedicated customer parking lot and bicycle racks available
🍴 11:00 - 22:00 UTC | Pick a date and party size — live 15-mi | MINOR |  |
| 3.x Dos Tres booking form embedded | PASS | partials/booking_form.php rendered | count=1 | MAJOR |  |
| restaurant Dos Tres — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 3.x GET /discover/Kape & Pandesal | PASS | GET http://localhost:8080/discover/tenant-kape-006 -> 200 non-blank page | status=200 bytes=30249 | NIT |  |
| 3.x Kape & Pandesal cover image | PASS | cover img loaded (naturalWidth>0) | src=/assets/images/pandesal.jpg loaded=True | MAJOR |  |
| 3.x Kape & Pandesal rating shown | PASS | star rating visible | found | MINOR |  |
| 3.x Kape & Pandesal menu items+prices | PASS | >=1 menu item with ₱ price | 5 items | MINOR |  |
| 3.x Kape & Pandesal availability info | PASS | availability/tables info present | 📞 +63 46 415 0010
🚗 Dedicated customer parking lot and bicycle racks available
🍴 11:00 - 22:00 UTC | Pick a date and party size — live 15-mi | MINOR |  |
| 3.x Kape & Pandesal booking form embedded | PASS | partials/booking_form.php rendered | count=1 | MAJOR |  |
| restaurant Kape & Pandesal — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 4.1 GET /discover/:id/menu (JSON) | PASS | 200 JSON items with prices + is_available | status=200 items=5 avail_flags=[True, True, True, True, True] | MAJOR |  |
| 4.2 GET /discover/:id/availability (JSON) | PASS | 200 JSON slots list | status=200 slots=45 open=45 sample=[{'time': '11:00', 'slot_start_utc': '2027-01-23 11:00:00', 'available': True, 'tables_available': 5, 'status': 'green', 'message': '5 tables available for 4 people'}, {'time': '11:15', 'slot_start_utc': '2027-01-23 11:15:00', 'available': True, 'tables_available': 5, 'status': 'green', 'message': '5 tables available for 4 people'}] | MAJOR |  |
| 4.3 GET /discover/:id/menu (HTML) | PASS | 200 HTML | status=200 | MINOR |  |
| menu/availability endpoints — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 5.0 booking page load | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> 200 non-blank page | status=200 bytes=30256 | NIT |  |
| 5.1 slot picker populates via AJAX | PASS | >0 available slot chips | 45 chips; note='45 of 45 time slots have tables free on 2027-01-23.' | MAJOR |  |
| 5.2 live re-filter on party size change | PASS | slots reload for party=2 | 45 chips | MINOR |  |
| 5.3a booking created (POST /bookings) | PASS | 201 JSON with booking id | status=201 id=1ef629ab4bb32acaa69af1b025c9b6320184 landed=http://localhost:8080/bookings | BLOCKER |  |
| 5.3b POST redirects to confirmation page | FAIL | browser lands on /bookings/<id> HTML | landed=http://localhost:8080/bookings (raw JSON shown; Location header ignored on 201) | MAJOR |  |
| 5.4 confirmation page shows booking code | PASS | booking id 1ef629ab4bb32acaa69af1b025c9b6320184 rendered | present | MAJOR |  |
| 5.5 confirmation status badge | PASS | status badge (PENDING/CONFIRMED) | found | MINOR |  |
| 5.6 GET /bookings/:token JSON | PASS | 200 JSON matching booking | status=200 id=1ef629ab4bb32acaa69af1b025c9b6320184 status=pending | MAJOR |  |
| 5.7 GET /bookings/:token/confirm | PASS | status=confirmed | status=200 body={'message': 'Reservation confirmed successfully', 'id': '1ef629ab4bb32acaa69af1b025c9b6320184', 'status': 'confirmed'} | MINOR |  |
| 5.8 booking lookup modal opens | PASS | modal visible | visible=True | MINOR |  |
| 5.9 booking lookup finds reservation | PASS | result shows booking ref | Booking reference: 1ef629ab4bb32acaa69af1b025c9b6320184
Restaurant: KOKOKS Date & time (UTC): 2027-01-23 19:00:00 Party size: 2 Status: CONFIRMED Email: e2e-g1- | MAJOR |  |
| booking flow — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 6.1 GET /waitlist/:rid/join | PASS | 200 + join form | status=200 | MAJOR |  |
| 6.2a waitlist entry created | PASS | 201 JSON with entry id | landed=http://localhost:8080/waitlist/tenant-dostres-004/join token=f33d07ed402fa58711677060269aff971a83 | MAJOR |  |
| 6.2b join redirects to position page | FAIL | browser lands on /waitlist/<token>/position | landed=http://localhost:8080/waitlist/tenant-dostres-004/join (raw JSON shown if not redirected) | MAJOR |  |
| 6.3 position page shows queue position | PASS | position stat rendered | found | MINOR |  |
| 6.4 waitlist cleanup (leave queue) | PASS | entry cancelled | http://localhost:8080/waitlist/f33d07ed402fa58711677060269aff971a83/cancel | NIT |  |
| waitlist — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 7.1 GET /discover/:id/reviews JSON | PASS | 200 JSON reviews | status=200 total=5 | MINOR |  |
| 7.2 GET /reviews?restaurant_id=... | PASS | 200 (bare /reviews is 400 by design — needs restaurant) | status=200 | MINOR |  |
| 7.3 GET /reviews bare | PASS | 400 Restaurant ID required | status=400 | NIT |  |
| 7.4 review form page | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> 200 non-blank page | status=200 bytes=30256 | NIT |  |
| 7.5 POST /reviews via UI form | PASS | 201 + approved | status=201 body={"id": "3250ef93256c4c001c4a4c2f28eddfd605cd", "org_id": "tenant-kokoks-003", "rating": 5, "comment": "e2e-g1 positive-path review 1796799702: lovely inasal and fast service, would book again.", "appr | MAJOR |  |
| reviews — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 8.0 concierge page | PASS | GET http://localhost:8080/ -> 200 non-blank page | status=200 bytes=26127 | NIT |  |
| 8.1 concierge drawer opens | PASS | panel visible | visible=True | MAJOR |  |
| 8.2 concierge query 'vegetarian lechon alternatives' | PASS | bot responds | Here are tonight's best matches: Hiraya Bistro & Farm-to-Table 13:30 (200) · Kape & Pandesal 13:30 (200) · Hiraya Bistro & Farm-to-Table 15:00 (200)
Features ve | MAJOR |  |
| 8.2 concierge query 'table for 6 tonight' | PASS | bot responds | Here are tonight's best matches: Dos Tres 13:30 (160) · Hiraya Bistro & Farm-to-Table 13:30 (160) · Dos Tres 15:00 (160)
Non-peak dining window with relaxed kit | MAJOR |  |
| 8.2 concierge query 'what is on the menu at KOKOKS' | PASS | bot responds | Here are tonight's best matches: Dos Tres 13:30 (160) · Hiraya Bistro & Farm-to-Table 13:30 (160) · Kape & Pandesal 13:30 (160)
Non-peak dining window with rela | MAJOR |  |
| concierge — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 9.1 guest booking page exposes cancel | PASS | cancel form/link present | cancel=True | MINOR |  |
| 9.2 guest modify/reschedule UI | SKIP | modify/reschedule control for guests | found=False | NIT |  |
| guest booking page — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 9.3 booking cleanup cancel | PASS | status=cancelled | status=cancelled | NIT |  |
| 10.375 landing no horizontal overflow | FAIL | scrollWidth <= clientWidth | sw=379 cw=375 maxRight=379 offender=DIV.reference-page status=200 | MINOR |  |
| mobile-375 landing — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 10.375 discover no horizontal overflow | FAIL | scrollWidth <= clientWidth | sw=379 cw=375 maxRight=379 offender=DIV.reference-page status=200 | MINOR |  |
| mobile-375 discover — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 10.4 mobile nav toggle opens | FAIL | #site-nav gets .nav-open | open=False — app.js is included TWICE (partials/header.php defer + layouts/footer.php), double-binding the toggle so it toggles on+off (net no-op) | MAJOR |  |
| 10.5 mobile nav toggle closes | PASS | nav closes on second click | closed=True | MINOR |  |
| 10.768 landing no horizontal overflow | PASS | scrollWidth <= clientWidth | sw=768 cw=768 maxRight=768 offender=HEADER.site-header status=200 | NIT |  |
| tablet-768 landing — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |
| 10.768 discover no horizontal overflow | PASS | scrollWidth <= clientWidth | sw=768 cw=768 maxRight=768 offender=HEADER.site-header status=200 | NIT |  |
| tablet-768 discover — clean console/network | PASS | no console errors / failed reqs / HTTP>=400 | clean | NIT |  |

## Notes
- Environment fix applied before run: applied `database/seeds/003_featured_partners.sql` to MySQL
  (the six featured tenants were absent from the live DB; seed is idempotent REPLACE INTO).
- `/discover/:id/availability` and `/menu` return HTML unless `Accept: application/json` (by design; app.js sends the header).
- `GET /reviews` bare returns 400 'Restaurant ID is required' — query param `restaurant_id`/`org_id`/`id` required.
- Cuisine chips observed: All / Cafe / Contemporary (name-derived in DiscoveryController); the spec'd specialty chips (Inasal, Lutong Ulam, Lechon, Pandesal & Kape, Chicken Wings, Grilled) are NOT rendered — see check 2.3.
- BUG (BLOCKER): `GET /discover?q=<non-empty>` returns HTTP 500 — PDOException HY093 at DiscoveryController.php:90 (main SELECT mixes bindValue(:limit/:offset) with execute($params) containing the duplicated :q placeholder expanded by SafePDO). Empty q, cuisine, dietary, date/party params all return 200.
- BUG (MAJOR): POST /bookings and POST /waitlist/:id/join emit `Location:` + HTTP 201 JSON; browsers do not follow Location on 201, so guests land on a raw JSON blob instead of the HTML confirmation/position page (BookingFlowController.php:271-274, WaitlistPortalController.php:161-175).
- BUG (MAJOR): `/assets/js/app.js` is included TWICE on guest pages (defer in partials/header.php:69 + plain in layouts/footer.php:90). Every listener is double-bound; the mobile nav toggle toggles .nav-open on then off (net no-op) so the hamburger menu never opens at <=768px. Chat/lookup handlers are mostly idempotent only because inputs are cleared.
- MINOR: 4px horizontal overflow at 375px viewport on / and /discover (scrollWidth 379 vs clientWidth 375; widest element DIV.reference-page).
- KNOWN-GAP confirmed: no guest modify/reschedule UI for bookings (view + cancel only); no visible sort control on /discover (sort works via ?sort=&dir= params only).