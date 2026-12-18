<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Administrators';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$users = is_array($users ?? null) ? $users : [];
$tenants = is_array($tenants ?? null) ? $tenants : [];
$totalCount = (int) ($totalCount ?? count($users));
$totalPages = (int) ($totalPages ?? 0);
$page = (int) ($page ?? 0);
$pagerQuery = is_array($pagerQuery ?? null) ? $pagerQuery : [];
$q = (string) ($pagerQuery['q'] ?? '');
$roleFilter = (string) ($pagerQuery['role'] ?? '');
$roleLabels = [1 => 'Super Admin', 2 => 'Manager / Admin', 4 => 'User', 8 => 'Front of House', 16 => 'Kitchen', 32 => 'Customer'];
$roleOptions = [1 => 'Super Admin', 2 => 'Manager / Admin', 4 => 'User', 8 => 'Front of House', 16 => 'Kitchen', 32 => 'Customer'];
$selfId = (string) (Session::get('user_id') ?? '');
?>
<div class="panel-head">
    <div>
        <h1>Accounts</h1>
        <p class="muted"><?= $totalCount ?> platform accounts. Super Admins control venue access across the platform.</p>
    </div>
</div>

<form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/superadmin/users'), ENT_QUOTES, 'UTF-8') ?>">
    <div class="field grow">
        <label for="suq">Search name or email</label>
        <input id="suq" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>">
    </div>
    <div class="field">
        <label for="su-role">Role</label>
        <select id="su-role" name="role" data-auto-submit>
            <option value="">All roles</option>
            <?php foreach ($roleOptions as $val => $label): ?>
                <option value="<?= htmlspecialchars((string) $val, ENT_QUOTES, 'UTF-8') ?>"<?= $roleFilter === (string) $val ? ' selected' : '' ?>><?= htmlspecialchars($label, ENT_QUOTES, 'UTF-8') ?></option>
            <?php endforeach; ?>
        </select>
    </div>
    <button type="submit" class="btn btn-secondary">Filter</button>
</form>

<?php if ($users === []): ?>
    <div class="empty-state">No accounts match this view.</div>
<?php else: ?>
    <div class="table-wrap">
        <table class="data">
            <thead>
                <tr><th>Account</th><th>Venue</th><th>Role &amp; venue assignment</th><th>Actions</th></tr>
            </thead>
            <tbody>
                <?php foreach ($users as $u): ?>
                    <?php
                    $uid = (string) $u['id'];
                    $mask = (int) ($u['role_mask'] ?? 4);
                    $tenantId = (string) ($u['tenant_id'] ?? '');
                    $isSelf = $uid === $selfId;
                    ?>
                    <tr>
                        <td>
                            <strong><?= htmlspecialchars(trim((string) ($u['first_name'] ?? '') . ' ' . (string) ($u['last_name'] ?? '')), ENT_QUOTES, 'UTF-8') ?></strong>
                            <br><span class="small muted"><?= htmlspecialchars((string) $u['email'], ENT_QUOTES, 'UTF-8') ?></span>
                        </td>
                        <td class="small"><?= htmlspecialchars((string) (($u['tenant_name'] ?? '') ?: 'Platform-wide'), ENT_QUOTES, 'UTF-8') ?></td>
                        <td>
                            <form method="POST" action="<?= htmlspecialchars(Request::url('/superadmin/users/update'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/superadmin/users'), ENT_QUOTES, 'UTF-8') ?>" class="inline-form">
                                <?= Session::csrfField() ?>
                                <input type="hidden" name="id" value="<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>">
                                <label class="sr-only" for="sur-role-<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>">Role</label>
                                <select id="sur-role-<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>" name="role_mask">
                                    <?php foreach ($roleOptions as $val => $label): ?>
                                        <option value="<?= (int) $val ?>"<?= $mask === (int) $val ? ' selected' : '' ?>><?= htmlspecialchars($label, ENT_QUOTES, 'UTF-8') ?></option>
                                    <?php endforeach; ?>
                                </select>
                                <label class="sr-only" for="sur-tenant-<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>">Venue</label>
                                <select id="sur-tenant-<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>" name="tenant_id">
                                    <option value="">Platform-wide</option>
                                    <?php foreach ($tenants as $tn): ?>
                                        <option value="<?= htmlspecialchars((string) $tn['id'], ENT_QUOTES, 'UTF-8') ?>"<?= $tenantId === (string) $tn['id'] ? ' selected' : '' ?>><?= htmlspecialchars((string) $tn['name'], ENT_QUOTES, 'UTF-8') ?></option>
                                    <?php endforeach; ?>
                                </select>
                                <label class="sr-only" for="sur-pass-<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>">New password</label>
                                <input id="sur-pass-<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>" class="input-narrow" type="password" name="password" minlength="8" placeholder="New password" autocomplete="new-password">
                                <button type="submit" class="btn btn-sm btn-secondary">Save</button>
                            </form>
                        </td>
                        <td>
                            <?php if (!$isSelf): ?>
                                <form method="POST" action="<?= htmlspecialchars(Request::url('/superadmin/users/delete'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/superadmin/users'), ENT_QUOTES, 'UTF-8') ?>" data-confirm="Delete account <?= htmlspecialchars((string) $u['email'], ENT_QUOTES, 'UTF-8') ?>?" data-confirm-label="Delete" class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <input type="hidden" name="id" value="<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>">
                                    <button type="submit" class="btn btn-sm btn-ghost">Delete</button>
                                </form>
                            <?php else: ?>
                                <span class="small muted">Current session</span>
                            <?php endif; ?>
                        </td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php if ($totalPages > 1): ?>
        <nav class="pagination" aria-label="Pagination">
            <?php for ($p = 0; $p < $totalPages; $p++): ?>
                <?php $qs = http_build_query(array_merge($pagerQuery, ['page' => $p])); ?>
                <a href="<?= htmlspecialchars(Request::url('/superadmin/users') . '?' . $qs, ENT_QUOTES, 'UTF-8') ?>"<?= $p === $page ? ' class="current"' : '' ?>><?= $p + 1 ?></a>
            <?php endfor; ?>
        </nav>
    <?php endif; ?>
<?php endif; ?>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
