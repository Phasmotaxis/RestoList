<?php
declare(strict_types=1);

require_once __DIR__ . '/../../Core/Session.php';
require_once __DIR__ . '/../../Core/Request.php';
require_once __DIR__ . '/../../Middleware/RoleMiddleware.php';
require_once __DIR__ . '/../../Services/FeatureFlagService.php';

use App\Core\Session;
use App\Core\Request;
use App\Middleware\RoleMiddleware;
use App\Services\FeatureFlagService;

Session::start();
$userMask = (int) (Session::get('role_mask') ?? 0);
$isLoggedIn = Session::get('user_id') !== null;

// Feature-flag gating for nav links (mirrors layouts/erp-header.php)
$navTenantId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
$navModuleFlag = static function (string $flag) use ($navTenantId): bool {
    if ($navTenantId === '') {
        return true;
    }
    try {
        return FeatureFlagService::isEnabled($navTenantId, $flag);
    } catch (\Throwable $e) {
        return true;
    }
};
$navFloorPlanEnabled = $navModuleFlag('enable_floor_plan');
$navInventoryEnabled = $navModuleFlag('enable_inventory_erp');

$isSuperAdmin = ($userMask & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN;
$isAdmin = ($userMask & RoleMiddleware::ROLE_ADMIN) === RoleMiddleware::ROLE_ADMIN;
$isFoh = ($userMask & RoleMiddleware::ROLE_FRONTOFHOUSE) === RoleMiddleware::ROLE_FRONTOFHOUSE;
$isKitchen = ($userMask & RoleMiddleware::ROLE_KITCHEN) === RoleMiddleware::ROLE_KITCHEN;
$isCustomer = ($userMask & RoleMiddleware::ROLE_CUSTOMER) === RoleMiddleware::ROLE_CUSTOMER;
$isStandardUser = ($userMask & RoleMiddleware::ROLE_USER) === RoleMiddleware::ROLE_USER;

// Dynamic Tenant Theme Resolution
$sessionTenantId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
$requestUri = $_SERVER['REQUEST_URI'] ?? '';

// Check cookie override first
$cookieTheme = $_COOKIE['theme'] ?? $_COOKIE['eims_theme'] ?? null;
if (in_array($cookieTheme, ['lyra', 'hiraya', 'katipunan', 'default'], true)) {
    $activeTheme = $cookieTheme;
} else {
    // Dynamic tenant resolution
    // Hiraya Bistro: tenant-hiraya-001 or URL contains 'hiraya'
    if (
        $sessionTenantId === 'tenant-hiraya-001' ||
        str_contains($requestUri, 'hiraya') ||
        (isset($restaurantData) && (($restaurantData['id'] ?? '') === 'tenant-hiraya-001' || ($restaurantData['subdomain'] ?? '') === 'hiraya-bistro'))
    ) {
        $activeTheme = 'hiraya';
    } elseif (
        $sessionTenantId === 'tenant-katipunan-002' ||
        str_contains($requestUri, 'katipunan') ||
        (isset($restaurantData) && (($restaurantData['id'] ?? '') === 'tenant-katipunan-002' || ($restaurantData['subdomain'] ?? '') === 'katipunan-grill'))
    ) {
        $activeTheme = 'katipunan';
    } else {
        // Platform default: warm "Tablely" neutral theme. Tenant themes still
        // resolve above by session tenant / request URI; lyra remains available
        // via the theme switcher for users who prefer the neon platform skin.
        $activeTheme = 'default';
    }
}

$pageTitle = $title ?? null;
?>
<!DOCTYPE html>
<html lang="en" data-theme="<?= htmlspecialchars($activeTheme, ENT_QUOTES, 'UTF-8') ?>">
<?php
require __DIR__ . '/../partials/header.php';
?>
<body>
    <a class="skip-link" href="#main-content">Skip to content</a>
    <header class="site-header">
        <div class="container site-header-top">
            <a class="brand" href="<?= htmlspecialchars(Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">
                <span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor"><path d="M12 1.5l2.7 7.8 7.8 2.7-7.8 2.7L12 22.5l-2.7-7.8-7.8-2.7 7.8-2.7z"/></svg></span>
                <span>PANLASANG PINOY
                    <span class="brand-tag"><?= htmlspecialchars($sys['tagline'] ?? 'The taste of Filipino hospitality.', ENT_QUOTES, 'UTF-8') ?></span>
                </span>
            </a>
            <div class="site-header-controls">
                <div class="theme-switcher-container">
                    <label for="theme-select" class="theme-switcher-label">Theme:</label>
                    <select id="theme-select" class="theme-select" aria-label="Select Color Theme">
                        <option value="default"<?= $activeTheme === 'default' ? ' selected' : '' ?>>Panlasang Pinoy (Warm Heritage)</option>
                        <option value="hiraya"<?= $activeTheme === 'hiraya' ? ' selected' : '' ?>>Manila Bistro (Light)</option>
                        <option value="katipunan"<?= $activeTheme === 'katipunan' ? ' selected' : '' ?>>Katipunan Grill (Rustic Smokehouse)</option>
                        <option value="lyra"<?= $activeTheme === 'lyra' ? ' selected' : '' ?>>Midnight Salo-Salo (Dark)</option>
                    </select>
                </div>
                <button type="button" class="nav-toggle" id="nav-toggle" aria-label="Toggle navigation menu" aria-expanded="false">&#9776;</button>
            </div>
        </div>
        <div class="container">
            <nav class="site-nav" id="site-nav" aria-label="Main Application Navigation">
                <?php if (!$isLoggedIn): ?>
                    <a href="<?= htmlspecialchars(Request::url('/'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Home</a>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Discover Restaurants</a>
                    <button type="button" class="nav-item" data-booking-lookup-open>Find My Booking</button>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item nav-item-primary">Book a table &#8599;</a>
                    <a href="<?= htmlspecialchars(Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Sign In &rarr;</a>
                <?php elseif ($isSuperAdmin): ?>
                    <a href="<?= htmlspecialchars(Request::url('/superadmin/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Control Plane</a>
                    <a href="<?= htmlspecialchars(Request::url('/superadmin/organizations'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Organizations</a>
                    <a href="<?= htmlspecialchars(Request::url('/superadmin/users'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">User Directory</a>
                    <a href="<?= htmlspecialchars(Request::url('/superadmin/audit-logs'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Audit Logs</a>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Discover Restaurants</a>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="nav-logout-form">
                        <?= Session::csrfField() ?>
                        <button type="submit" class="nav-logout-btn">Logout</button>
                    </form>
                <?php elseif ($isAdmin): ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Dashboard</a>
                    <?php if ($navFloorPlanEnabled): ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Tables & Floor</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/zones'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Zones</a>
                    <?php endif; ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Reservations</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/waitlist'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Waitlist</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Menu & Availability</a>
                    <?php if ($navFloorPlanEnabled): ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/staff'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Staff RBAC</a>
                    <?php endif; ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/analytics'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Analytics</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/reviews'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Reviews</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/users'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Users</a>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Discover Restaurants</a>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="nav-logout-form">
                        <?= Session::csrfField() ?>
                        <button type="submit" class="nav-logout-btn">Logout</button>
                    </form>
                <?php elseif ($isFoh): ?>
                    <?php if ($navFloorPlanEnabled): ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Floor Plan & Tables</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/zones'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Dining Zones</a>
                    <?php endif; ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Reservations</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/waitlist'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Waitlist Queue</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Menu Availability</a>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Discover Restaurants</a>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="nav-logout-form">
                        <?= Session::csrfField() ?>
                        <button type="submit" class="nav-logout-btn">Logout</button>
                    </form>
                <?php elseif ($isKitchen): ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/menu/86'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Sold-Out Items</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Menu Catalog</a>
                    <a href="<?= htmlspecialchars(Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Upcoming Reservations</a>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Discover Restaurants</a>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="nav-logout-form">
                        <?= Session::csrfField() ?>
                        <button type="submit" class="nav-logout-btn">Logout</button>
                    </form>
                <?php elseif ($isCustomer): ?>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Discover Restaurants</a>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item nav-item-primary">Book a table &#8599;</a>
                    <a href="<?= htmlspecialchars(Request::url('/user/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">My Account</a>
                    <a href="<?= htmlspecialchars(Request::url('/user/export'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Export Data</a>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="nav-logout-form">
                        <?= Session::csrfField() ?>
                        <button type="submit" class="nav-logout-btn">Logout</button>
                    </form>
                <?php else: ?>
                    <a href="<?= htmlspecialchars(Request::url('/user/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Workspace</a>
                    <a href="<?= htmlspecialchars(Request::url('/user/export'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Data Export</a>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="nav-item">Discover Restaurants</a>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="nav-logout-form">
                        <?= Session::csrfField() ?>
                        <button type="submit" class="nav-logout-btn">Logout</button>
                    </form>
                <?php endif; ?>
            </nav>
        </div>
    </header>
    <main class="container" id="main-content">
