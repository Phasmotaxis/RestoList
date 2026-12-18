# Presentation Script - Panlasang Pinoy

- **Root Navigation**: [README](../README.md)
- **Demo Runbook**: [DEMO-RUNBOOK](DEMO-RUNBOOK.md)
- **User Guide**: [USER-GUIDE](USER-GUIDE.md)
- **Design System**: [DESIGN](DESIGN.md)

This script is written for a live defense demo. Move at whatever pace the room needs.

## How to Read Each Scene

Every scene uses the same blocks:

- **SAY**: the exact spoken lines. You can read these verbatim or paraphrase naturally.
- **DO**: the exact clicks, typing, and keyboard actions.
- **MOUSE HIGHLIGHT**: where to put the cursor so the audience sees the detail you are describing. Use one of these moves:
  - **Point**: move the cursor onto the element and stop.
  - **Circle**: trace the border of the element once with the cursor.
  - **Park**: leave the cursor just beside the element while you speak.
  - **Underline**: sweep the cursor along a line of text from left to right.
- **SHOW**: the specific labels, values, and behaviors the audience should notice.
- **IF IT IS SLOW**: the exact narration to speak while a page, form submit, or live update is still working. These lines are written to sound intentional, not improvised.
- **IF IT FAILS**: the recovery move and the exact line to say while recovering.

## Presenter Preflight

Run these checks before the audience arrives. Do not run them during the demo.

1. Start the local stack from the project root:
   ```bash
   docker compose up -d
   ```
2. Confirm the app responds at `http://localhost:8080`.
3. Reset the clean dataset to a deterministic state:
   ```bash
   python3 dev/scripts/py/seed_clean.py --local --sqlite
   ```
4. Open Window A in a normal browser window at `http://localhost:8080`. This window stays signed out as a guest for the public journey.
5. Open Window B in a private/incognito window at `http://localhost:8080/login`. Use this window for staff accounts. Sign out between staff roles.
6. In both windows, set the theme selector to **Panlasang Pinoy (Warm Heritage)** before starting.
7. Set browser zoom so the page is readable from the back of the room. Keep one consistent zoom level in both windows.
8. Close notifications, chat tabs, and unrelated windows. Keep a scratch note open with the demo values below and the booking reference as it is generated.

### Demo Accounts

All seeded accounts use password `DemoPass!2026`.

| Role | Email | Landing |
|---|---|---|
| Guest | No account needed | `/` |
| Front of House | `foh@panlasangpinoy.ph` | `/admin/tables` |
| Kitchen | `kitchen@panlasangpinoy.ph` | `/admin/menu/86` |
| Admin | `admin@panlasangpinoy.ph` | `/admin/dashboard` |
| Super Admin | `superadmin@panlasangpinoy.ph` | `/superadmin/dashboard` |
| Ops Admin (optional) | `ops@panlasangpinoy.ph` | `/admin/dashboard` |
| Diner (optional) | `diner1@example.com` | `/customer/dashboard` |

### Fixed Demo Values

Use the same values throughout so every screen stays consistent:

- Guest booking email: `diner1@example.com`
- Guest booking name: `Casey Diaz`
- Guest booking phone: `09170000000`
- Guest booking notes: `Window seat if available`
- Venue for the main flows: **Ember & Rye** (`/restaurants/ember-rye`)
- Party size for booking: `2 guests`
- Time for booking: `7:00 PM` and `:00` in the time picker
- New menu item for Admin: `Sizzling Bangus Sisig`, price `420`, category `Mains`, dietary tag `gluten-free`, allergen tag `fish`
- Invite email for Admin staff demo: `newfoh@panlasangpinoy.ph`
- New venue for Super Admin: `Dalisay Kitchen`, slug `dalisay-kitchen`, cuisine `Filipino Heritage`, location `Tagaytay`

### Reset If the Demo State Gets Messy

Run the seeder again outside the demo if a scene breaks state:

```bash
python3 dev/scripts/py/seed_clean.py --local --sqlite
```

Then reload both windows and sign in again where needed.

## Long-Wait Narration Bank

Use these lines when any page load, form submit, or live update takes a long time. Pick the line that matches what the screen is doing.

- **Login narration**: "While the server verifies the password hash, it is also starting a session, rotating the session identifier, and writing an audit entry for the sign-in. The interface waits for that server confirmation before moving to the next screen."
- **Booking submit narration**: "This submit is doing the real work on the server: validating the CSRF token, snapping the time to a quarter-hour slot, checking table capacity and overlap inside a transaction, and writing the reservation plus its slot buckets. The browser is deliberately not changing the page until the server returns a success response."
- **Live slot chip narration**: "The slot chips are fetched from the availability endpoint for the selected date and party size. Each chip reflects server-side table and slot data, not a hardcoded label in the template."
- **Console action narration**: "The console uses the same server endpoints as the rest of the app. The page updates after the response comes back, which is why the status pill changes only when the write is confirmed."
- **Theme or page render narration**: "The theme is resolved on the server from the theme cookie and written onto the document root, so the page paints directly in the selected palette without a client-side theme flash."
- **External proof narration**: "Every write in this system also lands in the audit log with the venue, actor, action, entity, and recorded time converted to Philippine time."

## Opening Scene - Framing the Project

**SAY:**
"Good morning. I am presenting Panlasang Pinoy, an enterprise information management system for independent restaurant reservations. The problem I started with is simple: small and mid-sized dining rooms still coordinate reservations through phone calls, chat messages, and paper floor notes, which makes double bookings, missed waitlist guests, and kitchen stock surprises hard to prevent. Panlasang Pinoy brings discovery, booking, front-of-house operations, kitchen service controls, venue administration, and platform governance into one web application."

"My build is clean-room PHP 8.3 with strict types, a clean-room MVC structure, zero external backend frameworks, zero runtime CDNs, and a dual-database design that runs on MySQL with a local SQLite fallback. Every dropdown, calendar, time picker, stepper, checkbox, and radio control is rendered with HTML, CSS, and JavaScript rather than browser-default widgets. The presentation follows one guest journey, then shows how each staff role acts on the same data. I will move from the public diner, to front of house, to kitchen and venue admin, and finally to the platform super admin."

**DO:** Stay on the home page in Window A. Do not click yet.

**MOUSE HIGHLIGHT:** Park the cursor on the brand at the top left, then circle the hero headline, then point at the four-photo gallery.

**SHOW:** The brand **Panlasang Pinoy**, the headline **Find an open table without the phone tag.**, and the four local food photographs in the hero gallery.

**IF IT IS SLOW:** Use the "Theme or page render narration" line from the narration bank while the landing page paints.

**IF IT FAILS:** If the page is blank, click the address bar, type `http://localhost:8080`, and press Enter. Say: "Let me reload the local entry point."

## Scene 1 - Home Page, Local Media, and the Four Themes

**SAY:**
"On the landing page, the hero gives a guest a direct search path: cuisine or city, party size, date, and time. The four photographs beside it are local Wikimedia Commons food photographs packaged with the app, not remote hotlinks. Each image is stored under `src/public/assets/images` with its attribution recorded in `ATTRIBUTION.txt`, which keeps the interface self-sufficient in an offline evaluation environment."

"The header also carries the theme switcher, rendered as a custom dropdown listbox rather than a browser-native select. The platform ships four palettes. The default is Panlasang Pinoy, a warm heritage light theme. The others are Manila Bistro, Katipunan Grill, and Midnight Salo-Salo, which is the dark theme. The selection is stored in a cookie, resolved on the server, and applied through CSS custom properties."

**DO:**
1. Click the theme dropdown in the top right of Window A to open the custom listbox.
2. Select **Manila Bistro (Light)**. Pause and let the page recolor.
3. Click the theme dropdown and select **Katipunan Grill (Rustic Smokehouse)**. Pause.
4. Click the theme dropdown and select **Midnight Salo-Salo (Dark)**. Pause.
5. Reload the page to show persistence.
6. Switch the dropdown back to **Panlasang Pinoy (Warm Heritage)** for the next scenes.

**MOUSE HIGHLIGHT:** Circle the theme dropdown before clicking. When Midnight Salo-Salo is active, sweep the cursor across the top bar and hero card, then park on the dropdown text **Midnight Salo-Salo (Dark)**.

