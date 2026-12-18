# User Guide — Panlasang Pinoy

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

- **Root Navigation**: [README](../README.md)
- **Demo Runbook**: [DEMO-RUNBOOK](DEMO-RUNBOOK.md)
- **Presentation Script**: [PRESENTATION-SCRIPT](PRESENTATION-SCRIPT.md)

This guide is the click-by-click operating manual for the live site. Section 1 explains how to sign in and which account lands where. Section 2 maps the header and workspace navigation for every role. Section 3 indexes the desktop screenshot specimens. Section 4 walks through complete user journeys and names the exact button, link, destination URL, and screen message at every step.

## 1. Start Here: URL, Accounts, and How to Sign In

### 1.1 Open the site

Open https://panlasang-pinoy.lyra-on.top in any modern browser. The public landing page loads at `/` with a search box, featured venues, and top-bar actions. Local Docker runs identically at `http://localhost:8080`.

### 1.2 Which account do I use?

All seeded accounts use password **`DemoPass!2026`**. The login page is `/login`.

| Role | Email | Scope | Lands on after Sign in | First screen heading |
|---|---|---|---|---|
| Super Admin | `superadmin@panlasangpinoy.ph` | Platform-wide | `/superadmin/dashboard` | Platform overview |
| Admin | `admin@panlasangpinoy.ph` | Ember & Rye, plus multi-venue access via venue switcher | `/admin/dashboard` | Venue dashboard with cards and Recent audit activity |
| Ops Admin | `ops@panlasangpinoy.ph` | Miso Modern | `/admin/dashboard` | Miso Modern dashboard |
| Front of House | `foh@panlasangpinoy.ph` | Ember & Rye | `/admin/tables` | Floor board |
| Kitchen | `kitchen@panlasangpinoy.ph` | Ember & Rye | `/admin/menu/86` | 86 Board |
| Diner | `diner1@example.com` (also `diner2@example.com`, `diner3@example.com`) | Customer portal | `/customer/dashboard` | My reservations |
| Guest | No account | Public site | No redirect | Public landing page |

Guests need no account to discover venues, book a table, look up/reschedule/cancel a booking, join a waitlist, or submit a review.

### 1.3 Sign in, step by step

1. Open https://panlasang-pinoy.lyra-on.top and click **Staff / Console** at the top right. This opens `/login`. You can also go directly to `/login`. The page heading is **Sign in to your workspace**.
2. Type the account email in **Email address** and the password in **Password**. Both fields are labeled above the input boxes.
3. Click the **Sign in** button. On success the server redirects by role as listed in Section 1.2: Super Admin to `/superadmin/dashboard`, Admin/Ops Admin to `/admin/dashboard`, Front of House to `/admin/tables`, Kitchen to `/admin/menu/86`, and a diner to `/customer/dashboard`.
4. To prove rejection behavior, enter a wrong password. The page stays on `/login` and shows the red alert **Invalid email or password.** with no role hint.
5. To sign out from any staff console or diner header, click **Sign out** at the top right. (On public pages, the **Sign out** link appears in the auth header; if you open `/logout` directly, the page asks you to confirm with a red **Sign out** button or cancel with **Stay signed in**.)
6. After signing out, the browser returns to `/login?logged_out=1` with the green message **You have been signed out.** Any protected URL visited afterward redirects back to `/login`.
7. A guest can leave the login page by clicking the **venue directory** link or **Browse venues** in the auth header, both of which open `/restaurants`.

### 1.4 Public header pointers (guest and diner)

| On-screen control | Where it is | Destination / behavior |
|---|---|---|
| Brand **Panlasang Pinoy** | Top left | `/` public landing page |
| **Discover** | Top nav | `/restaurants` venue directory |
| **Lookup reservation** | Top nav button | Opens the **Lookup reservation** drawer with **Booking reference** and **Email address** fields and a **Find booking** button |
| Search input + **Search** button | Top bar | Submits to `/restaurants?q=...` |
| **Staff / Console** | Top right (guest) | `/login` |
| **Staff console** | Top right (signed-in staff) | Role landing dashboard |
| **My account** | Top right (signed-in diner) | `/user/dashboard` |
| Theme button | Top right | Cycles the four color themes |

