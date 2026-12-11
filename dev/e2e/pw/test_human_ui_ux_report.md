# Human-Centered UI/UX & Geometry Audit Report

Run: 2026-12-11 08:10:25 | BASE=http://localhost:8080 | prefix=e2e-human-1796947768

**PASS=153 FAIL=0 SKIP=0 INFO=0 TOTAL=153**

| # | Check | Status | Expected | Actual | Severity | Evidence |
|---|-------|--------|----------|--------|----------|----------|
| 1 | load / | PASS | GET http://localhost:8080/ -> (200,) non-blank | status=200 bytes=27020 | NIT |  |
| 2 | / — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 3 | / — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 4 | load /discover | PASS | GET http://localhost:8080/discover -> (200,) non-blank | status=200 bytes=28256 | NIT |  |
| 5 | /discover — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 6 | /discover — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 7 | load /restaurants | PASS | GET http://localhost:8080/restaurants -> (200,) non-blank | status=200 bytes=28361 | NIT |  |
| 8 | /restaurants — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 9 | /restaurants — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 10 | load /restaurants/kokoks | PASS | GET http://localhost:8080/restaurants/kokoks -> (200,) non-blank | status=200 bytes=30312 | NIT |  |
| 11 | /restaurants/kokoks — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 12 | /restaurants/kokoks — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 13 | load /discover/tenant-kokoks-003 | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=30312 | NIT |  |
| 14 | /discover/tenant-kokoks-003 — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 15 | /discover/tenant-kokoks-003 — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 16 | load /login | PASS | GET http://localhost:8080/login -> (200,) non-blank | status=200 bytes=5402 | NIT |  |
| 17 | /login — exactly one h1 | PASS | 1 h1 element | 1 h1 | NIT |  |
| 18 | /login — no staff/legacy chrome text | PASS | absent: ['Health Telemetry', 'Tablely', 'Lyra (', 'Concurrency Org', 'CvSU'] | clean | NIT |  |
| 19 | load /bookings/new | PASS | GET http://localhost:8080/bookings/new -> (200,) non-blank | status=200 bytes=19775 | NIT |  |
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
| 34 | desktop booking page load | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=30312 | NIT |  |
| 35 | desktop booking form — zero overlapping controls | PASS | no pairwise rect intersections among visible controls | 11 controls, overlaps=[] | NIT |  |
| 36 | desktop booking form — submit inside viewport | PASS | submit horizontally within 1440px viewport | submitBox={'x': 179, 'right': 1261, 'y': 2131, 'bottom': 2179, 'w': 1082, 'h': 48} | NIT |  |
| 37 | desktop booking form — inputs >=160px wide | PASS | every visible input/select/textarea >=160px | narrow=[] | NIT |  |
| 38 | mobile booking page load | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=30312 | NIT |  |
| 39 | mobile booking form — zero overlapping controls | PASS | no pairwise rect intersections among visible controls | 11 controls, overlaps=[] | NIT |  |
| 40 | mobile booking form — submit inside viewport | PASS | submit horizontally within 390px viewport | submitBox={'x': 37, 'right': 353, 'y': 2833, 'bottom': 2881, 'w': 317, 'h': 48} | NIT |  |
| 41 | time picker — hour 09-22 & minute buckets | PASS | 14 hour options 09..22, minutes [00,15,30,45], modal initially hidden | {"hourOptions": 14, "hourMin": "09", "hourMax": "22", "minuteOptions": ["00", "15", "30", "45"], "modalHidden": true} | NIT |  |
| 42 | time picker modal — syncs selects + hidden start_at | PASS | modal opens, hour=18 minute=30, start_at ends T18:30, closes | {"opened": true, "closed": true, "hour": "18", "minute": "30", "startAt": "2026-12-11T18:30", "activeCount": 2} | NIT |  |
| 43 | time picker — live availability pill | PASS | non-empty availability pill text | pillHidden=False text='✓ 6 tables available at 6:30 PM PHT' | MINOR |  |
| 44 | time picker — slot grid & datetime-local removed | PASS | 0 .slot-chip/[data-slot-picker]/datetime-local nodes | 0 leftover nodes | NIT |  |
| 45 | form#0 — controls >=160x38 | PASS | all inputs/selects/textareas >=160w x38h | small=[] | NIT |  |
| 46 | form#0 — same-row control tops aligned ±2px | PASS | no >2px top drift between row siblings | misaligned=[] | NIT |  |
| 47 | form#0 — button count <= 4 | PASS | <=4 buttons (no slot-chip tower) | 2 buttons | NIT |  |
| 48 | form#1 — controls >=160x38 | PASS | all inputs/selects/textareas >=160w x38h | small=[] | NIT |  |
| 49 | form#1 — same-row control tops aligned ±2px | PASS | no >2px top drift between row siblings | misaligned=[] | NIT |  |
| 50 | form#1 — button count <= 4 | PASS | <=4 buttons (no slot-chip tower) | 1 buttons | NIT |  |
| 51 | contrast[default] — WCAG AA >=4.5:1 | PASS | all sampled text >=4.5:1 | checked selectors, absent=[] | NIT |  |
| 52 | contrast[lyra] — WCAG AA >=4.5:1 | PASS | all sampled text >=4.5:1 | checked selectors, absent=[] | NIT |  |
| 53 | contrast[hiraya] — WCAG AA >=4.5:1 | PASS | all sampled text >=4.5:1 | checked selectors, absent=[] | NIT |  |
| 54 | contrast[katipunan] — WCAG AA >=4.5:1 | PASS | all sampled text >=4.5:1 | checked selectors, absent=[] | NIT |  |
| 55 | styled assets — / | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 56 | fullDOM contrast — default / | PASS | every visible text/control >=4.5:1 | scanned=122 imgSkipped=17 violations=0 | NIT |  |
| 57 | fullDOM contrast — lyra / | PASS | every visible text/control >=4.5:1 | scanned=122 imgSkipped=17 violations=0 | NIT |  |
| 58 | fullDOM contrast — hiraya / | PASS | every visible text/control >=4.5:1 | scanned=122 imgSkipped=17 violations=0 | NIT |  |
| 59 | fullDOM contrast — katipunan / | PASS | every visible text/control >=4.5:1 | scanned=122 imgSkipped=17 violations=0 | NIT |  |
| 60 | styled assets — /discover | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 61 | fullDOM contrast — default /discover | PASS | every visible text/control >=4.5:1 | scanned=118 imgSkipped=9 violations=0 | NIT |  |
| 62 | fullDOM contrast — lyra /discover | PASS | every visible text/control >=4.5:1 | scanned=118 imgSkipped=9 violations=0 | NIT |  |
| 63 | fullDOM contrast — hiraya /discover | PASS | every visible text/control >=4.5:1 | scanned=118 imgSkipped=9 violations=0 | NIT |  |
| 64 | fullDOM contrast — katipunan /discover | PASS | every visible text/control >=4.5:1 | scanned=118 imgSkipped=9 violations=0 | NIT |  |
| 65 | styled assets — /restaurants/kokoks | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 66 | fullDOM contrast — default /restaurants/kokoks | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 67 | fullDOM contrast — lyra /restaurants/kokoks | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 68 | fullDOM contrast — hiraya /restaurants/kokoks | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 69 | fullDOM contrast — katipunan /restaurants/kokoks | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 70 | styled assets — /restaurants/dos-tres | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 71 | fullDOM contrast — default /restaurants/dos-tres | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 72 | fullDOM contrast — lyra /restaurants/dos-tres | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 73 | fullDOM contrast — hiraya /restaurants/dos-tres | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 74 | fullDOM contrast — katipunan /restaurants/dos-tres | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 75 | styled assets — /login | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 76 | fullDOM contrast — default /login | PASS | every visible text/control >=4.5:1 | scanned=26 imgSkipped=9 violations=0 | NIT |  |
| 77 | fullDOM contrast — lyra /login | PASS | every visible text/control >=4.5:1 | scanned=26 imgSkipped=9 violations=0 | NIT |  |
| 78 | fullDOM contrast — hiraya /login | PASS | every visible text/control >=4.5:1 | scanned=26 imgSkipped=9 violations=0 | NIT |  |
| 79 | fullDOM contrast — katipunan /login | PASS | every visible text/control >=4.5:1 | scanned=26 imgSkipped=9 violations=0 | NIT |  |
| 80 | login portal tabs (desktop) — 3 tabs, equal height, single line | PASS | 3 tabs |Δh|<=1px, h<=48px, aligned tops, no wrap | [{'text': 'Admin', 'h': 42, 'top': 134.2, 'lh': 15.6, 'textH': 16}, {'text': 'Super Admin', 'h': 42, 'top': 134.2, 'lh': 15.6, 'textH': 16}, {'text': 'Customer', 'h': 42, 'top': 134.2, 'lh': 15.6, 'textH': 16}] | MAJOR |  |
| 81 | login portal tabs (mobile) — 3 tabs, equal height, single line | PASS | 3 tabs |Δh|<=1px, h<=48px, aligned tops, no wrap | [{'text': 'Admin', 'h': 42, 'top': 94.3, 'lh': 14.4, 'textH': 15}, {'text': 'Super Admin', 'h': 42, 'top': 94.3, 'lh': 14.4, 'textH': 15}, {'text': 'Customer', 'h': 42, 'top': 94.3, 'lh': 14.4, 'textH': 15}] | MAJOR |  |
| 82 | styled assets — admin/admin/dashboard | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 83 | fullDOM contrast — default admin/admin/dashboard | PASS | every visible text/control >=4.5:1 | scanned=76 imgSkipped=15 violations=0 | NIT |  |
| 84 | fullDOM contrast — lyra admin/admin/dashboard | PASS | every visible text/control >=4.5:1 | scanned=76 imgSkipped=15 violations=0 | NIT |  |
| 85 | fullDOM contrast — hiraya admin/admin/dashboard | PASS | every visible text/control >=4.5:1 | scanned=76 imgSkipped=15 violations=0 | NIT |  |
| 86 | fullDOM contrast — katipunan admin/admin/dashboard | PASS | every visible text/control >=4.5:1 | scanned=76 imgSkipped=15 violations=0 | NIT |  |
| 87 | styled assets — superadmin/superadmin/dashboard | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 88 | fullDOM contrast — default superadmin/superadmin/dashboard | PASS | every visible text/control >=4.5:1 | scanned=31 imgSkipped=11 violations=0 | NIT |  |
| 89 | fullDOM contrast — lyra superadmin/superadmin/dashboard | PASS | every visible text/control >=4.5:1 | scanned=31 imgSkipped=11 violations=0 | NIT |  |
| 90 | fullDOM contrast — hiraya superadmin/superadmin/dashboard | PASS | every visible text/control >=4.5:1 | scanned=31 imgSkipped=11 violations=0 | NIT |  |
| 91 | fullDOM contrast — katipunan superadmin/superadmin/dashboard | PASS | every visible text/control >=4.5:1 | scanned=31 imgSkipped=11 violations=0 | NIT |  |
| 92 | styled assets — dark-scheme / | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 93 | fullDOM contrast — default@dark / | PASS | every visible text/control >=4.5:1 | scanned=122 imgSkipped=17 violations=0 | NIT |  |
| 94 | styled assets — dark-scheme /discover | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 95 | fullDOM contrast — default@dark /discover | PASS | every visible text/control >=4.5:1 | scanned=118 imgSkipped=9 violations=0 | NIT |  |
| 96 | styled assets — dark-scheme /restaurants/kokoks | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 97 | fullDOM contrast — default@dark /restaurants/kokoks | PASS | every visible text/control >=4.5:1 | scanned=116 imgSkipped=9 violations=0 | NIT |  |
| 98 | styled assets — dark-scheme /login | PASS | >=2 stylesheets, >50 cssRules, themed font, 0 broken imgs | sheets=7 rules=706 font=Inter, ui-sans-serif, system-ui, -apple- broken=0 | NIT |  |
| 99 | fullDOM contrast — default@dark /login | PASS | every visible text/control >=4.5:1 | scanned=26 imgSkipped=9 violations=0 | NIT |  |
| 100 | load /discover for cards | PASS | GET http://localhost:8080/discover -> (200,) non-blank | status=200 bytes=28256 | NIT |  |
| 101 | /discover — exactly 8 restaurant cards | PASS | 8 cards | 8 cards | NIT |  |
| 102 | /discover — distinct cover src per restaurant | PASS | 8 unique srcs | 8 unique of 8: ['/assets/images/adobo.jpg', '/assets/images/filipino-dining.jpg', '/assets/images/inasal.jpg', '/assets/images/kokok.webp', '/assets/images/lechon.jpg', '/assets/images/pandesal.jpg', '/assets/images/samgyup.jpg', '/assets/images/wings.jpg'] | NIT |  |
| 103 | load /restaurants for cards | PASS | GET http://localhost:8080/restaurants -> (200,) non-blank | status=200 bytes=28361 | NIT |  |
| 104 | /restaurants — exactly 8 restaurant cards | PASS | 8 cards | 8 cards | NIT |  |
| 105 | /restaurants — distinct cover src per restaurant | PASS | 8 unique srcs | 8 unique of 8: ['/assets/images/adobo.jpg', '/assets/images/filipino-dining.jpg', '/assets/images/inasal.jpg', '/assets/images/kokok.webp', '/assets/images/lechon.jpg', '/assets/images/pandesal.jpg', '/assets/images/samgyup.jpg', '/assets/images/wings.jpg'] | NIT |  |
| 106 | load KOKOKS for hours | PASS | GET http://localhost:8080/discover/tenant-kokoks-003 -> (200,) non-blank | status=200 bytes=30312 | NIT |  |
| 107 | operating hours — no UTC label | PASS | no 'UTC' in hours text | clean | MINOR |  |
| 108 | operating hours — PHT or AM/PM present | PASS | PHT or AM/PM present | present | MINOR |  |
| 109 | seo home load | PASS | GET http://localhost:8080/ -> (200,) non-blank | status=200 bytes=27020 | NIT |  |
| 110 | SEO / — title + meta description | PASS | non-empty <title> and meta description | {"title": "Panlasang Pinoy \u2014 Lasang Pinoy. Sarap Pinoy. Sama-sama.", "desc": "Panlasang Pinoy \u2014 The taste of Filipino hospitality. Reservations, floor plans, menus, and ledgers for Filipino restaurants."} | MAJOR |  |
| 111 | seo slug page load | PASS | GET http://localhost:8080/restaurants/kokoks -> (200,) non-blank | status=200 bytes=30312 | NIT |  |
| 112 | SEO /restaurants/kokoks — title contains KOKOKS | PASS | present/contains | KOKOKS — Contemporary Dining in Main Campus Square, Cavite / Panlasang Pinoy | NIT |  |
| 113 | SEO /restaurants/kokoks — meta description non-empty | PASS | present/contains | KOKOKS — Contemporary Dining in Main Campus Square, Cavite. Rated 4.6/5 from 5 r | NIT |  |
| 114 | SEO /restaurants/kokoks — canonical /restaurants/kokoks | PASS | present/contains | http://localhost:8080/restaurants/kokoks | NIT |  |
| 115 | SEO /restaurants/kokoks — og:title present | PASS | present/contains | KOKOKS — Contemporary Dining in Main Campus Square, Cavite / Panlasang Pinoy | NIT |  |
| 116 | SEO /restaurants/kokoks — twitter:card present | PASS | present/contains | summary_large_image | NIT |  |
| 117 | SEO /restaurants/kokoks — JSON-LD Restaurant | PASS | ld+json parses with @type Restaurant | @type=Restaurant | NIT |  |
| 118 | SEO /sitemap.xml — lists kokoks, excludes internal tenants | PASS | 200, contains /restaurants/kokoks, no conc-org/cvsu | status=200 kokoks=True internal_leak=False | MAJOR |  |
| 119 | SEO /robots.txt — admin disallow + sitemap | PASS | Disallow: /admin/ and Sitemap: present | status=200 body='User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /superadmin/\nDisallow: /api/\nDisallow: /bookings/\nDisallow: /waitlist/\nDisallow: /customer/\nDisallow: /user/\n' | NIT |  |
| 120 | SEO /restaurants/dos-tres | PASS | 200 | status=200 | NIT |  |
| 121 | SEO /restaurants/kripy-papi | PASS | 200 | status=200 | NIT |  |
| 122 | SEO /restaurants/on-d-wings | PASS | 200 | status=200 | NIT |  |
| 123 | SEO /restaurants/nonexistent-slug — 404 not 500 | PASS | 404 | status=404 | NIT |  |
| 124 | auth-gate GET /deposits/balance | PASS | 401/403/4xx (no balance leak) | status=401 leak=False | NIT |  |
| 125 | auth-gate GET /loyalty/points | PASS | 401/403/4xx (no balance leak) | status=401 leak=False | NIT |  |
| 126 | journey diner — KOKOKS detail opens | PASS | url is canonical /restaurants/kokoks | http://localhost:8080/restaurants/kokoks | BLOCKER |  |
| 127 | journey diner — menu items render | PASS | >0 .digital-menu-item | 5 items | NIT |  |
| 128 | journey diner — time picker modal syncs selects+start_at | PASS | hour=20 minute=45 start_at_utc populated | hour=20 minute=45 start_at=2026-12-12T20:45 | MAJOR |  |
| 129 | journey diner — booking confirmation token URL | PASS | redirect to /bookings/<token> showing code + PHT | url=http://localhost:8080/bookings/43f38bde83c295b12e88e8966a72817005a0 code=True pht=True ref=True | NIT |  |
| 130 | journey review — submit accepted (redirect/JSON) | PASS | moderation accepted | landed_json=False url=http://localhost:8080/restaurants/kokoks#reviews | MINOR |  |
| 131 | journey review — pending review hidden publicly | PASS | approved=0 review absent from public page | visible=False | NIT |  |
| 132 | journey review — DB row approved=0 | PASS | row exists with approved=0 | row=2a04f60970341c0a8e4c5583edfa142b8ecd	0 | NIT |  |
| 133 | journey review — KOKOKS admin login | PASS | kokoks tenant admin session | url=http://localhost:8080/admin/dashboard | MAJOR |  |
| 134 | journey review — moderation queue lists pending review | PASS | e2e-human review row visible | found=True | NIT |  |
| 135 | journey review — admin UI offers Approve action | PASS | Approve control present | found | NIT |  |
| 136 | journey review — approved review appears publicly | PASS | approved=1 review visible on public page | visible=True | NIT |  |
| 137 | journey waitlist — join lands on tracking view | PASS | queue position shown | url=http://localhost:8080/waitlist/4372d9b873ce6a75ac99f1ae145db48dfb4f/position | NIT |  |
| 138 | journey cleanup — booking cancelled | PASS | cancel submitted | clicked | NIT |  |
| 139 | admin — login lands on /admin | PASS | /admin/dashboard | http://localhost:8080/admin/dashboard | NIT |  |
| 140 | admin dashboard | PASS | GET http://localhost:8080/admin/dashboard -> (200,) non-blank | status=200 bytes=11981 | NIT |  |
| 141 | admin — /admin/dashboard 200 | PASS | 200 | status via goto | BLOCKER |  |
| 142 | admin users page | PASS | GET http://localhost:8080/admin/users -> (200,) non-blank | status=200 bytes=38119 | NIT |  |
| 143 | admin — /admin/users paginates (50/page) | PASS | erp pager present (50/page) | pager=5 summary='Showing 1–50 of 1367 entries' | MAJOR |  |
| 144 | admin restaurants page | PASS | GET http://localhost:8080/admin/restaurants -> (200,) non-blank | status=200 bytes=8043 | NIT |  |
| 145 | admin — /admin/restaurants shows tenant view | PASS | 'My Restaurant' view, no superadmin chrome | ok=True my_restaurant=True superadmin_chrome=False | NIT |  |
| 146 | admin — logout | PASS | session ended | http://localhost:8080/login?logged_out=1 | NIT |  |
| 147 | superadmin — login | PASS | superadmin session | http://localhost:8080/superadmin/dashboard | BLOCKER |  |
| 148 | superadmin users | PASS | GET http://localhost:8080/superadmin/users -> (200,) non-blank | status=200 bytes=35992 | NIT |  |
| 149 | superadmin — /superadmin/users pager | PASS | users page with pager | pager=5 summary='Showing 1–50 of 15094 entries' | MAJOR |  |
| 150 | superadmin orgs | PASS | GET http://localhost:8080/superadmin/organizations -> (200,) non-blank | status=200 bytes=14714 | NIT |  |
| 151 | superadmin — /superadmin/organizations lists tenants | PASS | org list | status ok=True | MAJOR |  |
| 152 | admin settings page | PASS | GET http://localhost:8080/admin/settings -> (200,) non-blank | status=200 bytes=6425 | NIT |  |
| 153 | superadmin — /admin/settings (test-email) loads | PASS | settings page with email test | ok=True email_ui=True | NIT |  |

## Failures (severity-ranked)

None.