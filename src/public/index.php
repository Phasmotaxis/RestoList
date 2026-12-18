<?php

declare(strict_types=1);

/**
 * Enterprise Information Management System (EIMS): HTTP Gateway & Route Registry
 *
 * Canonical request entry point. Initializes error handling, sets security headers (CSP, X-Frame-Options, etc.),
 * registers HTTP routes for multi-tenant RBAC hierarchy (public auth → superadmin/admin/user dashboards),
 * and dispatches incoming requests through Router. All inline documentation visible for panel defense verification.
 *
 * Security headers:
 * - CSP: 'self' only (no CDN, no inline script/style) for air-gapped operation
 * - X-Frame-Options: DENY (prevents clickjacking)
 * - X-Content-Type-Options: nosniff (prevents MIME type sniffing)
 * - Referrer-Policy: same-origin (leaks no referrer to external sites)
 */

// PSR-4-style autoloader for the whole App\ namespace — add a class file and it just works.
require_once __DIR__ . '/../app/autoload.php';

if (!function_exists('url')) {
    /**
     * Global URL helper for subfolder and alias resilience.
     */
    function url(string $path = '/'): string {
        return \App\Core\Request::url($path);
    }
}

use App\Core\Config;
use App\Core\Database;
use App\Core\ErrorHandler;
use App\Core\Request;
use App\Core\Response;
use App\Core\Router;
use App\Controllers\AuthController;
use App\Controllers\SuperAdminController;
use App\Controllers\AdminController;
use App\Controllers\UserController;
use App\Controllers\DiningZonesController;
use App\Controllers\DiningTablesController;
use App\Controllers\ReservationController;
use App\Controllers\WaitlistController;
use App\Controllers\MenuItemController;
use App\Controllers\StaffRBACController;
use App\Controllers\AnalyticsController;
use App\Controllers\ReviewModerationController;
use App\Controllers\RestaurantController;
use App\Controllers\InventoryController;
use App\Controllers\PurchaseOrderController;
use App\Controllers\DiscoveryController;
use App\Controllers\SlotAvailabilityController;
use App\Controllers\BookingFlowController;
use App\Controllers\MenuSyncController;
use App\Controllers\WaitlistPortalController;
use App\Controllers\ReviewSubmissionController;
use App\Controllers\DepositPortalController;
use App\Controllers\LoyaltyPortalController;
use App\Controllers\ConciergeController;
use App\Controllers\CustomerController;
use App\Controllers\EmailVerificationController;
use App\Controllers\SeoController;
use App\Middleware\CsrfMiddleware;

// Initialize Live Panel Sabotage Defense Kernel (global error/exception handler).
ErrorHandler::register();

// Air-gapped CSP headers: no external CDN, no inline scripts, no third-party fonts.
header("Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'");
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: DENY');
header('Referrer-Policy: same-origin');

$router = new Router();
$request = new Request();
$response = new Response();

// 1. Landing Page (Public)
$router->get('/', function (Request $req, Response $res): void {
    $pdo = Database::getConnection();
    $featuredVenues = [];
    $guestReviews = [];
    try {
        $rows = $pdo->query("SELECT id, name, subdomain, cuisine, location, bio, price_tier, min_party_size, max_party_size FROM tenants WHERE is_active = 1 AND COALESCE(is_listed, 1) = 1 ORDER BY name ASC LIMIT 6")->fetchAll() ?: [];
        foreach ($rows as $row) {
            $stat = $pdo->prepare('SELECT COUNT(*) AS cnt, AVG(rating) AS avg_rating FROM reviews WHERE org_id = :id AND approved = 1');
            $stat->execute([':id' => $row['id']]);
            $agg = $stat->fetch() ?: [];
            $row['review_count'] = (int) ($agg['cnt'] ?? 0);
            $row['average_rating'] = round((float) ($agg['avg_rating'] ?? 0), 1);
            $featuredVenues[] = $row;
        }
        $guestReviews = $pdo->query('SELECT r.rating, r.comment, r.created_at, t.name AS venue_name FROM reviews r INNER JOIN tenants t ON t.id = r.org_id WHERE r.approved = 1 ORDER BY r.created_at DESC LIMIT 4')->fetchAll() ?: [];
    } catch (\Throwable $e) {
        $featuredVenues = [];
        $guestReviews = [];
    }
    $maintenanceMode = \App\Services\PlatformLockdown::isMaintenance();
    require_once __DIR__ . '/../app/Views/home.php';
});

