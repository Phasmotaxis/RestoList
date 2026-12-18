# PHASMOTAXIS — Phasmotaxis Restaurant Reservation: Design Document


> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).
**Course**: DCIT 24 - Information Management, AY 2026-2027  
**Version**: 2.0.0  
**Companion docs**: [PRD](PRD.md) · [SPECIFICATION](SPECIFICATION.md) · [Architecture ADRs](dev/specifications/architecture.md) · [Code Map](CODE-MAP.md) · [AI Briefing](AI-BRIEFING.md)

This document has two halves:

1. **Phasmotaxis Design System (§1–§10)** — the visual language, color tokens, typography, spacing, component catalog, and CSP rules that govern every screen.
2. **As-built system design (§11–§18)** — layering, request lifecycle, data architecture, concurrency model, security kernel, testing, and deployment.

Architectural *rationale* (the WHY) lives in `docs/dev/specifications/architecture.md` (ADRs 001–012); this file records the *as-built* design plus the normative design tokens.

---

# Part I — Phasmotaxis Design System

## 1. Brand Identity

| Surface | Brand | Treatment |
|---|---|---|
| Public storefront (B2C) | **PHASMOTAXIS** — Phasmotaxis Restaurant Reservation | Circular ✦ emblem, tagline *"Lasang Pinoy. Sarap Pinoy. Sama-sama."*, warm cream/forest editorial palette |
| Restaurant admin console (B2B) | **phasmotaxisflow.** | Wordmark with lime `.` accent, dark-forest sidebar shell, ivory canvas |
| Platform console (SuperAdmin) | same **phasmotaxisflow.** shell | identical `.app-shell` layout |

The name fuses *phasma* (light) and *taxis* (movement/order): light guiding guests to a table and guiding kitchens, floors, and ledgers through one system.

### 1.1 Storefront Copy Blocks (ratified)

- **Hero kicker**: `LASANG PINOY, SARAP PINOY` — flanked by 23px × 1px hairlines (`.ref-kicker span`)
- **Hero headline**: `A Taste of the <em>Philippines</em>` — editorial serif, italic `<em>` on "Philippines", sage-display color
- **Hero subtitle**: "Celebrate Filipino food, warm hospitality, and the dishes that bring family and friends together around one table."
- **Trust strip**: `✦ CURATED RESTAURANTS · ✦ EASY ONLINE BOOKING · ✦ MADE FOR GOOD MOMENTS`
- **About band**: `.ref-about` "Salo-Salo Starts Here" with a floating `4.9 ★★★★★` `.ref-rating` badge
- **Section h2s** (serif): "Our story", "Discover Filipino food near you", "Book a table. Gather around.", "Notes from our guests."
- **CTA**: gold pill `Book a table ↗` in header; `Find your table →` in `.ref-booking`; floating ✦ `Ask us` `.guest-chat-launch`

---

## 2. Color Tokens

All tokens are CSS custom properties; **zero hardcoded colors in views**. Two palettes coexist: warm B2C editorial surfaces and the cool ERP canvas.

### 2.1 Deep Forest (dark surfaces)

| Token | Hex | Usage |
|---|---|---|
| `--forest-deep` | `#172f23` | `.ref-footer` background |
| `--forest-hero` | `#203c2b` | B2C `.ref-header`, `.ref-hero`, experience band |
| `--forest-sidebar-top` | `#173328` | `.sidebar` gradient start |
| `--forest-sidebar-bot` | `#142a21` | `.sidebar` gradient end |
| `--forest-active` | `#2b5540` | `.side-link.active` background |
| `--forest-ink` | `#29462f` | dark-green ink for badges/labels on light surfaces |
| `--lime` | `#dff27b` | `.side-link.active` inset bar (`inset 3px 0 0`), `.mark-icon` accents, phasmotaxisflow. `.` |
| `--sage-display` | `#d7e7b6` | hero serif headline color |

### 2.2 Warm Surfaces

| Token | Hex | Usage |
|---|---|---|
| `--cream-b2c` | `#fbf8ee` | `.reference-page` body, `.ref-booking` bar |
| `--sand-discover` | `#f1f0e5` | `.ref-discover` band |
| `--field-ivory` | `#f1eee2` | `.ref-field` inputs inside booking bar |
| `--card-cream` | `#fffdf7` | restaurant cards, review cards |
| `--canvas-erp` | `#f5f7f4` | `.app-shell` / `.content` background |
| `--paper` | `#ffffff` | panels, tables, modals, topbar |

### 2.3 Accents & Ink

| Token | Hex | Usage |
|---|---|---|
| `--green` | `#176b4b` | primary buttons, active chips, links |
| `--green-soft` | `#e8f2eb` | pill backgrounds, soft highlights |
| `--gold-cta` | `#f5cc70` / `#f5d17b` / `#f5ce76` | Book-a-table pill, `.ref-submit`, `.ref-rating` badge |
| `--ink` | `#18251f` | primary text |
| `--muted` | `#718078` | secondary text |
| `--line` | `#e8ede8` | borders, dividers |
| `--red` | `#c64c4c` | danger/destructive |
| `--amber` | `#b7791f` | warning/pending states |

### 2.3a WCAG AA+ Form & Review Tokens

Every theme overrides this set so labels, inputs, selects, review cards, and
status pills stay ≥4.5:1 on both light and dark surfaces:

