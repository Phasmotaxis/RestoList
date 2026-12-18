<?php

declare(strict_types=1);

require_once __DIR__ . '/../../Core/Session.php';
require_once __DIR__ . '/../../Core/Request.php';
require_once __DIR__ . '/../../Middleware/RoleMiddleware.php';

use App\Core\Request;
use App\Core\Session;
use App\Middleware\RoleMiddleware;

Session::start();
$userMask = (int) (Session::get('role_mask') ?? 0);
$isLoggedIn = Session::get('user_id') !== null;
$isStaff = ($userMask & (RoleMiddleware::ROLE_SUPERADMIN | RoleMiddleware::ROLE_ADMIN | RoleMiddleware::ROLE_FRONTOFHOUSE | RoleMiddleware::ROLE_KITCHEN)) !== 0;
$consoleUrl = ($userMask & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN
    ? '/superadmin/dashboard'
    : (($userMask & RoleMiddleware::ROLE_ADMIN) === RoleMiddleware::ROLE_ADMIN
        ? '/admin/dashboard'
        : (($userMask & RoleMiddleware::ROLE_FRONTOFHOUSE) === RoleMiddleware::ROLE_FRONTOFHOUSE
            ? '/admin/tables'
            : (($userMask & RoleMiddleware::ROLE_KITCHEN) === RoleMiddleware::ROLE_KITCHEN ? '/admin/menu/86' : '/login')));
$currentPath = (string) (parse_url((string) ($_SERVER['REQUEST_URI'] ?? '/'), PHP_URL_PATH) ?: '/');
$qSearch = (string) ($_GET['q'] ?? '');
require __DIR__ . '/../partials/header.php';
?>
<body>
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="topbar">
    <div class="topbar-inner">
        <a class="brand" href="<?= htmlspecialchars(Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">
            <img src="<?= htmlspecialchars(Request::url('/assets/images/logo.svg'), ENT_QUOTES, 'UTF-8') ?>" alt="">
            <span>Panlasang Pinoy</span>
        </a>
        <nav class="topbar-nav" aria-label="Primary">
            <a class="nav-link" href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>"<?= str_starts_with($currentPath, '/restaurants') ? ' aria-current="page"' : '' ?>>Discover</a>
            <button type="button" class="nav-link btn-ghost" data-drawer-target="lookup-drawer">Lookup reservation</button>
        </nav>
        <form class="topbar-search" method="GET" action="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" role="search">
            <label class="sr-only" for="global-search">Search restaurants</label>
            <input id="global-search" type="search" name="q" value="<?= htmlspecialchars($qSearch, ENT_QUOTES, 'UTF-8') ?>" placeholder="Search cuisine, venue, or city">
            <button type="submit" class="btn btn-sm">Search</button>
        </form>
        <div class="topbar-spacer"></div>
        <div class="topbar-actions">
            <?php require __DIR__ . '/../partials/theme_switcher.php'; ?>
            <?php if ($isLoggedIn && $isStaff): ?>
                <a class="btn btn-secondary btn-sm" href="<?= htmlspecialchars(Request::url($consoleUrl), ENT_QUOTES, 'UTF-8') ?>">Staff console</a>
            <?php elseif ($isLoggedIn): ?>
                <a class="btn btn-secondary btn-sm" href="<?= htmlspecialchars(Request::url('/user/dashboard'), ENT_QUOTES, 'UTF-8') ?>">My account</a>
            <?php else: ?>
                <a class="btn btn-secondary btn-sm" href="<?= htmlspecialchars(Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>">Staff / Console</a>
            <?php endif; ?>
        </div>
    </div>
</header>
<main id="main-content">
