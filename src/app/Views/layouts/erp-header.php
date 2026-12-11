<?php

declare(strict_types=1);

/**
 * ERP Shell Header (Panlasang Pinoy B2B console)
 * Renders the forest sidebar + sticky topbar chrome for staff/admin/superadmin views.
 * Mirrors the role resolution and tenant theme logic of layouts/header.php.
 */

require_once __DIR__ . '/../../Core/Session.php';
require_once __DIR__ . '/../../Core/Request.php';
require_once __DIR__ . '/../../Core/Config.php';
require_once __DIR__ . '/../../Middleware/RoleMiddleware.php';
require_once __DIR__ . '/../../Services/FeatureFlagService.php';

use App\Core\Config;
use App\Core\Request;
use App\Core\Session;
use App\Middleware\RoleMiddleware;
use App\Services\FeatureFlagService;

Session::start();
$userMask = (int) (Session::get('role_mask') ?? 0);

$isSuperAdmin = ($userMask & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN;
$isAdmin = ($userMask & RoleMiddleware::ROLE_ADMIN) === RoleMiddleware::ROLE_ADMIN;
$isFoh = ($userMask & RoleMiddleware::ROLE_FRONTOFHOUSE) === RoleMiddleware::ROLE_FRONTOFHOUSE;
$isKitchen = ($userMask & RoleMiddleware::ROLE_KITCHEN) === RoleMiddleware::ROLE_KITCHEN;
$isCustomer = ($userMask & RoleMiddleware::ROLE_CUSTOMER) === RoleMiddleware::ROLE_CUSTOMER;
$isStandardUser = ($userMask & RoleMiddleware::ROLE_USER) === RoleMiddleware::ROLE_USER;

// Dynamic Tenant Theme Resolution (mirrors layouts/header.php)
$sessionTenantId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
$erpModuleFlag = static function (string $flag) use ($sessionTenantId): bool {
    if ($sessionTenantId === '') {
        return true;
    }
    try {
        return FeatureFlagService::isEnabled($sessionTenantId, $flag);
    } catch (\Throwable $e) {
        return true;
    }
};
$erpFloorPlanEnabled = $erpModuleFlag('enable_floor_plan');
$erpInventoryEnabled = $erpModuleFlag('enable_inventory_erp');
$requestUri = $_SERVER['REQUEST_URI'] ?? '';

$cookieTheme = $_COOKIE['theme'] ?? $_COOKIE['eims_theme'] ?? null;
if (in_array($cookieTheme, ['lyra', 'hiraya', 'katipunan', 'default'], true)) {
    $activeTheme = $cookieTheme;
} else {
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
        $activeTheme = 'default';
    }
}

$pageTitle = $title ?? null;

// Sidebar identity + role label
$erpUserName = trim((string) (Session::get('first_name') ?? '') . ' ' . (string) (Session::get('last_name') ?? ''));
if ($erpUserName === '') {
    $erpUserName = (string) (Session::get('email') ?? 'Staff');
}
$erpUserInitial = mb_strtoupper(mb_substr($erpUserName, 0, 1));
$erpRoleLabel = $isSuperAdmin ? 'Super Admin' : ($isAdmin ? 'Admin' : ($isFoh ? 'Front of House' : ($isKitchen ? 'Kitchen' : ($isCustomer ? 'Customer' : 'User'))));

