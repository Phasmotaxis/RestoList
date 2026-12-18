# Presentation Script — Panlasang Pinoy

- **Root Navigation**: [README](../README.md)
- **Runbook**: [DEMO-RUNBOOK](DEMO-RUNBOOK.md)

All accounts use `DemoPass!2026`.

| Role | Email | Use |
|---|---|---|
| Guest | — | Discovery, booking, lookup, reschedule, cancel, waitlist, review |
| Front of House | `foh@panlasangpinoy.ph` | Floor board, reservations, waitlist |
| Kitchen | `kitchen@panlasangpinoy.ph` | 86 list, inventory, purchase orders |
| Admin | `admin@panlasangpinoy.ph` | Full venue operations + staff/menu/reviews/settings |
| Super Admin | `superadmin@panlasangpinoy.ph` | Venues, accounts, audit log |

## Act 1 — Diner Discovery (3 min)

1. `/restaurants` — show the sticky filter rail (cuisine, tier, capacity, date/time availability) and live slot chips on cards.
2. Open Ember & Rye — tabbed venue workspace: Overview & Menu, Reserve a table, Reviews & Waitlist.
3. Book a table; note the confirmation reference.
4. `/bookings/lookup` — enter code + email; show reschedule validation (conflict rejected) and cancel releasing the table.

## Act 2 — Front of House (3 min)

1. Sign in as `foh@panlasangpinoy.ph`; land on Floor board.
2. Transition a table through Available → Occupied → Cleaning → Available; assign a walk-in guest.
3. Reservations queue: confirm → seat → complete; show CSV export.
4. Waitlist: add party, notify, promote.

## Act 3 — Kitchen & Admin (4 min)

1. Sign in as `kitchen@panlasangpinoy.ph`; nav shows Dashboard, Menu, Inventory, Purchase orders, 86 list only.
2. Sign in as `admin@panlasangpinoy.ph`; add a menu item, toggle 86, edit staff role, moderate a review, update settings.
3. Show venue switcher in the console header; switch to another venue assigned to the account.

## Act 4 — Super Admin (2 min)

1. Sign in as `superadmin@panlasangpinoy.ph`.
2. Venues: create and edit a venue, toggle suspension/listing.
3. Administrators: update role/tenant.
4. Audit log: show immutable entries and CSV export.

## Architecture Talking Points

- Native PHP 8.3, strict types, zero frameworks, zero CDNs, strict CSP.
- MySQL primary with SQLite fallback; clean seeder shared across local, remote, and SQLite.
- Server-side table/slot integrity; capacity and overlap checks; atomic release on cancel/complete.
- Platform settings enforced at runtime; bitmask RBAC with role-aware navigation.
- Clean-room UI: zero inline styles or event handlers; original SVG artwork.