| Token | Light default | Usage |
|---|---|---|
| `--input-bg` | `#fbfcfa` | form control / inset surface |
| `--input-ink` | `#18251f` | typed values, selected options, control text |
| `--input-border` | `#d7dfd7` | control borders |
| `--label-ink` | `#46564a` | field labels, kickers, filter chips |
| `--accent-ink` | `#176b4b` | links & outline buttons on any surface |
| `--review-comment-ink` | `#26372d` | `.ref-review-comment` body text |
| `--review-meta-strong` / `--review-meta-muted` | `#173328` / `#55635a` | reviewer name vs. meta line |
| `--review-response-bg/-ink/-border` | `#eef4ef` / `#18251f` / `#176b4b` | `.restaurant-response` owner reply card |

Dark themes (default@dark, lyra, hiraya, katipunan) redefine all of the above
to light ink on dark surfaces; `--green-soft` is also redefined per theme so
status pills never pair light text with a light tint.

### 2.4 Live Table Status Palette

Status colors are a fixed semantic set — never theme them per tenant:

| Status | Top border | Pill bg | Pill text |
|---|---|---|---|
| available | `#4d9870` | `#e5f2e9` | `#34744d` |
| reserved | `#d2a04a` | `#fbf1dc` | `#91651e` |
| occupied | `#bb6b55` | `#f8e9e4` | `#984d38` |
| cleaning | `#7895b4` | `#eaf0f7` | `#4c6d91` |

Additional semantic pills: `.status.pending` (`#fff3df`/`#9b681b`), `.status.cancelled`/`danger` (`#ffeded`/`#b13c3c`), `.status.completed` (`#edf0f2`/`#5e6870`), `.pill.gray`, `.pill.orange`, `.pill.red`.

---

## 3. Typography — Dual Voice

Two typographic voices are intentional: an **editorial display serif** for the Filipino-food storytelling layer, and a **clean UI sans** for every functional surface.

### 3.1 Editorial Display Serif (B2C storytelling)

- **Family**: `Georgia, 'Times New Roman', serif`
- **Weight**: 500
- **Tracking**: tight negative letter-spacing, `-1.1px` to `-1.9px`
- **Italic `<em>`**: used inside hero `h1` and emphasis moments
- **Used on**: `.ref-hero h1` (`clamp(42px, 5vw, 66px)`, line-height ~0.99), `.ref-about-copy h2`, `.ref-section-head h2`, `.ref-experience h2` (`42px`, line-height 1.08, `-1.1px`), 3-step numerals in `.ref-steps`, review quotes `.ref-quote`, restaurant card headings.

### 3.2 Clean UI Sans (functional surfaces)

- **Family**: `Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`
- **Base**: `15px / 1.5` body; `letter-spacing: -0.12px` on ERP body
- **Used on**: nav links, booking inputs, `.digital-menu-list`, modals, forms, the **entire B2B ERP shell** (`.app-shell`, `.sidebar`, `.topbar`, `.content`, tables, `.stats`).

### 3.3 Type Scale (normative)

| Role | Size | Weight | Notes |
|---|---|---|---|
| Hero h1 (serif) | `clamp(42px,5vw,66px)` | 500 | `-1.9px`, lh ~1.0, `--sage-display` on forest |
| Section h2 (serif) | `42px` | 500 | `-1.1px`, lh 1.08, `--forest-ink` |
| Page title h1 (sans) | `27px` | 800–900 | `-1px` |
| Restaurant card h3 | `19px` | 700 | sans |
| KPI `.stat .num` | `27px` | 900 | `-1px` |
| `.ref-kicker` | `9–12px` | 700–800 | `letter-spacing: 1.8–2.3px`, uppercase |
| `.side-label` | `9–10px` | 900 | `letter-spacing: 1.4–1.7px`, uppercase |
| `.ref-trust` | `8px` | 600 | `letter-spacing: 1.2px`, uppercase |
| Body / table cells | `13–15px` | 400–650 | `--ink` / `--muted` |
| `.pill` / `.status` | `11px` | 800 | uppercase-ish, `border-radius: 99px` |
| `.ref-field label` | `8px` | 800 | `letter-spacing: 1px`, uppercase |
| Focus ring | — | — | `outline: 3px solid #a6d4b4; outline-offset: 2px` on `:focus-visible` |

---

## 4. Spacing, Radii, Shadows, Breakpoints

### 4.1 Spacing & Layout

- `.wrap` / `.content` max-width: `1200–1450px`, `padding: 0 24px` (desktop)
- `.ref-header` height: `76px`, sticky, `background: #203c2b`, `color: #f8f4e8`
- `.app-shell` grid: `258px` sticky sidebar + `minmax(0,1fr)` content
- `.sidebar`: `position: sticky; top: 0; height: 100vh`, gradient `#173328 → #142a21`
- `.topbar`: `height: 76px`, white, `border-bottom: 1px solid #e8ede8`, sticky
- `.stats`: 4-column KPI grid (`repeat(4,1fr)`)
- `.live-table-grid`: 4-column status card grid; `.table-status-summary` counters row
- `.ref-restaurants` / `.restaurant` grid: 3-column cards
- `.digital-menu-list`: numbered rows (`.digital-menu-number` 01/02…), `.digital-menu-copy`, `.menu-availability`, `.digital-menu-price` in ₱

### 4.2 Radii (3px–30px + pills)

