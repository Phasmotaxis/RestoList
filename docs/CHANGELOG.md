> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).

<h1 align="center" style="font-weight: bold">
    Changelog
</h1>

This project adheres to [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) and this changelog follows [Keep a Changelog v1.1.0](https://keepachangelog.com/en/1.1.0/). Every versioned release uses exactly the six standard subsections — `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security` — and omits subsections that have no entries. `[Unreleased]` collects work merged to `main` that has not yet been assigned a version number.

**Types of Changes**

- `Added` for new features.
- `Changed` for changes in existing functionality.
- `Deprecated` for soon-to-be removed features.
- `Removed` for now removed features.
- `Fixed` for any bug fixes.
- `Security` in case of vulnerabilities.

---

## [Unreleased]

### Changed

- **Concierge LLM upstream moved to the secured public Ollama ingress**: `CONCIERGE_LLM_BASE_URL` is now `https://ollama-ckn.lyra-on.top/v1` (NetBird reverse proxy → bearer-gated Caddy on `ckn-deepseek-coder` `:11435` → Ollama `:11434`), with `CONCIERGE_LLM_MODEL=qwen2.5:3b-instruct` and the bearer token in `CONCIERGE_LLM_API_KEY`. Verified end-to-end: `POST /concierge/ask` returns grounded replies in ~6s. The Caddy layer (`/opt/ollama-caddy/Caddyfile`, `ollama-caddy` container, `--restart unless-stopped`, host network) rejects missing/invalid `Authorization: Bearer` with 401 and proxies authenticated traffic to Ollama.

### Added

- **Time-aware restaurant directory filtering**: `/restaurants` (and the legacy `/discover` alias) now honor the hero widget's `time` parameter. Valid `HH:MM` values are normalized to a PHT 15-minute slot inside the posted 11:00–22:00 window (out-of-window/invalid values disable the filter), and each listed venue is checked against real `reservation_slots` occupancy at that instant via `DiscoveryController::checkSlotAvailability()` — the same free-single-table / free-combinable-capacity semantics as `SlotAvailabilityController::getSlots`. Venues with no bookable unit at the requested slot are excluded from results; without `time`, the pre-existing capacity-only `checkDateAvailability()` path is unchanged.
- **Git-push auto-deploy webhook**: the Komodo stack `ckn-omv-main_08021_panlasang-pinoy` now has `webhook_enabled` + a per-resource `webhook_secret` + `webhook_force_deploy`, and the GitHub repo `Phasmotaxis/RestoList` has a `push` webhook targeting `https://komodo-ckn-omv-main.lyra-on.top/listener/github/stack/6b24b7c8feaa2db58866b286/deploy` (HMAC `X-Hub-Signature-256` verified). Every push to `main` now rebuilds and redeploys production automatically; `just ship` remains the manual path.
- **One-command ship pipeline (`just ship`)**: `dev/scripts/sh/ship.sh` chains the full release path for agents — `agent-push` (GitHub `main`, aborts the sequence on failure so a stale main is never deployed) → `ffs-sync` (fire-and-forget FreeFileSync remote) → `komodo-deploy` (new `dev/scripts/sh/komodo-deploy.sh` POSTs `DeployStack` to the Komodo Core API using `KOMODO_BASE_URL`/`KOMODO_KEY`/`KOMODO_SECRET` from `.env`, optional `KOMODO_STACK` override, default `ckn-omv-main_08021_panlasang-pinoy`). Both scripts are fail-safe opt-ins (warn + exit 0 when unconfigured; `*_STRICT=1` makes failures fatal) and never block on the actual sync/build. New justfile recipes: `komodo-deploy`, `ship`. AGENTS.md §3.6 and CLAUDE.md now mandate `just ship` after every committed unit of work; `.env.example` documents the `KOMODO_*` keys.
- **Grounded, persistent concierge chat**: `POST /concierge/ask` now injects a keyword-matched slice of the real restaurant directory (tenant names + matching menu items via `searchDirectory()`/`extractKeywords()`) into the system prompt with a hard "only name these restaurants" rule, and returns the matched venues as a `restaurants` array so the client linkifies them to `/restaurants/{slug}#reserve`. `GET /concierge/recommendations` accepts a `query` param applying the same keyword matching — cravings like "leche flan" now restrict candidates to restaurants that actually serve it (+25 craving-match score, "Serves: …" reason) instead of returning top-scored venues regardless of request. The guest chat transcript persists in `sessionStorage` (last 60 messages) so conversations survive page navigation.
- **Komodo production deployment stack**: added `compose.prod.yaml` (`name: panlasang-pinoy`) for the Komodo-managed Docker host, building the PHP-FPM `production` target, publishing only `APP_PORT` (8021) through nginx, keeping MySQL off the host network, and persisting `db_data`/`app_storage` named volumes. `deploy/mysql-initdb/00-panlasang-init.sh` bootstraps MySQL from the master schema, migrations, and seeds on first boot. Public identity now points at `panlasang-pinoy.lyra-on.top` in `dev/values/constants/main.yaml`, `Config` fallbacks, and the header meta fallback.
- **Expanded openly licensed storefront photography**: the local cover set grew from 10 to 22 Wikimedia Commons photographs (all CC0 / CC BY / CC BY-SA, per-asset attribution in `src/public/assets/images/ATTRIBUTION.txt`) covering silog, pancit, kare-kare, sinigang, bulalo, kakanin, kapeng barako, Korean fried chicken, inihaw na bangus, Filipino BBQ skewers, ube turon, and leche flan. `eims_restaurant_cover()`'s keyword map was widened to match the seeded catalog's dish vocabulary, so all 118 listed restaurants now resolve to a dish-relevant cover (verified: 19 distinct images, zero missing assets) instead of collapsing onto a handful of generic covers.
- **Per-tenant party size bounds (`tenants.min_party_size` / `max_party_size`)**: migration `013_tenants_party_size_bounds.sql` adds `TINYINT UNSIGNED` columns defaulting to 1–12 guests (MySQL-idempotent via `information_schema` guards; master DDL and featured-partner seeds updated, with demo variety — `kape-pandesal` 1–8, `dos-tres` 1–10, `samgyup-farm` 2–20). Enforcement is end-to-end: `BookingFlowController::create` validates against the tenant's bounds with a descriptive error, `SlotAvailabilityController::getSlots` clamps requested party sizes, the booking form's party-picker modal renders only the allowed range, and the concierge recommendation engine clamps per restaurant. Restaurant admins edit bounds via a new "Party Size Limits" panel on `/admin/settings` (`POST /admin/settings/party-limits`, CSRF-protected, 1–50 range, `min <= max`, audited as `UPDATE_PARTY_LIMITS`). All lookups degrade gracefully to the legacy 1–20 bounds when the columns are absent.
- **Restaurant catalog stress seeder (`just seed-restaurants`)**: `dev/scripts/py/seed_restaurant_catalog.py` generates ~110 realistic listed restaurant tenants — each with 2–3 dining zones, 9–15 floor-plan tables, 12–16 menu items, 2–5 approved reviews, 14–22 upcoming reservations complete with reservation-table links and 15-minute `reservation_slots` concurrency locks (UTC instants, conflict-free per table), plus waitlist entries — roughly 17k rows per run. Cross-driver like `seed_stress.py` (chunked multi-row `INSERT`s piped to `docker compose exec db mysql`, or direct SQLite for `storage/fallback.sqlite`), idempotent via subdomain dedup, deterministic via `--seed`.
- **Safeguarded LLM concierge endpoint (`POST /concierge/ask`)**: OpenAI-compatible `/chat/completions` proxy for the guest "Ask us" drawer, configured entirely server-side via `CONCIERGE_LLM_ENABLED`, `CONCIERGE_LLM_BASE_URL`, `CONCIERGE_LLM_API_KEY`, and `CONCIERGE_LLM_MODEL` (optional `MAX_TOKENS`/`TIMEOUT`; documented in `.env.example`). Safeguards: disabled-by-default 503 when unconfigured, CSRF-gated, per-session sliding-window rate limit (8 asks/60s), 500-char input cap with control-character stripping, restrictive dining-assistant system prompt, 3–30s upstream timeout with redirects disabled, and a 1200-char sanitized reply cap — the API key never reaches the client. `app.js` tries the LLM first and falls back to the deterministic `/concierge/recommendations` engine on any failure.
- **Tenant bio/tagline (`tenants.bio`)**: migration `012_tenants_bio.sql` adds a nullable `VARCHAR(280)` column seeded for all demo tenants. The booking page hero now renders the restaurant's cover artwork as a blurred-scrim backdrop with "Reserve \<name\>" and the bio (falling back to the generic reservation blurb when unset); the restaurant detail card shows the bio under the contact meta row. Restaurant admins edit it via a new "Public Bio" panel on `/admin/settings` (`POST /admin/settings/bio`, CSRF-protected, 280-char cap, audited as `UPDATE_BIO`).
- **Human-centered UI/UX overhaul**: responsive two-column booking card on the restaurant storefront, WCAG AA contrast remediation verified by an automated Playwright geometry/contrast audit (`dev/e2e/pw/test_human_ui_ux.py`, wired into `just test`), Philippine-time (PHT) 12-hour diner-facing time display end to end, an `is_listed` per-tenant directory-curation flag hiding institutional/test tenants from `/discover` and `/restaurants`, and distinct cover artwork per restaurant.
- **Gmail SMTP transactional email architecture**: `MailerService` transport supporting STARTTLS (587) and implicit SSL (465) with AUTH LOGIN and a log-mode offline fallback for air-gapped evaluation; single-use email verification tokens (`/verify-email`, `/verify-email/resend`); transactional dispatch on registration, staff invite, reservation confirmation/modification/cancellation, and waitlist promotion; `notification_logs` audit rows for every send attempt; and a CSRF-protected `POST /admin/settings/test-email` diagnostic. The HTML layout lives in `mail/templates/transactional.html` so served pages keep zero inline `style=` attributes under CSP.
- **Search engine optimization pillar**: semantic slug routing (`/restaurants/{slug}`) alongside surrogate keys, canonical URL normalization across `/discover` and `/restaurants`, Schema.org JSON-LD `Restaurant` structured data, dynamic `sitemap.xml` and `robots.txt`, strengthened semantic landmarks, and zero render-blocking assets.
- **Hour + quarter-hour booking picker**: the 45-chip slot grid and redundant `datetime-local` input were replaced by a `SCHEDULE & PARTY` 2×2 grid (Date, Party Size, Hour `09`–`22`, 15-Minute Window `00`/`15`/`30`/`45`) plus a CSP-safe sliding `.time-picker-modal` with synchronized hour/quarter-hour columns and a live availability pill; `BookingFlowController` accepts `date`+`hour`+`minute` (or `date`+`time`) as the canonical guest contract alongside `start_at`/`start_at_utc`, so the form works with and without JS.
- **Styled specimen capture**: `screenshot_routes.py` now renders all 39 specimens against live HTTP via Playwright with per-request `/assets/*` failure assertions and a styled-DOM gate (`>=2` stylesheets, `>50` cssRules, non-UA font, zero broken images); `file://` captures are banned. `test_human_ui_ux.py` gained the same gate plus a full-DOM `TreeWalker` WCAG contrast scanner with translucent-background alpha compositing across all pages, themes, and viewports.
- **Canonical SEO slug routing enforced**: every public link, card CTA, hero search form, navbar/footer entry, booking back-link, review redirect, admin "Storefront" link, and `sitemap.xml` entry now targets `/restaurants` and `/restaurants/{slug}`. Legacy `/discover/{id|slug}` and non-canonical `/restaurants/{tenant-id}` URLs issue a permanent `301` to the tenant's public slug (query string preserved); JSON API consumers keep the legacy contract. `HEAD` requests route as `GET` so status/redirect probes behave correctly.
- **Clean sign-out flow**: `GET /logout` renders a CSRF-protected confirmation card ("Sign out of PanlasangPinoy") instead of a bare 404; `POST /logout` destroys the session and lands on `/login?logged_out=1` with a "You have been securely signed out." notice.
- **Full-stack specimen matrix**: `screenshot_routes.py` now covers all 35 canonical routes across the public/diner, restaurant ERP, and superadmin userspaces — 105 styled live-HTTP specimens (35 routes × desktop/tablet/mobile) with the styled-DOM gate applied to every capture.
- **Themed full-page specimen coverage**: every PNG specimen is now captured with `full_page=True` (entire scroll length, not just the fold) once per viewport **and** once per platform theme (`default`, `lyra`, `hiraya`, `katipunan`) — 420 renders (35 routes × 3 viewports × 4 themes). Theme selection seeds the same `localStorage` keys `theme-engine.js` reads, so captures reflect the real themed render. Output naming: `<slug>_<viewport>_<theme>.png`.
- **Openly licensed storefront photography**: all ten food images in `src/public/assets/images/` re-sourced from Wikimedia Commons under CC0 / CC BY / CC BY-SA licenses, with per-asset attribution shipped in `ATTRIBUTION.txt` and summarized in the paper's new Third-Party Assets & License Credits chapter. The halo-halo SVG placeholder was replaced by a real photograph.
- **Panel presentation runbook**: `docs/PRESENTATION-SCRIPT.md` — a timed (~20 min) presenter script mapping slides, live demos, chaos/failover beats, and Q&A ammunition to the actual routes and `just` recipes.
- **Rendered specimen gallery in the paper**: all 420 viewport-fold screenshots (35 canonical routes × desktop/tablet/mobile × default/lyra/hiraya/katipunan themes) are captured live via `dev/scripts/py/capture_paper_shots.py` into `paper/assets/specimens/` and typeset as a per-route figure matrix in the appendix, so the monograph shows the actual themed UI at every viewport rather than describing it.
- **Route access & user journey guide**: `docs/USER-GUIDE.md` documents how to reach every canonical path (per-route access matrix with required role and navigation path), the seeded account table, and step-by-step journeys for guest/diner, customer, admin, front-of-house, kitchen, staff, and superadmin. The paper's route-specification chapter gained a matching "Canonical Access Paths and Role Journeys" section.
- **MySQL→SQLite write-through replication**: the `DB_SQLITE_PATH` file is now a hot replica of the MySQL primary, not just an empty failover shell. `SafePDO`/`SafePDOStatement` mirror every committed write (`INSERT`/`UPDATE`/`DELETE`/`REPLACE`/DDL) best-effort after primary success; first initialization bootstraps schema (master DDL + dual-driver migrations + seeds) then runs a one-time `INSERT OR REPLACE` snapshot sync with FK checks suspended and per-column intersection against `PRAGMA table_info`. MySQL idioms are translated (`INSERT IGNORE`, `NOW()`, `UTC_TIMESTAMP()`, `CURDATE()`, `LAST_INSERT_ID()`), replica statements are flagged `isMirrorReplica` to prevent loops, and mirror failures are logged/counted via `Database::getReplicaStats()` without ever failing the primary write. Opt out with `DB_REPLICA_ENABLED=false`.
- **Post-edit FreeFileSync push (`just ffs-sync`)**: `dev/scripts/sh/ffs-sync.sh` reads `FFS_BATCH_PATH` from `.env`, kills any still-running instance of the same `.ffs_batch` job (matched by escaped filename so unrelated FFS jobs are untouched), and launches a fresh push-only sync detached — agents never wait for the GDrive upload. AGENTS.md §3.6 and CLAUDE.md now mandate running it once after finishing file modifications; it is the automatic equivalent of pushing to the remote. The `P01.31.41+DCIT24.ffs_batch` job itself was switched to push-only semantics (`Right Create/Update/Delete="none"`), so the remote never writes back.

### Changed

- **Booking widgets go fully custom**: party size, date, and time are all modal pickers over hidden inputs — a sliding-window guest-count list, a calendar modal (month navigation, past-date disabling, today/selected highlighting), and the 15-minute slot picker; the readonly time display renders "7:00 - 7:14 PM" slot windows, the schedule row sits tighter against the availability row, and Confirm Reservation vs Cancel is a 4:1 flex pair. `GET /bookings/new` now 301-redirects to the canonical `/restaurants/{slug}#reserve` surface (prefill query preserved); all "Book a table" entry points, discover/home card CTAs, concierge recommendation URLs, and the sitemap point at the restaurant storefront.
- **Theme-coherent B2C storefront**: the landing page no longer hardcodes Panlasang Pinoy forest green. New `--b2c-*` custom-property tokens (hero ink/muted/line/dots, photo wells, CTA ink, band accents) default to the light palette and are overridden per theme — katipunan ("midnight salo-salo") now renders ember-brown hero/bands with orange step numerals, lyra renders blurple, hiraya renders warm heritage brown, and `default@dark` renders deep forest. `--forest-deep`/`--forest-hero`/`--forest-active` are likewise theme-scoped so footers, filter hovers, and review buttons follow the active palette.
- **Step icons**: the Discover/Reserve/Enjoy glyphs are now inline SVG icons (magnifier, calendar-check, star) instead of unicode characters.
- **SQLite schema parity**: `bootstrapSqliteSchema()` now applies `src/database/migrations/*.sql` (statement-by-statement, failures tolerated) and recovers literal `ALTER TABLE`/`CREATE TABLE` text embedded in MySQL prepared-statement migration blocks, so the fallback/replica schema carries post-migration columns (`is_listed`, `customer_email`, `guest_email`, `email_verified_at`, …) instead of drifting behind the MySQL primary.
- **Documentation cross-link completion**: every tracked Markdown file now links back to `README.md`, and the standard hub line additionally deep-links to the README documentation-map anchor, so every document transitively reaches every other document. The README map was completed with the two `docs/dev/audit/` reports and `docs/licenses/MIT.md`.
- **Specimen DOM snapshots untracked**: the 105 self-contained HTML captures under `docs/specimens/screenshots/html/` are regenerable byproducts of `screenshot_routes.py` (the styled-DOM gate consumes them ephemerally; the PNG renders remain the tracked artifacts). They are now gitignored and excluded from the FreeFileSync push filter.
- **README.md is now the documentation true north**: rewritten as a role-based navigation hub — a "start here" table for evaluators/developers/agents/researchers, a complete documentation map linking every tracked Markdown file, a repository layout and request-lifecycle orientation, deployment pointers, and the verification checklist. Every tracked Markdown document now carries a "Repository hub" backlink to `README.md`.
- **Paper governance chapter trimmed**: `09c-governance-audit.tex` was retitled "Engineering Governance: Contracts and Privacy Compliance" — the adversarial audit chronicle table, signature-findings narrative, multi-agent orchestration topology, and E2E campaign section were removed (their engineering content is already covered in the architecture, security, route-spec, and testing chapters), leaving the ADR table, formal subsystem contracts, and RA 10173 privacy governance. The reflections chapter's "Delivery Dimension" was likewise condensed from orchestration-topology detail to the solo-ownership + zero-trust verification narrative.

### Removed

- **Stale/redundant documentation cull (25 files)**: the completed AI recon-mission round logs under `docs/dev/ai/audit/` (`dcit24-*` and `iterative-*` series — findings preserved in `docs/ADVERSARIAL-TESTING.md`, CHANGELOG history, and git history), the point-in-time snapshots `docs/PROJECT-CONTEXT-HANDOFF.md`, `docs/REPO-STATE.md`, and `docs/LATEX-DATA-PACK.md` (superseded by the built monograph), the empty `docs/dev/ideas.md`, the stale session journal `docs/dev/ai-agent-handoff.md` (superseded by `docs/dev/ai/agent-handoff.md`), the 411-line `docs/dev/ai/philosophies-itec50-extracted.md` (already distilled into `AGENTS.md` §5), and the empty orchestration scaffold dirs `docs/dev/ai/{handoff,recovery,specification-interviews}/`. Standing audit reports (branding/theming, compliance rubric, rules reconciliation, diagnostics, paper restructure, PII scrub) were kept; `tasks.md` TASK-020/TASK-023 pointers were repointed accordingly.
- **Panel-examiner note on the landing page**: the "For panel examiners testing system defense resilience" card and its `.examiner-note` styles were removed from the public storefront; the `/diagnostics/sabotage` route itself is unchanged and remains gated behind `APP_DEBUG`.

### Fixed

- **Brand star icon centering**: the circled ✦ mark in the site header (`.brand-mark`) and footer (`.mark-icon`) now renders a true inline SVG four-point star (`display:block` inside the `place-items:center` circle) instead of the `✨` text glyph, whose emoji metrics sat off-center — horizontally and vertically centered in both locations across all themes.
- **"LOVED BY LOCAL DINERS" badge clipping**: `.ref-rating` lived inside `.ref-about-image` (`overflow:hidden`) with `right:-22px`, clipping its right edge at every viewport width. The badge now sits in a new unclipped `.ref-about-media` positioning wrapper with wider padding (`15px 26px`) and `white-space:nowrap`, so the full label renders.
- **Discover CTA alignment + accent**: `.ref-filters` switched from an equal-width grid to a right-aligned flex row, and "Book a table ↗" gained `.ref-filter-cta` — a solid accent pill (`--gold-cta-alias` bg, `--b2c-cta-ink` text, `--b2c-cta-hover` hover) instead of sharing the ghost-pill style. In the `lyra` (Midnight Salo-Salo) theme the B2C CTA tokens moved from neon amber (`#ffd100`) to bubblegum pink (`#ff59c6`/`#ff8fd0`), matching the theme's `--accent-primary`.
- **Experience steps enumeration**: `.ref-steps` no longer shows `01`/`02`/`03` numerals — steps are now separated by centered star glyphs (`.ref-step-star`, hidden on mobile where steps stack), with the article grid reworked for the icon+text mobile layout.
- **Restaurant cover uniqueness**: `eims_restaurant_cover()` gained a `?array &$usedImages` uniqueness set — every seeded partner subdomain maps to a dedicated photo, keyword matches that collide resolve to a deterministic unused pool image (`eims_restaurant_cover_pool_pick`, crc32-seeded), and `home.php`/`discover.php` pass a shared set (home pre-seeds the hero/about editorial photos). The local pool grew from 18 to 42 licensed photos (19 new Wikimedia Commons covers: crispy pata, afritada, mechado, paksiw, lumpia, siomai, mami, empanada, puto, kinilaw, pizza, burger, pasta, longganisa, tocino, biko, ensaymada, tsokolate, sago-gulaman; four mis-sourced picks were rejected and re-attributed). Verified: zero repeated cover images on `/`, `/restaurants` pages 1–6 (118 restaurants), across all viewports/themes.
- **Theme-coherent chrome**: the sticky site header and ERP sidebar no longer stay forest green under non-default themes — `--forest-sidebar-top`/`--forest-sidebar-bot` and the `--gold-cta*` tokens are now overridden per theme (katipunan smokehouse/ember, lyra twilight-violet/neon-amber, hiraya barako/antique-gold, default@dark deep forest), so header, sidebar, and primary CTAs follow the active palette.
- **Readability floor**: every sub-`0.8rem` font size across `app.css`, `base.css`, and `erp-panlasang.css` (nav items, labels, hints, badges, table headers, footer text — previously as small as `0.6rem`) was raised to a uniform `0.8rem` minimum.
- **Button rounding consistency**: `.btn.green-dark` carried a hardcoded `border-radius: 3px` that made the "View & book" CTA nearly square next to the 9px "Waitlist" button on `/restaurants`; the override is removed so all `.btn` variants share the size-appropriate radius.
- **Specimen capture lazy-image race**: `screenshot_routes.py` and `capture_paper_shots.py` now force `loading="lazy"` images eager and wait on `img.decode()` before asserting/screenshotting, so below-fold covers can no longer be flagged as broken or omitted from full-page renders (previously the largest asset, `samgyup.jpg`, intermittently failed the broken-image gate on mobile captures).
- Review moderation is now reachable end to end: the admin feedback queue gained the missing Approve action (previously the route existed but no UI control posted to it), approve/reject/reply redirect browsers back to the queue with a flash notice instead of rendering raw JSON, public review cards only render `approved = 1` rows, and a submitted review redirects diners back to the restaurant page instead of a raw JSON blob.
- WCAG AA contrast in dark themes: `.restaurant-response`, `#reviews h4`/review-form labels, `.ref-review-meta`, and `.ref-review-empty h3` no longer inherit unthemed dark-green ink on dark surfaces; they resolve through the per-theme `--review-ink`/`--ink` tokens (verified ≥4.5:1 across default, lyra, hiraya, and katipunan themes by the Playwright contrast audit).
- WCAG AA contrast sweep across every theme: new `--input-*`/`--label-ink`/`--accent-ink`/`--review-*` token set fixes invisible text inside dark booking/review panels, pale-on-white `.ref-review-comment`, `.ref-kicker.dark`, `.ref-filter`, `.ref-inline-link`, `.ref-rating` stars, hero `.ref-field` inputs, `.examiner-note` links, `.rating-bar`, ERP `.topbar`/`.specimen-link-*`/`.status-pill--accent` surfaces, and katipunan `--status-error` (lightened to `#f87171`); `default@dark` now defines `--green-soft`/`--paper`. Brand wordmark normalized to `PanlasangPinoy`; `Cafe &amp; Kape` double-encoding fixed; leftover `w3-*` test tenants purged from the dev database.
- Form-control contrast guarantee: `.booking-form`, `.review-form(-card)`, `.panel`, `.modal`, and `.time-picker-modal` inputs/selects/textareas now hard-resolve to the theme `--input-bg`/`--input-ink`/`--input-border` tokens with a legible `::placeholder` and styled `option` elements, so dark-on-dark control rendering is impossible in any theme.
- Login portal tabs (`Admin` | `Super Admin` | `Customer`) are now a 3-column CSS grid with vertically/horizontally centered, `min-height: 42px`, `white-space: nowrap` tabs — verified identical heights and single-line layout on desktop and mobile by the Playwright audit.
- Mobile overlap fix: the `.ref-rating` hero badge moves to the left edge under 760px so the fixed `.guest-chat-launch` button can no longer cover the `4.7 ★★★★★` rating.
- `mail/templates/transactional.html` stripped of inline `style=` attributes — the shared transactional email layout is now semantic HTML only, keeping the zero-inline-style invariant repo-wide.
- Error responses sanitized: exception details no longer leak to clients outside `APP_DEBUG`; purchase-order quantity and inventory deltas are bounded; `/health` output trimmed to liveness fields only.
- `dev/` test suite consolidated: one-off fixtures, stale value templates, and redundant E2E scripts removed; `dev/e2e/pw/` retains the three canonical specs (`test_human_ui_ux`, `test_redteam_adversarial`, `test_anti_slop`).

### Removed

- `src/app/Controllers/RestaurantDiscoveryController.php` — unrouted dead code superseded by `DiscoveryController`'s sort allowlist.
- `CustomerController` slimmed to `index()` + `dashboard()` — 13 unrouted delegate methods and unused collaborators deleted; also fixes a missing-import bug in `dashboard()`.
- Dead presentation code: `.table-wrap`, `.card-auth`, `.card-stat`, `.table-data`, and `.table-container` CSS rules removed from `base.css`/`erp-panlasang.css` after confirming zero view references.
- Paper tooling scripts `dev/scripts/py/extract_paper_specs.py` and `generate_paper_appendices.py` removed with the test-suite consolidation; `paper/appendix/00_index.tex` is now maintained directly.

### Security

- `POST /loyalty/earn` now requires a verified completed booking and is idempotent per reservation — arbitrary point minting is closed.
- `POST /bookings/:token/cancel` and `POST /bookings/:token/checkout` require guest-email re-verification before mutating reservation state.
- `GET /bookings/:token/confirm` no longer mutates state — it renders a confirm interstitial; only `POST /bookings/:token/confirm` performs the confirmation, closing the link-prefetch/crawler state-change vector.

---

## [1.3.0] - 2026-12-11

### Added

- Added `dev/scripts/py/seed_users_stress.py`, a mass-account stress seeder that distributes configurable volumes of users (default 15,000) and audit logs (default 25,000) across existing tenants without polluting `/discover`; all seeded accounts share the `Password123!` bcrypt hash for evaluation login.
- Added `docs/ADVERSARIAL-TESTING.md` documenting the two-wave Playwright green/red-team E2E campaign (~1,400 live checks), the defect taxonomy it produced, the hardening invariants it locked in, and how to re-run the suites under `dev/e2e/pw/`.
- Added wave-3 E2E artifacts under `dev/e2e/pw/` (`w3_*` green/red-team specs, reports, and raw results) covering public consistency, auth/customer flows, admin ERP, SuperAdmin at scale, cross-cutting a11y, security probes, state-machine abuse, and UI/UX red-team sweeps.

### Changed

- Rebranded all customer-facing display strings from "Lyra Phasma" to "Panlasang Pinoy": `PANLASANG PINOY` storefront wordmark, `panlasangpinoy.` ERP console brand, page titles, footer/about copy, stylesheet renamed to `erp-panlasang.css`, and header brand tag now renders the tagline "The taste of Filipino hospitality." from system config. Author/copyright metadata now reads "Phasmotaxis Team" (`system.author`, `pdfauthor`, paper title page).
- Rewrote `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, and `.github/ISSUE_TEMPLATE/task_ticket.md` for the solo-author/agent workflow, removing references to the retired team task queue, onboarding handbook, and Messenger claiming protocol.
- Consolidated project documentation to solo authorship: the paper's roster, reflections, and governance chapters were rewritten for single-author attribution under the Phasmotaxis Team name with Lyra Phasma as sole author.

### Removed

- Retired the group-delivery documentation suite now that the project is solo-authored: `docs/TEAM-ALLOCATION.md`, `docs/TEAM-ALLOCATION-TASKS.md`, `docs/TEAM-ONBOARDING-GUIDE.md`, `docs/TEAM-TASK-QUEUE.md`, and `docs/GROUPMATE-START-HERE.md`. All inbound links in `README.md`, `docs/AI-BRIEFING.md`, `docs/CODE-MAP.md`, `docs/MODIFICATION-GUIDES.md`, `docs/AI-TOOLING.md`, and `docs/PROJECT-CONTEXT-HANDOFF.md` were repointed to `AGENTS.md`/`CONTRIBUTING.md` or removed. Also removed the stale `CODEBASE-STATE-REPORT.md` snapshot superseded by `docs/CODE-MAP.md`.

### Fixed

- WCAG AA contrast remediation: muted text tokens darkened from `#718078` (~3.6:1 on ivory/cream surfaces) to `#5f6a63` (~4.8:1) across `themes/default.css`, `app.css`, and `erp-panlasang.css`; unthemed `base.css` fallbacks moved from `#827b74` to `#6e675e`; ERP table headers `#8a968e` → `#5f6a63`; storefront muted literals `#778074` → `var(--muted)`.
- Readability: storefront micro-labels (`.ref-field label`, `.ref-trust`, `.ref-rating small`) bumped from 0.55rem (~8.8px, below legible minimum) to 0.7rem, and the mobile `.ref-trust` override from 0.5rem to 0.65rem.
- Wave-3 QA remediation: `/admin/users`, `/admin/staff`, `/superadmin/users`, and `/superadmin/audit-logs` are now paginated (50 rows/page) via a shared `partials/pagination.php` component instead of rendering thousands of rows; `/superadmin/users` Tenant column now JOINs `tenants` for real names; staff roster surfaces pending invites and flash feedback, and staff invite/revoke/role POSTs redirect for browsers instead of returning raw JSON.
- Security: guest bookings no longer bind `reservations.customer_id` by unverified email — only an authenticated session user whose email matches gets bound, closing a cross-customer deposit/loyalty theft path at checkout; admin reservation `customer_id` is now validated to belong to the organization; `GET /loyalty/points` no longer auto-creates guest users; SuperAdmin org create/update now validates subdomain format and returns proper 4xx/5xx JSON statuses; `party_size` rejects non-numeric input on booking, waitlist, and admin reservation writes.
- UX/a11y: skip-link added to storefront and ERP layouts (WCAG 2.4.1); dead "Cancel Reservation"/"Leave Queue" controls hidden on terminal-state pages; dead "Edit" link hidden for SuperAdmin rows in the tenant user roster; error pages use `h1`; login page shows the brand tagline; feature-gated ERP sidebar links and admin dashboard modules are hidden per tenant `org_feature_flags`.
- Added a dedicated admin restaurants view and gated public navigation links behind the same feature-flag evaluation used by the ERP shell.

---

## [1.2.0] - 2026-12-09

### Added

- Added `src/database/seeds/003_featured_partners.sql` seeding six featured Filipino partner restaurants (KOKOKS, Dos Tres, KripyPapi, Kape & Pandesal, On D Wings, Samgyup sa Farm Fresca Indang) as additional tenant organizations with feature flags, dining zones and floor-plan tables, full reference menus (integer centavos), and approved guest reviews; mirrored in section 23 of `src/database/dcit24_resto_erp.sql` for XAMPP/SQLite bootstrap. Existing tenants, eval accounts, and fixtures are unchanged.
- Added wave-2 Playwright green/red-team E2E artifacts under `dev/e2e/pw/` (GT1 regression, GT2 coverage, RT1 fix-regression, RT2 injection, RT3 state-machine specs, reports, and raw results).
- Added `src/app/autoload.php`, a single PSR-4-style autoloader for the entire `App\` namespace (`App\Core\X` → `app/Core/X.php`, etc.). Every entry point (`src/public/index.php`, `dev/tests/runner.php`, `dev/tests/unit/run_unit.php`, `dev/tests/test_concurrency.php`) now requires it once, replacing ~70 manual `require_once` lines — adding a new class requires zero registration anywhere.
- Added comprehensive teammate onboarding documentation suite: `docs/AI-BRIEFING.md` (single agent-orientation doc with copy-paste prompt for any AI coding agent), `docs/CODE-MAP.md` (annotated inventory of every repository file, directory, and the end-to-end request lifecycle), `docs/MODIFICATION-GUIDES.md` (task-based "I want to change X → edit Y" recipes covering front-of-house views/themes, backend routing and middleware, dual-driver database work, services, testing, and justfile automation), and `docs/AI-TOOLING.md` (Devin CLI sign-up/install/usage guide plus Orca multi-agent orchestration instructions with Linux `/usr/bin/orca` screen-reader collision warning).
- Added `docs/GROUPMATE-START-HERE.md`, a five-step quickstart table-of-contents for new teammates covering AI tool install, app boot, agent briefing, task selection, and golden rules.
- Added "Chapter 0: AI-First Setup" to `docs/TEAM-ONBOARDING-GUIDE.md` instructing every teammate (and their AI agent) to install Devin CLI and Orca first, launch Devin in bypass mode (`devin --permission-mode bypass` / `/bypass`), and follow the Golden Git Workflow.
- Hardened `docs/AI-TOOLING.md` Devin CLI installation with prerequisite checks, PATH troubleshooting, auth recovery table, and a full bypass/autonomous permission-mode guide; expanded Orca setup with verification steps.
- Added Devin CLI + Orca install/verify/bypass sections to `docs/getting-started/` (handbook index, Linux prerequisites/installation/verification, Windows prerequisites/installation).
- Added Golden Git Workflow and bypass-mode rules to `docs/AI-BRIEFING.md` so agents follow branch/atomic-commit/PR discipline and skip permission prompts.
- Linked the new documentation hub entries from root `README.md` and added Code Map / Modification Guides pointers to `AGENTS.md` for agent discoverability.
- Rewrote `docs/PRD.md` and `docs/DESIGN.md` (v2.0.0) for the Phasmotaxis reservation platform: three-user-space product requirements, Phasmotaxis Design System token catalog, dual-voice typography, component inventory, and CSP rules.
- Rebuilt the B2B restaurant admin console shell (phasmotaxisflow.) and the B2C public storefront (PHASMOTAXIS) on the Phasmotaxis design system — sticky forest masthead, editorial serif hero, `.ref-booking` bar, `.ref-discover` cuisine-chip grid, `.digital-menu-list`, `.ref-experience` band, `.ref-reviews`, floating concierge panel, and split-screen login.

### Changed

- **Frontend redesign ("Tablely" warm SaaS aesthetic)**: adopted a warm-neutral design language inspired by modern restaurant-reservation SaaS — warm paper backgrounds (`#f7f5f2`), terracotta accent (`#b85c38`), white cards with 18px radius + hairline borders + soft shadows, pill buttons/badges, dark gradient hero banners, tinted status pills, and a sticky top navbar.
  - `themes/default.css` rewritten as the new "Tablely" warm theme and is now the **platform default theme** (previously `lyra`); all four themes gained new tokens (`--radius-lg`, `--pill-radius`, `--shadow-*`, `--hero-gradient`, `--hero-text-muted`).
  - `base.css` fully restyled (all existing selectors preserved for backward compatibility) and gained new component classes: `.hero-banner`, `.stat-card`, `.pill-badge`, `.status-pill--*`, `.tabs`/`.tab`, `.sidebar-nav`, `.table-wrap`, `.badge-warning`, plus styles for previously-unstyled view classes.
  - `app.css` floor-plan statuses moved to theme-token tinted pills; nav items are now pill-style with active states; added `.floor-plan-legend` styles.
  - `layouts/header.php` rebuilt as a sticky brand navbar (brand wordmark + theme switcher + pill nav); `layouts/footer.php` modernized; `theme-engine.js` fallback theme changed to `default`.
  - Deleted dead `src/public/assets/css/style.css` (unreferenced duplicate stylesheet).
- Rewrote `docs/TEAM-TASK-QUEUE.md` from 54 hyper-detailed step-by-step tickets into 24 broad outcome-based tickets across 9 epics. Tickets now state a Goal, Scope areas, Definition of Done, and Deliverable Path instead of scripted steps. Added dedicated epics for smoke testing & automated QA (TSK-08–TSK-10), manual cross-platform QA (TSK-11–TSK-13), and UI/UX polish (TSK-14–TSK-16), plus final integration/submission tickets (TSK-23–TSK-24). Updated all "54-ticket" references and ticket-ID examples in `TEAM-ONBOARDING-GUIDE.md`, `TEAM-ALLOCATION.md`, `TEAM-ALLOCATION-TASKS.md`, `GROUPMATE-START-HERE.md`, and `README.md`.
- Consolidated the test tree: deleted the stale root `tests/` mirror (`tests/runner.php`, `tests/integration/RestaurantERP_Test.php` were older duplicates of `dev/tests/`); moved `tests/unit/run_unit.php` to `dev/tests/unit/run_unit.php`. `dev/tests/` is now the single test tree.
- Removed `docker-compose.example.yaml` (stale hardcoded-credential duplicate of `docker-compose.yaml`).
- Synced the academic monograph with the Phasmotaxis UI: regenerated route specimens, fixed Symbola glyph coverage, corrected listings routing, and refreshed the live-inclusion appendix.

### Fixed

- Fixed double-rollback bug in `DepositLedgerService` and `LoyaltyLedgerService`: after an overdraw/insufficient-funds path rolled back an exec-begun SQLite transaction, the catch block rolled back again because `$beganViaExec` was never reset, producing `PDOException: cannot rollback - no transaction is active` that masked the real `InvalidArgumentException`/`RuntimeException`. The transaction closures now reset the flag after COMMIT/ROLLBACK.
- Fixed public menu HTML (`/menu/:id`, `/discover/:id/menu`) which rendered the 500 error card due to an unpopulated `$restaurantData`, and made `ReviewModerationController::approve` persist `reviews.approved = 1` (previously a no-op).
- Fixed SuperAdmin organization edit form submission (wired `is_active`), populated dashboard KPIs, and corrected audit tenant/IP columns.
- Fixed discovery filter entity-decoding, cuisine-tag derivation, admin reservation table validation, and a 375px mobile overflow.
- Deduped `app.js` on auth/ERP shells, repaired the admin waitlist HTTP 500, and added page `h1`s across views.
- Exposed confirm/no-show/cancel actions for pending reservations in the admin roster and corrected the stored reservation status transitions.

### Security

- Closed reservation lifecycle holes found by the state-machine red team: guest cancel restricted to `pending`/`confirmed`; admin `update()` can no longer set `completed`/`no_show` or resurrect terminal reservations and now releases slots on `→cancelled`; admin `cancel`/`noShow` reject terminal states; checkout re-verifies status under `SELECT ... FOR UPDATE` inside the settlement transaction; `bill_centavos` clamped to ₱50,000.
- Closed cross-tenant ledger theft: `customer_id` parameters in the loyalty and deposit portals must belong to the requesting org; deposit holds capped at ₱50,000 and loyalty earns at 10,000 points per call; successful guest bookings now remove the customer's open waitlist entries.
- Hardened request parsing against array-parameter denial-of-service: `Request::getBody()` collapses non-scalar values (`table_ids` keeps flat scalars only) and `Request::getParam()` returns defaults for arrays, eliminating "Array to string conversion" HTTP 500s across all list and booking endpoints; `ListQuery::str()` guards remaining direct `$_GET` reads.
- Neutralized CSV formula injection in `/user/export` (cells starting with `=`, `+`, `-`, `@`, tab, or CR are apostrophe-prefixed) and added `checkdate()` validation to `/discover/:id/availability` dates.
- Discover search now uses proper `ESCAPE '!'` LIKE clauses (literal `%`/`_` matching) plus compact alphanumeric matching so `dostres`/`dos-tres` resolve "Dos Tres".
- Tenant-scoped restaurant BOLA on admin restaurant routes; validated booking/waitlist redirect targets; added status guards and input caps; removed phantom-commit `setHeader` calls; hardened throttle overflow handling.

---

## [1.1.0] - 2026-12-06

### Added

- Added `src/database/seeds/002_eval_users.sql` seeding the documented evaluation tenants (Hiraya Bistro, Katipunan Grill) and six role-masked demo users; `dev/scripts/py/migrate.py` now applies every `*.sql` file in `src/database/seeds/` in sorted order for both MySQL and SQLite fallback. Seed data now also provisions per-tenant ERP module feature flags.
- Added inventory and purchase-order ERP admin module (`ingredients`, `stock_movements` append-only ledger, recipes/BOM, PO list/create/receive) behind the `enable_inventory_erp` feature flag, plus an expanded admin analytics dashboard with filters and KPI sections.
- Added `notification_logs` migration and wired booking alerts through `NotificationService::record` (status `mocked` — no external gateway).
- Gated floor-plan and staff-management routes behind per-tenant feature flags at the router level.
- Added a fail-fast, non-masking test pyramid and wired static hygiene gates (PHP lint, `strict_types`, zero inline styles, rebrand residue, dangerous-function scan, gitleaks/PII checks) into `just test`.
- Added `src/database/bootstrap_superadmin.php`, a command-line-only script that creates the first SuperAdmin from `SUPERADMIN_EMAIL` and `SUPERADMIN_PASSWORD`, and leaves an existing `password_hash` unchanged.
- Added `check_links.py` markdown link verification (`just check-links`) wired into `just test`, the unified `docs/getting-started/` handbook index, and `dev/scripts/py/screenshot_routes.py` CSRF-aware route capture.
- Added `AdminController::editUser`/`updateUser`/`deleteUser` and `SuperAdminController::editOrganization`/`updateOrganization` with `App\Core\Validator` field-level rules, `App\Core\Audit::record` audit rows, `App\Core\ListQuery` search/sort/role filtering with bound parameters and whitelisted sort maps, and self-deletion/privilege-escalation guards.
- Added `App\Core\CsrfMiddleware` enforcement coverage extended to every state-changing route, `_csrf` hidden fields on all remaining POST forms (customer booking, booking confirmation cancel, restaurant review, waitlist join/cancel), and a `csrf-token` meta tag plus `window.eimsFetch` header-injecting fetch wrapper in `src/public/assets/js/app.js`.
- Rebuilt the XeLaTeX academic monograph: chapters 1–10 with the ITEC50 visual system, mermaid ERD, pseudonymized team roster and RA 10173 privacy notice, verbatim-appendix hardening, and a live-inclusion annotated-source appendix (~1,300+ compiled pages). Recompiled `paper/main.pdf` verified via `latexmk -xelatex`.
- Completed the repo-wide DCIT24 course-code rename across content, packaging targets, and documentation.

### Changed

- Snapped reservation slot windows to 15-minute boundaries (`:00/:15/:30/:45`) and made checkout atomic end-to-end (`TableAllocator::completeReservation`, deposit settlement deduction, loyalty accrual).
- Normalized named parameters for native prepared statements across dual-driver queries; finished exec-started SQLite transactions via driver-aware `exec` COMMIT/ROLLBACK; made reservation slot cleanup portable across MySQL and SQLite.
- Changed `APP_DEBUG` default from `true` to `false` in `.env.example` and `docker-compose.yaml` for production-safe defaults; developers must explicitly opt in to debug mode.
- Added the `dcit24-resto-erp-xampp.zip` packaging target and schema symlink for turnkey offline deployment.
- Updated `docs/dev/theming-guide.md`, `docs/dev/tooling.md`, and `README.md` for the diagnostics/auto-escalation engine and theme system.

### Removed

- Removed the dead duplicate Wave-1 services bundle and unused `AuditLogger` service (audit logging consolidated onto `App\Core\Audit`).
- Removed seeded `Password123!` accounts from `init_seed.sql` and `Database::bootstrapSqliteSchema`, so a fresh install creates no user rows; evaluation accounts are now provisioned exclusively through `src/database/seeds/002_eval_users.sql`.

### Fixed

- Fixed `DiningTablesController` and `TableAllocator` temporal evaluations to synchronize on UTC with explicit bound parameters (`gmdate('Y-m-d H:i:s')`), eliminating the 8-hour timezone offset.
- Fixed reservation overlap detection to fetch from the prepared statement after executing it.
- Fixed dual-driver metrics SQL and wired `ListQuery` into the SuperAdmin users roster.
- Fixed SQLite transaction handling so exec-begun transactions commit/roll back exactly once (see also 1.2.0 ledger fix).
- Updated `dev/scripts/sh/test-panel-sabotage.sh` with explicit `APP_DEBUG=true` flag for visual diagnostic console verification and `APP_DEBUG`-gated sabotage status acceptance in the specimen suite.
- Removed the hardcoded test password `Password123!` from tracked specimen `docs/specimens/screenshots/09_admin_users.html`.

### Security

- Added universal `App\Middleware\CsrfMiddleware` enforcing per-session CSRF token validation on every state-changing request (POST/PUT/PATCH/DELETE) before route dispatch, accepting `_csrf` POST fields or the `X-CSRF-Token` header with `hash_equals()` comparison, logging rejections to the audit trail, and rendering HTTP 403 on failure.
- Extended `Session::verifyCsrf()` to also accept the `X-CSRF-Token` header for JSON/AJAX clients, and added `Session::verifyCsrf()` defense-in-depth calls to all POST handlers across DiningZones, DiningTables, Waitlist, MenuItem, StaffRBAC, Restaurant, ReviewModeration, ReviewSubmission, WaitlistPortal, and DepositPortal controllers.
- Gated `/diagnostics/sabotage` behind `APP_DEBUG === 'true'`; the route now returns HTTP 404 in production builds.
- Hardened `DepositLedgerService` with strict positive integer validation across all mutation methods and driver-aware atomic overdraft protection (`executeAtomicDeduction` using `BEGIN IMMEDIATE` on SQLite and `SELECT ... FOR UPDATE` on MySQL), eliminating balance inflation and unauthorized overdraft vulnerabilities.
- Hardened `LoyaltyLedgerService` with positive points validation and driver-aware atomic transaction locking in `redeemPoints()`, eliminating race conditions and double-spending vulnerabilities.
- Expanded `dev/scripts/php/test-hardening.php` from 22 to 82 unit and source-level assertions, covering SQL injection payloads on sort, filter and search parameters, a grep check for forbidden calls in `src/`, XSS escaping of script and attribute payloads, mass assignment on `is_active` and `role_mask`, cross-tenant access through `AdminController::findManageableUser`, and `LoginThrottle::resolveClientIp` trusted-proxy handling.
- Enforced strict air-gap compliance in `src/public/index.php` Content-Security-Policy header by removing external font declarations in favor of `'self'`.
- Removed the hardcoded default password from `AdminController::createUser`; the admin now enters a password of 12 to 72 bytes, hashed with `password_hash`.
- Added per-session CSRF tokens in `Session::csrfToken` and `Session::csrfField`, and enforced them with `Session::verifyCsrf` on every POST handler, which returns HTTP 403 on mismatch.
- Called `session_regenerate_id(true)` through `Session::regenerate` after a successful login to prevent session fixation.
- Changed `Session::start` to `SameSite=Strict`, `Secure` when served over HTTPS, and `use_strict_mode`, so the session cookie is not sent on cross-site requests.
- Added `App\Core\LoginThrottle`, which refuses login after 5 failed attempts per client IP or per email within 15 minutes, and returns HTTP 429.
- Changed `AuthController::login` to verify unknown emails against a constant bcrypt hash and to return the same `Invalid email or password.` message for unknown emails and wrong passwords.
- Added `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options` and `Referrer-Policy` headers in `public/index.php`, with no inline script or style allowed.
- Changed `ErrorHandler::renderDiagnosticScreen` to show the stack trace and source only when `APP_DEBUG` is exactly `true`, and to log the full detail with a `request_id` through `error_log`.
- Changed `views/errors/500.php` to show a generic message and the `request_id` in production.
- Removed the `GET /logout` route, so logout requires a `POST` with a CSRF token.
- Moved the debug screen's inline `<style>` block to `public/assets/css/diagnostic.css`.
- Aligned `login_attempts` schema between SQL DDL, `LoginThrottle.php`, and the LaTeX Data Dictionary (`scope`, `subject`, `attempted_at`).
- Expanded `dev/scripts/sh/test-panel-sabotage.sh` with test 5/5 to verify `APP_DEBUG=false` suppresses stack traces and exception details in HTTP 500 responses.
- Scrubbed non-allowlisted personal identifiers repo-wide (RA 10173 / DPA 2012); scoped gitleaks to tracked content and fixed gate configs.
- Documented targeted account lockout (3-day hold) as a known design trade-off in `docs/GETTING-STARTED.md`, explaining the restaurant ERP security-availability balance: per-email rate limit (5 failures/15min) blocks brute force without emergency database intervention, per-IP limit (10 failures/15min) prevents collateral lockout on shared IPs.
- Verified `App\Core\LoginThrottle` dual-scope rate limiting: per-IP (10 failures/15min) and per-email (5 failures/15min) tracked separately, with only per-email counter cleared on successful login to deter distributed attacks.

---

## [1.0.0] - 2026-11-22

### Added

- Initialized repository directory structure matching the specification in [`docs/dev/specifications/architecture.md`](dev/specifications/architecture.md).
- Created root [`README.md`](../README.md) with bidirectional navigation links to operational runbooks and specifications.
- Added agent governance rules in root [`AGENTS.md`](../AGENTS.md) enforcing non-interactive shell execution, explicit Git staging, and documentation sync.
- Defined sub-task execution contracts `task-001-scaffolding.contract.md` and `task-002-docker.contract.md` in [`docs/dev/ai/tasks.md`](dev/ai/tasks.md).
- Implemented multi-stage containerization in [`docker/php/Dockerfile`](../docker/php/Dockerfile), [`docker/nginx/nginx.conf`](../docker/nginx/nginx.conf), and [`docker-compose.yaml`](../docker-compose.yaml) for isolated local development.
- Authored air-gap image archiving utility in [`dev/scripts/sh/pre-cache.sh`](../dev/scripts/sh/pre-cache.sh) for defense against connectivity loss.
- Configured task orchestration runner in [`justfile`](../justfile) with `setup`, `build`, `up`, `down`, `test`, and `pre-cache` targets.
- Added MIT license terms in [`LICENSE`](../LICENSE), [`docs/LICENSE.md`](LICENSE.md), [`docs/licenses/MIT.md`](licenses/MIT.md), and attribution ledger in [`docs/NOTICE.md`](NOTICE.md).
- Authored dynamic YAML metadata parser in [`src/app/Views/partials/header.php`](../src/app/Views/partials/header.php) consuming [`dev/values/constants/main.yaml`](../dev/values/constants/main.yaml) for unified application branding.
- Implemented Live Panel Sabotage verification suite in [`dev/scripts/sh/test-panel-sabotage.sh`](../dev/scripts/sh/test-panel-sabotage.sh) asserting error elevation, visual diagnostic rendering, and syntax integrity.
- Expanded `SuperAdmin` authority in [`src/app/Controllers/SuperAdminController.php`](../src/app/Controllers/SuperAdminController.php) to govern cross-tenant organizations, administrators, users, and audit records under ADR-006.
- Implemented full canonical 13-route inventory in [`src/public/index.php`](../src/public/index.php) and [`src/app/Core/Router.php`](../src/app/Core/Router.php).
- Created pure clean-room PHP YAML dictionary parser in [`src/app/Core/Config.php`](../src/app/Core/Config.php) eliminating external dependencies.
- Authored multi-session route verification suite in [`dev/scripts/py/screenshot_routes.py`](../dev/scripts/py/screenshot_routes.py) capturing visual specimens under [`docs/specimens/screenshots/`](specimens/screenshots/).
- Created database migration and seed runner in [`dev/scripts/py/migrate.py`](../dev/scripts/py/migrate.py).
- Engineered modular XeLaTeX academic defense paper in [`paper/`](../paper/) (`main.tex`, `preamble.tex`, `sections/`, `references.bib`).
- Authored static asset optimization and air-gap integrity verification script in [`dev/scripts/sh/optimize-assets.sh`](../dev/scripts/sh/optimize-assets.sh).
- Authored developer runbooks in [`docs/dev/testing-runbook.md`](dev/testing-runbook.md) and [`docs/dev/tooling.md`](dev/tooling.md).
- Added AI agent operational handoff ledger in [`docs/dev/ai/agent-handoff.md`](dev/ai/agent-handoff.md).
- Added rules reconciliation audit matrix in [`docs/dev/ai/audit/rules-reconciliation.md`](dev/ai/audit/rules-reconciliation.md).
- Implemented RA 10173 data portability CSV export endpoint (`/user/export`) in [`src/app/Controllers/UserController.php`](../src/app/Controllers/UserController.php).
- Built semantic HTML views for landing (`home.php`), tenant organizations, users directory, audit logs, and dashboards.
- Added dynamic MySQL-to-SQLite3 runtime database failover and automated container chaos test suite in [`dev/scripts/sh/test-failover-chaos.sh`](../dev/scripts/sh/test-failover-chaos.sh).
- Implemented high-load chunked transactional bulk data seeder (`100,000+` records) in [`dev/scripts/py/seed_stress.py`](../dev/scripts/py/seed_stress.py).
- Implemented relational query SLA benchmark runner in [`dev/scripts/py/benchmark_queries.py`](../dev/scripts/py/benchmark_queries.py) with results audited in [`docs/dev/audit/database-performance.md`](dev/audit/database-performance.md).
- Authored accessible modular CSS variable design system in [`src/public/assets/css/base.css`](../src/public/assets/css/base.css), [`themes/default.css`](../src/public/assets/css/themes/default.css), and [`themes/lyra.css`](../src/public/assets/css/themes/lyra.css) derived from `piiiiink.json` with WCAG AA compliance.
- Created zero-dependency vanilla theme switcher engine in [`src/public/assets/css/theme-engine.js`](../src/public/assets/css/theme-engine.js).
- Authored 5-minute theme extension guide in [`docs/dev/theming-guide.md`](dev/theming-guide.md).
- Built bifurcated multi-tier onboarding runbooks for Linux (`docs/getting-started/linux/`) and Windows WSL2 (`docs/getting-started/windows/`) with student AI prompt templates.
- Upgraded automated route testing suite in [`dev/scripts/py/screenshot_routes.py`](../dev/scripts/py/screenshot_routes.py) to capture multi-viewport specimens (`desktop`, `tablet`, `mobile`) and generate [`docs/dev/audit/accessibility-report.md`](dev/audit/accessibility-report.md).
- Added tenant-scoped restaurant ERP operations for dining zones, tables, reservation intake, and reservation administration.
- Added customer restaurant browsing, menu detail, and CSRF-protected reservation booking routes.
- Added comprehensive Restaurant Client ERP controller and view suite for Userspace 2 per `docs/SPECIFICATION.md` Section 2.2.B and Section 4: `DiningZonesController` & `DiningTablesController` (floor plan management, semantic grid layouts, real-time status mapping), `ReservationController` (15-minute boundary snapping, multi-table bookings, double-booking prevention via `TableAllocator`), `WaitlistController` (walk-in party queue with automated cancellation backfilling), `MenuItemController` (menu catalog and real-time 86-list toggling with kitchen-specific permissions), `StaffRBACController` (multi-tenant staff directory, invite tokens, role updating, strict privilege-escalation defenses), `AnalyticsController` (KPI metrics: table turnover, peak hour distribution, no-show rates, integer centavos revenue), `ReviewModerationController` (customer review moderation queue, spam heuristics, manager responses), and `RestaurantController` (tenant restaurant provisioning and settings).
- Added full Customer Portal routes and controllers for Userspace 3 per `docs/SPECIFICATION.md` Section 2.2.C and Section 4: `DiscoveryController`, `SlotAvailabilityController`, `BookingFlowController`, `MenuSyncController`, `WaitlistPortalController`, `ReviewSubmissionController`, `DepositPortalController`, `LoyaltyPortalController`, `ConciergeController`, and `CustomerController`.
- Implemented real-time discretized 15-minute slot table availability calculation with abstract capacity counts and privacy-preserving status indicators without leaking floor plan table IDs or coordinates.
- Implemented real-time booking lifecycle with RFC 5322 email validation, clock drift grace checks, atomic allocation via `TableAllocator`, email confirmation verification, and self-service cancellation with slot cleanup.
- Implemented kitchen 86-list live menu sync with centavo currency formatting and dietary/allergen tag extraction.
- Implemented remote waitlist registration with live queue position calculation and cancellation.
- Implemented review submission with 1–5 rating validation, minimum length check, and anti-spam heuristic hyperlink auto-moderation.
- Implemented feature-gated deposit and loyalty ledger portals protected by `FeatureFlagService::isEnabled` guards, append-only immutable balance calculations, and overdraft protection.
- Implemented deterministic Concierge recommendation engine scoring slots by dietary matches, non-peak bonus windows, and rating.
- Implemented customer portal semantic HTML5 views (`discover.php`, `restaurant.php`, `booking.php`, `booking_confirmation.php`, `waitlist.php`) under strict Content Security Policy.
- Added dynamic route parameter parsing (`:param`) and HTTP `PUT`, `PATCH`, `DELETE` methods in native `Router.php` and `Request.php`.
- Added comprehensive integration test suite in `tests/runner.php` and `dev/tests/runner.php` covering all Client ERP and Customer Portal endpoints with 40/40 tests passing (including table mutation guard and sort allowlist sanitization).
- Added `Request::setBody` to `App\Core\Request` for test and synthetic body parameter injection.
- Refreshed standalone air-gapped XAMPP deployment package (`dist/dcit24-resto-erp-xampp.zip`) via `dev/scripts/sh/package-xampp.sh` bundling the complete source, assets, and schema seeds.
- Verified academic monograph XeLaTeX compilation matching CvSU monograph requirements.
- Codified 10 master project engineering invariants derived from the ITEC50 Practical codebase directly into root `AGENTS.md` under `## Codified Project Philosophies (Adapted from ITEC50 Practical)` covering Cartesian zero-trust verification, clean-room vanilla PHP 8.3 architecture, dual-driver resilience, zero inline styles, pessimistic UI updates, 15-minute slot discretization, unified authentication, air-gapped self-sufficiency, task centralization, and red-team QA with 100% `php -l` pre-flight validation.
- Completed comprehensive Round 2 Red Team Adversarial Re-Audit in `docs/dev/ai/audit/dcit24-red-team-r2-re-audit.md`, empirically validating zero broken gates, dining table mutation guards, and sort allowlist sanitization under 40+ hostile SQL injection fuzz vectors.
- Added multi-tenant branding and theming engine (`TASK-022`) featuring modular CSS custom property stylesheets for Personal Platform (`src/public/assets/css/themes/lyra.css`), Filipiniana Heritage (`src/public/assets/css/themes/hiraya.css` for Hiraya Bistro), and Rustic Smokehouse (`src/public/assets/css/themes/katipunan.css` for Katipunan Grill).
- Implemented dynamic tenant theme resolution cascade in `src/app/Views/layouts/header.php` evaluating user cookie overrides, authenticated session tenant context (`tenant-hiraya-001`, `tenant-katipunan-002`), request URI patterns, and platform defaults.
- Added accessible zero-dependency live stage theme switcher in global navigation header (`src/public/assets/css/theme-engine.js` and `src/app/Views/layouts/header.php`) with dual persistence in `localStorage` and `theme` cookie (`SameSite=Lax; max-age=31536000`) enabling real-time presentation switching without page reload.
- Extended `src/public/assets/css/base.css` and `src/public/assets/css/app.css` component primitives (buttons, badges, cards, tables, forms, pagination, floor plans) to consume semantic CSS custom properties while maintaining the zero inline `style=""` invariant and WCAG AAA/AA compliance (up to 18.2:1 contrast).
- Authored comprehensive theming manual in `docs/dev/theming-guide.md` and empirical audit report in `docs/dev/ai/audit/branding-theming-report.md`.
- Recorded ADR-012 (Multi-Tenant Visual Identity, Dynamic Theming Engine, and Heritage Contrast Compliance) in `docs/dev/specifications/architecture.md` and registered theme metadata in `dev/values/constants/main.yaml`.
- Added common diagnostics and auto-escalation engine across all Justfile recipes (`dev/scripts/sh/ensure-docker.sh`) providing cross-platform Docker daemon auto-escalation, systemd socket recovery, macOS Colima/OrbStack start, Windows Docker Desktop detection, and high-contrast actionable recovery banners.
- Added `dev/scripts/sh/doctor.sh` and `just doctor` recipe providing a comprehensive 18-point environmental health audit across Docker Daemon, Docker Compose, network ports (80, 8080, 3306), host PHP runtime & PDO drivers, Python 3 / uv, Just, XeLaTeX, latexmk, biber, Zip / Unzip, and SQLite database (`src/database/eims.db`).
- Implemented `just fix-docker` and `just fix-perms` recipes for automated Docker daemon start and socket/storage permission remediation.
- Upgraded `just test` to an adaptive dual-mode runner executing `php tests/runner.php` and `php dev/scripts/php/test-hardening.php` via host PHP directly when Docker is inactive, preventing hard-fail interruptions.
- Enhanced `dev/scripts/py/migrate.py` (`just migrate` and `just seed`) with empirical MySQL availability probes and automatic SQLite fallback readiness checks (`src/database/eims.db` and `storage/fallback.sqlite`).
- Added `dev/scripts/sh/check-latex.sh` pre-flight guard in `just paper` emitting platform-specific package installation commands across apt, dnf, pacman, brew, and nix on missing XeLaTeX/latexmk binaries.
- Retrofitted all `justfile` recipes (`up`, `down`, `restart`, `logs`, `ps`, `build`, `lint`, `test-sabotage`, `test-hardening`, `test-integration`, `package`) with pre-flight diagnostics and graceful offline handling.
- Resolved standalone XAMPP / Apache alias rewrite compatibility by adding `src/public/.htaccess` and repository root `.htaccess`, and introducing dynamic base path detection (`Request::getBasePath()`, `Request::url()`), URI prefix stripping in `Request::getPath()`, and auto-prepending base paths on root-relative redirects in `Response::redirect()`.
- Implemented accessible, semantic role-aware navigation bar in `src/app/Views/layouts/header.php` rendering dedicated navigation links and direct logout actions per role (SuperAdmin, Restaurant Admin, FrontOfHouse, Kitchen, Customer, Staff).
- Enriched `src/app/Views/dashboards/admin.php` with direct navigation cards and action links to all 8 core ERP modules (Tables, Zones, Reservations, Waitlist, Menu 86-List, Staff RBAC, Analytics, Reviews) and Public Marketplace.
- Added missing reservation lifecycle action `noShow` in `src/app/Controllers/ReservationController.php` releasing occupied slot buckets and transitioning status to `no_show`.
- Added "Add New Menu Item" form, allowlist search/sort toolbar, and soft-delete archive action in `src/app/Views/admin/menu_86.php` and `src/app/Controllers/MenuItemController.php`.
- Added allowlist search, filter, and sort controls across all domain resource roster views (Reservations, Tables, Menu Items, Waitlist).
- Added comprehensive step-by-step XAMPP / WAMP installation instructions and prominent role credentials table to root `README.md`.
- Updated `dev/scripts/sh/package-xampp.sh` to explicitly bundle `.htaccess` dotfiles into `dist/dcit24-resto-erp-xampp.zip` with verified archive integrity.
- Sanitized residual inline styles across all specimen files in `docs/specimens/screenshots/`, achieving 100% zero inline styles across the entire repository.
- Added append-only `LoyaltyLedgerService` (`src/app/Services/LoyaltyLedgerService.php`) providing atomic, immutable loyalty point accounting (`earnPoints`, `redeemPoints`, `getBalance`, `getLedger`) with dynamic `SUM(points_delta)` queries preventing balance-drift race conditions.
- Added `applyDeposit` to `DepositLedgerService` allowing held diner reservation deposits to be atomically applied toward bill settlements upon completion.
- Implemented `TableAllocator::completeReservation` for atomic reservation status transition to `completed` and immediate release of occupied 15-minute slot buckets from `reservation_slots`.
- Integrated complete end-to-end reservation checkout pipeline into `ReservationController::checkout` (ERP staff management) and `BookingFlowController::checkout` (Customer self-checkout), enforcing role authorization, deposit settlement deduction, slot bucket release, and automatic loyalty point accrual.
- Added Test 41 (`reservation_checkout_flow_deposit_and_loyalty_accrual`) in integration test runners (`tests/runner.php` and `dev/tests/runner.php`) covering full checkout lifecycles, duplicate checkout rejections, and dual-driver state verification across 41 total integration tests.
- Added `App\Core\ListQuery`, `App\Core\Validator`, and `App\Core\Audit` helpers powering searchable/sortable rosters, field-level form validation, and append-only audit rows.
- Added `docs/getting-started/` handbook index with foundational computing definitions (`terminal`, `container`, `environment variable`).
- Wired `test-hardening` and `check-links` into the `just test` runner.

### Changed

- Normalized `Paper/` directory structure to lowercase `paper/`, updating `justfile` recipes (`just paper`, `just paper-clean`) and Git tracking.
- Engineered comprehensive XeLaTeX academic defense monograph (`paper/main.pdf`) matching CvSU DCIT24 capstone standards, with modular sections, peer-reviewed and primary source citations in biblatex/biber APA style, formalized 18-table relational schema across 5 operational domains, `TableAllocator` 15-minute slot discretization, row-level pessimistic locking, formal mathematical proof by contradiction of double-booking prevention (Theorem 4.1), atomic multi-table combinability, active-state mutation guards (Invariants 5.1 & 5.2) yielding HTTP 422, signed centavo financial ledgers, and Cartesian Zero-Trust empirical evaluation across integration, hardening, and adversarial Red Team probes.
- Repaired conflicted dashboard views while preserving strict typing, CSRF fields, and semantic CSS classes.
- Updated canonical [`.gitignore`](../.gitignore) to enforce user-defined and template-level path exclusions.
- Integrated automated panel sabotage verification into [`justfile`](../justfile) `test` target.
- Purged legacy `.agents/` rules in favor of sanitized root [`AGENTS.md`](../AGENTS.md) and [`CLAUDE.md`](../CLAUDE.md).

### Fixed

- Remediated all 9 broken findings from Red Team Adversarial Audit Round 1 (`docs/dev/ai/audit/iterative-green-r1.md`):
  - Fixed relational schema parity between `database/dcit24_resto_erp.sql` and the paper's database-design section across all 22 tables with zero AST discrepancies.
  - Enforced strict topological table creation order in `dcit24_resto_erp.sql` with cross-driver comment guards (`/*!40014 SET FOREIGN_KEY_CHECKS=0 */`).
  - Replaced MySQL-specific `ON DUPLICATE KEY UPDATE` syntax in `database/seeds/init_seed.sql` with cross-driver standard `REPLACE INTO`.
  - Updated `Database::bootstrapSqliteSchema()` to provision all 22 operational tables on fallback with translation of `AUTO_INCREMENT` to SQLite `AUTOINCREMENT`.
  - Synchronized temporal reservation evaluations to UTC using explicit bound parameters (`gmdate('Y-m-d H:i:s')`) in `DiningTablesController` and `TableAllocator`, eliminating the 8-hour timezone offset.
  - Fully qualified sort allowlists with explicit table aliases (`r.created_at`, `t.code`, `t.capacity`, `m.name`) across all controllers with JOIN queries.
  - Verified LaTeX bibliography citations in `paper/references.bib`, producing a clean monograph with zero undefined warnings.
  - Updated `dev/scripts/sh/package-xampp.sh` to bundle `README.md` alongside `README-XAMPP.txt` and verified `.htaccess` rewrite rules for subfolder deployments.
  - Populated comprehensive, parent-before-child seed records across all 22 operational tables in `database/dcit24_resto_erp.sql`.
- Added dining table mutation guard in `DiningTablesController`: table deletion, archiving, and capacity reductions are strictly blocked with HTTP 422 (`Cannot archive table: active future reservations exist.`) if active future reservations (`status IN ('pending', 'confirmed', 'seated')` with `end_at > NOW()`) reference the table.
- Implemented strict `SORT_ALLOWLIST` mapping constants and direction sanitization (`ASC`/`DESC`) across primary list controllers (`ReservationController`, `DiningTablesController`, `WaitlistController`, `MenuItemController`, `ReviewModerationController`, and `RestaurantDiscoveryController`), preventing unvalidated user input from reaching `ORDER BY` clauses while maintaining safe fallbacks.
- Added `RestaurantDiscoveryController` subclass extending `DiscoveryController` to satisfy exact discovery class name contracts.
- Added `Response::getStatusCode()` and test mode state tracking in `Response.php`.
- Added `require_once __DIR__ . '/AuthMiddleware.php';` in `RoleMiddleware.php` for isolated execution resilience.
- Replaced MySQL-only feature-flag upserts and timestamp expressions in reservation, audit, stock, and deposit services with SQLite-compatible statements.
- Fixed reservation overlap detection to fetch from the prepared statement after executing it.

### Security

- Hardened `DepositLedgerService` with strict positive integer validation across all mutation methods and driver-aware atomic overdraft protection (`executeAtomicDeduction` using `BEGIN IMMEDIATE` on SQLite and `SELECT ... FOR UPDATE` on MySQL), eliminating balance inflation and unauthorized overdraft vulnerabilities.
- Hardened `LoyaltyLedgerService` with positive points validation and driver-aware atomic transaction locking in `redeemPoints()`, eliminating race conditions and double-spending vulnerabilities.
- Aligned `login_attempts` schema between SQL DDL, `LoginThrottle.php`, and LaTeX Data Dictionary (`scope`, `subject`, `attempted_at`).
- Expanded `dev/scripts/sh/test-panel-sabotage.sh` with test 5/5 to verify `APP_DEBUG=false` suppresses stack traces and exception details in HTTP 500 responses, enabling production hardening validation.
- Documented targeted account lockout (3-day hold) as a known design trade-off in `docs/GETTING-STARTED.md`, explaining the restaurant ERP security-availability balance: per-email rate limit (5 failures/15min) blocks brute force without emergency database intervention, per-IP limit (10 failures/15min) prevents collateral lockout on shared IPs.
- Verified `App\Core\LoginThrottle` dual-scope rate limiting: per-IP (10 failures/15min) and per-email (5 failures/15min) tracked separately, with only per-email counter cleared on successful login to deter distributed attacks.

> **Note on version history**: `1.0.0` (2026-11-22) marks the first feature-complete, defense-ready baseline — scaffold, dual-driver persistence, canonical routing, Userspace 2 ERP, Userspace 3 customer portal, security kernel, theming engine, packaging, and the academic monograph. `1.1.0` (2026-12-06) is the L3 hardening wave: universal CSRF, auth/session hardening, ledger atomicity, admin CRUD governance, inventory/PO ERP, analytics, feature-flag gating, notifications ledger, hygiene gates, and the monograph rebuild. `1.2.0` (2026-12-09) delivers the Phasmotaxis design-system storefront/ERP reskin, featured-partner seeds, onboarding documentation, and the wave-2 adversarial E2E campaign with its remediation fixes. `1.3.0` (2026-12-11) rebrands the product to Panlasang Pinoy, remediates WCAG AA contrast, lands wave-3 QA/security fixes, retires team-delivery docs for solo authorship, and adds mass-user stress seeding.