The lookup drawer posts to `/bookings/lookup` and renders the matching reservation card with an **Open booking page** button that opens `/bookings/{reference}`. Wrong reference/email pairs show an inline error and stay in the drawer.

## 2. Navigation Map by Role

Public pages use the public top bar above. Staff and superadmin pages use the console shell: brand **Panlasang Pinoy Console** at top left, workspace links in the header, and actions at top right (**Public site** opens `/restaurants`; **Sign out** posts `/logout`; plus theme switcher and venue switcher when the account has more than one venue).

### 2.1 Workspace links for staff (Admin, Ops Admin, FOH, Kitchen)

Only links allowed by the signed-in role are rendered. Click any visible label to open its URL directly.

| Header label | URL | What opens |
|---|---|---|
| **Dashboard** | `/admin/dashboard` | Venue overview cards and recent audit activity |
| **Floor board** | `/admin/tables` | Zone-grouped tables with status actions |
| **Reservations** | `/admin/reservations` | Reservation queue with filters and row actions |
| **Waitlist** | `/admin/waitlist` | Queue entries with Notify, Promote, Remove |
| **Menu** | `/admin/menu` | Menu manager with Add item, 86, Archive |
| **Inventory** | `/admin/inventory` | Ingredients, stock movements, low-stock filter |
| **Purchase orders** | `/admin/purchase-orders` | Order list with Receive and New purchase order |
| **86 list** | `/admin/menu/86` | Sold-out dishes with Restore (Kitchen only when not Admin/FOH) |
| **Staff** | `/admin/staff` | Invite staff, Update role, Revoke (Admin) |
| **Reviews** | `/admin/reviews` | Pending moderation with Approve, Reject, Publish response (Admin) |
| **Analytics** | `/admin/analytics` | Peak booking hours and menu item sorting (Admin) |
| **Users** | `/admin/users` | New user, Filter, Edit (Admin) |
| **Settings** | `/admin/settings` | Platform booking policy, venue profile, mail transport (Admin) |

### 2.2 Workspace links for Super Admin

| Header label | URL | What opens |
|---|---|---|
| **Overview** | `/superadmin/dashboard` | Platform overview with Manage venues and Open audit log |
| **Venues** | `/superadmin/organizations` | Venue list with New venue, Edit, Public page |
| **Administrators** | `/superadmin/users` | Accounts table with Filter, Save, Delete |
| **Audit log** | `/superadmin/audit-logs` | Cross-tenant audit entries with Export CSV |

### 2.3 Diner portal pointers

| On-screen control | Destination |
|---|---|
| **My reservations** heading card with row action **Manage** | `/bookings/{reference}` for that booking |
| **Find a table** button | `/restaurants` |
| **Export my data** button | `/user/export` |

## 3. Screenshot Index

All 26 canonical routes have desktop, tablet, and mobile renders in `docs/specimens/screenshots/png/`. Desktop renders are linked below in journey order. Use these alongside Section 4.