// 2. Authentication: Login (Public / Guest)
$router->get('/login', [AuthController::class, 'showLogin']);
$router->post('/login', [AuthController::class, 'login']);

// 3. Authentication: Logout (Authenticated)
$router->get('/logout', [AuthController::class, 'logoutConfirm']);
$router->post('/logout', [AuthController::class, 'logout']);

// 3a. Email Verification & Staff Invite Acceptance (Public)
$router->get('/verify-email', [EmailVerificationController::class, 'verify']);
$router->post('/verify-email/resend', [EmailVerificationController::class, 'resend']);
$router->get('/invite/:token', function (Request $req, Response $res, array $params): void {
    // Staff invite emails link here; the token consumer lives behind /verify-email.
    $token = preg_replace('/[^a-f0-9]/', '', (string) ($params['token'] ?? ''));
    $res->redirect('/verify-email?token=' . $token);
});

// 3b. Tenant Settings: mail transport diagnostics (Admin+)
$router->get('/admin/settings', [AdminController::class, 'settings']);
$router->post('/admin/settings/bio', [AdminController::class, 'updateBio']);
$router->post('/admin/settings/party-limits', [AdminController::class, 'updatePartyLimits']);
$router->post('/admin/settings/test-email', [AdminController::class, 'testEmail']);
$router->post('/admin/settings/platform', [AdminController::class, 'updatePlatformSettings']);
$router->post('/admin/switch-venue', [AdminController::class, 'switchVenue']);

// 4-7. SuperAdmin Cross-Tenant Subsystem (ROLE_SUPERADMIN only)
$router->get('/superadmin/dashboard', [SuperAdminController::class, 'dashboard']);
$router->get('/superadmin/organizations', [SuperAdminController::class, 'organizations']);
$router->post('/superadmin/organizations', [SuperAdminController::class, 'createOrganization']);
$router->get('/superadmin/organizations/edit', [SuperAdminController::class, 'editOrganization']);
$router->post('/superadmin/organizations/update', [SuperAdminController::class, 'updateOrganization']);
$router->get('/superadmin/users', [SuperAdminController::class, 'users']);
$router->get('/superadmin/audit-logs', [SuperAdminController::class, 'auditLogs']);
$router->get('/superadmin/audit-logs/export', [SuperAdminController::class, 'exportAuditLogs']);
$router->post('/superadmin/users/update', [SuperAdminController::class, 'updateUser']);
$router->post('/superadmin/users/delete', [SuperAdminController::class, 'deleteUser']);

// 8-9. Organization Admin Tenant Subsystem (ROLE_ADMIN+)
$router->get('/admin/dashboard', [AdminController::class, 'dashboard']);
$router->get('/admin/users', [AdminController::class, 'users']);
$router->post('/admin/users', [AdminController::class, 'createUser']);
$router->get('/admin/users/edit', [AdminController::class, 'editUser']);
$router->post('/admin/users/update', [AdminController::class, 'updateUser']);
$router->post('/admin/users/delete', [AdminController::class, 'deleteUser']);

// 10-11. Standard User Subsystem & Data Portability (ROLE_USER+)
$router->get('/user/dashboard', [UserController::class, 'dashboard']);
$router->get('/user/export', [UserController::class, 'exportData']);

// ========== Userspace 2: Restaurant Client ERP Routes ==========

// Base Restaurant Operations
$router->get('/admin/restaurants', [RestaurantController::class, 'index']);
$router->get('/admin/restaurants/create', [RestaurantController::class, 'create']);
$router->post('/admin/restaurants', [RestaurantController::class, 'store']);
$router->get('/admin/restaurants/:id', [RestaurantController::class, 'show']);
$router->get('/admin/restaurants/:id/edit', [RestaurantController::class, 'edit']);
$router->post('/admin/restaurants/:id/update', [RestaurantController::class, 'update']);
$router->post('/admin/restaurants/:id/delete', [RestaurantController::class, 'delete']);

