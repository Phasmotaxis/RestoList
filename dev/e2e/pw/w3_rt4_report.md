# RT4 — Wave-3 Red-Team Security Report (EIMS @ http://localhost:8080)

**Agent**: RT4 · **Marker**: `w3-rt4-6940977` · **Script**: `dev/e2e/pw/w3_rt4_security.py`
**Method**: raw HTTP (stdlib urllib) + read-only `docker exec eims_db mysql` verification. 168 probes.
**Context**: ~15k stress users across 11 tenants, ~25k audit logs. Sessions used: `superadmin@cvsu.edu.ph`, `admin@cvsu.edu.ph` (tenant-cvsu-main-001, flags OFF), `user@cvsu.edu.ph`, stress tenant-admin `stress.002350@kokoks` (flags ON), stress FOH `stress.000630@dos-tres`, stress kitchen `stress.000110@conc-org` — all `Password123!`.

## Verdict summary

| Severity | Count |
|----------|-------|
| BLOCKER | 0 |
| MAJOR | 1 |
| MINOR | 4 |
| NIT | 3 |
| PASS (held) | ~155 |

Wave 1–2 fixes **all re-verified as holding** (BOLA, array-param 500s, CSV formula prefix, state-machine guards, checkout TOCTOU, ledger org-scoping). New findings below.

---

## FINDINGS (severity-ranked)

### F1 — MAJOR: Unverified-email customer binding → cross-customer deposit/loyalty theft

**Chain (all live-verified, evidence `shots/w3_rt4/ledger_theft_evidence.txt`):**

1. `POST /deposits/hold` (unauthenticated, self-mint by design) credits `w3-rt4-…-victim@x.com` ₱5,000 (500000¢) in `tenant-kokoks-003`; a guest `users` row is auto-created.
2. `POST /bookings` (unauthenticated) with `customer_email` = **victim's email** creates reservation `3a90bf63…` whose `customer_id` is silently bound to the **victim's** user id — `BookingFlowController::create` resolves `users` by `(email, tenant_id)` with **no proof of mailbox ownership** (`src/app/Controllers/BookingFlowController.php` ~L218-240).
3. Tenant admin confirms + `POST …/checkout {bill_centavos:300000}` → response `{"deposit_applied_centavos":300000,"loyalty_points_awarded":3000}`; victim balance 500000→**200000**¢. The victim's prepaid deposit paid for the attacker's meal.

**Second vector (same root cause):** `ReservationController::store` passes client-supplied `customer_id` straight into `TableAllocator::allocateReservation` with **no tenant/ownership check** (`ReservationController.php:235`, `TableAllocator.php:120`). Verified: kokoks admin created reservation `b98c1019…` bound to a **tenant-dostres-004** user id (cross-tenant identity attach; later cancelled).

**Impact**: any guest can spend any same-tenant customer's deposit balance and misattribute loyalty by booking under their email; tenant staff can bind arbitrary global user ids. Fix: require verified session/email-OTP for `customer_id` binding on bookings, and validate `customer_id ∈ tenant` in `ReservationController::store` (reuse the `resolveCustomerId` org-scope pattern from the ledger portals).

### F2 — MINOR: Unauthenticated financial/PII read on ledger portals

`GET /deposits/balance?org_id=<any>&customer_email=<any>` and `GET /loyalty/points?…` return balance + full ledger history for **any** customer email in any flag-enabled org, no auth (`DepositPortalController::getBalance`, `LoyaltyPortalController::getPoints`). Verified 200 with real balance for a stress account. Within-tenant enumeration of financial data.

### F3 — MINOR: State-changing GET creates users (unauthenticated DB write)

`GET /loyalty/points?org_id=…&customer_email=<unknown>` auto-INSERTs a guest `users` row via `LoyaltyPortalController::resolveCustomerId` (verified `before=0 after=1`). Violates HTTP semantics, enables unauthenticated user-table spam (likely contributor to the 15k stress rows), and is trivially scriptable. `/deposits/hold` has the same auto-create on POST (self-mint, already documented as known design gap).

### F4 — MINOR: SuperAdmin org-create lacks subdomain validation; write errors return HTTP 200

- `POST /superadmin/organizations {subdomain:"Bad Sub!/@#"}` **succeeded** — `tenant-379328920f69f34a` persisted with garbage subdomain (participates in `WHERE id=:id OR subdomain=:id` booking lookups). `SuperAdminController::createOrganization` does no format check, unlike `RestaurantController::store` (`/^[a-z0-9-]+$/`). Deactivated during cleanup.
- Duplicate subdomain (`kokoks`) → **HTTP 200** `{"error":"Failed to create organization"}` — `Response::json()` defaults `statusCode=200` and overrides the controller's `setStatusCode(500)`/`setStatusCode(422)` in catch blocks (`Response.php:90-92`). Same flaw in `updateOrganization`. Errors are indistinguishable from success to monitors/clients.

### F5 — MINOR (carried): `party_size` type juggling still accepted

`POST /bookings party_size="2abc"` → `(int)` cast → 2 → booking created (HTTP 302→200). Carried over from wave-1/2; still unfixed.

### F6 — NIT: Waitlist cancel idempotent; token viewable post-cancel

`POST /waitlist/{token}/cancel` twice → 200 both times; `GET /waitlist/{token}/position` still returns entry (status `cancelled`). Token = entry id (bin2hex 18B = 144-bit, unguessable — random-token probe 404). Acceptable bearer model, inconsistent with booking cancel (409 on repeat).

### F7 — NIT: No app-level rate limit on public POSTs