**SHOW:** The four exact option labels: **Panlasang Pinoy (Warm Heritage)**, **Manila Bistro (Light)**, **Katipunan Grill (Rustic Smokehouse)**, and **Midnight Salo-Salo (Dark)**. Show that the selected theme survives a reload. Show the four credited food photos in the hero gallery.

**IF IT IS SLOW:** Say: "The theme change is local CSS token switching, and the reload also proves the choice is persisted in a cookie and resolved on the server."

**IF IT FAILS:** If the dropdown does not change the theme, press Escape or click outside, then choose the option again and reload. Say: "I will refresh the page so the server-resolved theme cookie is applied on load."

## Scene 2 - Hero Pickers and Find Tables

**SAY:**
"The hero booking widget uses the same accessible picker modals as the venue booking form. Party size opens a list of large option buttons. Date opens a calendar modal built from server-rendered markup. Time opens a two-column picker with the hour and the quarter-hour windows. All three are custom HTML, CSS, and JavaScript controls that feed hidden inputs, and each field keeps a plain HTML fallback inside a `noscript` block, so the form still works if JavaScript is unavailable."

**DO:**
1. Click the **Party size** button showing **2 People**.
2. In the modal titled **Party size**, click **4 guests**, then click **Done**.
3. Click the **Date** button. In the calendar modal titled **Pick a date**, click the right arrow for the next month, click a date in that month, then click **Done**.
4. Click the **Time** button. In the modal titled **Pick a time**, click **7 PM** in the Hour column, click the **:00** option in the quarter-hour column, then click **Done**.
5. Leave the search field blank, or type `Ember` if you want a narrower result set.
6. Click **Find tables**.

**MOUSE HIGHLIGHT:** Circle the **Party size**, **Date**, and **Time** buttons in order. Inside each modal, underline the modal title, point at the selected option, then park on **Done**.

**SHOW:** The modal titles **Party size**, **Pick a date**, and **Pick a time**. Show the labels **Hour** and the quarter-hour options **:00**, **:15**, **:30**, and **:45**. Show that the hidden values update visibly on the trigger buttons.

**IF IT IS SLOW:** Say: "These modals are part of the shared partials rendered with the page. They do not call an external widget library, and the form submission will carry the selected values into the directory query string."

**IF IT FAILS:** If a modal does not open, click the trigger again and check that the button shows a focus ring. If a date is rejected because it is in the past, choose a later date in the calendar. Say: "Let me choose an available future date so the calendar validation stays happy."

## Scene 3 - Discovery Filter Rail, Dietary Modal, and Live Slot Chips

**SAY:**
"Find tables lands on the venue directory. The left rail is sticky so filters stay reachable while the results scroll. Every filter maps to a query parameter: search, cuisine, price tier, date, time in Philippine time, party size, minimum table capacity, and dietary preference. Every dropdown, the calendar field, the time picker, the number steppers, and the dietary checkboxes are custom HTML, CSS, and JavaScript controls. The cuisine and price dropdowns auto-submit, while the full form also has Apply and Reset controls."

"Each venue card ends with live slot chips. Those chips are fetched from the venue availability endpoint using the selected date and party size. They are not static labels. The server checks table and slot data before returning the chips."

**DO:**
1. Circle the filter rail from top to bottom.
2. Click the **Cuisine** dropdown and choose **Japanese Izakaya**. Let the page auto-submit and show the filtered result.
3. Click **Reset filters** in the page header.
4. Click the **Price tier** dropdown and choose **₱₱₱**. Let it auto-submit, then click **Reset filters** again.
5. Click the **Date** field to open the custom calendar modal titled **Pick a date**, then close it with the **×** control.
6. Click **Time (PHT)** to open the custom **Pick a time** modal, choose **7 PM** and **:30**, then click **Done**. The trigger shows **7:30 PM**.
7. Use the **Party size** stepper's `+` and `−` buttons to show the custom number control, then return it to its starting value. Do the same with **Minimum table capacity**.
8. Click the **Dietary** button. In the modal titled **Dietary preferences**, check **Vegan** and **Gluten-free** with the custom checkboxes, then click **Done**.
9. Click **Apply filters**.
10. Point at the active filter summary, the updated venue count line **N venues match your filters.**, and the result cards.
11. Click **Reset filters**.
12. Hover over the slot chips on the **Ember & Rye** card. Do not click yet.

**MOUSE HIGHLIGHT:** Trace the filter rail with the cursor. On each custom dropdown and modal, point at the opened control. When the dietary modal opens, underline the custom checkboxes and park on **Done**. On the results, circle the **Ember & Rye** card, then point at its slot chips and its **View tables** button.

**SHOW:** The filter labels **Search**, **Cuisine**, **Price tier**, **Date**, **Time (PHT)**, **Party size**, **Minimum table capacity**, **Dietary**, **Apply filters**, and **Reset filters**. Show the custom **Pick a date** and **Pick a time** modals, the number steppers, the modal title **Dietary preferences** with the options **Vegan**, **Vegetarian**, and **Gluten-free**, and the live slot chips below each venue card.

**IF IT IS SLOW:** Use the "Live slot chip narration" line. Say: "While the chips resolve, notice the cards are already server-rendered; the chip fetch only adds availability for the current date and party size."

**IF IT FAILS:** If a chip request fails, say: "The venue cards remain usable because the chip area is progressive enhancement. I can open the venue detail directly with View tables." Then click **View tables** on **Ember & Rye**.

## Scene 4 - Venue Detail and Categorized Menu

**SAY:**
"Ember & Rye is one of eight clean-room seeded venues in the dataset. The hero shows the cuisine, price tier, location, venue description, operating schedule, phone, parking, party bounds, rating, and the two primary actions: Reserve a table and Join waitlist. Under it, the venue workspace is split into three tabs: Overview and Menu, Reserve a Table, and Reviews and Waitlist."

"The menu is grouped by category from server data. Items carry prices in centavos in the database and are formatted as pesos in the view. Dietary and allergen tags are also stored as structured fields, which is what powers the directory's dietary filter."

**DO:**
1. Click **View tables** on the Ember & Rye card if not already there.
2. On `/restaurants/ember-rye`, point to the venue meta and the two hero buttons.
3. Scroll through **Overview & Menu** and pause on the menu categories.
4. Click the **Reserve a Table** tab.

**MOUSE HIGHLIGHT:** Point at the venue name **Ember & Rye** and its rating. Circle the tab row. Sweep down the menu categories, then park on the **Reserve a Table** tab before clicking it.

**SHOW:** The tabs **Overview & Menu**, **Reserve a Table**, and **Reviews & Waitlist**. Show menu categories such as **Grill**, **Vegetables**, **Sides**, and **Dessert**, with items like **Charred Ribeye** and **Ember Cauliflower**.

**IF IT IS SLOW:** Say: "The venue page is rendered from the relational venue, menu, table, and review records. The tab switch is client-side progressive enhancement over panels that already exist in the page."

**IF IT FAILS:** If the venue page shows a not-found state, go to `/restaurants` and click **Ember & Rye** again. Say: "Let me return to the directory and open the venue from the clean seed row."

## Scene 5 - Booking with Pickers and Server-Side Validation

**SAY:**
"Reservation creation is intentionally pessimistic on the client. The browser does not remove a table or claim a slot until the server confirms the write. On the server, the booking flow validates the CSRF token, checks the venue's party limits, checks the advance booking window and maintenance mode, snaps the start time to a quarter-hour interval, verifies table capacity and overlap inside a transaction, and writes the reservation plus its reservation slot rows. A unique constraint on the slot table is the final guard against two requests claiming the same table and slot."

**DO:**
1. Under **Select a table**, click the custom selection card for **D2** with **seats 4** in the **Dining Room**. If D2 is disabled, choose another available table you can name out loud.
2. In the **Reservation details** panel, type `diner1@example.com` into **Email address**.
3. Type `Casey Diaz` into **Guest name**.
4. Type `09170000000` into **Phone**.
5. Click the **Party size** button and choose **2 guests**, then **Done**.
6. Click the **Date** button, choose a future date in the calendar modal, then **Done**.
7. Click the **Time (PHT)** button, choose **7 PM** and **:00**, then **Done**.
8. Type `Window seat if available` into **Notes for the team**.
9. Click **Request reservation**.

