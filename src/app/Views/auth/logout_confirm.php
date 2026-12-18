<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Sign out';
require_once __DIR__ . '/../layouts/header.php';
?>
<div class="page-shell narrow">
    <div class="panel">
        <h1>Sign out</h1>
        <p class="muted">End your current staff or guest session on this browser.</p>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="topbar-actions">
                <button type="submit" class="btn btn-danger">Sign out</button>
                <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">Stay signed in</a>
            </div>
        </form>
    </div>
</div>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
