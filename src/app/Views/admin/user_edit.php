<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Edit user';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$user = is_array($user ?? null) ? $user : [];
$errors = is_array($errors ?? null) ? $errors : [];
$uid = (string) ($user['id'] ?? '');
$mask = (int) ($user['role_mask'] ?? 4);
$labels = [
    2 => 'Manager / Admin', 4 => 'User', 8 => 'Front of House', 16 => 'Kitchen',
];
$options = [4 => $labels[4], 2 => $labels[2]];
if ($mask !== 0 && !isset($options[$mask])) {
    $options[$mask] = $labels[$mask] ?? 'Custom role';
}
?>
<div class="panel-head">
    <div>
        <h1>Edit user</h1>
        <p class="muted"><?= htmlspecialchars((string) ($user['email'] ?? ''), ENT_QUOTES, 'UTF-8') ?></p>
    </div>
    <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/users'), ENT_QUOTES, 'UTF-8') ?>">Back to users</a>
</div>

<?php if ($errors !== []): ?>
    <div class="alert alert-error" role="alert">
        <ul>
            <?php foreach ($errors as $err): ?><li><?= htmlspecialchars((string) $err, ENT_QUOTES, 'UTF-8') ?></li><?php endforeach; ?>
        </ul>
    </div>
<?php endif; ?>

<div class="card-grid">
    <section class="panel">
        <h2>Profile</h2>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/users/update'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <input type="hidden" name="id" value="<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>">
            <div class="field-row">
                <div class="field">
                    <label for="ue-first">First name</label>
                    <input id="ue-first" type="text" name="first_name" maxlength="80" value="<?= htmlspecialchars((string) ($user['first_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
                </div>
                <div class="field">
                    <label for="ue-last">Last name</label>
                    <input id="ue-last" type="text" name="last_name" maxlength="80" value="<?= htmlspecialchars((string) ($user['last_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
                </div>
            </div>
            <div class="field">
                <label for="ue-role">Role</label>
                <select id="ue-role" name="role_mask">
                    <?php foreach ($options as $val => $label): ?>
                        <option value="<?= (int) $val ?>"<?= $mask === (int) $val ? ' selected' : '' ?>><?= htmlspecialchars($label, ENT_QUOTES, 'UTF-8') ?></option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="field">
                <label for="ue-pass">New password (optional)</label>
                <input id="ue-pass" type="password" name="password" minlength="8" autocomplete="new-password">
                <p class="small muted">Leave blank to keep the current password. At least 8 characters with upper, lower, and a number.</p>
            </div>
            <button type="submit" class="btn">Save changes</button>
        </form>
    </section>

    <section class="panel">
        <h2>Delete account</h2>
        <p class="muted small">Permanently removes this user from the venue. This cannot be undone.</p>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/users/delete'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <input type="hidden" name="id" value="<?= htmlspecialchars($uid, ENT_QUOTES, 'UTF-8') ?>">
            <label class="checkbox-row">
                <input type="checkbox" name="confirm" value="1" required>
                <span>I confirm deleting this account</span>
            </label>
            <button type="submit" class="btn btn-danger">Delete user</button>
        </form>
    </section>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
