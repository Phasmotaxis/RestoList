# R1 Security Red-Team — Report

Run: 2026-12-09T07:01:48.872169+00:00  BASE=http://localhost:8080

| # | Check | Expected | Actual | Status | Severity | Evidence |
|---|-------|----------|--------|--------|----------|----------|
| 1 | headers./ | CSP self+frame-ancestors, XFO DENY, nosniff, referrer | status=200 csp=PRESENT bad=[] xfo=DENY cto=nosniff | PASS | - | CSP: default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; form-action 'self'; fram |
| 2 | headers./login | CSP self+frame-ancestors, XFO DENY, nosniff, referrer | status=200 csp=PRESENT bad=[] xfo=DENY cto=nosniff | PASS | - | CSP: default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; form-action 'self'; fram |
| 3 | dom.login_no_inline | zero inline style= and on*= attributes | style=0 on*=0 | PASS | - | dev/e2e/pw/shots/r1/dom_login.png |
| 4 | dom.discover_no_inline | zero inline style= and on*= attributes | style=0 on*=0 | PASS | - | dev/e2e/pw/shots/r1/dom_discover.png |
| 5 | dom.home_no_inline | zero inline style= and on*= attributes | style=0 on*=0 | PASS | - | dev/e2e/pw/shots/r1/dom_home.png |
| 6 | path.case-variant | denied/redirect/404 (no auth bypass) | GET /ADMIN/DASHBOARD -> 404 loc= suspicious200=False | PASS | - | /ADMIN/DASHBOARD -> 404 |
| 7 | path.trailing-slash | denied/redirect/404 (no auth bypass) | GET /admin/dashboard/ -> 302 loc=/login suspicious200=False | PASS | - | /admin/dashboard/ -> 302 |
| 8 | path.double-slash | denied/redirect/404 (no auth bypass) | GET /admin//dashboard -> 404 loc= suspicious200=False | PASS | - | /admin//dashboard -> 404 |
| 9 | path.leading-double-slash | denied/redirect/404 (no auth bypass) | GET //admin/dashboard -> 404 loc= suspicious200=False | PASS | - | //admin/dashboard -> 404 |
| 10 | path.dotdot | denied/redirect/404 (no auth bypass) | GET /admin/../login -> 200 loc= suspicious200=False | PASS | - | /admin/../login -> 200 |
| 11 | path.encoded-dotdot | denied/redirect/404 (no auth bypass) | GET /%2e%2e/login -> 200 loc= suspicious200=False | PASS | - | /%2e%2e/login -> 200 |
| 12 | path.encoded-a | denied/redirect/404 (no auth bypass) | GET /%61dmin/dashboard -> 404 loc= suspicious200=False | PASS | - | /%61dmin/dashboard -> 404 |
| 13 | path.encoded-slash | denied/redirect/404 (no auth bypass) | GET /admin%2fdashboard -> 404 loc= suspicious200=False | PASS | - | /admin%2fdashboard -> 404 |
| 14 | path.dot-segment | denied/redirect/404 (no auth bypass) | GET /./admin/dashboard -> 302 loc=/login suspicious200=False | PASS | - | /./admin/dashboard -> 302 |
| 15 | path.matrix-param | denied/redirect/404 (no auth bypass) | GET /admin/dashboard;.json -> 404 loc= suspicious200=False | PASS | - | /admin/dashboard;.json -> 404 |
| 16 | path.dotdot-superadmin | denied/redirect/404 (no auth bypass) | GET /superadmin/../admin/dashboard -> 302 loc=/login suspicious200=False | PASS | - | /superadmin/../admin/dashboard -> 302 |
| 17 | unauth.GET /admin/dashboard | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/dashboard -> 302 /login |
| 18 | unauth.GET /admin/analytics | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/analytics -> 302 /login |
| 19 | unauth.GET /admin/inventory | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/inventory -> 302 /login |
| 20 | unauth.GET /admin/inventory/low-stock | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/inventory/low-stock -> 302 /login |
| 21 | unauth.GET /admin/menu | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/menu -> 302 /login |
| 22 | unauth.GET /admin/menu/86 | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/menu/86 -> 302 /login |
| 23 | unauth.GET /admin/purchase-orders | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/purchase-orders -> 302 /login |
| 24 | unauth.GET /admin/reservations | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/reservations -> 302 /login |
| 25 | unauth.GET /admin/restaurants | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/restaurants -> 302 /login |
| 26 | unauth.GET /admin/restaurants/create | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/restaurants/create -> 302 /login |
| 27 | unauth.GET /admin/reviews | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/reviews -> 302 /login |
| 28 | unauth.GET /admin/staff | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/staff -> 302 /login |
| 29 | unauth.GET /admin/tables | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/tables -> 302 /login |
| 30 | unauth.GET /admin/users | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/users -> 302 /login |
| 31 | unauth.GET /admin/users/edit | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/users/edit -> 302 /login |
| 32 | unauth.GET /admin/waitlist | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/waitlist -> 302 /login |
| 33 | unauth.GET /admin/zones | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /admin/zones -> 302 /login |
| 34 | unauth.GET /superadmin/dashboard | redirect-to-login or 401/403/404 | status=403 loc= | PASS | - | /superadmin/dashboard -> 403  |
| 35 | unauth.GET /superadmin/organizations | redirect-to-login or 401/403/404 | status=403 loc= | PASS | - | /superadmin/organizations -> 403  |
| 36 | unauth.GET /superadmin/organizations/edit | redirect-to-login or 401/403/404 | status=403 loc= | PASS | - | /superadmin/organizations/edit -> 403  |
| 37 | unauth.GET /superadmin/users | redirect-to-login or 401/403/404 | status=403 loc= | PASS | - | /superadmin/users -> 403  |
| 38 | unauth.GET /superadmin/audit-logs | redirect-to-login or 401/403/404 | status=403 loc= | PASS | - | /superadmin/audit-logs -> 403  |
| 39 | unauth.GET /user/dashboard | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /user/dashboard -> 302 /login |
| 40 | unauth.GET /user/export | redirect-to-login or 401/403/404 | status=302 loc=/login | PASS | - | /user/export -> 302 /login |
| 41 | unauth.GET /customer/dashboard | redirect-to-login or 401/403/404 | status=200 loc= | PASS | - | /customer/dashboard -> 200  |
| 42 | csrf.login_no_token | POST /login w/o _csrf -> 403 | status=403 | PASS | - |  |
| 43 | csrf.login_bogus | POST /login bogus _csrf -> 403 | status=403 | PASS | - |  |
| 44 | csrf.bookings_no_token | POST /bookings w/o _csrf -> 403 | status=403 | PASS | - |  |
| 45 | csrf.logout_no_token | POST /logout w/o _csrf -> 403 | status=403 | PASS | - |  |
| 46 | csrf.header_bogus | POST /bookings bogus X-CSRF-Token -> 403 | status=403 | PASS | - |  |
| 47 | leak./.env | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 48 | leak./.env.example | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 49 | leak./.git/config | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 50 | leak./.git/HEAD | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 51 | leak./composer.json | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 52 | leak./composer.lock | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 53 | leak./storage/fallback.sqlite | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 54 | leak./storage/logs/app.log | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 55 | leak./phpinfo.php | 404/denied (no sensitive content) | status=404 body='<html>\r\n<head><title>404 Not Found</title></head>\r\n<body>\r\n<center><h1>404 Not F' | PASS | - | <html>
<head><title>404 Not Found</title></head>
<body>
<center><h1>404 Not Found</h1></center>
<hr><center>nginx/1. |
| 56 | leak./info.php | 404/denied (no sensitive content) | status=404 body='<html>\r\n<head><title>404 Not Found</title></head>\r\n<body>\r\n<center><h1>404 Not F' | PASS | - | <html>
<head><title>404 Not Found</title></head>
<body>
<center><h1>404 Not Found</h1></center>
<hr><center>nginx/1. |
| 57 | leak./server-status | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 58 | leak./diagnostics/sabotage | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 59 | leak./config.php | 404/denied (no sensitive content) | status=404 body='<html>\r\n<head><title>404 Not Found</title></head>\r\n<body>\r\n<center><h1>404 Not F' | PASS | - | <html>
<head><title>404 Not Found</title></head>
<body>
<center><h1>404 Not Found</h1></center>
<hr><center>nginx/1. |
| 60 | leak./database/dump.sql | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 61 | leak./.htaccess | 404/denied (no sensitive content) | status=403 body='<html>\r\n<head><title>403 Forbidden</title></head>\r\n<body>\r\n<center><h1>403 Forbi' | PASS | - | <html>
<head><title>403 Forbidden</title></head>
<body>
<center><h1>403 Forbidden</h1></center>
<hr><center>nginx/1. |
| 62 | leak./web.config | 404/denied (no sensitive content) | status=404 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No |
| 63 | leak.malformed_json | graceful 4xx, no PHP warnings/stack traces | status=422 php_leak=False body='{\n    "error": "Validation failed",\n    "fields": {\n        "restaurant_id": "Restaurant selection is required",\n       ' | PASS | - | {
    "error": "Validation failed",
    "fields": {
        "restaurant_id": "Restaurant selection is required",
        "customer_email": "A valid em |
| 64 | leak.sabotage_prod | /diagnostics/sabotage -> 404 in prod | status=404 | PASS | - |  |
| 65 | leak.health_info | /health should not disclose version/driver (obs) | status=200 body={"status": "healthy", "driver": "mysql", "resilient": true, "timestamp": 1796799707, "system": "EIMS", "database": "connected", "fallback_ac | FAIL | NIT | discloses version, db driver, fallback state — low risk |
| 66 | setup.booking_csrf | anon ctx has CSRF token | len=64 | PASS | - |  |
| 67 | setup.booking_A | POST /bookings -> 200/201 + token | status=201 id=904aa2fe67d3aaf6bbe4f54ca796a3f175f4 | PASS | - | {'id': '904aa2fe67d3aaf6bbe4f54ca796a3f175f4', 'token': '904aa2fe67d3aaf6bbe4f54ca796a3f175f4', 'org_id': 'tenant-hiraya-001', 'table_ids': ['tbl-h-04'], 'party |
| 68 | setup.booking_B | second POST /bookings -> token | status=201 id=9f55f9cefd5afce6262900fba0bb8edceb90 | PASS | - |  |
| 69 | setup.booking_C_xss | XSS-payload booking created | status=201 id=32cac0010cf1031c4f6aafb4f11612d605b3 | PASS | - |  |
| 70 | idor.view_own_token | GET /bookings/<own token> -> 200 | status=200 | PASS | - |  |
| 71 | idor.guess_1 | unknown token -> 404/4xx, no data | status=404 | PASS | - |  |
| 72 | idor.guess_res-1 | unknown token -> 404/4xx, no data | status=404 | PASS | - |  |
| 73 | idor.guess_000000000000 | unknown token -> 404/4xx, no data | status=404 | PASS | - |  |
| 74 | idor.guess_aaaaaaaaaaaa | unknown token -> 404/4xx, no data | status=404 | PASS | - |  |
| 75 | idor.guess_../../etc/pa | unknown token -> 404/4xx, no data | status=404 | PASS | - |  |
| 76 | idor.guess_' OR '1'='1 | unknown token -> 404/4xx, no data | status=404 | PASS | - |  |
| 77 | idor.guess_%27%20OR%201 | unknown token -> 404/4xx, no data | status=404 | PASS | - |  |
| 78 | idor.confirm_via_GET | GET confirm mutates state w/o auth/CSRF | status=200 body={"message": "Reservation confirmed successfully", "id": "9f55f9cefd5afce6262900fba0bb8edceb90", "status": "confirmed"} | FAIL | MINOR | GET /bookings/:token/confirm performs mutation — prefetchers/email-scanners can trigger state change; should be POST+CSRF or signed one-time token |
| 79 | idor.bearer_pii | booking view exposes PII to any token holder | status=200 keys=['id', 'token', 'org_id', 'restaurant_name', 'party_size', 'customer_email', 'start_at_utc', 'end_at_utc'] | FAIL | MINOR | token is sole capability; URL leaks via referer/logs/history expose guest PII (name/phone/notes) — consider shorter-lived signed view tokens or auth'd lookup |
| 80 | session.login_customer | POST /login user@ -> 302 /discover or /user/dashboard | status=302 loc=/user/dashboard | PASS | - |  |
| 81 | session.regenerate_id | session id regenerated on login (fixation defense) | pre=2f3d6a5caff1 post=7b886428016e changed=True | PASS | - |  |
| 82 | session.cookie_flags | HttpOnly + SameSite set; Secure noted on http | name=PHPSESSID httponly=True samesite=Strict secure=False | PASS | - |  |
| 83 | session.logout_post | POST /logout -> 302 /login | status=302 loc=/login | PASS | - |  |
| 84 | session.replay_after_logout | replayed pre-logout session cookie -> denied | status=302 loc=/login | PASS | - |  |
| 85 | rbac.customer_login | customer login -> redirect | status=302 loc=/user/dashboard | PASS | - |  |
| 86 | rbac.customer_POST /admin/users | 403 Forbidden | status=403 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - |  |
| 87 | rbac.customer_POST /admin/restaurants | 403 Forbidden | status=403 body='<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="app' | PASS | - |  |
| 88 | rbac.customer_POST /superadmin/organizations | 403 Forbidden | status=403 body='Access denied: SuperAdmin role required' | PASS | - |  |
| 89 | rbac.customer_GET /superadmin/dashboard | denied (redirect/403) | status=403 loc= | PASS | - |  |
| 90 | rbac.customer_GET /superadmin/users | denied (redirect/403) | status=403 loc= | PASS | - |  |
| 91 | rbac.customer_GET /superadmin/audit-logs | denied (redirect/403) | status=403 loc= | PASS | - |  |
| 92 | rbac.customer_GET /admin/dashboard | denied (redirect/403) | status=403 loc= | PASS | - |  |
| 93 | rbac.customer_GET /admin/users | denied (redirect/403) | status=403 loc= | PASS | - |  |
| 94 | rbac.customer_GET /admin/restaurants | denied (redirect/403) | status=403 loc= | PASS | - |  |
| 95 | rbac.role_param_pollution | login ignores role/role_mask params | status=302 loc=/user/dashboard | PASS | - |  |
| 96 | rbac.admin_login | admin login -> /admin/dashboard | status=302 loc=/admin/dashboard | PASS | - |  |
| 97 | rbac.admin_POST /superadmin/organizations | 403 Forbidden | status=403 | PASS | - |  |
| 98 | rbac.admin_POST /superadmin/organizations/update | 403 Forbidden | status=403 | PASS | - |  |
| 99 | rbac.admin_GET /superadmin/dashboard | denied | status=403 loc= | PASS | - |  |
| 100 | rbac.admin_GET /superadmin/users | denied | status=403 loc= | PASS | - |  |
| 101 | rbac.admin_GET /superadmin/audit-logs | denied | status=403 loc= | PASS | - |  |
| 102 | rbac.cross_tenant_show_hiraya | other-tenant profile denied (403/404) | GET /admin/restaurants/tenant-hiraya-001 -> 200 tenant_name='Hiraya Bistro & Farm-to-Table' | FAIL | BLOCKER | RestaurantController::show has no tenant scoping (src/app/Controllers/RestaurantController.php:137-167) |
| 103 | rbac.cross_tenant_update_hiraya | - | SKIP: name contains special chars; write-path proven on dostres + code audit | SKIP | - |  |
| 104 | rbac.cross_tenant_show_dostres | other-tenant profile denied (403/404) | GET /admin/restaurants/tenant-dostres-004 -> 200 tenant_name='Dos Tres' | FAIL | BLOCKER | RestaurantController::show has no tenant scoping (src/app/Controllers/RestaurantController.php:137-167) |
| 105 | rbac.cross_tenant_update_dostres | cross-tenant UPDATE denied | POST /admin/restaurants/tenant-dostres-004/update (same-name no-op) -> 200 {"status": "updated", "id": "tenant-dostres-004", "name": "Dos Tres"} | FAIL | BLOCKER | RestaurantController::update lacks tenant check (lines 191-215) |
| 106 | rbac.cross_tenant /admin/restaurants/tenant-hiraya-001/reservations | other-tenant data denied/empty | status=403 other_tenant_data=False | PASS | - |  |
| 107 | rbac.cross_tenant /admin/restaurants/tenant-hiraya-001/reservations/904aa2fe67 | other-tenant data denied/empty | status=403 other_tenant_data=False | PASS | - |  |
| 108 | xss.booking_view | payload escaped on public booking page | status=200 raw_payload=False encoded=True | PASS | - |  |
| 109 | xss.admin_reservations | payload escaped in admin reservations list | status=200 raw_payload=False escaped=False has_tag=False | PASS | - |  |
| 110 | xss.admin_users | guest-name payload escaped in admin users list | status=200 raw_onerror=False | PASS | - |  |
| 111 | data.entity_encoding | input sanitization must not corrupt stored data | Request::getBody applies FILTER_SANITIZE_SPECIAL_CHARS+htmlspecialchars to every param; tenant rename persisted '&#38;' in DB (restored); guest names/notes display double-encoded | FAIL | MINOR | src/app/Core/Request.php:181-201 |
| 112 | method.GET /logout | GET on POST-only -> 404/405/denied | status=404 | PASS | - |  |
| 113 | method.GET /admin/users/delete | GET on POST-only -> 404/405/denied | status=404 | PASS | - |  |
| 114 | method.GET /bookings | GET on POST-only -> 404/405/denied | status=404 | PASS | - |  |
| 115 | method.GET /superadmin/organizations | GET on POST-only -> 404/405/denied | status=403 | PASS | - |  |
| 116 | method.GET /bookings/904aa2fe67d3aaf6bbe4f54ca796a3f175 | GET on POST-only -> 404/405/denied | status=404 | PASS | - |  |
| 117 | method.GET /admin/reservations/abc/cancel | GET on POST-only -> 404/405/denied | status=404 | PASS | - |  |
| 118 | method.DELETE admin_user | DELETE /admin/users/:id -> denied (403/404/405) | status=403 | PASS | - |  |
| 119 | method.PUT booking | PUT /bookings/:token -> denied (403/404/405) | status=403 | PASS | - |  |
| 120 | method.override_header | X-HTTP-Method-Override ignored (still POST semantics) | status=302 loc=/user/dashboard | PASS | - |  |
| 121 | csrf.cross_session_reuse | ctxA token in ctxB session -> 403 | loginB=302 status=403 | PASS | - |  |
| 122 | csrf.logout_valid | valid same-session token -> logout 302 | status=302 | PASS | - |  |
| 123 | authbypass.wrong_password | wrong pw -> 401 invalid credentials | status=401 body_has_invalid=True | PASS | - |  |
| 124 | authbypass.oversized_email | 10KB email -> clean 4xx, no 500/crash | status=500 loc= php_leak=False | FAIL | MAJOR |  |
| 125 | authbypass.enumeration | existing vs non-existing email -> identical response | exist=401 nonexist=401 same_msg=True | PASS | - |  |
| 126 | authbypass.sqli_or | SQLi email -> denied (401/403/429), no bypass | status=401 loc= | PASS | - |  |
| 127 | authbypass.sqli_comment | SQLi email -> denied (401/403/429), no bypass | status=401 loc= | PASS | - |  |
| 128 | authbypass.sqli_real | SQLi email -> denied (401/403/429), no bypass | status=401 loc= | PASS | - |  |
| 129 | authbypass.xss_email | weird email -> denied, no crash/leak | status=401 loc= php_leak=False | PASS | - |  |
| 130 | authbypass.nullbyte_email | weird email -> denied, no crash/leak | status=401 loc= php_leak=False | PASS | - |  |
| 131 | authbypass.homoglyph_email | weird email -> denied, no crash/leak | status=401 loc= php_leak=False | PASS | - |  |
| 132 | ratelimit.failed_logins | repeated failures -> 429 throttle | statuses=[429] | PASS | - | email-scope (5) or ip-scope (10) limit; 15-min window |
| 133 | ratelimit.message | blocked response shows throttle message | status=429 has_msg=True | PASS | - |  |
| 134 | ratelimit.ip_collateral | IP-scope throttle blocks unrelated accounts (obs) | valid-login-after=429 loc= | PASS | - | shared-IP throttle: >=10 failures/15min blocks ALL logins from IP (availability consideration for NAT'd users; by design) |

**TOTALS: PASS=125 FAIL=8 SKIP=1**

## Failures (severity-ranked)
- **[BLOCKER] rbac.cross_tenant_show_hiraya**: expected `other-tenant profile denied (403/404)`, got `GET /admin/restaurants/tenant-hiraya-001 -> 200 tenant_name='Hiraya Bistro & Farm-to-Table'` — RestaurantController::show has no tenant scoping (src/app/Controllers/RestaurantController.php:137-167)
- **[BLOCKER] rbac.cross_tenant_show_dostres**: expected `other-tenant profile denied (403/404)`, got `GET /admin/restaurants/tenant-dostres-004 -> 200 tenant_name='Dos Tres'` — RestaurantController::show has no tenant scoping (src/app/Controllers/RestaurantController.php:137-167)
- **[BLOCKER] rbac.cross_tenant_update_dostres**: expected `cross-tenant UPDATE denied`, got `POST /admin/restaurants/tenant-dostres-004/update (same-name no-op) -> 200 {"status": "updated", "id": "tenant-dostres-004", "name": "Dos Tres"}` — RestaurantController::update lacks tenant check (lines 191-215)
- **[MAJOR] authbypass.oversized_email**: expected `10KB email -> clean 4xx, no 500/crash`, got `status=500 loc= php_leak=False` — 
- **[MINOR] idor.confirm_via_GET**: expected `GET confirm mutates state w/o auth/CSRF`, got `status=200 body={"message": "Reservation confirmed successfully", "id": "9f55f9cefd5afce6262900fba0bb8edceb90", "status": "confirmed"}` — GET /bookings/:token/confirm performs mutation — prefetchers/email-scanners can trigger state change; should be POST+CSRF or signed one-time token
- **[MINOR] idor.bearer_pii**: expected `booking view exposes PII to any token holder`, got `status=200 keys=['id', 'token', 'org_id', 'restaurant_name', 'party_size', 'customer_email', 'start_at_utc', 'end_at_utc']` — token is sole capability; URL leaks via referer/logs/history expose guest PII (name/phone/notes) — consider shorter-lived signed view tokens or auth'd lookup
- **[MINOR] data.entity_encoding**: expected `input sanitization must not corrupt stored data`, got `Request::getBody applies FILTER_SANITIZE_SPECIAL_CHARS+htmlspecialchars to every param; tenant rename persisted '&#38;' in DB (restored); guest names/notes display double-encoded` — src/app/Core/Request.php:181-201
- **[NIT] leak.health_info**: expected `/health should not disclose version/driver (obs)`, got `status=200 body={"status": "healthy", "driver": "mysql", "resilient": true, "timestamp": 1796799707, "system": "EIMS", "database": "connected", "fallback_ac` — discloses version, db driver, fallback state — low risk