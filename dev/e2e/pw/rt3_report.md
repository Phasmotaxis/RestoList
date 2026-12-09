# RT3 Report — State Machine & Business-Logic Abuse

**Agent**: RT3 (red-team wave-2) · **Target**: `http://localhost:8080` (live `main` + MySQL)
**Scripts**: `dev/e2e/pw/rt3_state.py`, `dev/e2e/pw/rt3b_followup.py`, `dev/e2e/pw/rt3_cleanup.py`
**Raw results**: `rt3_raw_results.json`, `rt3b_raw_results.json` · **Screenshots**: `shots/rt3/`
**Prefix**: `e2e-rt3-<ts>` / `e2e-rt3b-<ts>` · Org under test: `tenant-kokoks-003` (KOKOKS, deposits+loyalty flags ON)

## Verdict

The reservation lifecycle is **not enforced** at three separate layers: the guest cancel endpoint, the admin `update()` endpoint, and the admin `noShow()`/`cancel()` endpoints all mutate `reservations.status` with zero transition validation. On top of that, the loyalty and deposit "ledgers" are mintable by any unauthenticated visitor, and a checkout race double-settles. **11 MAJOR findings.**

---

## MAJOR findings

### M1 — Guest cancel ignores reservation status entirely (completed/no_show → cancelled)
`BookingFlowController::cancel()` (`src/app/Controllers/BookingFlowController.php:461`) loads the booking but **never checks `status`** before calling `TableAllocator::cancelReservation()`, which unconditionally `UPDATE reservations SET status='cancelled'` (`src/app/Services/TableAllocator.php:220`).

Repro (all returned HTTP 200):
1. `POST /bookings` → `GET /bookings/{id}/confirm` → admin confirm ×2 (seated) → `POST /bookings/{id}/checkout` → `completed`
2. `POST /bookings/{id}/cancel` → `{"status":"cancelled"}` — **a completed, paid booking is erased**
3. Fresh booking → admin `no-show` → `POST /bookings/{id}/cancel` → 200 — **guest un-marks an admin no-show**

Evidence: res `eb5db8d6…` completed→guest-cancel→admin-no_show→admin-cancel chain all returned 200; res `348e54d0…` no_show→cancelled.

### M2 — Admin `update()` is a raw status setter: any→any transitions, no slot release, no settlement
`ReservationController::update()` (`src/app/Controllers/ReservationController.php:395-439`) validates only that status ∈ allowlist, then `UPDATE`s directly. Verified:
- `seated → pending` → 200 (backward transition)
- `cancelled → confirmed` → 200 (resurrects dead booking, bypasses confirm endpoint)
- `pending → completed` → 200 (**skips deposit settlement AND loyalty accrual AND slot release entirely** — no `TableAllocator::completeReservation`, no ledger writes)

### M3 — Slot leak: `update()` → `cancelled` never frees `reservation_slots`
Because `update()` doesn't call `TableAllocator`, setting status `cancelled` leaves all 15-min slot rows. Verified in DB: after admin `update status=cancelled` on res `27f4bcf4…` (2027-07-08 18:00–19:30, `tbl-kok-04`), all 6 `reservation_slots` rows remained → table permanently blocked for that window while availability still shows "available" (other tables mask it). Fixed only by hitting the real `cancel` endpoint again (cleanup re-cancel freed them).

### M4 — Admin `noShow()` / `cancel()` have no terminal-state guard
`noShow()` (`ReservationController.php:645`) calls `TableAllocator::cancelReservation` (sets `cancelled`) then overwrites `no_show` — on a **completed** reservation → `completed → no_show` returned 200. `cancel()` likewise flips any status → `cancelled` (completed→cancelled, no_show→cancelled → 200).

### M5 — Guest & admin checkout allow `pending → completed` (skips confirm/seated)
Both `BookingFlowController::checkout` (`:542`) and `ReservationController::checkout` (`:558`) only reject `completed|cancelled|no_show`. Verified: fresh `pending` booking → `POST /bookings/{id}/checkout` → 200 `completed` (guest); admin checkout on `pending` → 200 `completed` + 90 loyalty pts awarded (`ea023999…`). Lifecycle `pending→confirmed→seated→completed` is not enforced.

