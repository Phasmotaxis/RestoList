<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Staff';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$staff = is_array($staff ?? null) ? $staff : [];
$pendingInvites = is_array($pendingInvites ?? null) ? $pendingInvites : [];
$staffFlashErrors = is_array($staffFlashErrors ?? null) ? $staffFlashErrors : [];
$staffFlashNotice = (string) ($staffFlashNotice ?? '');
$page = (int) ($page ?? 0);
$totalPages = (int) ($totalPages ?? 0);
$totalCount = (int) ($totalCount ?? count($staff));
$roleOptions = [2 => 'Manager / Admin', 4 => 'User', 8 => 'Front of House', 16 => 'Kitchen'];
$backUrl = '/admin/restaurants/' . rawurlencode($orgId) . '/staff';
?>
<div class="panel-head">
    <div>
        <h1>Staff</h1>
        <p class="muted"><?= $totalCount ?> accounts in this venue. Roles control what each teammate can reach in the console.</p>
    </div>
    <button type="button" class="btn" data-drawer-target="staff-invite">Invite staff</button>
</div>

<?php if ($staffFlashNotice !== ''): ?>
    <div class="alert alert-success" role="status"><?= htmlspecialchars($staffFlashNotice, ENT_QUOTES, 'UTF-8') ?></div>
<?php endif; ?>
<?php if ($staffFlashErrors !== []): ?>
    <div class="alert alert-error" role="alert"><?= htmlspecialchars(implode(' ', $staffFlashErrors), ENT_QUOTES, 'UTF-8') ?></div>
<?php endif; ?>

<?php if ($staff === []): ?>
    <div class="empty-state">No staff accounts yet. Send an invite to get started.</div>
<?php else: ?>
    <div class="table-wrap">
        <table class="data">
            <thead>
                <tr><th>Name</th><th>Email</th><th>Role</th><th>Added (PHT)</th><th>Actions</th></tr>
            </thead>
            <tbody>
                <?php foreach ($staff as $member): ?>
                    <?php
                    $uid = (string) $member['id'];
                    $fullName = trim((string) ($member['first_name'] ?? '') . ' ' . (string) ($member['last_name'] ?? ''));
                    $currentMask = (int) ($member['role_mask'] ?? 0);
                    ?>
                    <tr>
                        <td><?= htmlspecialchars($fullName !== '' ? $fullName : 'Team member', ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="small"><?= htmlspecialchars((string) $member['email'], ENT_QUOTES, 'UTF-8') ?></td>
                        <td>
                            <span class="pill pill-neutral"><?= htmlspecialchars((string) ($member['role_label'] ?? 'Custom Role'), ENT_QUOTES, 'UTF-8') ?></span>
                        </td>
                        <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($member['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                        <td>
                            <div class="table-actions">
                                <form method="POST" action="<?= htmlspecialchars(Request::url($backUrl . '/' . rawurlencode($uid) . '/role'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/staff'), ENT_QUOTES, 'UTF-8') ?>" class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <label class="sr-only" for="role-<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>">Role</label>
                                    <select id="role-<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>" name="role_mask">
                                        <?php foreach ($roleOptions as $mask => $label): ?>
                                            <option value="<?= $mask ?>"<?= $currentMask === $mask ? ' selected' : '' ?>><?= htmlspecialchars($label, ENT_QUOTES, 'UTF-8') ?></option>
                                        <?php endforeach; ?>
                                    </select>
                                    <button type="submit" class="btn btn-sm btn-secondary">Update role</button>
                                </form>
                                <form method="POST" action="<?= htmlspecialchars(Request::url($backUrl . '/' . rawurlencode($uid) . '/revoke'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/staff'), ENT_QUOTES, 'UTF-8') ?>" data-confirm="Revoke console access for <?= htmlspecialchars((string) $member['email'], ENT_QUOTES, 'UTF-8') ?>?" data-confirm-label="Revoke" class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <button type="submit" class="btn btn-sm btn-ghost">Revoke</button>
                                </form>
                            </div>
                        </td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php if ($totalPages > 1): ?>
        <nav class="pagination" aria-label="Pagination">
            <?php for ($p = 0; $p < $totalPages; $p++): ?>
                <a href="<?= htmlspecialchars(Request::url('/admin/staff') . '?page=' . $p, ENT_QUOTES, 'UTF-8') ?>"<?= $p === $page ? ' class="current"' : '' ?>><?= $p + 1 ?></a>
            <?php endfor; ?>
        </nav>
    <?php endif; ?>
<?php endif; ?>

<section class="panel">
    <h2>Pending invites</h2>
    <?php if ($pendingInvites === []): ?>
        <p class="muted small">No open invites.</p>
    <?php else: ?>
        <div class="table-wrap">
            <table class="data">
                <thead><tr><th>Email</th><th>Sent (PHT)</th><th>Expires (PHT)</th></tr></thead>
                <tbody>
                    <?php foreach ($pendingInvites as $invite): ?>
                        <tr>
                            <td class="small"><?= htmlspecialchars((string) $invite['email'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($invite['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($invite['expires_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>
</section>

<div class="drawer-backdrop" id="staff-invite" hidden>
    <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="staff-invite-title">
        <div class="drawer-head">
            <h2 id="staff-invite-title">Invite staff member</h2>
            <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
        </div>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode($orgId) . '/staff/invite'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/staff'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field">
                <label for="si-email">Email</label>
                <input id="si-email" type="email" name="email" required>
            </div>
            <div class="field">
                <label for="si-role">Role</label>
                <select id="si-role" name="role_mask">
                    <?php foreach ($roleOptions as $mask => $label): ?>
                        <option value="<?= $mask ?>"<?= $mask === 8 ? ' selected' : '' ?>><?= htmlspecialchars($label, ENT_QUOTES, 'UTF-8') ?></option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="form-error" role="alert" hidden></div>
            <button type="submit" class="btn btn-block">Send invite</button>
        </form>
    </aside>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
