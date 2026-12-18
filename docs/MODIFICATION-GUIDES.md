# EIMS Modification Guides — "I Want to Change X, So I Edit Y"


> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).
> **Purpose**: Task-based recipes for common modifications. Each entry lists the exact files to open, in order, plus the invariants that will break if you skip them. If your task isn't listed, find the nearest entry and read [CODE-MAP.md](CODE-MAP.md) §3–§5 for the file inventory.
>
> **Before ANY edit**: `git checkout main && git pull origin main && git checkout -b feat/your-change` (see [AGENTS.md](../AGENTS.md) and [CONTRIBUTING.md](../CONTRIBUTING.md)). Every PHP file must keep `declare(strict_types=1);`. Never `git add .`.

---

## A. Front of House (what visitors see)

### A1. Change the landing page (`/`)
1. `src/app/Views/home.php` — all content lives here.
2. Styling: `src/public/assets/css/app.css` (cards/grids) or `base.css` (primitives). **No inline `style=` — ever.**
3. To change the headline/site metadata instead: `dev/values/constants/main.yaml` → `system.*` (read by `Config.php`).

### A2. Change the login page
1. `src/app/Views/auth/login.php` — the form. Keep `<?= \App\Core\Session::csrfField() ?>` inside the `<form>` or login breaks (403).
2. Login *behavior* (redirects, throttling, errors): `src/app/Controllers/AuthController.php`.
3. Brute-force rules: `src/app/Core/LoginThrottle.php` (5/email, 10/IP per 15 min).

### A3. Change the public restaurant discovery page (`/discover`)
1. UI: `src/app/Views/customer/discover.php`.
2. Data/filters (search, cuisine, dietary tags, city): `src/app/Controllers/DiscoveryController.php` — note `SORT_ALLOWLIST`; **never interpolate a raw `?sort=` column into SQL**, add it to the allowlist instead.
3. Routes: `/discover`, `/discover/search`, `/discover/:id` are registered in `src/public/index.php` (~line 282).

### A4. Change the single-restaurant public page (`/discover/:id`)
1. UI: `src/app/Views/customer/restaurant.php`.
2. Controller: `DiscoveryController::show()`.

### A5. Change the booking form / confirmation
1. Form UI: `src/app/Views/customer/booking.php`; confirmation: `customer/booking_confirmation.php`.
2. Slot picker data: `GET /discover/:id/availability` → `SlotAvailabilityController::getSlots` → `TableAllocator::getAvailableSlots`.
3. Submit logic: `BookingFlowController::create` — validation rules (party size 1–20, no past dates) live here; allocation is `TableAllocator::allocateReservation`.
4. **Do not** bypass `TableAllocator` — it is the only path that prevents double-booking.
5. Lifecycle endpoints in `BookingFlowController`: `GET /bookings/:token/confirm` renders a confirm interstitial only — the state flip lives on `POST /bookings/:token/confirm` (GET must never mutate). `POST /bookings/:token/cancel` and `POST /bookings/:token/checkout` require guest-email re-verification; `POST /loyalty/earn` requires a verified completed booking, idempotent per reservation.

### A6. Change the customer waitlist portal
1. UI: `src/app/Views/customer/waitlist.php`.
2. Logic: `WaitlistPortalController.php` (join/track/cancel). Staff side is `WaitlistController.php` + `admin/waitlist.php`.

### A7. Change colors, fonts, or the overall theme
1. **Global tokens** (colors, spacing, fonts): `src/public/assets/css/base.css` — `:root` custom properties.
2. **Component styles**: `app.css`, `style.css`.
3. **Per-tenant themes**: `src/public/assets/css/themes/{lyra,hiraya,katipunan,default}.css` — these only override tokens; add new tokens in `base.css` first.
4. **Theme switching logic** (which theme shows when): `src/app/Views/layouts/header.php` (resolution cascade) + `src/public/assets/css/theme-engine.js` (client switcher; `VALID_THEMES` array must include any new slug).
5. Theme docs: `docs/dev/theming-guide.md`. Theme names/metadata: `dev/values/constants/main.yaml`.
6. Checklist for a NEW theme: create `themes/<slug>.css` → add slug to `VALID_THEMES` in `theme-engine.js` → add resolution branch in `layouts/header.php` → document in `theming-guide.md`.