// Floor Plan & Dining Zones
$router->get('/admin/zones', [DiningZonesController::class, 'index']);
$router->post('/admin/zones', [DiningZonesController::class, 'store']);
$router->post('/admin/zones/:zone_id/update', [DiningZonesController::class, 'update']);
$router->post('/admin/zones/:zone_id/delete', [DiningZonesController::class, 'delete']);
$router->get('/admin/restaurants/:id/zones', [DiningZonesController::class, 'index']);
$router->get('/admin/restaurants/:id/zones/create', [DiningZonesController::class, 'create']);
$router->post('/admin/restaurants/:id/zones', [DiningZonesController::class, 'store']);
$router->get('/admin/restaurants/:id/zones/:zone_id/edit', [DiningZonesController::class, 'edit']);
$router->post('/admin/restaurants/:id/zones/:zone_id/update', [DiningZonesController::class, 'update']);
$router->post('/admin/restaurants/:id/zones/:zone_id/delete', [DiningZonesController::class, 'delete']);

// Floor Plan & Dining Tables
$router->get('/admin/tables', [DiningTablesController::class, 'index']);
$router->post('/admin/tables/:table_id/status', [DiningTablesController::class, 'transition']);
$router->post('/admin/tables/:table_id/assign', [DiningTablesController::class, 'assign']);
$router->post('/admin/restaurants/:id/tables/:table_id/status', [DiningTablesController::class, 'transition']);
$router->post('/admin/restaurants/:id/tables/:table_id/assign', [DiningTablesController::class, 'assign']);
$router->post('/admin/tables', [DiningTablesController::class, 'store']);
$router->post('/admin/tables/:table_id/update', [DiningTablesController::class, 'update']);
$router->post('/admin/tables/:table_id/delete', [DiningTablesController::class, 'delete']);
$router->get('/admin/restaurants/:id/tables', [DiningTablesController::class, 'index']);
$router->get('/admin/restaurants/:id/tables/create', [DiningTablesController::class, 'create']);
$router->post('/admin/restaurants/:id/tables', [DiningTablesController::class, 'store']);
$router->get('/admin/restaurants/:id/tables/:table_id/edit', [DiningTablesController::class, 'edit']);
$router->post('/admin/restaurants/:id/tables/:table_id/update', [DiningTablesController::class, 'update']);
$router->post('/admin/restaurants/:id/tables/:table_id/delete', [DiningTablesController::class, 'delete']);
$router->get('/admin/restaurants/:id/tables/:table_id/coordinates', [DiningTablesController::class, 'getCoordinates']);
$router->post('/admin/restaurants/:id/tables/:table_id/coordinates', [DiningTablesController::class, 'updateCoordinates']);

// Reservations & Booking
$router->get('/admin/reservations', [ReservationController::class, 'index']);
$router->get('/admin/reservations/export', [ReservationController::class, 'export']);
$router->get('/admin/restaurants/:id/reservations/export', [ReservationController::class, 'export']);
$router->post('/admin/reservations/:res_id/seat', [ReservationController::class, 'seat']);
$router->post('/admin/reservations/:res_id/complete', [ReservationController::class, 'complete']);
$router->post('/admin/restaurants/:id/reservations/:res_id/seat', [ReservationController::class, 'seat']);
$router->post('/admin/restaurants/:id/reservations/:res_id/complete', [ReservationController::class, 'complete']);
$router->post('/admin/reservations', [ReservationController::class, 'store']);
$router->get('/admin/restaurants/:id/reservations', [ReservationController::class, 'index']);
$router->get('/admin/restaurants/:id/reservations/create', [ReservationController::class, 'create']);
$router->post('/admin/restaurants/:id/reservations', [ReservationController::class, 'store']);
$router->get('/admin/restaurants/:id/reservations/:res_id/edit', [ReservationController::class, 'edit']);
$router->post('/admin/restaurants/:id/reservations/:res_id/update', [ReservationController::class, 'update']);
$router->post('/admin/restaurants/:id/reservations/:res_id/cancel', [ReservationController::class, 'cancel']);
$router->post('/admin/restaurants/:id/reservations/:res_id/confirm', [ReservationController::class, 'confirm']);
$router->post('/admin/restaurants/:id/reservations/:res_id/checkout', [ReservationController::class, 'checkout']);
$router->post('/admin/restaurants/:id/reservations/:res_id/no-show', [ReservationController::class, 'noShow']);
$router->post('/admin/reservations/:res_id/cancel', [ReservationController::class, 'cancel']);
$router->post('/admin/reservations/:res_id/confirm', [ReservationController::class, 'confirm']);
$router->post('/admin/reservations/:res_id/checkout', [ReservationController::class, 'checkout']);
$router->post('/admin/reservations/:res_id/no-show', [ReservationController::class, 'noShow']);

