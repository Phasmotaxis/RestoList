<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Operations dashboard';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';
$tenant = is_array($tenant ?? null) ? $tenant : [];
$recentLogs = is_array($recentLogs ?? null) ? $recentLogs : [];
$orgId = (string) (Session::get('tenant_id') ?? '');
$quickLinks = [
    ['/admin/tables', 'Floor board', 'Live table states and guest assignment'],
    ['/admin/reservations', 'Reservations', 'Queue, seat, complete, cancel, export'],
    ['/admin/waitlist', 'Waitlist', 'Queue positions and promotion'],
    ['/admin/menu', 'Menu', 'Items, categories, and 86 board'],
    ['/admin/reviews', 'Reviews', 'Moderation and management responses'],
    ['/admin/analytics', 'Analytics', 'Coverage, peak hours, and retention'],
    ['/admin/inventory', 'Inventory', 'Ingredients and stock movements'],
    ['/admin/settings', 'Settings', 'Booking policy and venue profile'],
];
?>
<div class="panel-head">
    <div>
        <h1><?= htmlspecialchars((string) ($tenant['name'] ?? 'Operations'), ENT_QUOTES, 'UTF-8') ?></h1>
        <p class="muted">Subdomain <span class="mono"><?= htmlspecialchars((string) ($tenant['subdomain'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span> · <?= !empty($tenant['is_active']) ? 'Active venue' : 'Suspended' ?></p>
    </div>
    <div class="topbar-actions">
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/restaurants/' . rawurlencode((string) ($tenant['subdomain'] ?? ''))), ENT_QUOTES, 'UTF-8') ?>">Open public venue page</a>
    </div>
</div>
<div class="stat-grid">
    <div class="stat-card"><span class="stat-label">Scoped users</span><span class="stat-value mono"><?= (int) ($userCount ?? 0) ?></span></div>
    <div class="stat-card"><span class="stat-label">Venue status</span><span class="stat-value"><?php if (!empty($tenant['is_active'])): ?><span class="pill pill-available">Active</span><?php else: ?><span class="pill pill-cancelled">Suspended</span><?php endif; ?></span></div>
</div>
<div class="card-grid">
    <?php foreach ($quickLinks as [$path, $label, $desc]): ?>
        <a class="panel card-link" href="<?= htmlspecialchars(Request::url($path), ENT_QUOTES, 'UTF-8') ?>">
            <h2><?= htmlspecialchars($label, ENT_QUOTES, 'UTF-8') ?></h2>
            <p class="muted"><?= htmlspecialchars($desc, ENT_QUOTES, 'UTF-8') ?></p>
        </a>
    <?php endforeach; ?>
</div>
<div class="panel">
    <h2>Recent audit activity</h2>
    <?php if ($recentLogs === []): ?>
        <div class="empty-state">No activity recorded for this venue yet.</div>
    <?php else: ?>
        <div class="table-wrap">
            <table class="data">
                <thead><tr><th>When (PHT)</th><th>Action</th><th>Entity</th><th>Details</th></tr></thead>
                <tbody>
                    <?php foreach ($recentLogs as $log): ?>
                        <tr>
                            <td class="mono"><?= htmlspecialchars(eims_format_pht_utc((string) ($log['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                            <td><span class="pill pill-neutral"><?= htmlspecialchars((string) ($log['action'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span></td>
                            <td><?= htmlspecialchars((string) ($log['entity'] ?? '') . ' ' . (string) ($log['entity_id'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars((string) ($log['details'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