### A8. Change the navigation bar / header on every page
1. `src/app/Views/layouts/header.php` — role-aware nav links live here (`$isSuperAdmin`, `$isAdmin`, `$isFoh`, `$isKitchen`, `$isCustomer`, `$isStandardUser` booleans drive which links render).
2. `<head>` meta/OG tags: `src/app/Views/partials/header.php` (fed by `Config`).
3. Footer: `src/app/Views/layouts/footer.php`.

### A9. Add client-side JavaScript behavior
1. `src/public/assets/js/app.js` — the ONLY JS file loaded (by `layouts/footer.php`). Vanilla JS only; no build step, no npm.
2. For AJAX: **always** use `window.eimsFetch(url, options)` — it injects the `X-CSRF-Token` header. Raw `fetch` on POST will 403.

### A10. Change an admin/staff page (any `/admin/*` screen)
1. UI file: `src/app/Views/admin/<module>.php` (see CODE-MAP §3.6 for which file maps to which module).
2. Controller feeding it: matching `src/app/Controllers/*Controller.php` — the `require_once .../Views/admin/X.php` line tells you exactly which view a controller renders.
3. Forms must include `Session::csrfField()`; URLs via `Request::url()`; dynamic output via `htmlspecialchars`.

### A11. Change error pages (403/404/500)
1. `src/app/Views/errors/{403,404,500}.php`.
2. 404 is rendered by `Router::resolve` on no match; 500 by `ErrorHandler` when `APP_DEBUG !== 'true'`; debug-mode diagnostics use `diagnostic.css` + inline HTML inside `ErrorHandler::renderDiagnosticScreen`.

---

## B. Backend Routing & Request Pipeline

### B1. Add a new URL/route (the most common backend change)
1. **`src/public/index.php`** — add one line in the right section:
   ```php
   $router->get('/admin/my-feature', [MyController::class, 'index']);
   $router->post('/admin/my-feature', [MyController::class, 'store']);
   ```
   Route patterns support `:param` segments (e.g. `/discover/:id`) — params arrive in `$params` / `Request::getParam()`.
2. If it's a new controller: create `src/app/Controllers/MyController.php` — the PSR-4-style `src/app/autoload.php` maps `App\<Subdir>\<Class>` → `app/<Subdir>/<Class>.php` automatically; you still need the `use App\Controllers\MyController;` import line in `index.php` for the route registration.
3. Method signature convention: `public function index(Request $request, Response $response, array $params = []): void`.
4. For JSON endpoints, copy the `isJsonRequest()` helper pattern used across portal controllers.

### B2. Protect a route (login required / role required)
- Inside the controller method, first lines:
  ```php
  AuthMiddleware::handle();                                  // redirect to /login if guest
  if (!RoleMiddleware::checkPermission((int)Session::get('role_mask', 0), RoleMiddleware::ROLE_ADMIN)) {
      $response->setStatusCode(403); require __DIR__.'/../Views/errors/403.php'; return;
  }
  ```
- Or `RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN)` / `hasAnyRole([...])` — see existing controllers for exact usage.
- Role masks: SUPERADMIN=1, ADMIN=2, USER=4, FRONTOFHOUSE=8, KITCHEN=16, CUSTOMER=32. **Never renumber — masks are stored in `users.role_mask`.**

### B3. Add a POST form endpoint safely (CSRF checklist)
1. Route: `$router->post(...)` in `index.php`.
2. Form in the view MUST contain `<?= \App\Core\Session::csrfField() ?>`.
3. For JS-driven POSTs: use `eimsFetch()` (auto-sends `X-CSRF-Token`).
4. `CsrfMiddleware::handle()` already runs globally before dispatch — you don't wire it per-route.

### B4. Add/change middleware behavior
- Global pre-dispatch: only `CsrfMiddleware` runs in `index.php`.
- Per-controller guards: call `AuthMiddleware::handle()` / `RoleMiddleware::*` at the top of each protected method. If you add a new middleware, create it in `src/app/Middleware/` (autoloaded automatically) and call it where needed.