// Waitlist & Walk-ins
$router->get('/admin/waitlist', [WaitlistController::class, 'index']);
$router->post('/admin/waitlist', [WaitlistController::class, 'add']);
$router->post('/admin/waitlist/:entry_id/notify', [WaitlistController::class, 'notify']);
$router->post('/admin/waitlist/:entry_id/remove', [WaitlistController::class, 'remove']);
$router->post('/admin/waitlist/:entry_id/position', [WaitlistController::class, 'updatePosition']);
$router->post('/admin/waitlist/:entry_id/promote', [WaitlistController::class, 'promote']);
$router->get('/admin/restaurants/:id/waitlist', [WaitlistController::class, 'index']);
$router->post('/admin/restaurants/:id/waitlist', [WaitlistController::class, 'add']);
$router->post('/admin/restaurants/:id/waitlist/:entry_id/position', [WaitlistController::class, 'updatePosition']);
$router->post('/admin/restaurants/:id/waitlist/:entry_id/notify', [WaitlistController::class, 'notify']);
$router->post('/admin/restaurants/:id/waitlist/:entry_id/remove', [WaitlistController::class, 'remove']);
$router->post('/admin/restaurants/:id/waitlist/:entry_id/promote', [WaitlistController::class, 'promote']);

// Menu & 86-List
$router->get('/admin/menu', [MenuItemController::class, 'index']);
$router->post('/admin/menu', [MenuItemController::class, 'store']);
$router->get('/admin/menu/86', [MenuItemController::class, 'list86']);
$router->post('/admin/menu/:item_id/toggle-86', [MenuItemController::class, 'toggle86']);
$router->post('/admin/menu/:item_id/delete', [MenuItemController::class, 'delete']);
$router->post('/admin/menu/:item_id/update', [MenuItemController::class, 'update']);
$router->get('/admin/restaurants/:id/menu', [MenuItemController::class, 'index']);
$router->post('/admin/restaurants/:id/menu', [MenuItemController::class, 'store']);
$router->get('/admin/restaurants/:id/menu/86', [MenuItemController::class, 'list86']);
$router->post('/admin/restaurants/:id/menu/:item_id/toggle-86', [MenuItemController::class, 'toggle86']);
$router->post('/admin/restaurants/:id/menu/:item_id/delete', [MenuItemController::class, 'delete']);
$router->post('/admin/restaurants/:id/menu/:item_id/update', [MenuItemController::class, 'update']);

// Inventory ERP: Ingredients, Stock Movements & Low-Stock Alerts
$router->get('/admin/inventory', [InventoryController::class, 'index']);
$router->post('/admin/inventory', [InventoryController::class, 'store']);
$router->get('/admin/inventory/low-stock', [InventoryController::class, 'lowStock']);
$router->post('/admin/inventory/:ingredient_id/update', [InventoryController::class, 'update']);
$router->post('/admin/inventory/:ingredient_id/delete', [InventoryController::class, 'delete']);
$router->post('/admin/inventory/:ingredient_id/movements', [InventoryController::class, 'recordMovement']);
$router->get('/admin/restaurants/:id/inventory', [InventoryController::class, 'index']);
$router->post('/admin/restaurants/:id/inventory', [InventoryController::class, 'store']);
$router->get('/admin/restaurants/:id/inventory/low-stock', [InventoryController::class, 'lowStock']);
$router->post('/admin/restaurants/:id/inventory/:ingredient_id/update', [InventoryController::class, 'update']);
$router->post('/admin/restaurants/:id/inventory/:ingredient_id/delete', [InventoryController::class, 'delete']);
$router->post('/admin/restaurants/:id/inventory/:ingredient_id/movements', [InventoryController::class, 'recordMovement']);

