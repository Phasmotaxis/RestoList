<?php

declare(strict_types=1);

use App\Core\Request;

$verified = (bool) ($view['verified'] ?? false);
$title = (string) ($view['title'] ?? 'Verify email');
require_once __DIR__ . '/../layouts/header.php';
?>
<div class="page-shell narrow">
    <div class="panel">
        <h1><?= $verified ? 'Email verified' : 'Verification link problem' ?></h1>
        <div class="alert <?= $verified ? 'alert-success' : 'alert-error' ?>" role="status"><?= htmlspecialchars((string) ($view['message'] ?? ''), ENT_QUOTES, 'UTF-8') ?></div>
        <a class="btn" href="<?= htmlspecialchars(Request::url($verified ? '/login' : '/'), ENT_QUOTES, 'UTF-8') ?>"><?= $verified ? 'Go to sign in' : 'Return home' ?></a>
    </div>
</div>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