**MOUSE HIGHLIGHT:** Circle the selected table radio and its **seats 4** label. Sweep the form fields from top to bottom. In each picker, point at the chosen option. Before clicking **Request reservation**, park the cursor beside the button while you say the server validation line.

**SHOW:** The selected table **D2 · seats 4**, the fields **Email address**, **Guest name**, **Phone**, **Party size**, **Date**, **Time (PHT)**, **Notes for the team**, and the submit button **Request reservation**.

**IF IT IS SLOW:** Use the "Booking submit narration" line. Add: "The request is in flight; I am letting the server finish its transaction instead of optimistically editing the page."

**IF IT FAILS:** If the server returns a validation error, read the error message under the form, choose another available table or another quarter-hour time, and submit again. Say: "This is the server rejecting the request and returning a field-level message. I will adjust the table or time and retry." If the session expired, reload the venue page and submit again.

## Scene 6 - Confirmation Reference and Reschedule Validation

**SAY:**
"On success, the app redirects to the reservation confirmation page with a reference code. Because auto-confirm is off in the seeded policy, the status is Pending, which tells the guest the venue still needs to confirm the booking. The same page carries the guest self-service controls: reschedule and cancel. Both require the booking email, and the server re-validates capacity and overlap on reschedule rather than trusting the browser."

"The first reschedule attempt I will make is deliberately beyond the configured advance booking window. The server should reject it and return a field-level error, showing that the policy is enforced at runtime."

**DO:**
1. On the confirmation page, click the reference code chip to copy it. Paste it into your scratch note.
2. Point at the status pill and the key-value details.
3. In the **Reschedule** panel, type `diner1@example.com` into **Booking email**.
4. Click the custom **New date** field to open the **Pick a date** calendar modal, navigate to a date well outside the configured advance window, and click **Done**.
5. Keep the current time and party size, then click **Update reservation**.
6. Point at the error message.
7. Open the custom **New date** modal again, choose the originally booked date, and click **Done**. Open the custom **New time (PHT)** modal, choose **7:30 PM**, and click **Done**. Then click **Update reservation**.
8. Verify the success message **Reservation updated** and the updated booking details.

**MOUSE HIGHLIGHT:** Circle the reference code chip and the **Pending** status pill. When the server error appears, underline the error text. When the updated confirmation succeeds, point at the updated time in the details list.

**SHOW:** The **Reference** row, **Date and time (PHT)**, **Party size**, **Email**, and **Notes** fields, plus the forms **Reschedule** and **Cancel reservation**. Show the field error on the out-of-window date, then show the successful update message **Reservation updated**.

**IF IT IS SLOW:** Say: "The reschedule endpoint is re-running the same capacity, overlap, and policy checks as the original booking, then it swaps the reservation slot rows atomically."

**IF IT FAILS:** If the out-of-window date is not rejected, use the **New date** control to pick a date beyond the visible limit in another month and submit again. If the in-window reschedule reports a conflict, choose **7:45 PM** instead and say: "The overlap guard is doing its job; I will pick another open bucket." If the error message mentions the email, re-enter `diner1@example.com` exactly.

## Scene 7 - Booking Lookup Drawer and Adversarial Email Check

**SAY:**
"Guests do not need an account to return to a booking. The public header exposes Lookup reservation, which opens a drawer asking for the booking reference and the email used to reserve. The lookup is intentionally strict on both pieces of information, so a reference alone is not enough to view the booking."

**DO:**
1. Click **Lookup reservation** in the top navigation bar.
2. Type the saved reference code into **Booking reference**.
3. Type `diner1@example.com` into **Email address**.
4. Click **Find booking**.
5. Point at the result card, then close the drawer.
6. Reopen **Lookup reservation**, enter the same reference with the wrong email, for example `wrong@example.com`, and click **Find booking**.
7. Point at the error state, then close the drawer.

**MOUSE HIGHLIGHT:** Circle the **Lookup reservation** button in the top bar, then the drawer title **Lookup reservation**. In the drawer, point at the two fields and the **Find booking** button. Park on the error message on the wrong-email attempt.

**SHOW:** The drawer title **Lookup reservation**, fields **Booking reference** and **Email address**, button **Find booking**, and the exact error message **Email does not match this booking.** with the wrong email.

**IF IT IS SLOW:** Say: "The lookup posts the reference and email to the server. The drawer waits for the server response and then renders either the booking card or an error in the result region."

**IF IT FAILS:** If the result is not found, re-copy the reference from the confirmation page and re-enter the exact booking email. Say: "I will use the confirmation page reference and the exact email from the reservation."

## Scene 8 - Cancel Reservation and Slot Release

**SAY:**
"Cancellation uses a custom HTML, CSS, and JavaScript confirmation dialog instead of the browser's built-in confirm box. On the server, cancelling writes the status change and releases the linked table and slot rows atomically, so the availability view can offer that table again. The guest still has to provide the booking email."

**DO:**
1. Return to the confirmation page if needed.
2. In the **Cancel reservation** panel, type `diner1@example.com` into **Booking email**.
3. Click **Cancel reservation**.
4. In the confirmation dialog, read the message **Cancel this reservation and release the table?** and click **Confirm**.
5. Wait for the success message and the status pill to change to **Cancelled**.

**MOUSE HIGHLIGHT:** Circle the **Cancel reservation** panel and the red **Cancel reservation** button. In the confirmation dialog, underline the message and park on the confirm button before clicking it.

**SHOW:** The red button **Cancel reservation**, the custom confirmation dialog text **Cancel this reservation and release the table?**, the success message **Reservation cancelled successfully**, and the updated **Cancelled** status pill.

**IF IT IS SLOW:** Say: "The cancel request is releasing the reservation table links and slot buckets inside the same transaction, which is why the availability screen can reuse that table."

**IF IT FAILS:** If the cancel button does nothing, check that **Booking email** is filled and matches the booking email. If the confirmation dialog was dismissed, click **Cancel reservation** again. Say: "I will re-open the confirmation dialog and confirm the release."

## Scene 9 - Guest Waitlist Join, Position, and Leave

**SAY:**
"When a guest cannot find a table, the venue page offers a waitlist path that does not require an account. The public waitlist form captures the email, party size, and preferred zone, with a custom number stepper and a custom zone dropdown. After joining, the guest receives an entry reference and a live queue position. The position is computed from the waiting queue, and the guest can leave the queue from the same page through a custom confirmation dialog."

**DO:**
1. Open `http://localhost:8080/restaurants/ember-rye` in Window A.
2. Click the **Reviews & Waitlist** tab.
3. Click **Join waitlist**.
4. On the waitlist form, type `diner1@example.com` into **Email address**.
5. Use the **Party size** stepper `+` and `−` buttons to set it to `2`.
6. Choose **Terrace** in the **Preferred zone** dropdown.
7. Click **Join waitlist**.
8. Point at the queue position card, party size, and entry reference.
9. Click **Leave waitlist**. In the custom confirmation dialog **Leave the waitlist queue?**, click **Confirm** and wait for the toast **Successfully removed from waitlist** and the status pill **Cancelled**.

**MOUSE HIGHLIGHT:** Circle the **Reviews & Waitlist** tab, point at the **Join waitlist** button, then sweep the waitlist form fields. On the tracking page, circle the **Queue position** stat and park on the **Entry reference** chip. Before cleanup, point at **Leave waitlist**.

**SHOW:** The tab **Reviews & Waitlist**, the form buttons **Join waitlist** and **Leave waitlist**, the **Queue position** stat card, **Party size**, the **Entry reference** chip, and the status pill **Cancelled** after leaving.

**IF IT IS SLOW:** Say: "The join endpoint inserts the waitlist entry, assigns its queue position, and returns the tracking token. The tracking page renders the entry by token, not by exposing internal database ids."

**IF IT FAILS:** If the form reports a validation error, check the email format and party size, then submit again. If the tracking page does not show, use the browser Back button and rejoin. Say: "I will submit the waitlist form again with the same demo email and party size."

## Scene 10 - Submit a Review for Moderation

**SAY:**
"Reviews also go through the server. A guest submits a rating, email, optional booking reference, and comment. New reviews are stored as pending, so they do not appear on the public venue page until a venue admin approves them. That moderation gate is why the review I submit now will become visible after the Admin scene."

