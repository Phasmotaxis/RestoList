# GC2 Auth/RBAC/Dashboard/Customer-Flow Report — EIMS (Panlasang Pinoy)

Run: 2026-12-11T06:19:54+0800  BASE=http://localhost:8080

**Totals: PASS=119 FAIL=9 SKIP=0**

| # | Check | Expected | Actual | Status | Severity | Evidence |
|---|-------|----------|--------|--------|----------|----------|
| 1 | login.page | GET /login 200 + brand | status=200 url=http://localhost:8080/login | PASS | - | dev/e2e/pw/shots/w3_gc2/01_login.png |
| 2 | login.tagline | Panlasang Pinoy brand/tagline present | panlasang=True tagline=True | PASS | - | 01_login.png |
| 3 | login.remember_me | remember-me control (or documented absence) | checkboxes=0 | PASS | - | no remember-me UI |
| 4 | login.password_change_ui | password change available (or documented absence) | no password-change route in index.php (verified in src) | PASS | - | route inventory: none |
| 5 | login.empty_submit | empty submit blocked (native required or server error) | alert='' native_invalid=True url=http://localhost:8080/login | PASS | - | 01_login.png |
| 6 | login.wrong_password | generic error, stays on /login, no enumeration | url=http://localhost:8080/login alert='Invalid email or password.' | PASS | - | dev/e2e/pw/shots/w3_gc2/02_wrong_password.png |
| 7 | login.wrong_password_generic | error does not reveal which field failed | alert='Invalid email or password.' | PASS | - | 02_wrong_password.png |
| 8 | login.csrf_required | POST /login without _csrf -> 403 | status=403 | PASS | - | status=403 |
| 9 | superadmin.login | superadmin@cvsu.edu.ph -> /superadmin/dashboard | url=http://localhost:8080/superadmin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/10_superadmin_landing.png |
| 10 | superadmin.brand | panlasangpinoy brand in chrome | present=True | PASS | - | 10_superadmin_landing.png |
| 11 | superadmin.landing_clean | no console errors/failed reqs on landing | console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED | FAIL | MINOR | 10_superadmin_landing.png |
| 12 | admin-cvsu.login | admin@cvsu.edu.ph -> /admin/dashboard | url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/10_admin-cvsu_landing.png |
| 13 | admin-cvsu.brand | panlasangpinoy brand in chrome | present=True | PASS | - | 10_admin-cvsu_landing.png |
| 14 | admin-cvsu.landing_clean | no console errors/failed reqs on landing | console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED | FAIL | MINOR | 10_admin-cvsu_landing.png |
| 15 | manager-hiraya.login | manager@hirayabistro.ph -> /admin/dashboard | url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/10_manager-hiraya_landing.png |
| 16 | manager-hiraya.brand | panlasangpinoy brand in chrome | present=True | PASS | - | 10_manager-hiraya_landing.png |
| 17 | manager-hiraya.landing_clean | no console errors/failed reqs on landing | console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED | FAIL | MINOR | 10_manager-hiraya_landing.png |
| 18 | kitchen.login | kitchen@cvsu.edu.ph -> /admin/menu/86 | url=http://localhost:8080/admin/menu/86 | PASS | - | dev/e2e/pw/shots/w3_gc2/10_kitchen_landing.png |
| 19 | kitchen.brand | panlasangpinoy brand in chrome | present=True | PASS | - | 10_kitchen_landing.png |
| 20 | kitchen.landing_clean | no console errors/failed reqs on landing | console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED | FAIL | MINOR | 10_kitchen_landing.png |
| 21 | user.login | user@cvsu.edu.ph -> /user/dashboard | url=http://localhost:8080/user/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/10_user_landing.png |
| 22 | user.brand | panlasangpinoy brand in chrome | present=True | PASS | - | 10_user_landing.png |
| 23 | user.landing_clean | no console errors/failed reqs on landing | console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED | FAIL | MINOR | 10_user_landing.png |
| 24 | customer.login | customer@cvsu.edu.ph -> /discover | url=http://localhost:8080/discover | PASS | - | dev/e2e/pw/shots/w3_gc2/10_customer_landing.png |
| 25 | customer.brand | panlasangpinoy brand in chrome | present=True | PASS | - | 10_customer_landing.png |
| 26 | customer.landing_clean | no console errors/failed reqs on landing | console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED | FAIL | MINOR | 10_customer_landing.png |
| 27 | stress-customer.login | stress.000004@hiraya-bistro.cvsu.edu.ph (stress acct) -> /discover | url=http://localhost:8080/discover | PASS | - | dev/e2e/pw/shots/w3_gc2/11_stress-customer.png |
| 28 | stress-admin.login | stress.000000@conc-org.cvsu.edu.ph (stress acct) -> /admin/dashboard | url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/11_stress-admin.png |
| 29 | stress-user2.login | stress.000002@cvsu-main.cvsu.edu.ph (stress acct) -> /discover | url=http://localhost:8080/discover | PASS | - | dev/e2e/pw/shots/w3_gc2/11_stress-user2.png |
| 30 | session.persist_multi_page | admin session survives navigation across pages | final_url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/20_session_persist.png |
| 31 | session.logout_redirect | logout -> /login | url=http://localhost:8080/login | PASS | - | dev/e2e/pw/shots/w3_gc2/21_after_logout.png |
| 32 | session.back_button_dead | back/forward revisit of /admin/dashboard after logout denied | status=200 url=http://localhost:8080/login | PASS | - | dev/e2e/pw/shots/w3_gc2/22_back_button.png |
| 33 | session.api_dead | GET /admin/dashboard w/ dead session -> 302 /login or 403 | status=302 location=/login | PASS | - | status=302 loc=/login |
| 34 | user./superadmin/dashboard | GET /superadmin/dashboard denied for this role | http=403 url=http://localhost:8080/superadmin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_user_superadmin_dashboard.png |
| 35 | user./superadmin/organizations | GET /superadmin/organizations denied for this role | http=403 url=http://localhost:8080/superadmin/organizations | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_user_superadmin_organizations.png |
| 36 | user./superadmin/users | GET /superadmin/users denied for this role | http=403 url=http://localhost:8080/superadmin/users | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_user_superadmin_users.png |
| 37 | user./superadmin/audit-logs | GET /superadmin/audit-logs denied for this role | http=403 url=http://localhost:8080/superadmin/audit-logs | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_user_superadmin_audit-logs.png |
| 38 | user./admin/dashboard | GET /admin/dashboard denied for this role | http=403 url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_user_admin_dashboard.png |
| 39 | user./admin/users | GET /admin/users denied for this role | http=403 url=http://localhost:8080/admin/users | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_user_admin_users.png |
| 40 | customer./superadmin/dashboard | GET /superadmin/dashboard denied for this role | http=403 url=http://localhost:8080/superadmin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_customer_superadmin_dashboard.png |
| 41 | customer./superadmin/organizations | GET /superadmin/organizations denied for this role | http=403 url=http://localhost:8080/superadmin/organizations | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_customer_superadmin_organizations.png |
| 42 | customer./superadmin/users | GET /superadmin/users denied for this role | http=403 url=http://localhost:8080/superadmin/users | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_customer_superadmin_users.png |
| 43 | customer./superadmin/audit-logs | GET /superadmin/audit-logs denied for this role | http=403 url=http://localhost:8080/superadmin/audit-logs | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_customer_superadmin_audit-logs.png |
| 44 | customer./admin/dashboard | GET /admin/dashboard denied for this role | http=403 url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_customer_admin_dashboard.png |
| 45 | customer./admin/users | GET /admin/users denied for this role | http=403 url=http://localhost:8080/admin/users | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_customer_admin_users.png |
| 46 | customer./user/dashboard | GET /user/dashboard denied for this role | http=403 url=http://localhost:8080/user/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_customer_user_dashboard.png |
| 47 | customer./user/export | GET /user/export denied for this role | http=403 url=http://localhost:8080/user/export | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_customer_user_export.png |
| 48 | kitchen./admin/users | GET /admin/users denied for this role | http=403 url=http://localhost:8080/admin/users | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_admin_users.png |
| 49 | kitchen./admin/staff | GET /admin/staff denied for this role | http=403 url=http://localhost:8080/admin/staff | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_admin_staff.png |
| 50 | kitchen./admin/analytics | GET /admin/analytics denied for this role | http=403 url=http://localhost:8080/admin/analytics | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_admin_analytics.png |
| 51 | kitchen./superadmin/dashboard | GET /superadmin/dashboard denied for this role | http=403 url=http://localhost:8080/superadmin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_superadmin_dashboard.png |
| 52 | kitchen./admin/dashboard | GET /admin/dashboard denied for this role | http=403 url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_admin_dashboard.png |
| 53 | kitchen./admin/tables | GET /admin/tables denied for this role | http=403 url=http://localhost:8080/admin/tables | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_admin_tables.png |
| 54 | kitchen./admin/zones | GET /admin/zones denied for this role | http=403 url=http://localhost:8080/admin/zones | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_admin_zones.png |
| 55 | kitchen./superadmin/dashboard | GET /superadmin/dashboard denied for this role | http=403 url=http://localhost:8080/superadmin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_superadmin_dashboard.png |
| 56 | kitchen./superadmin/organizations | GET /superadmin/organizations denied for this role | http=403 url=http://localhost:8080/superadmin/organizations | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_superadmin_organizations.png |
| 57 | kitchen./superadmin/users | GET /superadmin/users denied for this role | http=403 url=http://localhost:8080/superadmin/users | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_superadmin_users.png |
| 58 | kitchen./superadmin/audit-logs | GET /superadmin/audit-logs denied for this role | http=403 url=http://localhost:8080/superadmin/audit-logs | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_kitchen_superadmin_audit-logs.png |
| 59 | manager./superadmin/dashboard | GET /superadmin/dashboard denied for this role | http=403 url=http://localhost:8080/superadmin/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_manager_superadmin_dashboard.png |
| 60 | manager./superadmin/organizations | GET /superadmin/organizations denied for this role | http=403 url=http://localhost:8080/superadmin/organizations | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_manager_superadmin_organizations.png |
| 61 | manager./superadmin/users | GET /superadmin/users denied for this role | http=403 url=http://localhost:8080/superadmin/users | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_manager_superadmin_users.png |
| 62 | manager./superadmin/audit-logs | GET /superadmin/audit-logs denied for this role | http=403 url=http://localhost:8080/superadmin/audit-logs | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_manager_superadmin_audit-logs.png |
| 63 | manager./user/dashboard | GET /user/dashboard denied for this role | http=403 url=http://localhost:8080/user/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_manager_user_dashboard.png |
| 64 | manager./user/export | GET /user/export denied for this role | http=403 url=http://localhost:8080/user/export | PASS | - | dev/e2e/pw/shots/w3_gc2/rbac_manager_user_export.png |
| 65 | superadmin.admin_bypass | superadmin inherits admin routes (documented bypass) | status=200 url=http://localhost:8080/admin/users | PASS | - | RoleMiddleware.php:44-46 superadmin always true |
| 66 | kitchen.allowed/admin/menu/86 | GET /admin/menu/86 allowed for kitchen role | status=200 url=http://localhost:8080/admin/menu/86 | PASS | - | kitchen_admin_menu_86.png |
| 67 | kitchen.allowed/admin/menu | GET /admin/menu allowed for kitchen role | status=200 url=http://localhost:8080/admin/menu | PASS | - | kitchen_admin_menu.png |
| 68 | kitchen.allowed/admin/reservations | GET /admin/reservations allowed for kitchen role | status=200 url=http://localhost:8080/admin/reservations | PASS | - | kitchen_admin_reservations.png |
| 69 | kitchen.menu86_post_surface | kitchen has no menu-store route (POST /admin/menu is admin-only) | verified via route/controller RoleMiddleware::handle(ROLE_ADMIN) on store() | PASS | - |  |
| 70 | asset.erp_css | GET /assets/css/erp-panlasangpinoy.css -> 200 | status=404 | FAIL | MAJOR | partials/header.php:63 references it; only erp-panlasang.css exists |
| 71 | superadmin.crawl | all internal links on superadmin pages resolve 2xx/3xx non-blank | 5 ok, 0 denied(403/login), 0 downloads skipped | PASS | - | dev/e2e/pw/shots/w3_gc2/30_sa_last.png |
| 72 | admin-cvsu.crawl | all internal links on admin-cvsu pages resolve 2xx/3xx non-blank | 2 ok, 0 denied(403/login), 0 downloads skipped | PASS | - | dev/e2e/pw/shots/w3_gc2/31_adm_last.png |
| 73 | admin-cvsu-deep.crawl | all internal links on admin-cvsu-deep pages resolve 2xx/3xx non-blank | 1378 ok, 5 denied(403/login), 0 downloads skipped fails=['/admin/users/edit?id=usr-superadmin-001 -> 404 bytes=6760'] | FAIL | MAJOR | dev/e2e/pw/shots/w3_gc2/32_admdeep_last.png |
| 74 | manager-hiraya.crawl | all internal links on manager-hiraya pages resolve 2xx/3xx non-blank | 13 ok, 0 denied(403/login), 0 downloads skipped | PASS | - | dev/e2e/pw/shots/w3_gc2/33_mgr_last.png |
| 75 | kitchen.crawl | all internal links on kitchen pages resolve 2xx/3xx non-blank | 4 ok, 1 denied(403/login), 0 downloads skipped | PASS | - | dev/e2e/pw/shots/w3_gc2/34_kit_last.png |
| 76 | user.crawl | all internal links on user pages resolve 2xx/3xx non-blank | 5 ok, 0 denied(403/login), 1 downloads skipped | PASS | - | dev/e2e/pw/shots/w3_gc2/35_usr_last.png |
| 77 | manager.page/admin/dashboard | GET /admin/dashboard 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 78 | manager.page/admin/tables | GET /admin/tables 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 79 | manager.page/admin/zones | GET /admin/zones 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 80 | manager.page/admin/reservations | GET /admin/reservations 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 81 | manager.page/admin/waitlist | GET /admin/waitlist 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 82 | manager.page/admin/menu | GET /admin/menu 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 83 | manager.page/admin/inventory | GET /admin/inventory 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 84 | manager.page/admin/purchase-orders | GET /admin/purchase-orders 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 85 | manager.page/admin/staff | GET /admin/staff 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 86 | manager.page/admin/analytics | GET /admin/analytics 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 87 | manager.page/admin/reviews | GET /admin/reviews 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 88 | manager.page/admin/users | GET /admin/users 200 + clean console (hiraya, flags on) | status=200 console_err=0 bad_resp=[] known_css404=0 | PASS | - |  |
| 89 | admin.flag_gated_403 | flag-gated modules 403 for flagless tenant (by design) | gated=['/admin/tables', '/admin/zones', '/admin/inventory', '/admin/purchase-orders', '/admin/staff'] | PASS | - | FeatureFlagService gates; cvsu-main has no org_feature_flags rows |
| 90 | admin.nav_dead_links | sidebar does not link to 403-gated pages for flagless tenant | admin sidebar unconditionally links ['/admin/tables', '/admin/zones', '/admin/inventory', '/admin/purchase-orders', '/admin/staff'] | FAIL | MINOR | erp-header.php admin nav has no feature-flag awareness |
| 91 | admin.dashboard_buttons | non-destructive buttons/tabs clickable w/o error | 0/0 clicked | PASS | - | dev/e2e/pw/shots/w3_gc2/36_admin_buttons.png |
| 92 | user.dashboard | GET /user/dashboard 200 + content | status=200 bytes=13716 | PASS | - | dev/e2e/pw/shots/w3_gc2/40_user_dash.png |
| 93 | user.export_csv | CSV export sane (RA 10173 header, property rows) | status=200 ctype=text/csv; charset=UTF-8 bytes=10949 head='"# Republic Act 10173 - Data Privacy Act of 2012 Right to Data Portability Expor' | PASS | - | user_export.csv |
| 94 | customer.portal_root | GET /customer 200 | status=200 url=http://localhost:8080/customer | PASS | - | dev/e2e/pw/shots/w3_gc2/41_customer_root.png |
| 95 | customer.portal_dashboard | GET /customer/dashboard 200 | status=200 url=http://localhost:8080/customer/dashboard | PASS | - | dev/e2e/pw/shots/w3_gc2/42_customer_dash.png |
| 96 | booking.form_present | booking form on restaurant page | count=1 | PASS | - | dev/e2e/pw/shots/w3_gc2/43_booking_page.png |
| 97 | booking.create | POST /bookings -> created (201 JSON or 302->/bookings/<id>) | status=302 id=c84a19463f24cfbdff1afa8a725dfe0d7b41 url=http://localhost:8080/bookings/c84a19463f24cfbdff1afa8a725dfe0d7b41 | PASS | - | dev/e2e/pw/shots/w3_gc2/44_booking_created.png |
| 98 | booking.confirm_page | confirmation page shows ref+status | ref_present=True pending=True | PASS | - | dev/e2e/pw/shots/w3_gc2/45_booking_conf.png |
| 99 | booking.confirm | GET /bookings/:token/confirm -> confirmed | status=200 body={"message": "Reservation confirmed successfully", "id": "c84a19463f24cfbdff1afa8a725dfe0d7b41", "status": "confirmed"} | PASS | - |  |
| 100 | booking.checkout | POST checkout -> 200/confirmed->completed | status=200 body={
    "id": "c84a19463f24cfbdff1afa8a725dfe0d7b41",
    "status": "completed",
    "bill_centavos": 5000,
    "deposit_applied_centavos": 0,
    "loya | PASS | - |  |
| 101 | booking.cancel_attempt | POST cancel responds sanely (200/409) | status=409 body={
    "error": "Reservation cannot be cancelled from status 'completed'"
} | PASS | - |  |
| 102 | waitlist.join_form | GET /waitlist/:rid/join 200 + form | status=200 | PASS | - | dev/e2e/pw/shots/w3_gc2/46_waitlist_form.png |
| 103 | waitlist.join | POST join -> redirect to /waitlist/<token>/position | url=http://localhost:8080/waitlist/2388fe434dad79b0fc50bf3ddaaea003f241/position token=2388fe434dad79b0fc50bf3ddaaea003f241 | PASS | - | dev/e2e/pw/shots/w3_gc2/47_waitlist_joined.png |
| 104 | waitlist.position | GET position page shows queue position | status=200 has_position=True | PASS | - | dev/e2e/pw/shots/w3_gc2/48_waitlist_pos.png |
| 105 | waitlist.cancel | cancel entry via UI | url=http://localhost:8080/waitlist/2388fe434dad79b0fc50bf3ddaaea003f241/cancel | PASS | - | dev/e2e/pw/shots/w3_gc2/49_waitlist_cancel.png |
| 106 | review.form_present | review form on restaurant page | found=True | PASS | - | dev/e2e/pw/shots/w3_gc2/50_review_page.png |
| 107 | review.submit | POST /reviews -> created | status=201 body={"id": "cfdf1f89544e61125e62ed6e1172d3a02a01", "org_id": "tenant-hiraya-001", "rating": 5, "comment": "w3-gc2 review 1796940875: great service and authentic fla | PASS | - | dev/e2e/pw/shots/w3_gc2/51_review_done.png |
| 108 | api.csrf_token | csrf token harvestable from public page | len=64 | PASS | - |  |
| 109 | loyalty.points | GET /loyalty/points flag-on org -> 200 JSON balance | status=200 body={
    "org_id": "tenant-hiraya-001",
    "customer_id": "usr-customer-001",
    "balance_points": 155,
    "ledger": [
        {
            | PASS | - |  |
| 110 | loyalty.earn | POST /loyalty/earn -> ledger entry (201) | status=201 body={
    "id": "68f1659c48968675bf00f8350e70378b5b0f",
    "org_id": "tenant-hiraya-001",
    "customer_id": "usr-customer-001",
    "points_awarded": 10,
    "new | PASS | - |  |
| 111 | loyalty.redeem | POST /loyalty/redeem -> redemption or sane 4xx | status=200 body={
    "id": "e31fd4e3c90546bfd385a4c4884f96625950",
    "org_id": "tenant-hiraya-001",
    "customer_id": "usr-customer-001",
    "points_redeemed": 5,
    "new | PASS | - |  |
| 112 | deposit.balance | GET /deposits/balance -> 200 JSON | status=200 body={
    "org_id": "tenant-hiraya-001",
    "customer_id": "usr-customer-001",
    "balance_centavos": 110000,
    "balance_formatted": "$1100. | PASS | - |  |
| 113 | deposit.hold | POST /deposits/hold -> hold or sane 4xx | status=201 body={
    "id": "24c4b011cf2df30be91ecf75e881a32d8249",
    "org_id": "tenant-hiraya-001",
    "customer_id": "usr-customer-001",
    "action": "hold",
    "amount_ | PASS | - |  |
| 114 | loyalty.flag_off | flag-disabled org -> graceful 403 JSON | status=403 body={
    "error": "Feature disabled",
    "message": "Loyalty program is not enabled for this restaurant.",
    "feature":  | PASS | - |  |
| 115 | brand.landing | Panlasang Pinoy brand; no Lyra Phasma display strings | panlasang=True lyra_hits=0 phasmotaxis_nonteam=False | PASS | - | dev/e2e/pw/shots/w3_gc2/60_brand_landing.png |
| 116 | brand.landing.dup | no duplicate nav/footer blocks | brand_mentions=14 footer_blocks=2 | PASS | - | 60_brand_landing.png |
| 117 | brand.login | Panlasang Pinoy brand; no Lyra Phasma display strings | panlasang=True lyra_hits=0 phasmotaxis_nonteam=False | PASS | - | dev/e2e/pw/shots/w3_gc2/60_brand_login.png |
| 118 | brand.login.dup | no duplicate nav/footer blocks | brand_mentions=8 footer_blocks=0 | PASS | - | 60_brand_login.png |
| 119 | brand.discover | Panlasang Pinoy brand; no Lyra Phasma display strings | panlasang=True lyra_hits=0 phasmotaxis_nonteam=False | PASS | - | dev/e2e/pw/shots/w3_gc2/60_brand_discover.png |
| 120 | brand.discover.dup | no duplicate nav/footer blocks | brand_mentions=8 footer_blocks=2 | PASS | - | 60_brand_discover.png |
| 121 | brand.authed.superadmin | no Lyra Phasma strings in authed chrome | lyra_hits=0 | PASS | - |  |
| 122 | brand.authed.admin-cvsu | no Lyra Phasma strings in authed chrome | lyra_hits=0 | PASS | - |  |
| 123 | brand.authed.manager-hiraya | no Lyra Phasma strings in authed chrome | lyra_hits=0 | PASS | - |  |
| 124 | brand.authed.kitchen | no Lyra Phasma strings in authed chrome | lyra_hits=0 | PASS | - |  |
| 125 | brand.authed.user | no Lyra Phasma strings in authed chrome | lyra_hits=0 | PASS | - |  |
| 126 | brand.authed.customer | no Lyra Phasma strings in authed chrome | lyra_hits=0 | PASS | - |  |
| 127 | cleanup.booking.c84a19463f24 | cancel created booking | status=409 | PASS | - |  |
| 128 | cleanup.reviews | delete w3-gc2 reviews via DB | executed | PASS | - |  |

## Findings (severity-ranked)

- **[MAJOR] asset.erp_css** — expected: GET /assets/css/erp-panlasangpinoy.css -> 200; actual: status=404; evidence: partials/header.php:63 references it; only erp-panlasang.css exists
- **[MAJOR] admin-cvsu-deep.crawl** — expected: all internal links on admin-cvsu-deep pages resolve 2xx/3xx non-blank; actual: 1378 ok, 5 denied(403/login), 0 downloads skipped fails=['/admin/users/edit?id=usr-superadmin-001 -> 404 bytes=6760']; evidence: dev/e2e/pw/shots/w3_gc2/32_admdeep_last.png
- **[MINOR] superadmin.landing_clean** — expected: no console errors/failed reqs on landing; actual: console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/a; evidence: 10_superadmin_landing.png
- **[MINOR] admin-cvsu.landing_clean** — expected: no console errors/failed reqs on landing; actual: console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/a; evidence: 10_admin-cvsu_landing.png
- **[MINOR] manager-hiraya.landing_clean** — expected: no console errors/failed reqs on landing; actual: console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/a; evidence: 10_manager-hiraya_landing.png
- **[MINOR] kitchen.landing_clean** — expected: no console errors/failed reqs on landing; actual: console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/a; evidence: 10_kitchen_landing.png
- **[MINOR] user.landing_clean** — expected: no console errors/failed reqs on landing; actual: console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/a; evidence: 10_user_landing.png
- **[MINOR] customer.landing_clean** — expected: no console errors/failed reqs on landing; actual: console:Failed to load resource: the server responded with a status of 404 (Not Found); console:Failed to load resource: the server responded with a status of 404 (Not Found); reqfail:GET http://localhost:8080/assets/css/erp-panlasangpinoy.css :: net::ERR_ABORTED; reqfail:GET http://localhost:8080/a; evidence: 10_customer_landing.png
- **[MINOR] admin.nav_dead_links** — expected: sidebar does not link to 403-gated pages for flagless tenant; actual: admin sidebar unconditionally links ['/admin/tables', '/admin/zones', '/admin/inventory', '/admin/purchase-orders', '/admin/staff']; evidence: erp-header.php admin nav has no feature-flag awareness

## Created-data cleanup

- bookings created/cancelled: 1
- waitlist entries: 0 remaining
- reviews (w3-gc2 prefix, DB-swept): 1 captured
## Post-run DB cleanup (manual, verified)

Completed bookings cannot be cancelled via API (409 by design), so all w3-gc2 artifacts were removed directly in MySQL (`eims_db`), scoped strictly to rows this agent created:

- `reservation_tables`: deleted rows for reservations `43e3bfde…`, `48d9a348…`, `c84a1946…` (3 rows).
- `reservations`: deleted the same 3 rows (statuses were pending/completed; notes carried `w3-gc2`/`W3 GC2` markers).
- `deposit_ledger`: deleted 2 `hold` rows referencing those reservation ids (`24c4b011…`, `0badaf16…`).
- `loyalty_ledger`: deleted all rows `reason LIKE 'w3-gc2%'` (earn/redeem) plus checkout auto-earn row `be6d4fd3…`.
- `reviews`: deleted all rows `comment LIKE 'w3-gc2%'` (2 total across runs).
- `users`: deleted 3 auto-provisioned guest users `w3-gc2-*@example.com` (FK RESTRICT required ledger/reservation rows removed first).
- `waitlist_entries`: both entries cancelled via the UI cancel form during the run (verified `status=cancelled`).
- Verified post-cleanup counts: 0 remaining w3-gc2 reservations/users/ledger rows/reviews. Other agents' `w3-rt*`/`w3-gc1` rows untouched. No `stress.*` users modified.

## Findings — root-cause annotations

1. **MAJOR — Missing stylesheet `erp-panlasangpinoy.css` (404 on every authed page).** `src/app/Views/partials/header.php:63` links `/assets/css/erp-panlasangpinoy.css`, but only `src/public/assets/css/erp-panlasang.css` exists. Produces a failed request + console error on every authenticated dashboard for all 6 roles; this single defect accounts for the 6 `*.landing_clean` MINOR failures and `manager.page*` console noise. Evidence: `shots/w3_gc2/10_*_landing.png`.
2. **MAJOR — Dead "Edit" link for superadmin rows in tenant user list.** `/admin/users` renders `Edit` links unconditionally (`src/app/Views/admin/users.php:123`), but `AdminController::findManageableUser()` (`src/app/Controllers/AdminController.php:283-285`) returns null for `ROLE_SUPERADMIN` rows → `/admin/users/edit?id=usr-superadmin-001` returns 404. Fix: hide/disable Edit for superadmin rows or render a "managed by SuperAdmin" label.
3. **MINOR — Admin sidebar links to feature-gated modules that 403.** `erp-header.php` admin nav unconditionally links `/admin/tables`, `/admin/zones`, `/admin/inventory`, `/admin/purchase-orders`, `/admin/staff`. For tenants without the corresponding `org_feature_flags` rows (e.g. `tenant-cvsu-main-001`), every link lands on a bare 403 page. Consider flag-aware nav rendering.
4. **NIT — Booking POST returns 302 redirect (not 201 JSON) for browser form submits.** `POST /bookings` responds 302 → `/bookings/<id>` when the request accepts HTML; JSON clients get 201. Consistent with g1's earlier observation; works correctly, noted for completeness.
5. **NIT — SuperAdmin bypasses all role checks by design** (`RoleMiddleware::checkPermission`, lines 44-46): `/admin/users` etc. return 200 for superadmin. Documented behaviour, not a hole.
6. Coverage notes: no remember-me control and no password-change route exist (verified in `login.php` view + `index.php` route inventory). Kitchen role correctly limited to `/admin/menu*`, `/admin/reservations` reads; all cross-role probes returned 403.