| Desktop specimen | Route | Role |
|---|---|---|
| [01 Public landing](specimens/screenshots/png/01_public_landing_desktop.png) | `/` | Guest |
| [02 Directory](specimens/screenshots/png/02_restaurants_directory_desktop.png) | `/restaurants` | Guest |
| [03 Venue detail](specimens/screenshots/png/03_venue_ember_rye_desktop.png) | `/restaurants/ember-rye` | Guest |
| [04 Reserve tab](specimens/screenshots/png/04_venue_reserve_tab_desktop.png) | `/restaurants/ember-rye?tab=reserve` | Guest |
| [05 Waitlist join](specimens/screenshots/png/05_waitlist_join_desktop.png) | `/waitlist/tenant-ember-001/join` | Guest |
| [06 Login](specimens/screenshots/png/06_auth_login_desktop.png) | `/login` | All |
| [07 Admin dashboard](specimens/screenshots/png/07_admin_dashboard_desktop.png) | `/admin/dashboard` | Admin |
| [08 Floor board](specimens/screenshots/png/08_admin_tables_desktop.png) | `/admin/tables` | FOH / Admin |
| [09 Reservations](specimens/screenshots/png/09_admin_reservations_desktop.png) | `/admin/reservations` | FOH / Admin |
| [10 Waitlist console](specimens/screenshots/png/10_admin_waitlist_desktop.png) | `/admin/waitlist` | FOH / Admin |
| [11 Menu manager](specimens/screenshots/png/11_admin_menu_desktop.png) | `/admin/menu` | FOH / Admin |
| [12 86 board](specimens/screenshots/png/12_admin_menu_86_desktop.png) | `/admin/menu/86` | Kitchen / Admin |
| [13 Staff](specimens/screenshots/png/13_admin_staff_desktop.png) | `/admin/staff` | Admin |
| [14 Reviews](specimens/screenshots/png/14_admin_reviews_desktop.png) | `/admin/reviews` | Admin |
| [15 Settings](specimens/screenshots/png/15_admin_settings_desktop.png) | `/admin/settings` | Admin |
| [16 Admin users](specimens/screenshots/png/16_admin_users_desktop.png) | `/admin/users` | Admin |
| [17 Zones](specimens/screenshots/png/17_admin_zones_desktop.png) | `/admin/zones` | Admin |
| [18 Analytics](specimens/screenshots/png/18_admin_analytics_desktop.png) | `/admin/analytics` | Admin |
| [19 Inventory](specimens/screenshots/png/19_admin_inventory_desktop.png) | `/admin/inventory` | Admin / Kitchen |
| [20 Purchase orders](specimens/screenshots/png/20_admin_purchase_orders_desktop.png) | `/admin/purchase-orders` | Admin / Kitchen |
| [21 Venue directory admin](specimens/screenshots/png/21_admin_restaurants_desktop.png) | `/admin/restaurants` | Admin |
| [22 Superadmin dashboard](specimens/screenshots/png/22_superadmin_dashboard_desktop.png) | `/superadmin/dashboard` | Super Admin |
| [23 Superadmin venues](specimens/screenshots/png/23_superadmin_organizations_desktop.png) | `/superadmin/organizations` | Super Admin |
| [24 Superadmin accounts](specimens/screenshots/png/24_superadmin_users_desktop.png) | `/superadmin/users` | Super Admin |
| [25 Audit log](specimens/screenshots/png/25_superadmin_audit_logs_desktop.png) | `/superadmin/audit-logs` | Super Admin |
| [26 Customer dashboard](specimens/screenshots/png/26_customer_dashboard_desktop.png) | `/customer/dashboard` | Diner |

## 4. Step-by-Step User Journeys

Every step below starts from a named screen and ends with the exact next screen or URL. Screenshot links match Section 3.

### Journey A: Guest discovers a venue and books a table

Start at public landing `/` ([specimen 01](specimens/screenshots/png/01_public_landing_desktop.png)).

1. Click **Discover** in the top nav (or the hero button **View all venues**). Expected: `/restaurants` loads the directory with filter rail, venue cards, and live slot chips ([specimen 02](specimens/screenshots/png/02_restaurants_directory_desktop.png)). Use the top **Search** field or the filters to narrow results; results reload at `/restaurants?...`.
2. Click the **Ember & Rye** venue card (or its slot chip). Expected: `/restaurants/ember-rye` opens with the hero buttons **Reserve a table** and **Join waitlist**, plus tabs **Overview & Menu**, **Reserve a Table**, and **Reviews & Waitlist** ([specimen 03](specimens/screenshots/png/03_venue_ember_rye_desktop.png)).
3. Click **Reserve a table** (the page scrolls and switches to the reserve tab; direct URL `/restaurants/ember-rye?tab=reserve`). Expected: the **Select a table** panel and **Reservation details** form appear ([specimen 04](specimens/screenshots/png/04_venue_reserve_tab_desktop.png)).
4. In **Reservation details**, fill **Email address**, optional **Guest name**, **Phone**, **Party size**, **Date**, and **Time (PHT)** using the custom pickers, optionally pick one or more tables/zone chips, and add **Notes for the team**. Click **Request reservation**.
5. Expected: the browser opens `/bookings/{reference}` headed with the venue name, a status pill, and a copyable **Reference** code. For pending bookings the page says **This reservation is pending venue confirmation.** Reschedule and Cancel panels are shown with **Booking email** fields.
6. To book from the landing page instead, type a party, date, time, and party size in the hero quick-book bar and submit; it routes into the same venue reserve flow.

