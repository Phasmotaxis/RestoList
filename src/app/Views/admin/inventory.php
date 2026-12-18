<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$isLowStockBoard = ($title ?? '') === 'Low Stock Alerts';
$title = $title ?? 'Inventory';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$ingredients = is_array($ingredients ?? null) ? $ingredients : [];
$lowStock = is_array($lowStock ?? null) ? $lowStock : [];
$q = (string) ($q ?? '');
$lowStockOnly = !empty($lowStockOnly) || $isLowStockBoard;
?>
<div class="panel-head">
    <div>
        <h1><?= $isLowStockBoard ? 'Low stock alerts' : 'Inventory' ?></h1>
        <p class="muted"><?= count($ingredients) ?> ingredients · <?= count($lowStock) ?> at or below reorder level.</p>
    </div>
    <div class="topbar-actions">
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/purchase-orders'), ENT_QUOTES, 'UTF-8') ?>">Purchase orders</a>
        <?php if (!$isLowStockBoard): ?>
            <button type="button" class="btn" data-drawer-target="ingredient-add">Add ingredient</button>
        <?php endif; ?>
    </div>
</div>

<?php if (!$isLowStockBoard): ?>
    <form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/admin/inventory'), ENT_QUOTES, 'UTF-8') ?>">
        <div class="field grow">
            <label for="iq">Search ingredients</label>
            <input id="iq" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>">
        </div>
        <label class="checkbox-row">
            <input type="checkbox" name="low_stock" value="1"<?= $lowStockOnly ? ' checked' : '' ?> data-auto-submit>
            <span>Low stock only</span>
        </label>
        <button type="submit" class="btn btn-secondary">Filter</button>
    </form>
<?php endif; ?>

<?php if ($ingredients === []): ?>
    <div class="empty-state">No ingredients on record for this view.</div>
<?php else: ?>
    <div class="table-wrap">
        <table class="data">
            <thead>
                <tr><th>Ingredient</th><th>On hand</th><th>Reorder at</th><th>Status</th><th>Stock movement</th></tr>
            </thead>
            <tbody>
                <?php foreach ($ingredients as $ing): ?>
                    <?php
                    $iid = (string) $ing['id'];
                    $onHand = (float) ($ing['on_hand'] ?? 0);
                    $reorder = (float) ($ing['reorder_level'] ?? 0);
                    $isLow = $onHand <= $reorder;
                    $unit = (string) ($ing['unit'] ?? '');
                    ?>
                    <tr>
                        <td><strong><?= htmlspecialchars((string) $ing['name'], ENT_QUOTES, 'UTF-8') ?></strong></td>
                        <td class="mono"><?= htmlspecialchars(rtrim(rtrim(number_format($onHand, 2, '.', ''), '0'), '.'), ENT_QUOTES, 'UTF-8') ?> <?= htmlspecialchars($unit, ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="mono"><?= htmlspecialchars(rtrim(rtrim(number_format($reorder, 2, '.', ''), '0'), '.'), ENT_QUOTES, 'UTF-8') ?></td>
                        <td><span class="pill pill-<?= $isLow ? 'cancelled' : 'available' ?>"><?= $isLow ? 'Low stock' : 'In stock' ?></span></td>
                        <td>
                            <div class="table-actions">
                                <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/inventory/' . rawurlencode($iid) . '/movements'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/inventory'), ENT_QUOTES, 'UTF-8') ?>" class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <label class="sr-only" for="mv-q-<?= htmlspecialchars($iid, ENT_QUOTES, 'UTF-8') ?>">Quantity delta</label>
                                    <input id="mv-q-<?= htmlspecialchars($iid, ENT_QUOTES, 'UTF-8') ?>" class="input-narrow mono" type="number" name="quantity_delta" step="0.01" placeholder="+/-" required>
                                    <label class="sr-only" for="mv-r-<?= htmlspecialchars($iid, ENT_QUOTES, 'UTF-8') ?>">Reason</label>
                                    <input id="mv-r-<?= htmlspecialchars($iid, ENT_QUOTES, 'UTF-8') ?>" class="input-narrow" type="text" name="reason" maxlength="255" placeholder="Reason" required>
                                    <button type="submit" class="btn btn-sm btn-secondary">Record</button>
                                </form>
                                <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/inventory/' . rawurlencode($iid) . '/delete'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/inventory'), ENT_QUOTES, 'UTF-8') ?>" data-confirm="Archive <?= htmlspecialchars((string) $ing['name'], ENT_QUOTES, 'UTF-8') ?>?" data-confirm-label="Archive" class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <button type="submit" class="btn btn-sm btn-ghost">Archive</button>
                                </form>
                            </div>
                        </td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
<?php endif; ?>

<div class="drawer-backdrop" id="ingredient-add" hidden>
    <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="ing-add-title">
        <div class="drawer-head">
            <h2 id="ing-add-title">Add ingredient</h2>
            <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
        </div>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/inventory'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/inventory'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field">
                <label for="ing-name">Name</label>
                <input id="ing-name" type="text" name="name" maxlength="120" required>
            </div>
            <div class="field">
                <label for="ing-unit">Unit</label>
                <input id="ing-unit" type="text" name="unit" maxlength="24" placeholder="kg, L, pcs" required>
            </div>
            <div class="field-row">
                <div class="field">
                    <label for="ing-onhand">On hand</label>
                    <input id="ing-onhand" type="number" name="on_hand" min="0" step="0.01" value="0">
                </div>
                <div class="field">
                    <label for="ing-reorder">Reorder level</label>
                    <input id="ing-reorder" type="number" name="reorder_level" min="0" step="0.01" value="0">
                </div>
            </div>
            <div class="form-error" role="alert" hidden></div>
            <button type="submit" class="btn btn-block">Add ingredient</button>
        </form>
    </aside>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
