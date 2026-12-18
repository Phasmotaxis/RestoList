<?php

declare(strict_types=1);

require_once __DIR__ . '/../../Core/Session.php';
require_once __DIR__ . '/../../Core/Request.php';
require_once __DIR__ . '/../../Middleware/RoleMiddleware.php';
require_once __DIR__ . '/../../Services/VenueAccess.php';

use App\Core\Request;
use App\Core\Session;
use App\Middleware\RoleMiddleware;
use App\Services\VenueAccess;

Session::start();
$userMask = (int) (Session::get('role_mask') ?? 0);
$isSuperAdmin = ($userMask & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN;
$isAdmin = ($userMask & RoleMiddleware::ROLE_ADMIN) === RoleMiddleware::ROLE_ADMIN;
$isFoh = ($userMask & RoleMiddleware::ROLE_FRONTOFHOUSE) === RoleMiddleware::ROLE_FRONTOFHOUSE;
$isKitchen = ($userMask & RoleMiddleware::ROLE_KITCHEN) === RoleMiddleware::ROLE_KITCHEN;
$userId = (string) (Session::get('user_id') ?? '');
$sessionTenantId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
$currentPath = (string) (parse_url((string) ($_SERVER['REQUEST_URI'] ?? '/'), PHP_URL_PATH) ?: '/');
$venues = [];
try {
    $venues = VenueAccess::venuesForUser($userId, $userMask, $sessionTenantId);
} catch (\Throwable $e) {
    $venues = [];
}
$activeVenueName = (string) (Session::get('tenant_name') ?? '');
if ($activeVenueName === '') {
    foreach ($venues as $v) {
        if ((string) $v['id'] === $sessionTenantId) {
            $activeVenueName = (string) $v['name'];
            break;
        }
    }
}
$navLink = static function (string $path, string $label) use ($currentPath): string {
    $active = $currentPath === $path || str_starts_with($currentPath, rtrim($path, '/') . '/');
    $url = htmlspecialchars(Request::url($path), ENT_QUOTES, 'UTF-8');
    return '<a class="nav-link" href="' . $url . '"' . ($active ? ' aria-current="page"' : '') . '>' . htmlspecialchars($label, ENT_QUOTES, 'UTF-8') . '</a>';
};
require __DIR__ . '/../partials/header.php';
?>
<body>
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="console-bar">
    <div class="topbar-inner">
        <a class="brand" href="<?= htmlspecialchars(Request::url($isSuperAdmin ? '/superadmin/dashboard' : '/admin/dashboard'), ENT_QUOTES, 'UTF-8') ?>">
            <img src="<?= htmlspecialchars(Request::url('/assets/images/logo.svg'), ENT_QUOTES, 'UTF-8') ?>" alt="">
            <span>Panlasang Pinoy Console</span>
        </a>
        <nav class="topbar-nav" aria-label="Workspace">
            <?php if ($isSuperAdmin): ?>
                <?= $navLink('/superadmin/dashboard', 'Overview') ?>
                <?= $navLink('/superadmin/organizations', 'Venues') ?>
                <?= $navLink('/superadmin/users', 'Administrators') ?>
                <?= $navLink('/superadmin/audit-logs', 'Audit log') ?>
            <?php endif; ?>
            <?php if ($isAdmin || $isFoh || $isKitchen): ?>
                <?= $navLink('/admin/dashboard', 'Dashboard') ?>
            <?php endif; ?>
            <?php if ($isAdmin || $isFoh): ?>
                <?= $navLink('/admin/tables', 'Floor board') ?>
                <?= $navLink('/admin/reservations', 'Reservations') ?>
                <?= $navLink('/admin/waitlist', 'Waitlist') ?>
            <?php endif; ?>
            <?php if ($isAdmin || $isFoh || $isKitchen): ?>
                <?= $navLink('/admin/menu', 'Menu') ?>
            <?php endif; ?>
            <?php if ($isAdmin || $isKitchen): ?>
                <?= $navLink('/admin/inventory', 'Inventory') ?>
                <?= $navLink('/admin/purchase-orders', 'Purchase orders') ?>
            <?php endif; ?>
            <?php if ($isKitchen && !$isAdmin && !$isFoh): ?>
                <?= $navLink('/admin/menu/86', '86 list') ?>
            <?php endif; ?>
            <?php if ($isAdmin || $isSuperAdmin): ?>
                <?= $navLink('/admin/staff', 'Staff') ?>
                <?= $navLink('/admin/reviews', 'Reviews') ?>
                <?= $navLink('/admin/analytics', 'Analytics') ?>
                <?= $navLink('/admin/users', 'Users') ?>
                <?= $navLink('/admin/settings', 'Settings') ?>
            <?php endif; ?>
        </nav>
        <div class="topbar-spacer"></div>
        <div class="topbar-actions">
            <?php require __DIR__ . '/../partials/theme_switcher.php'; ?>
            <?php if (count($venues) > 1): ?>
                <form class="venue-switcher" method="POST" action="<?= htmlspecialchars(Request::url('/admin/switch-venue'), ENT_QUOTES, 'UTF-8') ?>">
                    <?= Session::csrfField() ?>
                    <label class="sr-only" for="venue-switcher-select">Active venue</label>
                    <select id="venue-switcher-select" name="org_id" data-auto-submit>
                        <?php foreach ($venues as $venue): ?>
                            <option value="<?= htmlspecialchars((string) $venue['id'], ENT_QUOTES, 'UTF-8') ?>"<?= (string) $venue['id'] === $sessionTenantId ? ' selected' : '' ?>>
                                <?= htmlspecialchars((string) $venue['name'], ENT_QUOTES, 'UTF-8') ?><?= empty($venue['is_active']) ? ' (paused)' : '' ?>
                            </option>
                        <?php endforeach; ?>
                    </select>
                    <button type="submit" class="btn btn-sm btn-secondary">Switch</button>
                </form>
            <?php elseif ($activeVenueName !== ''): ?>
                <span class="pill pill-neutral"><?= htmlspecialchars($activeVenueName, ENT_QUOTES, 'UTF-8') ?></span>
            <?php endif; ?>
            <a class="nav-link" href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Public site</a>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="inline-form">
                <?= Session::csrfField() ?>
                <button type="submit" class="nav-link btn-ghost">Sign out</button>
            </form>
        </div>
    </div>
</header>
<main class="page-shell" id="main-content">
