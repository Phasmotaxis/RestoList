<?php
declare(strict_types=1);

use App\Core\Session;

$title = $title ?? 'Settings - Admin';
$mailResult = $mailResult ?? null;
$bioResult = $bioResult ?? null;
$partyResult = $partyResult ?? null;
$tenant = $tenant ?? null;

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
    <h3>Public Bio</h3>
    <p class="subtitle">A short tagline (280 characters max) shown on your restaurant's booking page hero, like a Spotify artist bio. Leave empty to show the default description.</p>

    <?php if (is_array($bioResult)): ?>
        <p class="<?= !empty($bioResult['ok']) ? 'text-success' : 'text-error' ?>">
            <?= htmlspecialchars((string) ($bioResult['message'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
        </p>
    <?php endif; ?>

    <form method="POST" action="/admin/settings/bio">
        <?= Session::csrfField() ?>
        <div class="formgroup">
            <label for="tenant-bio">Bio for <?= htmlspecialchars((string) ($tenant['name'] ?? 'your restaurant'), ENT_QUOTES, 'UTF-8') ?></label>
            <textarea id="tenant-bio" name="bio" class="form-control" rows="3" maxlength="280" placeholder="e.g. Farm-to-table Filipino dining with seasonal ingredients from our own backyard garden."><?= htmlspecialchars((string) ($tenant['bio'] ?? ''), ENT_QUOTES, 'UTF-8') ?></textarea>
        </div>
        <button type="submit" class="btn-primary">Save bio</button>
    </form>
</section>

<section class="panel">
    <h3>Party Size Limits</h3>
    <p class="subtitle">The minimum and maximum number of guests diners can book online. The booking form picker, live availability check, and reservation validation all enforce these bounds.</p>

    <?php if (is_array($partyResult)): ?>
        <p class="<?= !empty($partyResult['ok']) ? 'text-success' : 'text-error' ?>">
            <?= htmlspecialchars((string) ($partyResult['message'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
        </p>
    <?php endif; ?>

    <form method="POST" action="/admin/settings/party-limits">
        <?= Session::csrfField() ?>
        <div class="formgroup">
            <label for="tenant-min-party">Minimum party size</label>
            <input type="number" id="tenant-min-party" name="min_party_size" class="form-control" min="1" max="50" required value="<?= htmlspecialchars((string) (int) ($tenant['min_party_size'] ?? 1), ENT_QUOTES, 'UTF-8') ?>">
        </div>
        <div class="formgroup">
            <label for="tenant-max-party">Maximum party size</label>
            <input type="number" id="tenant-max-party" name="max_party_size" class="form-control" min="1" max="50" required value="<?= htmlspecialchars((string) (int) ($tenant['max_party_size'] ?? 12), ENT_QUOTES, 'UTF-8') ?>">
        </div>
        <button type="submit" class="btn-primary">Save party limits</button>
    </form>
</section>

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
