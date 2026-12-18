# Demo Runbook — Panlasang Pinoy

- **Root Navigation**: [README](../README.md)
- **User Guide**: [USER-GUIDE](USER-GUIDE.md)

## 0. Preflight

- Local stack: `docker compose up -d` (app on `http://localhost:8080`).
- Seed data: `python3 dev/scripts/py/seed_clean.py --local --sqlite` (idempotent; syncs local MySQL, SQLite fallback, and remote MySQL when reachable).
- All demo accounts use password `DemoPass!2026`.

## 1. Public Diner Journey (5 min)

1. Open `/restaurants`. Filter by cuisine/price/party/date-time; note live slot chips.
2. Open **Ember & Rye** (`/restaurants/ember-rye`). Browse the categorized menu, then **Reserve a table**.
3. Book a table; confirm the reference code appears on the confirmation page and the table becomes occupied/reserved.
4. Open `/bookings/lookup`, enter reference + email, reschedule to another time, then verify a conflict time is rejected with a field error.
5. Cancel the booking and confirm the table status returns to available on the floor board.

## 2. Front-of-House (4 min)

1. Sign in as `foh@panlasangpinoy.ph`.
2. Floor board: transition a table Available → Occupied → Cleaning → Available; assign a walk-in.
3. Reservations: confirm → seat → complete a pending booking; export CSV.
4. Waitlist: add a party, notify, promote.
5. Confirm nav hides Staff/Settings/Analytics/Users.

## 3. Admin (5 min)

1. Sign in as `admin@panlasangpinoy.ph`.
2. Staff: invite a role, change a role, revoke.
3. Menu: add an item, edit price/description, toggle 86, restore.
4. Reviews: approve/reject and reply.
5. Settings: change party limits and platform policy; verify a setting (e.g. `advance_booking_days`) is enforced on the booking form.
6. Switch venue via the header venue switcher (multi-venue access).

## 4. Super Admin (3 min)

1. Sign in as `superadmin@panlasangpinoy.ph`.
2. Venues: create a venue, edit it, toggle suspension/listing.
3. Administrators: change a user role/tenant.
4. Audit log: inspect entries, export CSV.

## 5. Guest Self-Service Waitlist & Reviews (2 min)

1. Join waitlist at `/waitlist/tenant-ember-001/join`.
2. Submit a review on `/restaurants/ember-rye`; approve it as admin and verify it appears publicly.

## 6. Reset

Re-run `python3 dev/scripts/py/seed_clean.py --local --sqlite` to restore the deterministic clean dataset.
