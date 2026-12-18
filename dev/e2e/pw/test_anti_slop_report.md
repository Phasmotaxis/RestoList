# RT-1 Anti-Slop Probe Report

Generated: 2026-12-12 04:35:50 | page loads: 198
Total checks: 1461 | PASS: 1444 | FAIL: 0 | INFO: 17 | SKIP: 0

## FAILURES

_None._

## INFO

- defect-booking-no-restaurant-select — `/bookings/new?restaurant_id=tenant-kokoks-003` @ desktop/default: no <select name=org_id/restaurant_id>; hidden restaurant_id='tenant-kokoks-003' (empty => guest cannot pick a restaurant)
- defect-booking-no-restaurant-select — `/bookings/new?restaurant_id=tenant-kokoks-003` @ tablet/default: no <select name=org_id/restaurant_id>; hidden restaurant_id='tenant-kokoks-003' (empty => guest cannot pick a restaurant)
- defect-booking-no-restaurant-select — `/bookings/new?restaurant_id=tenant-kokoks-003` @ mobile/default: no <select name=org_id/restaurant_id>; hidden restaurant_id='tenant-kokoks-003' (empty => guest cannot pick a restaurant)
- defect-booking-no-restaurant-select — `/bookings/new?restaurant_id=tenant-kokoks-003` @ desktop/lyra: no <select name=org_id/restaurant_id>; hidden restaurant_id='tenant-kokoks-003' (empty => guest cannot pick a restaurant)
- defect-booking-no-restaurant-select — `/bookings/new?restaurant_id=tenant-kokoks-003` @ desktop/hiraya: no <select name=org_id/restaurant_id>; hidden restaurant_id='tenant-kokoks-003' (empty => guest cannot pick a restaurant)
- defect-booking-no-restaurant-select — `/bookings/new?restaurant_id=tenant-kokoks-003` @ desktop/katipunan: no <select name=org_id/restaurant_id>; hidden restaurant_id='tenant-kokoks-003' (empty => guest cannot pick a restaurant)
- hero-image — `/restaurants/kokoks` @ desktop/default: [{"sel": "img", "src": "http://localhost:8080/assets/images/kokok.webp", "natural": "474x474", "rendered": "898x898", "objectFit": "cover", "objectPosition": "50% 50%"}]
- hero-image — `/restaurants/dos-tres` @ desktop/default: [{"sel": "img", "src": "http://localhost:8080/assets/images/adobo.jpg", "natural": "736x736", "rendered": "898x898", "objectFit": "cover", "objectPosition": "50% 50%"}]
- defect-customer-dashboard-is-discovery — `/customer` @ desktop/default: /customer index delegates to discovery by design (8 cards)
- auth-admin-crawl — `/login` @ desktop/default: crawling authed admin routes as admin@kokoks.ph -> http://localhost:8080/admin/dashboard
- contrast-coverage — `/admin/restaurants` @ desktop/default: high unknown-bg skip rate: 36 skipped vs 32 checked
- contrast-coverage — `/admin/restaurants/tenant-kokoks-003/inventory` @ desktop/default: high unknown-bg skip rate: 36 skipped vs 45 checked
- contrast-coverage — `/admin/restaurants/tenant-kokoks-003/analytics` @ desktop/default: high unknown-bg skip rate: 36 skipped vs 65 checked
- contrast-coverage — `/admin/restaurants/tenant-kokoks-003/reservations` @ desktop/default: high unknown-bg skip rate: 36 skipped vs 67 checked
- contrast-coverage — `/admin/waitlist` @ desktop/default: high unknown-bg skip rate: 34 skipped vs 42 checked
- contrast-coverage — `/admin/restaurants/tenant-kokoks-003/analytics` @ tablet/default: high unknown-bg skip rate: 33 skipped vs 65 checked
- contrast-coverage — `/admin/restaurants/tenant-kokoks-003/analytics` @ mobile/default: high unknown-bg skip rate: 33 skipped vs 64 checked

## SKIP