### Journey B: Guest or diner looks up, reschedules, or cancels a reservation

Starting screen: any public page, including `/` ([specimen 01](specimens/screenshots/png/01_public_landing_desktop.png)) or `/restaurants` ([specimen 02](specimens/screenshots/png/02_restaurants_directory_desktop.png)).

1. Click **Lookup reservation** in the top nav. Expected: the **Lookup reservation** drawer slides open with **Booking reference** and **Email address** fields.
2. Enter the reference and email used to book, then click **Find booking**. Expected: the drawer posts to `/bookings/lookup` and shows the reservation card (venue, status, reference, PHT date/time, party size, tables) with an **Open booking page** button. Invalid pairs remain in the drawer with an error alert.
3. Click **Open booking page**. Expected: `/bookings/{reference}` opens the reservation details page ([same layout as step 5 of Journey A]).
4. To reschedule, scroll to the **Reschedule** panel, enter **Booking email**, choose **New date**, **New time (PHT)**, and **Party size**, then click **Update reservation**. Expected: the page reloads with the green message **Reservation updated**, and a conflicting or over-capacity slot is rejected inline. The server re-validates capacity and overlap on every reschedule.
5. To cancel, use the **Cancel reservation** panel, enter **Booking email**, and click **Cancel reservation**. Confirm the dialog **Cancel this reservation and release the table?**. Expected: the page returns with **Reservation cancelled**, the status pill updates, and the table/slot is released for other diners immediately.
6. A signed-in diner can reach the same pages by clicking **My account** -> `/customer/dashboard` ([specimen 26](specimens/screenshots/png/26_customer_dashboard_desktop.png)) -> the row's **Manage** button -> `/bookings/{reference}`. From the diner dashboard, **Find a table** returns to `/restaurants` and **Export my data** opens `/user/export`.

### Journey C: Guest joins the waitlist and tracks position

Start at venue detail `/restaurants/ember-rye` ([specimen 03](specimens/screenshots/png/03_venue_ember_rye_desktop.png)).

1. Click **Join waitlist** in the venue hero (or switch to the **Reviews & Waitlist** tab and use its waitlist link). Expected: `/waitlist/ember-rye/join` loads the heading **Join the waitlist at Ember & Rye** with **Email address**, **Party size**, **Preferred zone**, and a **Join waitlist** button ([specimen 05](specimens/screenshots/png/05_waitlist_join_desktop.png)).
2. Fill the form and click **Join waitlist**. Expected: the success message **Joined the waitlist** appears and the page opens `/waitlist/{token}/position` headed **WAITLIST STATUS**, showing **Queue position**, **Estimated wait**, **Party size**, the Entry reference chip, and a **Leave waitlist** button.
3. To leave the queue, click **Leave waitlist** and confirm **Leave the waitlist queue?**. Expected: the message **Removed from waitlist** appears.

### Journey D: Guest submits a review, then Admin publishes it

Start at venue detail `/restaurants/ember-rye` ([specimen 03](specimens/screenshots/png/03_venue_ember_rye_desktop.png)).

1. Click the **Reviews & Waitlist** tab. Expected: the **Guest reviews** panel lists published reviews and the review submission form.
2. Fill the star rating and comment fields and submit. Expected: the message **Review submitted for moderation** appears; the review does not publish yet.
3. Now sign in as Admin at `/login` (Section 1.3) and land on `/admin/dashboard` ([specimen 07](specimens/screenshots/png/07_admin_dashboard_desktop.png)).
4. Click **Reviews** in the workspace nav. Expected: `/admin/reviews` lists pending items with **Approve**, **Reject**, and **Publish response** controls ([specimen 14](specimens/screenshots/png/14_admin_reviews_desktop.png)).
5. Click **Approve** (or **Reject**). Expected: the success message **Review approved and published.** (or **Review rejected and removed.**) replaces the item, and an approved review appears publicly on `/restaurants/ember-rye` under **Reviews & Waitlist**.

