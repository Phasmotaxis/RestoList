# Demo Runbook — Panlasang Pinoy

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

- **Root Navigation**: [README](../README.md)
- **User Guide**: [USER-GUIDE](USER-GUIDE.md) - exact login steps, header navigation map by role, screenshot index, and click-by-click user journeys from one view to the next.

## 0. Preflight

- Live deployment: https://panlasang-pinoy.lyra-on.top (production, HTTP 200).
- Local stack: `docker compose up -d` (app on `http://localhost:8080`).
- Seed data: `python3 dev/scripts/py/seed_clean.py --local --sqlite` (idempotent; syncs local MySQL, SQLite fallback, and remote MySQL when reachable).
- All demo accounts use password `DemoPass!2026`.
- Rubric-mapped 10-15 minute video cut and exact scene cues: `docs/PRESENTATION-SCRIPT.md` section **Rubric Coverage and 10-15 Minute Video Cut**.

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
6. Sign out explicitly and show the `/login?logged_out=1` message **You have been signed out.**; a protected URL now redirects to `/login`.
7. On `/login`, demonstrate invalid credentials first: wrong password shows **Invalid email or password.** and stays signed out.

## 3. Admin (5 min)

1. Sign in as `admin@panlasangpinoy.ph`.
2. Staff: invite a role, change a role, revoke.
3. Menu: add an item, edit price/description, toggle 86, restore.
4. Analytics: search the menu and sort by Price/Name and Descending/Ascending with Apply.
5. Users: create the disposable account `temp.demo@panlasangpinoy.ph` (password `DemoPass!2026`, role User) for the Super Admin delete demo.
6. Reviews: approve/reject and reply.
7. Settings: change party limits and platform policy; verify a setting (e.g. `advance_booking_days`) is enforced on the booking form.
8. Switch venue via the header venue switcher (multi-venue access).

## 4. Super Admin (3 min)

1. Sign in as `superadmin@panlasangpinoy.ph`.
2. Venues: create a venue, edit it, toggle suspension/listing.
3. Administrators: change a user role/tenant, then search `temp.demo@panlasangpinoy.ph`, click Delete, confirm the custom dialog, and verify the empty search state.
4. Audit log: inspect entries, export CSV.

## 5. Guest Self-Service Waitlist & Reviews (2 min)

1. Join waitlist at `/waitlist/tenant-ember-001/join`.
2. Submit a review on `/restaurants/ember-rye`; approve it as admin and verify it appears publicly.

## 6. Database Demonstration (2 min)

1. Connect: `docker compose exec db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" eims_db'` (or phpMyAdmin on XAMPP, database `eims_db`).
2. Run `SHOW TABLES;` (25 tables) and the `information_schema.KEY_COLUMN_USAGE` query for 28 foreign keys.
3. Run the `item-sql-demo` INSERT, SELECT, UPDATE, SELECT, DELETE sequence in `docs/PRESENTATION-SCRIPT.md` Scene 26A; confirm `remaining` is `0`.
4. The exported schema and sample records live in `database/dcit24_resto_erp.sql`.

## 7. Reset

Re-run `python3 dev/scripts/py/seed_clean.py --local --sqlite` to restore the deterministic clean dataset.
