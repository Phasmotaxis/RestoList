<?php

declare(strict_types=1);
use App\Core\Session;

$title = $title ?? 'Staff & Role-Based Access Control - Admin';
require_once __DIR__ . '/../layouts/erp-header.php';
$staff = $staff ?? [];
$pendingInvites = $pendingInvites ?? [];
$orgId = $orgId ?? (string) Session::get('tenant_id');
$staffFlashErrors = $staffFlashErrors ?? null;
$staffFlashNotice = $staffFlashNotice ?? null;
$page = $page ?? 0;
$totalPages = $totalPages ?? 0;
$totalCount = $totalCount ?? 0;
$pageSize = $pageSize ?? 50;
$pagerQuery = $pagerQuery ?? [];
$inviteErrors = is_array($staffFlashErrors) ? $staffFlashErrors : [];
?>
<div class="erp-page-head">
    <div>
            <h1>Staff Roster &amp; Permissions (RBAC)</h1>
            <p class="erp-page-sub">Assign operational roles: Manager, Front of House, and Kitchen</p>
        </div>
    <div class="erp-page-actions"><a href="/admin/dashboard" class="btn-secondary">&larr; Back to Dashboard</a></div>
</div>

<section class="panel">
    <h3>Invite New Staff Member</h3>
    <?php if ($staffFlashNotice): ?>
        <div class="alert-success" role="status"><?= htmlspecialchars((string) $staffFlashNotice, ENT_QUOTES, 'UTF-8') ?></div>
    <?php endif; ?>
    <?php if (isset($inviteErrors['_form'])): ?>
        <div class="alert-error" role="alert"><?= htmlspecialchars((string) $inviteErrors['_form'], ENT_QUOTES, 'UTF-8') ?></div>
    <?php endif; ?>
    <form method="POST" action="/admin/restaurants/<?= htmlspecialchars($orgId, ENT_QUOTES, 'UTF-8') ?>/staff/invite" class="form-grid-admin" novalidate>
        <?= Session::csrfField() ?>
        <div>
            <label for="email" class="form-label">Staff Email Address</label>
            <input type="email" id="email" name="email" class="form-input" required placeholder="colleague@restaurant.com">
            <?php if (isset($inviteErrors['email'])): ?><p class="field-error"><?= htmlspecialchars((string) $inviteErrors['email'], ENT_QUOTES, 'UTF-8') ?></p><?php endif; ?>
        </div>
        <div>
            <label for="role_mask" class="form-label">Staff Role Assignment</label>
            <select id="role_mask" name="role_mask" class="form-input" required>
                <option value="8">Front of House (Host / Server)</option>
                <option value="16">Kitchen Staff</option>
                <option value="2">Manager (Admin)</option>
                <option value="4">General Staff (User)</option>
            </select>
            <?php if (isset($inviteErrors['role_mask'])): ?><p class="field-error"><?= htmlspecialchars((string) $inviteErrors['role_mask'], ENT_QUOTES, 'UTF-8') ?></p><?php endif; ?>
        </div>
        <div class="form-full">
            <button type="submit" class="btn-primary">Dispatch Staff Invite</button>
        </div>
    </form>
</section>

<section class="panel">
    <h3>Active Staff Members</h3>
    <div class="tablewrap">
        <table class="erp-table">
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Assigned Role</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <?php if (empty($staff)): ?>
                    <tr>
                        <td colspan="4" class="text-center text-muted">No staff members enrolled yet.</td>
                    </tr>
                <?php else: ?>
                    <?php foreach ($staff as $member): ?>
                        <tr>
                            <td><strong><?= htmlspecialchars(trim((string)$member['first_name'] . ' ' . (string)$member['last_name']), ENT_QUOTES, 'UTF-8') ?: 'Unnamed' ?></strong></td>
                            <td><?= htmlspecialchars((string)$member['email'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td><span class="pill-badge status-pill--accent"><?= htmlspecialchars((string)($member['role_label'] ?? 'User'), ENT_QUOTES, 'UTF-8') ?></span></td>
                            <td>
                                <form method="POST" action="/admin/restaurants/<?= htmlspecialchars($orgId, ENT_QUOTES, 'UTF-8')?>/staff/<?= htmlspecialchars((string)$member['id'], ENT_QUOTES, 'UTF-8') ?>/revoke" class="inline-form" data-confirm="Revoke access for this staff member?">
                                    <?= Session::csrfField() ?>
                                    <button type="submit" class="btn-danger-sm" >Revoke</button>
                                </form>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                <?php endif; ?>
            </tbody>
        </table>
    </div>
    <?php require __DIR__ . '/../partials/pagination.php'; ?>
</section>

<section class="panel">
    <h3>Pending Staff Invites</h3>
    <?php if (empty($pendingInvites)): ?>
        <p class="erp-page-sub">No pending invites.</p>
    <?php else: ?>
    <div class="tablewrap">
        <table class="erp-table">
            <thead>
                <tr>
                    <th>Email</th>
                    <th>Sent</th>
                    <th>Expires</th>
                </tr>
            </thead>
            <tbody>
                <?php foreach ($pendingInvites as $invite): ?>
                    <tr>
                        <td><?= htmlspecialchars((string) $invite['email'], ENT_QUOTES, 'UTF-8') ?></td>
                        <td><?= htmlspecialchars((string) $invite['created_at'], ENT_QUOTES, 'UTF-8') ?></td>
                        <td><?= htmlspecialchars((string) $invite['expires_at'], ENT_QUOTES, 'UTF-8') ?></td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php endif; ?>
</section>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
