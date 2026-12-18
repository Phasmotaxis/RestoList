<?php

declare(strict_types=1);

require_once __DIR__ . '/../../Core/Session.php';
require_once __DIR__ . '/../../Core/Request.php';
require __DIR__ . '/../partials/header.php';
?>
<body>
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="topbar">
    <div class="topbar-inner">
        <a class="brand" href="<?= htmlspecialchars(\App\Core\Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">
            <img src="<?= htmlspecialchars(\App\Core\Request::url('/assets/images/logo.svg'), ENT_QUOTES, 'UTF-8') ?>" alt="">
            <span>Panlasang Pinoy</span>
        </a>
        <div class="topbar-spacer"></div>
        <div class="topbar-actions">
            <?php require __DIR__ . '/../partials/theme_switcher.php'; ?>
            <a class="nav-link" href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Browse venues</a>
        </div>
    </div>
</header>
<main class="auth-shell" id="main-content">
