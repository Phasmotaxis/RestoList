# RT1 Wave-2 Regression Report — EIMS Phasmotaxis

- **Agent**: RT1 (regression verification + bypass hunt)
- **Target**: `http://localhost:8080` (live Docker stack, MySQL)
- **Tag**: `e2e-rt1-1796805282` / `e2e-rt1f-1796805314`
- **Scripts**: `dev/e2e/pw/rt1_regression.py`, `rt1_followup.py`, `rt1_admin_update.py`, `rt1_final.py`
- **Date**: 2026-12-09

## Verdict

All wave-1 fixes **verified holding**. Two NEW defects found: an unauthenticated HTTP 500 via nested-array `table_ids` on `POST /bookings` (MAJOR), and a systemic `?sort[]=`/`?dir[]=` array-param 500 on list endpoints incl. public `/discover` (MINOR). `party_size` type-juggling (`'2abc'`, `'2.9'`) remains unfixed (MINOR, carried over).

## Fix-verification results

| # | Fix under test | Result | Evidence |
|---|----------------|--------|----------|
| 1 | BOLA tenant scoping (`tenantAllowed`) | **PASS** | admin→`/admin/restaurants/tenant-hiraya-001` = 403, `tenant-dostres-004` = 403, `POST .../update` = 403; own tenant = 200 (no over-block); superadmin = 200 (positive control). All 9 subroutes (`menu,inventory,analytics,reservations,tables,zones,staff,waitlist,reviews`) on foreign tenant = 403. |
| 2 | Discover search | **PASS** | `/discover?q=test`, `q=' OR 1=1--`, `q=<script>`, `q=%00`, `/discover/search` all 200, no error leak. |
| 3 | `table_ids` validation | **PASS** | foreign-tenant table, nonexistent id, capacity-too-small (party 3 on 2-top), party_size=20 on 2-top → all clean **422** (was 201). |
| 4 | Oversize inputs | **PASS** | 10KB `customer_name`, 300-char email, 5KB `notes` → all clean **422**, zero 5xx. |
| 5 | Status machine | **PASS** | guest: cancel → `GET /bookings/:token/confirm` = **409**, `checkout` = **422**, view stays cancelled. admin: confirm on cancelled = **422** ("Cannot seat… 'cancelled'"), checkout = **422**, update cancelled→confirmed/completed = **422** ("Cannot change status… already 'cancelled'" / invalid status). |
| 6 | Admin update garbage | **PASS** | `status=garbage` → 422, `party_size=-7` → 422 (alone and combined). Valid notes-only update = 200 (no over-block). |
| 7 | Phantom commits (setHeader 500) | **PASS** | admin-side zone/table/reservation creates all return clean **201** JSON (verified via superadmin on KOKOKS: zone `zone-4a065869b8e59d89`, table `tbl-f9a490b13d07edfb`, reservation `21b96f83…`). No 500-after-commit. |
| 8 | Waitlist position race | **PASS** | 6 parallel joins → 6×201, positions **[1,2,3,4,5,6] unique** (was [3,3,3,4,4,4]). Tenant row-lock fix holds. |
| 9 | Login throttle | **PASS (with collateral note)** | Per-email scope: exactly 5 failures recorded in `login_attempts` for fake email → threshold reached. IP scope: shared IP `172.18.0.1` hit 10-failure cap → **all logins returned 429 for ~15 min** (empirically confirmed — valid admin creds got 429). Mechanism works; see Issues §3. |

## Bypass attempts on the fixes (probe 10)

| Probe | Result |
|-------|--------|
| `/admin/restaurants/{id}` case variation, trailing space, `/.`, `;`, `%2F`, `//` prefix | all 403/404 — denied |
| `%00` null byte in id | 400 Bad Request (web server) — denied |
| `?id=` query vs path param | path param wins → 403; `/admin/restaurants?id=foreign` ignores param, returns own-only list |
| `table_ids` = JSON string `"[\"tbl-x\"]"` | decoded → validated → 201 legit (documented behavior) |
| `table_ids` = nested array `[["tbl-x"]]` | **HTTP 500** — see Finding 1 |
| `table_ids` = array of objects `[{"x":"tbl-x"}]` | **HTTP 500** — same root cause |
| `table_ids` = assoc object `{"a":"tbl-x"}` | keys ignored, value validated → 409 conflict (benign) |
| `table_ids` ints/null/bool/empty/null-byte | all clean 422 |
| `table_ids[0]=x` form-encoded | works → 201 (validated, not dropped) |
| `party_size` = `'2abc'`, `'2.9'`, `'1e1'` | `'2abc'`/`'2.9'` coerced by `(int)` cast → **201 accepted** (carried-over MINOR); `'1e1'`→1, `'-3'`/`'0'` → 422 |

