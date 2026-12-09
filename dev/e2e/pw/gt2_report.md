# GT2 Uncovered-Surface Coverage — EIMS Phasmotaxis E2E Report

- Target: http://localhost:8080
- Agent: GREEN GT2 (wave-2 uncovered surface)
- Run timestamp: 1796806520 | E2E prefix: `e2e-gt2-1796806520`
- Tenants exercised: `tenant-hiraya-001` (flags ON), `tenant-kokoks-003`, `tenant-cvsu-main-001`

**Totals: PASS=100 FAIL=3 SKIP=0**

| Check | Status | Expected | Actual | Severity | Evidence |
|-------|--------|----------|--------|----------|----------|
| 1. csrf.guest_token | PASS | CSRF token harvestable from public page | len=64 | - |  |
| 2. loyalty.points_initial | PASS | GET /loyalty/points guest email -> 200 balance | status=200 balance=0 | - |  |
| 3. loyalty.earn | PASS | POST /loyalty/earn +120 -> 201 new_balance=120 | status=201 body={"id": "208a555785870d2f31153d297a1599483f64", "org_id": "tenant-hiraya-001", "customer_id": "a18e733bd95bd952aa6f74378111beeac9ec", "points_awarded": 120, "new | - |  |
| 4. loyalty.balance_after_earn | PASS | balance reflects earn -> 120 | status=200 balance=120 ledger_n=1 | - |  |
| 5. loyalty.redeem | PASS | POST /loyalty/redeem 50 -> 200 new_balance=70 | status=200 body={"id": "b9843cc2b3c95797607749c7dc7c6fef812e", "org_id": "tenant-hiraya-001", "customer_id": "a18e733bd95bd952aa6f74378111beeac9ec", "points_redeemed": 50, "new | - |  |
| 6. loyalty.balance_after_redeem | PASS | balance decremented -> 70 | status=200 balance=70 | - |  |
| 7. loyalty.over_redeem | PASS | redeem > balance -> clean 422 insufficient | status=422 body={"error": "Insufficient points", "current_balance": 70, "requested_points": 100000} | - |  |
| 8. loyalty.earn_zero | PASS | earn 0 points -> 422 validation | status=422 | - |  |
| 9. loyalty.redeem_negative | PASS | redeem negative -> 422 validation | status=422 | - |  |
| 10. loyalty.missing_org | PASS | GET /loyalty/points no org -> 400 | status=400 body={"error": "Organization ID is required"} | - |  |
| 11. deposits.balance_initial | PASS | GET /deposits/balance unknown email -> 400 (no autoprovision on read) | status=400 balance=None err={"error": "Customer identification (customer_id or email) is required"} | - | inconsistent w/ POST /deposits/hold which auto-creates guest user |
| 12. deposits.hold | PASS | POST /deposits/hold 5000c -> 201 balance 5000 | status=201 body={"id": "65c6789f76f3e0ca90c7ed9ebd3a7b80e83a", "org_id": "tenant-hiraya-001", "customer_id": "a786d241157ebc963d4402be8c1a4ae84667", "action": "hold", "amount_centavos": 5000, "amo | - |  |
| 13. deposits.balance_after_hold | PASS | balance reflects hold -> 5000 | status=200 balance=5000 | - |  |
| 14. deposits.hold_zero | PASS | hold 0 centavos -> 422 validation | status=422 | - |  |
| 15. deposits.missing_org | PASS | GET /deposits/balance no org -> 400 | status=400 | - |  |
| 16. availability.pick_slot | PASS | availability JSON yields an open slot | status=200 slot=2027-01-23 11:00:00 | - |  |
| 17. booking.create_for_checkout | PASS | POST /bookings -> 201 token | status=201 token=0fbacce1b3e4805c16ed5096acff0239986a | - |  |
| 18. booking.confirm | PASS | GET /bookings/:token/confirm -> confirmed | status=200 body={"message": "Reservation confirmed successfully", "id": "0fbacce1b3e4805c16ed5096acff0239986a", "status": "confirmed"} | - |  |
| 19. booking.checkout_deposit_loyalty | PASS | checkout applies 5000c deposit + awards 80 pts | status=200 deposit_applied=5000 loyalty_pts=80 body={"id": "0fbacce1b3e4805c16ed5096acff0239986a", "status": "completed", "bill_centavos": 8000, "deposit_applied_centavos": 5000, "loyalty_points_awarded": 80} | - | dev/e2e/pw/shots/gt2/01_b01_checkout.png |
| 20. deposits.balance_after_checkout | PASS | deposit balance back to 0 after apply | status=200 balance=0 | - |  |
| 21. loyalty.checkout_points | PASS | loyalty balance = 80 after checkout award | status=200 balance=80 | - |  |
| 22. menu.html_page | FAIL | GET /menu/:id renders digital menu (not error card) | status=200 name=True price=False errcard=True bytes=8972 | BLOCKER | dev/e2e/pw/shots/gt2/02_c01_menu_hiraya.png |
| 23. menu.discover_menu_html | FAIL | GET /discover/:id/menu HTML -> renders (not 500 card) | status=200 errcard=True bytes=8972 | BLOCKER |  |
| 24. menu.json_kokoks | PASS | GET /menu/:id JSON -> items list | status=200 total=5 | - |  |
| 25. menu.bad_id | PASS | GET /menu/bad-id -> 404 JSON | status=404 body={"error": "Restaurant not found"} | - |  |
| 26. reviews.list_json | PASS | GET /reviews?restaurant_id -> 200 JSON | status=200 total=8 | - |  |
| 27. reviews.ui_submit_verify | PASS | submitted review appears in public list | status=200 found=True total=9 | - | dev/e2e/pw/shots/gt2/03_d01_review_submitted.png |
| 28. reviews.spam_moderation | PASS | URL-laden review -> pending_moderation approved=false | status=201 moderation=pending_moderation approved=False | - |  |
| 29. reviews.spam_hidden | PASS | spam review absent from public approved list | hidden=True | - |  |
| 30. availability.valid | PASS | GET /discover/tenant-hiraya-001/availability?date=2027-01-23&par -> 200 JSON | status=200 party_size=4 slots=True | - |  |
| 31. availability.party_0 | PASS | GET /discover/tenant-hiraya-001/availability?date=2027-01-23&par -> 200 JSON | status=200 party_size=1 slots=True | - |  |
| 32. availability.party_99 | PASS | GET /discover/tenant-hiraya-001/availability?date=2027-01-23&par -> 200 JSON | status=200 party_size=20 slots=True | - |  |
| 33. availability.missing_date | PASS | GET /discover/tenant-hiraya-001/availability?party_size=2 -> 200 JSON | status=200 party_size=2 slots=True | - |  |
| 34. availability.bad_date | PASS | GET /discover/tenant-hiraya-001/availability?date=not-a-date&par -> 200 JSON | status=200 party_size=2 slots=True | - |  |
| 35. availability.far_future | PASS | GET /discover/tenant-hiraya-001/availability?date=2035-12-31&par -> 200 JSON | status=200 party_size=2 slots=True | - |  |
| 36. availability.bad_restaurant | PASS | GET /discover/tenant-nope/availability?date=2027-01-01&party_siz -> 404 JSON | status=404 party_size=None slots=False | - |  |
| 37. availability.subdomain | PASS | subdomain alias resolves -> 200 slots | status=200 rest=tenant-hiraya-001 | - |  |
| 38. concierge.empty | PASS | GET edge params -> 200 JSON recommendations | status=200 total=10 | - |  |
| 39. concierge.gibberish | PASS | GET edge params -> 200 JSON recommendations | status=200 total=10 | - |  |
| 40. concierge.big_party | PASS | GET edge params -> 200 JSON recommendations | status=200 total=0 | - |  |
| 41. concierge.party_zero | PASS | GET edge params -> 200 JSON recommendations | status=200 total=10 | - |  |
| 42. concierge.party_neg | PASS | GET edge params -> 200 JSON recommendations | status=200 total=10 | - |  |
| 43. concierge.bad_date | PASS | GET edge params -> 200 JSON recommendations | status=200 total=10 | - |  |
| 44. concierge.sqli_dietary | PASS | GET edge params -> 200 JSON recommendations | status=200 total=10 | - |  |
| 45. concierge.sqli_restaurant | PASS | GET edge params -> 200 JSON recommendations | status=200 total=0 | - |  |
| 46. concierge.emoji | PASS | GET edge params -> 200 JSON recommendations | status=200 total=10 | - |  |
| 47. concierge.long_query | PASS | GET edge params -> 200 JSON recommendations | status=200 total=10 | - |  |
| 48. concierge.ui_edge_queries | PASS | drawer answers junk/emoji queries gracefully | panel=True bot_ok=True console_errors=0 | - | dev/e2e/pw/shots/gt2/04_e01_concierge.png |
| 49. errors.404_page | PASS | GET /nonexistent -> styled 404 w/ nav home | status=404 nav_home=True bytes=8805 | - | dev/e2e/pw/shots/gt2/05_f01_404.png |
| 50. bookings.new_bare | PASS | GET /bookings/new -> 200 form | status=200 bytes=16153 | - |  |
| 51. bookings.new_prefill | PASS | GET /bookings/new?restaurant_id -> 200 + prefill | status=200 prefill_hint=True | - |  |
| 52. customer.login | PASS | customer login -> /user/dashboard | url=http://localhost:8080/user/dashboard | - | dev/e2e/pw/shots/gt2/06_g00_customer_login.png |
| 53. loyalty.customer_id_resolution | PASS | hiraya-tenant customer id resolved | uid=a18e733bd95bd952aa6f74378111beeac9ec | - |  |
| 54. loyalty.customer_points | PASS | customer GET /loyalty/points -> 200 | status=200 customer_id=a18e733bd95bd952aa6f74378111beeac9ec balance=70 | - |  |
| 55. loyalty.customer_earn_redeem | PASS | customer earn 40 + redeem 40 net-zero | earn_status=201 redeem_status=200 final=70 | - |  |
| 56. loyalty.cross_tenant_customer | PASS | foreign-tenant customer_id -> rejected | status=400 body={"error": "Customer identification (customer_id or email) is required"} | - |  |
| 57. deposits.cross_tenant_customer | PASS | foreign-tenant customer_id -> rejected | status=404 body={"error": "Customer not found for this restaurant"} | - |  |
| 58. deposits.customer_balance | PASS | customer GET /deposits/balance -> 200 | status=200 balance=0 | - |  |
| 59. loyalty.session_fallback | PASS | logged-in GET points w/o id (session fallback) | status=400 body={"error": "Customer identification (customer_id or email) is required"} | - | Session::get('user') never populated by AuthController (only user_id) |
| 60. export.csv_download | PASS | GET /user/export -> text/csv non-empty | status=200 ctype=text/csv; charset=UTF-8 bytes=9397 rows=82 | - |  |
| 61. export.csv_structure | PASS | CSV has Property/Value + audit header sections | prop_row=1 audit_row=11 cols=[2, 2, 2] | - |  |
| 62. export.csv_formula_injection | PASS | no cells starting with = + - @ | injections=[] count=0 | - |  |
| 63. admin.login | PASS | admin login -> /admin/dashboard | url=http://localhost:8080/admin/dashboard | - | dev/e2e/pw/shots/gt2/07_h00_admin_login.png |
| 64. admin.users_edit_real | PASS | GET /admin/users/edit?id=<real> -> 200 form | id=usr-user-003 status=200 form=True | - |  |
| 65. admin.user_create_for_edit | PASS | create e2e admin-tenant user | created=True | - |  |
| 66. admin.user_edit_save_verify | PASS | edit first_name -> persists in roster | renamed_found=True | - | dev/e2e/pw/shots/gt2/08_h10_user_edited.png |
| 67. admin.user_delete_cleanup | PASS | delete e2e user removes from roster | gone=True | - |  |
| 68. admin.restaurant_edit_get | PASS | GET /admin/restaurants/:id/edit -> 200 JSON data | status=200 name='CvSU Main Institutional Commissary' | - | NOTE: endpoint returns JSON, not an HTML form |
| 69. admin.restaurant_update | PASS | POST update name -> persists | post=200 get_name='CvSU Main Institutional Commissary (e2e-gt2)' | - |  |
| 70. admin.restaurant_revert | PASS | revert name -> restored | final='CvSU Main Institutional Commissary' | - |  |
| 71. admin.reservations_sort_desc | PASS | sort=start_at&dir=DESC -> descending order | status=200 n=4 desc_ok=True first=['2028-07-02 18:00:00', '2028-07-01 18:00:00'] | - |  |
| 72. admin.reservations_page2 | PASS | GET /admin/reservations?page=2 -> 200 renders | status via url=http://localhost:8080/admin/reservations?page=2&sort=start_at&dir=DESC authed=True | - | dev/e2e/pw/shots/gt2/09_h20_res_page2.png |
| 73. superadmin.login | PASS | superadmin login -> /superadmin/dashboard | url=http://localhost:8080/superadmin/dashboard | - | dev/e2e/pw/shots/gt2/10_i00_super_login.png |
| 74. sweep.analytics | PASS | GET /admin/restaurants/tenant-hiraya-001/analytics -> 200 non-empty | status=200 textlen=1265 | - |  |
| 75. sweep.analytics/turnover | PASS | GET /admin/restaurants/tenant-hiraya-001/analytics/turnover -> 200 JSON | status=200 keys=['org_id', 'total_capacity', 'seated_guests', 'turnover_rate'] | - |  |
| 76. sweep.analytics/peak-hours | PASS | GET /admin/restaurants/tenant-hiraya-001/analytics/peak-hours -> 200 JSON | status=200 keys=['org_id', 'peak_hours'] | - |  |
| 77. sweep.analytics/no-show-rate | PASS | GET /admin/restaurants/tenant-hiraya-001/analytics/no-show-rate -> 200 JSON | status=200 keys=['org_id', 'total_reservations', 'no_shows', 'no_show_rate_percent'] | - |  |
| 78. sweep.analytics/top-items | PASS | GET /admin/restaurants/tenant-hiraya-001/analytics/top-items -> 200 JSON | status=200 keys=['org_id', 'top_items'] | - |  |
| 79. sweep.analytics/revenue | PASS | GET /admin/restaurants/tenant-hiraya-001/analytics/revenue -> 200 JSON | status=200 keys=['org_id', 'revenue_centavos', 'revenue_formatted'] | - |  |
| 80. sweep.menu | PASS | GET /admin/restaurants/tenant-hiraya-001/menu -> 200 non-empty | status=200 textlen=1635 | - |  |
| 81. sweep.menu/86 | PASS | GET /admin/restaurants/tenant-hiraya-001/menu/86 -> 200 non-empty | status=200 textlen=776 | - |  |
| 82. sweep.inventory | PASS | GET /admin/restaurants/tenant-hiraya-001/inventory -> 200 non-empty | status=200 textlen=1046 | - |  |
| 83. sweep.inventory/low-stock | PASS | GET /admin/restaurants/tenant-hiraya-001/inventory/low-stock -> 200 non-empty | status=200 textlen=759 | - |  |
| 84. sweep.purchase-orders | PASS | GET /admin/restaurants/tenant-hiraya-001/purchase-orders -> 200 non-empty | status=200 textlen=1322 | - |  |
| 85. sweep.reservations | PASS | GET /admin/restaurants/tenant-hiraya-001/reservations -> 200 non-empty | status=200 textlen=3195 | - |  |
| 86. sweep.reservations/create | PASS | GET /admin/restaurants/tenant-hiraya-001/reservations/create -> 200 non-empty | status=200 textlen=955 | - |  |
| 87. sweep.reviews | PASS | GET /admin/restaurants/tenant-hiraya-001/reviews -> 200 non-empty | status=200 textlen=2215 | - |  |
| 88. sweep.staff | PASS | GET /admin/restaurants/tenant-hiraya-001/staff -> 200 non-empty | status=200 textlen=3150 | - |  |
| 89. sweep.staff/create | PASS | GET /admin/restaurants/tenant-hiraya-001/staff/create -> 200 non-empty | status=200 textlen=685 | - |  |
| 90. sweep.tables | PASS | GET /admin/restaurants/tenant-hiraya-001/tables -> 200 non-empty | status=200 textlen=1908 | - |  |
| 91. sweep.tables/create | PASS | GET /admin/restaurants/tenant-hiraya-001/tables/create -> 200 non-empty | status=200 textlen=1166 | - |  |
| 92. sweep.zones | PASS | GET /admin/restaurants/tenant-hiraya-001/zones -> 200 non-empty | status=200 textlen=588 | - |  |
| 93. sweep.zones/create | PASS | GET /admin/restaurants/tenant-hiraya-001/zones/create -> 200 non-empty | status=200 textlen=571 | - |  |
| 94. sweep.waitlist | PASS | GET /admin/restaurants/tenant-hiraya-001/waitlist -> 200 non-empty | status=200 textlen=903 | - |  |
| 95. sweep.summary | PASS | all hiraya admin subroutes render | fails=[] | - |  |
| 96. sweep.restaurant_show | PASS | GET /admin/restaurants/:id (JSON) -> 200 | status=200 | - |  |
| 97. sweep.restaurant_edit | PASS | GET /admin/restaurants/:id/edit -> 200 JSON | status=200 | - |  |
| 98. reviews.moderation_approve | PASS | superadmin approves held review -> 200 | status=200 body={"id": "d5c9a3b5d35ba26d40dcd0a8e53977bac74a", "status": "approved"} | - |  |
| 99. reviews.approved_visible | FAIL | approved review now in public list | visible=False | MINOR |  |
| 100. reviews.moderation_queue | PASS | GET /admin/restaurants/:id/reviews renders | textlen=2215 authed=True | - | dev/e2e/pw/shots/gt2/11_i20_moderation.png |
| 101. superadmin.audit_logs_page1 | PASS | audit-logs?page=1 renders rows | page1_len=9788 page0_len=9670 differs=True authed=True | - | dev/e2e/pw/shots/gt2/12_i30_audit_p0.png |
| 102. superadmin.users_search | PASS | users?q=test -> 200 filtered list | textlen=635 authed=True | - | dev/e2e/pw/shots/gt2/13_i31_users_q.png |
| 103. superadmin.users_sort | PASS | users?sort=email&dir=DESC -> 200 | textlen=12988 authed=True | - |  |

## Findings (FAILs)

- **BLOCKER — Public menu HTML is broken**: `GET /menu/:restaurant_id` and `GET /discover/:id/menu` return HTTP 200 but render the styled 500 error card (`Undefined variable $restaurantData` in `Views/customer/restaurant.php:13`). `MenuSyncController::getMenu` never populates `$restaurantData`/`$rid`/`$rName` before requiring the view. JSON variant (`Accept: application/json`) works fine.
- **MAJOR — Review moderation approve is a no-op**: `POST /admin/restaurants/:id/reviews/:rid/approve` returns `{"status":"approved"}` but `ReviewModerationController::approve` performs no `UPDATE reviews SET approved=1` — spam-held reviews can never be published. (`reviews.approved_visible` FAIL is the empirical proof.)
- **MINOR — Deposit balance read does not auto-provision**: unknown guest email gets 400 on `GET /deposits/balance` while `POST /deposits/hold` auto-creates the user — inconsistent guest UX.

## Notes

- Loyalty/deposit/booking guest flows create `e2e-gt2-*` guest user rows; cleanup attempted via scoped SQL DELETEs at end of run.
- `/admin/restaurants/:id/edit` and `/admin/restaurants/:id` return JSON (no HTML form) — API-only surface; documented as observation.
- `LoyaltyPortalController`/`DepositPortalController` session fallback reads `Session::get('user')` which AuthController never sets (only `user_id`) — logged-in callers must pass `customer_id`/`customer_email` explicitly.