**DO:**
1. On `/restaurants/ember-rye`, stay on or click the **Reviews & Waitlist** tab.
2. Scroll to **Write a review**.
3. Open the **Rating** dropdown and choose **★★★★★ (5)**.
4. Type `diner1@example.com` into **Email address**.
5. Leave **Reservation reference (optional)** blank.
6. Type `Excellent service and a beautifully paced dinner with thoughtful staff.` into **Your review**.
7. Click **Submit review**.
8. Point at the inline moderation notice **Thanks! Your review is awaiting staff approval before being published.** The page does not reload, and the review does not appear in the public list yet.

**MOUSE HIGHLIGHT:** Circle the **Write a review** heading, point at the star rating dropdown, underline the textarea text, then park on **Submit review**. After submit, point at the inline moderation notice.

**SHOW:** The heading **Write a review**, fields **Rating**, **Email address**, **Reservation reference (optional)**, **Your review**, the button **Submit review**, and the inline notice **Thanks! Your review is awaiting staff approval before being published.**

**IF IT IS SLOW:** Say: "The review submission is being written with the guest email and optional reservation reference, and the server returns a moderation state rather than publishing it directly."

**IF IT FAILS:** If the form rejects the submission, check the rating and email, then submit again. If rate limiting triggers, say: "The submission guard is active; I will use the seeded pending review during moderation instead." Remember that fallback for the Admin review scene.

## Scene 11 - Front of House Sign-In and Role-Aware Navigation

**SAY:**
"I now switch to the staff console in the private window. Front of House signs in and lands directly on the floor board. Notice the navigation is role-aware: Front of House sees Dashboard, Floor board, Reservations, Waitlist, and Menu. The admin-only workspace links such as Staff, Reviews, Analytics, Users, and Settings are not rendered for this role. That is both a usability choice and a security boundary, and the server middleware enforces the same boundary on direct requests."

**DO:**
1. In Window B, open `http://localhost:8080/login`.
2. Type `foh@panlasangpinoy.ph` into **Email address**.
3. Type `DemoPass!2026` into **Password**.
4. Click **Sign in**.
5. Let the floor board load. Point across the workspace navigation.
6. Point at the header theme dropdown and the venue pill or switcher area.

**MOUSE HIGHLIGHT:** In the login form, circle **STAFF & CONSOLE ACCESS** and **Sign in to your workspace**, then point at the **Sign in** button. On the floor board, sweep from left to right across the console navigation and park on **Floor board**.

**SHOW:** The login heading **Sign in to your workspace**, button **Sign in**, console brand **Panlasang Pinoy Console**, navigation items **Dashboard**, **Floor board**, **Reservations**, **Waitlist**, **Menu**, and the absence of **Staff**, **Reviews**, **Analytics**, **Users**, and **Settings**.

**IF IT IS SLOW:** Use the "Login narration" line. Add: "Once the session is created, the role mask drives both the redirect target and the navigation rendered in the console header."

**IF IT FAILS:** If sign-in returns an error, re-enter the exact email `foh@panlasangpinoy.ph` and password `DemoPass!2026`. If login throttling activated from repeated failures, wait and use a fresh browser profile, or reset with the seeder outside the demo. Say: "Let me verify the demo email and password and submit the sign-in again."

## Scene 12 - Floor Board Transitions and Walk-In Assignment

**SAY:**
"The floor board groups tables by dining zone and shows each table's current status, seats, and any active reservation. Status transitions write to the database instead of only changing the card color. I will cycle a table from available to occupied, to cleaning, and back to available, then assign a walk-in guest to another table."

**DO:**
1. In the **Terrace** zone, find table **T2** and click **Seat walk-in**. Let the card update to **Occupied**.
2. On **T2**, click **Cleaning**. Let the card update to **Cleaning**.
3. On **T2**, click **Mark available**. Let the card update to **Available**.
4. In the **Dining Room** zone, find table **D1**.
5. Open its **Assign guest or edit** disclosure.
6. Leave the **Link existing reservation** dropdown at **Walk-in below**.
7. Use the **Walk-in party** number stepper's `+` and `−` buttons to set it to `2`.
8. Type `Demo Walk-in` into **Guest name**.
9. Type `walkin@example.com` into **Guest email**.
10. Click **Assign**. Let the floor board update the card with the new reservation info.

**MOUSE HIGHLIGHT:** Circle the **Floor board** title. On **T2**, point at the status pill before each click, then point at the button you are about to press. On **D1**, trace the **Assign guest or edit** disclosure, point at the **Walk-in below** dropdown, then underline the filled guest fields and park on **Assign**.

**SHOW:** The zone headings **Dining Room**, **Terrace**, and **Chef's Counter**. Show buttons **Seat walk-in**, **Cleaning**, **Mark available**, the disclosure **Assign guest or edit**, fields **Link existing reservation**, **Walk-in party**, **Guest name**, **Guest email**, and button **Assign**. Show the new reservation reference and guest email on the **D1** card after assignment.

**IF IT IS SLOW:** Use the "Console action narration" line. Add: "The status change is a server write; the card reflects the confirmed response."

**IF IT FAILS:** If a table action reports a conflict because the table already has an active reservation, choose a different available table such as **T1** or **D2** and repeat. If the walk-in assignment reports an error, check that the party size fits the table and the email is valid. Say: "I will pick a free table with capacity for the walk-in party and assign again."

## Scene 13 - Reservations Queue, CSV Export, and Walk-In Cleanup

**SAY:**
"The Reservations workspace lists bookings with reference, Philippine time, party, guest, tables, status, and contextual actions. The row actions change with the status: a pending booking can be confirmed, a confirmed booking can be seated, and a seated booking can be completed, which releases the tables. The queue also supports filters, a New reservation drawer, and CSV export. Export cells are neutralized against spreadsheet formula injection."

"I will move the seeded pending booking through Confirm, Seat, and Complete, then complete the walk-in reservation created on the floor board so the demo state stays clean."

**DO:**
1. Click **Reservations** in the console navigation.
2. Point at the filters and the **Export CSV** button. Notice the **Date (UTC)** field opens the custom calendar modal and **Status** is a custom dropdown.
3. Find the pending row for **diner1@example.com** with table **C1** and the seeded upcoming status.
4. Click **Confirm**. Let the status become **Confirmed**.
5. Click **Seat**. Let the status become **Seated**.
6. Click **Complete**. In the confirmation dialog, read **Complete this visit, release the tables, and settle the bill?** and click **Complete**.
7. Find the walk-in row you created in Scene 12 for **walkin@example.com**.
8. Complete the walk-in through whatever action its status shows: if **Confirm** is shown, click Confirm then Seat then Complete; if **Seat** is shown, click Seat then Complete; if **Complete** is shown, click Complete and confirm. If it is already completed, point at its completed status.
9. Point at **Export CSV**.

**MOUSE HIGHLIGHT:** Circle the **Reservations** heading. Underline the **Export CSV** button and the filter panel. On the pending row, point at the **Pending** pill and then at each action button before clicking it. After completion, point at the **Completed** pill. Park on the walk-in row while cleaning it up.

**SHOW:** The page heading **Reservations**, button **Export CSV**, drawer trigger **New reservation**, filters **Search reference, email, notes**, **Date (UTC)**, **Status**, the **Filter** button, the row actions **Confirm**, **Seat**, **Complete**, **Cancel**, **No-show**, **Edit**, and the status pills changing from **Pending** to **Confirmed** to **Seated** to **Completed**.

**IF IT IS SLOW:** Say: "The status transition endpoint checks the current state, writes the new status and audit entry, and releases table links when the visit is completed."

**IF IT FAILS:** If the seeded pending reservation is not visible, set the **Status** filter to **Pending** and click **Filter**, or clear filters. If the walk-in row is hard to find, type `walkin@example.com` into **Search reference, email, notes** and click **Filter**. Say: "I will filter the queue by the guest email so the row is easy to address."

## Scene 14 - Front-of-House Waitlist Management

**SAY:**
"The waitlist workspace shows the active queue with position, party size, preferred zone, join time, status, and actions. Front of House can add a party, notify a waiting party, promote a party into a confirmed table with a date and time, adjust position, or remove the party. I will add a party, notify it, then promote it."

