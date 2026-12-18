<?php

declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'Platform overview';
require_once __DIR__ . '/../layouts/erp-header.php';
$tenantsCount = (int) ($tenantsCount ?? 0);
$adminsCount = (int) ($adminsCount ?? 0);
$usersCount = (int) ($usersCount ?? 0);
$logsCount = (int) ($logsCount ?? 0);
?>
<div class="panel-head">
    <div>
        <h1>Platform overview</h1>
        <p class="muted">Cross-venue health, administrator accounts, and immutable audit activity.</p>
    </div>
    <div class="topbar-actions">
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/superadmin/organizations'), ENT_QUOTES, 'UTF-8') ?>">Manage venues</a>
        <a class="btn" href="<?= htmlspecialchars(Request::url('/superadmin/audit-logs'), ENT_QUOTES, 'UTF-8') ?>">Open audit log</a>
    </div>
</div>
<div class="stat-grid">
    <div class="stat-card"><span class="stat-label">Venues</span><span class="stat-value mono"><?= $tenantsCount ?></span></div>
    <div class="stat-card"><span class="stat-label">Admins</span><span class="stat-value mono"><?= $adminsCount ?></span></div>
    <div class="stat-card"><span class="stat-label">All accounts</span><span class="stat-value mono"><?= $usersCount ?></span></div>
    <div class="stat-card"><span class="stat-label">Audit entries</span><span class="stat-value mono"><?= $logsCount ?></span></div>
</div>
<div class="card-grid">
    <a class="panel card-link" href="<?= htmlspecialchars(Request::url('/superadmin/organizations'), ENT_QUOTES, 'UTF-8') ?>">
        <h2>Venue directory</h2>
        <p class="muted">Create venues, edit public profiles, pause listings, and set cuisine, location, and price tier.</p>
    </a>
    <a class="panel card-link" href="<?= htmlspecialchars(Request::url('/superadmin/users'), ENT_QUOTES, 'UTF-8') ?>">
        <h2>Administrators</h2>
        <p class="muted">Assign roles and venue membership for operations administrators and platform accounts.</p>
    </a>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
