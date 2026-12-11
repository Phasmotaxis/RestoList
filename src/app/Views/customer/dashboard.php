<?php
declare(strict_types=1);

use App\Core\Session;

$title = $title ?? 'Diner Dashboard - EIMS';
require_once __DIR__ . '/../layouts/header.php';
?>
<div class="erp-page-head">
    <div>
        <h1>Welcome, <?= htmlspecialchars(($user['first_name'] ?? 'Diner') . ' ' . ($user['last_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></h1>
        <p class="erp-page-sub">Manage your dining reservations, check loyalty points, and explore partner restaurants.</p>
    </div>
    <div class="erp-page-actions">
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Browse Restaurants &amp; Book &rarr;</a>
    </div>
</div>

<div class="grid-stats" style="margin-bottom: 2rem;">
    <div class="stat-card">
        <span class="stat-label">Active Reservations</span>
        <span class="stat-value"><?= count(array_filter($reservations, fn($r) => in_array($r['status'], ['pending', 'confirmed'], true))) ?></span>
    </div>
    <div class="stat-card">
        <span class="stat-label">Account Role</span>
        <span class="stat-value" style="font-size: 1.25rem;">Diner / Guest</span>
    </div>
    <div class="stat-card">
        <span class="stat-label">Data Privacy (RA 10173)</span>
        <span class="stat-value" style="font-size: 1.1rem; color: var(--success, #16a34a);">Protected</span>
    </div>
</div>

<section class="panel" style="margin-bottom: 2rem;">
    <div class="panel-head">
        <h3>Your Reservations</h3>
        <span class="pill-badge status-pill--info">Table Bookings</span>
    </div>
    <?php if (empty($reservations)): ?>
        <p class="erp-page-sub">You have no recent reservations. <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Book a table now &rarr;</a></p>
    <?php else: ?>
        <div class="tablewrap">
            <table class="erp-table">
                <thead>
                    <tr>
                        <th>Reference</th>
                        <th>Restaurant</th>
                        <th>Party Size</th>
                        <th>Date &amp; Time (PHT)</th>
                        <th>Status</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    <?php foreach ($reservations as $res): ?>
                        <tr>
                            <td><code><?= htmlspecialchars(substr($res['id'], 0, 12), ENT_QUOTES, 'UTF-8') ?></code></td>
                            <td><strong><?= htmlspecialchars($res['restaurant_name'] ?? 'Restaurant', ENT_QUOTES, 'UTF-8') ?></strong></td>
                            <td><?= (int) $res['party_size'] ?> guests</td>
                            <td><?= htmlspecialchars($res['start_at'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td><span class="pill-badge status-pill--<?= $res['status'] === 'confirmed' ? 'success' : ($res['status'] === 'pending' ? 'warning' : 'neutral') ?>"><?= htmlspecialchars(ucfirst($res['status']), ENT_QUOTES, 'UTF-8') ?></span></td>
                            <td>
                                <a href="<?= htmlspecialchars(\App\Core\Request::url('/bookings/' . $res['id']), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary btn-sm">View</a>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>
</section>

<section class="panel">
    <div class="panel-head">
        <h3>Diner Privacy &amp; Data Rights (RA 10173)</h3>
    </div>
    <p>You have full access to your personal data records under Republic Act No. 10173. You can export your data or sign out securely at any time.</p>
    <div class="specimen-actions" style="margin-top: 1rem;">
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/user/export'), ENT_QUOTES, 'UTF-8') ?>" class="specimen-link-button">Export My Data (CSV)</a>
        <form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/logout'), ENT_QUOTES, 'UTF-8') ?>" style="display: inline;">
            <?= Session::csrfField() ?>
            <button type="submit" class="specimen-button-outline-danger">Sign Out</button>
        </form>
    </div>
</section>

<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
