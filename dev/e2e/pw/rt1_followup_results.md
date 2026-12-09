# RT1 follow-up — e2e-rt1f-1796805314

| Check | Expected | Actual | Severity | Note |
|---|---|---|---|---|
| repro.nested-array-500 | 422 clean | http=500 <!DOCTYPE html> <html lang="en" data-theme="default"> <head>     <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS" />     <meta name="twitter:title" conte | BLOCKER |  |
| repro.array-of-objects | 422/201 clean | http=500 <!DOCTYPE html> <html lang="en" data-theme="default"> <head>     <meta name="apple-mobile-web-app-title" content="500 Internal Error - EIMS" />     <meta name="twitter:title" conte | BLOCKER |  |
| admin.create-reservation-own | skipped | no own tables (floor-plan flag?) | SKIP |  |
| admin.create-zone-super-kokoks | 201 no 500 | http=201 zid=zone-4a065869b8e59d89 {     "id": "zone-4a065869b8e59d89",     "org_id": "tenant-kokoks-003",     "name": "e2e-rt1f-1796805314-zone",     "capacity": 8,     "created_at": "2026-12-09 16:3 | PASS |  |
| admin.create-table-super-kokoks | 201 no 500 | http=201 {     "id": "tbl-f9a490b13d07edfb",     "org_id": "tenant-kokoks-003",     "zone_id": "zone-4a065869b8e59d89",     "label": "e2e-rt1f-1796805314-tbl",     "capacity": 4,     "x_coo | PASS |  |
| admin.create-zone-flat | 201 or clean deny | http=403 {"error":"Forbidden","message":"Floor plan module is not enabled for this restaurant"} | PASS |  |
| throttle.tail | 429 by attempt <=8 | codes=[401, 401, 401] | MINOR |  |

TOTALS: PASS=3 FAIL=3 SKIP=1 NIT=0