### Journey E: Front of House works the floor, reservations, and waitlist

Start at `/login` ([specimen 06](specimens/screenshots/png/06_auth_login_desktop.png)).

1. Sign in as `foh@panlasangpinoy.ph` / `DemoPass!2026`. Expected: redirect to `/admin/tables` headed **Floor board** ([specimen 08](specimens/screenshots/png/08_admin_tables_desktop.png)).
2. On **Floor board**, use the zone-grouped table cards: click **Mark available**, **Seat walk-in**, **Cleaning**, **Reserved**, or **Assign** to change a table state; click **Manage zones** for `/admin/zones` ([specimen 17](specimens/screenshots/png/17_admin_zones_desktop.png)) or **New table** for the table creation form; use **Filter** to narrow tables.
3. Click **Reservations** in the workspace nav. Expected: `/admin/reservations` ([specimen 09](specimens/screenshots/png/09_admin_reservations_desktop.png)) with **Export CSV**, **New reservation**, and **Filter**. Use row actions **Confirm**, **Seat**, **Complete**, **Cancel**, **No-show**, or **Edit** to move a booking through the lifecycle; **Edit** opens the **Edit reservation** panel with **Save reservation** and **Back to queue**.
4. Click **Waitlist** in the workspace nav. Expected: `/admin/waitlist` ([specimen 10](specimens/screenshots/png/10_admin_waitlist_desktop.png)) with **Add party**, **Filter**, and per-row **Notify**, **Promote** (date/time then **Confirm table**), **Set pos**, and **Remove**.
5. Confirm the header shows only FOH-permitted links (no Staff, Reviews, Analytics, Users, or Settings, which return 403 or are hidden). Click **Public site** to open `/restaurants`, then **Sign out** to see **You have been signed out.** on `/login?logged_out=1`. Visiting `/admin/tables` afterward redirects to `/login`.

### Journey F: Kitchen manages the 86 board and inventory

Start at `/login`.

1. Sign in as `kitchen@panlasangpinoy.ph` / `DemoPass!2026`. Expected: redirect to `/admin/menu/86` headed **86 Board** ([specimen 12](specimens/screenshots/png/12_admin_menu_86_desktop.png)).
2. Click **Restore** on a sold-out dish to put it back on the public menu, or click **Full menu** to open `/admin/menu` ([specimen 11](specimens/screenshots/png/11_admin_menu_desktop.png)) and use row action **86** with a reason to mark an item sold out.
3. Click **Inventory** in the workspace nav. Expected: `/admin/inventory` ([specimen 19](specimens/screenshots/png/19_admin_inventory_desktop.png)) with **Add ingredient**, **Filter**, and row **Record** (quantity delta plus reason) or **Archive**.
4. Click **Purchase orders**. Expected: `/admin/purchase-orders` ([specimen 20](specimens/screenshots/png/20_admin_purchase_orders_desktop.png)) with **New purchase order**, **Filter**, and row **Receive**.
5. Click **Sign out** when finished.

### Journey G: Admin manages menu, staff, reviews, analytics, and settings

Start at `/login` ([specimen 06](specimens/screenshots/png/06_auth_login_desktop.png)).

