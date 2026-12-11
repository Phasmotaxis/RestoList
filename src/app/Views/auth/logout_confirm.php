<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Sign Out - PanlasangPinoy';

require_once __DIR__ . '/../layouts/header.php';
?>
<div class="reference-page">
<section class="ref-discover">
    <div class="card">
        <div class="card-header">
            <h1>Sign out of PanlasangPinoy</h1>
        </div>
        <p class="subtitle">You will be returned to the sign-in page. Any unsaved changes on this device will be discarded.</p>
        <div class="action-group">
            <form method="POST" action="<?= htmlspecialchars(Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>">
                <?= Session::csrfField() ?>
                <button type="submit" class="btn-primary">Sign Out</button>
            </form>
            <a class="btn-secondary" href="<?= htmlspecialchars(Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">Back to home</a>
            <a class="btn-secondary" href="<?= htmlspecialchars(Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>">Back to sign in</a>
        </div>
    </div>
</section>
</div>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
