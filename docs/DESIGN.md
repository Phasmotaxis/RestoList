# Design System — Editorial Daylight & Obsidian Hospitality OS

> ## LIVE DEPLOYMENT: [https://panlasang-pinoy.lyra-on.top](https://panlasang-pinoy.lyra-on.top)

- **Root Navigation**: [README](../README.md)
- **Product Requirements**: [PRD](PRD.md)
- **Architecture Decisions**: [Architecture](dev/specifications/architecture.md)

---

## 1. Design Direction

The interface is a dense, daylight operations workspace rather than a marketing brochure. It is built from three visual materials: a cool off-white canvas, white paper cards separated by hairline rules, and an obsidian console chrome. A single signal vermilion accent marks primary actions and active navigation. Status is communicated with paired text + color pills so state is never color-only.

All CSS lives in one file: `src/public/assets/css/eims.css`. All interactivity lives in one deferred script: `src/public/assets/js/eims.js`. Zero inline styles, zero inline event handlers, zero external CDN assets, zero webfont downloads (system geometric sans fallback stack).

## 2. Color Tokens

| Token | Value | Purpose |
|---|---|---|
| `--canvas` | `#F8F9FA` | App background |
| `--surface` | `#FFFFFF` | Cards, drawers, inputs |
| `--recessed` | `#EEF1F5` | Recessed panels, skeletons, hover wash |
| `--hairline` | `#E2E5EA` | 1px structural borders |
| `--ink` | `#0F1419` | Obsidian primary text, console bar |
| `--slate` | `#52606D` | Secondary text and metadata |
| `--accent` | `#C93B2B` | Signal vermilion: primary buttons, focus ring, active nav |
| `--accent-hover` | `#A82E20` | Accent hover / link hover |
| `--accent-soft` | `#FCEBE8` | Accent wash |
| `--teal-ink` / `--teal-bg` | `#0F766E` / `#CCFBF1` | Available / approved |
| `--indigo-ink` / `--indigo-bg` | `#4338CA` / `#E0E7FF` | Reserved / confirmed |
| `--amber-ink` / `--amber-bg` | `#B45309` / `#FEF3C7` | Seated / occupied / waiting |
| `--slate-ink` / `--slate-bg` | `#475569` / `#E2E8F0` | Turnaround / cleaning / neutral |
| `--crimson-ink` / `--crimson-bg` | `#BE123C` / `#FFE4E6` | Cancelled / suspended / rejected |

## 3. Typography

- **Sans stack**: `"Plus Jakarta Sans", "Space Grotesk", "DM Sans", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif` — headings and UI text.
- **Mono stack**: `"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` with `font-variant-numeric: tabular-nums` — prices, reservation codes, timestamps, capacities, KPIs, coordinates.
- No serif display faces. No webfont requests.

## 4. Spacing, Radius, Elevation

- Radius scale: `--radius-sm: 4px`, `--radius-md: 8px`, `--radius-lg: 12px`. Pills use the pill radius; cards and buttons use `--radius-md`.
- Hairline borders do the structural work; shadows are reserved for slide-over drawers (`--shadow-drawer`).
- Focus ring: global `:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }`; no `outline: none` without replacement.

## 5. Page Architecture

### Public surface (`layouts/header.php`, `layouts/footer.php`)
- Compact single-row sticky top bar with brand, global venue search input, "My booking" lookup trigger, and a single "Staff console" entry.
- Landing page: concise hero with a live booking search widget (party size / date / time), venue directory preview, guest reviews. No photo strips, no numbered marketing filler, no chat bubble.
- Discovery workbench (`/restaurants`): sticky left filter rail (cuisine, price tier, capacity, date/time availability filter) + dense right venue catalog with live slot chips.
- Venue detail (`/restaurants/{slug}`): cover, metadata, tabbed workspace (`Overview & Menu` | `Reserve a table` | `Reviews & Waitlist`), categorized menu grid, table/zone selector, booking form.

### Console surface (`layouts/erp-header.php`, `layouts/erp-footer.php`)
- Obsidian top bar with role-aware workspace nav, venue switcher (for multi-venue staff), public-site link, sign out.
- Floor board: zone-grouped cards with status pills, occupancy duration, transition buttons (`available`, `occupied`, `cleaning`, `reserved`), inline guest assignment.
- Reservations queue: filter bar, inline lifecycle actions (confirm, seat, complete, cancel, no-show), new-reservation drawer, CSV export.
- Menu, waitlist, staff, reviews, analytics, inventory, purchase orders, users, zones, settings: purpose-built table/card layouts using the same tokens.