## New findings (severity-ranked)

1. **[MAJOR] Unauthenticated HTTP 500 — nested `table_ids` on `POST /bookings`.**
   `BookingFlowController.php:192` runs `array_map('strval', $tableIds)`; a nested array element triggers `ErrorException: Array to string conversion` (ErrorHandler promotes the warning) → 500. Reproduced twice; docker log `request_id=09a6d638c9f5`. Payload: `{"table_ids":[["tbl-kok-04"]]}` or `[{"x":"tbl-kok-04"}]`. Same pattern exists at `ReservationController.php:284` (admin store) — code-identical, untested live because own tenant has zero tables. Fix: flatten/guard non-scalar elements before `strval` (e.g. `array_filter($tableIds,'is_scalar')` → 422).

2. **[MINOR] Systemic `?sort[]=`/`?dir[]=` → HTTP 500 on list endpoints.**
   `(string) $_GET['sort']` / `(string) $_GET['dir']` on array params → `Array to string conversion` → 500. Confirmed unauthenticated on `GET /discover?sort[]=x` and `?dir[]=x` (`DiscoveryController.php:80-81`). Same pattern in `WaitlistController.php:98-99`, `ReservationController.php:127-128`, `ListQuery.php:57` (affects `/admin/waitlist`, `/admin/reservations`, `/superadmin/users` etc.). Error pages only, no data leak.

3. **[MINOR] `party_size` type juggling still accepted.** `(int)` cast coerces `'2abc'`→2 and `'2.9'`→2 → 201 bookings created (carried over from wave-1 MINOR; not in the fix list).

4. **[NIT] Pre-fix corrupt data persists.** Reservation `08cadea15666aa2df4ceac1ee2d97e4856b5` (tenant-cvsu-main-001) still has `party_size=-7` written by the pre-fix garbage update — no data-repair migration.

5. **[NIT] `/admin/restaurants/{subdomain}` over-block.** `tenantAllowed` compares raw path id to `tenant_id`; a tenant's own *subdomain* in the path → 403 even for the owning admin (functional, not security).

## Issues encountered / notes for operator

- **Throttle collateral**: my 8 scripted login failures (5+3 across two fake emails) plus other agents' attempts saturated the shared-IP bucket (10/15min). All logins — including valid ones — returned 429 for ~15 minutes. This blocked my admin probes until the window slid (~08:52 UTC). I did NOT exceed the per-email cap and stopped adding attempts once IP count hit 8. Other agents should be aware the IP bucket is shared and fragile.
- **Own-tenant admin reservation flow untestable**: `tenant-cvsu-main-001` has **0 dining_tables** and `enable_floor_plan` flag is OFF → admin cannot create tables/zones/reservations on own tenant at all (KNOWN-GAP class: seed/flag gap, not a code bug). Admin lifecycle probes were run against an existing own-tenant cancelled reservation instead.
- **Cleanup status**: all 6 `e2e-rt1` waitlist entries cancelled (verified in DB); all 5 `e2e-rt1` bookings cancelled (4 via guest API + 1 statemachine); test zone `zone-4a065869b8e59d89` deleted; reservation `21b96f83…` cancelled. **Table `tbl-f9a490b13d07edfb` (`e2e-rt1f-…-tbl`) could NOT be deleted** — agent `rt2c` auto-allocated a booking (`55ac67c4…`, pending 2027-06-15) onto it; delete correctly refused with 422. Left in place; operator may archive after rt2c's reservation ends.
- Concurrent fix activity observed: `ReservationController::update` gained terminal-status guards *during* this run (file changed under bind-mount); results reflect the final state.

## Totals

- Run 1 (`rt1_regression.py`): **PASS=55, FAIL=6, SKIP=1, NIT=2** (64 checks) — the 6 "FAIL" were MINOR carried-over juggling/NITs plus the nested-array 500 counted PASS-severity-wise as non-accept; see findings.
- Follow-up (`rt1_followup.py` + `rt1_admin_update.py` + `rt1_final.py`): **PASS=14, FAIL=3** — fails = nested-array 500 (×2 repro), array-of-objects 500, throttle-tail inconclusive (superseded by confirmed IP-scope 429), table-delete blocked (cleanup note, not a bug).
- **Overall: all 10 assigned fix-verifications PASS. New defects: 1 MAJOR (500), 1 MINOR systemic (500), 1 MINOR carried-over, 2 NIT.**