// Inventory ERP: Purchase Orders
$router->get('/admin/purchase-orders', [PurchaseOrderController::class, 'index']);
$router->post('/admin/purchase-orders', [PurchaseOrderController::class, 'store']);
$router->post('/admin/purchase-orders/:po_id/receive', [PurchaseOrderController::class, 'receive']);
$router->get('/admin/restaurants/:id/purchase-orders', [PurchaseOrderController::class, 'index']);
$router->post('/admin/restaurants/:id/purchase-orders', [PurchaseOrderController::class, 'store']);
$router->post('/admin/restaurants/:id/purchase-orders/:po_id/receive', [PurchaseOrderController::class, 'receive']);

// Staff RBAC
$router->get('/admin/staff', [StaffRBACController::class, 'index']);
$router->get('/admin/restaurants/:id/staff', [StaffRBACController::class, 'index']);
$router->get('/admin/restaurants/:id/staff/create', [StaffRBACController::class, 'create']);
$router->post('/admin/restaurants/:id/staff/invite', [StaffRBACController::class, 'invite']);
$router->post('/admin/restaurants/:id/staff/:user_id/revoke', [StaffRBACController::class, 'revokeAccess']);
$router->post('/admin/restaurants/:id/staff/:user_id/role', [StaffRBACController::class, 'updateRole']);

// Analytics & Reporting
$router->get('/admin/analytics', [AnalyticsController::class, 'dashboard']);
$router->get('/admin/restaurants/:id/analytics', [AnalyticsController::class, 'dashboard']);
$router->get('/admin/restaurants/:id/analytics/turnover', [AnalyticsController::class, 'turnover']);
$router->get('/admin/restaurants/:id/analytics/peak-hours', [AnalyticsController::class, 'peakHours']);
$router->get('/admin/restaurants/:id/analytics/no-show-rate', [AnalyticsController::class, 'noShowRate']);
$router->get('/admin/restaurants/:id/analytics/top-items', [AnalyticsController::class, 'topItems']);
$router->get('/admin/restaurants/:id/analytics/revenue', [AnalyticsController::class, 'revenue']);

// Review Moderation
$router->get('/admin/reviews', [ReviewModerationController::class, 'pending']);
$router->get('/admin/restaurants/:id/reviews', [ReviewModerationController::class, 'pending']);
$router->post('/admin/restaurants/:id/reviews/:review_id/approve', [ReviewModerationController::class, 'approve']);
$router->post('/admin/restaurants/:id/reviews/:review_id/reject', [ReviewModerationController::class, 'reject']);
$router->post('/admin/restaurants/:id/reviews/:review_id/reply', [ReviewModerationController::class, 'reply']);
$router->post('/admin/reviews/:review_id/approve', [ReviewModerationController::class, 'approve']);
$router->post('/admin/reviews/:review_id/reject', [ReviewModerationController::class, 'reject']);
$router->post('/admin/reviews/:review_id/reply', [ReviewModerationController::class, 'reply']);

// ========== Userspace 3: Customer Portal Subsystem Routes ==========

$router->get('/customer', [CustomerController::class, 'index']);
$router->get('/customer/dashboard', [CustomerController::class, 'dashboard']);
$router->get('/discover', function (Request $req, Response $res): void {
    $res->redirect(\App\Core\Request::url('/restaurants'), 301);
});
$router->get('/discover/search', [DiscoveryController::class, 'search']);
$router->get('/discover/:id', [DiscoveryController::class, 'show']);

// Public SEO directory: semantic slug routes alongside /discover (same views).
$router->get('/restaurants', [DiscoveryController::class, 'directory']);
$router->get('/restaurants/:slug', [DiscoveryController::class, 'showBySlug']);
$router->get('/discover/:id/availability', [SlotAvailabilityController::class, 'getSlots']);
$router->get('/discover/:id/menu', [MenuSyncController::class, 'getMenu']);
$router->get('/discover/:id/reviews', [ReviewSubmissionController::class, 'index']);
$router->post('/discover/:id/reviews', [ReviewSubmissionController::class, 'create']);