| Radius | Use |
|---|---|
| `3–5px` | `.ref-field`, `.ref-kicker` accents, small badges |
| `9–12px` | buttons `.btn`, form inputs, `.chip`, `.notice`, `.demo-creds` |
| `16–20px` | `.panel`, `.stat`, `.restaurant`, `.modal`-inner cards |
| `22–28px` | `.modal`, `.login-card`, `.hero-art` |
| `30px` | `.ref-book` gold-outline pill button, hero booking bar |
| `99px` | `.pill`, `.status`, `.chip` — full pills |

### 4.3 Shadows

- `--shadow`: `0 18px 50px rgba(24,37,31,.09)` — cards, modals
- `--shadow-sm`: `0 7px 24px rgba(24,37,31,.06)` — subtle elevation
- `.ref-booking`: `0 10px 28px rgba(0,0,0,.12)` — floating ivory bar
- `.sidebar .side-link.active`: `box-shadow: inset 3px 0 0 var(--lime)` — lime inset bar (signature detail)
- `.hero-art` / `.login-left`: `0 28px 65px rgba(20,68,45,.18)` — deep forest glow

### 4.4 Breakpoints (mobile-first collapse order)

| Breakpoint | Behavior |
|---|---|
| `1050px` | hero/gallery tightening, restaurant grid → 2 cols begins |
| `950px` | `.app-shell` sidebar collapses to horizontal scroll strip (`.side-nav`), stats → 2 cols |
| `850px` | hero grid → 1 col, `.grid` → 2 cols, login screen → single column (brand panel hidden) |
| `760px` | content padding reduction, topbar compaction |
| `620px` | `.ref-links` → `.ref-links.mobile-open` drawer, booking bar stacks |
| `560px` | `.grid` → 1 col, `.formgrid` → 1 col, `.stats` compact, navlinks hidden |
| `520px` | `.wrap` padding 16px, searchbox fields stack with top borders, page-title column |
| `480px` | smallest phones: full-width CTAs, single-column everything |

---

## 5. Component Catalog — B2C Public Storefront

All classes below are semantic hooks; styling lives in the external stylesheet only.

### 5.1 `.reference-page` — page root
Warm `#fbf8ee` canvas, `overflow: hidden`, hosts the entire storefront.

### 5.2 `.ref-header` — sticky masthead
- `position: sticky; top: 0; height: 76px; background: #203c2b; color: #f8f4e8`
- `.ref-mark`: ✦ emblem (`.mark-icon` 29px circle, `border: 1px solid #a7c18d`) + `PHASMOTAXIS` wordmark (`letter-spacing: 2px`)
- `.ref-nav` / `.ref-links`: Our story · Restaurants · Experience · Guest notes (11px, `#cbd5c0`)
- `.ref-links.mobile-open`: mobile drawer variant
- Utility links: Admin / Super Admin / My Bookings (`.ref-text-link`)
- `.ref-book`: transparent pill, `border: 1px solid #8ca48b; border-radius: 30px`, gold `↗` (`#f5d078`)

### 5.3 `.ref-hero` — editorial hero
- `background: #203c2b; color: #f7f4e9; text-align: center; padding: 49px 34px 26px`
- `.ref-kicker`: uppercase micro-label with 23px×1px hairlines
- `.ref-intro h1`: serif `A Taste of the <em>Philippines</em>`, `--sage-display` `#d7e7b6`
- `.ref-intro p`: 12px/1.8 `#bdcbb7` subtitle
- `.ref-gallery`: 4-column asymmetric photo grid (`.ref-photo`, `.photo-a`–`.photo-d`)
- `.ref-booking`: floating ivory bar (`#fbf8ed`, `border-radius: 9px`, `max-width: 870px`) containing `.ref-book-fields` → `.ref-field` (PARTY SIZE / DATE / TIME / FIND A PLACE), `.ref-submit` gold pill "Find your table →"
- `.ref-trust`: centered micro-strip, `#aebfa7`, 8px uppercase

### 5.4 `.ref-about` — story band
- `background: #fbf8ee; max-width: 1240px; padding: 82px 54px;` 2-col grid (`1fr 1fr`, 75px gap)
- `.ref-about-copy h2`: serif "Salo-Salo Starts Here" (`--forest-ink`)
- `.ref-rating`: floating gold badge `#f5ce76`, `border-radius: 5px`, `4.9 ★★★★★`
- `.ref-inline-link`: underlined text-link action

### 5.5 `.ref-discover` + `.ref-restaurants` — discovery
- `.ref-discover`: `--sand-discover` `#f1f0e5` band, `.ref-section-head` serif h2 "Discover Filipino food near you"
- `.ref-filters` / `.ref-filter` + `.chip`: cuisine chips — All, Inasal, Lutong Ulam, Lechon, Pandesal & Kape, Chicken Wings, Grilled (`.chip.active` = `--green` fill)
- `.searchbox` / `.filters`: search + sort controls
- `.restaurant`: `--card-cream` card, `.foodcover` cuisine art, `.restaurant-body`, `.meta` (cuisine · Indang Cavite · ₱ tier · ★ rating), "X tables available today" badge, View & book action

