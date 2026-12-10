<?php

declare(strict_types=1);
$title = 'Global User Directory - SuperAdmin';
require_once __DIR__ . '/../layouts/erp-header.php';
?>
<div class="erp-page-head">
    <div><h1>Global User Directory</h1>
    <p class="erp-page-sub">Cross-tenant visibility across all organization administrators and users</p></div>
    <div class="erp-page-actions">
        <a href="/superadmin/dashboard" class="btn-secondary">&larr; Back to Dashboard</a>
    </div>
</div>

<section class="panel">
    <div class="panel-head">
        <h3>Search &amp; Filter</h3>
        <span class="pill-badge status-pill--info">Directory Tools</span>
    </div>
    <form method="GET" action="/superadmin/users" class="form-grid-admin" role="search">
        <div>
            <label for="q" class="form-label">Search email or name</label>
            <input type="search" id="q" name="q" class="form-input" maxlength="100" value="<?= htmlspecialchars($list['q'], ENT_QUOTES, 'UTF-8') ?>">
        </div>
        <div>
            <label for="role" class="form-label">Role</label>
            <select id="role" name="role" class="form-input">
                <option value="" <?= $list['role'] === '' ? 'selected' : '' ?>>All roles</option>
                <option value="superadmin" <?= $list['role'] === 'superadmin' ? 'selected' : '' ?>>SuperAdmin</option>
                <option value="admin" <?= $list['role'] === 'admin' ? 'selected' : '' ?>>Admin</option>
                <option value="user" <?= $list['role'] === 'user' ? 'selected' : '' ?>>User</option>
            </select>
        </div>
        <div>
            <label for="sort" class="form-label">Sort by</label>
            <select id="sort" name="sort" class="form-input">
                <?php foreach ($sortLabels as $key => $label): ?>
                    <option value="<?= $key ?>" <?= $list['sort'] === $key ? 'selected' : '' ?>><?= $label ?></option>
                <?php endforeach; ?>
            </select>
        </div>
        <div>
            <label for="dir" class="form-label">Direction</label>
            <select id="dir" name="dir" class="form-input">
                <option value="ASC" <?= $list['dir'] === 'ASC' ? 'selected' : '' ?>>Ascending</option>
                <option value="DESC" <?= $list['dir'] === 'DESC' ? 'selected' : '' ?>>Descending</option>
            </select>
        </div>
        <div>
            <button type="submit" class="btn-primary">Apply</button>
        </div>
    </form>
</section>

<section class="panel">
    <?php if (empty($users)): ?>
        <div class="empty-state">No users match the current search or filter.</div>
    <?php else: ?>
    <div class="panel-head">
        <h3>Accounts</h3>
        <span class="pill-badge status-pill--accent"><?= count($users) ?> shown</span>
    </div>
    <div class="tablewrap">
        <table class="erp-table">
            <thead>
                <tr>
                    <th>User ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Tenant Organization</th>
                    <th>Role</th>
                    <th>Created</th>
                </tr>
            </thead>
            <tbody>
                <?php foreach ($users as $u): ?>
                    <?php
                    $mask = (int) ($u['role_mask'] ?? 4);
                    $roleLabel = ($mask & 1) ? 'SuperAdmin' : (($mask & 2) ? 'Admin' : 'User');
                    $rolePill = ($mask & 1) ? 'status-pill--accent' : (($mask & 2) ? 'status-pill--info' : 'status-pill--success');
                    ?>
                    <tr>
                        <td><code><?= htmlspecialchars($u['id'], ENT_QUOTES, 'UTF-8') ?></code></td>
                        <td class="text-bold"><?= htmlspecialchars($u['first_name'] . ' ' . $u['last_name'], ENT_QUOTES, 'UTF-8') ?></td>
                        <td><?= htmlspecialchars($u['email'], ENT_QUOTES, 'UTF-8') ?></td>
                        <td><span class="pill-badge status-pill--info"><?= htmlspecialchars($u['tenant_name'] ?? 'N/A', ENT_QUOTES, 'UTF-8') ?></span></td>
                        <td><span class="pill-badge <?= $rolePill ?>"><?= $roleLabel ?> (<?= $mask ?>)</span></td>
                        <td><?= htmlspecialchars($u['created_at'], ENT_QUOTES, 'UTF-8') ?></td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php require __DIR__ . '/../partials/pagination.php'; ?>
    <?php endif; ?>
</section>
<?php
require_once __DIR__ . '/../layouts/erp-footer.php';
?>
