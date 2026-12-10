# Human-Centered UI/UX & Geometry Audit Report

Run: 2026-12-11 07:00:34 | BASE=http://localhost:8080 | prefix=e2e-human-1796943595

**PASS=98 FAIL=0 SKIP=0 INFO=0 TOTAL=98**

| # | Check | Status | Expected | Actual | Severity | Evidence |
|---|-------|--------|----------|--------|----------|----------|
| 1 | load / | PASS | GET http://localhost:8080/ -> (200,) non-blank | status=200 bytes=27046 | NIT |  |
| 2 | / — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 3 | / — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 4 | load /discover | PASS | GET http://localhost:8080/discover -> (200,) non-blank | status=200 bytes=28269 | NIT |  |
| 5 | /discover — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 6 | /discover — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 7 | load /restaurants | PASS | GET http://localhost:8080/restaurants -> (200,) non-blank | status=200 bytes=28383 | NIT |  |
| 8 | /restaurants — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 9 | /restaurants — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 10 | load /restaurants/kokoks | PASS | GET http://localhost:8080/restaurants/kokoks -> (200,) non-blank | status=200 bytes=33514 | NIT |  |
| 11 | /restaurants/kokoks — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 12 | /restaurants/kokoks — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 13 | load /discover/tenant-kokoks-003 | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=33514 | NIT |  |
| 14 | /discover/tenant-kokoks-003 — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 15 | /discover/tenant-kokoks-003 — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 16 | load /login | PASS | GET http://localhost:8080/login -> (200,) non-blank | status=200 bytes=5384 | NIT |  |
| 17 | /login — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 18 | /login — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 19 | load /bookings/new | PASS | GET http://localhost:8080/bookings/new -> (200,) non-blank | status=200 bytes=17882 | NIT |  |
| 20 | /bookings/new — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 21 | /bookings/new — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 22 | desktop / — no horizontal overflow | PASS | scrollWidth <= innerWidth (1440) | scrollWidth=1440 innerWidth=1440 bodyScrollWidth=1440 | NIT |  |
| 23 | desktop /discover — no horizontal overflow | PASS | scrollWidth <= innerWidth (1440) | scrollWidth=1440 innerWidth=1440 bodyScrollWidth=1440 | NIT |  |
| 24 | desktop /restaurants — no horizontal overflow | PASS | scrollWidth <= innerWidth (1440) | scrollWidth=1440 innerWidth=1440 bodyScrollWidth=1440 | NIT |  |
| 25 | desktop /discover/tenant-kokoks-003 — no horizontal overflow | PASS | scrollWidth <= innerWidth (1440) | scrollWidth=1440 innerWidth=1440 bodyScrollWidth=1440 | NIT |  |
| 26 | desktop /login — no horizontal overflow | PASS | scrollWidth <= innerWidth (1440) | scrollWidth=1440 innerWidth=1440 bodyScrollWidth=1440 | NIT |  |
| 27 | desktop /bookings/new — no horizontal overflow | PASS | scrollWidth <= innerWidth (1440) | scrollWidth=1440 innerWidth=1440 bodyScrollWidth=1440 | NIT |  |
| 28 | mobile / — no horizontal overflow | PASS | scrollWidth <= innerWidth (390) | scrollWidth=390 innerWidth=390 bodyScrollWidth=390 | NIT |  |
| 29 | mobile /discover — no horizontal overflow | PASS | scrollWidth <= innerWidth (390) | scrollWidth=390 innerWidth=390 bodyScrollWidth=390 | NIT |  |
| 30 | mobile /restaurants — no horizontal overflow | PASS | scrollWidth <= innerWidth (390) | scrollWidth=390 innerWidth=390 bodyScrollWidth=390 | NIT |  |
| 31 | mobile /discover/tenant-kokoks-003 — no horizontal overflow | PASS | scrollWidth <= innerWidth (390) | scrollWidth=390 innerWidth=390 bodyScrollWidth=390 | NIT |  |
| 32 | mobile /login — no horizontal overflow | PASS | scrollWidth <= innerWidth (390) | scrollWidth=390 innerWidth=390 bodyScrollWidth=390 | NIT |  |
| 33 | mobile /bookings/new — no horizontal overflow | PASS | scrollWidth <= innerWidth (390) | scrollWidth=390 innerWidth=390 bodyScrollWidth=390 | NIT |  |
| 34 | desktop booking page load | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=33514 | NIT |  |
| 35 | desktop booking form — zero overlapping controls | PASS | no pairwise rect intersections among visible controls | 54 controls, overlaps=[] | NIT |  |
| 36 | desktop booking form — submit inside viewport | PASS | submit horizontally within 1440px viewport | submitBox={'x': 179, 'right': 376, 'y': 2392, 'bottom': 2438, 'w': 197, 'h': 46} | NIT |  |
| 37 | desktop booking form — inputs >=160px wide | PASS | every visible input/select/textarea >=160px | narrow=[] | NIT |  |
| 38 | mobile booking page load | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=33514 | NIT |  |
| 39 | mobile booking form — zero overlapping controls | PASS | no pairwise rect intersections among visible controls | 21 controls, overlaps=[] | NIT |  |
| 40 | mobile booking form — submit inside viewport | PASS | submit horizontally within 390px viewport | submitBox={'x': 37, 'right': 353, 'y': 2920, 'bottom': 2964, 'w': 317, 'h': 44} | NIT |  |
| 41 | slot picker — bounded height / scrollable | PASS | max-height bounded or overflow-y auto/scroll, height <400px | {"hidden": false, "chips": 45, "maxHeight": "216px", "overflowY": "auto", "height": 216, "scrollHeight": 250, "clientHeight": 216, "display": "flex"} | NIT |  |
| 42 | contrast[default] — WCAG AA >=4.5:1 | PASS | all sampled text >=4.5:1 | checked selectors, absent=[] | NIT |  |
| 43 | contrast[lyra] — WCAG AA >=4.5:1 | PASS | all sampled text >=4.5:1 | checked selectors, absent=[] | NIT |  |
| 44 | contrast[hiraya] — WCAG AA >=4.5:1 | PASS | all sampled text >=4.5:1 | checked selectors, absent=[] | NIT |  |
| 45 | contrast[katipunan] — WCAG AA >=4.5:1 | PASS | all sampled text >=4.5:1 | checked selectors, absent=[] | NIT |  |
| 46 | load /discover for cards | PASS | GET http://localhost:8080/discover -> (200,) non-blank | status=200 bytes=28269 | NIT |  |
| 47 | /discover — exactly 8 restaurant cards | PASS | 8 cards | 8 cards | NIT |  |
| 48 | /discover — distinct cover src per restaurant | PASS | 8 unique srcs | 8 unique of 8: ['/assets/images/adobo.jpg', '/assets/images/filipino-dining.jpg', '/assets/images/inasal.jpg', '/assets/images/kokok.webp', '/assets/images/lechon.jpg', '/assets/images/pandesal.jpg', '/assets/images/samgyup.jpg', '/assets/images/wings.jpg'] | NIT |  |
| 49 | load /restaurants for cards | PASS | GET http://localhost:8080/restaurants -> (200,) non-blank | status=200 bytes=28383 | NIT |  |
| 50 | /restaurants — exactly 8 restaurant cards | PASS | 8 cards | 8 cards | NIT |  |
| 51 | /restaurants — distinct cover src per restaurant | PASS | 8 unique srcs | 8 unique of 8: ['/assets/images/adobo.jpg', '/assets/images/filipino-dining.jpg', '/assets/images/inasal.jpg', '/assets/images/kokok.webp', '/assets/images/lechon.jpg', '/assets/images/pandesal.jpg', '/assets/images/samgyup.jpg', '/assets/images/wings.jpg'] | NIT |  |
| 52 | load KOKOKS for hours | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=33514 | NIT |  |
| 53 | operating hours — no UTC label | PASS | no 'UTC' in hours text | clean | MINOR |  |
| 54 | operating hours — PHT or AM/PM present | PASS | PHT or AM/PM present | present | MINOR |  |
| 55 | seo home load | PASS | GET http://localhost:8080/ -> (200,) non-blank | status=200 bytes=27046 | NIT |  |
| 56 | SEO / — title + meta description | PASS | non-empty <title> and meta description | {"title": "Panlasang Pinoy \u2014 Lasang Pinoy. Sarap Pinoy. Sama-sama.", "desc": "Panlasang Pinoy \u2014 The taste of Filipino hospitality. Reservations, floor plans, menus, and ledgers for Filipino restaurants."} | MAJOR |  |
| 57 | seo slug page load | PASS | GET http://localhost:8080/restaurants/kokoks -> (200,) non-blank | status=200 bytes=33514 | NIT |  |
| 58 | SEO /restaurants/kokoks — title contains KOKOKS | PASS | present/contains | KOKOKS — Contemporary Dining in Main Campus Square, Cavite / Panlasang Pinoy | NIT |  |
| 59 | SEO /restaurants/kokoks — meta description non-empty | PASS | present/contains | KOKOKS — Contemporary Dining in Main Campus Square, Cavite. Rated 4.6/5 from 5 r | NIT |  |
| 60 | SEO /restaurants/kokoks — canonical /restaurants/kokoks | PASS | present/contains | http://localhost:8080/restaurants/kokoks | NIT |  |
| 61 | SEO /restaurants/kokoks — og:title present | PASS | present/contains | KOKOKS — Contemporary Dining in Main Campus Square, Cavite / Panlasang Pinoy | NIT |  |
| 62 | SEO /restaurants/kokoks — twitter:card present | PASS | present/contains | summary_large_image | NIT |  |
| 63 | SEO /restaurants/kokoks — JSON-LD Restaurant | PASS | ld+json parses with @type Restaurant | @type=Restaurant | NIT |  |
| 64 | SEO /sitemap.xml — lists kokoks, excludes internal tenants | PASS | 200, contains /restaurants/kokoks, no conc-org/cvsu | status=200 kokoks=True internal_leak=False | MAJOR |  |
| 65 | SEO /robots.txt — admin disallow + sitemap | PASS | Disallow: /admin/ and Sitemap: present | status=200 body='User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /superadmin/\nDisallow: /api/\nDisallow: /bookings/\nDisallow: /waitlist/\nDisallow: /customer/\nDisallow: /user/\n' | NIT |  |
| 66 | SEO /restaurants/dos-tres | PASS | 200 | status=200 | NIT |  |
| 67 | SEO /restaurants/kripy-papi | PASS | 200 | status=200 | NIT |  |
| 68 | SEO /restaurants/on-d-wings | PASS | 200 | status=200 | NIT |  |
| 69 | SEO /restaurants/nonexistent-slug — 404 not 500 | PASS | 404 | status=404 | NIT |  |
| 70 | auth-gate GET /deposits/balance | PASS | 401/403/4xx (no balance leak) | status=401 leak=False | NIT |  |
| 71 | auth-gate GET /loyalty/points | PASS | 401/403/4xx (no balance leak) | status=401 leak=False | NIT |  |
| 72 | journey diner — KOKOKS detail opens | PASS | url contains tenant-kokoks-003 | http://localhost:8080/discover/tenant-kokoks-003 | BLOCKER |  |
| 73 | journey diner — menu items render | PASS | >0 .digital-menu-item | 5 items | NIT |  |
| 74 | journey diner — booking confirmation token URL | PASS | redirect to /bookings/<token> showing code + PHT | url=http://localhost:8080/bookings/5627c3f2ad0c34f696bfd1ef8488c98f5ab7 code=True pht=True ref=True | NIT |  |
| 75 | journey review — submit accepted (redirect/JSON) | PASS | moderation accepted | landed_json=False url=http://localhost:8080/discover/tenant-kokoks-003#reviews | MINOR |  |
| 76 | journey review — pending review hidden publicly | PASS | approved=0 review absent from public page | visible=False | NIT |  |
| 77 | journey review — DB row approved=0 | PASS | row exists with approved=0 | row=c696bacc73328bce235d52b2adb70d18569e	0 | NIT |  |
| 78 | journey review — KOKOKS admin login | PASS | kokoks tenant admin session | url=http://localhost:8080/admin/dashboard | MAJOR |  |
| 79 | journey review — moderation queue lists pending review | PASS | e2e-human review row visible | found=True | NIT |  |
| 80 | journey review — admin UI offers Approve action | PASS | Approve control present | found | NIT |  |
| 81 | journey review — approved review appears publicly | PASS | approved=1 review visible on public page | visible=True | NIT |  |
| 82 | journey waitlist — join lands on tracking view | PASS | queue position shown | url=http://localhost:8080/waitlist/ed1c7a62aeb69276aec5751f070f840ca52d/position | NIT |  |
| 83 | journey cleanup — booking cancelled | PASS | cancel submitted | clicked | NIT |  |
| 84 | admin — login lands on /admin | PASS | /admin/dashboard | http://localhost:8080/admin/dashboard | NIT |  |
| 85 | admin dashboard | PASS | GET http://localhost:8080/admin/dashboard -> (200,) non-blank | status=200 bytes=11939 | NIT |  |
| 86 | admin — /admin/dashboard 200 | PASS | 200 | status via goto | BLOCKER |  |
| 87 | admin users page | PASS | GET http://localhost:8080/admin/users -> (200,) non-blank | status=200 bytes=38113 | NIT |  |
| 88 | admin — /admin/users paginates (50/page) | PASS | erp pager present (50/page) | pager=5 summary='Showing 1–50 of 1367 entries' | MAJOR |  |
| 89 | admin restaurants page | PASS | GET http://localhost:8080/admin/restaurants -> (200,) non-blank | status=200 bytes=8017 | NIT |  |
| 90 | admin — /admin/restaurants shows tenant view | PASS | 'My Restaurant' view, no superadmin chrome | ok=True my_restaurant=True superadmin_chrome=False | NIT |  |
| 91 | admin — logout | PASS | session ended | http://localhost:8080/login | NIT |  |
| 92 | superadmin — login | PASS | superadmin session | http://localhost:8080/superadmin/dashboard | BLOCKER |  |
| 93 | superadmin users | PASS | GET http://localhost:8080/superadmin/users -> (200,) non-blank | status=200 bytes=35986 | NIT |  |
| 94 | superadmin — /superadmin/users pager | PASS | users page with pager | pager=5 summary='Showing 1–50 of 15083 entries' | MAJOR |  |
| 95 | superadmin orgs | PASS | GET http://localhost:8080/superadmin/organizations -> (200,) non-blank | status=200 bytes=16678 | NIT |  |
| 96 | superadmin — /superadmin/organizations lists tenants | PASS | org list | status ok=True | MAJOR |  |
| 97 | admin settings page | PASS | GET http://localhost:8080/admin/settings -> (200,) non-blank | status=200 bytes=6419 | NIT |  |
| 98 | superadmin — /admin/settings (test-email) loads | PASS | settings page with email test | ok=True email_ui=True | NIT |  |

## Failures (severity-ranked)

None.