### 5.6 Restaurant storefront — `.restaurant` detail + `.digital-menu-list`
- `.digital-menu-list` rows: `.digital-menu-number` (01, 02…), `.digital-menu-copy` (item name + description), `.menu-availability` (● Available / Sold Out 86-status), `.digital-menu-price` (₱)
- Reservation form (`.booking-form` inside `.review-form-card`-style panels): `SCHEDULE & PARTY` 2×2 grid — Date (PHT), Party Size (1–20), **Hour (`#bookingHour`, `09`–`22`) + 15-Minute Window (`#bookingMinute`, `00`/`15`/`30`/`45`)** in a `.time-split-group`, a `Pick Time ▾` trigger opening a CSP-safe sliding `.time-picker-modal` (two synchronized hour/quarter-hour columns + live availability pill), then `YOUR DETAILS` 2-column grid (name/email, phone/zone, full-width notes) and a full-width `Confirm Reservation` CTA. `app.js` syncs the hidden canonical `start_at_utc` field and fetches `/discover/{id}/availability` for the live pill; `BookingFlowController::create` accepts `date`+`hour`+`minute` (or `date`+`time`) as the canonical guest contract alongside `start_at`/`start_at_utc` — the split fields win so no-JS submissions cannot go stale against the server-prefilled hidden input.
- "Find my booking" guest lookup/modify/cancel panel

### 5.7 `.ref-experience` — 3-step band
- `background: #203c2b`-family band, serif h2 "Book a table. Gather around.", `.ref-steps` numbered 01/02/03 narrative cards

### 5.8 `.ref-reviews` — guest notes
- `.ref-reviews-head` + `.ref-review-button` "Write a review"
- `.ref-review-grid` → `.ref-review-card`: `.ref-review-stars`, `.ref-review-comment`, `.ref-review-meta`, `.ref-rating`-style score chips; `.ref-review-empty` state

### 5.9 `.guest-chat-panel` — concierge
- Floating ✦ `.guest-chat-launch` button bottom-corner; `.guest-chat-panel` expands `.guest-chat-head`, `.guest-chat-messages` (`.bot-message`, `.user-message`), `.guest-chat-form`; posts to `/api/concierge` (deterministic, offline-safe)

### 5.10 `.ref-footer` — colophon
- `background: --forest-deep #172f23; color: #dbe6dd; padding: 45px 0`
- `.ref-footer-top` brand + tagline, `.ref-footer-links` nav mirror, `.ref-footer-bottom` copyright/handles

### 5.11 `.modal` / `.modalback` — dialogs
- `.modalback`: fixed overlay `rgba(13,26,19,.66)`; `.modal`: white `border-radius: 22px`, `max-width: 650px`, `.modalhead` + `.close` round button
- Used for review composer, booking confirmations, admin invites

### 5.12 `.login-screen` — split-screen auth
- `display: grid; grid-template-columns: 1fr 1fr; min-height: 100vh`
- `.login-left`: forest gradient `linear-gradient(145deg,#153b2b,#236447)` + lime radial glow, `phasmotaxisflow.` wordmark, tagline, demo hints
- `.login-right` → `.login-card`: portal switcher tabs (Admin / Super Admin / Customer), email/password fields, `.demo-creds` credential box

---

## 6. Component Catalog — B2B ERP Shell (phasmotaxisflow.)

### 6.1 `.app-shell`
`min-height: 100vh; display: grid; grid-template-columns: 258px minmax(0,1fr); background: var(--canvas-erp) #f5f7f4`.

### 6.2 `.sidebar`
- `position: sticky; top: 0; height: 100vh; background: linear-gradient(180deg,#173328,#142a21); color: #eaf2ec; padding: 24px 17px`
- Brand block `phasmotaxisflow.` with lime `.`
- `.side-label` "MAIN MENU" (9px, `letter-spacing: 1.7px`, `#91a99a`)
- `.side-link`: `border-radius: 11px; padding: 12px 13px; color: #cbd9cf` with icon span
- `.side-link.active`: `background: #2b5540; color: #fff; box-shadow: inset 3px 0 0 var(--lime)` — **the signature lime bar**
- `.side-bottom`: `↪ Logout` + `.top-logout`
- ≤950px: collapses to horizontal `.side-nav` scroll strip

### 6.3 `.topbar` + `.content`
- `.topbar`: 76px white bar, page context, user menu; sticky
- `.content`: `padding: 28px; max-width: 1450px; margin: auto`
- `.page-title`: h1 + subtitle + primary action row

### 6.4 `.stats` — KPI strip
4-card grid of `.stat` panels: `.stat .num` (27px/900) + `.stat .label` (11px uppercase `#829087`). Typical KPIs: covers tonight, pending reservations, occupancy %, waitlist depth.

### 6.5 `.live-table-grid` + `.table-status-summary`
- `.live-table-grid`: 4-col grid of `.live-table-card` — `.live-table-top` (table number `.table-number`, capacity `.table-capacity`), status pill using the §2.4 palette, `.table-guest` current party, `.live-table-actions` assign/clear
- `.table-status-summary`: counter cards per status (available/reserved/occupied/cleaning) — mirrors grid counts
- `.table-management-footnote`: helper text

### 6.6 Reservations table
`.tablewrap` + semantic `table`: `th` 9px uppercase `#8a968e`, `td` 13px, `tbody tr:hover` `#fafcf9`; `.toolbar` search/filter/sort inputs; `.status` pills; CSV export + confirm/seat/complete/no-show/cancel row actions.

### 6.7 Menu management & 86-list
`.menu-item` rows (name + description + price), availability toggle → audit-logged 86 status; storefront `.digital-menu-list` renders the same data publicly.

### 6.8 Inventory / recipes / POs (feature-gated)
`.two-col` layouts, `.panel` cards, ingredient/stock tables, `.stock_movements` append-only ledger view, recipe BOM editor, purchase-order list — all behind `enable_inventory_erp`.