### M6 — Concurrent checkout double-settles (verified in DB)
Two simultaneous admin `checkout` POSTs on the same reservation both returned 200; `loyalty_ledger` shows **two +200 `points_delta` rows for reservation `d6deb233…`** and deposit ledger shows duplicate `applied` rows. `TableAllocator::completeReservation` has no status predicate inside the transaction, and the controller's status check is outside it → classic TOCTOU. Impact: double loyalty points, double deposit application.

### M7 — Guest checkout vs admin cancel race → settlement on a cancelled reservation
3/3 rounds: guest `checkout` → 200 (completed + deposit applied + points) while admin `cancel` → 200; final status `cancelled`. Money/points settled, then status overwritten — ledger and reservation state disagree.

### M8 — Unauthenticated loyalty self-mint + cross-customer redeem (no ownership check)
`LoyaltyPortalController` (`src/app/Controllers/LoyaltyPortalController.php`) has **no auth check** on `earn`/`redeem`/`getPoints`; the global `CsrfMiddleware` token is free to any visitor. Verified:
- `POST /loyalty/earn {org_id: kokoks, customer_email: attacker, points: 250000}` → **201, balance=250000**
- From a **different session**, `POST /loyalty/redeem {customer_id: <victim id>, points: 250000}` → **200, drained to 0** — anyone can steal any customer's points at that org if they know/guess the customer_id (ids leak via `/loyalty/points?customer_email=` which also needs no auth).
- `earn` accepts arbitrary `customer_id` → minted 500 pts onto `usr-admin-002` (cross-tenant ledger pollution).

