<?php

declare(strict_types=1);

use App\Core\Session;

$title = 'SuperAdmin Console - EIMS';
require_once __DIR__ . '/../layouts/erp-header.php';
?>
<div class="erp-page-head">
    <div>
        <h1>Global Deployment Control Plane</h1>
        <p class="erp-page-sub">Complete visibility across all tenant organizations, organization admins, and active users. Provision tenants, audit cross-organization activity, and manage the global user directory from this console.</p>
    </div>
</div>

<div class="stats">
    <div class="stat">
        <span class="stat-label">Tenant Organizations</span>
        <span class="stat-number"><?= (int) ($tenantsCount ?? 0) ?></span>
        <span class="stat-desc">Active enterprise tenants</span>
    </div>
    <div class="stat">
        <span class="stat-label">Organization Admins</span>
        <span class="stat-number stat-value-accent"><?= (int) ($adminsCount ?? 0) ?></span>
        <span class="stat-desc">Scoped tenant administrators</span>
    </div>
    <div class="stat">
        <span class="stat-label">Total Users</span>
        <span class="stat-number"><?= (int) ($usersCount ?? 0) ?></span>
        <span class="stat-desc">Global user accounts across tenants</span>
    </div>
    <div class="stat">
        <span class="stat-label">Audit Records</span>
        <span class="stat-number stat-value-muted"><?= (int) ($logsCount ?? 0) ?></span>
        <span class="stat-desc">Total captured system actions</span>
    </div>
</div>

<section class="panel">
    <div class="panel-head">
        <h3>SuperAdmin Operations</h3>
        <span class="pill-badge status-pill--warning">Privileged Access</span>
    </div>
    <ul class="specimen-action-list">
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/superadmin/organizations'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Manage Organizations &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/superadmin/users'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">All Users Directory &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/superadmin/audit-logs'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Global Security Logs &rarr;</a></li>
        <li><a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-primary">Public Restaurant Marketplace &rarr;</a></li>
        <li><form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-inline-form"><?= Session::csrfField() ?><button type="submit" class="specimen-button-danger">Logout &rarr;</button></form></li>
    </ul>
</section>
<?php
require_once __DIR__ . '/../layouts/erp-footer.php';
?>
