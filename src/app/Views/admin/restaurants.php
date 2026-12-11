<?php
declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'My Restaurant - Admin';
require_once __DIR__ . '/../layouts/erp-header.php';
$restaurants = is_array($restaurants ?? null) ? $restaurants : [];
$floorPlanEnabled = $erpFloorPlanEnabled ?? true;
$inventoryEnabled = $erpInventoryEnabled ?? true;
?>
<div class="erp-page-head">
    <div>
        <h1>My Restaurant</h1>
        <p class="erp-page-sub">Manage your tenant workspace and operational modules</p>
    </div>
    <div class="erp-page-actions"><a href="<?= htmlspecialchars(Request::url('/admin/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">&larr; Back to Dashboard</a></div>
</div>

<section class="panel">
    <div class="panel-head">
        <h3>Your Tenant</h3>
        <span class="pill-badge status-pill--info">Directory</span>
    </div>
    <div class="tablewrap">
        <table class="erp-table">
            <thead>
                <tr>
                    <th>Restaurant</th>
                    <th>Subdomain</th>
                    <th>Status</th>
                    <th>Operations</th>
                </tr>
            </thead>
            <tbody>
                <?php foreach ($restaurants as $r): ?>
                    <tr>
                        <td class="text-bold"><?= htmlspecialchars((string) ($r['name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                        <td><code><?= htmlspecialchars((string) ($r['subdomain'] ?? ''), ENT_QUOTES, 'UTF-8') ?></code></td>
                        <td>
                            <?php if (!empty($r['is_active'])): ?>
                                <span class="pill-badge status-pill--success">Active</span>
                            <?php else: ?>
                                <span class="pill-badge status-pill--error">Disabled</span>
                            <?php endif; ?>
                        </td>
                        <td>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/reservations'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Reservations</a>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/menu'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Menu</a>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/waitlist'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Waitlist</a>
                            <?php if ($floorPlanEnabled): ?>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/tables'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Tables</a>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/zones'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Zones</a>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/staff'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Staff</a>
                            <?php endif; ?>
                            <?php if ($inventoryEnabled): ?>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/inventory'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Inventory</a>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/purchase-orders'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Orders</a>
                            <?php endif; ?>
                            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode((string) ($r['id'] ?? '')) . '/analytics'), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm">Analytics</a>
                            <?php $storeSlug = trim((string) ($r['subdomain'] ?? '')) !== '' ? (string) $r['subdomain'] : (string) ($r['id'] ?? ''); ?>
                            <a href="<?= htmlspecialchars(Request::url('/restaurants/' . rawurlencode($storeSlug)), ENT_QUOTES, 'UTF-8') ?>" class="btn-sm" target="_blank" rel="noopener">Storefront &nearr;</a>
                        </td>
                    </tr>
                <?php endforeach; ?>
                <?php if ($restaurants === []): ?>
                    <tr><td colspan="4" class="text-muted">No restaurant workspace is provisioned for your account.</td></tr>
                <?php endif; ?>
            </tbody>
        </table>
    </div>
</section>
<?php
require_once __DIR__ . '/../layouts/erp-footer.php';
?>
