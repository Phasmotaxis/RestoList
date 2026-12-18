# User Guide — Panlasang Pinoy

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

- **Root Navigation**: [README](../README.md)
- **Demo Runbook**: [DEMO-RUNBOOK](DEMO-RUNBOOK.md)

## 1. Accounts

All seeded accounts use password **`DemoPass!2026`**. Log in at `/login`.

| Role | Email | Venue / Scope | Landing |
|---|---|---|---|
| Super Admin | `superadmin@panlasangpinoy.ph` | Platform-wide | `/superadmin/dashboard` |
| Admin | `admin@panlasangpinoy.ph` | Ember & Rye (plus multi-venue access via venue switcher) | `/admin/dashboard` |
| Ops Admin | `ops@panlasangpinoy.ph` | Miso Modern | `/admin/dashboard` |
| Front of House | `foh@panlasangpinoy.ph` | Ember & Rye | `/admin/tables` |
| Kitchen | `kitchen@panlasangpinoy.ph` | Ember & Rye | `/admin/menu/86` |
| Diner | `diner1@example.com` | Customer portal | `/customer/dashboard` |

Guests need no account to discover venues, book, look up/reschedule/cancel a booking, join waitlists, or submit reviews.

## 2. Guest Flows

1. **Discover**: open `/restaurants`; filter by cuisine, price tier, capacity, or date/time availability; click a venue card or slot chip.
2. **Book**: on `/restaurants/{slug}` open **Reserve a table**, choose date, party size, time (15-minute slots), table/zone, enter email and optional name/phone/notes, submit. Keep the confirmation reference code.
3. **Look up**: click **My booking** in the top bar or open `/bookings/lookup`, enter reference code + email.
4. **Reschedule / Cancel**: on the confirmation page, reschedule re-validates table capacity and overlap on the server; cancel releases the table and slot buckets immediately.
5. **Waitlist**: on the venue detail **Reviews & Waitlist** tab, join the waitlist for a party size and preferred zone; track position at `/waitlist/{token}/position`.
6. **Review**: submit a star rating and comment; approved reviews appear on the venue page.

## 3. Front-of-House & Kitchen

- **Floor board** (`/admin/tables`): grouped by zone; transition tables (Available / Occupied / Cleaning / Reserved), view occupancy duration, assign an existing reservation or walk-in, filter by table/zone.
- **Reservations** (`/admin/reservations`): filter by search/date/status; confirm, seat, complete, cancel, no-show; create new reservation with available tables; export CSV.
- **Waitlist** (`/admin/waitlist`): add party, notify, promote to reservation, set position, remove.
- **Menu** (`/admin/menu`): filter, add/edit items, toggle 86 with reason, restore, archive.
- **Kitchen**: dashboard, menu, 86 list, inventory, purchase orders.

## 4. Admin

Admin role adds: tables/zones CRUD, staff invites and role changes, review moderation and replies, analytics (`/admin/analytics`), users (`/admin/users`), venue settings (`/admin/settings`: bio, party limits, platform policy, test email), inventory, purchase orders, venues directory (`/admin/restaurants`).

## 5. Super Admin

- **Overview**: `/superadmin/dashboard`.
- **Venues**: `/superadmin/organizations` — create venue, edit metadata, toggle active/listed status.
- **Administrators**: `/superadmin/users` — filter accounts, edit role/tenant/password, delete non-self accounts.
- **Audit log**: `/superadmin/audit-logs` — cross-tenant read-only log with PHT timestamps and CSV export.

## 6. Settings That Change Behavior

| Setting | Effect |
|---|---|
| `advance_booking_days` | Rejects bookings further ahead than the limit |
| `cancellation_cutoff_hours` | Blocks guest cancellation inside the cutoff before start time |
| `auto_confirm` | On: new bookings start confirmed; Off: start pending |
| `maintenance_mode` | Public booking form shows maintenance notice and blocks submissions; staff console stays available |