**DO:**
1. Click **Waitlist** in the console navigation.
2. Point at the existing waiting entries and columns **Pos**, **Party**, **Preferred zone**, **Joined (PHT)**, **Status**, **Actions**.
3. Click **Add party**.
4. In the drawer titled **Add party to waitlist**, use the **Party size** stepper to set it to `4`.
5. Choose **Terrace** in the **Preferred zone** dropdown.
6. Click **Add to queue**.
7. On the newly added row, click **Notify**. Let the status change to **Notified**.
8. On the same row, open **Promote details**. Keep the default date; the time shows **7:00 PM** and defaults to **19:00**. Click **Confirm table**.
9. Point at the resulting status and closed state for that row.

**MOUSE HIGHLIGHT:** Circle the **Waitlist** heading and the **Add party** button. In the drawer, point at the title **Add party to waitlist** and the two fields. On the new row, park on **Notify** before clicking, then circle the **Promote** disclosure and the **Confirm table** button.

**SHOW:** The heading **Waitlist**, button **Add party**, filter **Search zone** and the **Status** dropdown showing **Active queue**, drawer **Add party to waitlist**, fields **Party size** and **Preferred zone**, button **Add to queue**, and row actions **Notify**, **Promote details**, **Confirm table**, **Set pos**, and **Remove**.

**IF IT IS SLOW:** Say: "Promotion is creating a reservation from the waitlist entry, so it does the same table and slot validation as a normal booking before closing the queue entry."

**IF IT FAILS:** If **Confirm table** reports no available table, say: "The server is refusing to overbook the room, which is the behavior I want. I will show the queue controls instead." Open **Promote details** then close it, or use **Set pos** and **Remove** to clean up the test party. If the drawer does not open, click **Add party** again.

## Scene 15 - Front-of-House RBAC Adversarial Check

**SAY:**
"Navigation visibility is not the security control. The server middleware checks the role on every route. I will open a Settings URL directly while signed in as Front of House to show the direct request is rejected."

**DO:**
1. Open a new browser tab in Window B.
2. Paste `http://localhost:8080/admin/settings` into the address bar and press Enter.
3. Let the error page render.
4. Point at the status or error message, then close the tab and return to the console tab.

**MOUSE HIGHLIGHT:** Circle the URL in the address bar, then park on the error heading or message on the page.

**SHOW:** The direct request to `/admin/settings` returning the 403 page heading **You do not have access to this area** instead of the Settings form.

**IF IT IS SLOW:** Say: "The request is passing through the authentication and role middleware before any controller renders a view."

**IF IT FAILS:** If the Settings page unexpectedly opens, stop and say: "That would be a defect; I will verify the role middleware before continuing." Close the tab and proceed. Do not try to demo around an authorization gap.

## Scene 16 - Kitchen Role, 86 Board, and ERP Views

**SAY:**
"Now I sign out Front of House and sign in as Kitchen. The kitchen role lands on the 86 Board and its navigation is limited to Dashboard, Menu, Inventory, Purchase orders, and 86 list. It does not get floor management, staff, reviews, analytics, users, or settings."

"Kitchen can mark a menu item unavailable with a reason, then restore it when stock returns. I will sign out, sign in, toggle an item to 86, view it on the 86 Board, then restore it."

**DO:**
1. In Window B, click **Sign out** in the console header.
2. On the login page, sign in as `kitchen@panlasangpinoy.ph` with `DemoPass!2026`.
3. Let the 86 Board load. Point across the navigation.
4. Click **Menu** in the console navigation.
5. Find the row for **Charred Ribeye**.
6. Type `Sold out` into the inline **Reason** field next to the item, then click **86**.
7. Wait for the row status pill to change to **86**.
8. Click **86 board** in the page header.
9. Point at the listed item on the **86 Board**.
10. Click **Restore** and let the board return to the empty state **Nothing is 86 right now. Every menu item is available.**
11. Click **Inventory** in the navigation and point at the stock table and **Record** controls.
12. Click **Purchase orders** and point at the pending purchase order row and the **Receive** action. Do not click **Receive** unless you want a stock movement; the view is enough.

**MOUSE HIGHLIGHT:** At login, point at the role landing URL in the address bar. On the console, sweep the limited navigation and park on **86 list**. On the menu row, underline the **Reason** input and park on **86**. On the 86 Board, circle the item row and **Restore**. On Inventory and Purchase orders, circle the page headings and point at the row actions.

**SHOW:** The 86 Board heading **86 Board**, empty state text **Nothing is 86 right now. Every menu item is available.**, Menu page heading **Menu** with the inline **Reason** field and **86** button, status pill **86**, restore button **Restore**, and navigation items **Dashboard**, **Menu**, **Inventory**, **Purchase orders**, **86 list**. Show that Floor board, Reservations, Waitlist, Staff, Reviews, Analytics, Users, and Settings are absent.

**IF IT IS SLOW:** Say: "The 86 toggle updates the item's availability flag and writes an audit entry. The public venue menu also reads that availability flag, so the service state stays consistent."

**IF IT FAILS:** If the 86 button returns an error, check that the reason field is filled and submit again. If the item row is not visible, use **Search menu** to type `Charred Ribeye` and click **Filter**. Say: "I will filter the menu to the item and restore it from the 86 Board after toggling."

## Scene 17 - Admin Sign-In and Operations Dashboard

**SAY:**
"Next is the Admin role. Admin signs in to the Operations dashboard, which shows shortcut cards to each venue workspace and recent audit activity. The navigation now includes the full venue toolset plus Staff, Reviews, Analytics, Users, and Settings. Admin also has a custom venue-switcher dropdown because this account is assigned to multiple venues."

**DO:**
1. Click **Sign out** in Window B.
2. Sign in as `admin@panlasangpinoy.ph` with `DemoPass!2026`.
3. Let `/admin/dashboard` load.
4. Point at the dashboard heading, stat cards, shortcut cards, and **Recent audit activity**.
5. Point at the venue switcher dropdown in the console header.

**MOUSE HIGHLIGHT:** Circle the heading **Ember & Rye** on the dashboard, sweep the shortcut cards, then point at **Recent audit activity**. Park on the venue switcher in the header while saying the multi-venue line.

**SHOW:** The dashboard heading **Ember & Rye**, venue status **Active**, shortcut cards **Floor board**, **Reservations**, **Waitlist**, **Menu**, **Reviews**, **Analytics**, **Inventory**, **Settings**, the audit table columns **When (PHT)**, **Action**, **Entity**, **Details**, and the venue switcher labeled **Active venue**.

**IF IT IS SLOW:** Use the "Login narration" line adapted to Admin. Say: "The dashboard is scoped to the active venue session, and the recent audit list is pulled from the same audit table that the Super Admin views across all venues."

**IF IT FAILS:** If sign-in fails, verify `admin@panlasangpinoy.ph` and `DemoPass!2026`. If the dashboard shows Miso Modern instead of Ember & Rye, use the header venue switcher to select **Ember & Rye** and click **Switch**. Say: "I will switch the active venue back to Ember and Rye."

## Scene 18 - Admin Menu Management: Add, Edit, 86, Restore

**SAY:**
"Admin menu management adds the full CRUD controls on top of the kitchen 86 flow. I will add a menu item, edit its price using the custom number stepper, mark it 86, then restore it. Changes publish to the public venue page because the public view reads the same menu records."

**DO:**
1. Click **Menu** in the console navigation.
2. Click **Add item**.
3. In the drawer titled **Add menu item**, fill:
   - **Name**: `Sizzling Bangus Sisig`
   - **Description**: `Crisp milkfish flakes on a sizzling plate with calamansi.`
   - **Price (PHP)**: `420`
   - **Category**: `Mains`
   - **Dietary tags**: `gluten-free`
   - **Allergen tags**: `fish`
4. Click **Create item**.
5. In the list, find **Sizzling Bangus Sisig** and click **Edit** on that row.
6. In the drawer titled **Edit menu item**, change **Price (PHP)** to `440` with the custom stepper or by typing, then click **Save changes**.
7. On the row, type `Sold out` in the inline **Reason** field and click **86**.
8. Verify the status pill becomes **86**.
9. Click **86 board** in the page header, find the item, and click **Restore**.
10. Return to **Menu** with the **Full menu** button and point at the restored item at `₱440.00`.

