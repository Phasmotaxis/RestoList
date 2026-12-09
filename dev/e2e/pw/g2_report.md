# G2 Auth & Session Flows — Report

Run: 2026-12-09T06:53:37.138250+00:00  BASE=http://localhost:8080

| # | Check | Expected | Actual | Status | Severity | Evidence |
|---|-------|----------|--------|--------|----------|----------|
| 1 | login.page_200 | GET /login -> 200 | status via title/url: http://localhost:8080/login | PASS | - | dev/e2e/pw/shots/g2/01_login_page.png |
| 2 | login.screen_split | .login-screen with .login-left + .login-right | login-screen=1 left=1 right=1 | PASS | - | 01_login_page.png |
| 3 | login.portal_tabs | 3 portal tabs (Admin/Super Admin/Customer) | count=3 texts=['Admin', 'Super Admin', 'Customer'] | PASS | - | 01_login_page.png |
| 4 | login.demo_creds | .demo-creds card present | count=1 | PASS | - | 01_login_page.png |
| 5 | login.csrf_meta | meta[name=csrf-token] on login page | content_len=64 | PASS | - | 01_login_page.png |
| 6 | admin.login_redirect | login -> /admin/dashboard | url=http://localhost:8080/admin/dashboard | PASS | - | dev/e2e/pw/shots/g2/02_admin_dashboard.png |
| 7 | admin.app_shell | .app-shell + .sidebar render | app-shell=1 sidebar=1 | PASS | - | 02_admin_dashboard.png |
| 8 | admin.brand | phasmotaxisflow. brand in sidebar/topbar | present=True | PASS | - | 02_admin_dashboard.png |
| 9 | admin.stats_strip | .stats KPI strip renders | count=1 | PASS | - | 02_admin_dashboard.png |
| 10 | admin.csrf_meta | meta csrf-token on authed page | len=64 | PASS | - | 02_admin_dashboard.png |
| 11 | admin.logout | logout -> back on /login | url=http://localhost:8080/login | PASS | - | dev/e2e/pw/shots/g2/03_after_logout.png |
| 12 | admin.session_dead | GET /admin/dashboard after logout redirects to /login | final_url=http://localhost:8080/login | PASS | - | dev/e2e/pw/shots/g2/04_admin_dead_session.png |
| 13 | superadmin.login_redirect | login -> /superadmin/dashboard | url=http://localhost:8080/superadmin/dashboard | PASS | - | dev/e2e/pw/shots/g2/05_superadmin_dashboard.png |
| 14 | superadmin.sidebar_nav | sidebar nav items render (orgs/users/audit) | items=7 sample=['phasmotaxisflow.', '◈\nControl Plane', '▦\nOrganizations', '☰\nUser Directory', '≣\nAudit Logs', '⌂\nMarketplace'] | PASS | - | 05_superadmin_dashboard.png |
| 15 | superadmin.stats | .stats strip renders | count=1 | PASS | - | 05_superadmin_dashboard.png |
| 16 | user.login_redirect | login -> /user/dashboard | url=http://localhost:8080/user/dashboard | PASS | - | dev/e2e/pw/shots/g2/06_user_dashboard.png |
| 17 | rbac.user->admin | GET /admin/dashboard denied (403/redirect) | http=403 url=http://localhost:8080/admin/dashboard forbidden_marker=True | PASS | - | dev/e2e/pw/shots/g2/07_rbac_user_admin.png |
| 18 | rbac.user->superadmin | GET /superadmin/dashboard denied (403/redirect) | http=403 url=http://localhost:8080/superadmin/dashboard forbidden_marker=True | PASS | - | dev/e2e/pw/shots/g2/07_rbac_user_superadmin.png |
| 19 | rbac.user->admin-restaurants | GET /admin/restaurants denied (403/redirect) | http=403 url=http://localhost:8080/admin/restaurants forbidden_marker=True | PASS | - | dev/e2e/pw/shots/g2/07_rbac_user_admin-restaurants.png |
| 20 | customer./customer | GET /customer renders (200, not login) | http=200 url=http://localhost:8080/customer | PASS | - | dev/e2e/pw/shots/g2/08_customer_customer.png |
| 21 | customer./customer/dashboard | GET /customer/dashboard renders (200, not login) | http=200 url=http://localhost:8080/customer/dashboard | PASS | - | dev/e2e/pw/shots/g2/08_customer_customer_dashboard.png |
| 22 | user.export_csv | GET /user/export -> text/csv non-empty | status=200 ctype=text/csv; charset=UTF-8 bytes=2752 | PASS | - | first100=b'"# Republic Act 10173 - Data Privacy Act of 2012 Right to Data Portability Export"\nProperty,Value\n"U' |
| 23 | customer./loyalty/points.flag_off | GET /loyalty/points flag-disabled org -> graceful 403 JSON | status=403 body='{\n    "error": "Feature disabled",\n    "message": "Loyalty program is not enabled for this restaurant.",\n    "feature": "loyalty"\n}' | PASS | - |  |
| 24 | customer./loyalty/points.flag_on | GET /loyalty/points flag-enabled org -> 200 JSON balance | status=200 body='{\n    "org_id": "tenant-hiraya-001",\n    "customer_id": "usr-customer-001",\n    "balance_points": 150,\n    "ledger": [\n        {\n            "id": "loy-001",\n            "org_id": "tenant-hiraya-001",' | PASS | - |  |
| 25 | customer./deposits/balance.flag_off | GET /deposits/balance flag-disabled org -> graceful 403 JSON | status=403 body='{\n    "error": "Feature disabled",\n    "message": "Deposits are not enabled for this restaurant.",\n    "feature": "deposits"\n}' | PASS | - |  |
| 26 | customer./deposits/balance.flag_on | GET /deposits/balance flag-enabled org -> 200 JSON balance | status=200 body='{\n    "org_id": "tenant-hiraya-001",\n    "customer_id": "usr-customer-001",\n    "balance_centavos": 100000,\n    "balance_formatted": "$1000.00",\n    "ledger": [\n        {\n            "id": "dep-001",\n' | PASS | - |  |
| 27 | session.persistence | session survives reload + 4 navigations | final_url=http://localhost:8080/user/dashboard persisted=True | PASS | - | dev/e2e/pw/shots/g2/09_session_persist.png |
| 28 | session.csrf_token | csrf meta/_csrf present across authed pages | meta_len=64 | PASS | - | 09_session_persist.png |
| 29 | booking.form_renders | GET /bookings/new?restaurant_id=... renders booking form | forms=4 url=http://localhost:8080/bookings/new?restaurant_id=tenant-hiraya-001 | PASS | - | dev/e2e/pw/shots/g2/10_booking_form.png |
| 30 | booking.create | POST /bookings -> 201 with token | status=201 id=d7adbc39338157d28150c2fdad021db0ae51 body={"id": "d7adbc39338157d28150c2fdad021db0ae51", "token": "d7adbc39338157d28150c2fdad021db0ae51", "org_id": "tenant-hiraya-001", "table_ids": ["tbl-h-04"], "party | PASS | - | booking_id=d7adbc39338157d28150c2fdad021db0ae51 |
| 31 | booking.create_second | second POST /bookings for cancel path | status=201 id=8f381e5188c390bf6a687facbd9c92508d55 | PASS | - |  |
| 32 | booking.view_token | GET /bookings/d7adbc39338157d28150c2fdad021db0ae51 renders confirmation | url=http://localhost:8080/bookings/d7adbc39338157d28150c2fdad021db0ae51 has_restaurant=True status_text=False | PASS | - | dev/e2e/pw/shots/g2/11_booking_view.png |
| 33 | booking.confirm | GET /bookings/:token/confirm -> status confirmed | status=200 body={"message": "Reservation confirmed successfully", "id": "d7adbc39338157d28150c2fdad021db0ae51", "status": "confirmed"} | PASS | - |  |
| 34 | booking.checkout | POST /bookings/:token/checkout -> completed | status=200 body={"id": "d7adbc39338157d28150c2fdad021db0ae51", "status": "completed", "bill_centavos": 5000, "deposit_applied_centavos": 0, "loyalty_points_awarded": 50} | PASS | - |  |
| 35 | booking.view_completed | booking page reflects completed status | has_completed=True | PASS | - | dev/e2e/pw/shots/g2/12_booking_completed.png |
| 36 | booking.cancel | POST /bookings/:token/cancel -> cancelled | status=200 body={"message": "Reservation cancelled successfully", "id": "8f381e5188c390bf6a687facbd9c92508d55", "status": "cancelled"} | PASS | - |  |
| 37 | rbac.admin_to_user | admin GET /user/dashboard denied (403) | http=403 url=http://localhost:8080/user/dashboard forbidden=True | PASS | - | dev/e2e/pw/shots/g2/13_admin_to_user.png |
| 38 | rbac.admin_to_superadmin | admin GET /superadmin/dashboard denied | http=403 url=http://localhost:8080/superadmin/dashboard forbidden=True | PASS | - | dev/e2e/pw/shots/g2/14_admin_to_superadmin.png |

**TOTALS: PASS=38 FAIL=0 SKIP=0**