### 6.9 Waitlist, staff RBAC, analytics, reviews, superadmin
- Waitlist: position-ordered table + backfill log
- Staff: role matrix reflecting bitmask RBAC (`ROLE_FRONTOFHOUSE=8`, `ROLE_KITCHEN=16`, …)
- Analytics: charts/tables from `reservations`, `menu_items`, ledgers
- Reviews: moderation queue
- SuperAdmin: tenants table, feature-flag toggles, active sessions, audit log browser

### 6.10 `.settings-layout`
`.settings-panel` cards + `.settings-section-heading` + `.setting-toggle` switches (role="switch" semantics, keyboard-operable) + `.settings-actions` / `.settings-note`.

### 6.11 `.toast`
`position: fixed; right: 20px; bottom: 20px; background: #172a21; color: #fff; border-radius: 12px; z-index: 100` — fired **only after** server-confirmed 2xx (pessimistic UI).

### 6.12 Shared primitives
`.btn` (primary `--green`, `.secondary`, `.outline`, `.danger`, `.smallbtn`), `.pill` variants, `.chip`, `.field`/`.formgroup`/`.control`, `.notice`, `.empty`, `.grid`, `.two-col`, `.toolbar`, `.section`/`.section-head`, `.wrap`, `.hidden`, `.muted`, `.small`.

---

## 7. Motion & Interaction Rules

- Micro-transitions only: `transition: .2s` on `.btn` hover (`translateY(-1px)` + brightness), `.restaurant:hover` lift, `.chip` border-color shift.
- `.toast` `@keyframes pop` (translateY 10px → 0, opacity 0→1).
- **Pessimistic UI (invariant)**: no DOM mutation or card removal until the server returns explicit HTTP 2xx; `.toast`/status pills reflect verified persistence only.
- **Slot snapping**: all time inputs present 15-minute options only (`:00/:15/:30/:45`).

---

## 8. CSP Compliance Rules (binding)

Strict CSP header on every response:

```
default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; font-src 'self'; frame-ancestors 'none';
```

Consequences enforced repo-wide:

1. **ZERO inline `style="..."` attributes** — all styling via external stylesheets + CSS custom properties.
2. **ZERO inline event handlers** (`onclick=`, `onchange=`, …) — all interactivity via external CSP-safe JS files using `data-*` attributes and `addEventListener`.
3. **All fonts/images/scripts local** under `src/public/assets/` — no CDN, no remote origins (air-gap safe, ADR-005).
4. `window.eimsFetch` (or successor) injects `X-CSRF-Token` for fetch clients; forms carry `_csrf` hidden fields.
5. Theming via token overrides in `themes/*.css`, never per-element overrides.

---

## 9. Accessibility Notes

- WCAG-conscious contrast: forest-on-ivory and ivory-on-forest pairings exceed AA; gold CTAs (`#f5cc70` on `#32462d` text) keep ≥4.5:1 for button text.
- `:focus-visible` ring `3px solid #a6d4b4` on all interactive elements.
- Semantic landmarks: `header/nav/main/footer`, `h1→h2` hierarchy, `role="switch"` on `.setting-toggle`, labeled `.ref-field`/`.formgroup` controls.
- Status never conveyed by color alone — pills always carry text labels (Available / Reserved / Occupied / Cleaning / Sold Out).

---

# Part II — As-Built System Design

## 10. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Browser (Semantic HTML5, zero inline styles, CSP-safe)     │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP
┌──────────────────────────▼──────────────────────────────────┐
│  Nginx 1.25 Alpine  (reverse proxy → FastCGI)               │
└──────────────────────────┬──────────────────────────────────┘
                           │ FastCGI
┌──────────────────────────▼──────────────────────────────────┐
│  PHP 8.3-FPM Alpine — Native, zero frameworks               │
│                                                             │
│  src/public/index.php  →  Router (:param capture)           │
│       │                                                     │
│       ├─ Middleware chain:                                  │
│       │    CsrfMiddleware → AuthMiddleware → RoleMiddleware │
│       │                                                     │
│       ├─ Controllers (13 canonical routes + domain routes)  │
│       │    SuperAdmin · Admin ERP · Customer Portal         │
│       │                                                     │
│       ├─ Services (domain logic)                            │
│       │    TableAllocator · FeatureFlagService ·            │
│       │    DepositLedgerService · LoyaltyLedgerService ·    │
│       │    WaitlistService · Audit                          │
│       │                                                     │
│       └─ Core: Database (PDO dual-driver) · Request ·       │
│            Response · Session · ErrorHandler · autoload.php │
└───────┬──────────────────────────────────┬──────────────────┘
        │ PDO                             │ PDO (fallback)