### Guest self-service
- `/bookings/lookup` lookup form + confirmation route showing reference code, status, reschedule, cancel.
- Waitlist join (`/waitlist/{id}/join`) and position tracking (`/waitlist/{token}/position`).

## 6. Components (canonical classes)

- Layout: `.topbar`, `.console-bar`, `.page-shell`, `.panel`, `.card`, `.card-grid`, `.stat-grid`, `.stat-tile`, `.recessed`
- Forms: `.field`, `.field-row`, `.input`, `.input-narrow`, `.checkbox-row`, `.filter-bar`, `.filter-rail`, `.form-error`
- Buttons: `.btn`, `.btn-secondary`, `.btn-ghost`, `.btn-danger`, `.btn-sm`, `.btn-block`
- Status: `.pill` + `.pill-{available,completed,approved,confirmed,reserved,pending,waiting,occupied,seated,active,cleaning,turnaround,cancelled,suspended,inactive,unavailable,rejected,no-show,neutral}`
- Tables: `.table-wrap`, `table.data`, `.table-actions`, `.pagination`
- Drawers & modals: `.drawer-backdrop`, `.drawer`, `.drawer.wide`, `.drawer-head`, `.modal-backdrop`, `.modal`, `.modal-actions`
- Booking/menu: `.workbench`, `.filter-rail`, `.slot-chips`, `.slot-chip`, `.venue-card`, `.tabs`, `.tab-btn`, `.menu-grid`, `.menu-item`, `.table-selector`, `.table-option`, `.review-card`
- Floor: `.zone-section`, `.zone-grid`, `.floor-card`, `.floor-card-head`, `.floor-meta`, `.floor-actions`
- Feedback: `.alert-{error,success,warning,info}`, `.toast`, `.empty-state`, `.error-panel`

## 7. Interaction Contract (`eims.js`)

All mutations are pessimistic: buttons submit via `fetch` with `X-CSRF-Token`, wait for HTTP 2xx, then redirect or refresh. Destructive actions route through an accessible custom confirm dialog (`askConfirm`) instead of native `confirm()`/`prompt()`/`alert()`. Server errors render field messages into `.form-error, [role="alert"]`.

`data-*` hooks: `data-async-form`, `data-async-action`, `data-booking-form`, `data-reschedule-form`, `data-cancel-booking-form`, `data-waitlist-form`, `data-drawer-target`, `data-drawer-close`, `data-tab`, `data-tab-group`, `data-tab-panel`, `data-tab-open`, `data-table-action`, `data-copy`, `data-menu-edit`, `data-auto-submit`, `data-live-slots`, `data-lookup-form`, `data-party-picker-open`, `data-party-picker-modal`, `data-date-picker-open`, `data-date-picker-modal`, `data-time-picker-open`, `data-time-picker-modal`, `data-dietary-picker-open`, `data-dietary-picker-modal`, `data-theme-select`.

## 7b. Themes

The `#theme-select` control (`partials/theme_switcher.php`) in public, auth, and console headers switches four palettes via `data-theme` on `<html>`: `default` Panlasang Pinoy (Warm Heritage), `hiraya` Manila Bistro (Light), `katipunan` Katipunan Grill (Rustic Smokehouse), and `lyra` Midnight Salo-Salo (Dark twilight violet, blurple, bubblegum pink). `eims.js` updates the attribute and writes the `theme` cookie; `partials/header.php` validates the cookie and renders `data-theme` server-side before CSS loads. All components consume semantic tokens (`--canvas`, `--surface`, `--recessed`, `--hairline`, `--ink`, `--slate`, `--accent`, `--accent-hover`, `--accent-soft`, `--on-accent`, status pairs, and `--console-*`).

## 8. Visual Media

The brand mark remains `src/public/assets/images/logo.svg`. All food and venue photography comes from the local Wikimedia Commons set in `src/public/assets/images/*.jpg` (41 files, credits and licenses in `ATTRIBUTION.txt`). `eims_restaurant_cover()` maps each venue by slug or cuisine keyword and falls back across the unique photo pool so no two cards share a default cover.

## 9. Accessibility & Responsive Rules

- Minimum 44px tap targets on interactive controls; visible focus rings; skip link to `#main-content`.
- Status uses text labels inside pills; errors use `role="alert"`.
- Breakpoints at 960px and 640px: filter rails collapse, tables scroll inside `.table-wrap`, grids reflow to single column, no horizontal page overflow at 390px.
- Form inputs use `label for`, inputs carry `id`, keyboard order matches visual order; drawers/modals close on Escape.
