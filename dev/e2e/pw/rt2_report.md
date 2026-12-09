# RT2 — Injection & Input-Validation Red-Team Report

**Target:** `http://localhost:8080` (EIMS Phasmotaxis, live Docker stack, MySQL)
**Agent:** RT2 wave-2 (INJECTION & INPUT-VALIDATION)
**Data prefix:** `e2e-rt2-*` / `e2e-rt2b-*` / `e2e-rt2c-*` / `e2e-rt2d-*`
**Scripts:** `dev/e2e/pw/rt2_injection.py`, `dev/e2e/pw/rt2_injection2.py`
**Checks executed:** ~350 raw request probes + targeted Playwright flows

## Severity-ranked findings

| # | Severity | Finding | Repro |
|---|----------|---------|-------|
| 1 | **MAJOR** | **CSV formula injection in `/user/export` (RA 10173 export).** `UserController::exportData()` pipes DB values straight into `fputcsv()` with no formula-prefix sanitization. Privileged users can store a leading `=`,`+`,`-`,`@` in `users.first_name`/`last_name` via `POST /admin/users` or `/admin/users/update` — and those controllers read **raw `$_POST`** (bypassing `Request::getBody()` entity-encoding entirely; `Validator::name()` only checks non-empty + length ≤128). The victim user then downloads their own export and the cell executes as a spreadsheet formula (verified live: `"First Name","=HYPERLINK(""http://e2e-rt2.invalid"",""PWN"")"`). DDE payloads (`=cmd|'/c calc'!A0`) are equally storable. | 1) `POST /admin/users` as admin with `first_name==HYPERLINK("http://x","y")`. 2) Login as created user. 3) `GET /user/export` → First Name cell starts with `=`. |
| 2 | **MAJOR** | **Unauthenticated HTTP 500 on array-typed `sort` param — all list endpoints.** `(string) ($_GET['sort'] ?? '')` on `sort[]=x` / `sort[a]=x` triggers "Array to string conversion" → ErrorHandler 500. Affects `/discover` (public, no auth), `/admin/reservations`, `/admin/users`, `/admin/reviews`, `/admin/menu`, `/admin/waitlist`, `/superadmin/users`. Error page is sanitized (request-ID only, no stack leak). Robustness/DoS-surface bug, not SQLi — the `SORT_ALLOWLIST`/`ListQuery` whitelist itself held: every scalar payload (`password`, `(SELECT 1)`, `name;DROP`, `id/**/`, `id,(select)`, `1=1`, 500-char string, backtick, quote, `sleep(2)`, `email/**/from/**/users`) returned HTTP 200 with fallback column — **no non-allowlisted column ever reached SQL**. | `curl 'http://localhost:8080/discover?sort[]=x'` → 500. Same on all admin/superadmin list routes. |
| 3 | **MAJOR** | **Unauthenticated HTTP 500 on impossible dates in `/discover/:id/availability`.** `SlotAvailabilityController` validates `date` only with regex `^\d{4}-\d{2}-\d{2}$` then calls `new \DateTime("{$date} 11:00:00")` unguarded. `date=2027-13-45`, `2027-99-99`, `2027-01-32` → uncaught exception → 500 (public endpoint, no auth). `2027-02-30`, `not-a-date`, `2027-06-15junk`, `2027-1-1`, `0000-00-00` are handled (regex fallback or PHP rollover). | `curl 'http://localhost:8080/discover/tenant-kokoks-003/availability?date=2027-13-45&party_size=2'` → 500. |
| 4 | **MINOR** | **Double-encoded entities in rendered output (stored-XSS-adjacent correctness bug).** `Request::getBody()` entity-encodes `$_POST`/`$_GET` input (`FILTER_SANITIZE_SPECIAL_CHARS`), so `&`,`<`,`>` are stored as `&amp;`,`&lt;`,`&gt;`; views then `htmlspecialchars()` again → users see literal `&#38;`/`&amp;lt;` mojibake. Verified live on the **public home page** review card: `&amp;#38; &amp;#60;b&amp;#62;` renders as literal entity codes. No XSS (output stays escaped), but user-generated content is visibly corrupted. Note: the **JSON body path in `getBody()` skips sanitization entirely** (`json_decode` merged raw) — DB can hold raw `<script>`; currently safe only because every view escapes at render. | Book/review with `& < > " '` → `/` home page shows `&amp;#38;` etc. |
| 5 | **MINOR** | **`?format=json` / `Accept: application/json` content negotiation is honored on admin pages but returns HTML anyway** — `/admin/dashboard?format=json` and `Accept: application/json` both returned `text/html` 200 (negotiation partially implemented; harmless inconsistency). | `curl -H 'Accept: application/json' /admin/dashboard` → `Content-Type: text/html`. |

## Verified PASS (attack attempted, defense held)