┌───────▼────────┐              ┌─────────▼──────────┐
│  MySQL 8.0     │              │  SQLite3           │
│  (primary)     │              │  storage/fallback  │
└────────────────┘              └────────────────────┘
```

**Three user spaces** (per `docs/SPECIFICATION.md` §2.2):
1. **SuperAdmin Portal** — platform governance: orgs, feature flags, audit logs, invites, session revocation.
2. **Restaurant Client ERP (phasmotaxisflow.)** — live table board, floor plans, reservations, waitlist, digital menu & 86-list, staff RBAC, analytics, reviews, inventory/POs.
3. **Customer Diner Portal (PHASMOTAXIS)** — editorial storefront, discovery, digital menus, booking, guest self-service, waitlist, reviews, deposits/loyalty, concierge.

## 11. Request Lifecycle

1. **Entry**: `src/public/index.php` bootstraps `src/app/autoload.php` (single PSR-4-style autoloader for `App\`; adding a class requires zero registration).
2. **Kernel init**: `ErrorHandler` registers `set_error_handler`, `set_exception_handler`, and `register_shutdown_function` — any `Throwable`/fatal renders a visual diagnostic screen (file, line, stack frame, remediation hint) instead of a white screen. This is the live-sabotage defense (ADR-003).
3. **Routing**: `Router.php` performs clean-room regex `:param` matching and populates `$request->getParam()`; no external router.
4. **Middleware chain** (order matters):
   - `CsrfMiddleware`: validates `_csrf` POST field or `X-CSRF-Token` header via `hash_equals()` on POST/PUT/PATCH/DELETE before dispatch; rejection → audit log + HTTP 403.
   - `AuthMiddleware`: session resolution, uniform auth errors.
   - `RoleMiddleware`: bitmask RBAC check against session state; failure → HTTP 403.
5. **Controller → Service → Database**: controllers orchestrate; services own domain invariants; `App\Core\Database` abstracts PDO across MySQL/SQLite.
6. **Response**: `Response` handles web/JSON negotiation, `APP_DEBUG`-gated stack traces, and base-path-aware redirects for XAMPP subdirectory installs.

## 12. Data Architecture

### 12.1 Dual-Driver Persistence (ADR-002)

`App\Core\Database` wraps PDO and selects the driver at runtime:

| Concern | MySQL 8.0 | SQLite3 fallback |
|---|---|---|
| Timestamps | `NOW()` | `CURRENT_TIMESTAMP` |
| Auto-increment | `AUTO_INCREMENT` | `AUTOINCREMENT` |
| Row locking | `SELECT ... FOR UPDATE` | `BEGIN IMMEDIATE` |
| JSON columns | native `JSON` | `TEXT` parsed in app layer |
| Full-text | `FULLTEXT INDEX` | `LIKE` patterns |

All queries are parameterized and ANSI-SQL compliant. On primary connection failure the runtime switches to `storage/fallback.sqlite` without human intervention — verified by `dev/scripts/sh/test-failover-chaos.sh` (`just test-chaos`).

### 12.2 Schema (22 tables, parity-verified)

See PRD §5. Concurrency-critical table:

```sql
reservation_slots (
  org_id INT NOT NULL,
  table_id INT NOT NULL,
  slot_start_utc ... NOT NULL,
  PRIMARY KEY / UNIQUE (org_id, table_id, slot_start_utc)
)
```

### 12.3 Financial & Inventory Ledgers

`deposit_ledger`, `loyalty_ledger`, and `stock_movements` are **immutable append-only**: balances are derived, never stored.

```php
$balance = SUM(amount_centavos)  // deposit ledger
$points  = SUM(points_delta)     // loyalty ledger
```

Monetary values are integer centavos end-to-end (`price_centavos INT`); UTC for all timestamps. Recent fix: `DepositLedgerService`/`LoyaltyLedgerService` reset `$beganViaExec` after COMMIT/ROLLBACK to prevent double-rollback masking real domain exceptions.

## 13. Concurrency & Reservation Allocation

`TableAllocator` implements two-layer race safety (ADR-010):

1. **Time discretization**: all reservation times snap to 15-minute floors (`:00/:15/:30/:45`), producing deterministic slot keys.
2. **Atomic claim**: `BEGIN IMMEDIATE` transaction → `SELECT ... FOR UPDATE` on existing slots → overlap check → `INSERT` into `reservation_slots` (UNIQUE constraint as final arbiter) → `COMMIT`; any conflict → `ROLLBACK` → caller surfaces "table unavailable" or retries.

Cancellation path (ERP, guest self-service, or no-show): delete slot rows → mark reservation `cancelled`/`no_show` → `Audit::log` → `WaitlistService::backfill()` promotes the next matching waitlist entry. `completeReservation` follows the same slot-release discipline.

## 14. Security Kernel

| Layer | Mechanism |
|---|---|
| CSRF | Universal `CsrfMiddleware` pre-dispatch; `Session::verifyCsrf()` defense-in-depth in POST handlers; fetch helper injects `X-CSRF-Token` for JS clients. |
| Auth | `PASSWORD_BCRYPT`/`PASSWORD_ARGON2ID`; `session_regenerate_id(true)` on login; uniform errors (no enumeration). |
| Throttling | `LoginThrottle`: 5 failures per email per 15 min → HTTP 429. |
| Authorization | Bitmask RBAC (`ROLE_FRONTOFHOUSE=8`, `ROLE_KITCHEN=16`, …); `RoleMiddleware` → 403. |
| Tenant isolation | Mandatory `org_id`/`restaurant_id` predicates on every query; IDOR → 403. |
| Headers | Strict CSP (`default-src 'self'` …), no inline styles **or** inline event handlers. |
| Debug surface | `/diagnostics/sabotage` returns 404 unless `APP_DEBUG === 'true'`. |
| PII | DPA 2012 / RA 10173 pseudonymity: no legal names anywhere in repo, docs, seeds, or history; attribution via handles only (Lyra Phasma, Yani, arezione, eyaa_b, Shiella, zylin, xxza, chyi). |

## 15. Frontend & Theming Design (ADR-008, ADR-012)

- **Zero inline styles AND zero inline event handlers** repo-wide (verified by test suite); all styling via CSS custom properties implementing the Phasmotaxis token set (§2) in `base.css`, `app.css`, `themes/{default,lyra,hiraya,katipunan}.css`.
- **Theme resolution cascade** in `layouts/header.php`: user cookie override → authenticated session tenant (`tenant-hiraya-001`, `tenant-katipunan-002`) → request URI pattern → platform default.
- **Theme engine** (`theme-engine.js`): zero-dependency vanilla JS switcher, dual persistence (`localStorage` + `theme` cookie, `SameSite=Lax`, 1-year), live DOM mutation without reload.
- **Air-gap**: all fonts/styles/scripts/images served locally from `src/public/assets/`; no CDN at runtime.
- **Storefront shell**: `.reference-page` editorial layout is the default unauthenticated surface; authenticated ERP users land in `.app-shell`.

## 16. Testing & Verification Architecture

| Suite | Command | Coverage |
|---|---|---|
| Adaptive runner | `just test` | `dev/tests/runner.php` + `test-hardening.php`; auto-falls back to host PHP + SQLite when Docker is down. Current baseline: 41/41 integration, 82/82 hardening. |
| Unit tests | `php dev/tests/unit/run_unit.php` | Validator, LoginThrottle, FeatureFlagService. |
| Concurrency | `dev/tests/test_concurrency.php` | Simultaneous booking races against `TableAllocator`. |
| Chaos | `just test-chaos` | Kills MySQL container mid-run; asserts SQLite failover and write persistence. |
| Sabotage | `just test-sabotage` | `test-panel-sabotage.sh` deletes/alters code blocks; asserts diagnostic kernel renders instead of 500 white-screen. |
| Route audit | `just screenshot` | `screenshot_routes.py` captures all canonical routes for a11y/visual review. |
| DB benchmark | `just benchmark-db` | `benchmark_queries.py` asserts < 25 ms SLA on indexed queries over 100k+ seeded rows (`just seed-stress`). |
| Lint | `php -l` per file / find loop | 100% syntax pre-flight before any task is marked complete. |

**Definition of Done** (invariant #10): empirical verification only — exit codes, test counts, container states. Self-reported completion is treated as unverified (Cartesian zero-trust).

## 17. Deployment Topology

- **Dev**: Docker Compose — `nginx`, `php:8.3-fpm`, `mysql:8.0`; `just setup/build/up`; `just doctor` runs an 18-point environment audit; `ensure-docker.sh` auto-escalates across Linux systemd, macOS Colima/OrbStack/Docker Desktop, and Windows Docker Desktop/WSL2.
- **Offline**: `dev/scripts/sh/pre-cache.sh` exports images to tarballs; `dist/dcit24-resto-erp-xampp.zip` bundles source + seeds + `.htaccess` for XAMPP/WAMP (`http://localhost/dcit24-resto-erp/public/`).
- **Automation**: all workflows centralized in the root `justfile` (`just migrate`, `just seed`, `just paper`, `just package`, `just check-links`, …).

