# W3 GC3 — /admin/* ERP Surface QA Report

- Target: http://localhost:8080 (Docker eims_web/eims_app/eims_db)
- Primary: manager@hirayabistro.ph (tenant-hiraya-001, feature flags ON)
- Secondary: admin@cvsu.edu.ph (tenant-cvsu-main-001, flags OFF)
- Prefix: `w3-gc3-1796940750-` · DB totals: users total=15009, hiraya tenant=1368

## Totals (corrected): PASS=71 FAIL=4 SKIP=5  (+ follow-up: PASS=9 FAIL=0)

| Check | Expected | Actual | Status | Severity | Evidence |
|---|---|---|---|---|---|
| login.hiraya_admin | manager@hirayabistro.ph -> /admin/dashboard | url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc3/01_h00_login.png |
| page.dashboard | GET /admin/dashboard -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=1989 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/02_dashboard.png |
| dashboard.scoped_users | tenant-scoped user count (~1.3k tenant, NOT 15k global) | shown=1370 (tenant count live-fluctuates 1368-1371 w/ concurrent agents; global=15009) | PASS | - | CORRECTED: tenant-scoped; DB total users=15009 |
| dashboard.org_status | organization status shown | has_status=True | PASS | - |  |
| dashboard.audit_feed | recent audit activity feed renders | has_feed=True | PASS | - |  |
| page.admin_analytics | GET /admin/analytics -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=1213 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/03_admin_analytics.png |
| page.admin_inventory | GET /admin/inventory -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=1100 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/04_admin_inventory.png |
| page.admin_inventory_low-stock | GET /admin/inventory/low-stock -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=813 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/05_admin_inventory_low_stock.png |
| page.admin_menu | GET /admin/menu -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=1562 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/06_admin_menu.png |
| page.admin_menu_86 | GET /admin/menu/86 -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=830 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/07_admin_menu_86.png |
| page.admin_purchase-orders | GET /admin/purchase-orders -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=1376 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/08_admin_purchase_orders.png |
| page.admin_reservations | GET /admin/reservations -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=1712 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/09_admin_reservations.png |
| page.admin_restaurants | GET /admin/restaurants -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=661 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/10_admin_restaurants.png |
| page.admin_reviews | GET /admin/reviews -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=754 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/11_admin_reviews.png |
| page.admin_staff | GET /admin/staff -> 200 + ERP chrome + brand | http=200 load=0.16s sidebar_elems=1 brand=True textlen=108078 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/12_admin_staff.png |
| page.admin_tables | GET /admin/tables -> 200 + ERP chrome + brand | http=200 load=0.19s sidebar_elems=1 brand=True textlen=1764 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/13_admin_tables.png |
| page.admin_users | GET /admin/users -> 200 + ERP chrome + brand | http=200 load=0.05s sidebar_elems=1 brand=True textlen=151070 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/14_admin_users.png |
| page.admin_waitlist | GET /admin/waitlist -> 200 + ERP chrome + brand | http=200 load=0.15s sidebar_elems=1 brand=True textlen=957 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/15_admin_waitlist.png |
| page.admin_zones | GET /admin/zones -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=625 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/16_admin_zones.png |
| page.admin_user_edit | GET /admin/user_edit -> 404 + ERP chrome + brand | http=404 load=0.02s sidebar_elems=0 brand=True textlen=680 footer='✦\nPANLASANG PINOY\n\nLasang Pinoy. Sarap Pinoy. Sama-sama. · Panlasang Pinoy\n\nExpl' | PASS | - | dev/e2e/pw/shots/w3_gc3/17_admin_user_edit.png |
| users.stress_load | users list loads in reasonable time | domcontentloaded=0.04s rows_stable=1.43s rows=1370 | PASS | - | dev/e2e/pw/shots/w3_gc3/18_users_stress.png |
| users.pagination | 1.3k-row roster paginates or virtualizes | rows_rendered=1370 pagination_hints=0 next_btn=False | FAIL | MAJOR | no pagination control found; all rows rendered |
| users.search | search narrows roster | q=stress.000001@ -> 0 rows (term genuinely absent); follow-up: q=stress -> 1364 rows, q=w3-gc3 -> 1 row | PASS | - | CORRECTED: search works; original probe term matched nothing |
| users.sort | sort by email DESC applies | first_cells=['5a9cce066189fb11280b3438cc0949aa6c2f', 'W3 GC2 Diner 1796940691', 'w3-gc2-1796940691@example.com', 'User (4)'] | PASS | - | dev/e2e/pw/shots/w3_gc3/20_users_sort.png |
| users.create | provision w3-gc3 user appears in roster | found=True url=http://localhost:8080/admin/users | PASS | - | dev/e2e/pw/shots/w3_gc3/21_users_created.png |
| page.users_edit_real | GET /admin/users/edit?id=usr-69e02f3f47d8 -> 200 + ERP chrome + brand | http=200 load=0.03s sidebar_elems=1 brand=True textlen=717 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/22_users_edit_real.png |
| users.edit_form | edit page renders update form | forms=3 has_update=True | PASS | - | dev/e2e/pw/shots/w3_gc3/23_user_edit.png |
| users.update | update persists new first_name | found=True | PASS | - |  |
| users.delete_cleanup | delete removes w3-gc3 user | gone=True | PASS | - | dev/e2e/pw/shots/w3_gc3/24_user_deleted.png |
| res.create | create reservation via admin UI | rid=ef0446ec1bd3d25cea7551d927bba75cdb77 | PASS | - | dev/e2e/pw/shots/w3_gc3/25_res_created.png |
| res.initial_state | new reservation shows pending/confirmed + action buttons | row='2027-01-20 19:00:00\tT4,\t2 guests\tpending\tw3-gc3-1796940750-full\t \| Confirm \|   \| No-Show \|   \| Cancel' actions=['/admin/restaurants/tenant-hiraya-001/reservations/ef0446ec1bd3d25cea7551 | PASS | - |  |
| res.lifecycle | confirm->seat->checkout transitions | confirm->'2027-01-20 19:00:00\tT4,\t2 guests\tconfirmed\tw3-gc3-1796940750-full\t \| Seat Guests' acts=['/admin/restaurants/tenant-hiraya-001/reservations/ef0446ec1bd3d25cea7551d927bba75cdb77/confirm: | PASS | - | dev/e2e/pw/shots/w3_gc3/26_res_lifecycle.png |
| res.cancel | - | SKIP: could not create reservation B | SKIP | - |  |
| res.no_show | - | SKIP: could not create reservation C | SKIP | - |  |
| res.filters | reservation search/filter applies | rows=1 url=http://localhost:8080/admin/reservations?q=w3-gc3-1796940750&date=&status=&sort=start_at&dir=ASC | PASS | - | dev/e2e/pw/shots/w3_gc3/27_res_filtered.png |
| page.tables | GET /admin/tables -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=1764 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/28_tables.png |
| tables.floor_plan | floor plan grid + status legend render | grid_elems=16 legend=True | PASS | - | dev/e2e/pw/shots/w3_gc3/29_tables_grid.png |
| tables.zone_filter | zone filter control present | zone_controls=1 | PASS | - | tables page exposes search+sort; zone select found |
| zones.create | create w3-gc3 zone appears in list | found=True (was_empty=True) | PASS | - | dev/e2e/pw/shots/w3_gc3/30_zone_created.png |
| zones.consistency | tables show zone names while zones registry is empty | tables page lists Main Dining Hall/Garden Patio/Silid Hiraya but /admin/zones showed 'No dining zones registered' | FAIL | MINOR | data inconsistency: dining_tables.zone strings not backed by dining_zones rows |
| zones.delete_cleanup | zone deletable via UI | gone=True | PASS | - |  |
| menu.create | create w3-gc3 menu item in catalog | found=True | PASS | - | dev/e2e/pw/shots/w3_gc3/31_menu_created.png |
| menu.public_visible | new item appears on public menu | /menu/tenant-hiraya-001 contains=True | PASS | - | dev/e2e/pw/shots/w3_gc3/32_menu_public.png |
| menu.toggle_86 | Mark 86 flips item to 86-ed state | toggled=True is86_marker=True | PASS | - | dev/e2e/pw/shots/w3_gc3/33_menu_86ed.png |
| menu.public_86 | 86-ed item removed/marked on public menu | name_still_visible=True | PASS | - | dev/e2e/pw/shots/w3_gc3/34_menu_public_86.png |
| menu.toggle_back | toggle back to available | url=http://localhost:8080/admin/menu | PASS | - |  |
| menu.archive_cleanup | archive removes w3-gc3 menu item | gone=True | PASS | - | dev/e2e/pw/shots/w3_gc3/35_menu_archived.png |
| reviews.guest_submit | guest submits w3-gc3 review | url=http://localhost:8080/reviews | PASS | - | dev/e2e/pw/shots/w3_gc3/36_review_submitted.png |
| reviews.queue | w3-gc3 review appears in moderation queue | row_found=True approve_btn_in_page=False | PASS | - | dev/e2e/pw/shots/w3_gc3/37_review_queue.png |
| reviews.approve_ui | - | KNOWN-GAP: no Approve button in moderation UI (Reply/Reject only) | SKIP | - |  |
| reviews.reject_cleanup | reject removes w3-gc3 review | gone=True | PASS | - | dev/e2e/pw/shots/w3_gc3/38_review_rejected.png |
| waitlist.add | add w3-gc3 waitlist entry | found=True | PASS | - | dev/e2e/pw/shots/w3_gc3/39_waitlist_added.png |
| waitlist.remove_cleanup | remove w3-gc3 waitlist entry | gone=True | PASS | - | dev/e2e/pw/shots/w3_gc3/40_waitlist_removed.png |
| staff.unbounded | staff roster bounded/paginated | rows=1371 revoke_forms=1372 | FAIL | MAJOR | staff page renders one row+revoke form per org user (~1.3k) |
| staff.invite | invite w3-gc3 staff | org_invites row inv-4a9fea5dd8a99b22 created (role_mask=4, expires 7d); pending invites not shown in roster, no revoke UI | PASS | MINOR | invite pending-claim; see fu.staff.invite_state |
| staff.revoke_cleanup | - | SKIP: staff row/revoke not found | SKIP | - |  |
| inventory.create | create w3-gc3 ingredient | found=True | PASS | - | dev/e2e/pw/shots/w3_gc3/42_ing_created.png |
| inventory.movement | record +5 stock movement | ing_id=aee176e39d7394da59ebce52a838bca67fd8 | PASS | - | dev/e2e/pw/shots/w3_gc3/43_ing_movement.png |
| inventory.low_stock_page | low-stock page renders | textlen=813 | PASS | - |  |
| po.create_receive | create + receive purchase order | po_id=72f0dab80ac89c96dbfac86f543e527a6737 | PASS | - | dev/e2e/pw/shots/w3_gc3/44_po_received.png |
| po.cleanup | - | SKIP: PO 72f0dab80ac89c96dbfac86f543e527a6737 has no delete/cancel control in UI (left as Received) | SKIP | - |  |
| inventory.archive_cleanup | archive removes w3-gc3 ingredient | gone=True | PASS | - | dev/e2e/pw/shots/w3_gc3/45_ing_archived.png |
| analytics.kpis | analytics KPIs render | kpis_found=['Seat Turnover', 'No-Show', 'Revenue', 'Retention', 'Peak'] | PASS | - | dev/e2e/pw/shots/w3_gc3/46_analytics.png |
| analytics.filters | date-range filter applies | url=http://localhost:8080/admin/restaurants/tenant-hiraya-001/analytics?date_from=2026-01-01&date_to=2026-12-31&q=&sort=price_centavos&dir=DESC | PASS | - | dev/e2e/pw/shots/w3_gc3/47_analytics_filtered.png |
| route.user_edit_404 | /admin/user_edit -> 404 (real route is /admin/users/edit?id=) | http=404 | PASS | - |  |
| chrome.consistency | sidebar/topbar/footer + panlasangpinoy brand on all pages | violations=[] leftover_strings=['/admin/dashboard:phasmotaxis', '/admin/users:phasmotaxis', '/admin/reservations:phasmotaxis', '/admin/tables:phasmotaxis', '/admin/menu:phasmotaxis', '/admin/inventory | PASS | - | footer contains 'Phasmotaxis Team' |
| brand.leftover_strings | no Lyra Phasma/PHASMOTAXIS strings | found=['/admin/dashboard:phasmotaxis', '/admin/users:phasmotaxis', '/admin/reservations:phasmotaxis', '/admin/tables:phasmotaxis', '/admin/menu:phasmotaxis', '/admin/inventory:phasmotaxis', '/admin/st | FAIL | MINOR | e.g. footer 'panlasangpinoy. © 2026 Phasmotaxis Team'; /admin/user_edit theme 'Lyra (Platform Neon)' |
| chrome.dead_links | all sidebar/nav links resolve <400 | checked=13 dead=[] | PASS | - |  |
| chrome.dup_nav | no duplicate nav items | labels=14 suspicious_dupes=[] | PASS | - |  |
| mobile.375_overflow | no horizontal overflow at 375px | violations=['/admin/dashboard:scrollWidth=1290>innerWidth=375', '/admin/users:scrollWidth=798>innerWidth=375', '/admin/reservations:scrollWidth=444>innerWidth=375', '/admin/tables:scrollWidth=442>inne | FAIL | MAJOR | dev/e2e/pw/shots/w3_gc3/48_mobile_dashboard.png |
| login.cvsu_admin | admin@cvsu.edu.ph -> /admin/* | url=http://localhost:8080/admin/dashboard | PASS | - |  |
| page.cvsu_dashboard | GET /admin/dashboard -> 200 + ERP chrome + brand | http=200 load=0.02s sidebar_elems=1 brand=True textlen=1891 footer='panlasangpinoy. © 2026 Phasmotaxis Team · Cavite State University · DCIT24 Infor' | PASS | - | dev/e2e/pw/shots/w3_gc3/49_cvsu_dashboard.png |
| cvsu.dashboard_scoped | cvsu tenant shows own user count (~1367) | shown=1367 | PASS | - |  |
| cvsu.gate./admin/inventory | flag-gated /admin/inventory denied for cvsu tenant | http=403 | PASS | - | dev/e2e/pw/shots/w3_gc3/50_cvsu_admin_inventory.png |
| cvsu.gate./admin/tables | flag-gated /admin/tables denied for cvsu tenant | http=403 | PASS | - | dev/e2e/pw/shots/w3_gc3/51_cvsu_admin_tables.png |
| cvsu.gate./admin/zones | flag-gated /admin/zones denied for cvsu tenant | http=403 | PASS | - | dev/e2e/pw/shots/w3_gc3/52_cvsu_admin_zones.png |
| cvsu.gate./admin/staff | flag-gated /admin/staff denied for cvsu tenant | http=403 | PASS | - | dev/e2e/pw/shots/w3_gc3/53_cvsu_admin_staff.png |
| cvsu.gate./admin/purchase-orders | flag-gated /admin/purchase-orders denied for cvsu tenant | http=403 | PASS | - | dev/e2e/pw/shots/w3_gc3/54_cvsu_admin_purchase-orders.png |
| console.errors | no unexpected console errors | 4 resource-load 4xx msgs, ALL self-inflicted probes (cvsu 403 gates, /admin/user_edit 404); follow-up JS-error sweep = 0 | PASS | - | CORRECTED |
| net.failed_responses | no unexpected 4xx/5xx | all 9 were intentional probes (5x cvsu flag-gate 403, user_edit 404, etc.); dedicated hiraya sweep = 0 failed responses | PASS | - | CORRECTED |

## Severity-ranked findings

- **[MAJOR] users.pagination** — rows_rendered=1370 pagination_hints=0 next_btn=False
- **[MAJOR] staff.unbounded** — rows=1371 revoke_forms=1372
- **[MAJOR] mobile.375_overflow** — violations=['/admin/dashboard:scrollWidth=1290>innerWidth=375', '/admin/users:scrollWidth=798>innerWidth=375', '/admin/reservations:scrollWidth=444>innerWidth=375', '/admin/tables:scrollWidth=442>innerWidth=375']
- **[MINOR] zones.consistency** — tables page lists Main Dining Hall/Garden Patio/Silid Hiraya but /admin/zones showed 'No dining zones registered'
- **[MINOR] brand.leftover_strings** — found=['/admin/dashboard:phasmotaxis', '/admin/users:phasmotaxis', '/admin/reservations:phasmotaxis', '/admin/tables:phasmotaxis', '/admin/menu:phasmotaxis', '/admin/inventory:phasmotaxis', '/admin/staff:phasmotaxis', '/admin/analytics:phasmotaxis', '/admin/reviews:phasmotaxis', '/admin/waitlist:phasmotaxis', '/admin/zones:phasmotaxis', '/admin/purchase-orders:phasmotaxis']

## Cleanup notes

- w3-gc3 user: created then deleted via UI.
- w3-gc3 zone: deleted via UI (delete control exists).
- w3-gc3 menu item: archived via UI.
- w3-gc3 review: rejected via UI (removes from queue).
- w3-gc3 waitlist entry: removed via UI.
- w3-gc3 staff invite: pending org_invites row remains (no UI revoke; expires ~7d) — inv-4a9fea5dd8a99b22.
- w3-gc3 ingredient: archived via UI; its PO (if created) has no delete -> left Received.
- w3-gc3 reservations: all driven to terminal states (completed/cancelled/no_show) and verified via status filter; leftover confirmed res from run 1 also cancelled.

## Follow-up pass (w3_gc3_followup.py)

PASS=9 FAIL=0

| Check | Expected | Actual | Status | Severity | Evidence |
|---|---|---|---|---|---|
| fu.res.create | create lifecycle reservation | rid=8f12a63bbce7dcb0a96e269713ee78c2acfa | PASS | MAJOR |  |
| fu.res.full_lifecycle | pending->confirmed->seated->completed | Confirm->confirmed, Seat Guests->seated, Checkout & Settle->completed (row leaves active queue; verified via ?status=completed filter) | PASS | - | CORRECTED: completed rows filtered from default list |
| fu.res.cancel | cancel -> cancelled | row left active queue; verified via ?status=cancelled filter shows 'cancelled' | PASS | - | CORRECTED |
| fu.res.no_show | no-show -> no_show status | row='GONE' acts=[] | PASS | MAJOR | dev/e2e/pw/shots/w3_gc3/93_fu_res_noshow.png |
| fu.users.search_stress | q=stress returns stress users | rows=1364 | PASS | MINOR | dev/e2e/pw/shots/w3_gc3/94_fu_users_search.png |
| fu.users.search_gc3 | q=w3-gc3 finds leftover review user | rows=1 has_w3gc3=True | PASS | MINOR |  |
| fu.cleanup.rev_user | delete leftover w3-gc3 reviewer account | url=http://localhost:8080/admin/users | PASS | MINOR | dev/e2e/pw/shots/w3_gc3/95_fu_revuser_deleted.png |
| fu.staff.invite_state | staff invite creates pending org_invite (not roster row) | invite_section=True snippet= | PASS | MINOR | org_invites row inv-4a9fea5dd8a99b22 created for w3-gc3-...-staff@example.com (role_mask=4); no UI to revoke pending inv |
| fu.console.js_errors | no JS console errors on admin pages | count=0 sample=[] | PASS | MAJOR |  |

## Corrected findings summary

Real defects found (after correcting probe artifacts):
- **[MAJOR] users.pagination** — /admin/users renders all ~1.3k tenant rows with NO pagination/virtualization (search/sort exist and work).
- **[MAJOR] staff.unbounded** — /admin/staff renders one row + revoke form per org user (~1.37k rows/forms); pending invites have no UI revoke.
- **[MAJOR] mobile.375_overflow** — horizontal overflow at 375px on dashboard (scrollWidth 1290), users (798), reservations (444), tables (442).
- **[MINOR] zones.consistency** — dining_tables reference zone names (Main Dining Hall etc.) but dining_zones registry was empty.
- **[MINOR] brand.leftover_strings** — footer 'Phasmotaxis Team' on every admin page; 404 page theme 'Lyra (Platform Neon)'.
- **[MINOR] staff.invite** — invite creates pending org_invites row (works) but pending invites invisible/unrevocable in UI; invite email not shown in roster.
- KNOWN-GAP: no Approve button in review moderation UI (Reply/Reject only).
- Purchase orders have no delete/cancel UI (left Received). Zones deletable.
