# G3 Admin ERP — Report

Run: 2026-12-09T07:32:36.121014+00:00  BASE=http://localhost:8080
E2E tag: `e2e-g3-1796801493`  Admin tenant: `tenant-cvsu-main-001` (flags OFF)  Flag tenant: `tenant-hiraya-001` (flags ON, via superadmin session)

| # | Check | Expected | Actual | Status | Severity | Evidence |
|---|-------|----------|--------|--------|----------|----------|
| 1 | admin.login | admin login -> /admin/dashboard | url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/g3/01_a00_admin_login.png |
| 2 | page./admin/dashboard | GET /admin/dashboard -> 200 | http=200 url=http://localhost:8080/admin/dashboard shell_elems=2 panels=5 textlen=1926 | PASS | - | dev/e2e/pw/shots/g3/02__admin_dashboard.png |
| 3 | page./admin/analytics | GET /admin/analytics -> 200 | http=200 url=http://localhost:8080/admin/analytics shell_elems=2 panels=7 textlen=1031 | PASS | - | dev/e2e/pw/shots/g3/03__admin_analytics.png |
| 4 | page./admin/inventory | GET /admin/inventory -> 403 | http=403 url=http://localhost:8080/admin/inventory shell_elems=0 (error page, no shell expected) | PASS | - | dev/e2e/pw/shots/g3/04__admin_inventory.png |
| 5 | page./admin/inventory/low-stock | GET /admin/inventory/low-stock -> 403 | http=403 url=http://localhost:8080/admin/inventory/low-stock shell_elems=0 (error page, no shell expected) | PASS | - | dev/e2e/pw/shots/g3/05__admin_inventory_low_stock.png |
| 6 | page./admin/menu | GET /admin/menu -> 200 | http=200 url=http://localhost:8080/admin/menu shell_elems=2 panels=4 textlen=849 | PASS | - | dev/e2e/pw/shots/g3/06__admin_menu.png |
| 7 | page./admin/menu/86 | GET /admin/menu/86 -> 200 | http=200 url=http://localhost:8080/admin/menu/86 shell_elems=2 panels=4 textlen=849 | PASS | - | dev/e2e/pw/shots/g3/07__admin_menu_86.png |
| 8 | page./admin/purchase-orders | GET /admin/purchase-orders -> 403 | http=403 url=http://localhost:8080/admin/purchase-orders shell_elems=0 (error page, no shell expected) | PASS | - | dev/e2e/pw/shots/g3/08__admin_purchase_orders.png |
| 9 | page./admin/reservations | GET /admin/reservations -> 200 | http=200 url=http://localhost:8080/admin/reservations shell_elems=2 panels=5 textlen=1281 | PASS | - | dev/e2e/pw/shots/g3/09__admin_reservations.png |
| 10 | page./admin/restaurants | GET /admin/restaurants -> 200 | http=200 url=http://localhost:8080/admin/restaurants shell_elems=2 panels=4 textlen=680 | PASS | - | dev/e2e/pw/shots/g3/10__admin_restaurants.png |
| 11 | page./admin/restaurants/create | GET /admin/restaurants/create -> 403 | http=403 url=http://localhost:8080/admin/restaurants/create shell_elems=0 (error page, no shell expected) | PASS | - | dev/e2e/pw/shots/g3/11__admin_restaurants_create.png |
| 12 | page./admin/reviews | GET /admin/reviews -> 200 | http=200 url=http://localhost:8080/admin/reviews shell_elems=2 panels=3 textlen=594 | PASS | - | dev/e2e/pw/shots/g3/12__admin_reviews.png |
| 13 | page./admin/staff | GET /admin/staff -> 403 | http=403 url=http://localhost:8080/admin/staff shell_elems=0 (error page, no shell expected) | PASS | - | dev/e2e/pw/shots/g3/13__admin_staff.png |
| 14 | page./admin/tables | GET /admin/tables -> 403 | http=403 url=http://localhost:8080/admin/tables shell_elems=0 (error page, no shell expected) | PASS | - | dev/e2e/pw/shots/g3/14__admin_tables.png |
| 15 | page./admin/users | GET /admin/users -> 200 | http=200 url=http://localhost:8080/admin/users shell_elems=2 panels=4 textlen=1065 | PASS | - | dev/e2e/pw/shots/g3/15__admin_users.png |
| 16 | page./admin/users/edit | GET /admin/users/edit -> 404 | http=404 url=http://localhost:8080/admin/users/edit shell_elems=0 (error page, no shell expected) | PASS | - | dev/e2e/pw/shots/g3/16__admin_users_edit.png |
| 17 | page./admin/waitlist | GET /admin/waitlist -> 200 | http=200 url=http://localhost:8080/admin/waitlist shell_elems=2 panels=5 textlen=901 | PASS | - | dev/e2e/pw/shots/g3/17__admin_waitlist.png |
| 18 | page./admin/zones | GET /admin/zones -> 403 | http=403 url=http://localhost:8080/admin/zones shell_elems=0 (error page, no shell expected) | PASS | - | dev/e2e/pw/shots/g3/18__admin_zones.png |
| 19 | page.users_edit_real | GET /admin/users/edit?id=usr-admin-002 -> 200 | http=200 url=http://localhost:8080/admin/users/edit?id=usr-admin-002 shell_elems=2 panels=3 textlen=719 | PASS | - | dev/e2e/pw/shots/g3/19__admin_users_edit_id_usr_admin_002.png |
| 20 | menu.create | create menu item appears in catalog | url=http://localhost:8080/admin/menu found=True | PASS | - | dev/e2e/pw/shots/g3/20_a10_menu_created.png |
| 21 | menu.toggle_86_off | Mark 86 -> badge flips to 86-ed | badge86=True url=http://localhost:8080/admin/menu | PASS | - | dev/e2e/pw/shots/g3/21_a11_menu_86ed.png |
| 22 | menu.toggle_86_persist | 86 state persists after reload | persisted=True | PASS | - |  |
| 23 | menu.toggle_86_on | Mark Available -> back to live | back=True | PASS | - |  |
| 24 | menu.delete | archive menu item removes from catalog | gone=True | PASS | - | dev/e2e/pw/shots/g3/22_a12_menu_deleted.png |
| 25 | cleanup.menu_sweep | archive stale e2e-g3 menu items | done | PASS | - |  |
| 26 | users.create | provision user appears in roster | url=http://localhost:8080/admin/users found=True | PASS | - | dev/e2e/pw/shots/g3/23_a20_user_created.png |
| 27 | users.edit_page | GET /admin/users/edit?id=<e2e user> renders form | href=/admin/users/edit?id=usr-0f196c47cc19 forms=3 | PASS | - | dev/e2e/pw/shots/g3/24_a21_user_edit.png |
| 28 | users.update | update user first_name persists | found=True url=http://localhost:8080/admin/users | PASS | - |  |
| 29 | users.delete | delete user removes from roster | gone=True | PASS | - | dev/e2e/pw/shots/g3/25_a22_user_deleted.png |
| 30 | reservations.no_csv_export | CSV export control (KNOWN-GAP check) | export_refs=0 | PASS | - | no export control expected |
| 31 | reservations.csv_export | - | KNOWN-GAP: no CSV export control exists on /admin/reservations (route inventory has none) | SKIP | - |  |
| 32 | reservations.filters | filter/sort/search controls apply | url=http://localhost:8080/admin/reservations?q=zzz-no-match&date=&status=confirmed&sort=party_size&dir=DESC | PASS | - | dev/e2e/pw/shots/g3/26_a30_res_filters.png |
| 33 | reservations.create_no_tables | create w/o tables -> graceful validation error | status=422 body='{\n    "error": "Validation failed",\n    "fields": {\n        "table_ids": "At least one table must be selected"\n    }\n}' | PASS | - |  |
| 34 | page.reviews_admin | GET /admin/reviews -> 200 | http=200 url=http://localhost:8080/admin/reviews shell_elems=2 panels=3 textlen=594 | PASS | - | dev/e2e/pw/shots/g3/27__admin_reviews.png |
| 35 | analytics.kpis | analytics page shows KPI sections | has_peak=True has_top=True len=1031 | PASS | - | dev/e2e/pw/shots/g3/28_a40_analytics.png |
| 36 | rbac.admin_cross_tenant | admin GET other-tenant reservations -> 403 | http=403 | PASS | - | dev/e2e/pw/shots/g3/29_a41_cross_tenant.png |
| 37 | review.submit_1 | guest submits review via UI | url=http://localhost:8080/reviews | PASS | - | dev/e2e/pw/shots/g3/30_a50_review_submit1.png |
| 38 | review.submit_2 | guest submits review via UI | url=http://localhost:8080/reviews | PASS | - | dev/e2e/pw/shots/g3/31_a50_review_submit2.png |
| 39 | superadmin.login | superadmin login | url=http://localhost:8080/superadmin/dashboard | PASS | - |  |
| 40 | page.sub.analytics | GET /admin/restaurants/tenant-hiraya-001/analytics -> 200 UI | http=200 title='Restaurant Analytics & KPI' | PASS | - | dev/e2e/pw/shots/g3/32_s_analytics.png |
| 41 | page.sub.analytics_revenue | GET /admin/restaurants/tenant-hiraya-001/analytics/revenue -> 200 UI | http=200 title='' | PASS | - | dev/e2e/pw/shots/g3/33_s_analytics_revenue.png |
| 42 | page.sub.analytics_peak-hours | GET /admin/restaurants/tenant-hiraya-001/analytics/peak-hours -> 200 UI | http=200 title='' | PASS | - | dev/e2e/pw/shots/g3/34_s_analytics_peak-hours.png |
| 43 | page.sub.analytics_turnover | GET /admin/restaurants/tenant-hiraya-001/analytics/turnover -> 200 UI | http=200 title='' | PASS | - | dev/e2e/pw/shots/g3/35_s_analytics_turnover.png |
| 44 | page.sub.analytics_no-show-rate | GET /admin/restaurants/tenant-hiraya-001/analytics/no-show-rate -> 200 UI | http=200 title='' | PASS | - | dev/e2e/pw/shots/g3/36_s_analytics_no-show-rate.png |
| 45 | page.sub.analytics_top-items | GET /admin/restaurants/tenant-hiraya-001/analytics/top-items -> 200 UI | http=200 title='' | PASS | - | dev/e2e/pw/shots/g3/37_s_analytics_top-items.png |
| 46 | page.sub.menu | GET /admin/restaurants/tenant-hiraya-001/menu -> 200 UI | http=200 title='Menu & 86-List' | PASS | - | dev/e2e/pw/shots/g3/38_s_menu.png |
| 47 | page.sub.menu_86 | GET /admin/restaurants/tenant-hiraya-001/menu/86 -> 200 UI | http=200 title='86-List' | PASS | - | dev/e2e/pw/shots/g3/39_s_menu_86.png |
| 48 | page.sub.inventory | GET /admin/restaurants/tenant-hiraya-001/inventory -> 200 UI | http=200 title='Inventory - Ingredients' | PASS | - | dev/e2e/pw/shots/g3/40_s_inventory.png |
| 49 | page.sub.inventory_low-stock | GET /admin/restaurants/tenant-hiraya-001/inventory/low-stock -> 200 UI | http=200 title='Low Stock Alerts' | PASS | - | dev/e2e/pw/shots/g3/41_s_inventory_low-stock.png |
| 50 | page.sub.purchase-orders | GET /admin/restaurants/tenant-hiraya-001/purchase-orders -> 200 UI | http=200 title='Purchase Orders' | PASS | - | dev/e2e/pw/shots/g3/42_s_purchase-orders.png |
| 51 | page.sub.reservations | GET /admin/restaurants/tenant-hiraya-001/reservations -> 200 UI | http=200 title='Reservations Management' | PASS | - | dev/e2e/pw/shots/g3/43_s_reservations.png |
| 52 | page.sub.reservations_create | GET /admin/restaurants/tenant-hiraya-001/reservations/create -> 200 UI | http=200 title='New Reservation' | PASS | - | dev/e2e/pw/shots/g3/44_s_reservations_create.png |
| 53 | page.sub.reviews | GET /admin/restaurants/tenant-hiraya-001/reviews -> 200 UI | http=200 title='Review Moderation' | PASS | - | dev/e2e/pw/shots/g3/45_s_reviews.png |
| 54 | page.sub.staff | GET /admin/restaurants/tenant-hiraya-001/staff -> 200 UI | http=200 title='Staff & Role-Based Access Control' | PASS | - | dev/e2e/pw/shots/g3/46_s_staff.png |
| 55 | page.sub.staff_create | GET /admin/restaurants/tenant-hiraya-001/staff/create -> 200 UI | http=200 title='Invite Staff Member' | PASS | - | dev/e2e/pw/shots/g3/47_s_staff_create.png |
| 56 | page.sub.tables | GET /admin/restaurants/tenant-hiraya-001/tables -> 200 UI | http=200 title='Dining Tables & Floor Plan' | PASS | - | dev/e2e/pw/shots/g3/48_s_tables.png |
| 57 | page.sub.tables_create | GET /admin/restaurants/tenant-hiraya-001/tables/create -> 200 UI | http=200 title='Create Dining Table' | PASS | - | dev/e2e/pw/shots/g3/49_s_tables_create.png |
| 58 | page.sub.zones | GET /admin/restaurants/tenant-hiraya-001/zones -> 200 UI | http=200 title='Dining Zones' | PASS | - | dev/e2e/pw/shots/g3/50_s_zones.png |
| 59 | page.sub.zones_create | GET /admin/restaurants/tenant-hiraya-001/zones/create -> 200 UI | http=200 title='Create Dining Zone' | PASS | - | dev/e2e/pw/shots/g3/51_s_zones_create.png |
| 60 | page.sub.waitlist | GET /admin/restaurants/tenant-hiraya-001/waitlist -> 200 UI | http=200 title='Waitlist & Walk-ins' | PASS | - | dev/e2e/pw/shots/g3/52_s_waitlist.png |
| 61 | analytics.json.revenue | GET analytics/revenue -> 200 JSON | status=200 body='{\n    "org_id": "tenant-hiraya-001",\n    "revenue_centavos": 100000,\n    "revenue_formatted": "$1000.00"\n}' | PASS | - |  |
| 62 | analytics.json.peak-hours | GET analytics/peak-hours -> 200 JSON | status=200 body='{\n    "org_id": "tenant-hiraya-001",\n    "peak_hours": [\n        {\n            "hour_of_day": "15",\n            "reservation_count": 1,\n            "total_guest' | PASS | - |  |
| 63 | analytics.json.turnover | GET analytics/turnover -> 200 JSON | status=200 body='{\n    "org_id": "tenant-hiraya-001",\n    "total_capacity": 58,\n    "seated_guests": 10,\n    "turnover_rate": 0.17\n}' | PASS | - |  |
| 64 | analytics.json.no-show-rate | GET analytics/no-show-rate -> 200 JSON | status=200 body='{\n    "org_id": "tenant-hiraya-001",\n    "total_reservations": 35,\n    "no_shows": 25,\n    "no_show_rate_percent": 71.43\n}' | PASS | - |  |
| 65 | analytics.json.top-items | GET analytics/top-items -> 200 JSON | status=200 body='{\n    "org_id": "tenant-hiraya-001",\n    "top_items": [\n        {\n            "id": "menu-h-002",\n            "name": "Kare-Kareng Baka",\n            "price_cen' | PASS | - |  |
| 66 | zone.create | create zone appears in list | found=True url=http://localhost:8080/admin/restaurants/tenant-hiraya-001/zones | PASS | - | dev/e2e/pw/shots/g3/53_s10_zone_created.png |
| 67 | zone.update_ui | - | KNOWN-GAP: zones/:zone_id/edit renders list view; no edit form control exists | SKIP | - |  |
| 68 | table.create | create table (with coords) appears in roster | found=True | PASS | - | dev/e2e/pw/shots/g3/54_s20_table_created.png |
| 69 | table.edit_coords_ui | - | KNOWN-GAP: tables/:id/edit + coordinates routes exist but roster UI has no edit/drag controls | SKIP | - |  |
| 70 | inventory.create | create ingredient appears in list | found=True | PASS | - | dev/e2e/pw/shots/g3/55_s30_ing_created.png |
| 71 | inventory.movement | record stock movement | url=http://localhost:8080/admin/inventory | PASS | - | dev/e2e/pw/shots/g3/56_s31_movement.png |
| 72 | inventory.low_stock | low-stock page renders | len=782 | PASS | - | dev/e2e/pw/shots/g3/57_s32_lowstock.png |
| 73 | po.create | create purchase order appears | pending_in_page=True ingredient_row=True | PASS | - | dev/e2e/pw/shots/g3/58_s40_po_created.png |
| 74 | po.receive | receive PO -> status received | received=True | PASS | - | dev/e2e/pw/shots/g3/59_s41_po_received.png |
| 75 | staff.invite | invite staff -> 201 JSON | status=201 body='{\n    "id": "inv-d9b2eb920886bc02",\n    "email": "e2e-g3-1796801493-staff@example.com",\n    "role_mask": 8,\n    "role_label": "Front of House",\n    "token": "eef27817346de0ad69fd5b249765b08bb77d0cd753' | PASS | - | dev/e2e/pw/shots/g3/60_s50_staff_invite.png |
| 76 | waitlist.index_flag_org | GET per-restaurant waitlist -> 200 | http=200 title='Waitlist & Walk-ins' | PASS | - | dev/e2e/pw/shots/g3/61_s60_waitlist.png |
| 77 | waitlist.add | add party to waitlist | url=http://localhost:8080/admin/waitlist | PASS | - |  |
| 78 | waitlist.position_ui | - | KNOWN-GAP: waitlist/:entry_id/position route exists but queue UI has no position control | SKIP | - |  |
| 79 | waitlist.notify | notify -> status notified | found=True | PASS | - | dev/e2e/pw/shots/g3/62_s61_waitlist_notified.png |
| 80 | waitlist.remove | remove party from waitlist | gone=True | PASS | - | dev/e2e/pw/shots/g3/63_s62_waitlist_removed.png |
| 81 | cleanup.waitlist_sweep | remove stale e2e-g3 waitlist entries | removed=0 | PASS | - |  |
| 82 | reservation.create_1 | create reservation r1-seat-checkout | found=True table_attempt=0 url=http://localhost:8080/admin/restaurants/tenant-hiraya-001/reservations?q=e2e-g3-1796801493-r1-seat-checkout | PASS | - | dev/e2e/pw/shots/g3/64_s70_res1_created.png |
| 83 | reservation.create_2 | create reservation r2-noshow | found=True table_attempt=0 url=http://localhost:8080/admin/restaurants/tenant-hiraya-001/reservations?q=e2e-g3-1796801493-r2-noshow | PASS | - | dev/e2e/pw/shots/g3/65_s70_res2_created.png |
| 84 | reservation.create_3 | create reservation r3-cancel | found=True table_attempt=0 url=http://localhost:8080/admin/restaurants/tenant-hiraya-001/reservations?q=e2e-g3-1796801493-r3-cancel | PASS | - | dev/e2e/pw/shots/g3/66_s70_res3_created.png |
| 85 | reservation.pending_ui_gap | pending reservation exposes lifecycle actions | row='2027-01-19 19:00:00\tVIP-1,\t3 guests\tpending\te2e-g3-1796801493-r1-seat-checkout\tSettled' has_actions=False | FAIL | MAJOR | dev/e2e/pw/shots/g3/67_s70b_pending_settled.png |
| 86 | reservation.edit_ui | - | KNOWN-GAP: reservations/:res_id/edit + update routes exist but ledger UI has no edit form | SKIP | - |  |
| 87 | booking.lifecycle_create_1 | public booking e2e-g3-1796801493-lc-seat created+confirmed | bid=ade6337b245604ba39937a2cec5f1022c0b5 url=http://localhost:8080/bookings/ade6337b245604ba39937a2cec5f1022c0b5/confirm | PASS | - | dev/e2e/pw/shots/g3/68_s70c_booking1.png |
| 88 | booking.lifecycle_create_2 | public booking e2e-g3-1796801493-lc-noshow created+confirmed | bid=62774a33465e71886015a52fe8beec02a75b url=http://localhost:8080/bookings/62774a33465e71886015a52fe8beec02a75b/confirm | PASS | - | dev/e2e/pw/shots/g3/69_s70c_booking2.png |
| 89 | booking.lifecycle_create_3 | public booking e2e-g3-1796801493-lc-cancel created+confirmed | bid=9ec452183e109036e1297732d101ed3cd087 url=http://localhost:8080/bookings/9ec452183e109036e1297732d101ed3cd087/confirm | PASS | - | dev/e2e/pw/shots/g3/70_s70c_booking3.png |
| 90 | reservation.lifecycle_row | confirmed booking visible in admin ledger | found=True confirmed=True | PASS | - |  |
| 91 | reservation.seat | Seat Guests -> seated | row='2027-02-20 18:30:00\tT4,\t2 guests\tseated\tGuest: e2e-g3-1796801493-bk1 | Phone: +639170000099 | Notes: e2e-g3-1796801493-l' | PASS | - |  |
| 92 | reservation.checkout | Checkout -> completed | row='2027-02-20 18:30:00\tT4,\t2 guests\tcompleted\tGuest: e2e-g3-1796801493-bk1 | Phone: +639170000099 | Notes: e2e-g3-179680149' | PASS | - | dev/e2e/pw/shots/g3/71_s71_res_checkout.png |
| 93 | reservation.no_show | No-Show -> no_show status | row='2027-02-20 19:45:00\te2e-1796566062-T1,\t2 guests\tno show\tGuest: e2e-g3-1796801493-bk2 | Phone: +639170000099 | Notes: e2e' | PASS | - | dev/e2e/pw/shots/g3/72_s72_res_noshow.png |
| 94 | reservation.cancel | Cancel -> cancelled status | row='2027-02-21 20:45:00\tT5,\t2 guests\tcancelled\tGuest: e2e-g3-1796801493-bk3 | Phone: +639170000099 | Notes: e2e-g3-179680149' | PASS | - | dev/e2e/pw/shots/g3/73_s73_res_cancel.png |
| 95 | reservation.filters_flag | reservations filter params render | url=http://localhost:8080/admin/restaurants/tenant-hiraya-001/reservations?status=confirmed&sort=party_size&dir=DESC len=1930 | PASS | - |  |
| 96 | menu.create_flag | create menu item (flag org) | found=True | PASS | - |  |
| 97 | menu.86_list_flag | 86-ed item appears on /menu/86 | found=True | PASS | - | dev/e2e/pw/shots/g3/74_s80_menu86.png |
| 98 | cleanup.menu_sweep_flag | archive stale e2e-g3 hiraya menu items | done | PASS | - |  |
| 99 | reviews.queue | moderation queue lists reviews (incl e2e) | e2e_review_visible=True len=19010 | PASS | - | dev/e2e/pw/shots/g3/75_s90_reviews.png |
| 100 | reviews.approve_ui | - | KNOWN-GAP: approve route exists but moderation UI has no Approve button (only Reply/Reject) | SKIP | - |  |
| 101 | reviews.reply | reply to review persists | found=True | PASS | - | dev/e2e/pw/shots/g3/76_s91_review_reply.png |
| 102 | reviews.reject | reject deletes review from queue | gone=True | PASS | - | dev/e2e/pw/shots/g3/77_s92_review_reject.png |
| 103 | cleanup.zone | delete e2e zone | submitted | PASS | - |  |
| 104 | cleanup.table | delete e2e table | submitted | PASS | - |  |
| 105 | cleanup.ingredient | archive e2e ingredient | submitted | PASS | - |  |
| 106 | cleanup.pending_reservations | cancel 3 pending e2e reservations via guest booking UI | cancelled=3/3 | PASS | - |  |

**TOTALS: PASS=99 FAIL=1 SKIP=6**

## Failures
- **reservation.pending_ui_gap** [MAJOR]: expected `pending reservation exposes lifecycle actions`, got `row='2027-01-19 19:00:00\tVIP-1,\t3 guests\tpending\te2e-g3-1796801493-r1-seat-checkout\tSettled' has_actions=False` — dev/e2e/pw/shots/g3/67_s70b_pending_settled.png

## KNOWN-GAPs

- reservations.csv_export: KNOWN-GAP: no CSV export control exists on /admin/reservations (route inventory has none)
- zone.update_ui: KNOWN-GAP: zones/:zone_id/edit renders list view; no edit form control exists
- table.edit_coords_ui: KNOWN-GAP: tables/:id/edit + coordinates routes exist but roster UI has no edit/drag controls
- waitlist.position_ui: KNOWN-GAP: waitlist/:entry_id/position route exists but queue UI has no position control
- reservation.edit_ui: KNOWN-GAP: reservations/:res_id/edit + update routes exist but ledger UI has no edit form
- reviews.approve_ui: KNOWN-GAP: approve route exists but moderation UI has no Approve button (only Reply/Reject)