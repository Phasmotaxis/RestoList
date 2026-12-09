# R3 UI/UX Adversarial Report

Run: 2026-12-09 15:12:06 | BASE=http://localhost:8080

**PASS=309 FAIL=42 SKIP=0 INFO=12 TOTAL=363**

| # | Check | Status | Expected | Actual | Severity | Evidence |
|---|-------|--------|----------|--------|----------|----------|
| 1 | home / | PASS | GET http://localhost:8080/ -> (200,) non-blank | status=200 bytes=26080 | NIT |  |
| 2 | home / link a '✦ PHASMOTAXIS ENTERPRISE INFORMATION MANAGEMENT SYSTEM' href=/ cls=brand | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 3 | home / link a 'Home' href=/ cls=nav-item | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 4 | home / link a 'Discover Restaurants' href=/discover cls=nav-item | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 5 | home / link a 'Health Telemetry' href=/health cls=nav-item | PASS | href resolves <400 | GET /health -> 200 | NIT |  |
| 6 | home / link a 'Book a table ↗' href=/bookings/new cls=nav-item nav-item-primary | PASS | href resolves <400 | GET /bookings/new -> 200 | NIT |  |
| 7 | home / link a 'Sign In →' href=/login cls=nav-item | PASS | href resolves <400 | GET /login -> 200 | NIT |  |
| 8 | home / link a 'Explore the collection ↗' href=/discover cls=ref-inline-link | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 9 | home / link a 'View all restaurants' href=/discover cls=ref-filter | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 10 | home / link a 'Cafe & Kape' href=/discover/tenant-hiraya-001 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-hiraya-001 -> 200 | NIT |  |
| 11 | home / link a 'Hiraya Bistro & Farm-to-Table' href=/discover/tenant-hiraya-001 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-hiraya-001 -> 200 | NIT |  |
| 12 | home / link a 'View & book' href=/bookings/new?restaurant_id=tenant-hiraya-001 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-hiraya-001 -> 200 | NIT |  |
| 13 | home / link a 'Filipino' href=/discover/tenant-kokoks-003 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-kokoks-003 -> 200 | NIT |  |
| 14 | home / link a 'KOKOKS' href=/discover/tenant-kokoks-003 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-kokoks-003 -> 200 | NIT |  |
| 15 | home / link a 'View & book' href=/bookings/new?restaurant_id=tenant-kokoks-003 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-kokoks-003 -> 200 | NIT |  |
| 16 | home / link a 'Filipino' href=/discover/tenant-dostres-004 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-dostres-004 -> 200 | NIT |  |
| 17 | home / link a 'Dos Tres' href=/discover/tenant-dostres-004 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-dostres-004 -> 200 | NIT |  |
| 18 | home / link a 'View & book' href=/bookings/new?restaurant_id=tenant-dostres-004 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-dostres-004 -> 200 | NIT |  |
| 19 | home / link a 'Cafe & Kape' href=/discover/tenant-kape-006 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-kape-006 -> 200 | NIT |  |
| 20 | home / link a 'Kape & Pandesal' href=/discover/tenant-kape-006 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-kape-006 -> 200 | NIT |  |
| 21 | home / link a 'View & book' href=/bookings/new?restaurant_id=tenant-kape-006 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-kape-006 -> 200 | NIT |  |
| 22 | home / link a 'Filipino' href=/discover/tenant-kripy-005 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-kripy-005 -> 200 | NIT |  |
| 23 | home / link a 'KripyPapi' href=/discover/tenant-kripy-005 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-kripy-005 -> 200 | NIT |  |
| 24 | home / link a 'View & book' href=/bookings/new?restaurant_id=tenant-kripy-005 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-kripy-005 -> 200 | NIT |  |
| 25 | home / link a 'Korean Grill' href=/discover/tenant-samgyup-008 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-samgyup-008 -> 200 | NIT |  |
| 26 | home / link a 'Samgyup sa Farm Fresca Indang' href=/discover/tenant-samgyup-008 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-samgyup-008 -> 200 | NIT |  |
| 27 | home / link a 'View & book' href=/bookings/new?restaurant_id=tenant-samgyup-008 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-samgyup-008 -> 200 | NIT |  |
| 28 | home / link a 'See all restaurants →' href=/discover cls=btn secondary | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 29 | home / link a 'Write a review ↗' href=/discover cls=ref-review-button | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 30 | home / link a 'Trigger Panel Sabotage Test →' href=/diagnostics/sabotage cls= | PASS | href resolves (sabotage probe 404/500 expected) | GET /diagnostics/sabotage -> 404 | NIT |  |
| 31 | home / link a '✦ PHASMOTAXIS' href=/ cls=ref-mark footer-brand | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 32 | home / link a 'Explore restaurants' href=/discover cls= | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 33 | home / link a 'About Phasmotaxis' href=/#about cls= | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 34 | home / link a 'Book a table' href=/bookings/new cls= | PASS | href resolves <400 | GET /bookings/new -> 200 | NIT |  |
| 35 | home / control button 'Ask the dining assistant' href=- cls=ref-footer-link-btn | PASS | observable effect | effect url / -> / | NIT |  |
| 36 | home / control button 'Find my booking' href=- cls=ref-footer-link-btn | PASS | observable effect | effect url / -> / | NIT |  |
| 37 | home / link a 'Staff & admin sign in' href=/login cls= | PASS | href resolves <400 | GET /login -> 200 | NIT |  |
| 38 | home / control button '×' href=- cls=close | PASS | observable effect | effect url / -> / | NIT |  |
| 39 | home / control button '✦ Ask us' href=- cls=guest-chat-launch | PASS | observable effect | effect url / -> / | NIT |  |
| 40 | home / control sweep summary | PASS | all controls produce effect | tested=38 dead=0 skipped_submit=True | NIT |  |
| 41 | home / — asset integrity | PASS | all assets 200 + image/* for imgs | all ok | NIT |  |
| 42 | home / — zero external URLs | PASS | no external URLs | 11 imgs, 7 css, 2 js checked | NIT |  |
| 43 | home / — canonical URL | INFO | canonical matches deployment origin | canonical=https://eims-cvsu.lyra-on.top/ | NIT |  |
| 44 | home / — zero inline style/handlers | PASS | 0 style= attrs, 0 on* handlers | clean | NIT |  |
| 45 | home / — no duplicate script includes | PASS | each script[src] loaded once | clean | NIT |  |
| 46 | home / — heading hierarchy | PASS | >=1 h1, no skipped levels | {"h1s": 1, "skips": [], "total": 14} | MINOR |  |
| 47 | home / — a11y labels/alt/text | PASS | all imgs have alt; buttons have discernible text | {"badInputs": [], "nBadInputs": 0, "badImgs": [], "nBadImgs": 0, "emptyBtns": [], "nEmptyBtns": 0} | MINOR |  |
| 48 | home / — contrast spot check | PASS | body/key text >=4.5:1 | [{"sel": "body", "ratio": 14.94, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".ref-hero h1", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".site-footer", "ratio": 8.97, "color": "rgb(197, 208, 192)", "size": "14px", "weight": "400"}, {"sel": "main p", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": "h2", "ratio": 9.83, "color": "rgb(41, 70, 47)", "size": "41.6px", "weight": "500"}] | NIT |  |
| 49 | home / — contrast skipped (media bg) | INFO | n/a | [{"sel": ".ref-hero h1", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": "main p", "skipped": "image/gradient background \u2014 ratio not computable"}] | NIT |  |
| 50 | home / — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 51 | discover | PASS | GET http://localhost:8080/discover -> (200,) non-blank | status=200 bytes=37329 | NIT |  |
| 52 | discover link a '✦ PHASMOTAXIS ENTERPRISE INFORMATION MANAGEMENT SYSTEM' href=/ cls=brand | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 53 | discover link a 'Home' href=/ cls=nav-item | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 54 | discover link a 'Discover Restaurants' href=/discover cls=nav-item | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 55 | discover link a 'Health Telemetry' href=/health cls=nav-item | PASS | href resolves <400 | GET /health -> 200 | NIT |  |
| 56 | discover link a 'Book a table ↗' href=/bookings/new cls=nav-item nav-item-primary | PASS | href resolves <400 | GET /bookings/new -> 200 | NIT |  |
| 57 | discover link a 'Sign In →' href=/login cls=nav-item | PASS | href resolves <400 | GET /login -> 200 | NIT |  |
| 58 | discover link a 'All' href=/discover cls=ref-filter chip active | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 59 | discover link a 'Cafe' href=/discover?cuisine=Cafe cls=ref-filter chip | PASS | href resolves <400 | GET /discover?cuisine=Cafe -> 200 | NIT |  |
| 60 | discover link a 'Chicken Wings' href=/discover?cuisine=Chicken+Wings cls=ref-filter chip | PASS | href resolves <400 | GET /discover?cuisine=Chicken+Wings -> 200 | NIT |  |
| 61 | discover link a 'Filipino' href=/discover?cuisine=Filipino cls=ref-filter chip | PASS | href resolves <400 | GET /discover?cuisine=Filipino -> 200 | NIT |  |
| 62 | discover link a 'Grilled' href=/discover?cuisine=Grilled cls=ref-filter chip | PASS | href resolves <400 | GET /discover?cuisine=Grilled -> 200 | NIT |  |
| 63 | discover link a 'Inasal' href=/discover?cuisine=Inasal cls=ref-filter chip | PASS | href resolves <400 | GET /discover?cuisine=Inasal -> 200 | NIT |  |
| 64 | discover link a 'Lechon' href=/discover?cuisine=Lechon cls=ref-filter chip | PASS | href resolves <400 | GET /discover?cuisine=Lechon -> 200 | NIT |  |
| 65 | discover link a 'Lutong Ulam' href=/discover?cuisine=Lutong+Ulam cls=ref-filter chip | PASS | href resolves <400 | GET /discover?cuisine=Lutong+Ulam -> 200 | NIT |  |
| 66 | discover link a 'Pandesal & Kape' href=/discover?cuisine=Pandesal+%26+Kape cls=ref-filter chip | PASS | href resolves <400 | GET /discover?cuisine=Pandesal+%26+Kape -> 200 | NIT |  |
| 67 | discover link a 'Reset Filters' href=/discover cls=btn-secondary | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 68 | discover link a 'Filipino' href=/discover/conc-org-001 cls=foodcover | PASS | href resolves <400 | GET /discover/conc-org-001 -> 200 | NIT |  |
| 69 | discover link a 'Concurrency Org' href=/discover/conc-org-001 cls=link-plain | PASS | href resolves <400 | GET /discover/conc-org-001 -> 200 | NIT |  |
| 70 | discover link a 'View & book' href=/bookings/new?restaurant_id=conc-org-001 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=conc-org-001 -> 200 | NIT |  |
| 71 | discover link a 'Waitlist' href=/waitlist/conc-org-001/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/conc-org-001/join -> 200 | NIT |  |
| 72 | discover link a 'Filipino' href=/discover/tenant-cvsu-educ-002 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-cvsu-educ-002 -> 200 | NIT |  |
| 73 | discover link a 'CvSU College of Education' href=/discover/tenant-cvsu-educ-002 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-cvsu-educ-002 -> 200 | NIT |  |
| 74 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-cvsu-educ-002 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-cvsu-educ-002 -> 200 | NIT |  |
| 75 | discover link a 'Waitlist' href=/waitlist/tenant-cvsu-educ-002/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-cvsu-educ-002/join -> 200 | NIT |  |
| 76 | discover link a 'Filipino' href=/discover/tenant-cvsu-main-001 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-cvsu-main-001 -> 200 | NIT |  |
| 77 | discover link a 'CvSU Main Institutional Commissary' href=/discover/tenant-cvsu-main-001 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-cvsu-main-001 -> 200 | NIT |  |
| 78 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-cvsu-main-001 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-cvsu-main-001 -> 200 | NIT |  |
| 79 | discover link a 'Waitlist' href=/waitlist/tenant-cvsu-main-001/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-cvsu-main-001/join -> 200 | NIT |  |
| 80 | discover link a 'Lutong Ulam' href=/discover/tenant-dostres-004 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-dostres-004 -> 200 | NIT |  |
| 81 | discover link a 'Dos Tres' href=/discover/tenant-dostres-004 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-dostres-004 -> 200 | NIT |  |
| 82 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-dostres-004 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-dostres-004 -> 200 | NIT |  |
| 83 | discover link a 'Waitlist' href=/waitlist/tenant-dostres-004/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-dostres-004/join -> 200 | NIT |  |
| 84 | discover link a 'Filipino' href=/discover/tenant-f3617cf479b724f2 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-f3617cf479b724f2 -> 200 | NIT |  |
| 85 | discover link a 'e2e-g4-1796799340' href=/discover/tenant-f3617cf479b724f2 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-f3617cf479b724f2 -> 200 | NIT |  |
| 86 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-f3617cf479b724f2 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-f3617cf479b724f2 -> 200 | NIT |  |
| 87 | discover link a 'Waitlist' href=/waitlist/tenant-f3617cf479b724f2/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-f3617cf479b724f2/join -> 200 | NIT |  |
| 88 | discover link a 'Filipino' href=/discover/tenant-78b4346ba9c5701a cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-78b4346ba9c5701a -> 200 | NIT |  |
| 89 | discover link a 'e2e-g4-1796799387' href=/discover/tenant-78b4346ba9c5701a cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-78b4346ba9c5701a -> 200 | NIT |  |
| 90 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-78b4346ba9c5701a cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-78b4346ba9c5701a -> 200 | NIT |  |
| 91 | discover link a 'Waitlist' href=/waitlist/tenant-78b4346ba9c5701a/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-78b4346ba9c5701a/join -> 200 | NIT |  |
| 92 | discover link a 'Filipino' href=/discover/tenant-e1c2a9dc294d8325 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-e1c2a9dc294d8325 -> 200 | NIT |  |
| 93 | discover link a 'e2e-g4-1796799394-upd' href=/discover/tenant-e1c2a9dc294d8325 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-e1c2a9dc294d8325 -> 200 | NIT |  |
| 94 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-e1c2a9dc294d8325 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-e1c2a9dc294d8325 -> 200 | NIT |  |
| 95 | discover link a 'Waitlist' href=/waitlist/tenant-e1c2a9dc294d8325/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-e1c2a9dc294d8325/join -> 200 | NIT |  |
| 96 | discover link a 'Cafe' href=/discover/tenant-hiraya-001 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-hiraya-001 -> 200 | NIT |  |
| 97 | discover link a 'Hiraya Bistro & Farm-to-Table' href=/discover/tenant-hiraya-001 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-hiraya-001 -> 200 | NIT |  |
| 98 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-hiraya-001 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-hiraya-001 -> 200 | NIT |  |
| 99 | discover link a 'Waitlist' href=/waitlist/tenant-hiraya-001/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-hiraya-001/join -> 200 | NIT |  |
| 100 | discover link a 'Pandesal & Kape' href=/discover/tenant-kape-006 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-kape-006 -> 200 | NIT |  |
| 101 | discover link a 'Kape & Pandesal' href=/discover/tenant-kape-006 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-kape-006 -> 200 | NIT |  |
| 102 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-kape-006 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-kape-006 -> 200 | NIT |  |
| 103 | discover link a 'Waitlist' href=/waitlist/tenant-kape-006/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-kape-006/join -> 200 | NIT |  |
| 104 | discover link a 'Grilled' href=/discover/tenant-katipunan-002 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-katipunan-002 -> 200 | NIT |  |
| 105 | discover link a 'Katipunan Grill & Smokehouse' href=/discover/tenant-katipunan-002 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-katipunan-002 -> 200 | NIT |  |
| 106 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-katipunan-002 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-katipunan-002 -> 200 | NIT |  |
| 107 | discover link a 'Waitlist' href=/waitlist/tenant-katipunan-002/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-katipunan-002/join -> 200 | NIT |  |
| 108 | discover link a 'Inasal' href=/discover/tenant-kokoks-003 cls=foodcover | PASS | href resolves <400 | GET /discover/tenant-kokoks-003 -> 200 | NIT |  |
| 109 | discover link a 'KOKOKS' href=/discover/tenant-kokoks-003 cls=link-plain | PASS | href resolves <400 | GET /discover/tenant-kokoks-003 -> 200 | NIT |  |
| 110 | discover link a 'View & book' href=/bookings/new?restaurant_id=tenant-kokoks-003 cls=btn smallbtn green-dark | PASS | href resolves <400 | GET /bookings/new?restaurant_id=tenant-kokoks-003 -> 200 | NIT |  |
| 111 | discover link a 'Waitlist' href=/waitlist/tenant-kokoks-003/join cls=btn smallbtn secondary | PASS | href resolves <400 | GET /waitlist/tenant-kokoks-003/join -> 200 | NIT |  |
| 112 | discover control sweep summary | PASS | all controls produce effect | tested=60 dead=0 skipped_submit=True | NIT |  |
| 113 | discover — asset integrity | PASS | all assets 200 + image/* for imgs | all ok | NIT |  |
| 114 | discover — zero external URLs | PASS | no external URLs | 14 imgs, 7 css, 2 js checked | NIT |  |
| 115 | discover — canonical URL | INFO | canonical matches deployment origin | canonical=https://eims-cvsu.lyra-on.top/ | NIT |  |
| 116 | discover — zero inline style/handlers | PASS | 0 style= attrs, 0 on* handlers | clean | NIT |  |
| 117 | discover — no duplicate script includes | PASS | each script[src] loaded once | clean | NIT |  |
| 118 | discover — heading hierarchy | FAIL | >=1 h1, no skipped levels | {"h1s": 0, "skips": [], "total": 15} | MAJOR |  |
| 119 | discover — a11y labels/alt/text | PASS | all imgs have alt; buttons have discernible text | {"badInputs": [], "nBadInputs": 0, "badImgs": [], "nBadImgs": 0, "emptyBtns": [], "nEmptyBtns": 0} | MINOR |  |
| 120 | discover — contrast spot check | FAIL | body/key text >=4.5:1 | [{"sel": "body", "ratio": 14.94, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.1, "color": "rgb(251, 248, 238)", "size": "15.2px", "weight": "600"}, {"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".site-footer", "ratio": 8.97, "color": "rgb(197, 208, 192)", "size": "14px", "weight": "400"}, {"sel": "main p", "ratio": 3.58, "color": "rgb(119, 128, 116)", "size": "13.6px", "weight": "400"}, {"sel": ".ref-filters .chip", "ratio": 6.48, "color": "rgb(255, 255, 255)", "size": "11.52px", "weight": "700"}, {"sel": "h2", "ratio": 9.12, "color": "rgb(41, 70, 47)", "size": "41.6px", "weight": "500"}] | MINOR | low=[{"sel": "main p", "ratio": 3.58, "color": "rgb(119, 128, 116)", "size": "13.6px", "weight": "400"}] |
| 121 | discover — contrast skipped (media bg) | INFO | n/a | [{"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}] | NIT |  |
| 122 | discover — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 123 | discover filter control search input | PASS | #search-query present | count=1 | NIT |  |
| 124 | discover filter control party filter | PASS | #party-size-filter present | count=1 | NIT |  |
| 125 | discover filter control date filter | PASS | #date-filter present | count=1 | NIT |  |
| 126 | restaurant detail | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=30775 | NIT |  |
| 127 | restaurant detail link a '✦ PHASMOTAXIS ENTERPRISE INFORMATION MANAGEMENT SYSTEM' href=/ cls=brand | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 128 | restaurant detail link a 'Home' href=/ cls=nav-item | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 129 | restaurant detail link a 'Discover Restaurants' href=/discover cls=nav-item | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 130 | restaurant detail link a 'Health Telemetry' href=/health cls=nav-item | PASS | href resolves <400 | GET /health -> 200 | NIT |  |
| 131 | restaurant detail link a 'Book a table ↗' href=/bookings/new cls=nav-item nav-item-primary | PASS | href resolves <400 | GET /bookings/new -> 200 | NIT |  |
| 132 | restaurant detail link a 'Sign In →' href=/login cls=nav-item | PASS | href resolves <400 | GET /login -> 200 | NIT |  |
| 133 | restaurant detail control a 'Reserve a table ↗' href=#reserve cls=ref-filter | PASS | fragment target exists | target '#reserve' exists=True | NIT |  |
| 134 | restaurant detail link a 'Join waitlist' href=/waitlist/tenant-kokoks-003/join cls=ref-filter | PASS | href resolves <400 | GET /waitlist/tenant-kokoks-003/join -> 200 | NIT |  |
| 135 | restaurant detail link a '← All restaurants' href=/discover cls=ref-filter | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 136 | restaurant detail control button '11:00 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 137 | restaurant detail control button '11:15 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 138 | restaurant detail control button '11:30 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 139 | restaurant detail control button '11:45 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 140 | restaurant detail control button '12:00 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 141 | restaurant detail control button '12:15 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 142 | restaurant detail control button '12:30 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 143 | restaurant detail control button '12:45 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 144 | restaurant detail control button '13:00 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 145 | restaurant detail control button '13:15 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 146 | restaurant detail control button '13:30 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 147 | restaurant detail control button '13:45 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 148 | restaurant detail control button '14:00 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 149 | restaurant detail control button '14:15 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 150 | restaurant detail control button '14:30 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 151 | restaurant detail control button '14:45 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 152 | restaurant detail control button '15:00 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 153 | restaurant detail control button '15:15 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 154 | restaurant detail control button '15:30 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 155 | restaurant detail control button '15:45 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 156 | restaurant detail control button '16:00 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 157 | restaurant detail control button '16:15 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 158 | restaurant detail control button '16:30 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 159 | restaurant detail control button '16:45 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 160 | restaurant detail control button '17:00 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 161 | restaurant detail control button '17:15 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 162 | restaurant detail control button '17:30 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 163 | restaurant detail control button '17:45 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 164 | restaurant detail control button '18:00 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 165 | restaurant detail control button '18:15 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 166 | restaurant detail control button '18:30 · 6 tables' href=- cls=slot-chip | PASS | observable effect | effect url /discover/tenant-kokoks-003 -> /discover/tenant-kokoks-003 | NIT |  |
| 167 | restaurant detail control sweep summary | PASS | all controls produce effect | tested=40 dead=0 skipped_submit=True | NIT |  |
| 168 | restaurant detail — asset integrity | PASS | all assets 200 + image/* for imgs | all ok | NIT |  |
| 169 | restaurant detail — zero external URLs | PASS | no external URLs | 1 imgs, 7 css, 2 js checked | NIT |  |
| 170 | restaurant detail — canonical URL | INFO | canonical matches deployment origin | canonical=https://eims-cvsu.lyra-on.top/ | NIT |  |
| 171 | restaurant detail — zero inline style/handlers | PASS | 0 style= attrs, 0 on* handlers | clean | NIT |  |
| 172 | restaurant detail — no duplicate script includes | PASS | each script[src] loaded once | clean | NIT |  |
| 173 | restaurant detail — heading hierarchy | FAIL | >=1 h1, no skipped levels | {"h1s": 0, "skips": [], "total": 10} | MAJOR |  |
| 174 | restaurant detail — a11y labels/alt/text | PASS | all imgs have alt; buttons have discernible text | {"badInputs": [], "nBadInputs": 0, "badImgs": [], "nBadImgs": 0, "emptyBtns": [], "nEmptyBtns": 0} | MINOR |  |
| 175 | restaurant detail — contrast spot check | FAIL | body/key text >=4.5:1 | [{"sel": "body", "ratio": 14.94, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.1, "color": "rgb(251, 248, 238)", "size": "15.2px", "weight": "600"}, {"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".site-footer", "ratio": 8.97, "color": "rgb(197, 208, 192)", "size": "14px", "weight": "400"}, {"sel": "main p", "ratio": 3.58, "color": "rgb(119, 128, 116)", "size": "13.6px", "weight": "400"}, {"sel": "h2", "ratio": 9.12, "color": "rgb(41, 70, 47)", "size": "41.6px", "weight": "500"}] | MINOR | low=[{"sel": "main p", "ratio": 3.58, "color": "rgb(119, 128, 116)", "size": "13.6px", "weight": "400"}] |
| 176 | restaurant detail — contrast skipped (media bg) | INFO | n/a | [{"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}] | NIT |  |
| 177 | restaurant detail — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 178 | login | PASS | GET http://localhost:8080/login -> (200,) non-blank | status=200 bytes=5063 | NIT |  |
| 179 | login link a 'Admin' href=/login cls=portal-tab active | PASS | href resolves <400 | GET /login -> 200 | NIT |  |
| 180 | login link a 'Super Admin' href=/login cls=portal-tab | PASS | href resolves <400 | GET /login -> 200 | NIT |  |
| 181 | login link a 'Customer' href=/discover cls=portal-tab | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 182 | login link a 'Restaurant Discovery' href=/discover cls= | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 183 | login control sweep summary | PASS | all controls produce effect | tested=4 dead=0 skipped_submit=True | NIT |  |
| 184 | login — asset integrity | PASS | all assets 200 + image/* for imgs | all ok | NIT |  |
| 185 | login — zero external URLs | PASS | no external URLs | 0 imgs, 7 css, 3 js checked | NIT |  |
| 186 | login — canonical URL | INFO | canonical matches deployment origin | canonical=https://eims-cvsu.lyra-on.top/ | NIT |  |
| 187 | login — zero inline style/handlers | PASS | 0 style= attrs, 0 on* handlers | clean | NIT |  |
| 188 | login — no duplicate script includes | FAIL | each script[src] loaded once | duplicated: ['http://localhost:8080/assets/js/app.js'] (double-bound listeners) | BLOCKER |  |
| 189 | login — heading hierarchy | PASS | >=1 h1, no skipped levels | {"h1s": 1, "skips": [], "total": 2} | MINOR |  |
| 190 | login — a11y labels/alt/text | PASS | all imgs have alt; buttons have discernible text | {"badInputs": [], "nBadInputs": 0, "badImgs": [], "nBadImgs": 0, "emptyBtns": [], "nEmptyBtns": 0} | MINOR |  |
| 191 | login — contrast spot check | PASS | body/key text >=4.5:1 | [{"sel": "body", "ratio": 14.73, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.48, "color": "rgb(255, 255, 255)", "size": "14px", "weight": "800"}, {"sel": "h2", "ratio": 10.44, "color": "rgb(41, 70, 47)", "size": "27px", "weight": "700"}] | NIT |  |
| 192 | login — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 193 | bookings/new | PASS | GET http://localhost:8080/bookings/new -> (200,) non-blank | status=200 bytes=16034 | NIT |  |
| 194 | bookings/new link a '✦ PHASMOTAXIS ENTERPRISE INFORMATION MANAGEMENT SYSTEM' href=/ cls=brand | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 195 | bookings/new link a 'Home' href=/ cls=nav-item | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 196 | bookings/new link a 'Discover Restaurants' href=/discover cls=nav-item | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 197 | bookings/new link a 'Health Telemetry' href=/health cls=nav-item | PASS | href resolves <400 | GET /health -> 200 | NIT |  |
| 198 | bookings/new link a 'Book a table ↗' href=/bookings/new cls=nav-item nav-item-primary | PASS | href resolves <400 | GET /bookings/new -> 200 | NIT |  |
| 199 | bookings/new link a 'Sign In →' href=/login cls=nav-item | PASS | href resolves <400 | GET /login -> 200 | NIT |  |
| 200 | bookings/new link a 'Cancel' href=/discover cls=btn-secondary | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 201 | bookings/new link a '✦ PHASMOTAXIS' href=/ cls=ref-mark footer-brand | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 202 | bookings/new link a 'Explore restaurants' href=/discover cls= | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 203 | bookings/new link a 'About Phasmotaxis' href=/#about cls= | PASS | href resolves <400 | GET / -> 200 | NIT |  |
| 204 | bookings/new link a 'Book a table' href=/bookings/new cls= | PASS | href resolves <400 | GET /bookings/new -> 200 | NIT |  |
| 205 | bookings/new control button 'Ask the dining assistant' href=- cls=ref-footer-link-btn | PASS | observable effect | effect url /bookings/new -> /bookings/new | NIT |  |
| 206 | bookings/new control button 'Find my booking' href=- cls=ref-footer-link-btn | PASS | observable effect | effect url /bookings/new -> /bookings/new | NIT |  |
| 207 | bookings/new link a 'Staff & admin sign in' href=/login cls= | PASS | href resolves <400 | GET /login -> 200 | NIT |  |
| 208 | bookings/new control button '×' href=- cls=close | PASS | observable effect | effect url /bookings/new -> /bookings/new | NIT |  |
| 209 | bookings/new control button '✦ Ask us' href=- cls=guest-chat-launch | PASS | observable effect | effect url /bookings/new -> /bookings/new | NIT |  |
| 210 | bookings/new control sweep summary | PASS | all controls produce effect | tested=16 dead=0 skipped_submit=True | NIT |  |
| 211 | bookings/new — asset integrity | PASS | all assets 200 + image/* for imgs | all ok | NIT |  |
| 212 | bookings/new — zero external URLs | PASS | no external URLs | 0 imgs, 7 css, 2 js checked | NIT |  |
| 213 | bookings/new — canonical URL | INFO | canonical matches deployment origin | canonical=https://eims-cvsu.lyra-on.top/ | NIT |  |
| 214 | bookings/new — zero inline style/handlers | PASS | 0 style= attrs, 0 on* handlers | clean | NIT |  |
| 215 | bookings/new — no duplicate script includes | PASS | each script[src] loaded once | clean | NIT |  |
| 216 | bookings/new — heading hierarchy | FAIL | >=1 h1, no skipped levels | {"h1s": 0, "skips": [], "total": 1} | MAJOR |  |
| 217 | bookings/new — a11y labels/alt/text | PASS | all imgs have alt; buttons have discernible text | {"badInputs": [], "nBadInputs": 0, "badImgs": [], "nBadImgs": 0, "emptyBtns": [], "nEmptyBtns": 0} | MINOR |  |
| 218 | bookings/new — contrast spot check | FAIL | body/key text >=4.5:1 | [{"sel": "body", "ratio": 14.94, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.1, "color": "rgb(251, 248, 238)", "size": "15.2px", "weight": "600"}, {"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".site-footer", "ratio": 8.97, "color": "rgb(197, 208, 192)", "size": "14px", "weight": "400"}, {"sel": "main p", "ratio": 3.58, "color": "rgb(119, 128, 116)", "size": "13.6px", "weight": "400"}, {"sel": "h2", "ratio": 9.12, "color": "rgb(41, 70, 47)", "size": "41.6px", "weight": "500"}] | MINOR | low=[{"sel": "main p", "ratio": 3.58, "color": "rgb(119, 128, 116)", "size": "13.6px", "weight": "400"}] |
| 219 | bookings/new — contrast skipped (media bg) | INFO | n/a | [{"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}] | NIT |  |
| 220 | bookings/new — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 221 | login wrong-password UX | PASS | stay on /login + visible error, no crash | url=http://localhost:8080/login errors=['Invalid email or password.'] | MAJOR |  |
| 222 | booking form required validation | PASS | empty submit blocked by constraint validation | form.checkValidity()=True | MAJOR |  |
| 223 | booking widget party change refetches availability | PASS | GET /availability fired on party change | calls=['http://localhost:8080/discover/tenant-kokoks-003/availability?date=2026-12-09&party_size=2', 'http://localhost:8080/discover/tenant-kokoks-003/availability?date=2026-12-09&party_size=2'] | MAJOR |  |
| 224 | booking widget date change refetches availability | PASS | GET /availability?date=2027-01-08 fired | calls=['http://localhost:8080/discover/tenant-kokoks-003/availability?date=2027-01-08&party_size=2', 'http://localhost:8080/discover/tenant-kokoks-003/availability?date=2027-01-08&party_size=2'] | MAJOR |  |
| 225 | booking widget slot chip applies time | PASS | start_at updated to slot time | start_at=2027-01-08T11:00 chips=45 | MAJOR |  |
| 226 | form-ux — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 227 | guest booking submit | PASS | POST /bookings creates booking | url=http://localhost:8080/bookings/56b6e07101f84341b5f2e73ab5f3addc8c87 id=56b6e07101f84341b5f2e73ab5f3addc8c87 json=False | MAJOR |  |
| 228 | booking lookup modal | PASS | lookup renders booking details | Booking reference: 56b6e07101f84341b5f2e73ab5f3addc8c87 Restaurant: KOKOKS Date & time (UTC): 2027-0 | MAJOR |  |
| 229 | error toast on failed cancel | PASS | .eims-toast 'Could not cancel…' | 'Could not cancel the reservation. Please try again.' | MAJOR |  |
| 230 | success toast on cancel | PASS | .eims-toast 'Reservation cancelled.' | 'Reservation cancelled.' | MAJOR |  |
| 231 | toast auto-dismiss | PASS | toast removed after ~4.2s | remaining=0 | MINOR |  |
| 232 | concierge drawer opens | PASS | #guest-chat-panel unhidden | open=True | MAJOR |  |
| 233 | concierge returns bot response | PASS | bot-message appended | bot msgs=2 | MAJOR |  |
| 234 | toasts — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 235 | resp 375px home no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=375 innerWidth=375 | MINOR |  |
| 236 | resp 375px discover no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=375 innerWidth=375 | MINOR |  |
| 237 | resp 375px restaurant no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=375 innerWidth=375 | MINOR |  |
| 238 | resp 375px login no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=375 innerWidth=375 | MINOR |  |
| 239 | resp 768px home no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=768 innerWidth=768 | MINOR |  |
| 240 | resp 768px discover no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=768 innerWidth=768 | MINOR |  |
| 241 | resp 768px restaurant no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=768 innerWidth=768 | MINOR |  |
| 242 | resp 768px login no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=768 innerWidth=768 | MINOR |  |
| 243 | resp 1050px home no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1050 innerWidth=1050 | MINOR |  |
| 244 | resp 1050px discover no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1050 innerWidth=1050 | MINOR |  |
| 245 | resp 1050px restaurant no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1050 innerWidth=1050 | MINOR |  |
| 246 | resp 1050px login no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1050 innerWidth=1050 | MINOR |  |
| 247 | resp 1440px home no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1440 innerWidth=1440 | MINOR |  |
| 248 | resp 1440px discover no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1440 innerWidth=1440 | MINOR |  |
| 249 | resp 1440px restaurant no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1440 innerWidth=1440 | MINOR |  |
| 250 | resp 1440px login no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1440 innerWidth=1440 | MINOR |  |
| 251 | admin login | PASS | redirect to /admin/dashboard | url=http://localhost:8080/admin/dashboard | BLOCKER |  |
| 252 | resp 375px admin no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=375 innerWidth=375 | MINOR |  |
| 253 | resp 375px admin sidebar collapses | PASS | sidebar stacks horizontally under 900px | flex h=311 w=375 | MINOR |  |
| 254 | resp 768px admin no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=768 innerWidth=768 | MINOR |  |
| 255 | resp 768px admin sidebar collapses | PASS | sidebar stacks horizontally under 900px | flex h=311 w=768 | MINOR |  |
| 256 | resp 1050px admin no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1050 innerWidth=1050 | MINOR |  |
| 257 | resp 1440px admin no h-overflow | PASS | scrollWidth <= innerWidth | scrollWidth=1440 innerWidth=1440 | MINOR |  |
| 258 | mobile nav drawer opens | PASS | .site-nav.nav-open + aria-expanded=true | open=True aria=true | MAJOR |  |
| 259 | mobile nav drawer closes | PASS | nav-open removed | closed=True | MINOR |  |
| 260 | theme switch -> lyra | PASS | data-theme=lyra + cookie | data-theme=lyra cookie=True | MAJOR |  |
| 261 | theme switch -> hiraya | PASS | data-theme=hiraya + cookie | data-theme=hiraya cookie=True | MAJOR |  |
| 262 | theme switch -> katipunan | PASS | data-theme=katipunan + cookie | data-theme=katipunan cookie=True | MAJOR |  |
| 263 | theme switch -> default | PASS | data-theme=default + cookie | data-theme=default cookie=True | MAJOR |  |
| 264 | theme engine rejects invalid theme | PASS | invalid -> default | data-theme=default | MINOR |  |
| 265 | prefers-color-scheme dark | PASS | page renders under dark media | no pageerror | NIT |  |
| 266 | theme — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 267 | admin dashboard | PASS | GET http://localhost:8080/admin/dashboard -> (200,) non-blank | status=200 bytes=13038 | NIT |  |
| 268 | admin dashboard link a 'phasmotaxisflow.' href=/discover cls=erp-brand | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 269 | admin dashboard link a '⌂ Dashboard' href=/admin/dashboard cls=side-link active | PASS | href resolves <400 | GET /admin/dashboard -> 200 | NIT |  |
| 270 | admin dashboard link a '◫ Tables & Floor' href=/admin/tables cls=side-link | FAIL | href resolves <400 | GET /admin/tables -> 403 | MINOR |  |
| 271 | admin dashboard link a '▤ Zones' href=/admin/zones cls=side-link | FAIL | href resolves <400 | GET /admin/zones -> 403 | MINOR |  |
| 272 | admin dashboard link a '◷ Reservations' href=/admin/reservations cls=side-link | PASS | href resolves <400 | GET /admin/reservations -> 200 | NIT |  |
| 273 | admin dashboard link a '☷ Waitlist' href=/admin/waitlist cls=side-link | FAIL | href resolves <400 | GET /admin/waitlist -> 500 | MAJOR |  |
| 274 | admin dashboard link a '♨ Menu & 86' href=/admin/menu cls=side-link | PASS | href resolves <400 | GET /admin/menu -> 200 | NIT |  |
| 275 | admin dashboard link a '⚖ Inventory' href=/admin/inventory cls=side-link | FAIL | href resolves <400 | GET /admin/inventory -> 403 | MINOR |  |
| 276 | admin dashboard link a '⛟ Purchase Orders' href=/admin/purchase-orders cls=side-link | FAIL | href resolves <400 | GET /admin/purchase-orders -> 403 | MINOR |  |
| 277 | admin dashboard link a '⚿ Staff RBAC' href=/admin/staff cls=side-link | FAIL | href resolves <400 | GET /admin/staff -> 403 | MINOR |  |
| 278 | admin dashboard link a '↗ Analytics' href=/admin/analytics cls=side-link | PASS | href resolves <400 | GET /admin/analytics -> 200 | NIT |  |
| 279 | admin dashboard link a '✎ Reviews' href=/admin/reviews cls=side-link | PASS | href resolves <400 | GET /admin/reviews -> 200 | NIT |  |
| 280 | admin dashboard link a '☰ Users' href=/admin/users cls=side-link | PASS | href resolves <400 | GET /admin/users -> 200 | NIT |  |
| 281 | admin dashboard link a '⌂ Marketplace' href=/discover cls=side-link | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 282 | admin dashboard link a 'Dining Tables & Floor Plan →' href=/admin/tables cls=specimen-link-primary | FAIL | href resolves <400 | GET /admin/tables -> 403 | MINOR |  |
| 283 | admin dashboard link a 'Dining Zones Management →' href=/admin/zones cls=specimen-link-primary | FAIL | href resolves <400 | GET /admin/zones -> 403 | MINOR |  |
| 284 | admin dashboard link a 'Reservation Bookings & Covers →' href=/admin/reservations cls=specimen-link-primary | PASS | href resolves <400 | GET /admin/reservations -> 200 | NIT |  |
| 285 | admin dashboard link a 'Live Walk-in Waitlist Queue →' href=/admin/waitlist cls=specimen-link-primary | FAIL | href resolves <400 | GET /admin/waitlist -> 500 | MAJOR |  |
| 286 | admin dashboard link a 'Menu Catalog & 86-List Toggle →' href=/admin/menu cls=specimen-link-primary | PASS | href resolves <400 | GET /admin/menu -> 200 | NIT |  |
| 287 | admin dashboard link a 'Inventory & Stock Alerts →' href=/admin/inventory cls=specimen-link-primary | FAIL | href resolves <400 | GET /admin/inventory -> 403 | MINOR |  |
| 288 | admin dashboard link a 'Purchase Orders →' href=/admin/purchase-orders cls=specimen-link-primary | FAIL | href resolves <400 | GET /admin/purchase-orders -> 403 | MINOR |  |
| 289 | admin dashboard link a 'Staff Access & RBAC Assignments →' href=/admin/staff cls=specimen-link-primary | FAIL | href resolves <400 | GET /admin/staff -> 403 | MINOR |  |
| 290 | admin dashboard link a 'Business Analytics & Revenue Reports →' href=/admin/analytics cls=specimen-link-primary | PASS | href resolves <400 | GET /admin/analytics -> 200 | NIT |  |
| 291 | admin dashboard link a 'Customer Review Moderation →' href=/admin/reviews cls=specimen-link-primary | PASS | href resolves <400 | GET /admin/reviews -> 200 | NIT |  |
| 292 | admin dashboard link a 'Manage Tenant Users & Accounts →' href=/admin/users cls=specimen-link-primary | PASS | href resolves <400 | GET /admin/users -> 200 | NIT |  |
| 293 | admin dashboard link a 'Public Restaurant Marketplace →' href=/discover cls=specimen-link-primary | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 294 | admin dashboard control sweep summary | PASS | all controls produce effect | tested=26 dead=0 skipped_submit=True | NIT |  |
| 295 | admin dashboard — asset integrity | PASS | all assets 200 + image/* for imgs | all ok | NIT |  |
| 296 | admin dashboard — zero external URLs | PASS | no external URLs | 0 imgs, 7 css, 4 js checked | NIT |  |
| 297 | admin dashboard — canonical URL | INFO | canonical matches deployment origin | canonical=https://eims-cvsu.lyra-on.top/ | NIT |  |
| 298 | admin dashboard — zero inline style/handlers | PASS | 0 style= attrs, 0 on* handlers | clean | NIT |  |
| 299 | admin dashboard — no duplicate script includes | FAIL | each script[src] loaded once | duplicated: ['http://localhost:8080/assets/js/app.js'] (double-bound listeners) | BLOCKER |  |
| 300 | admin dashboard — heading hierarchy | FAIL | >=1 h1, no skipped levels | {"h1s": 1, "skips": ["h1->h3"], "total": 3} | MINOR |  |
| 301 | admin dashboard — a11y labels/alt/text | PASS | all imgs have alt; buttons have discernible text | {"badInputs": [], "nBadInputs": 0, "badImgs": [], "nBadImgs": 0, "emptyBtns": [], "nEmptyBtns": 0} | MINOR |  |
| 302 | admin dashboard — contrast spot check | FAIL | body/key text >=4.5:1 | [{"sel": "body", "ratio": 14.73, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}] | MINOR | low=[{"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}] |
| 303 | admin dashboard — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 304 | admin reservations | PASS | GET http://localhost:8080/admin/reservations -> (200,) non-blank | status=200 bytes=13892 | NIT |  |
| 305 | admin reservations link a 'phasmotaxisflow.' href=/discover cls=erp-brand | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 306 | admin reservations link a '⌂ Dashboard' href=/admin/dashboard cls=side-link | PASS | href resolves <400 | GET /admin/dashboard -> 200 | NIT |  |
| 307 | admin reservations link a '◫ Tables & Floor' href=/admin/tables cls=side-link | FAIL | href resolves <400 | GET /admin/tables -> 403 | MINOR |  |
| 308 | admin reservations link a '▤ Zones' href=/admin/zones cls=side-link | FAIL | href resolves <400 | GET /admin/zones -> 403 | MINOR |  |
| 309 | admin reservations link a '◷ Reservations' href=/admin/reservations cls=side-link active | PASS | href resolves <400 | GET /admin/reservations -> 200 | NIT |  |
| 310 | admin reservations link a '☷ Waitlist' href=/admin/waitlist cls=side-link | FAIL | href resolves <400 | GET /admin/waitlist -> 500 | MAJOR |  |
| 311 | admin reservations link a '♨ Menu & 86' href=/admin/menu cls=side-link | PASS | href resolves <400 | GET /admin/menu -> 200 | NIT |  |
| 312 | admin reservations link a '⚖ Inventory' href=/admin/inventory cls=side-link | FAIL | href resolves <400 | GET /admin/inventory -> 403 | MINOR |  |
| 313 | admin reservations link a '⛟ Purchase Orders' href=/admin/purchase-orders cls=side-link | FAIL | href resolves <400 | GET /admin/purchase-orders -> 403 | MINOR |  |
| 314 | admin reservations link a '⚿ Staff RBAC' href=/admin/staff cls=side-link | FAIL | href resolves <400 | GET /admin/staff -> 403 | MINOR |  |
| 315 | admin reservations link a '↗ Analytics' href=/admin/analytics cls=side-link | PASS | href resolves <400 | GET /admin/analytics -> 200 | NIT |  |
| 316 | admin reservations link a '✎ Reviews' href=/admin/reviews cls=side-link | PASS | href resolves <400 | GET /admin/reviews -> 200 | NIT |  |
| 317 | admin reservations link a '☰ Users' href=/admin/users cls=side-link | PASS | href resolves <400 | GET /admin/users -> 200 | NIT |  |
| 318 | admin reservations link a '⌂ Marketplace' href=/discover cls=side-link | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 319 | admin reservations link a '← Back to Dashboard' href=/admin/dashboard cls=btn-secondary | PASS | href resolves <400 | GET /admin/dashboard -> 200 | NIT |  |
| 320 | admin reservations link a 'Reset' href=/admin/reservations cls=btn-secondary | PASS | href resolves <400 | GET /admin/reservations -> 200 | NIT |  |
| 321 | admin reservations control sweep summary | PASS | all controls produce effect | tested=16 dead=0 skipped_submit=True | NIT |  |
| 322 | admin reservations — asset integrity | PASS | all assets 200 + image/* for imgs | all ok | NIT |  |
| 323 | admin reservations — zero external URLs | PASS | no external URLs | 0 imgs, 7 css, 4 js checked | NIT |  |
| 324 | admin reservations — canonical URL | INFO | canonical matches deployment origin | canonical=https://eims-cvsu.lyra-on.top/ | NIT |  |
| 325 | admin reservations — zero inline style/handlers | PASS | 0 style= attrs, 0 on* handlers | clean | NIT |  |
| 326 | admin reservations — no duplicate script includes | FAIL | each script[src] loaded once | duplicated: ['http://localhost:8080/assets/js/app.js'] (double-bound listeners) | BLOCKER |  |
| 327 | admin reservations — heading hierarchy | FAIL | >=1 h1, no skipped levels | {"h1s": 1, "skips": ["h1->h3"], "total": 4} | MINOR |  |
| 328 | admin reservations — a11y labels/alt/text | PASS | all imgs have alt; buttons have discernible text | {"badInputs": [], "nBadInputs": 0, "badImgs": [], "nBadImgs": 0, "emptyBtns": [], "nEmptyBtns": 0} | MINOR |  |
| 329 | admin reservations — contrast spot check | FAIL | body/key text >=4.5:1 | [{"sel": "body", "ratio": 14.73, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.48, "color": "rgb(255, 255, 255)", "size": "13px", "weight": "700"}, {"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}] | MINOR | low=[{"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}] |
| 330 | admin reservations — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 331 | admin menu | PASS | GET http://localhost:8080/admin/menu -> (200,) non-blank | status=200 bytes=10085 | NIT |  |
| 332 | admin menu link a 'phasmotaxisflow.' href=/discover cls=erp-brand | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 333 | admin menu link a '⌂ Dashboard' href=/admin/dashboard cls=side-link | PASS | href resolves <400 | GET /admin/dashboard -> 200 | NIT |  |
| 334 | admin menu link a '◫ Tables & Floor' href=/admin/tables cls=side-link | FAIL | href resolves <400 | GET /admin/tables -> 403 | MINOR |  |
| 335 | admin menu link a '▤ Zones' href=/admin/zones cls=side-link | FAIL | href resolves <400 | GET /admin/zones -> 403 | MINOR |  |
| 336 | admin menu link a '◷ Reservations' href=/admin/reservations cls=side-link | PASS | href resolves <400 | GET /admin/reservations -> 200 | NIT |  |
| 337 | admin menu link a '☷ Waitlist' href=/admin/waitlist cls=side-link | FAIL | href resolves <400 | GET /admin/waitlist -> 500 | MAJOR |  |
| 338 | admin menu link a '♨ Menu & 86' href=/admin/menu cls=side-link active | PASS | href resolves <400 | GET /admin/menu -> 200 | NIT |  |
| 339 | admin menu link a '⚖ Inventory' href=/admin/inventory cls=side-link | FAIL | href resolves <400 | GET /admin/inventory -> 403 | MINOR |  |
| 340 | admin menu link a '⛟ Purchase Orders' href=/admin/purchase-orders cls=side-link | FAIL | href resolves <400 | GET /admin/purchase-orders -> 403 | MINOR |  |
| 341 | admin menu link a '⚿ Staff RBAC' href=/admin/staff cls=side-link | FAIL | href resolves <400 | GET /admin/staff -> 403 | MINOR |  |
| 342 | admin menu link a '↗ Analytics' href=/admin/analytics cls=side-link | PASS | href resolves <400 | GET /admin/analytics -> 200 | NIT |  |
| 343 | admin menu link a '✎ Reviews' href=/admin/reviews cls=side-link | PASS | href resolves <400 | GET /admin/reviews -> 200 | NIT |  |
| 344 | admin menu link a '☰ Users' href=/admin/users cls=side-link | PASS | href resolves <400 | GET /admin/users -> 200 | NIT |  |
| 345 | admin menu link a '⌂ Marketplace' href=/discover cls=side-link | PASS | href resolves <400 | GET /discover -> 200 | NIT |  |
| 346 | admin menu link a '← Back to Dashboard' href=/admin/dashboard cls=btn-secondary | PASS | href resolves <400 | GET /admin/dashboard -> 200 | NIT |  |
| 347 | admin menu link a 'Reset' href=/admin/menu cls=btn-secondary | PASS | href resolves <400 | GET /admin/menu -> 200 | NIT |  |
| 348 | admin menu control sweep summary | PASS | all controls produce effect | tested=16 dead=0 skipped_submit=True | NIT |  |
| 349 | admin menu — asset integrity | PASS | all assets 200 + image/* for imgs | all ok | NIT |  |
| 350 | admin menu — zero external URLs | PASS | no external URLs | 0 imgs, 7 css, 4 js checked | NIT |  |
| 351 | admin menu — canonical URL | INFO | canonical matches deployment origin | canonical=https://eims-cvsu.lyra-on.top/ | NIT |  |
| 352 | admin menu — zero inline style/handlers | PASS | 0 style= attrs, 0 on* handlers | clean | NIT |  |
| 353 | admin menu — no duplicate script includes | FAIL | each script[src] loaded once | duplicated: ['http://localhost:8080/assets/js/app.js'] (double-bound listeners) | BLOCKER |  |
| 354 | admin menu — heading hierarchy | FAIL | >=1 h1, no skipped levels | {"h1s": 1, "skips": ["h1->h3"], "total": 4} | MINOR |  |
| 355 | admin menu — a11y labels/alt/text | PASS | all imgs have alt; buttons have discernible text | {"badInputs": [], "nBadInputs": 0, "badImgs": [], "nBadImgs": 0, "emptyBtns": [], "nEmptyBtns": 0} | MINOR |  |
| 356 | admin menu — contrast spot check | FAIL | body/key text >=4.5:1 | [{"sel": "body", "ratio": 14.73, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.48, "color": "rgb(255, 255, 255)", "size": "13px", "weight": "700"}, {"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}] | MINOR | low=[{"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}] |
| 357 | admin menu — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |
| 358 | admin waitlist page | FAIL | GET /admin/waitlist -> 200 | status=500 | BLOCKER |  |
| 359 | admin-waitlist — clean console/network | FAIL | no errors/failed/HTTP>=400 | console_errors=["Failed to load resource: the server responded with a status of 500 (Internal Server Error)"]; http>=400=["500 GET http://localhost:8080/admin/waitlist"] | MAJOR |  |
| 360 | admin reservations filter #filter_status | PASS | GET filter navigates/filters | url=http://localhost:8080/admin/reservations?q=&date=&status=no_show&sort=start_at&dir=ASC | NIT |  |
| 361 | admin reservations filter #filter_sort | PASS | GET filter navigates/filters | url=http://localhost:8080/admin/reservations?q=&date=&status=no_show&sort=status&dir=ASC | NIT |  |
| 362 | admin reservations filter #filter_dir | PASS | GET filter navigates/filters | url=http://localhost:8080/admin/reservations?q=&date=&status=no_show&sort=status&dir=DESC | NIT |  |
| 363 | admin-res-filters — clean console/network | PASS | no errors/failed/HTTP>=400 | clean | NIT |  |

## Failures (severity-ranked)

- **[BLOCKER]** login — no duplicate script includes — expected: each script[src] loaded once | actual: duplicated: ['http://localhost:8080/assets/js/app.js'] (double-bound listeners)
- **[BLOCKER]** admin dashboard — no duplicate script includes — expected: each script[src] loaded once | actual: duplicated: ['http://localhost:8080/assets/js/app.js'] (double-bound listeners)
- **[BLOCKER]** admin reservations — no duplicate script includes — expected: each script[src] loaded once | actual: duplicated: ['http://localhost:8080/assets/js/app.js'] (double-bound listeners)
- **[BLOCKER]** admin menu — no duplicate script includes — expected: each script[src] loaded once | actual: duplicated: ['http://localhost:8080/assets/js/app.js'] (double-bound listeners)
- **[BLOCKER]** admin waitlist page — expected: GET /admin/waitlist -> 200 | actual: status=500
- **[MAJOR]** discover — heading hierarchy — expected: >=1 h1, no skipped levels | actual: {"h1s": 0, "skips": [], "total": 15}
- **[MAJOR]** restaurant detail — heading hierarchy — expected: >=1 h1, no skipped levels | actual: {"h1s": 0, "skips": [], "total": 10}
- **[MAJOR]** bookings/new — heading hierarchy — expected: >=1 h1, no skipped levels | actual: {"h1s": 0, "skips": [], "total": 1}
- **[MAJOR]** admin dashboard link a '☷ Waitlist' href=/admin/waitlist cls=side-link — expected: href resolves <400 | actual: GET /admin/waitlist -> 500
- **[MAJOR]** admin dashboard link a 'Live Walk-in Waitlist Queue →' href=/admin/waitlist cls=specimen-link-primary — expected: href resolves <400 | actual: GET /admin/waitlist -> 500
- **[MAJOR]** admin reservations link a '☷ Waitlist' href=/admin/waitlist cls=side-link — expected: href resolves <400 | actual: GET /admin/waitlist -> 500
- **[MAJOR]** admin menu link a '☷ Waitlist' href=/admin/waitlist cls=side-link — expected: href resolves <400 | actual: GET /admin/waitlist -> 500
- **[MAJOR]** admin-waitlist — clean console/network — expected: no errors/failed/HTTP>=400 | actual: console_errors=["Failed to load resource: the server responded with a status of 500 (Internal Server Error)"]; http>=400=["500 GET http://localhost:8080/admin/waitlist"]
- **[MINOR]** discover — contrast spot check — expected: body/key text >=4.5:1 | actual: [{"sel": "body", "ratio": 14.94, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.1, "color": "rgb(251, 248, 238)", "size": "15.2px", "weight": "600"}, {"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".
- **[MINOR]** restaurant detail — contrast spot check — expected: body/key text >=4.5:1 | actual: [{"sel": "body", "ratio": 14.94, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.1, "color": "rgb(251, 248, 238)", "size": "15.2px", "weight": "600"}, {"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".
- **[MINOR]** bookings/new — contrast spot check — expected: body/key text >=4.5:1 | actual: [{"sel": "body", "ratio": 14.94, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.1, "color": "rgb(251, 248, 238)", "size": "15.2px", "weight": "600"}, {"sel": ".nav-item", "skipped": "image/gradient background \u2014 ratio not computable"}, {"sel": ".
- **[MINOR]** admin dashboard link a '◫ Tables & Floor' href=/admin/tables cls=side-link — expected: href resolves <400 | actual: GET /admin/tables -> 403
- **[MINOR]** admin dashboard link a '▤ Zones' href=/admin/zones cls=side-link — expected: href resolves <400 | actual: GET /admin/zones -> 403
- **[MINOR]** admin dashboard link a '⚖ Inventory' href=/admin/inventory cls=side-link — expected: href resolves <400 | actual: GET /admin/inventory -> 403
- **[MINOR]** admin dashboard link a '⛟ Purchase Orders' href=/admin/purchase-orders cls=side-link — expected: href resolves <400 | actual: GET /admin/purchase-orders -> 403
- **[MINOR]** admin dashboard link a '⚿ Staff RBAC' href=/admin/staff cls=side-link — expected: href resolves <400 | actual: GET /admin/staff -> 403
- **[MINOR]** admin dashboard link a 'Dining Tables & Floor Plan →' href=/admin/tables cls=specimen-link-primary — expected: href resolves <400 | actual: GET /admin/tables -> 403
- **[MINOR]** admin dashboard link a 'Dining Zones Management →' href=/admin/zones cls=specimen-link-primary — expected: href resolves <400 | actual: GET /admin/zones -> 403
- **[MINOR]** admin dashboard link a 'Inventory & Stock Alerts →' href=/admin/inventory cls=specimen-link-primary — expected: href resolves <400 | actual: GET /admin/inventory -> 403
- **[MINOR]** admin dashboard link a 'Purchase Orders →' href=/admin/purchase-orders cls=specimen-link-primary — expected: href resolves <400 | actual: GET /admin/purchase-orders -> 403
- **[MINOR]** admin dashboard link a 'Staff Access & RBAC Assignments →' href=/admin/staff cls=specimen-link-primary — expected: href resolves <400 | actual: GET /admin/staff -> 403
- **[MINOR]** admin dashboard — heading hierarchy — expected: >=1 h1, no skipped levels | actual: {"h1s": 1, "skips": ["h1->h3"], "total": 3}
- **[MINOR]** admin dashboard — contrast spot check — expected: body/key text >=4.5:1 | actual: [{"sel": "body", "ratio": 14.73, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}]
- **[MINOR]** admin reservations link a '◫ Tables & Floor' href=/admin/tables cls=side-link — expected: href resolves <400 | actual: GET /admin/tables -> 403
- **[MINOR]** admin reservations link a '▤ Zones' href=/admin/zones cls=side-link — expected: href resolves <400 | actual: GET /admin/zones -> 403
- **[MINOR]** admin reservations link a '⚖ Inventory' href=/admin/inventory cls=side-link — expected: href resolves <400 | actual: GET /admin/inventory -> 403
- **[MINOR]** admin reservations link a '⛟ Purchase Orders' href=/admin/purchase-orders cls=side-link — expected: href resolves <400 | actual: GET /admin/purchase-orders -> 403
- **[MINOR]** admin reservations link a '⚿ Staff RBAC' href=/admin/staff cls=side-link — expected: href resolves <400 | actual: GET /admin/staff -> 403
- **[MINOR]** admin reservations — heading hierarchy — expected: >=1 h1, no skipped levels | actual: {"h1s": 1, "skips": ["h1->h3"], "total": 4}
- **[MINOR]** admin reservations — contrast spot check — expected: body/key text >=4.5:1 | actual: [{"sel": "body", "ratio": 14.73, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.48, "color": "rgb(255, 255, 255)", "size": "13px", "weight": "700"}, {"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}]
- **[MINOR]** admin menu link a '◫ Tables & Floor' href=/admin/tables cls=side-link — expected: href resolves <400 | actual: GET /admin/tables -> 403
- **[MINOR]** admin menu link a '▤ Zones' href=/admin/zones cls=side-link — expected: href resolves <400 | actual: GET /admin/zones -> 403
- **[MINOR]** admin menu link a '⚖ Inventory' href=/admin/inventory cls=side-link — expected: href resolves <400 | actual: GET /admin/inventory -> 403
- **[MINOR]** admin menu link a '⛟ Purchase Orders' href=/admin/purchase-orders cls=side-link — expected: href resolves <400 | actual: GET /admin/purchase-orders -> 403
- **[MINOR]** admin menu link a '⚿ Staff RBAC' href=/admin/staff cls=side-link — expected: href resolves <400 | actual: GET /admin/staff -> 403
- **[MINOR]** admin menu — heading hierarchy — expected: >=1 h1, no skipped levels | actual: {"h1s": 1, "skips": ["h1->h3"], "total": 4}
- **[MINOR]** admin menu — contrast spot check — expected: body/key text >=4.5:1 | actual: [{"sel": "body", "ratio": 14.73, "color": "rgb(24, 37, 31)", "size": "16px", "weight": "400"}, {"sel": ".btn-primary", "ratio": 6.48, "color": "rgb(255, 255, 255)", "size": "13px", "weight": "700"}, {"sel": "main p", "ratio": 3.85, "color": "rgb(113, 128, 120)", "size": "13px", "weight": "400"}]