### M9 — Deposit self-mint: `POST /deposits/hold` creates balance from nothing
`DepositPortalController::hold` (`:127`) only requires a positive `amount_centavos` — no payment instrument, no reservation binding (reservation_id is just a string in `reason`). Verified: hold 50000 → balance 50000; booking checkout auto-applied `deposit_applied_centavos=20000`; second hold+checkout applied again; `amount_centavos=99,999,999,999` accepted → balance **100,000,039,999 centavos (~$1M)**; a `bill_centavos=10^12` checkout attempted to drain it (500'd on points overflow — see m2). "Deposit applied" is recorded as real settlement with zero funds ever deposited.

### M10 — `bill_centavos` is unbounded client input → loyalty inflation
`checkout` reads `bill_centavos` straight from the request body (`BookingFlowController.php:550`, `ReservationController.php:565`). `bill_centavos=999,999,999` → `loyalty_points_awarded=10,000,000` (DB row confirmed). Combined with M8/M9 this is a full points/deposit fabrication pipeline. No upper bound, no receipt verification.

### M11 — Waitlist entry is never removed when the guest books; autoBackfill promotes stale entries
Joining the waitlist then successfully booking a reservation leaves the entry `status='waiting'`. On the next admin reservation cancel, `WaitlistController::autoBackfill` (`:341`) promoted my stale entry into a **new surprise reservation** (`abd14d74…`, table `tbl-kok-04`, start=now) — including a duplicate-email second join. Guest who already has a reservation gets a phantom one; `promoted_to_reservation_id` set but the original booking is untouched.

---

## MINOR findings

| # | Finding | Evidence |
|---|---------|----------|
| m1 | `checkout` with `bill_centavos=0` or negative **while deposit balance > 0** → HTTP 500 `Applied amount must be positive centavos` (`applyDeposit(0)` throws inside txn → rollback). Reservation stuck `seated`, retryable. | res `final=seated`, HTTP 500 ×2 |
| m2 | `bill_centavos=10^12` → HTTP 500 (loyalty `points_delta` int overflow) — unhandled, no input cap | rt3b checkout drain attempt |
| m3 | Waitlist duplicate join: same email twice → two `waiting` entries (positions n, n+1), no dedup | `a0de0415…` pos=2 (later auto-backfilled — see M11) |
| m4 | Waitlist token still queryable after cancel (`status=cancelled` returned 200); position endpoint never 404s | `GET /waitlist/{id}/position` post-cancel |
| m5 | `notify` sets `status='notified'` but `autoBackfill` only selects `status='waiting'` → **notified guests are never auto-promoted**; entry rots until 24h expiry | wid `4d716b72…` stayed `notified` after trigger cancel |
| m6 | Admin waitlist `position` override accepts arbitrary values incl. negative (clamped to 1), duplicates allowed — privileged but unvalidated | HTTP 200 `position:1` for `-3` |
| m7 | Silent slot snapping: `start_at=18:14` → booked at `18:00` with no warning; `02:30` (closed hours) accepted — no business-hours enforcement anywhere | `start_at_utc=2027-08-01 18:00:00`, `2027-08-02T02:30` → 201 |
| m8 | `loyalty/earn` with malformed `customer_id` → unhandled HTTP 500 | `deadbeef…` probe |
| m9 | Booking confirmation token remains fully readable after cancel/completed (PII: email, notes) — bearer-token model, but no expiry/invalidation | screenshot `booking_cancelled_token_still_viewable.png` |
| m10 | Admin confirm is a silent toggle `pending→confirmed→seated`; double-click = seat. Works as designed but undocumented; 3rd call 422 | `confirmed→seated→422` |

## PASS / verified-safe (selected)

- `cancelled → confirm` **fixed**: guest `GET /bookings/{id}/confirm` → 409; admin confirm → 422. `cancelled → checkout` → 422 both sides. Sequential double cancel/checkout idempotent or rejected.
- Proper `cancel` / `no_show` / `checkout` **do release slots**: availability flipped to available and identical-slot rebook → 201 (verified ×3).
- Ledger balances never go negative; `redeem > balance` → 422; negative/zero earn & hold → 422.
- **Tenant isolation solid**: admin@cvsu (tenant-cvsu-main-001, all flags OFF) → direct POST `/admin/restaurants/tenant-cvsu-main-001/inventory` → **403** `Inventory ERP module is not enabled`; same for purchase-orders, GET index; cross-tenant reservation/inventory → 403 `Cross-tenant access prohibited`. FeatureFlagService gates server-side, not just UI. `deposits`/`loyalty` on flag-off tenant → 403.
- Global `CsrfMiddleware` covers every POST — guest cancel/checkout/loyalty without `_csrf` → 403. `GET /logout` → 404 (POST-only, CSRF-protected).
- Past-date booking → 422; admin `end_at <= start_at` → 422; party-size caps enforced on create (admin `update` allows party_size ≤100 though — see notes).
- Session: two sessions same account independent; logout kills only own session (no global revocation — KNOWN-GAP per CONTEXT.md); 5× rapid login/logout cycles fine (until shared-IP throttle — see notes).

## Notes / inconclusive

- **Login throttle interference**: shared egress IP `172.18.0.1` hit `MAX_FAILURES_PER_IP=10` (another agent's negative tests) → all logins 429 mid-run. Cleanup switched to guest-token cancels (no login needed) — all 26 active `e2e-rt3` reservations cancelled, 0 leaked slots remain (verified). Waitlist `e2e-rt3` entries left to auto-expire (no email column; deleting risks other agents' rows).
- Admin `+24h` reservation test returned 422 (likely slot conflict, not duration validation) — **inconclusive**: no max-duration check exists in `store()`; worth a retest on a free table.
- `admin update` also permits `party_size` up to **100** (vs 20 elsewhere) — minor inconsistency, unexploited.
- Ledger rows (`deposit_ledger`, `loyalty_ledger`) minted during testing are append-only and cannot be deleted via API; they are identifiable via the `e2e-rt3*` customer emails → user ids.

## Totals

| Severity | Count |
|----------|-------|
| BLOCKER | 0 |
| MAJOR | 11 |
| MINOR | 10 |
| PASS/INFO/SKIP | ~50 |

**Top fixes**: (1) add explicit transition guards in `TableAllocator::cancelReservation`/`completeReservation` (`WHERE status IN (...)`) and in all four controllers; (2) make `update()` reject status changes or route through the lifecycle endpoints + slot/settlement hooks; (3) require auth + ownership on `/loyalty/*` and `/deposits/*`, cap `points`/`amount_centavos`/`bill_centavos`; (4) delete waitlist entry on successful booking; (5) add status predicate inside checkout transaction to kill the TOCTOU double-settle.