**MOUSE HIGHLIGHT:** Circle the **Add item** button, then the drawer title **Add menu item**. Trace the fields instead of covering them. On the row, point at **Edit**, then the **Price (PHP)** field in the edit drawer and **Save changes**. Park on the **86** button before clicking. On the 86 Board, circle the row and **Restore**.

**SHOW:** Menu heading **Menu**, button **Add item**, drawer titles **Add menu item** and **Edit menu item**, buttons **Create item** and **Save changes**, row actions **Edit**, **86**, **Restore**, **Archive**, the new item **Sizzling Bangus Sisig** at **₱440.00**, and the status transitions **Available** to **86** and back.

**IF IT IS SLOW:** Say: "The menu item create and update calls use the same validation and audit trail as the other console writes. The list refreshes after the server confirms the save."

**IF IT FAILS:** If creation reports an error, check that Name and Price are filled and that Price is a number. If the new item is not visible, clear filters or type `Bangus` into **Search menu** and click **Filter**. If the inline 86 action fails, fill the **Reason** field first and click **86** again. Say: "I will clear the menu filter and complete the step on the new item."

## Scene 19 - Admin Staff Invite and Role Change

**SAY:**
"The Staff workspace handles staff invites, inline role changes, and access revocation for the active venue. I will send an invite for a new Front of House account, then change an existing staff role and restore it so the demo dataset stays predictable."

**DO:**
1. Click **Staff** in the console navigation.
2. Click **Invite staff**.
3. In the drawer titled **Invite staff member**, type `newfoh@panlasangpinoy.ph` into **Email**.
4. Choose **Front of House** in the **Role** dropdown.
5. Click **Send invite**.
6. Point at the **Pending invites** table showing `newfoh@panlasangpinoy.ph`.
7. In the staff table, find `foh@panlasangpinoy.ph`.
8. Open its inline role dropdown, choose **Kitchen**, then click **Update role**.
9. Verify the role pill updates.
10. Open the same inline role dropdown, choose **Front of House**, then click **Update role** again to restore the clean state.

**MOUSE HIGHLIGHT:** Circle the **Staff** heading and **Invite staff** button. In the drawer, point at **Email** and **Role**, then park on **Send invite**. On the staff table, underline the inline role dropdown and **Update role** button for `foh@panlasangpinoy.ph`.

**SHOW:** The heading **Staff**, button **Invite staff**, drawer title **Invite staff member**, fields **Email** and **Role**, button **Send invite**, section **Pending invites**, staff table with email and role pill, inline role dropdown, **Update role**, and **Revoke** buttons.

**IF IT IS SLOW:** Say: "The invite is written as a pending record, and the role update writes the new bitmask value with an audit entry. Both responses return before the page updates."

**IF IT FAILS:** If the invite email is rejected as already pending, use `newfoh2@panlasangpinoy.ph` instead. If a role update returns an error, verify you chose a different option in the role dropdown and click **Update role** again. If anything looks inconsistent, restore `foh@panlasangpinoy.ph` to **Front of House**. Say: "I will restore the seeded Front of House role before moving on."

## Scene 20 - Admin Review Moderation, Reply, and Public Verification

**SAY:**
"The Reviews workspace is the moderation gate for the public guest notes. Pending reviews can be approved or rejected, and the venue can publish a response. I will approve the pending review, publish a venue response, then check the public venue page in the guest window to show the approved content appears there."

**DO:**
1. Click **Reviews** in the console navigation.
2. Point at a pending review. Prefer the guest review you submitted in Scene 10; if it is not present, use the seeded pending review with the comment starting **Lovely evening overall**.
3. Click **Approve** on the pending review. Wait for the toast **Review approved and published.**
4. On the approved review, open **Write response**.
5. Type `Thank you for dining at Ember & Rye. I appreciate the note and have shared it with the kitchen team.` into **Response**.
6. Click **Publish response** and wait for the toast **Management response published.**
7. Switch to Window A and open `http://localhost:8080/restaurants/ember-rye`.
8. Click the **Reviews & Waitlist** tab and scroll to the guest reviews.
9. Point at the approved review and the venue response.

**MOUSE HIGHLIGHT:** Circle the **Reviews** heading, then the **Pending** pill. Park on **Approve** before clicking. On the approved row, circle the **Write response** disclosure and **Publish response** button. In Window A, point at the published review and reply text.

**SHOW:** The heading **Reviews**, status pills **Pending** and **Published**, buttons **Approve**, **Reject**, **Write response** or **Update response**, **Publish response**, and the approved review plus venue response on the public venue page.

**IF IT IS SLOW:** Say: "Approval updates the review's published flag, and the public venue query reads only approved reviews. The response is stored with the review and rendered under it."

**IF IT FAILS:** If the guest-submitted review is missing, approve the seeded pending review with the dessert comment and say: "I will approve the seeded pending review to show the same moderation gate." If the public page still shows the old list, reload the venue page. If **Write response** does not expand, click the summary text again.

## Scene 21 - Admin Settings and Runtime Policy Enforcement

**SAY:**
"Settings is where the platform booking policy is controlled. The policy values are read at runtime by the booking and cancellation flows. I will tighten the advance booking window, prove that the public booking flow rejects a date beyond the new window, then restore the default value of 30."

**DO:**
1. In Window B, click **Settings** in the console navigation.
2. Point at **Platform booking policy**, **Venue profile**, **Mail transport**, and **Your venues**.
3. Use the **Advance booking window (days)** stepper to change `30` to `7`.
4. Click **Save policy**. Confirm the success message **Platform booking settings saved.**
5. Switch to Window A at `http://localhost:8080/restaurants/ember-rye`.
6. Open the **Reserve a Table** tab.
7. Fill the minimum fields needed for a test request: email `diner1@example.com`, choose an available table, party size `2 guests`.
8. Click **Date**, use the calendar's next-month arrow, choose a date in the next month, and click **Done**.
9. Click **Time (PHT)**, choose **7 PM** and **:00**, then **Done**.
10. Click **Request reservation**.
11. Point at the server validation error rejecting the date beyond the configured window.
12. Switch back to Window B, use the **Advance booking window (days)** stepper to restore `30`, and click **Save policy**. Confirm the success message again.
13. In Window A, reload the venue page to clear the test form state.

**MOUSE HIGHLIGHT:** On Settings, circle the **Platform booking policy** panel and underline the **Advance booking window** field. Park on **Save policy**. In Window A, point at the selected far-future date and then at the validation error under the form. Back in Settings, point at the restored value `30`.

**SHOW:** The heading **Settings**, panel **Platform booking policy**, fields **Advance booking window (days)** and **Cancellation cutoff (hours)** with custom number steppers, custom checkboxes **Auto-confirm new reservations** and **Maintenance mode (pause public bookings)**, button **Save policy**, flash message **Platform booking settings saved.**, and the server-side error on the guest booking attempt. Show the other settings panels **Venue profile**, **Mail transport**, and **Your venues**.

**IF IT IS SLOW:** Say: "The settings update commits to the platform settings store and logs an audit entry. The public booking submit then reads the new value on the server and rejects the out-of-window date."

**IF IT FAILS:** If the guest booking is accepted despite the tighter window, restore `30` immediately and say: "I will restore the policy and verify the setting from the server side before continuing." If the booking form rejects another field, fix that field and retry the date test. Always restore the value to `30` before leaving Settings. If **Save policy** fails, reload Settings, re-enter the value, and save again.

## Scene 22 - Admin Venue Switcher Across Assigned Venues

**SAY:**
"The Admin account is assigned to Ember & Rye plus additional venues. The venue switcher changes the active venue context in the session. I will switch to Miso Modern, show that the menu and dashboard data change to that venue, then switch back to Ember & Rye."

**DO:**
1. In Window B, open the header venue switcher dropdown labeled **Active venue**.
2. Choose **Miso Modern**. The change auto-submits and the console reloads in Miso Modern context.
3. Click the **Switch** button only if the dropdown did not auto-submit.
4. Click **Menu** and point at the Miso Modern items, such as **Salmon Aburi Don** and **Miso Glazed Eggplant**, plus the subline showing **Miso Modern**.
5. Open the header venue switcher dropdown again and choose **Ember & Rye**. Let it auto-submit, or click **Switch**.
6. Click **Menu** and verify Ember & Rye items such as **Charred Ribeye** are back.

