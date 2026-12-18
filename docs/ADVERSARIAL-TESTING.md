# Adversarial Testing & Hardening Log

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).
> **Purpose**: Durable record of the two-wave Playwright green/red-team E2E
> campaign run against the live Docker stack, the defect taxonomy it
> produced, the invariants it locked in, and how to re-run every suite.
> This is the "what we attacked and what broke" companion to
> `docs/dev/specifications/` (the "what we promised") and
> `dev/tests/` (the deterministic pyramid).

## 1. Campaign Shape

Two waves of parallel subagents ran against `http://localhost:8080`
(`docker compose` stack; `src/` is bind-mounted so tests always execute
the merged `main` tree). Each agent owned a disjoint scope and wrote
self-contained Python specs under `dev/e2e/pw/` plus a severity-ranked
markdown report and screenshots under `dev/e2e/pw/shots/` (gitignored).

| Wave | Agents | Checks | Focus |
|------|--------|--------|-------|
| 1 — Broad sweep | G1 B2C storefront, G2 auth/RBAC, G3 admin ERP, G4 superadmin, R1 security, R2 booking abuse, R3 UI/UX dead-controls | ~640 | First full-surface pass after the clean-room UI rebuild |
| 2 — Deep verification | GT1 fix regression, GT2 untouched-surface coverage, RT1 fix re-attack, RT2 injection, RT3 state-machine/ledgers | ~760 | Prove wave-1 fixes hold; attack input handling, state machines, and ledger integrity |

Rules every agent followed (see `dev/e2e/CONTEXT.md`): test data prefixed
`e2e-*`, disjoint artifact filenames, clean up created rows, and never
touch non-test fixtures.

## 2. Defect Taxonomy Produced

### Blockers / Majors (all fixed)

- **Cross-tenant BOLA** on restaurant show/edit/update — fixed via
  `tenantAllowed()` scoping in `RestaurantController`.
- **Broken form submissions**: SuperAdmin org-edit `subdomain` was a
  disabled nameless input; every save failed validation.
- **Phantom commits**: four controllers called `Response::setHeader()`
  on a response that was never emitted — removed.
- **State-machine violations**: guest cancel accepted any status;
  admin `update()` was a raw any→any status setter; `→cancelled` leaked
  `reservation_slots`; checkout double-settled ledgers under races.
- **Ledger theft**: raw `customer_id` params in loyalty/deposit portals
  allowed cross-tenant balance reads and mints.
- **Unbounded `bill_centavos`**: client-controlled bill drove loyalty
  accrual (₱999M → 10M points). Now clamped to ₱50,000.
- **Array-parameter 500s**: `?sort[]=`, `?dir[]=`, `q[]=`, and nested
  `table_ids` triggered "Array to string conversion" fatals across ~15
  endpoints. Fixed centrally in `Request::getBody()`/`getParam()` +
  `ListQuery::str()`.
- **CSV formula injection** in `/user/export` — cells beginning with
  `= + - @ <TAB> <CR>` are now apostrophe-prefixed.
- **Public menu 500 card**: `/menu/:id` and `/discover/:id/menu`
  rendered the error view because `$restaurantData` was never built.
- **Review approval no-op**: `approve()` returned success without
  writing `reviews.approved = 1`.
- **Impossible-date 500**: `/discover/:id/availability?date=2027-13-45`
  now falls back via `checkdate()`.

### Minors / Nits (documented, deferred)

- `Request::getBody()` entity-encodes input while the JSON path does
  not — causes double-encoded mojibake in places; view-layer escaping
  keeps it non-exploitable. Root fix = decode-on-read audit.
- Unauthenticated `/deposits/hold` remains self-mintable by PRD design
  (bounded: ₱50k holds, org-scoped customer IDs). `/loyalty/earn` is now
  closed: it requires a booking manage token bound to the guest email
  plus a `completed`/`seated` reservation and is idempotent per
  reservation (hardening wave). Real fix for holds = auth or payment
  verification — product decision pending.
- `party_size='2abc'` coerces via `(int)`; `?format=json` negotiation
  inconsistent on admin pages; muted-text contrast
  ~3.6:1; cuisine chips derive from the filtered result set.

## 3. Hardening Invariants Locked In

1. **Terminal-state guard everywhere**: `completed`, `cancelled`, and
   `no_show` are absorbing states; no endpoint may transition out of
   them (guest cancel allows only `pending`/`confirmed`).
2. **Settlement under row lock**: both checkout paths re-read status
   with `SELECT ... FOR UPDATE` (MySQL) inside the settlement
   transaction, so concurrent checkout/cancel cannot double-settle.
3. **Org-scoped identity**: any client-supplied `customer_id` must
   resolve to a `users` row inside the same `tenant_id`; otherwise it
   is discarded and re-resolved from email/session.
4. **Scalar-only request surface**: non-allowlisted array inputs are
   collapsed before controllers see them; `table_ids` is the sole
   array-typed body key and is flattened to scalars.
5. **LIKE escaping is mandatory**: every user-supplied `LIKE` fragment
   uses `ESCAPE '!'` with `!`/`%`/`_` pre-escaped.
6. **CSV cells are formula-safe** before `fputcsv`.
7. **Waitlist hygiene**: a successful booking marks the customer's open
   waitlist entries `removed`, preventing surprise auto-backfill.

## 4. Operational Notes

- `LoginThrottle` (5 failures/email, 10/IP per 15 min) is shared across
  the whole agent fleet via the Docker gateway IP — red-team login
  sprays will 429 everyone. Clear counters when needed:
  `docker exec eims_db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE" -e "DELETE FROM login_attempts;"'`
- Test data is namespaced (`e2e-*`); append-only ledger/audit rows may
  remain and are identifiable by those prefixes.
- Re-run any suite with `/tmp/eims-pw-venv/bin/python dev/e2e/pw/<script>.py`
  (Playwright venv; chromium via `uv`).