## 18. Module Map (pointers)

- Entry & routing: `src/public/index.php`, `src/app/Core/{Router,Request,Response,Database,Session,ErrorHandler,Audit}.php`
- Middleware: `src/app/Middleware/{CsrfMiddleware,AuthMiddleware,RoleMiddleware}.php`
- Controllers: `src/app/Controllers/` (SuperAdmin, Admin ERP suite, Customer portal suite)
- Services: `src/app/Services/` (`TableAllocator`, `FeatureFlagService`, ledger services, `WaitlistService`)
- Views: `src/app/Views/` (layouts, dashboards, admin, portal) — semantic classes only
- Assets: `src/public/assets/{css,js}` — token-driven, theme-partitioned
- Schema/seeds: `src/database/` (migrations + `seeds/002_eval_users.sql` etc., applied in sorted order by `dev/scripts/py/migrate.py` on both drivers)
- Tests: `dev/tests/` (single consolidated test tree)
- Specs/ADRs: `docs/dev/specifications/architecture.md`, `docs/dev/specifications/contracts/`

---

## 19. Cross-Cutting Quality Systems — Human-Centered UX, Transactional Email & SEO

Three platform-level systems sit alongside the userspace design above. They share one invariant with everything else in this document: **empirical verification over self-report** — every claim below is backed by an automated check, a persisted audit row, or a served artifact.

### 19.1 Human-Centered UI/UX Overhaul

The diner-facing surface was reworked around human needs rather than screen real estate:

