<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Venues';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$tenants = is_array($tenants ?? null) ? $tenants : [];
?>
<div class="panel-head">
    <div>
        <h1>Venues</h1>
        <p class="muted"><?= count($tenants) ?> tenant restaurants on the platform.</p>
    </div>
    <button type="button" class="btn" data-drawer-target="venue-create">New venue</button>
</div>

<?php if ($tenants === []): ?>
    <div class="empty-state">No venues exist yet. Create the first tenant restaurant.</div>
<?php else: ?>
    <div class="table-wrap">
        <table class="data">
            <thead>
                <tr><th>Venue</th><th>Subdomain</th><th>Cuisine</th><th>Location</th><th>Status</th><th>Listed</th><th>Actions</th></tr>
            </thead>
            <tbody>
                <?php foreach ($tenants as $t): ?>
                    <?php $tid = (string) $t['id']; ?>
                    <tr>
                        <td><strong><?= htmlspecialchars((string) $t['name'], ENT_QUOTES, 'UTF-8') ?></strong></td>
                        <td class="mono small"><?= htmlspecialchars((string) ($t['subdomain'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="small"><?= htmlspecialchars((string) (($t['cuisine'] ?? '') ?: '—'), ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="small"><?= htmlspecialchars((string) (($t['location'] ?? '') ?: '—'), ENT_QUOTES, 'UTF-8') ?></td>
                        <td><span class="pill pill-<?= !empty($t['is_active']) ? 'active' : 'suspended' ?>"><?= !empty($t['is_active']) ? 'Active' : 'Suspended' ?></span></td>
                        <td><span class="pill pill-<?= !empty($t['is_listed']) ? 'approved' : 'neutral' ?>"><?= !empty($t['is_listed']) ? 'Listed' : 'Hidden' ?></span></td>
                        <td>
                            <div class="table-actions">
                                <a class="btn btn-sm btn-secondary" href="<?= htmlspecialchars(Request::url('/superadmin/organizations/edit?id=' . rawurlencode($tid)), ENT_QUOTES, 'UTF-8') ?>">Edit</a>
                                <?php if (!empty($t['subdomain'])): ?>
                                    <a class="btn btn-sm btn-ghost" href="<?= htmlspecialchars(Request::url('/restaurants/' . rawurlencode((string) $t['subdomain'])), ENT_QUOTES, 'UTF-8') ?>">Public page</a>
                                <?php endif; ?>
                            </div>
                        </td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
<?php endif; ?>

<div class="drawer-backdrop" id="venue-create" hidden>
    <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="venue-create-title">
        <div class="drawer-head">
            <h2 id="venue-create-title">New venue</h2>
            <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
        </div>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/superadmin/organizations'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/superadmin/organizations'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field">
                <label for="v-name">Venue name</label>
                <input id="v-name" type="text" name="name" maxlength="255" required>
            </div>
            <div class="field">
                <label for="v-sub">Subdomain slug</label>
                <input id="v-sub" type="text" name="subdomain" maxlength="64" pattern="[a-z0-9-]+" placeholder="bistro-sample" required>
                <p class="small muted">Lowercase letters, numbers, and hyphens only.</p>
            </div>
            <div class="field">
                <label for="v-cuisine">Cuisine</label>
                <input id="v-cuisine" type="text" name="cuisine" maxlength="120">
            </div>
            <div class="field">
                <label for="v-location">Location</label>
                <input id="v-location" type="text" name="location" maxlength="160">
            </div>
            <div class="form-error" role="alert" hidden></div>
            <button type="submit" class="btn btn-block">Create venue</button>
        </form>
    </aside>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
