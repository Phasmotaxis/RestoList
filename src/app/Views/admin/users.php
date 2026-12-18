<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Users';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$users = is_array($users ?? null) ? $users : [];
$errors = is_array($errors ?? null) ? $errors : [];
$old = is_array($old ?? null) ? $old : [];
$list = is_array($list ?? null) ? $list : [];
$totalCount = (int) ($totalCount ?? count($users));
$totalPages = (int) ($totalPages ?? 0);
$page = (int) ($page ?? 0);
$pagerQuery = is_array($pagerQuery ?? null) ? $pagerQuery : [];
$roleLabels = [1 => 'Super Admin', 2 => 'Manager / Admin', 4 => 'User', 8 => 'Front of House', 16 => 'Kitchen'];
$q = (string) ($list['q'] ?? '');
$role = (string) ($list['role'] ?? '');
?>
<div class="panel-head">
    <div>
        <h1>Users</h1>
        <p class="muted"><?= $totalCount ?> accounts in this venue.</p>
    </div>
    <button type="button" class="btn" data-drawer-target="user-create">New user</button>
</div>

<?php if ($errors !== []): ?>
    <div class="alert alert-error" role="alert">
        <ul>
            <?php foreach ($errors as $err): ?><li><?= htmlspecialchars((string) $err, ENT_QUOTES, 'UTF-8') ?></li><?php endforeach; ?>
        </ul>
    </div>
<?php endif; ?>

<form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/admin/users'), ENT_QUOTES, 'UTF-8') ?>">
    <div class="field grow">
        <label for="uq">Search name or email</label>
        <input id="uq" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>">
    </div>
    <div class="field">
        <label for="urole">Role</label>
        <select id="urole" name="role" data-auto-submit>
            <option value="">All roles</option>
            <option value="admin"<?= $role === 'admin' ? ' selected' : '' ?>>Manager / Admin</option>
            <option value="user"<?= $role === 'user' ? ' selected' : '' ?>>User</option>
        </select>
    </div>
    <button type="submit" class="btn btn-secondary">Filter</button>
</form>

<?php if ($users === []): ?>
    <div class="empty-state">No users match this view.</div>
<?php else: ?>
    <div class="table-wrap">
        <table class="data">
            <thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Registered (PHT)</th><th>Actions</th></tr></thead>
            <tbody>
                <?php foreach ($users as $u): ?>
                    <?php $mask = (int) ($u['role_mask'] ?? 0); ?>
                    <tr>
                        <td><?= htmlspecialchars(trim((string) ($u['first_name'] ?? '') . ' ' . (string) ($u['last_name'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="small"><?= htmlspecialchars((string) $u['email'], ENT_QUOTES, 'UTF-8') ?></td>
                        <td><span class="pill pill-neutral"><?= htmlspecialchars($roleLabels[$mask] ?? 'Custom', ENT_QUOTES, 'UTF-8') ?></span></td>
                        <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($u['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                        <td><a class="btn btn-sm btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/users/edit?id=' . rawurlencode((string) $u['id'])), ENT_QUOTES, 'UTF-8') ?>">Edit</a></td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php if ($totalPages > 1): ?>
        <nav class="pagination" aria-label="Pagination">
            <?php for ($p = 0; $p < $totalPages; $p++): ?>
                <?php $qs = http_build_query(array_merge($pagerQuery, ['page' => $p])); ?>
                <a href="<?= htmlspecialchars(Request::url('/admin/users') . '?' . $qs, ENT_QUOTES, 'UTF-8') ?>"<?= $p === $page ? ' class="current"' : '' ?>><?= $p + 1 ?></a>
            <?php endfor; ?>
        </nav>
    <?php endif; ?>
<?php endif; ?>

<div class="drawer-backdrop" id="user-create" hidden>
    <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="user-create-title">
        <div class="drawer-head">
            <h2 id="user-create-title">New user</h2>
            <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
        </div>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/users'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field-row">
                <div class="field">
                    <label for="nu-first">First name</label>
                    <input id="nu-first" type="text" name="first_name" maxlength="80" value="<?= htmlspecialchars((string) ($old['first_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
                </div>
                <div class="field">
                    <label for="nu-last">Last name</label>
                    <input id="nu-last" type="text" name="last_name" maxlength="80" value="<?= htmlspecialchars((string) ($old['last_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
                </div>
            </div>
            <div class="field">
                <label for="nu-email">Email</label>
                <input id="nu-email" type="email" name="email" value="<?= htmlspecialchars((string) ($old['email'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
            </div>
            <div class="field">
                <label for="nu-password">Password</label>
                <input id="nu-password" type="password" name="password" minlength="8" autocomplete="new-password" required>
                <p class="small muted">At least 8 characters with upper, lower, and a number.</p>
            </div>
            <div class="field">
                <label for="nu-role">Role</label>
                <select id="nu-role" name="role_mask">
                    <option value="4"<?= (string) ($old['role_mask'] ?? '4') === '4' ? ' selected' : '' ?>>User</option>
                    <option value="2"<?= (string) ($old['role_mask'] ?? '4') === '2' ? ' selected' : '' ?>>Manager / Admin</option>
                </select>
            </div>
            <button type="submit" class="btn btn-block">Create user</button>
        </form>
    </aside>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