- **Responsive two-column booking card**: the restaurant storefront booking form is a single semantic card that reflows to two columns on tablet/desktop (details left, availability/table selection right) and stacks to one column under the mobile breakpoint. Party size, date, time, and table selection stay above the fold at every viewport in the §4.4 breakpoint ladder.
- **Hour + quarter-hour booking picker**: the 45-chip slot grid and redundant `datetime-local` input were deleted. Guests pick Date, Party Size, Hour (`09`–`22`), and a 15-minute window (`00–14`, `15–29`, `30–44`, `45–59`) via two selects or the sliding `.time-picker-modal`; a single-line availability pill (`✓ 6 tables available at 7:00 PM PHT`) reflects live `/discover/{id}/availability` data. The form works without JS (server composes `start_at` from `date`+`hour`+`minute`) and submits the canonical hidden `start_at_utc` when enhanced.
- **WCAG AA contrast, machine-verified**: muted-text tokens were darkened (`#718078` → `#5f6a63`, ~3.6:1 → ~4.8:1 on ivory/cream) and micro-labels raised to a legible floor (0.7rem). A full-DOM `TreeWalker` scanner in `test_human_ui_ux.py` now walks **every visible text node and form control** on `/`, `/discover`, `/restaurants/{slug}`, `/login`, `/admin/dashboard`, and `/superadmin/dashboard` in **all 4 themes** (plus `prefers-color-scheme: dark`), computes WCAG 2.1 relative luminance with proper alpha compositing of translucent ancestor backgrounds, and fails the build on any pair below 4.5:1. A styled-assets gate (`>=2` stylesheets, `>50` cssRules, non-UA font, zero broken images) runs before every visual assertion so unstyled renders can never false-pass; `screenshot_routes.py` captures all **105 specimens (35 canonical routes × 3 viewports)** against live HTTP with `/assets/*` response assertions — `file://` captures are banned.
- **Form-control contrast guarantee**: `.booking-form`, `.review-form(-card)`, `.panel`, `.modal`, and `.time-picker-modal` controls hard-resolve to the theme `--input-bg`/`--input-ink`/`--input-border` tokens with styled `::placeholder`/`option` colors, so dark-on-dark inputs are impossible in any theme.
- **Login portal tabs**: `.portal-tabs` is a 3-column grid; each `.portal-tab` is a centered `min-height: 42px` nowrap control — the Playwright audit asserts identical heights, single-line text, and aligned tops on desktop and mobile.
- **Clean sign-out**: `GET /logout` renders a CSRF-protected confirmation card; `POST /logout` destroys the session and lands on `/login?logged_out=1`.
- **PHT diner-facing times**: all customer-visible times render in Philippine Time (UTC+8) on a 12-hour clock with AM/PM. Storage, slot keys, and `reservation_slots.slot_start_utc` remain UTC — localization is a presentation-layer concern only, keeping the §13 concurrency math timezone-free.
- **`is_listed` directory curation**: a per-tenant flag decouples public discovery visibility from operational `is_active`. `/discover`, `sitemap.xml`, and JSON-LD emission all filter on `is_listed`, so the platform can curate the directory without deactivating a tenant's ERP.
- **Distinct covers**: each featured restaurant carries unique cover artwork so discovery cards differentiate visually — status and identity are never conveyed by color alone (§9).

### 19.2 Transactional Email Architecture (Gmail SMTP)

Booking confirmations, waitlist alerts, and account verification cannot depend on a third-party SaaS, but they must not silently vanish either. The mail layer is therefore a two-mode design:

- **`MailerService`** (`src/app/Services/`): single transport for all outbound mail. Supports Gmail SMTP over STARTTLS (587) and implicit SSL (465); host, port, credentials, and mode come from environment configuration — never hardcoded, never committed (air-gap invariant §8 unaffected: SMTP is an outbound channel, not a runtime asset dependency).
- **Log-mode fallback**: when SMTP credentials are absent or the relay is unreachable — the normal state in an offline evaluation venue — the mailer degrades to log mode and persists the full message payload to `notification_logs` with status `logged` instead of throwing. Mail failure can never 500 a booking.
- **Email verification tokens**: account flows issue single-use, expiring tokens; verification state transitions are persisted and audit-logged.
- **`notification_logs` audit**: every send attempt writes an append-only row (recipient, template/key, status `sent|logged|failed`, timestamps) — the same append-only discipline as `deposit_ledger`/`loyalty_ledger`/`stock_movements` (§12.3). `NotificationService::record` remains the booking-side intent logger; `MailerService` is the delivery side.

### 19.3 Search Engine Optimization Pillar

The public storefront is engineered to be crawlable without sacrificing the privacy invariant (floor-plan geometry never leaks — PRD §2.3):

- **Semantic slug routing**: public restaurant pages resolve at `/restaurants/{slug}` (the tenant `subdomain`, e.g. `kokoks`, `dos-tres`). Surrogate IDs remain valid for API and ERP references; slug→tenant resolution is a presentation-layer alias, not a schema change.
- **Canonical URL normalization + 301 redirects**: `/restaurants` and `/restaurants/{slug}` are the only canonical public addresses. Every internal link (cards, CTAs, hero search, nav, footer, booking back-links, review redirects, admin storefront links) targets them; `sitemap.xml` lists only canonical URLs. Legacy `/discover/{id|slug}` and non-canonical `/restaurants/{tenant-id}` HTML requests receive `301 Moved Permanently` to `/restaurants/{slug}` with the query string preserved; JSON API calls keep the legacy contract. `<link rel="canonical">`, `og:url`, and Schema.org `url`/`@id` all resolve to the slug URL.
- **Schema.org JSON-LD**: restaurant pages embed a `Restaurant` entity (name, servesCuisine, address, aggregateRating, hasMenu) in a `<script type="application/ld+json">` block — CSP-safe because it is a data block, not executable script.
- **Dynamic `sitemap.xml` / `robots.txt`**: `sitemap.xml` is generated per-request from `is_listed` tenants (public routes only, with lastmod); `robots.txt` allows public surfaces and disallows `/admin`, `/superadmin`, `/api`, and authenticated paths.
- **Semantic landmarks & zero render-blocking assets**: pages keep `header/nav/main/footer` landmark structure with a single `h1` per page; all CSS/JS/fonts remain local and non-render-blocking under the §8 CSP — SEO gains come from markup and routing, never from CDN tricks that would break the air gap.