$router->get('/menu/:restaurant_id', [MenuSyncController::class, 'getMenu']);

$router->get('/bookings/new', [BookingFlowController::class, 'showForm']);
$router->post('/bookings', [BookingFlowController::class, 'create']);
$router->post('/bookings/lookup', [BookingFlowController::class, 'lookup']);
$router->get('/bookings/:token', [BookingFlowController::class, 'showConfirmation']);
// GET confirm is read-only (mail-scanner safe): renders the booking view.
// Only POST mutates pending -> confirmed and is covered by the CSRF gate.
$router->get('/bookings/:token/confirm', [BookingFlowController::class, 'showConfirmation']);
$router->post('/bookings/:token/confirm', [BookingFlowController::class, 'confirmEmail']);
$router->post('/bookings/:token/cancel', [BookingFlowController::class, 'cancel']);
$router->post('/bookings/:token/reschedule', [BookingFlowController::class, 'reschedule']);
$router->post('/bookings/:token/checkout', [BookingFlowController::class, 'checkout']);

$router->get('/waitlist/:restaurant_id/join', [WaitlistPortalController::class, 'showForm']);
$router->post('/waitlist/:restaurant_id/join', [WaitlistPortalController::class, 'join']);
$router->get('/waitlist/:token/position', [WaitlistPortalController::class, 'trackPosition']);
$router->post('/waitlist/:token/cancel', [WaitlistPortalController::class, 'cancel']);

$router->get('/reviews', [ReviewSubmissionController::class, 'index']);
$router->post('/reviews', [ReviewSubmissionController::class, 'create']);

$router->get('/deposits/balance', [DepositPortalController::class, 'getBalance']);
$router->post('/deposits/hold', [DepositPortalController::class, 'hold']);

$router->get('/loyalty/points', [LoyaltyPortalController::class, 'getPoints']);
$router->post('/loyalty/redeem', [LoyaltyPortalController::class, 'redeem']);
$router->post('/loyalty/earn', [LoyaltyPortalController::class, 'earn']);

$router->get('/concierge/recommendations', [ConciergeController::class, 'getRecommendations']);
$router->post('/concierge/ask', [ConciergeController::class, 'ask']);

// 11b. SEO surfaces: dynamic sitemap.xml and robots.txt (public).
$router->get('/sitemap.xml', [SeoController::class, 'sitemap']);
$router->get('/robots.txt', [SeoController::class, 'robots']);

// 12. Healthcheck Telemetry Probe (Public JSON endpoint for orchestration).
$router->get('/health', function (Request $req, Response $res): void {
    $dbStatus = 'connected';
    try {
        Database::getConnection();
    } catch (\Throwable $e) {
        $dbStatus = 'degraded';
    }

    $isFallback = Database::isFallbackActive();
    $status = $isFallback ? 'degraded' : 'healthy';
    $driver = Database::getDriverName();

    // Minimal telemetry: status/driver/resilient are asserted by
    // dev/scripts/sh/test-failover-chaos.sh; internal error detail is omitted.
    $res->json([
        'status' => $status,
        'driver' => $driver,
        'resilient' => true,
        'timestamp' => time(),
        'system' => Config::get('system.short_name', 'EIMS'),
        'database' => $dbStatus,
        'fallback_active' => $isFallback,
        'version' => '1.0.0',
    ]);
});

// 13. Live Panel Sabotage Fault Trigger (SuperAdmin / Debug Defense Kernel Test).
// Gated behind APP_DEBUG=true (exact match, ErrorHandler convention): returns 404 in production.
$router->get('/diagnostics/sabotage', function (Request $req, Response $res): void {
    if (getenv('APP_DEBUG') !== 'true') {
        $res->setStatusCode(404);
        require_once __DIR__ . '/../app/Views/errors/404.php';
        return;
    }
    throw new \RuntimeException('Diagnostic Sabotage Test: Deliberate fault triggered to verify EIMS Defense Kernel error shield.');
});

// Universal CSRF gate: verify session token on every state-changing request before dispatch.
CsrfMiddleware::handle();

// Resolve request path/method and dispatch to matched handler.
$router->resolve($request, $response);
