<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Purchase orders';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$orders = is_array($orders ?? null) ? $orders : [];
$ingredients = is_array($ingredients ?? null) ? $ingredients : [];
$q = (string) ($q ?? '');
$status = (string) ($status ?? '');
?>
<div class="panel-head">
    <div>
        <h1>Purchase orders</h1>
        <p class="muted">Order restock against ingredients; receiving a PO posts the stock movement immediately.</p>
    </div>
    <div class="topbar-actions">
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/inventory'), ENT_QUOTES, 'UTF-8') ?>">Inventory</a>
        <button type="button" class="btn" data-drawer-target="po-add">New purchase order</button>
    </div>
</div>

<form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/admin/purchase-orders'), ENT_QUOTES, 'UTF-8') ?>">
    <div class="field grow">
        <label for="poq">Search ingredient</label>
        <input id="poq" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>">
    </div>
    <div class="field">
        <label for="postatus">Status</label>
        <select id="postatus" name="status" data-auto-submit>
            <option value="">All statuses</option>
            <?php foreach (['pending', 'received', 'cancelled'] as $st): ?>
                <option value="<?= $st ?>"<?= $status === $st ? ' selected' : '' ?>><?= htmlspecialchars(ucfirst($st), ENT_QUOTES, 'UTF-8') ?></option>
            <?php endforeach; ?>
        </select>
    </div>
    <button type="submit" class="btn btn-secondary">Filter</button>
</form>

<?php if ($orders === []): ?>
    <div class="empty-state">No purchase orders match this view.</div>
<?php else: ?>
    <div class="table-wrap">
        <table class="data">
            <thead><tr><th>Ingredient</th><th>Quantity</th><th>Status</th><th>Created (PHT)</th><th>Received (PHT)</th><th>Actions</th></tr></thead>
            <tbody>
                <?php foreach ($orders as $po): ?>
                    <?php
                    $pid = (string) $po['id'];
                    $pst = (string) ($po['status'] ?? 'pending');
                    $pillClass = $pst === 'received' ? 'approved' : ($pst === 'cancelled' ? 'cancelled' : 'pending');
                    ?>
                    <tr>
                        <td><?= htmlspecialchars((string) ($po['ingredient_name'] ?? 'Ingredient'), ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="mono"><?= htmlspecialchars(rtrim(rtrim(number_format((float) ($po['quantity'] ?? 0), 2, '.', ''), '0'), '.'), ENT_QUOTES, 'UTF-8') ?> <?= htmlspecialchars((string) ($po['ingredient_unit'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                        <td><span class="pill pill-<?= $pillClass ?>"><?= htmlspecialchars(ucfirst($pst), ENT_QUOTES, 'UTF-8') ?></span></td>
                        <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($po['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($po['received_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                        <td>
                            <?php if ($pst === 'pending'): ?>
                                <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/purchase-orders/' . rawurlencode($pid) . '/receive'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/purchase-orders'), ENT_QUOTES, 'UTF-8') ?>" data-confirm="Receive this order and add stock?" data-confirm-label="Receive" class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <button type="submit" class="btn btn-sm">Receive</button>
                                </form>
                            <?php else: ?>
                                <span class="small muted">Closed</span>
                            <?php endif; ?>
                        </td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
<?php endif; ?>

<div class="drawer-backdrop" id="po-add" hidden>
    <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="po-add-title">
        <div class="drawer-head">
            <h2 id="po-add-title">New purchase order</h2>
            <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
        </div>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/purchase-orders'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/purchase-orders'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field">
                <label for="po-ing">Ingredient</label>
                <select id="po-ing" name="ingredient_id" required>
                    <option value="">Choose ingredient</option>
                    <?php foreach ($ingredients as $ing): ?>
                        <option value="<?= htmlspecialchars((string) $ing['id'], ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars((string) $ing['name'], ENT_QUOTES, 'UTF-8') ?> (<?= htmlspecialchars((string) $ing['unit'], ENT_QUOTES, 'UTF-8') ?>)</option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="field">
                <label for="po-qty">Quantity</label>
                <input id="po-qty" type="number" name="quantity" min="0.01" step="0.01" max="100000" required>
            </div>
            <div class="form-error" role="alert" hidden></div>
            <button type="submit" class="btn btn-block">Create order</button>
        </form>
    </aside>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
