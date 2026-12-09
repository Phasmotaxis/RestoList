# GT1 Wave-2 Regression — E2E Report

Runs: guest/public `2026-12-09T08:40:23Z` (agent=e2e-gt1-1796805565); authed rerun `2026-12-09T08:48:17Z` (agent=e2e-gt1-1796806086) after LoginThrottle IP-block cleared.
BASE=http://localhost:8080

Note: run 2's authed section initially FAILed because concurrent red-team probes exhausted `LoginThrottle` MAX_FAILURES_PER_IP=10 for 172.18.0.1 (HTTP 429 on POST /login). All authed rows below are from the post-throttle rerun (`gt1_authed.py` / `gt1_authed_report.md`) and are marked *(rerun)*.

| Check | Expected | Actual | Status | Severity | Evidence |
|-------|----------|--------|--------|----------|----------|
| search q='kok' | 200 + expected results, no error page | status=200 found=True err=False | PASS | MINOR | dev/e2e/pw/shots/gt1/search_kok.png |
| search q='dostres' | 200 + expected results, no error page | status=200 found=False err=False — name 'Dos Tres'/subdomain 'dos-tres' unmatched: search LIKE has no space/hyphen normalization | FAIL | MINOR | dev/e2e/pw/shots/gt1/search_dostres.png |
| search q='dos tres' | 200 + expected results, no error page | status=200 found=True err=False | PASS | MINOR | dev/e2e/pw/shots/gt1/search_dos_tres.png |
| search q='pandesal' | 200 + expected results, no error page | status=200 found=True err=False | PASS | MINOR | dev/e2e/pw/shots/gt1/search_pandesal.png |
| search q='' | 200 + expected results, no error page | status=200 found=True err=False | PASS | MINOR | dev/e2e/pw/shots/gt1/search_empty.png |
| search q='<script>alert(1)</script>' | 200 + escaped, no error page | status=200 found=True err=False | PASS | MINOR | dev/e2e/pw/shots/gt1/search__script_alert_1_script_.png |
| search q='%' | 200 + LIKE-wildcard abuse safe | status=200 found=True err=False | PASS | MINOR | dev/e2e/pw/shots/gt1/search__.png |
| cuisine chips present | all of All/Inasal/Lutong Ulam/Lechon/Pandesal & Kape/Chicken Wings/Grilled | chips=['All','Cafe','Chicken Wings','Filipino','Grilled','Inasal','Lechon','Lutong Ulam','Pandesal & Kape'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/chips_all.png |
| chip 'Inasal' filter | cuisine param + chip active + grid renders | url=?cuisine=Inasal active=['Inasal'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/chip_Inasal.png |
| chip 'Lutong Ulam' filter | cuisine param + chip active + grid renders | url=?cuisine=Lutong+Ulam active=['Lutong Ulam'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/chip_Lutong_Ulam.png |
| chip 'Lechon' filter | cuisine param + chip active + grid renders | url=?cuisine=Lechon active=['Lechon'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/chip_Lechon.png |
| chip 'Pandesal & Kape' filter | cuisine param + chip active + grid renders | url=?cuisine=Pandesal+%26+Kape active=['Pandesal & Kape'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/chip_Pandesal_Kape.png |
| chip 'Chicken Wings' filter | cuisine param + chip active + grid renders | url=?cuisine=Chicken+Wings active=['Chicken Wings'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/chip_Chicken_Wings.png |
| chip 'Grilled' filter | cuisine param + chip active + grid renders | url=?cuisine=Grilled active=['Grilled'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/chip_Grilled.png |
| restaurant page render (KOKOKS) | 200 + menu items + ₱ prices | status=200 prices=5 sample=['₱220.00','₱250.00','₱90.00'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/rest_kokoks.png |
| availability widget | slot picker wired on page | picker_elems=1 | PASS | MINOR |  |
| booking form fields | restaurant_id/email/party/date-time/submit present | all present (email x2 incl. lookup form) | PASS | MAJOR | dev/e2e/pw/shots/gt1/rest_booking_form.png |
| booking POST redirect | land on HTML /bookings/<token> (was raw JSON 201) | url=/bookings/41439d60177a9ec9e63f442958f171df6a57 html=True | PASS | BLOCKER | dev/e2e/pw/shots/gt1/booking_confirmation.png |
| confirmation shows booking code | token rendered | found=True | PASS | MINOR |  |
| booking cancel via UI | status cancelled | landed /bookings/<token>/cancel, cancelled marker present | PASS | MINOR | dev/e2e/pw/shots/gt1/booking_cancelled.png |
| waitlist join | land on HTML /waitlist/<token>/position (was JSON blob) | url=/waitlist/e2000eee1e697a0ee0d251519186d4f8b5c6/position html=True | PASS | BLOCKER | dev/e2e/pw/shots/gt1/waitlist_position.png |
| waitlist position shown | queue position rendered | marker=True | PASS | MINOR |  |
| waitlist cleanup | left queue | url=/waitlist/<token>/cancel gone=True | PASS | MINOR | dev/e2e/pw/shots/gt1/waitlist_left.png |
| 375px / no h-overflow | scrollWidth <= clientWidth | sw=375 cw=375 (was 379) | PASS | MINOR | dev/e2e/pw/shots/gt1/m375_home.png |
| 375px nav toggle exists | #nav-toggle present | count=1 | PASS | MAJOR |  |
| 375px nav toggle once-per-click | open->closed->open (was double-bound no-op) | after1=True after2=False after3=True | PASS | MAJOR | dev/e2e/pw/shots/gt1/m375_nav.png |
| 375px /discover no h-overflow | scrollWidth <= clientWidth | sw=375 cw=375 (was 379) | PASS | MINOR | dev/e2e/pw/shots/gt1/m375_discover.png |
| app.js count /login | == 1 (was 2) | count=1 | PASS | MAJOR | dev/e2e/pw/shots/gt1/appjs_login.png |
| app.js count / (guest) | == 1 | count=1 | PASS | MAJOR | dev/e2e/pw/shots/gt1/appjs_home.png |
| admin login *(rerun)* | land /admin/dashboard | url=/admin/dashboard | PASS | BLOCKER | dev/e2e/pw/shots/gt1/admin_login.png |
| app.js count /admin/dashboard *(rerun)* | == 1 | count=1 | PASS | MAJOR |  |
| /admin/waitlist *(rerun)* | 200 + entries table (was 500) | status=200 tables=1 err=False | PASS | MAJOR | dev/e2e/pw/shots/gt1/admin_waitlist.png |
| superadmin login *(rerun)* | land /superadmin/dashboard | url=/superadmin/dashboard | PASS | BLOCKER | dev/e2e/pw/shots/gt1/sa_login.png |
| app.js count /superadmin/dashboard *(rerun)* | == 1 | count=1 | PASS | MAJOR |  |
| pending reservation create *(rerun)* | reservation created in hiraya ledger | created=True table=tbl-230e0d40aaedfb1a notes=e2e-gt1-1796806086-pending | PASS | MAJOR | dev/e2e/pw/shots/gt1/pending_created.png |
| pending reservation actions *(rerun)* | Confirm/No-Show/Cancel render (was dead 'Settled') | buttons=['Confirm','No-Show','Cancel'] on pending row | PASS | MAJOR | dev/e2e/pw/shots/gt1/pending_actions.png |
| pending reservation cancel *(rerun)* | cancelled via UI | redirected to /admin/reservations | PASS | NIT | dev/e2e/pw/shots/gt1/pending_cancelled.png |
| superadmin KPIs *(rerun)* | stat numbers non-zero/plausible (were all 0) | values=['14','3','191','841'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/sa_dashboard.png |
| org edit target *(rerun)* | e2e org row exists | org=e2e-gt1-1796805182-upd | PASS | MAJOR |  |
| org update submit *(rerun)* | redirect to org list, not JSON (was 422 'All fields required') | POST 302 -> /superadmin/organizations | PASS | BLOCKER | dev/e2e/pw/shots/gt1/org_updated.png |
| org update persisted *(rerun)* | name + is_active saved (both were broken/ignored) | name=e2e-gt1-1796806086-upd is_active=True persisted | PASS | BLOCKER | dev/e2e/pw/shots/gt1/org_persisted.png |

**TOTALS: PASS=40 FAIL=1 SKIP=0**

## Findings

- **FAIL (MINOR) — `?q=dostres` returns 0 results.** `DiscoveryController::index` does a literal `LIKE '%q%'` on `name`/`subdomain`; 'Dos Tres' (name, has space) and 'dos-tres' (subdomain, has hyphen) both fail to match 'dostres'. No space/hyphen normalization. `?q=dos tres` and `?q=kok`/`pandesal` work; the original HTTP 500 is fixed.
- **FIXED & VERIFIED:** discover search 500, all cuisine chips incl. `Pandesal & Kape` entity fix, booking POST → HTML `/bookings/:token`, waitlist join → HTML position page, mobile nav single-toggle, duplicate `app.js` (guest+admin+superadmin dashboards all count=1), superadmin org edit (subdomain hidden field + is_active checkbox now submit & persist; POST 302 redirect), superadmin KPIs non-zero, `/admin/waitlist` 200, pending reservation Confirm/No-Show/Cancel buttons render, 375px horizontal overflow gone (sw=375=cw).
- **NIT (by design):** cuisine chips are derived from the *current filtered* result set — after filtering to one cuisine, other cuisine chips disappear until /discover is reloaded. Each chip verified independently from a fresh /discover.
- **Environment note:** `LoginThrottle` (MAX_FAILURES_PER_IP=10 / 15min) blocked all logins mid-run due to concurrent red-team auth-abuse probes from the same gateway IP; authed checks were rerun after the window cleared. Not an app bug.

## Cleanup
- Booking `41439d60177a9ec9e63f442958f171df6a57` cancelled via UI; waitlist entry `e2000eee…` left queue; pending reservation `e2e-gt1-1796806086-pending` cancelled via admin UI.
- Org renamed to `e2e-gt1-1796806086-upd`, is_active toggled back ON (e2e org only; no non-e2e data touched).
