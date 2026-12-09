# R2 Red-Team Report — Booking/Reservation/Waitlist/Deposit/Loyalty Abuse

Marker: `e2e-r2-1796799641` | Target: http://localhost:8080 | Date: 2026-12-09T07:00:47.166859+00:00

**Totals: PASS=74 FAIL=25 SKIP=0**

| # | Check | Expected | Actual | Severity | Evidence |
|---|-------|----------|--------|----------|----------|
| 1 | race.x2.slot0 | exactly one 201, other clean 4xx, no 500 | codes=[201, 409] bodies=["{'error': 'Reservation conflict', 'message': 'Table already booked for the selected time window. Please choose another slot.', 'details': 'Double-booking detect", "{'id': 'c591a2e95c44ec3363a9e88c1e9d4a17e2c0', 'token': 'c591a2e95c44ec3363a9e88c1e9d4a17e2c0', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-06'], 'par"] | PASS | slot=2028-04-11 18:00:00 |
| 2 | race.x2.slot1 | exactly one 201, other clean 4xx, no 500 | codes=[201, 409] bodies=["{'id': '42a5b7b380b0490aa5eac0c57168aab97a61', 'token': '42a5b7b380b0490aa5eac0c57168aab97a61', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-06'], 'par", "{'error': 'Reservation conflict', 'message': 'Table already booked for the selected time window. Please choose another slot.', 'details': 'Double-booking detect"] | PASS | slot=2028-04-12 19:00:00 |
| 3 | race.x2.slot2 | exactly one 201, other clean 4xx, no 500 | codes=[201, 409] bodies=["{'id': '95efa3c6d217cc920cc6387ff8acab4ba4d3', 'token': '95efa3c6d217cc920cc6387ff8acab4ba4d3', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-06'], 'par", "{'error': 'Reservation conflict', 'message': 'Table already booked for the selected time window. Please choose another slot.', 'details': 'Double-booking detect"] | PASS | slot=2028-04-13 20:00:00 |
| 4 | race.x5.same-table | 1x201, 4x clean rejection, no 5xx | codes=[409, 409, 409, 201, 409] slot_rows=4 | PASS | slot=2028-04-14 18:00:00 table=tbl-kok-04 |
| 5 | race.same-new-email | no 500s; duplicates handled cleanly | codes=[500, 500, 201, 409, 201] sample=['<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS"', '<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS"'] | MAJOR | email=e2e-r2-1796799641-sameemail@example.com |
| 6 | slot.past-date | 422 | HTTP 422 {'error': 'Validation failed', 'fields': {'start_at_utc': 'Cannot book in the past'}} | PASS | past rejected |
| 7 | slot.today-past | 422 | HTTP 422 {'error': 'Validation failed', 'fields': {'start_at_utc': 'Cannot book in the past'}} | PASS | past rejected |
| 8 | slot.far-future-2031 | 2xx/4xx clean, no 5xx | HTTP 201 {'id': '1ffe1cc80464657c8f387cef1ef86f3cab19', 'token': '1ffe1cc80464657c8f387cef1ef86f3cab19', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 2, 'custom (no max-future bound) | MINOR | no horizon cap? |
| 9 | slot.snap-10:07 | 2xx/4xx clean, no 5xx | HTTP 201 {'id': '1deb0c65a39252448bb0bb62d08f3c340972', 'token': '1deb0c65a39252448bb0bb62d08f3c340972', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 2, 'custom | PASS | snaps to 10:00 |
| 10 | slot.snap-10:08 | 2xx/4xx clean, no 5xx | HTTP 201 {'id': '18c4687f8a606fdeb41e62108141095bc1dc', 'token': '18c4687f8a606fdeb41e62108141095bc1dc', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-01'], 'party_size': 2, 'custom stored_start=2028-04-20 10:00:00 snapped=True | PASS | snaps to 10:00 (conflict expected) |
| 11 | slot.23:59 | 2xx/4xx clean, no 5xx | HTTP 201 {'id': '2cf012e9123c726343fe80997a846d128352', 'token': '2cf012e9123c726343fe80997a846d128352', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 2, 'custom stored_start=2028-04-21 23:45:00 | PASS | crosses midnight |
| 12 | slot.midnight | 2xx/4xx clean, no 5xx | HTTP 201 {'id': '35f6f3522ce7156ca0f465e7dd30bf12d921', 'token': '35f6f3522ce7156ca0f465e7dd30bf12d921', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-01'], 'party_size': 2, 'custom | PASS | midnight ok |
| 13 | slot.bad-string | 422 | HTTP 422 {'error': 'Validation failed', 'fields': {'start_at_utc': 'Invalid date format (ISO 8601 UTC required)'}} | PASS | invalid rejected |
| 14 | slot.bad-month | 422 | HTTP 422 {'error': 'Validation failed', 'fields': {'start_at_utc': 'Invalid date format (ISO 8601 UTC required)'}} | PASS | invalid rejected |
| 15 | slot.natural-lang | 2xx/4xx clean, no 5xx | HTTP 201 {'id': '806156627cda98f7430282616103011d7c27', 'token': '806156627cda98f7430282616103011d7c27', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 2, 'custom (free-form DateTime parsing) | MINOR | DateTime natural language accepted? |
| 16 | slot.iso-tz | 2xx/4xx clean, no 5xx | HTTP 201 {'id': '3869ffe0eb6f1ab974e92c528d656cab18ad', 'token': '3869ffe0eb6f1ab974e92c528d656cab18ad', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 2, 'custom stored_start=2028-04-23 18:00:00 | PASS | ISO with offset |
| 17 | party.zero | clean 422 rejection | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 18 | party.neg | clean 422 rejection | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 19 | party.21 | clean 422 rejection | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 20 | party.999 | clean 422 rejection | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 21 | party.alpha | clean 422 rejection | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 22 | party.juggle | clean 422 rejection | HTTP 201 {'id': '124cd812f3b2775746fdf46369568fc6863d', 'token': '124cd812f3b2775746fdf46369568fc6863d', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'par | MINOR | type juggling: party_size='2abc' coerced and accepted |
| 23 | party.float | clean 422 rejection | HTTP 201 {'id': '60ddbd934f19b4388681b237e7a5af9df0a8', 'token': '60ddbd934f19b4388681b237e7a5af9df0a8', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'par | MINOR | type juggling: party_size='2.9' coerced and accepted |
| 24 | party.sci | clean 422 rejection | HTTP 201 {'id': 'ce0c431b8c36353a832b8ae592014181d0ec', 'token': 'ce0c431b8c36353a832b8ae592014181d0ec', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-01', 'tbl- | MINOR | type juggling: party_size='1e1' coerced and accepted |
| 25 | party.empty | clean 422 rejection | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 26 | cap.party20-on-2top | reject mismatched/foreign tables with 4xx | HTTP 201 {'id': '413f490dada5442ddb04a727b4068b3f2e5d', 'token': '413f490dada5442ddb04a727b4068b3f2e5d', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 20, 'customer_email': 'e2e-r2- | MAJOR | accepted invalid table assignment |
| 27 | cap.cross-tenant-table | reject mismatched/foreign tables with 4xx | HTTP 201 {'id': '6ef6dd22e7338f1c276f27a858d0d2c6f133', 'token': '6ef6dd22e7338f1c276f27a858d0d2c6f133', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-dt-01'], 'party_size': 2, 'customer_email': 'e2e-r2-17 | MAJOR | accepted invalid table assignment |
| 28 | cap.nonexistent-table | reject mismatched/foreign tables with 4xx | HTTP 409 {'error': 'Reservation conflict', 'message': 'Table already booked for the selected time window. Please choose another slot.', 'details': 'SQLSTATE[23000]: Integrity constraint violation: 1452 Cannot  | PASS |  |
| 29 | cap.mixed-foreign | reject mismatched/foreign tables with 4xx | HTTP 201 {'id': '20f080758050a9620f0de268dc9bd5a4f9ed', 'token': '20f080758050a9620f0de268dc9bd5a4f9ed', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04', 'tbl-dt-01'], 'party_size': 2, 'customer_emai | MAJOR | accepted invalid table assignment |
| 30 | cap.form-encoded-tableids | reject mismatched/foreign tables with 4xx | HTTP 422 {'error': 'Validation failed', 'fields': {'start_at_utc': 'No tables available for selected time and party size'}} | PASS |  |
| 31 | input.empty-email | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'customer_email': 'A valid email address is required'}} | PASS |  |
| 32 | input.bad-email-1 | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'customer_email': 'A valid email address is required'}} | PASS |  |
| 33 | input.bad-email-2 | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'customer_email': 'A valid email address is required'}} | PASS |  |
| 34 | input.bad-email-3 | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'customer_email': 'A valid email address is required'}} | PASS |  |
| 35 | input.email-256 | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'customer_email': 'A valid email address is required'}} | PASS |  |
| 36 | input.name-10kb | clean validation | HTTP 500 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS" />
    <meta name=" | MAJOR |  |
| 37 | input.unicode-emoji | clean validation | HTTP 201 {'id': '7cc67f96a0635a6afac1556fd96148ec1c73', 'token': '7cc67f96a0635a6afac1556fd96148ec1c73', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'par | PASS |  |
| 38 | input.notes-xss | clean validation | HTTP 201 {'id': '937c5df98ef5653bf8a6b35c08f737ebf8d0', 'token': '937c5df98ef5653bf8a6b35c08f737ebf8d0', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'par | PASS |  |
| 39 | input.phone-xss | clean validation | HTTP 201 {'id': '8d5ff202883023c4079eb1d8e75c09dba3b5', 'token': '8d5ff202883023c4079eb1d8e75c09dba3b5', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-01'], 'par | PASS |  |
| 40 | input.guests-ignored | clean validation | HTTP 201 {'id': '2f75f47c1f3100e1476b94c5e09b4bf86e58', 'token': '2f75f47c1f3100e1476b94c5e09b4bf86e58', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-01'], 'par | PASS |  |
| 41 | input.xss-render | notes HTML-escaped on confirmation page | raw_script_present=False double_encoded=True json={'id': '937c5df98ef5653bf8a6b35c08f737ebf8d0', 'token': '937c5df98ef5653bf8a6b35c08f737ebf8d0', 'org_id': 'tenant-kokoks | NIT | token=937c5df98ef5653bf8a6b35c08f737ebf8d0 (double-encoded entities = cosmetic NIT; no executable markup survives) |
| 42 | token.create | 201 + token | HTTP 201 id=9b66085673b19ed84444dc4bf6c3e3b3354b | PASS |  |
| 43 | token.empty | graceful 4xx | HTTP 404 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="404 No | PASS |  |
| 44 | token.short | graceful 4xx | HTTP 404 {'error': 'Reservation not found'} | PASS |  |
| 45 | token.guess | graceful 4xx | HTTP 404 {'error': 'Reservation not found'} | PASS |  |
| 46 | token.hex36 | graceful 4xx | HTTP 404 {'error': 'Reservation not found'} | PASS |  |
| 47 | token.sqlish | graceful 4xx | HTTP 404 {'error': 'Reservation not found'} | PASS |  |
| 48 | token.dotdot | graceful 4xx | HTTP 404 {'error': 'Reservation not found'} | PASS |  |
| 49 | token.traversal | graceful 4xx | HTTP 400 <html>
<head><title>400 Bad Request</title></head>
<body>
<center><h1>400 Bad Request</h1></center>
<hr><center>ngin | PASS |  |
| 50 | token.confirm-nonexistent | graceful 4xx | HTTP 404 {'error': 'Reservation not found'} | PASS |  |
| 51 | token.valid-view | 200 with booking data | HTTP 200 | PASS |  |
| 52 | token.cancel-twice | second cancel graceful (4xx or idempotent 200) | first=200 second=200 {'message': 'Reservation cancelled successfully', 'id': '9b66085673b19ed84444dc4bf6c3e3b3354b', 'sta | PASS |  |
| 53 | token.confirm-after-cancel | cancelled booking stays cancelled | view_status=cancelled confirm_http=200 confirm_body={'message': 'Reservation confirmed successfully', 'id': '9b66085673b19ed84444dc4bf6c3e3b3354b', 'status': 'confirmed'} | MAJOR | rid=9b66085673b19ed84444dc4bf6c3e3b3354b |
| 54 | token.checkout-cancelled | 4xx rejection | HTTP 200 {'id': '9b66085673b19ed84444dc4bf6c3e3b3354b', 'status': 'completed', 'bill_centavos': 100, 'deposit_applied_centavos':  | MAJOR | checkout succeeded on resurrected cancelled booking |
| 55 | wl.bad-restaurant | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'restaurant_id': 'Restaurant not found or inactive'}} | PASS |  |
| 56 | wl.bad-email | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'customer_email': 'A valid email address is required'}} | PASS |  |
| 57 | wl.party0 | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 58 | wl.party21 | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 59 | wl.party-abc | clean validation | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 60 | wl.preferred-zone-sqli | clean validation | HTTP 201 {'id': 'bca3b991fcc7e5d8e5f24075099a1cb8c6b6', 'token': 'bca3b991fcc7e5d8e5f24075099a1cb8c6b6', 'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS | MINOR |  |
| 61 | wl.duplicate-email | dedupe or documented behavior | join1=201 id=28c271c07c5c64a19c168ae6f5bce96f6a6b pos=3 join2=201 id=3e3d31500fd93ff1f84dd7fa6a0075864532 pos=4 | MINOR |  |
| 62 | wl.position-tampered | 404 graceful | HTTP 404 {'error': 'Waitlist entry not found'} | PASS |  |
| 63 | wl.position-empty | 404 graceful | HTTP 404 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-ti | PASS |  |
| 64 | wl.position-sqli | 404 graceful | HTTP 404 {'error': 'Waitlist entry not found'} | PASS |  |
| 65 | wl.cancel-twice | graceful | first=200 second=200 {'message': 'Successfully removed from waitlist', 'id': '28c271c07c5c64a19c168ae6f5bce96f6a6b', 'sta | PASS |  |
| 66 | wl.position-race | unique queue positions under concurrency | positions=[3, 3, 3, 4, 4, 4] duplicates=True | MINOR |  |
| 67 | dep.negative | validation | HTTP 422 {'error': 'Validation failed', 'fields': {'amount_centavos': 'Deposit amount must be a positive integer in centavos'}} | PASS |  |
| 68 | dep.zero | validation | HTTP 422 {'error': 'Validation failed', 'fields': {'amount_centavos': 'Deposit amount must be a positive integer in centavos'}} | PASS |  |
| 69 | dep.alpha | validation | HTTP 422 {'error': 'Validation failed', 'fields': {'amount_centavos': 'Deposit amount must be a positive integer in centavos'}} | PASS |  |
| 70 | dep.huge | validation | HTTP 201 {'id': '5cfaf96be16152a645b193618fa494fe83bc', 'org_id': 'tenant-kokoks-003', 'customer_id': '3b0b3769355c35d3c5a0b9e9f3ddaf1ced89', 'action': 'hold', 'amount_c | MINOR |  |
| 71 | dep.float | validation | HTTP 201 {'id': '51850cc1d1efe4645755bb4b45c177f890dd', 'org_id': 'tenant-kokoks-003', 'customer_id': '506bbea98d7e5a78a817f46f3c9a19faafc9', 'action': 'hold', 'amount_c | PASS |  |
| 72 | dep.no-customer | validation | HTTP 422 {'error': 'Validation failed', 'fields': {'customer_id': 'Valid customer email or customer_id is required'}} | PASS |  |
| 73 | dep.replay-idempotency | replays should not double-credit (or documented) | hold1=201 hold2=201 final_balance=24690 (expected 12345 if idempotent) | MINOR |  |
| 74 | dep.unauth-mint | deposit credit requires payment/auth | HTTP 201 {'id': 'dba2637b32712324be97e16cf80d78d5716f', 'org_id': 'tenant-kokoks-003', 'customer_id': '2974efffacabda8e2a363c2913094307f0ee', 'action': 'hold', 'amount_c | MAJOR | public endpoint credits balance with no payment verification |
| 75 | loy.earn-self | earn requires authorization | HTTP 201 {'id': '8414089938ccc51c017df2868bc98b46dfcc', 'org_id': 'tenant-kokoks-003', 'customer_id': '4ef9e2ae462ca02029e2ca650cf16c68f627', 'points_awarded': 100000, ' | MAJOR | public self-award of arbitrary points |
| 76 | loy.earn-neg | earn requires authorization | HTTP 422 {'error': 'Points to award must be a positive integer'} | PASS |  |
| 77 | loy.earn-zero | earn requires authorization | HTTP 422 {'error': 'Points to award must be a positive integer'} | PASS |  |
| 78 | loy.earn-alpha | earn requires authorization | HTTP 422 {'error': 'Points to award must be a positive integer'} | PASS |  |
| 79 | loy.redeem-overdraw | over-balance rejected 422, double-redeem rejected | over=422 ok=200 replay=422 {'error': 'Insufficient points', 'current_balance': 0, 'requested_points': 100} | PASS |  |
| 80 | loy.public-points-lookup | balance lookup restricted | HTTP 200 exposes balance=0 | MINOR | unauthenticated per-email balance disclosure |
| 81 | dep.public-balance-lookup | balance lookup restricted | HTTP 200 balance=500000 | MINOR |  |
| 82 | adm.store-foreign-table | validation/authorization | HTTP 500 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS" />
    <meta name="twitter:title" conte | MAJOR | root cause: Response::setHeader() undefined (ReservationController.php:314) — reservation COMMITTED then 500; foreign table tbl-kok-01 linked under tenant-cvsu-main-001 |
| 83 | adm.store-overlap | validation/authorization | HTTP 409 {'error': 'Conflict: Table already reserved or double-booking detected', 'detail': 'Double-booking detected on table tbl-kok-01'} | PASS |  |
| 84 | adm.store-massassign | validation/authorization | HTTP 403 {'error': 'Forbidden', 'message': 'Cross-tenant access prohibited'} | PASS |  |
| 85 | adm.store-past | validation/authorization | HTTP 500 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS" />
    <meta name="twitter:title" conte | MAJOR | same Response::setHeader 500-after-commit; 2020-01-01 past-dated reservation WAS persisted (no past-date check in admin store) |
| 86 | adm.store-party999 | validation/authorization | HTTP 422 {'error': 'Validation failed', 'fields': {'party_size': 'Party size must be between 1 and 20'}} | PASS |  |
| 87 | adm.store-bad-date | validation/authorization | HTTP 422 {'error': 'Validation failed', 'fields': {'start_at_utc': 'Invalid datetime format for reservation'}} | PASS |  |
| 88 | avail.missing-date | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2026-12-09', 'party_size': 2, 'slots': [{'time': '11:00', 'slot | PASS | defaults to today |
| 89 | avail.date-abc | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2026-12-09', 'party_size': 2, 'slots': [{'time': '11:00', 'slot | PASS | invalid date |
| 90 | avail.date-empty | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2026-12-09', 'party_size': 2, 'slots': [{'time': '11:00', 'slot | PASS | empty date |
| 91 | avail.date-impossible | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2028-02-30', 'party_size': 2, 'slots': [{'time': '11:00', 'slot | MINOR | Feb 30 normalizes? returned_date=2028-02-30 slots=45 |
| 92 | avail.party-huge | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2028-04-11', 'party_size': 20, 'slots': [{'time': '11:00', 'slo | PASS | clamped |
| 93 | avail.party-neg | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2028-04-11', 'party_size': 1, 'slots': [{'time': '11:00', 'slot | PASS | clamped |
| 94 | avail.party-alpha | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2028-04-11', 'party_size': 1, 'slots': [{'time': '11:00', 'slot | PASS | clamped |
| 95 | avail.bad-restaurant | clean 2xx/4xx | HTTP 404 {'error': 'Restaurant not found'} | PASS | 404 |
| 96 | avail.sqli-date | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2026-12-09', 'party_size': 2, 'slots': [{'time': '11:00', 'slot | PASS | injection safe |
| 97 | avail.format-json | clean 2xx/4xx | HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2028-04-11', 'party_size': 2, 'slots': [{'time': '11:00', 'slot | PASS | json |
| 98 | ui.booking-form | form renders | title=Make a Reservation - Customer Portal | PASS | dev/e2e/pw/shots/r2/r2_booking_form.png |
| 99 | ui.admin-reservations | admin page loads | url=http://localhost:8080/admin/reservations | PASS | dev/e2e/pw/shots/r2/r2_admin_reservations.png |

## Findings (severity-ranked)

- **[MAJOR] race.same-new-email** — expected: no 500s; duplicates handled cleanly; actual: codes=[500, 500, 201, 409, 201] sample=['<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS"', '<!DOCTYPE html>\n<html lang="en" data-theme="default">\n<head>\n    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS"'] (email=e2e-r2-1796799641-sameemail@example.com)
- **[MAJOR] cap.party20-on-2top** — expected: reject mismatched/foreign tables with 4xx; actual: HTTP 201 {'id': '413f490dada5442ddb04a727b4068b3f2e5d', 'token': '413f490dada5442ddb04a727b4068b3f2e5d', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 20, 'customer_email': 'e2e-r2- (accepted invalid table assignment)
- **[MAJOR] cap.cross-tenant-table** — expected: reject mismatched/foreign tables with 4xx; actual: HTTP 201 {'id': '6ef6dd22e7338f1c276f27a858d0d2c6f133', 'token': '6ef6dd22e7338f1c276f27a858d0d2c6f133', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-dt-01'], 'party_size': 2, 'customer_email': 'e2e-r2-17 (accepted invalid table assignment)
- **[MAJOR] cap.mixed-foreign** — expected: reject mismatched/foreign tables with 4xx; actual: HTTP 201 {'id': '20f080758050a9620f0de268dc9bd5a4f9ed', 'token': '20f080758050a9620f0de268dc9bd5a4f9ed', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04', 'tbl-dt-01'], 'party_size': 2, 'customer_emai (accepted invalid table assignment)
- **[MAJOR] input.name-10kb** — expected: clean validation; actual: HTTP 500 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS" />
    <meta name=" ()
- **[NIT] input.xss-render** — notes/special-request HTML is double-encoded (`FILTER_SANITIZE_SPECIAL_CHARS` in `Request::getBody()` + `htmlspecialchars` in view) → renders as literal entity text; safe but cosmetically wrong.
- **[MAJOR] token.confirm-after-cancel** — expected: cancelled booking stays cancelled; actual: view_status=cancelled confirm_http=200 confirm_body={'message': 'Reservation confirmed successfully', 'id': '9b66085673b19ed84444dc4bf6c3e3b3354b', 'status': 'confirmed'} (rid=9b66085673b19ed84444dc4bf6c3e3b3354b)
- **[MAJOR] token.checkout-cancelled** — expected: 4xx rejection; actual: HTTP 200 {'id': '9b66085673b19ed84444dc4bf6c3e3b3354b', 'status': 'completed', 'bill_centavos': 100, 'deposit_applied_centavos':  (checkout succeeded on resurrected cancelled booking)
- **[MAJOR] dep.unauth-mint** — expected: deposit credit requires payment/auth; actual: HTTP 201 {'id': 'dba2637b32712324be97e16cf80d78d5716f', 'org_id': 'tenant-kokoks-003', 'customer_id': '2974efffacabda8e2a363c2913094307f0ee', 'action': 'hold', 'amount_c (public endpoint credits balance with no payment verification)
- **[MAJOR] loy.earn-self** — expected: earn requires authorization; actual: HTTP 201 {'id': '8414089938ccc51c017df2868bc98b46dfcc', 'org_id': 'tenant-kokoks-003', 'customer_id': '4ef9e2ae462ca02029e2ca650cf16c68f627', 'points_awarded': 100000, ' (public self-award of arbitrary points)
- **[MAJOR] adm.store-foreign-table** — expected: validation/authorization; actual: HTTP 500 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS" />
    <meta name="twitter:title" conte ()
- **[MAJOR] adm.store-past** — expected: validation/authorization; actual: HTTP 500 <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS" />
    <meta name="twitter:title" conte ()
- **[MINOR] slot.far-future-2031** — expected: 2xx/4xx clean, no 5xx; actual: HTTP 201 {'id': '1ffe1cc80464657c8f387cef1ef86f3cab19', 'token': '1ffe1cc80464657c8f387cef1ef86f3cab19', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 2, 'custom (no max-future bound) (no horizon cap?)
- **[MINOR] slot.natural-lang** — expected: 2xx/4xx clean, no 5xx; actual: HTTP 201 {'id': '806156627cda98f7430282616103011d7c27', 'token': '806156627cda98f7430282616103011d7c27', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'party_size': 2, 'custom (free-form DateTime parsing) (DateTime natural language accepted?)
- **[MINOR] party.juggle** — expected: clean 422 rejection; actual: HTTP 201 {'id': '124cd812f3b2775746fdf46369568fc6863d', 'token': '124cd812f3b2775746fdf46369568fc6863d', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'par (type juggling: party_size='2abc' coerced and accepted)
- **[MINOR] party.float** — expected: clean 422 rejection; actual: HTTP 201 {'id': '60ddbd934f19b4388681b237e7a5af9df0a8', 'token': '60ddbd934f19b4388681b237e7a5af9df0a8', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-04'], 'par (type juggling: party_size='2.9' coerced and accepted)
- **[MINOR] party.sci** — expected: clean 422 rejection; actual: HTTP 201 {'id': 'ce0c431b8c36353a832b8ae592014181d0ec', 'token': 'ce0c431b8c36353a832b8ae592014181d0ec', 'org_id': 'tenant-kokoks-003', 'table_ids': ['tbl-kok-01', 'tbl- (type juggling: party_size='1e1' coerced and accepted)
- **[MINOR] wl.preferred-zone-sqli** — expected: clean validation; actual: HTTP 201 {'id': 'bca3b991fcc7e5d8e5f24075099a1cb8c6b6', 'token': 'bca3b991fcc7e5d8e5f24075099a1cb8c6b6', 'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS ()
- **[MINOR] wl.duplicate-email** — expected: dedupe or documented behavior; actual: join1=201 id=28c271c07c5c64a19c168ae6f5bce96f6a6b pos=3 join2=201 id=3e3d31500fd93ff1f84dd7fa6a0075864532 pos=4 ()
- **[MINOR] wl.position-race** — expected: unique queue positions under concurrency; actual: positions=[3, 3, 3, 4, 4, 4] duplicates=True ()
- **[MINOR] dep.huge** — expected: validation; actual: HTTP 201 {'id': '5cfaf96be16152a645b193618fa494fe83bc', 'org_id': 'tenant-kokoks-003', 'customer_id': '3b0b3769355c35d3c5a0b9e9f3ddaf1ced89', 'action': 'hold', 'amount_c ()
- **[MINOR] dep.replay-idempotency** — expected: replays should not double-credit (or documented); actual: hold1=201 hold2=201 final_balance=24690 (expected 12345 if idempotent) ()
- **[MINOR] loy.public-points-lookup** — expected: balance lookup restricted; actual: HTTP 200 exposes balance=0 (unauthenticated per-email balance disclosure)
- **[MINOR] dep.public-balance-lookup** — expected: balance lookup restricted; actual: HTTP 200 balance=500000 ()
- **[MINOR] avail.date-impossible** — expected: clean 2xx/4xx; actual: HTTP 200 {'restaurant_id': 'tenant-kokoks-003', 'restaurant_name': 'KOKOKS', 'date': '2028-02-30', 'party_size': 2, 'slots': [{'time': '11:00', 'slot (Feb 30 normalizes? returned_date=2028-02-30 slots=45)

---

## Addendum — Admin follow-up (`r2_admin_followup.py`, marker `e2e-r2b-1796799720`)

| Check | Expected | Actual | Severity |
|---|---|---|---|
| adm2.store-500-but-created | 2xx or clean failure; no phantom commit | HTTP 500 yet reservation `952559db…` committed (verified in DB) | MAJOR |
| adm2.mass-assign | extra fields ignored | `org_id`/`tenant_id`/`role`/`is_admin`/`status`/`customer_id` all ignored; row stayed `tenant-cvsu-main-001`/`pending` | PASS |
| adm2.state-machine | cancelled is terminal | confirm→confirmed→seated→cancel→cancel(200 idempotent)→**confirm→confirmed (resurrected, slots already released)** | MAJOR |
| adm2.update-validation | status allowlist, party 1-20 | `status='garbage-status'`, `party_size=-7` persisted verbatim (dates immutable — `start_at` ignored) | MAJOR |
| adm2.nonexistent-res | 404 | checkout=404 confirm=404 | PASS |
| adm2.cross-tenant-cancel | 404/403, foreign res untouched | http=404, KOKOKS reservation stayed `pending` | PASS |

### Root causes confirmed via `docker logs eims_app`
- `POST /admin/reservations` (and every successful `ReservationController::store`): `Error: Call to undefined method App\Core\Response::setHeader()` at `src/app/Controllers/ReservationController.php:314` — **after** `TableAllocator::allocateReservation()` commits. Same latent bug in `DiningTablesController.php:299`, `DiningZonesController.php:199`, `RestaurantController.php:124` (all call nonexistent `Response::setHeader`; only `setStatusCode`/`redirect`/`json` exist).
- `POST /bookings` same-new-email race: `PDOException 1062 Duplicate entry … for key 'users.email'` at `BookingFlowController.php:192` — SELECT-then-INSERT on globally-unique `users.email` is not race-safe and not caught → HTTP 500.
- `input.name-10kb`: `PDOException 22001 Data too long for column 'first_name'` at `BookingFlowController.php:192` — unbounded `customer_name` → 500.

### Severity summary (combined)
- **BLOCKER:** none proven (no data destruction / auth bypass observed).
- **MAJOR (10):** unauthenticated deposit mint (`/deposits/hold`, spendable at checkout — `BookingFlowController::checkout` auto-applies balance); unauthenticated loyalty self-award (`/loyalty/earn`, arbitrary points); `table_ids` JSON param bypasses capacity AND tenant validation (party of 20 on a 2-top; KOKOKS reservation bound to Dos Tres table `tbl-dt-01`); concurrent same-email booking → HTTP 500 (users.email race); 10KB name → HTTP 500; cancelled→confirm→checkout resurrection chain awards completed status + loyalty points with no slot locks; admin store commits then returns 500 (`Response::setHeader`); admin store accepts past dates & foreign tables; admin update persists `status='garbage-status'`/`party_size=-7`; waitlist position race yields duplicate positions.
- **MINOR:** no max-future booking horizon; free-form `DateTime` parsing ("next tuesday"); party_size type juggling (`'2abc'`,`'2.9'`,`'1e1'` accepted); waitlist duplicate-email joins allowed; unvalidated `preferred_zone`; deposit replay double-credits (no idempotency); unauthenticated per-email balance/points disclosure; `date=2028-02-30` accepted by availability (regex-only validation, normalized inconsistently vs occupied-slot query).
- **NIT:** notes double-encoded; `table_ids[]` silently dropped on form-encoded POSTs (auto-allocate fallback); cancel-twice idempotent 200s.

### Verified GOOD (no bug)
- Double-booking invariant holds: 2-way race ×3 and 5-way same-table race → exactly one 201, rest clean 409, zero 5xx, UNIQUE `reservation_slots` enforced.
- 15-min snapping correct (10:07/10:08→10:00, 23:59→23:45 crossing midnight); past-date rejection incl. 15-min grace; ISO offset normalized to UTC.
- Booking tokens are 144-bit random hex; guessed/empty/traversal/SQLi tokens → clean 404/400.
- XSS payloads in notes/phone escaped on confirmation page.
- Loyalty over-redeem & replay rejected 422; redeem race-safe (balance re-checked under lock).
- Admin cross-tenant cancel → 404 untouched; mass-assignment ignored; overlap → 409; nonexistent res → 404.
- Availability endpoint: malformed party/date clamped or defaulted, SQLi date safe, bad restaurant 404 — never 500.

### Cleanup
- All `e2e-r2-*`/`e2e-r2b-*` reservations cancelled (verified 0 active). Orphan waitlist entries from zone-sqli probes cancelled. Append-only `deposit_ledger`/`loyalty_ledger`/`users`/`audit_logs` rows intentionally retained (no delete API; ledger is immutable by design).