### B5. Change request input handling or URL generation
- `src/app/Core/Request.php`: `getBody()` sanitization, `getPath()` base-dir stripping, `url()` helper.
- Never hardcode `href="/admin/..."` in views — use `\App\Core\Request::url('/admin/...')` so XAMPP subfolder deploys keep working.

### B6. Change HTTP response behavior
- `src/app/Core/Response.php`: `redirect()` (302 + exit), `json()`, `setStatusCode()`. `Response::setTestingMode(true)` exists for tests — don't call it in app code.

---

## C. Database & Persistence

### C1. Add a column or table (schema change)
1. **Prefer a new migration**: create `src/database/migrations/010_<name>.sql` with ANSI-SQL that runs on BOTH MySQL 8.0 and SQLite3 (no `ENUM`, no MySQL-only functions; `INTEGER PRIMARY KEY AUTOINCREMENT` style already normalized by `Database.php`).
2. Also update the master schema `src/database/dcit24_resto_erp.sql` so fresh installs and the SQLite fallback bootstrap get it (remember the `-- ==== REALISTIC SEED DATASET` marker — DDL goes above it).
3. Run `just migrate` (MySQL) — it auto-falls-back to SQLite if MySQL is down.
4. Multi-tenant rule: every tenant-scoped query MUST filter `org_id`/`tenant_id`. See `database.contract.md`.

### C2. Add seed/demo data
1. New file `src/database/seeds/00N_<name>.sql` (sorted order = apply order). `just seed` picks it up automatically.
2. For the 6 eval accounts pattern, copy `seeds/002_eval_users.sql`.

### C3. Write a query in a controller/service
1. ALWAYS: `Database::executeQuery('SELECT ... WHERE org_id = :org_id', ['org_id' => $orgId])` — named placeholders, never string-concatenated input.
2. For writes followed by reads in one logical operation, see how services wrap work in transactions (`Database::getConnection()->beginTransaction()` … `commit()`/`rollBack()`).
3. Driver differences: MySQL uses `SELECT ... FOR UPDATE`; SQLite uses `BEGIN IMMEDIATE` — `TableAllocator` shows the canonical pattern. Don't invent new locking.

### C4. Change DB connection/fallback behavior
- `src/app/Core/Database.php` only. Env vars: `DB_CONNECTION`, `DB_HOST/PORT/NAME/USER/PASS`, `DB_SQLITE_PATH`, `DB_FALLBACK_ACTIVE`. Health probe: `GET /health` returns driver + fallback status as JSON.

### C5. Change validation rules for a form
- `src/app/Core/Validator.php` (`email`, `name`, `password`, `subdomain`) or inline checks in the controller (see `BookingFlowController::create` for party-size/date rules).

---

## D. Business Logic / Services

| Want to change… | Open |
|---|---|
| How tables get reserved / double-booking prevention / slot math | `src/app/Services/TableAllocator.php` (+ ADR-010 in `docs/dev/specifications/architecture.md`) |
| Deposit holds/refunds/forfeits (money, centavos) | `src/app/Services/DepositLedgerService.php` |
| Loyalty earn/redeem/balance | `src/app/Services/LoyaltyLedgerService.php` |
| Stock movements, low-stock alerts, PO receiving | `src/app/Services/StockLedgerService.php` (+ `InventoryController`, `PurchaseOrderController`) |
| Feature flags / toggling modules per tenant | `src/app/Services/FeatureFlagService.php` (+ `org_feature_flags` table) |
| Notifications (booking-intent logging; SMTP delivery via `MailerService` landing — see CHANGELOG `[Unreleased]`) | `src/app/Services/NotificationService.php` |
| Concierge recommendations scoring | `src/app/Controllers/ConciergeController.php` |
| Review anti-spam heuristics | `src/app/Controllers/ReviewSubmissionController.php` |

Remember: services are **static-method, DB-direct** classes. Keep them driver-agnostic and transaction-safe.

---

## E. Testing & Verification

