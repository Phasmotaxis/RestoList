<?php

declare(strict_types=1);
$title = $title ?? 'Staff sign in';
$seo = ['title' => 'Staff sign in | Panlasang Pinoy'];
require_once __DIR__ . '/../layouts/auth-header.php';
?>
<div class="auth-card">
    <p class="small muted mono">STAFF &amp; CONSOLE ACCESS</p>
    <h1>Sign in to your workspace</h1>
    <p class="muted">Operations administrators, floor teams, and platform super admins use this entry point.</p>
    <?php if (!empty($_GET['logged_out'])): ?>
        <div class="alert alert-success" role="status">You have been signed out.</div>
    <?php endif; ?>
    <?php if (!empty($error)): ?>
        <div class="alert alert-error" role="alert"><?= htmlspecialchars((string) $error, ENT_QUOTES, 'UTF-8') ?></div>
    <?php endif; ?>
    <form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>">
        <?= \App\Core\Session::csrfField() ?>
        <div class="field">
            <label for="email">Email address</label>
            <input id="email" type="email" name="email" required autocomplete="email">
        </div>
        <div class="field">
            <label for="password">Password</label>
            <input id="password" type="password" name="password" required autocomplete="current-password">
        </div>
        <button type="submit" class="btn btn-block">Sign in</button>
    </form>
    <p class="auth-switch">Dining as a guest? No account is needed on the <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">venue directory</a>.</p>
</div>
<?php require_once __DIR__ . '/../layouts/auth-footer.php'; ?>
