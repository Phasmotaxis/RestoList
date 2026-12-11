<?php

declare(strict_types=1);

use App\Core\Session;

require_once __DIR__ . '/../partials/restaurant_helpers.php';

$title = 'User Workspace - EIMS';
require_once __DIR__ . '/../layouts/header.php';
?>
<div class="erp-page-head">
    <div>
        <h1>Welcome, <?= htmlspecialchars(($user['first_name'] ?? '') . ' ' . ($user['last_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></h1>
        <p class="erp-page-sub">Organization: <strong><?= htmlspecialchars($user['tenant_name'] ?? 'Assigned Tenant', ENT_QUOTES, 'UTF-8') ?></strong> &bull; Email: <?= htmlspecialchars($user['email'] ?? '', ENT_QUOTES, 'UTF-8') ?> &middot; Book tables, manage your reservations, and review your data privacy controls in one place.</p>
    </div>
</div>

<section class="panel">
    <div class="panel-head">
        <h3>Account &amp; Privacy Operations (RA 10173)</h3>
        <span class="pill-badge status-pill--info">Data Privacy</span>
    </div>
    <p>Under the Philippine Data Privacy Act of 2012 (RA 10173), you have the right to data portability and visibility over your personal information records.</p>
    <div class="specimen-actions">
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-button">Browse Restaurants &amp; Table Booking &rarr;</a>
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/user/export'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-button">Export My Personal Data (CSV) &darr;</a>
        <form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-inline-form">
            <?= Session::csrfField() ?>
            <button type="submit" class="specimen-button-outline-danger">Sign Out</button>
        </form>
    </div>
</section>

<section class="panel">
    <div class="panel-head">
        <h3>Your Recent Activity Log</h3>
        <span class="pill-badge status-pill--accent">Audit Trail</span>
    </div>
    <?php if (empty($activities)): ?>
        <p class="erp-page-sub">No recent user activity recorded.</p>
    <?php else: ?>
        <div class="tablewrap">
            <table class="erp-table">
                <thead>
                    <tr>
                        <th>Action</th>
                        <th>Details</th>
                        <th>IP Address</th>
                        <th>Date</th>
                    </tr>
                </thead>
                <tbody>
                    <?php foreach ($activities as $act): ?>
                        <tr>
                            <td><code><?= htmlspecialchars($act['action'], ENT_QUOTES, 'UTF-8') ?></code></td>
                            <td><?= htmlspecialchars($act['details'] ?? '', ENT_QUOTES, 'UTF-8') ?></td>
                            <td><code><?= htmlspecialchars($act['ip_address'] ?? '127.0.0.1', ENT_QUOTES, 'UTF-8') ?></code></td>
                            <td><?= htmlspecialchars(eims_format_pht_utc((string) $act['created_at']), ENT_QUOTES, 'UTF-8') ?></td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>
</section>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
