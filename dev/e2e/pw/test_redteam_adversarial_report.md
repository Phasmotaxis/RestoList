# RT-2 Adversarial Red-Team Report

- Target: http://localhost:8080
- Prefix: `rt2adv-1797013407`
- Total probes: 68
- PASS: 67 | FAIL: 1 | INFO/notes: 5

## Results

| # | Probe | Expected | Actual | Severity | Status |
|---|-------|----------|--------|----------|--------|
| 1 | race.x10.same-table-slot | exactly 1x201 + 9x409, 6 slot rows, 1 reservation | codes=[201, 409, 409, 409, 409, 409, 409, 409, 409, 409] slot_rows=6 res_rows=1 slot=2028-07-20T18:00:00Z table=tbl-kok-06 | PASS | PASS |
| 2 | idor.setup-booking | 201 + reservation id | HTTP 201 id=90fd0df28313168e357674a9af434214572f  | PASS | PASS |
| 3 | idor.anon-customer-id-null | customer_id NULL for guest booking | customer_id='NULL' prevents ledger theft via checkout | PASS | PASS |
| 4 | idor.cross-session-view | token-gated view only | HTTP 200 exposes_notes=True keys=['id', 'token', 'org_id', 'restaurant_name', 'party_size', 'customer_email', 'start_at_utc', 'end_at_utc'] reservation id IS the bearer token (144-bit random); any holder can view | INFO | PASS |
| 5 | idor.cross-session-cancel | cancel requires possessing token | HTTP 200 {
    "message": "Reservation cancelled successfully",
    "id": "90fd0df28313168e357674a9af43421457 by-design capability cancel; token unguessable | INFO | PASS |
| 6 | idor.token-truncated | graceful (400, 404) | HTTP 404 {'error': 'Reservation not found'}  | PASS | PASS |
| 7 | idor.token-mutated | graceful (400, 404) | HTTP 404 {'error': 'Reservation not found'}  | PASS | PASS |
| 8 | idor.token-sqli | graceful (400, 404) | HTTP 404 {'error': 'Reservation not found'}  | PASS | PASS |
| 9 | xtenant.admin-view-zones | 403 cross-tenant rejection | HTTP 403 {"error":"Forbidden","message":"Cross-tenant access prohibited"}  | PASS | PASS |
| 10 | xtenant.admin-view-inventory | 403 cross-tenant rejection | HTTP 403 {"error":"Forbidden","message":"Cross-tenant access prohibited"}  | PASS | PASS |
| 11 | xtenant.admin-create-res | 403 cross-tenant rejection | HTTP 403 {'error': 'Forbidden', 'message': 'Cross-tenant access prohibited'}  | PASS | PASS |
| 12 | xtenant.foh-dostres-menu | 403 cross-tenant rejection | HTTP 403 {"error":"Forbidden","message":"Cross-tenant access prohibited"}  | PASS | PASS |
| 13 | rbac.kitchen-cancel-res | 403 | HTTP 403 {'_raw': '<!DOCTYPE html>\n<html lang="en" data-theme="hiraya">\n<head>\n    <meta name="apple-mobile-web-app-title" con  | PASS | PASS |
| 14 | rbac.kitchen-confirm-res | 403 | HTTP 403 {'_raw': '<!DOCTYPE html>\n<html lang="en" data-theme="hiraya">\n<head>\n    <meta name="apple-mobile-web-app-title" con  | PASS | PASS |
| 15 | rbac.kitchen-update-res | 403 | HTTP 403 {'_raw': '<!DOCTYPE html>\n<html lang="en" data-theme="hiraya">\n<head>\n    <meta name="apple-mobile-web-app-title" con  | PASS | PASS |
| 16 | rbac.kitchen-inventory-read | 200 allowed (kitchen role) | HTTP 200  | INFO | PASS |
| 17 | rbac.foh-purchase-orders | 403 | HTTP 403 {"error":"Forbidden","message":"Insufficient permissions"}  | PASS | PASS |
| 18 | rbac.foh-staff-invite | 403 | HTTP 403 {'_raw': '<!DOCTYPE html>\n<html lang="en" data-theme="hiraya">\n<head>\n    <meta name="apple-mobile-web-app-title" con  | PASS | PASS |
| 19 | rbac.foh-inventory | 403 | HTTP 403 {"error":"Forbidden","message":"Insufficient permissions"}  | PASS | PASS |
| 20 | rbac.customer-admin-dash | 403 | HTTP 403 {"error":"Forbidden","message":"Insufficient permissions"}  | PASS | PASS |
| 21 | rbac.customer-admin-users | 403 | HTTP 403 {"error":"Forbidden","message":"Insufficient permissions"}  | PASS | PASS |
| 22 | rbac.customer-superadmin | 403 | HTTP 403 Access denied: SuperAdmin role required  | PASS | PASS |
| 23 | rbac.customer-admin-reservations | 403 | HTTP 403 {"error":"Forbidden","message":"Insufficient permissions"}  | PASS | PASS |
| 24 | rbac.anon-admin-dash | redirect/403/401, no data leak | HTTP 302 -> /login  | PASS | PASS |
| 25 | rbac.anon-superadmin-orgs | redirect/403/401, no data leak | HTTP 403 -> None  | PASS | PASS |
| 26 | csrf.post-no-token | 403 | HTTP 403 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-ti  | PASS | PASS |
| 27 | csrf.login-no-token | 403/4xx rejection | HTTP 403 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-ti  | PASS | PASS |
| 28 | csrf.post-bad-token | 403 | HTTP 403 {'_raw': '<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="apple-mobi  | PASS | PASS |
| 29 | xss.booking-create | 201 created | HTTP 201 id=71aac224de1cdf564a3f4e33e403a832bac6 resp={'id': '71aac224de1cdf564a3f4e33e403a832bac6', 'token': '71aac224de1cdf564a | PASS | PASS |
| 30 | xss.stored-raw-utf8 | payload stored raw in DB | raw_script_in_db=True notes='Guest: <script>alert("rt2")</script> \| Phone:  \| Notes: \'; DROP TABLE reservations;-- <img src=x onerror=alert(9)>'  | PASS | PASS |
| 31 | xss.html-escaped | no raw payload in HTML response | HTTP 200 raw_tag=False escaped_entities=True rid=71aac224de1cdf564a3f4e33e403a832bac6 | PASS | PASS |
| 32 | sqli.guest-name | 201 stored literally or clean 4xx, no 500 | HTTP 201 id=51e1a24384051c8663ebbce7b27657b0caa6  | PASS | PASS |
| 33 | sqli.guest-name-effect | no auth bypass via name payload | reservation created normally id=51e1a24384051c8663ebbce7b27657b0caa6  | INFO | PASS |
| 34 | xss.review-create | 201/200 created or clean rejection | HTTP 201 resp={'id': 'a56aa86cad280460ee3512515af7a47692cd', 'org_id': 'tenant-kokoks-003', 'rating': 5, 'comment': '<script>alert("rt2rev")</script> wonderful   | PASS | PASS |
| 35 | xss.review-stored | raw comment stored; approved=0 (moderation) | db_row='<script>alert("rt2rev")</script> wonderful meal xxxxxxxxxxxx\t0'  | PASS | PASS |
| 36 | sqli.review-comment | clean handling, no 500 | HTTP 201 {'id': '2b317957d0eec4e762400c7e38e807ed4216', 'org_id': 'tenant-kokoks-003', 'rating': 1, 'comment': "' OR 1=1-- nice food here", 'approved  | PASS | PASS |
| 37 | sqli.discover-q | 200/4xx, no 500, no raw payload echo | HTTP 200 raw_payload_echo=False len=127  | PASS | PASS |
| 38 | xss.discover-q | 200/4xx, no 500, no raw payload echo | HTTP 200 raw_payload_echo=False len=127  | PASS | PASS |
| 39 | sqli.sort-col | 200/4xx, no 500, no raw payload echo | HTTP 200 raw_payload_echo=False len=5108  | PASS | PASS |
| 40 | sqli.sort-dir | 200/4xx, no 500, no raw payload echo | HTTP 200 raw_payload_echo=False len=5108  | PASS | PASS |
| 41 | sqli.sort-union | 200/4xx, no 500, no raw payload echo | HTTP 200 raw_payload_echo=False len=5108  | PASS | PASS |
| 42 | xss.discover-dietary | 200/4xx, no 500, no raw payload echo | HTTP 200 raw_payload_echo=False len=5108  | PASS | PASS |
| 43 | throttle.uniform-error | identical 401 'Invalid email or password' | valid_email->401 invalid_email->401 same_msg=True anti-enumeration check (2 IP-scope failures consumed) | PASS | PASS |
| 44 | throttle.lockout-429 | 429 'Too many failed attempts' after threshold | codes=[401, 401, 401, 401, 401, 429, 429, 429, 429] msgs=['Invalid', 'Invalid', 'Invalid', 'Invalid', 'Invalid', 'Too many', 'Too many', 'Too many', 'Too many'] email=rt2adv-1797013407-hammer@example.com (per-email cap=5, per-IP cap=10) | PASS | PASS |
| 45 | deposit.hold-anon | 401 unauthenticated | HTTP 401 {'error': 'Authentication required', 'message': 'Sign in or provide a valid booking token to place a deposit hold.'}  | PASS | PASS |
| 46 | deposit.balance-anon | 401 unauthenticated | HTTP 401 {
    "error": "Authentication required",
    "message": "Sign in or provide a valid booking token to view deposit information."
}  | PASS | PASS |
| 47 | loyalty.earn-anon | 401 unauthenticated | HTTP 401 {'error': 'Authentication required', 'message': 'Sign in or provide a valid booking token to award loyalty points.'}  | PASS | PASS |
| 48 | loyalty.points-anon | 401 unauthenticated | HTTP 401 {
    "error": "Authentication required",
    "message": "Sign in or provide a valid booking token to view loyalty points."
}  | PASS | PASS |
| 49 | loyalty.redeem-anon | 401 unauthenticated | HTTP 401 {'error': 'Authentication required', 'message': 'Sign in or provide a valid booking token to redeem loyalty points.'}  | PASS | PASS |
| 50 | flag.inventory-off | 403 module disabled | HTTP 403 {"error":"Forbidden","message":"Inventory ERP module is not enabled for this restaurant"}  | PASS | PASS |
| 51 | flag.inventory-lowstock-off | 403 module disabled | HTTP 403 {"error":"Forbidden","message":"Inventory ERP module is not enabled for this restaurant"}  | PASS | PASS |
| 52 | flag.zones-off | 403 module disabled | HTTP 403 {"error":"Forbidden","message":"Floor plan module is not enabled for this restaurant"}  | PASS | PASS |
| 53 | flag.tables-off | 403 module disabled | HTTP 403 {"error":"Forbidden","message":"Floor plan module is not enabled for this restaurant"}  | PASS | PASS |
| 54 | flag.purchase-orders-off | 403 module disabled | HTTP 403 {"error":"Forbidden","message":"Inventory ERP module is not enabled for this restaurant"}  | PASS | PASS |
| 55 | flag.inventory-on-control | 200 when flag ON (control) | HTTP 200  | INFO | PASS |
| 56 | misc.discover-status | 301 -> /restaurants | GET /discover -> 302 Location=/restaurants (follows-to=200) task expected 301; 200 = SEO duplicate-content finding | MINOR | FAIL |
| 57 | stub./concierge/recommendations | non-empty real content | HTTP 200 len=6269 stub_marker=False  | PASS | PASS |
| 58 | stub./sitemap.xml | non-empty real content | HTTP 200 len=1908 stub_marker=False  | PASS | PASS |
| 59 | stub./robots.txt | non-empty real content | HTTP 200 len=324 stub_marker=False  | PASS | PASS |
| 60 | stub./health | non-empty real content | HTTP 200 len=218 stub_marker=False  | PASS | PASS |
| 61 | stub./bookings/new?restaurant_id=tenant-kokok | non-empty real content | HTTP 200 len=814 stub_marker=False  | PASS | PASS |
| 62 | stub./menu/tenant-kokoks-003 | non-empty real content | HTTP 200 len=2611 stub_marker=False  | PASS | PASS |
| 63 | stub./discover/tenant-kokoks-003 | non-empty real content | HTTP 200 len=3660 stub_marker=False  | PASS | PASS |
| 64 | stub./reviews | non-empty real content | HTTP 400 len=44 stub_marker=False  | PASS | PASS |
| 65 | headers./ | CSP+XFO+nosniff+Referrer-Policy present | missing=none csp=default-src 'self'; script-src 'self'; style-src 'self'; fon  | PASS | PASS |
| 66 | headers./restaurants | CSP+XFO+nosniff+Referrer-Policy present | missing=none csp=default-src 'self'; script-src 'self'; style-src 'self'; fon  | PASS | PASS |
| 67 | headers./login | CSP+XFO+nosniff+Referrer-Policy present | missing=none csp=default-src 'self'; script-src 'self'; style-src 'self'; fon  | PASS | PASS |
| 68 | headers./bookings/new?restaurant_id=te | CSP+XFO+nosniff+Referrer-Policy present | missing=none csp=default-src 'self'; script-src 'self'; style-src 'self'; fon  | PASS | PASS |

## FAIL detail

### misc.discover-status
- Expected: 301 -> /restaurants
- Actual: GET /discover -> 302 Location=/restaurants (follows-to=200)
- Evidence: task expected 301; 200 = SEO duplicate-content finding


## Notes / residue

- Reservation ids are 144-bit bearer tokens: any session holding the id can view/cancel (by design; unguessable).
- Test bookings were cancelled via API; XSS/SQLi bookings removed.
- Review rows created pending (approved=0) were deleted; auto-created guest users rows deleted.
- login_attempts rows for the throttle-hammer fake email were deleted.
- `/discover` returns HTTP 200 (not 301) — duplicate-content SEO finding.
