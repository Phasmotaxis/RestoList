<?php
declare(strict_types=1);

use App\Core\Session;

$title = $title ?? 'Settings - Admin';
$mailResult = $mailResult ?? null;

require_once __DIR__ . '/../layouts/erp-header.php';
?>
<div class="erp-page-head">
    <div>
        <h1>Settings</h1>
        <p class="erp-page-sub">Tenant configuration and outbound mail diagnostics</p>
    </div>
    <div class="erp-page-actions"><a href="/admin/dashboard" class="btn-secondary">&larr; Back to Dashboard</a></div>
</div>

<section class="panel">
    <h3>Email Delivery</h3>
    <p class="subtitle">Outbound mail is sent via the configured SMTP transport (Gmail App Password). When SMTP credentials are not configured, messages are recorded to the notification log instead of being delivered.</p>

    <?php if (is_array($mailResult)): ?>
        <p class="<?= !empty($mailResult['ok']) ? 'text-success' : 'text-error' ?>">
            <?= htmlspecialchars((string) ($mailResult['message'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
        </p>
    <?php endif; ?>

    <form method="POST" action="/admin/settings/test-email">
        <?= Session::csrfField() ?>
        <p class="subtitle">A test message will be sent to your account email: <strong><?= htmlspecialchars((string) Session::get('email', ''), ENT_QUOTES, 'UTF-8') ?></strong></p>
        <button type="submit" class="btn-primary">Send test email</button>
    </form>
</section>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