1. Sign in as `admin@panlasangpinoy.ph` / `DemoPass!2026`. Expected: redirect to `/admin/dashboard` ([specimen 07](specimens/screenshots/png/07_admin_dashboard_desktop.png)) showing venue cards, **Open public venue page** -> `/restaurants/ember-rye`, and **Recent audit activity**.
2. Click **Menu** in the workspace nav. Expected: `/admin/menu` ([specimen 11](specimens/screenshots/png/11_admin_menu_desktop.png)) with **86 board** (-> `/admin/menu/86`), **Add item** (drawer **Add menu item** with **Create item**), **Filter**, and row actions **86**, **Restore**, **Archive**, or **Edit** (drawer **Edit menu item** with **Save changes**).
3. Click **Analytics** in the workspace nav. Expected: `/admin/analytics` ([specimen 18](specimens/screenshots/png/18_admin_analytics_desktop.png)) with **Peak booking hours (UTC)** and **Menu items**. Type in the menu search field, pick **Sort items** and **Direction**, then click **Apply** to re-sort the table.
4. Click **Staff** in the workspace nav. Expected: `/admin/staff` ([specimen 13](specimens/screenshots/png/13_admin_staff_desktop.png)) with **Invite staff** (drawer **Invite staff member**, **Send invite**) and per-row **Update role** and **Revoke**.
5. Click **Users** in the workspace nav. Expected: `/admin/users` ([specimen 16](specimens/screenshots/png/16_admin_users_desktop.png)) with **New user** (drawer **New user**, **Create user**), **Filter**, and row **Edit**.
6. Click **Settings** in the workspace nav. Expected: `/admin/settings` ([specimen 15](specimens/screenshots/png/15_admin_settings_desktop.png)) with **Platform booking policy** (**Save policy**), **Venue profile** (**Save description**, **Save party limits**), and **Mail transport** (**Send test email**).
7. If the header shows the venue switcher (**Active venue** / **Switch**), choose another venue to rebind the console to that tenant. Click **Public site** to verify the public page, then **Sign out**.

### Journey H: Super Admin manages venues, accounts, and the audit log

Start at `/login` ([specimen 06](specimens/screenshots/png/06_auth_login_desktop.png)).

1. Sign in as `superadmin@panlasangpinoy.ph` / `DemoPass!2026`. Expected: redirect to `/superadmin/dashboard` headed **Platform overview** ([specimen 22](specimens/screenshots/png/22_superadmin_dashboard_desktop.png)) with buttons **Manage venues** and **Open audit log**, and cards including **Venue directory** and **Administrators**.
2. Click **Manage venues** (or **Venues** in the header). Expected: `/superadmin/organizations` ([specimen 23](specimens/screenshots/png/23_superadmin_organizations_desktop.png)) with **New venue** (drawer **New venue**, **Create venue**), per-row **Edit**, and **Public page**.
3. Click **Administrators** in the header. Expected: `/superadmin/users` headed **Accounts** ([specimen 24](specimens/screenshots/png/24_superadmin_users_desktop.png)) with **Filter**, inline role/venue/password fields, **Save**, and **Delete**. Clicking **Delete** opens a confirmation dialog naming the account; confirm to remove it, then verify the filtered list updates.
4. Click **Audit log** in the header. Expected: `/superadmin/audit-logs` ([specimen 25](specimens/screenshots/png/25_superadmin_audit_logs_desktop.png)) with newest-first entries and **Export CSV**.
5. Click **Sign out** when finished.

### Journey I: Verify changes across roles

1. Book as a guest in Journey A and note the reference, venue, date/time, and party size.
2. Sign in as `foh@panlasangpinoy.ph` and open **Floor board**. Expected: the booked table appears as Reserved or Occupied with the reservation shown; **Reservations** lists the new booking with **Confirm** or **Seat** actions.
3. Click **Seat** then **Complete** in **Reservations**, returning to **Floor board** to confirm the table status transitions and releases. Open **Waitlist** to see promoted or notified parties.
4. Sign in as `kitchen@panlasangpinoy.ph` and use **86 Board** -> **86** or **Restore**. Sign in as `admin@panlasangpinoy.ph` and check **Reviews** for the submitted review and **Analytics** for updated totals.
5. Sign in as `superadmin@panlasangpinoy.ph` and open **Audit log** to confirm the staff and guest actions were recorded with PHT timestamps.

## 5. Settings That Change Behavior

| Setting | Effect |
|---|---|
| `advance_booking_days` | Rejects bookings further ahead than the limit |
| `cancellation_cutoff_hours` | Blocks guest cancellation inside the cutoff before start time |
| `auto_confirm` | On: new bookings start confirmed; Off: start pending |
| `maintenance_mode` | Public booking form shows maintenance notice and blocks submissions; staff console stays available |