**MOUSE HIGHLIGHT:** Circle the venue switcher in the header. After switching, point at the dashboard venue name **Miso Modern** and the menu subline showing **Miso Modern**. On the menu rows, point at **Salmon Aburi Don** and **Miso Glazed Eggplant**.

**SHOW:** The header control labeled **Active venue** with the **Switch** button, the dashboard heading changing from **Ember & Rye** to **Miso Modern**, the menu heading **Menu** with the subline showing the active venue name, and the menu list changing accordingly.

**IF IT IS SLOW:** Say: "Switching venues updates the session's active venue and redirects into the same workspace scoped to that venue. The navigation stays the same while the queries change scope."

**IF IT FAILS:** If the switch returns an access-denied message, verify the selected venue is assigned to the Admin account, reload the dashboard, and choose **Ember & Rye** to return. Say: "I will switch back to Ember and Rye, which is the seeded home venue for this account."

## Scene 23 - Super Admin Sign-In and Platform Overview

**SAY:**
"The final role is Super Admin, the platform operator. Super Admin signs in to the Platform overview with venue, admin, account, and audit counts. Its navigation is separate: Overview, Venues, Administrators, and Audit log. This role governs tenants and cross-tenant accounts without being tied to a single restaurant."

**DO:**
1. In Window B, click **Sign out** in the console header.
2. Sign in as `superadmin@panlasangpinoy.ph` with `DemoPass!2026`.
3. Let `/superadmin/dashboard` load.
4. Point at the four stat cards and the two shortcut cards.
5. Point at the navigation labels.

**MOUSE HIGHLIGHT:** Circle the **Platform overview** heading, then point at the stat cards **Venues**, **Admins**, **All accounts**, and **Audit entries**. Sweep the super admin navigation **Overview**, **Venues**, **Administrators**, **Audit log**.

**SHOW:** The heading **Platform overview**, buttons **Manage venues** and **Open audit log**, stat cards **Venues**, **Admins**, **All accounts**, and **Audit entries**, and shortcut cards **Venue directory** and **Administrators**.

**IF IT IS SLOW:** Say: "The overview runs aggregate counts across tenants, users, and audit logs, which is the cross-tenant view reserved for Super Admin."

**IF IT FAILS:** If sign-in fails, verify `superadmin@panlasangpinoy.ph` and `DemoPass!2026`. If the page shows an access-denied view, sign out, reload `/login`, and sign in again. Say: "I will reset the session and sign in with the Super Admin demo account."

## Scene 24 - Super Admin Venue Lifecycle: Create, Edit, and Listing Toggle

**SAY:**
"Venues is the tenant management workspace. I will create a new venue, edit its metadata, and toggle its public listing. Toggling listing controls whether the venue appears in the public directory, while active status controls whether it accepts bookings."

**DO:**
1. Click **Venues** in the console navigation.
2. Point at the table columns and the eight seeded venues.
3. Click **New venue**.
4. In the drawer titled **New venue**, fill:
   - **Venue name**: `Dalisay Kitchen`
   - **Subdomain slug**: `dalisay-kitchen`
   - **Cuisine**: `Filipino Heritage`
   - **Location**: `Tagaytay`
5. Click **Create venue**.
6. In the venues table, find **Dalisay Kitchen** and click **Edit**.
7. In **Edit venue**, change **Location** to `Tagaytay Ridge`.
8. Uncheck **Listed in the public directory**.
9. Click **Save venue**.
10. Point at the new row's **Hidden** listing pill.
11. Click **Edit** on **Dalisay Kitchen** again, re-check **Listed in the public directory**, and click **Save venue**.
12. Point at the row's **Listed** pill.

**MOUSE HIGHLIGHT:** Circle the **Venues** heading. Point at the **New venue** button, then trace the drawer fields **Venue name**, **Subdomain slug**, **Cuisine**, **Location** and the **Create venue** button. On the Edit page, underline the checkbox labels **Active (accepts bookings)** and **Listed in the public directory**, then park on **Save venue**. On the table, circle the status pills **Active**, **Listed**, and **Hidden**.

**SHOW:** The heading **Venues**, button **New venue**, drawer title **New venue**, fields **Venue name**, **Subdomain slug**, **Cuisine**, **Location**, button **Create venue**, Edit page heading **Edit venue**, fields **Name**, **Subdomain**, **Cuisine**, **Location**, **Price tier (1-4)**, **Phone**, **Operating hours**, **Parking**, **Description**, checkboxes **Active (accepts bookings)** and **Listed in the public directory**, button **Save venue**, and table status pills **Active**, **Suspended**, **Listed**, **Hidden**, plus row actions **Edit** and **Public page**.

**IF IT IS SLOW:** Say: "Creating a venue inserts the tenant record and writes a platform-wide audit entry. Listing updates then flow into the public directory query."

**IF IT FAILS:** If the slug is rejected, verify it uses lowercase letters and hyphens only. If the venue already exists from a prior attempt, use `dalisay-kitchen-2` and update the spoken slug to match. If toggling listing does not show the expected pill, reload the Venues page. Say: "I will reload the venue table and verify the listing state from the saved row."

## Scene 25 - Super Admin Accounts and Role/Tenant Controls

**SAY:**
"Administrators opens the Accounts page. Super Admin can search or filter accounts, update a role, assign a venue, set a new password, or delete a non-self account. These controls are restricted to Super Admin and the changes are audited."

**DO:**
1. Click **Administrators** in the console navigation.
2. Point at the page heading **Accounts**, the **Search name or email** field, the **Role** filter, and the **Filter** button.
3. Filter by **Role** set to **Manager / Admin** and click **Filter**.
4. Point at the inline controls on a row: custom role dropdown, custom venue dropdown, **New password** field, **Save**, and **Delete**.
5. Locate `ops@panlasangpinoy.ph`.
6. Open its inline role dropdown, choose **Front of House**, then click **Save**.
7. Verify the role pill updates.
8. Open the same account's role dropdown, choose **Manager / Admin**, then click **Save** to restore the clean state.
9. Click **Filter** or reset the role filter to **All roles** to return to the full account list.

**MOUSE HIGHLIGHT:** Circle the **Accounts** heading. Point at the role filter and **Filter** button. On the `ops@panlasangpinoy.ph` row, circle the inline role dropdown and **Save** button. Park on the role pill while it updates, then restore it.

**SHOW:** The heading **Accounts**, filter labels **Search name or email** and **Role**, button **Filter**, inline role dropdown, venue dropdown with **Platform-wide**, **New password** field, **Save** button, **Delete** button, role labels **Super Admin**, **Manager / Admin**, **User**, **Front of House**, **Kitchen**, **Customer**, and the account row for `ops@panlasangpinoy.ph`.

**IF IT IS SLOW:** Say: "The account update writes the role mask and tenant membership, then records the change in the audit trail. The row refreshes with the new role label."

**IF IT FAILS:** If the role update returns an error, verify the account is not your own Super Admin account and that you selected a valid role. If the row is missing, set Role to **All roles** and click **Filter**. Always restore `ops@panlasangpinoy.ph` to **Manager / Admin** before leaving. Say: "I will restore the seeded Manager role for the ops account."

## Scene 26 - Super Admin Audit Log and CSV Export

**SAY:**
"Audit log is the cross-tenant read-only record of security and operational events. It shows Philippine-time entries, venue, action, entity, details, and IP address. Everything I did in the console is recorded here, including sign-ins, venue switches, settings changes, menu changes, reservation transitions, and review moderation. CSV export is restricted to Super Admin, and exported cells are neutralized against spreadsheet formula injection."

**DO:**
1. Click **Audit log** in the console navigation.
2. Point at the columns **When (PHT)**, **Venue**, **Action**, **Entity**, **Details**, and **IP**.
3. Point at recent entries generated during the demo, such as `AUTH_LOGIN`, `SWITCH_VENUE`, `UPDATE_PLATFORM_SETTINGS`, or reservation/review events.
4. Click **Export CSV** to trigger the download. Do not open the file during the presentation. Save it or point to the browser download indicator.
5. Optional: switch to Window A, open `http://localhost:8080/restaurants`, and show that **Dalisay Kitchen** appears in the public directory because it is listed again.