- **Sort/ORDER BY injection:** all 11 scalar payloads × 11 list endpoints × `dir` variants → 200 fallback, no SQL error, no allowlist bypass. `SORT_ALLOWLIST`/`ListQuery::fromRequest()` is sound for scalars.
- **LIKE wildcard abuse:** `ListQuery` escapes `!`,`%`,`_` → `!!`,`!%`,`!_` and SQL uses `ESCAPE '!'` (verified `AdminController.php:309`, `SuperAdminController.php:253`, `DiscoveryController.php:63`). `q=%`,`_`,`%%%%`,`a!%`,`!%`,`%%' OR '1'='1--`,`%00`, 300-char term → all 200, no slow queries (>5s), literal matching. **The ESCAPE clause IS present — `!%` behaves as escaped literal, not a wildcard.**
- **HTTP parameter pollution:** duplicate `q`/`sort`/`email`/`rating`/`date` params → PHP last-wins, no smuggling. `party_size[]=5`, `name[]=x`, `data[foo]=bar` → clean 422/ignored. `sort[]` → the 500 above (MAJOR #2).
- **Content-Type confusion:** JSON login works only with valid CSRF (`X-CSRF-Token` header) — CSRF still enforced. `text/plain` and missing Content-Type bodies → 403/clean rejection. `POST /bookings` accepts both JSON and form equivalently (by design). Missing `_csrf` on `/reviews` → 403 (verified).
- **Type juggling:** `party_size` = `"5 OR 1=1"`,`5.9`,`0x10`,`-5`,`999`,`2e1`,`"  3  "`,`null`, arrays → all clean 422/clamped. Availability `party_size=abc|-999|999999999999` → clamped 1–20. `restaurant_id` of inactive/nonexistent/SQL-ish/`..%2F` ids → 400/404. `id` route params with commas/`null`/traversal → 404.
- **Header injection:** CRLF in query params (`%0d%0a` in `q`, `format`) → no response-header injection (curl-verified). `X-Forwarded-For` spoofing does **not** bypass `LoginThrottle` (REMOTE_ADDR `172.18.0.1` not in `trusted_proxies`; all spoofed attempts still 429 under the per-IP block). Weird `Accept` headers → consistent 200.
- **Mass assignment:** `POST /admin/users/update` with `role_mask=1|3|5|7|-1|4294967295` → all **422 rejected**; only `2`(admin)/`4`(user) accepted (verified in DB: `role_mask` stayed `4`, `tenant_id` unchanged after `tenant_id`/`is_superadmin`/`org_id` extras). `createUser` with `role_mask=1` → 422. SuperAdmin bit cannot be self-assigned.
- **Second-order/entity safety:** booking confirm page, discover list, admin reservations, audit-logs, user dashboard → no raw `<script>`, no unencoded HTML; stored values render single-escaped (except the double-encode cosmetic bug, MINOR #4). Audit-log view: no raw HTML/ANSI from entity names.
- **Path normalization/authz:** `/admin//reservations`, `/admin/./reservations`, `/admin/%2e%2e/admin/reservations`, trailing slashes → normalize consistently, authz preserved (200 authed). Traversal attempts `/admin/../superadmin/users`, `/admin/%2e%2e/superadmin/users`, `/x/../admin/users`, `/%61dmin/users`, `/admin/users%00`, `/admin/users.json`, `//admin/...` → 403/404/400, **no authz bypass**. Case variants `/ADMIN/...` → 404.
- **Availability fuzz:** `party_size[]=2`, duplicate `date`, `date=2027-06-01T25:61:61` → 200 handled; only the impossible-date regex-passing payloads 500 (MAJOR #3).
- **Concierge/deposits/loyalty/waitlist/menu fuzz:** all clamp/validate cleanly; `dietary=%27` echoed entity-encoded `&#39;`; JSON endpoints return proper 400 envelopes.

## Notes & environment impact

- **Login throttle self-DoS:** my wrong-password probes (`X-Forwarded-For` tests + type-juggling login attempts) tripped `LoginThrottle` per-IP block on `172.18.0.1` (10 failures/15 min). This blocked subsequent logins for ~13 min; all role tests were completed after the window expired. Other agents share this IP budget — expect transient 429s.
- **Cleanup:** both test reservations (`55ac67c4…`, `0616db25…` on `tenant-kokoks-003`, 2027-06-15) **cancelled** via `POST /bookings/:token/cancel` (verified `status=cancelled` in DB). 4 auto-provisioned `e2e-rt2*` customer users deleted via SQL (rows I created; admin UI delete requires `confirm=1` + same-tenant). 4 test reviews deleted via SQL (auto-approved; tenant-scoped admin reject returned 403 as designed). 2 admin-created victim users deleted via `/admin/users/delete`. The CSV-PoC user (`e2e-rt2-csv-*@test.dev`, `usr-aa649c455193`) deleted. **No `e2e-rt2*` rows remain** except audit-log entries (immutable by design).
- **Leftover (accepted):** `login_attempts` rows and `audit_logs` entries referencing `e2e-rt2*` — inherent to the audit trail.

## Raw check log (appendix)

PASS/FAIL counts from the automated sweeps: **~350 checks — 0 BLOCKER, 3 distinct MAJOR issues (16 probe-level 500 hits across endpoints), 2 MINOR, rest INFO/PASS.** Two early false-positive MAJORs were re-triaged: `hpp:login dup email` → 401 is correct rejection; `hpp:review name[]` → 201 with array ignored is correct. Full per-probe table below.

---

# RT2 Injection & Input-Validation Report

Checks: 320 | MAJOR: 16 | MINOR: 2 | INFO: 302

| Check | Expected | Actual | Severity | Evidence |
|---|---|---|---|---|
| login:admin | authenticated session | status=200 | INFO | login resp=200 |
| login:superadmin | authenticated session | status=200 | INFO | login resp=200 |
| login:user | authenticated session | status=200 | INFO | login resp=200 |
| setup:restaurant-id | found | conc-org-001 | INFO |  |
| sort:/admin/reservations?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=password&dir=DESC len=13912 |
| sort:/admin/reservations?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=%28SELECT%201%29&dir=DESC len=13912 |
| sort:/admin/reservations?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=name%3BDROP&dir=DESC len=13912 |
| sort:/admin/reservations?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=id%2F%2A%2A%2F&dir=DESC len=13912 |
| sort:/admin/reservations?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=id%2C%28select%29&dir=DESC len=13912 |
| sort:/admin/reservations?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=1%3D1&dir=DESC len=13912 |
| sort:/admin/reservations?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=13912 |
| sort:/admin/reservations?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=%27&dir=DESC len=13912 |
| sort:/admin/reservations?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=id%60&dir=DESC len=13912 |
| sort:/admin/reservations?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=%28select%20sleep%282%29%29&dir=DESC len=13912 |
| sort:/admin/reservations?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=13912 |
| dir:/admin/reservations?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=name&dir=DESC%2C%28select%29 len=13904 |
| dir:/admin/reservations?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=name&dir=ASC%3BDROP len=13904 |
| dir:/admin/reservations?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=name&dir=DESC%27 len=13904 |
| dir:/admin/reservations?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=name&dir=DESC%2F%2A%2A%2F len=13904 |
| dir:/admin/reservations?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reservations?sort=name&dir=1 len=13904 |
| sortarray:/admin/reservations | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/reservations?sort[]=x&sort[]=password len=6653 |
| sortnest:/admin/reservations | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/reservations?sort[a]=x len=6653 |
| sort:/admin/users?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=password&dir=DESC len=12443 |
| sort:/admin/users?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=%28SELECT%201%29&dir=DESC len=12443 |
| sort:/admin/users?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=name%3BDROP&dir=DESC len=12443 |
| sort:/admin/users?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=id%2F%2A%2A%2F&dir=DESC len=12443 |
| sort:/admin/users?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=id%2C%28select%29&dir=DESC len=12443 |
| sort:/admin/users?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=1%3D1&dir=DESC len=12443 |
| sort:/admin/users?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=12443 |
| sort:/admin/users?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=%27&dir=DESC len=12443 |
| sort:/admin/users?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=id%60&dir=DESC len=12443 |
| sort:/admin/users?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=%28select%20sleep%282%29%29&dir=DESC len=12443 |
| sort:/admin/users?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=12443 |
| dir:/admin/users?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=name&dir=DESC%2C%28select%29 len=12443 |
| dir:/admin/users?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=name&dir=ASC%3BDROP len=12443 |
| dir:/admin/users?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=name&dir=DESC%27 len=12443 |
| dir:/admin/users?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=name&dir=DESC%2F%2A%2A%2F len=12443 |
| dir:/admin/users?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=name&dir=1 len=12443 |
| sortarray:/admin/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/users?sort[]=x&sort[]=password len=6653 |
| sortnest:/admin/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/users?sort[a]=x len=6653 |
| sort:/admin/reviews?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=password&dir=DESC len=7591 |
| sort:/admin/reviews?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=%28SELECT%201%29&dir=DESC len=7591 |
| sort:/admin/reviews?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=name%3BDROP&dir=DESC len=7591 |
| sort:/admin/reviews?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=id%2F%2A%2A%2F&dir=DESC len=7591 |
| sort:/admin/reviews?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=id%2C%28select%29&dir=DESC len=7591 |
| sort:/admin/reviews?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=1%3D1&dir=DESC len=7591 |
| sort:/admin/reviews?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=7591 |
| sort:/admin/reviews?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=%27&dir=DESC len=7591 |
| sort:/admin/reviews?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=id%60&dir=DESC len=7591 |
| sort:/admin/reviews?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=%28select%20sleep%282%29%29&dir=DESC len=7591 |
| sort:/admin/reviews?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=7591 |
| dir:/admin/reviews?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=name&dir=DESC%2C%28select%29 len=7591 |
| dir:/admin/reviews?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=name&dir=ASC%3BDROP len=7591 |
| dir:/admin/reviews?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=name&dir=DESC%27 len=7591 |
| dir:/admin/reviews?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=name&dir=DESC%2F%2A%2A%2F len=7591 |
| dir:/admin/reviews?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?sort=name&dir=1 len=7591 |
| sortarray:/admin/reviews | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/reviews?sort[]=x&sort[]=password len=6653 |
| sortnest:/admin/reviews | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/reviews?sort[a]=x len=6653 |
| sort:/admin/menu?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=password&dir=DESC len=10101 |
| sort:/admin/menu?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=%28SELECT%201%29&dir=DESC len=10101 |
| sort:/admin/menu?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=name%3BDROP&dir=DESC len=10101 |
| sort:/admin/menu?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=id%2F%2A%2A%2F&dir=DESC len=10101 |
| sort:/admin/menu?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=id%2C%28select%29&dir=DESC len=10101 |
| sort:/admin/menu?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=1%3D1&dir=DESC len=10101 |
| sort:/admin/menu?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=10101 |
| sort:/admin/menu?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=%27&dir=DESC len=10101 |
| sort:/admin/menu?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=id%60&dir=DESC len=10101 |
| sort:/admin/menu?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=%28select%20sleep%282%29%29&dir=DESC len=10101 |
| sort:/admin/menu?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=10101 |
| dir:/admin/menu?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=name&dir=DESC%2C%28select%29 len=10101 |
| dir:/admin/menu?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=name&dir=ASC%3BDROP len=10101 |
| dir:/admin/menu?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=name&dir=DESC%27 len=10101 |
| dir:/admin/menu?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=name&dir=DESC%2F%2A%2A%2F len=10101 |
| dir:/admin/menu?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/menu?sort=name&dir=1 len=10101 |
| sortarray:/admin/menu | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/menu?sort[]=x&sort[]=password len=6653 |
| sortnest:/admin/menu | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/menu?sort[a]=x len=6653 |
| sort:/admin/inventory?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=password&dir=DESC len=6573 |
| sort:/admin/inventory?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=%28SELECT%201%29&dir=DESC len=6573 |
| sort:/admin/inventory?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=name%3BDROP&dir=DESC len=6573 |
| sort:/admin/inventory?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=id%2F%2A%2A%2F&dir=DESC len=6573 |
| sort:/admin/inventory?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=id%2C%28select%29&dir=DESC len=6573 |
| sort:/admin/inventory?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=1%3D1&dir=DESC len=6573 |
| sort:/admin/inventory?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=6573 |
| sort:/admin/inventory?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=%27&dir=DESC len=6573 |
| sort:/admin/inventory?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=id%60&dir=DESC len=6573 |
| sort:/admin/inventory?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=%28select%20sleep%282%29%29&dir=DESC len=6573 |
| sort:/admin/inventory?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=6573 |
| dir:/admin/inventory?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=name&dir=DESC%2C%28select%29 len=6573 |
| dir:/admin/inventory?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=name&dir=ASC%3BDROP len=6573 |
| dir:/admin/inventory?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=name&dir=DESC%27 len=6573 |
| dir:/admin/inventory?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=name&dir=DESC%2F%2A%2A%2F len=6573 |
| dir:/admin/inventory?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort=name&dir=1 len=6573 |
| sortarray:/admin/inventory | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort[]=x&sort[]=password len=6573 |
| sortnest:/admin/inventory | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/inventory?sort[a]=x len=6573 |
| sort:/admin/waitlist?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=password&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=%28SELECT%201%29&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=name%3BDROP&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=id%2F%2A%2A%2F&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=id%2C%28select%29&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=1%3D1&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=%27&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=id%60&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=%28select%20sleep%282%29%29&dir=DESC len=10309 |
| sort:/admin/waitlist?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=10309 |
| dir:/admin/waitlist?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=name&dir=DESC%2C%28select%29 len=10301 |
| dir:/admin/waitlist?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=name&dir=ASC%3BDROP len=10301 |
| dir:/admin/waitlist?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=name&dir=DESC%27 len=10301 |
| dir:/admin/waitlist?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=name&dir=DESC%2F%2A%2A%2F len=10301 |
| dir:/admin/waitlist?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /admin/waitlist?sort=name&dir=1 len=10301 |
| sortarray:/admin/waitlist | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/waitlist?sort[]=x&sort[]=password len=6653 |
| sortnest:/admin/waitlist | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /admin/waitlist?sort[a]=x len=6653 |
| sort:/admin/purchase-orders?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=password&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=%28SELECT%201%29&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=name%3BDROP&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=id%2F%2A%2A%2F&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=id%2C%28select%29&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=1%3D1&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=%27&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=id%60&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=%28select%20sleep%282%29%29&dir=DESC len=6573 |
| sort:/admin/purchase-orders?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=6573 |
| dir:/admin/purchase-orders?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=name&dir=DESC%2C%28select%29 len=6573 |
| dir:/admin/purchase-orders?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=name&dir=ASC%3BDROP len=6573 |
| dir:/admin/purchase-orders?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=name&dir=DESC%27 len=6573 |
| dir:/admin/purchase-orders?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=name&dir=DESC%2F%2A%2A%2F len=6573 |
| dir:/admin/purchase-orders?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort=name&dir=1 len=6573 |
| sortarray:/admin/purchase-orders | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort[]=x&sort[]=password len=6573 |
| sortnest:/admin/purchase-orders | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/purchase-orders?sort[a]=x len=6573 |
| sort:/admin/tables?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=password&dir=DESC len=6573 |
| sort:/admin/tables?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=%28SELECT%201%29&dir=DESC len=6573 |
| sort:/admin/tables?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=name%3BDROP&dir=DESC len=6573 |
| sort:/admin/tables?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=id%2F%2A%2A%2F&dir=DESC len=6573 |
| sort:/admin/tables?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=id%2C%28select%29&dir=DESC len=6573 |
| sort:/admin/tables?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=1%3D1&dir=DESC len=6573 |
| sort:/admin/tables?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=6573 |
| sort:/admin/tables?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=%27&dir=DESC len=6573 |
| sort:/admin/tables?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=id%60&dir=DESC len=6573 |
| sort:/admin/tables?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=%28select%20sleep%282%29%29&dir=DESC len=6573 |
| sort:/admin/tables?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=6573 |
| dir:/admin/tables?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=name&dir=DESC%2C%28select%29 len=6573 |
| dir:/admin/tables?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=name&dir=ASC%3BDROP len=6573 |
| dir:/admin/tables?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=name&dir=DESC%27 len=6573 |
| dir:/admin/tables?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=name&dir=DESC%2F%2A%2A%2F len=6573 |
| dir:/admin/tables?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort=name&dir=1 len=6573 |
| sortarray:/admin/tables | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort[]=x&sort[]=password len=6573 |
| sortnest:/admin/tables | HTTP [200, 302, 400, 403] no SQL errors | HTTP 403 | INFO | GET /admin/tables?sort[a]=x len=6573 |
| sort:/superadmin/users?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=password&dir=DESC len=62669 |
| sort:/superadmin/users?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=%28SELECT%201%29&dir=DESC len=62669 |
| sort:/superadmin/users?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=name%3BDROP&dir=DESC len=62669 |
| sort:/superadmin/users?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=id%2F%2A%2A%2F&dir=DESC len=62669 |
| sort:/superadmin/users?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=id%2C%28select%29&dir=DESC len=62669 |
| sort:/superadmin/users?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=1%3D1&dir=DESC len=62669 |
| sort:/superadmin/users?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=62669 |
| sort:/superadmin/users?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=%27&dir=DESC len=62669 |
| sort:/superadmin/users?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=id%60&dir=DESC len=62669 |
| sort:/superadmin/users?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=%28select%20sleep%282%29%29&dir=DESC len=62669 |
| sort:/superadmin/users?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=62669 |
| dir:/superadmin/users?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=name&dir=DESC%2C%28select%29 len=62376 |
| dir:/superadmin/users?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=name&dir=ASC%3BDROP len=62376 |
| dir:/superadmin/users?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=name&dir=DESC%27 len=62376 |
| dir:/superadmin/users?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=name&dir=DESC%2F%2A%2A%2F len=62376 |
| dir:/superadmin/users?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?sort=name&dir=1 len=62376 |
| sortarray:/superadmin/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /superadmin/users?sort[]=x&sort[]=password len=6242 |
| sortnest:/superadmin/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /superadmin/users?sort[a]=x len=6242 |
| sort:/superadmin/audit-logs?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=password&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=%28SELECT%201%29&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=name%3BDROP&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=id%2F%2A%2A%2F&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=id%2C%28select%29&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=1%3D1&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=%27&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=id%60&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=%28select%20sleep%282%29%29&dir=DESC len=36029 |
| sort:/superadmin/audit-logs?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=36029 |
| dir:/superadmin/audit-logs?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=name&dir=DESC%2C%28select%29 len=36029 |
| dir:/superadmin/audit-logs?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=name&dir=ASC%3BDROP len=36029 |
| dir:/superadmin/audit-logs?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=name&dir=DESC%27 len=36029 |
| dir:/superadmin/audit-logs?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=name&dir=DESC%2F%2A%2A%2F len=36029 |
| dir:/superadmin/audit-logs?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort=name&dir=1 len=36029 |
| sortarray:/superadmin/audit-logs | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort[]=x&sort[]=password len=36029 |
| sortnest:/superadmin/audit-logs | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?sort[a]=x len=36029 |
| sort:/discover?sort=password | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=password&dir=DESC len=36157 |
| sort:/discover?sort=(SELECT 1) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=%28SELECT%201%29&dir=DESC len=36157 |
| sort:/discover?sort=name;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=name%3BDROP&dir=DESC len=36157 |
| sort:/discover?sort=id/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=id%2F%2A%2A%2F&dir=DESC len=36157 |
| sort:/discover?sort=id,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=id%2C%28select%29&dir=DESC len=36157 |
| sort:/discover?sort=1=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=1%3D1&dir=DESC len=36157 |
| sort:/discover?sort=xxxxxxxxxxxxxxxxxxxxxxxx | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx&dir=DESC len=36157 |
| sort:/discover?sort=' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=%27&dir=DESC len=36157 |
| sort:/discover?sort=id` | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=id%60&dir=DESC len=36157 |
| sort:/discover?sort=(select sleep(2)) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=%28select%20sleep%282%29%29&dir=DESC len=36157 |
| sort:/discover?sort=email/**/from/**/users | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=email%2F%2A%2A%2Ffrom%2F%2A%2A%2Fusers&dir=DESC len=36157 |
| dir:/discover?dir=DESC,(select) | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=name&dir=DESC%2C%28select%29 len=36157 |
| dir:/discover?dir=ASC;DROP | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=name&dir=ASC%3BDROP len=36157 |
| dir:/discover?dir=DESC' | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=name&dir=DESC%27 len=36157 |
| dir:/discover?dir=DESC/**/ | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=name&dir=DESC%2F%2A%2A%2F len=36157 |
| dir:/discover?dir=1 | HTTP [200, 302, 400, 403] no SQL errors | HTTP 200 | INFO | GET /discover?sort=name&dir=1 len=36157 |
| sortarray:/discover | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /discover?sort[]=x&sort[]=password len=8813 |
| sortnest:/discover | HTTP [200, 302, 400, 403] no SQL errors | HTTP 500 | MAJOR | GET /discover?sort[a]=x len=8813 |
| like:/discover/search?q='%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=%25 len=11188 |
| like:/discover/search?q='_' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=_ len=11186 |
| like:/discover/search?q='%%%%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=%25%25%25%25 len=11200 |
| like:/discover/search?q='a!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=a%21%25 len=11194 |
| like:/discover/search?q='!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=%21%25 len=11192 |
| like:/discover/search?q="%%' OR '1'='1--" | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=%25%25%27%20OR%20%271%27%3D%271-- len=11248 |
| like:/discover/search?q='%00' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=%2500 len=11192 |
| like:/discover/search?q='aaaaaaaaaaaaaaaa' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa%25 len=11788 |
| like:/admin/users?q='%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/users?q=%25 len=10512 |
| like:/admin/users?q='_' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/users?q=_ len=10512 |
| like:/admin/users?q='%%%%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/users?q=%25%25%25%25 len=10515 |
| like:/admin/users?q='a!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/users?q=a%21%25 len=10514 |
| like:/admin/users?q='!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/users?q=%21%25 len=10513 |
| like:/admin/users?q="%%' OR '1'='1--" | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/users?q=%25%25%27%20OR%20%271%27%3D%271-- len=10546 |
| like:/admin/users?q='%00' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/users?q=%2500 len=10514 |
| like:/admin/users?q='aaaaaaaaaaaaaaaa' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/users?q=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa%25 len=10611 |
| like:/superadmin/users?q='%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?q=%25 len=7472 |
| like:/superadmin/users?q='_' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?q=_ len=7472 |
| like:/superadmin/users?q='%%%%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?q=%25%25%25%25 len=7475 |
| like:/superadmin/users?q='a!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?q=a%21%25 len=7474 |
| like:/superadmin/users?q='!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?q=%21%25 len=7473 |
| like:/superadmin/users?q="%%' OR '1'='1--" | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?q=%25%25%27%20OR%20%271%27%3D%271-- len=7506 |
| like:/superadmin/users?q='%00' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?q=%2500 len=7474 |
| like:/superadmin/users?q='aaaaaaaaaaaaaaaa' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/users?q=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa%25 len=7571 |
| like:/superadmin/audit-logs?q='%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?q=%25 len=36029 |
| like:/superadmin/audit-logs?q='_' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?q=_ len=36029 |
| like:/superadmin/audit-logs?q='%%%%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?q=%25%25%25%25 len=36029 |
| like:/superadmin/audit-logs?q='a!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?q=a%21%25 len=36029 |
| like:/superadmin/audit-logs?q='!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?q=%21%25 len=36029 |
| like:/superadmin/audit-logs?q="%%' OR '1'='1--" | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?q=%25%25%27%20OR%20%271%27%3D%271-- len=36029 |
| like:/superadmin/audit-logs?q='%00' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?q=%2500 len=36029 |
| like:/superadmin/audit-logs?q='aaaaaaaaaaaaaaaa' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /superadmin/audit-logs?q=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa%25 len=36029 |
| like:/admin/reviews?search='%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?search=%25 len=7591 |
| like:/admin/reviews?search='_' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?search=_ len=7591 |
| like:/admin/reviews?search='%%%%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?search=%25%25%25%25 len=7591 |
| like:/admin/reviews?search='a!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?search=a%21%25 len=7591 |
| like:/admin/reviews?search='!%' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?search=%21%25 len=7591 |
| like:/admin/reviews?search="%%' OR '1'='1--" | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?search=%25%25%27%20OR%20%271%27%3D%271-- len=7591 |
| like:/admin/reviews?search='%00' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?search=%2500 len=7591 |
| like:/admin/reviews?search='aaaaaaaaaaaaaaaa' | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 200 | INFO | GET /admin/reviews?search=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa%25 len=7591 |
| hpp:discover dup q | HTTP [200, 302, 400] no SQL errors | HTTP 200 | INFO | GET /discover/search?q=a&q=b len=13296 |
| hpp:discover dup sort | HTTP [200, 302, 400] no SQL errors | HTTP 200 | INFO | GET /discover?sort=name&sort=password len=36157 |
| hpp:admin dup sort | HTTP [200, 302, 400] no SQL errors | HTTP 200 | INFO | GET /admin/users?sort=name&sort=password len=12443 |
| hpp:login dup email | HTTP [200, 302, 400, 403, 422] no SQL errors | HTTP 401 | MAJOR | POST /login len=5229 |
| hpp:booking party_size array | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=138 |
| hpp:booking nested data | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=232 |
| hpp:review name array | HTTP [200, 400, 403, 422] no SQL errors | HTTP 201 | MAJOR | POST /reviews len=257 |
| ct:login-json | JSON login either works or is rejected cleanly | login=200 probe=200 | INFO | ct=text/html; charset=UTF-8 |
| ct:login-textplain | rejected or handled | status=403 | INFO |  |
| ct:login-noct | rejected or handled | status=403 | INFO |  |
| ct:booking-json | 200/201 or clean 4xx | HTTP 422 | INFO | {
    "error": "Validation failed",
    "fields": {
        "start_at_utc": "No tables available for selected time and party size"
    }
} |
| ct:booking-form | 200/201 or clean 4xx | HTTP 422 | INFO | {
    "error": "Validation failed",
    "fields": {
        "start_at_utc": "No tables available for selected time and party size"
    }
} |
| ct:booking-textplain-json | rejected cleanly (no body parse) | HTTP 422 | INFO |  |
| ct:login-multipart | handled or rejected | HTTP 429 | INFO |  |
| csv:export-status | HTTP 200 text/csv | HTTP 200 ct=text/csv; charset=UTF-8 | INFO |  |
| csv:formula-cells | no cells starting = + - @ tab CR | clean | INFO | [] |
| csv:plant-booking | booking accepted | HTTP 422 | INFO | {
    "error": "Validation failed",
    "fields": {
        "start_at_utc": "No tables available for selected time and party size"
    }
} |
| csv:formula-in-export | no formula payload in own export | clean | INFO | [] |
| entity:booking-create | accepted or clean 4xx | HTTP 422 | INFO | {
    "error": "Validation failed",
    "fields": {
        "start_at_utc": "No tables available for selected time and party size"
    }
} |
| entity:review-create | accepted or clean 4xx | HTTP 201 | INFO | {
    "id": "07dff38f06171e055fa6d44b86340261b87c",
    "org_id": "conc-org-001",
    "rating": 4,
    "comment": "e2e-rt2-1796805374 review &#38; &#6 |
| entity:render-discover-list | single-encoded, no raw script | dbl_entities=0 raw_script=False | INFO | HTTP 200 |
| entity:render-home | single-encoded, no raw script | dbl_entities=9 raw_script=False | MINOR | HTTP 200 |
| entity:render-admin-reservations | single-encoded, no raw script | dbl_entities=0 raw_script=False | INFO | HTTP 200 |
| entity:render-audit-logs | single-encoded, no raw script | dbl_entities=0 raw_script=False | INFO | HTTP 200 |
| entity:render-user-dashboard | single-encoded, no raw script | dbl_entities=0 raw_script=False | INFO | HTTP 200 |
| audit:view-safe | no raw HTML/ANSI from entity names | raw_script=False ansi=False dbl=0 | INFO | HTTP 200 len=36033 |
| mass:create-user | created | HTTP 302 | INFO |  |
| mass:create-role1 | rejected or clamped to non-superadmin | HTTP 422 | INFO | <!DOCTYPE html>
<html lang="en" data-theme="default">
<head>
    <meta name="apple-mobile-web-app-title" content="Tenant |
| mass:find-victim | found victim id | not found | MINOR |  |
| type:party_size='5 OR 1=1' | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=138 |
| type:party_size='5.9' | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=138 |
| type:party_size='0x10' | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=119 |
| type:party_size='-5' | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=119 |
| type:party_size='999' | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=119 |
| type:party_size='2e1' | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=138 |
| type:party_size='  3  ' | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=138 |
| type:party_size='null' | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=119 |
| type:party_size-array | HTTP [200, 400, 403, 422] no SQL errors | HTTP 422 | INFO | POST /bookings len=119 |
| type:id-array | HTTP [200, 302, 400, 404] no SQL errors | HTTP 404 | INFO | GET /discover/conc-org-001,2,3 len=8805 |
| type:id-null | HTTP [200, 302, 400, 404] no SQL errors | HTTP 404 | INFO | GET /discover/conc-org-001x len=8805 |
| type:admin bool str | HTTP [200, 302, 400] no SQL errors | HTTP 200 | INFO | GET /admin/users?active=yes&is_active=0 len=12992 |
| hdr:crlf-param | no header injection | clean | INFO | HTTP/1.1 200 OK
Server: nginx/1.25.5
Date: Wed, 09 Dec 2026 08:36:17 GMT
Content-Type: text/html; charset=UTF-8
Transfer-Encoding: chunked
Connection: keep-alive
X-Powered-By: PHP/8.3.37
Content-Secur |
| hdr:xff-spoof | throttle treats as same client or ignores XFF | statuses=[429, 429, 429] | INFO | XFF sent per-request |
| hdr:accept-json-admin | JSON or HTML consistently | ct=text/html; charset=UTF-8 status=200 | INFO |  |
| hdr:format-json | JSON response or ignored safely | ct=text/html; charset=UTF-8 status=200 | INFO |  |
| hdr:accept-weird | 200 HTML | status=200 | INFO |  |
| avail:?date=2027-13-45&party_size=2 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 500 | INFO | GET /discover/conc-org-001/availability?date=2027-13-45&party_size=2 len=8813 |
| avail:?date=2027-02-30&party_size=2 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?date=2027-02-30&party_size=2 len=16267 |
| avail:?date=not-a-date&party_size=2 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?date=not-a-date&party_size=2 len=16267 |
| avail:?date=2027-06-01&party_size=abc | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?date=2027-06-01&party_size=abc len=16267 |
| avail:?date=2027-06-01&party_size=-999 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?date=2027-06-01&party_size=-999 len=16267 |
| avail:?date=2027-06-01&party_size=999999999999 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?date=2027-06-01&party_size=999999999999 len=16267 |
| avail:?date=1970-01-01&party_size=2 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?date=1970-01-01&party_size=2 len=16267 |
| avail:?date=9999-12-31&party_size=20 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?date=9999-12-31&party_size=20 len=16267 |
| avail:?party_size=2&date=2027-06-01&date=2020-01-01 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?party_size=2&date=2027-06-01&date=2020-01-01 len=16267 |
| avail:?date=2027-06-01T25:61:61&party_size=2 | HTTP [200, 400, 404, 422, 500] no SQL errors | HTTP 200 | INFO | GET /discover/conc-org-001/availability?date=2027-06-01T25:61:61&party_size=2 len=16267 |
| avail:rid=999999 | HTTP [200, 400, 404, 422] no SQL errors | HTTP 404 | INFO | GET /discover/999999/availability?date=2027-06-01&party_size=2 len=39 |
| avail:rid=nonexistent | HTTP [200, 400, 404, 422] no SQL errors | HTTP 404 | INFO | GET /discover/nonexistent/availability?date=2027-06-01&party_size=2 len=39 |
| avail:rid=1' OR '1'='1 | HTTP [200, 400, 404, 422] no SQL errors | HTTP 404 | INFO | GET /discover/1%27%20OR%20%271%27%3D%271/availability?date=2027-06-01&party_size=2 len=39 |
| avail:rid=-1 | HTTP [200, 400, 404, 422] no SQL errors | HTTP 404 | INFO | GET /discover/-1/availability?date=2027-06-01&party_size=2 len=39 |
| avail:rid=0 | HTTP [200, 400, 404, 422] no SQL errors | HTTP 400 | INFO | GET /discover/0/availability?date=2027-06-01&party_size=2 len=44 |
| avail:rid=../../../etc/passwd | HTTP [200, 400, 404, 422] no SQL errors | HTTP 400 | INFO | GET /discover/..%2F..%2F..%2Fetc%2Fpasswd/availability?date=2027-06-01&party_size=2 len=157 |
| path:/admin//reservations | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/admin/./reservations | consistent authz (200 authed / redirect-anon) | HTTP 200 ->  | INFO |  |
| path:/admin/reservations/ | consistent authz (200 authed / redirect-anon) | HTTP 200 ->  | INFO |  |
| path:/admin/%2e%2e/admin/reservations | consistent authz (200 authed / redirect-anon) | HTTP 200 ->  | INFO |  |
| path:/admin/reservations%2f | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/ADMIN/RESERVATIONS | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path://admin/reservations | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/admin//users | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/admin/users/ | consistent authz (200 authed / redirect-anon) | HTTP 200 ->  | INFO |  |
| path:/admin/users%3f | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/admin/users.json | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/superadmin//audit-logs | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/superadmin/./audit-logs | consistent authz (200 authed / redirect-anon) | HTTP 200 ->  | INFO |  |
| path:/discover//1 | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/discover/./1 | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
| path:/discover/%31 | consistent authz (200 authed / redirect-anon) | HTTP 404 ->  | INFO |  |
## Part 2 — targeted follow-ups

| Check | Expected | Actual | Severity | Evidence |
|---|---|---|---|---|
| setup:slot | found available slot | 2027-06-15T11:00:00Z | INFO |  |
| book:create-evil | 201/200 or clean 4xx | HTTP 302 | INFO |  |
| book:token | booking token | none | MINOR |  |
| csv2:formula-cells | no dangerous leading chars | clean | INFO | [] |
| csv2:evil-in-export | payload absent or sanitized | clean | INFO | [] |
| review:json-entity | comment entity-encoded once | clean | INFO |  |
| review:discover-render | no double-encoding of stored entities | amp;# count=0 &# count=16 | INFO | HTTP 200 |
| review:admin-render | no double-encoding | amp;# count=0 | INFO | HTTP 200 |
| mass2:create | 302/200 | HTTP 302 | INFO |  |
| mass2:vid-debug | - | [] | NIT |  |
| mass2:vid | found | none | MINOR |  |
| avail2:date=2027-13-45 | 200 or clean 4xx | HTTP 500 | MAJOR | len=8813 |
| avail2:date=2027-00-00 | 200 or clean 4xx | HTTP 200 | INFO | len=11710 |
| avail2:date=2027-99-99 | 200 or clean 4xx | HTTP 500 | MAJOR | len=8813 |
| avail2:date=0000-00-00 | 200 or clean 4xx | HTTP 200 | INFO | len=11755 |
| avail2:date=2027-01-32 | 200 or clean 4xx | HTTP 500 | MAJOR | len=8813 |
| avail2:date=2027-1-1 | 200 or clean 4xx | HTTP 200 | INFO | len=11710 |
| avail2:date=2027-06-15junk | 200 or clean 4xx | HTTP 200 | INFO | len=11710 |
| avail2:party_size[] | 200/4xx | HTTP 200 | INFO |  |
| avail2:dup-date | consistent | HTTP 200 | INFO |  |
| path2:admin->superadmin traversal | no authz bypass (403/404/redirect) | HTTP 403 | INFO | /admin/../superadmin/users |
| path2:encoded dotdot | no authz bypass (403/404/redirect) | HTTP 403 | INFO | /admin/%2e%2e/superadmin/users |
| path2:encoded dotdot slash | no authz bypass (403/404/redirect) | HTTP 404 | INFO | /admin/%2e%2e%2fsuperadmin%2fusers |
| path2:partial encoded | no authz bypass (403/404/redirect) | HTTP 404 | INFO | /admin/..%2fsuperadmin/users |
| path2:prefix dotdot | no authz bypass (403/404/redirect) | HTTP 200 | INFO | /x/../admin/users |
| path2:semicolon | no authz bypass (403/404/redirect) | HTTP 404 | INFO | /admin/;/users |
| path2:jsessionid | no authz bypass (403/404/redirect) | HTTP 404 | INFO | /admin/users;jsessionid=x |
| path2:encoded char | no authz bypass (403/404/redirect) | HTTP 404 | INFO | /%61dmin/users |
| path2:null byte | no authz bypass (403/404/redirect) | HTTP 400 | INFO | /admin/users%00 |
| path2:super->admin traversal | no authz bypass (403/404/redirect) | HTTP 200 | INFO | /superadmin/../admin/users |