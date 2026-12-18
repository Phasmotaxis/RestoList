<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Dining zones';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$isFormMode = isset($zone) && is_array($zone);
$mask = (int) (Session::get('role_mask') ?? 0);
$canManageZones = ($mask & 1) === 1 || ($mask & 2) === 2;
?>
<?php if ($isFormMode): ?>
    <?php
    $zoneId = (string) ($zone['id'] ?? '');
    $isEdit = $zoneId !== '';
    $action = $isEdit ? '/admin/zones/' . rawurlencode($zoneId) . '/update' : '/admin/zones';
    ?>
    <div class="panel-head">
        <div>
            <h1><?= $isEdit ? 'Edit zone' : 'New zone' ?></h1>
            <p class="muted">Zones group tables on the floor board and drive waitlist preferences.</p>
        </div>
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/zones'), ENT_QUOTES, 'UTF-8') ?>">Back to zones</a>
    </div>
    <div class="panel">
        <form method="POST" action="<?= htmlspecialchars(Request::url($action), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/zones'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field-row">
                <div class="field">
                    <label for="z-name">Zone name</label>
                    <input id="z-name" type="text" name="name" maxlength="128" value="<?= htmlspecialchars((string) ($zone['name'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
                </div>
                <div class="field">
                    <label for="z-cap">Nominal capacity</label>
                    <input id="z-cap" type="number" name="capacity" min="0" max="500" value="<?= (int) ($zone['capacity'] ?? 0) ?>">
                </div>
            </div>
            <div class="form-error" role="alert" hidden></div>
            <button type="submit" class="btn"><?= $isEdit ? 'Save zone' : 'Create zone' ?></button>
        </form>
    </div>
<?php else: ?>
    <?php $zones = is_array($zones ?? null) ? $zones : []; ?>
    <div class="panel-head">
        <div>
            <h1>Dining zones</h1>
            <p class="muted"><?= count($zones) ?> zones configured.</p>
        </div>
        <div class="topbar-actions">
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>">Floor board</a>
            <?php if ($canManageZones): ?>
                <a class="btn" href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode($orgId) . '/zones/create'), ENT_QUOTES, 'UTF-8') ?>">New zone</a>
            <?php endif; ?>
        </div>
    </div>
    <?php if ($zones === []): ?>
        <div class="empty-state">No dining zones yet. Create one to organize tables.</div>
    <?php else: ?>
        <div class="table-wrap">
            <table class="data">
                <thead><tr><th>Zone</th><th>Tables</th><th>Total seats</th><th>Nominal capacity</th><?php if ($canManageZones): ?><th>Actions</th><?php endif; ?></tr></thead>
                <tbody>
                    <?php foreach ($zones as $z): ?>
                        <?php $zid = (string) $z['id']; ?>
                        <tr>
                            <td><strong><?= htmlspecialchars((string) $z['name'], ENT_QUOTES, 'UTF-8') ?></strong></td>
                            <td class="mono"><?= (int) ($z['table_count'] ?? 0) ?></td>
                            <td class="mono"><?= (int) ($z['total_capacity'] ?? 0) ?></td>
                            <td class="mono"><?= (int) ($z['capacity'] ?? 0) ?></td>
                            <?php if ($canManageZones): ?>
                            <td>
                                <div class="table-actions">
                                    <a class="btn btn-sm btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode($orgId) . '/zones/' . rawurlencode($zid) . '/edit'), ENT_QUOTES, 'UTF-8') ?>">Edit</a>
                                    <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/zones/' . rawurlencode($zid) . '/delete'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/zones'), ENT_QUOTES, 'UTF-8') ?>" data-confirm="Delete zone <?= htmlspecialchars((string) $z['name'], ENT_QUOTES, 'UTF-8') ?>?" data-confirm-label="Delete" class="inline-form">
                                        <?= Session::csrfField() ?>
                                        <button type="submit" class="btn btn-sm btn-ghost">Delete</button>
                                    </form>
                                </div>
                            </td>
                            <?php endif; ?>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>
<?php endif; ?>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