$currentPath = (string) (parse_url($requestUri, PHP_URL_PATH) ?: '/');
$erpIsActive = static function (string $path, array $also = [], string $except = '') use ($currentPath): bool {
    if ($except !== '' && str_starts_with($currentPath, $except)) {
        return false;
    }
    foreach (array_merge([$path], $also) as $candidate) {
        if ($currentPath === $candidate || str_starts_with($currentPath, $candidate . '/')) {
            return true;
        }
    }
    return false;
};
$erpNavLink = static function (string $href, string $label, string $icon, string $activeClass = '') use ($erpIsActive): string {
    $safeHref = htmlspecialchars(Request::url($href), ENT_QUOTES, 'UTF-8');
    $safeLabel = htmlspecialchars($label, ENT_QUOTES, 'UTF-8');
    $safeIcon = htmlspecialchars($icon, ENT_QUOTES, 'UTF-8');
    $cls = 'side-link' . ($activeClass !== '' ? ' ' . $activeClass : '');
    return '<li><a class="' . $cls . '" href="' . $safeHref . '"><span class="side-ico" aria-hidden="true">' . $safeIcon . '</span><span>' . $safeLabel . '</span></a></li>';
};
?>
<!DOCTYPE html>
<html lang="en" data-theme="<?= htmlspecialchars($activeTheme, ENT_QUOTES, 'UTF-8') ?>">
<?php
require __DIR__ . '/../partials/header.php';
?>
<body class="erp-body">
    <a class="skip-link" href="#main-content">Skip to content</a>
    <div class="app-shell">
        <aside class="sidebar erp-sidebar">
            <a class="erp-brand" href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">PanlasangPinoy<span class="erp-brand-dot">.</span></a>
            <nav aria-label="ERP Main Menu">
                <?php if ($isSuperAdmin): ?>
                    <div class="side-label">Main Menu</div>
                    <ul class="side-nav">
                        <?= $erpNavLink('/superadmin/dashboard', 'Control Plane', '◈', $erpIsActive('/superadmin/dashboard') ? 'active' : '') ?>
                        <?= $erpNavLink('/superadmin/organizations', 'Organizations', '▦', $erpIsActive('/superadmin/organizations') ? 'active' : '') ?>
                        <?= $erpNavLink('/superadmin/users', 'User Directory', '☰', $erpIsActive('/superadmin/users') ? 'active' : '') ?>
                        <?= $erpNavLink('/superadmin/audit-logs', 'Audit Logs', '≣', $erpIsActive('/superadmin/audit-logs') ? 'active' : '') ?>
                        <?= $erpNavLink('/restaurants', 'Marketplace', '⌂', $erpIsActive('/restaurants') ? 'active' : '') ?>
                    </ul>
                <?php elseif ($isAdmin): ?>
                    <div class="side-label">Main Menu</div>
                    <ul class="side-nav">
                        <?= $erpNavLink('/admin/dashboard', 'Dashboard', '⌂', $erpIsActive('/admin/dashboard') ? 'active' : '') ?>
                        <?php if ($erpFloorPlanEnabled): ?>
                        <?= $erpNavLink('/admin/tables', 'Tables & Floor', '◫', $erpIsActive('/admin/tables') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/zones', 'Zones', '▤', $erpIsActive('/admin/zones') ? 'active' : '') ?>
                        <?php endif; ?>
                        <?= $erpNavLink('/admin/reservations', 'Reservations', '◷', $erpIsActive('/admin/reservations') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/waitlist', 'Waitlist', '☷', $erpIsActive('/admin/waitlist') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/menu', 'Menu & 86', '♨', $erpIsActive('/admin/menu') ? 'active' : '') ?>
                    </ul>
                    <?php if ($erpInventoryEnabled): ?>
                    <div class="side-label">Stock</div>
                    <ul class="side-nav">
                        <?= $erpNavLink('/admin/inventory', 'Inventory', '⚖', $erpIsActive('/admin/inventory') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/purchase-orders', 'Purchase Orders', '⛟', $erpIsActive('/admin/purchase-orders') ? 'active' : '') ?>
                    </ul>
                    <?php endif; ?>
                    <div class="side-label">Manage</div>
                    <ul class="side-nav">
                        <?php if ($erpFloorPlanEnabled): ?>
                        <?= $erpNavLink('/admin/staff', 'Staff RBAC', '⚿', $erpIsActive('/admin/staff') ? 'active' : '') ?>
                        <?php endif; ?>
                        <?= $erpNavLink('/admin/analytics', 'Analytics', '↗', $erpIsActive('/admin/analytics') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/reviews', 'Reviews', '✎', $erpIsActive('/admin/reviews') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/users', 'Users', '☰', $erpIsActive('/admin/users') ? 'active' : '') ?>
                        <?= $erpNavLink('/restaurants', 'Marketplace', '⌂', $erpIsActive('/restaurants') ? 'active' : '') ?>
                    </ul>
                <?php elseif ($isFoh): ?>
                    <div class="side-label">Main Menu</div>
                    <ul class="side-nav">
                        <?php if ($erpFloorPlanEnabled): ?>
                        <?= $erpNavLink('/admin/tables', 'Floor Plan & Tables', '◫', $erpIsActive('/admin/tables') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/zones', 'Dining Zones', '▤', $erpIsActive('/admin/zones') ? 'active' : '') ?>
                        <?php endif; ?>
                        <?= $erpNavLink('/admin/reservations', 'Reservations', '◷', $erpIsActive('/admin/reservations') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/waitlist', 'Waitlist Queue', '☷', $erpIsActive('/admin/waitlist') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/menu', 'Menu Availability', '♨', $erpIsActive('/admin/menu', ['/admin/menu'], '/admin/menu/86') ? 'active' : '') ?>
                        <?= $erpNavLink('/restaurants', 'Marketplace', '⌂', $erpIsActive('/restaurants') ? 'active' : '') ?>
                    </ul>
                <?php elseif ($isKitchen): ?>
                    <div class="side-label">Main Menu</div>
                    <ul class="side-nav">
                        <?= $erpNavLink('/admin/menu/86', '86-List Toggle', '♨', $erpIsActive('/admin/menu/86') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/menu', 'Menu Catalog', '☰', $erpIsActive('/admin/menu', [], '/admin/menu/86') ? 'active' : '') ?>
                        <?= $erpNavLink('/admin/reservations', 'Upcoming Covers', '◷', $erpIsActive('/admin/reservations') ? 'active' : '') ?>
                        <?= $erpNavLink('/restaurants', 'Marketplace', '⌂', $erpIsActive('/restaurants') ? 'active' : '') ?>
                    </ul>
                <?php else: ?>
                    <div class="side-label">Main Menu</div>
                    <ul class="side-nav">
                        <?= $erpNavLink('/user/dashboard', 'Workspace', '⌂', $erpIsActive('/user/dashboard') ? 'active' : '') ?>
                        <?= $erpNavLink('/user/export', 'Data Export', '⇩', $erpIsActive('/user/export') ? 'active' : '') ?>
                        <?= $erpNavLink('/restaurants', 'Marketplace', '⌂', $erpIsActive('/restaurants') ? 'active' : '') ?>
                    </ul>
                <?php endif; ?>
            </ul>
            <div class="side-bottom">
                <div class="side-user">
                    <span class="side-user-name"><?= htmlspecialchars($erpUserName, ENT_QUOTES, 'UTF-8') ?></span>
                    <span class="side-user-role"><?= htmlspecialchars($erpRoleLabel, ENT_QUOTES, 'UTF-8') ?></span>
                </div>
                <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>">
                    <?= Session::csrfField() ?>
                    <button type="submit" class="side-link side-logout"><span class="side-ico" aria-hidden="true">↪</span><span>Logout</span></button>
                </form>
            </div>
        </aside>
        <div class="erp-main">
            <header class="topbar">
                <span class="topbar-brand">PanlasangPinoy<span class="erp-brand-dot">.</span> <span aria-hidden="true">·</span> Restaurant ERP</span>
                <div class="topbar-meta">
                    <span class="topbar-user"><span class="topbar-avatar" aria-hidden="true"><?= htmlspecialchars($erpUserInitial, ENT_QUOTES, 'UTF-8') ?></span><?= htmlspecialchars($erpUserName, ENT_QUOTES, 'UTF-8') ?></span>
                    <span class="topbar-role"><?= htmlspecialchars($erpRoleLabel, ENT_QUOTES, 'UTF-8') ?></span>
                </div>
            </header>
            <main class="erp-content" id="main-content">
