<?php

declare(strict_types=1);
$title = 'Sign In - PanlasangPinoy';
require_once __DIR__ . '/../layouts/auth-header.php';
?>
<div class="login-screen">
    <div class="login-left">
        <div class="login-brand">PanlasangPinoy<span class="erp-brand-dot">.</span></div>
        <p class="login-brand-tag">The taste of Filipino hospitality.</p>
        <h1>Lasang Pinoy. Sarap Pinoy.<br>Sama-sama.</h1>
        <p class="login-tagline">One workspace for reservations, floor plans, menu control, inventory, and staff access — built for Filipino restaurants that run on heart and hustle.</p>
        <ul class="login-points">
            <li>Live floor plan &amp; reservation ledger</li>
            <li>86-list, waitlist &amp; walk-in queue</li>
            <li>Inventory, purchase orders &amp; analytics</li>
        </ul>
    </div>
    <div class="login-right">
        <div class="login-card">
            <nav class="portal-tabs" aria-label="Portal selection">
                <a class="portal-tab active" href="<?= htmlspecialchars(\App\Core\Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>" aria-current="page">Admin</a>
                <a class="portal-tab" href="<?= htmlspecialchars(\App\Core\Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>">Super Admin</a>
                <a class="portal-tab" href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Customer</a>
            </nav>
            <h2>Welcome back</h2>
            <p class="login-sub">Sign in to the staff and administration portal. Your workspace is detected automatically from your account role.</p>
            <?php if (!empty($_GET['logged_out'])): ?>
                <div class="alert-success" role="status">You have been securely signed out.</div>
            <?php endif; ?>
            <?php if (!empty($error)): ?>
                <div class="alert-error" role="alert">
                    <?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?>
                </div>
            <?php endif; ?>
            <form method="POST" action="/login">
                <?= \App\Core\Session::csrfField() ?>
                <div class="form-group">
                    <label for="email" class="form-label">Email Address</label>
                    <input type="email" id="email" name="email" class="form-input" required autocomplete="email">
                </div>
                <div class="form-group">
                    <label for="password" class="form-label">Password</label>
                    <input type="password" id="password" name="password" class="form-input" required autocomplete="current-password">
                </div>
                <button type="submit" class="btn-primary">Sign In</button>
            </form>
            <div class="demo-creds">
                <span class="demo-title">Demo accounts &middot; password <code>Password123!</code></span>
                Super Admin: <code>superadmin@cvsu.edu.ph</code><br>
                Admin: <code>admin@cvsu.edu.ph</code> &middot; FOH: <code>foh@cvsu.edu.ph</code> &middot; Kitchen: <code>kitchen@cvsu.edu.ph</code><br>
                Customer: <code>customer@cvsu.edu.ph</code>
            </div>
            <p class="login-foot">Customers can browse and reserve without an account via <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Restaurant Discovery</a>.</p>
        </div>
    </div>
</div>
<?php
require_once __DIR__ . '/../layouts/auth-footer.php';
?>