**MOUSE HIGHLIGHT:** Circle the **Audit log** heading and the **Export CSV** button. Sweep the top rows from **When (PHT)** to **IP**. Park on an action pill such as `UPDATE_PLATFORM_SETTINGS` or `SWITCH_VENUE` while describing the audit trail.

**SHOW:** The heading **Audit log**, button **Export CSV**, columns **When (PHT)**, **Venue**, **Action**, **Entity**, **Details**, **IP**, and recent action entries from the demo. Show **Dalisay Kitchen** listed in the public directory in Window A if you do the optional check.

**IF IT IS SLOW:** Say: "The audit query joins the venue name and orders by newest first. The export streams the filtered audit rows as CSV with spreadsheet formula protection."

**IF IT FAILS:** If the download is blocked by browser settings, point at the download icon or the URL `/superadmin/audit-logs/export` and say: "The export endpoint is a server stream; the browser is only prompting for download permission." If the audit list looks empty, reload the page. If **Dalisay Kitchen** is not visible in the directory, check that **Listed in the public directory** was saved and click **Reset filters**.

## Scene 27 - Architecture Close and Thank You

**SAY:**
"That completes the role walkthrough. The same reservation record moved across guest discovery, front-of-house operations, kitchen service state, venue administration, and platform audit. Underneath the interface, the system is a clean-room PHP 8.3 application with strict types, a shared MVC core, server-side validation, CSRF protection, hashed passwords, session rotation, a bitmask role model, an immutable audit trail, and a dual-database layer that can fall back to local SQLite when MySQL is unavailable."

"The UI is built with semantic HTML, CSS custom properties, four server-resolved themes, local Wikimedia Commons photography with attribution, and progressive JavaScript for custom dropdowns, calendar and time modals, number steppers, custom checkboxes and radios, drawers, async forms, and slot chips. Every dropdown, date field, time field, number field, checkbox, and radio is rendered with HTML, CSS, and JavaScript rather than browser-default controls. There are zero inline styles, zero inline event handlers, and a strict Content Security Policy. The booking core discretizes slots to quarter-hour intervals, reserves table slots under a unique database constraint, and releases table links when a booking is cancelled or completed."

"My verification gates include the Playwright end-to-end suite at 114 passing checks, the human UI and UX audit at 65 passing checks, and the anti-slop design gate at 31 passing checks. The documentation triad is maintained in `docs/dev/specifications/architecture.md`, `docs/dev/ai/tasks.md`, and `docs/CHANGELOG.md`. Thank you. I am ready for questions."

**DO:** Remain on the Super Admin audit log or switch Window A to `/restaurants` so the public directory is visible. Stop clicking.

**MOUSE HIGHLIGHT:** Park the cursor out of the way, near the edge of the screen or on the browser tab bar. Do not circle anything while delivering the close.

**SHOW:** The running application. If a projector shows two windows, keep the public directory in Window A and the audit log in Window B, or bring Window B forward for the audit line.

**IF IT IS SLOW:** No click is required. If you need to fill space while a window is loading, use the "External proof narration" line.

**IF IT FAILS:** If a window is in an unexpected state, say: "I will leave the live state as is and take questions on the architecture and verification evidence." Do not attempt to recover during the closing line unless the audience asks.

## Q&A Cheat Sheet

Answer in plain language first, then name the implementation evidence.

- **Why no backend framework?** The project requirement is clean-room PHP 8.3. Routing, request and response handling, session management, CSRF, middleware, database abstraction, and view rendering live in `src/app/Core`, `src/app/Middleware`, and `src/app/Controllers` with zero Composer runtime frameworks.
- **How do you stop double bookings?** The server validates table capacity, table status, and overlap inside a transaction. Slot timestamps are discretized to quarter-hour intervals, and the `reservation_slots` table has a UNIQUE constraint on organization, table, and slot start. The allocator uses driver-aware locking, `SELECT ... FOR UPDATE` on MySQL and `BEGIN IMMEDIATE` on SQLite.
- **What happens if MySQL goes down?** The database layer detects connection failure and fails over to the local SQLite fallback at `storage/fallback.sqlite`. The clean seeder targets local MySQL, remote MySQL when reachable, and SQLite so the fallback has the same dataset.
- **How do the themes work without a flash?** The browser stores the chosen theme in a cookie. Server-side PHP resolves that cookie against a whitelist and writes `data-theme` on the `html` element. CSS custom properties do the rest. JavaScript only updates the cookie and attribute when the user changes the selector.
- **Why render every control with HTML, CSS, and JavaScript instead of browser-native widgets?** Browser-native selects, date pickers, time pickers, number spinners, and checkboxes look and behave differently across browsers and operating systems, and they do not follow the four theme palettes. The custom controls give consistent styling across all four themes, large 44px mobile touch targets, full keyboard support, and accessible dialog and listbox semantics. Each hidden native input keeps the same field name for submission, and each picker field keeps a plain HTML fallback inside `noscript`.
- **Where did the photos come from and how are they licensed?** The 41 local food photographs are Wikimedia Commons files stored inside `src/public/assets/images`, with attribution recorded in `src/public/assets/images/ATTRIBUTION.txt`. Nothing is hotlinked from a remote server.
- **How is RBAC enforced?** Roles are a bitmask: Super Admin 1, Admin 2, User 4, Front of House 8, Kitchen 16, Customer 32. Middleware checks the mask on the server for each protected route. Navigation is rendered according to the same mask so staff do not see dead links.
- **How is maintenance mode handled?** The setting is enforced at runtime. When enabled, public booking writes return a maintenance response while browsing and staff consoles stay available. The guest venue page shows the maintenance notice and disables the booking submit.
- **How are reviews moderated?** New reviews are stored as pending. The public venue query returns only approved reviews. Admin can approve, reject, and publish a venue response from the Reviews workspace.
- **How is CSV export protected?** Export endpoints require the appropriate role, and cell values that could be interpreted as spreadsheet formulas are neutralized before writing the CSV.
- **How is privacy handled?** The system uses pseudonymous demo identities and seeded synthetic data only. No real personal data is stored in the repository or demo dataset.
- **What does the test suite cover?** The Playwright end-to-end suite covers the public journey, all staff roles, RBAC boundaries, adversarial checks, and cleanup paths. The UI audit covers responsive layouts, contrast, labels, touch target sizes, and overflow. The anti-slop gate checks design discipline and forbidden patterns.

## Recovery Card

Use these compact lines when improvisation is needed.

- **Page is still loading**: "The request is still with the local server. I will let the response finish so the screen reflects committed data." Then use the matching line from the Long-Wait Narration Bank.
- **Form submit is slow**: "The browser is waiting for the server response before updating the interface, which is the pessimistic UI rule in this build." Then use the booking, console, or login narration line.
- **Session expired or signed out unexpectedly**: "The session ended, so I will sign in again with the demo account." Go to `/login`, sign in, and return to the relevant workspace.
- **Wrong role is signed in**: "I will switch to the correct demo account." Click **Sign out**, sign in with the correct email, and verify the landing route before continuing.
- **Modal or drawer does not open**: Click the trigger again. If it still does not open, press Escape, reload the page, and open it once. Say: "I will reload the view and open the control again."
- **Theme does not switch**: Select the theme again, reload the page, and verify that the option label matches the selected theme.
- **Booking date is rejected**: Choose a later available date in the calendar within the configured advance window. Say: "The server enforces the advance booking window, so I will choose an in-window date."
- **Table or slot conflict**: Choose another available table or another quarter-hour bucket. Say: "The overlap guard rejected that slot, which is the server protecting table integrity. I will use another open slot."
- **Maintenance mode was left on**: Sign in as Admin, go to `/admin/settings`, uncheck **Maintenance mode (pause public bookings)**, and click **Save policy**. Say: "I will turn maintenance mode back off from Settings."
- **Demo state is cluttered**: Run `python3 dev/scripts/py/seed_clean.py --local --sqlite` outside the live scene, reload both windows, and sign in again where needed.
- **Page returns 500 or blank error**: Reload once. If the error persists, check that `docker compose up -d` is running and that the database container is healthy. Say: "Let me verify the local stack is up and reload the app."
