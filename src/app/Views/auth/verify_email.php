<?php
declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$verified = (bool) ($verified ?? false);
$message = (string) ($message ?? '');
$flash = Session::get('verify_flash');
if (is_array($flash)) {
    Session::remove('verify_flash');
    if ($message === '') {
        $verified = (bool) ($flash['ok'] ?? false);
        $message = (string) ($flash['message'] ?? '');
    }
}

$title = $title ?? 'Email Verification - Panlasang Pinoy';

require_once __DIR__ . '/../layouts/header.php';
?>
<div class="reference-page">
<section class="ref-discover">
    <div class="card">
        <div class="card-header">
            <h1><?= $verified ? 'Email Verified' : 'Verification Notice' ?></h1>
        </div>
        <p class="subtitle"><?= htmlspecialchars($message, ENT_QUOTES, 'UTF-8') ?></p>
        <div class="action-group">
            <?php if (!$verified && Session::get('user_id') !== null): ?>
                <form method="POST" action="<?= htmlspecialchars(Request::url('/verify-email/resend'), ENT_QUOTES, 'UTF-8') ?>">
                    <?= Session::csrfField() ?>
                    <button type="submit" class="btn-primary">Resend verification email</button>
                </form>
            <?php endif; ?>
            <?php if ($verified): ?>
                <a class="btn-primary" href="<?= htmlspecialchars(Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">Back to Panlasang Pinoy</a>
                <a class="btn-secondary" href="<?= htmlspecialchars(Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>">Sign in</a>
            <?php else: ?>
                <a class="btn-secondary" href="<?= htmlspecialchars(Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>">Go to sign in</a>
                <a class="btn-secondary" href="<?= htmlspecialchars(Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">Home</a>
            <?php endif; ?>
        </div>
    </div>
</section>
</div>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