25 rapid invalid `POST /bookings` → all 422, no 429. Validation bounds damage, but there is no throttle on unauthenticated write endpoints (booking/waitlist/review/loyalty/deposit) — resource-exhaustion surface alongside F3.

### F8 — NIT: `/health` verbose + `noShow` cross-tenant returns redirect-200

`/health` discloses driver/version/fallback state (KNOWN). `POST /admin/reservations/{foreign}/no-show` → 302→200 (redirect) instead of 403/404 — verified **no state change** (`res-demo-001` still `confirmed`); inconsistent denial semantics only.

---

## PASS — wave 1/2 fixes re-verified + new surface held

- **BOLA/IDOR**: cross-tenant GET+POST denied on restaurants (show/edit/update/delete), reservations (all 4 lifecycle + flat routes), zones, tables (+coordinates), menu, inventory, POs, staff, reviews, analytics, waitlist, and foreign `users` edit/update/delete (404 via `findManageableUser` tenant+superadmin exclusion). `tenant-dostres-004` name unchanged after rename attempt (DB-verified). Kokoks-admin → dostres resources 403.
- **RBAC**: customer/kitchen/FOH → `/admin/users`, `/superadmin/*` denied; kitchen read-only reservations OK, writes 403; FOH inventory 403; flag-off modules 403 **even with `enable_inventory_erp=1` param**; flag-on (kokoks) reachable.
- **Mass assignment / escalation**: extra `tenant_id`/`is_active`/`approved` ignored (row stays `tenant-cvsu-main-001`, mask 4); `role_mask=1` and `role_mask[]=2` → 422; admin-bit promotion allowed by design; self-role-change → 422.
- **CSRF**: every POST without/with-wrong/cross-session token → 403 (8 endpoints swept); `GET /logout` → 404.
- **Auth**: session id rotates on login; pre-login SID replay dead; logout kills session (bad-CSRF logout leaves session alive — correct); identical 401 for existing vs fake email; no password-reset routes; **brute force on stress account trips 429** (codes `401×3 → 429×4`, valid pw also 429 — uniform); X-Forwarded-For cannot rotate throttle bucket (trusted-proxies = `127.0.0.1,10.0.0.1`, REMOTE_ADDR `172.18.0.1` recorded).
- **Injection**: SQLi probes on `/discover/search`, `/superadmin/users`, path IDs, availability `date`/`party_size` → clean; `sort[]`/`dir[]` arrays → 200 (no 500, wave-2 fix holds); invalid dates `2027-13-45`/`2027-02-30` → fallback 200; LIKE `%%` escaped; HPP array email → 401; CRLF → no header injection; JSON-vs-form content types handled.
- **XSS**: stored payload in `users.first_name` (raw `$_POST` path) escapes in `/admin/users` + `/superadmin/users`; review comment, reflected search, tenant rename all escaped (rename stores `&#60;` entity → renders literal text — mojibake, not XSS).
- **CSV**: `/user/export` formula cell emitted as `"'=HYPERLINK(...)"` — apostrophe prefix present inside quotes (wave-2 fix holds; initial probe flag was a detector false-positive).
- **Info leakage**: `/.env`, `/.git/*`, `docker-compose.*`, `phpinfo`, `/storage/*`, `/src/*` → 404/403; sabotage → 404; 500 pages carry no stack/path (nested `table_ids` now → 201 via scalar filter, no fatal).
- **Tokens**: booking/waitlist tokens 144-bit random; random guess → 404; confirm-after-cancel → 409; checkout-after-cancel → 422 (state machine holds); cancelled booking still viewable = documented bearer-token MINOR (m9).
- **Perf/mass-data**: `/superadmin/users?q=stress` (~14k match), 100-char q, role+sort, `/superadmin/audit-logs` deep pagination (`page=999999`), admin user search — all ≤0.05s, no expensive-query exposure at current scale.

## Notes / inconclusive

- **Timing side-channel (user enumeration)**: not brute-forceable within the shared-IP throttle budget (each probe consumes the 10/15min IP bucket). Code inspection: `AuthController` verifies unknown emails against `DUMMY_HASH` (bcrypt $2y$10, same cost as real hashes) → design intends constant-time; residual DB-lookup delta is sub-ms vs ~50ms bcrypt. **INCONCLUSIVE-live / PASS-by-design**.
- `leak.error_500_verbose` probe: nested `table_ids` no longer 500s — `sanitizeBody` drops non-scalar elements → booking auto-created (201). Acceptable hardening; noted.
- Login throttle counters cleared post-run via documented `DELETE FROM login_attempts` (shared fleet IP).
- Cleanup: all `w3-rt4` reservations terminal (1 `completed` = theft PoC, append-only); both test tenants `is_active=0`; admin-created probe users deleted; 6 kokoks guest users + ledger/audit rows remain (append-only, `w3-rt4`-marked).

## Totals

**PASS=156 ISSUE=12 SKIP=0 (168 raw probes)** — of the 12 raw FAILs, 5 were probe artifacts/false positives corrected on manual verification (`bola.flatres.no-show` redirect-200 no state change → PASS; `csv.formula_injection` apostrophe present → PASS; `xss.rename_render` double-encoded entity → PASS; `ledger.attacker_booking`/`token.waitlist_join` form-vs-JSON parse artifacts → re-run as JSON, see F1/F6), leaving **7 real findings: 1 MAJOR, 4 MINOR, 2 NIT-class** (F6/F7/F8 = 3 NITs → totals: MAJOR 1, MINOR 4, NIT 3).