| Command | What it runs | When to run |
|---|---|---|
| `php -l <file>` | Syntax check one file | After EVERY PHP edit (invariant #10) |
| `just lint` | `php -l` across all of `src/` | Before committing |
| `just test-unit` | `dev/tests/unit/run_unit.php` (SQLite-backed) | Fast domain-logic check |
| `just test-integration` | `dev/tests/runner.php` (41 tests) | After controller/service changes |
| `just test-hardening` | Security suite | After auth/CSRF/SQL changes |
| `just test-static` | Hygiene gates (strict_types, inline styles, dangerous fns) | Before every PR |
| `just test-concurrency` | Parallel `TableAllocator` race | After touching reservation logic |
| `just test-smoke` / `just test-e2e` | HTTP smoke / full journey (needs running stack) | After route/view changes |
| `just test-human-ui` / `just test-anti-slop` | Playwright WCAG/geometry UI audit + anti-slop probe (`dev/e2e/pw/`) | After storefront/booking UI changes |
| `just test-chaos` | MySQL kill → SQLite failover | After `Database.php` changes |
| `just test-sabotage` | Error-kernel defense | After `ErrorHandler.php` changes |
| `just test` | Adaptive bundle (container or host fallback) | The default "did I break anything" gate |
| `just test-all` | Full 10-suite pyramid, fail-fast | Before merging |
| `just check-links` | Markdown link integrity | After editing docs |

**Rule**: pair every feature with a test; pair every positive test with an adversarial negative one (exact 403/404 assertions). See `tests/` + `dev/tests/` for patterns.

---

## F. Automation / justfile Recipes

- All dev workflows go through `just` — see `justfile` for the full list (`just --list`).
- New recipe pattern: add a target + comment at top; delegate real work to a script under `dev/scripts/{sh,py,php}/`; never inline complex logic in the justfile.
- Scratch/AI helper scripts go in `scripts/ai/` (gitignored tmp: `scripts/ai/tmp/`).

---

## G. Branding, Config & Academic Metadata

| Want to change… | Edit |
|---|---|
| Site name, domain, description, banner/logo paths, university/department strings | `dev/values/constants/main.yaml` (`system.*`) — consumed by `Config.php`; hardcoded fallback lives in `Config::load()` |
| Logo/banner image files | `src/public/assets/images/` (keep `.png`+`.svg`+`.webp` trio) |
| Theme display names/metadata | `dev/values/constants/main.yaml` theme section + `docs/dev/theming-guide.md` |
| LaTeX paper content | `paper/` — build `just paper` |
| Demo script for panel | `docs/DEMO-RUNBOOK.md` |

---

## H. Docs You MUST Update With Your Change (Documentation Triad)

| You changed… | Update… |
|---|---|
| Architecture/ADRs, major design trade-offs | `docs/dev/specifications/architecture.md` (WHY) |
| Schemas, routes, contracts | `docs/dev/specifications/contracts/` + `docs/dev/ai/tasks.md` (WHAT IS) |
| Anything shipped | `docs/CHANGELOG.md` under `[Unreleased]` (WHEN) — Keep-a-Changelog format |
| File added/removed/moved | `docs/CODE-MAP.md` (this map must stay true) |
| New modification pattern | `docs/MODIFICATION-GUIDES.md` |

---

## I. Common Mistakes Cheat-Sheet (things that WILL break)

1. **New controller class "not found"** → the autoloader (`src/app/autoload.php`) is required once per entry point — check your script/entry point actually `require`s it before assuming a class-path problem.
2. **POST returns 403** → missing `Session::csrfField()` in the form, or JS used raw `fetch` instead of `eimsFetch`.
3. **Page looks unstyled under XAMPP** → hardcoded `/assets/...` or `href="/..."`; use `Request::url()`.
4. **Data leaks across restaurants** → query missing `org_id`/`tenant_id` filter.
5. **MySQL-only SQL breaks SQLite fallback** → no `ENUM`, no backticks-only syntax, no `ON DUPLICATE KEY` without SQLite equivalent.
6. **Inline `style="..."`** → banned by `just test-static`; use CSS classes/custom properties.
7. **`git add .`** → banned; stage exact paths.
8. **Editing `tests/` but not `dev/tests/`** → check which runner the justfile recipe actually invokes; keep mirrors in sync.
9. **Optimistic UI** (hiding a card before server 2xx) → banned; wait for the redirect/response.
10. **Real names/legal emails anywhere** → DPA 2012 pseudonymity rule; attribution uses `Lyra Phasma` (@lyraphasma / whinee) only.
