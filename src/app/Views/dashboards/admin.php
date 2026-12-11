<?php

declare(strict_types=1);

use App\Core\Session;

$title = 'Tenant Administration - EIMS';
require_once __DIR__ . '/../layouts/erp-header.php';
?>
<div class="erp-page-head">
    <div>
        <h1>Tenant Administration: <?= htmlspecialchars($tenant['name'] ?? 'Organization', ENT_QUOTES, 'UTF-8') ?></h1>
        <p class="erp-page-sub">Subdomain: <code><?= htmlspecialchars($tenant['subdomain'] ?? 'default', ENT_QUOTES, 'UTF-8') ?></code> &middot; Manage this organization's restaurant ERP modules, staff access, reservations, and audit activity from one workspace.</p>
    </div>
</div>

<div class="stats stats-compact">
    <div class="stat">
        <span class="stat-label">Scoped Users</span>
        <span class="stat-number"><?= (int) ($userCount ?? 0) ?></span>
        <span class="stat-desc">Users within this organization</span>
    </div>
    <div class="stat">
        <span class="stat-label">Organization Status</span>
        <span class="stat-number">
            <?php if (!empty($tenant['is_active'])): ?>
                <span class="pill-badge status-pill--success">Active</span>
            <?php else: ?>
                <span class="pill-badge status-pill--error">Suspended</span>
            <?php endif; ?>
        </span>
        <span class="stat-desc">Tenant operational status</span>
    </div>
</div>

<section class="panel">
    <div class="panel-head">
        <h3>Restaurant ERP Operations &amp; Modules</h3>
        <span class="pill-badge status-pill--info">Module Hub</span>
    </div>
    <ul class="specimen-action-list">
        <?php if ($erpFloorPlanEnabled ?? true): ?>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Dining Tables &amp; Floor Plan &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/zones'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Dining Zones Management &rarr;</a></li>
        <?php endif; ?>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Reservation Bookings &amp; Covers &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/waitlist'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Live Walk-in Waitlist Queue &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Menu Catalog &amp; 86-List Toggle &rarr;</a></li>
        <?php if ($erpInventoryEnabled ?? true): ?>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/inventory'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Inventory &amp; Stock Alerts &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/purchase-orders'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Purchase Orders &rarr;</a></li>
        <?php endif; ?>
        <?php if ($erpFloorPlanEnabled ?? true): ?>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/staff'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Staff Access &amp; RBAC Assignments &rarr;</a></li>
        <?php endif; ?>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/analytics'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Business Analytics &amp; Revenue Reports &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/reviews'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Customer Review Moderation &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/admin/users'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Manage Tenant Users &amp; Accounts &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Public Restaurant Marketplace &rarr;</a></li>
        <li><form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-inline-form"><?= Session::csrfField() ?><button type="submit" class="specimen-button-danger">Logout &rarr;</button></form></li>
    </ul>
</section>

<section class="panel">
    <div class="panel-head">
        <h3>Recent Tenant Audit Activity</h3>
        <span class="pill-badge status-pill--accent">Live Feed</span>
    </div>
    <?php if (empty($recentLogs)): ?>
        <p class="erp-page-sub">No recent audit logs for this organization.</p>
    <?php else: ?>
        <div class="tablewrap">
            <table class="erp-table">
                <thead>
                    <tr>
                        <th>Action</th>
                        <th>Entity</th>
                        <th>Details</th>
                        <th>Timestamp</th>
                    </tr>
                </thead>
                <tbody>
                    <?php foreach ($recentLogs as $log): ?>
                        <tr>
                            <td><code><?= htmlspecialchars($log['action'], ENT_QUOTES, 'UTF-8') ?></code></td>
                            <td><?= htmlspecialchars($log['entity'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars($log['details'] ?? '', ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars($log['created_at'], ENT_QUOTES, 'UTF-8') ?></td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>
</section>
<?php
require_once __DIR__ . '/../layouts/erp-footer.php';
?>
