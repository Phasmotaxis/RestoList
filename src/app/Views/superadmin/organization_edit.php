<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Edit venue';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$t = is_array($tenant ?? null) ? $tenant : [];
$tid = (string) ($t['id'] ?? '');
?>
<div class="panel-head">
    <div>
        <h1>Edit venue</h1>
        <p class="muted"><?= htmlspecialchars((string) ($t['name'] ?? ''), ENT_QUOTES, 'UTF-8') ?> · <span class="mono"><?= htmlspecialchars((string) ($t['subdomain'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span></p>
    </div>
    <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/superadmin/organizations'), ENT_QUOTES, 'UTF-8') ?>">Back to venues</a>
</div>

<div class="panel">
    <form method="POST" action="<?= htmlspecialchars(Request::url('/superadmin/organizations/update'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/superadmin/organizations'), ENT_QUOTES, 'UTF-8') ?>">
        <?= Session::csrfField() ?>
        <input type="hidden" name="id" value="<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>">
        <div class="field-row">
            <div class="field">
                <label for="oe-name">Name</label>
                <input id="oe-name" type="text" name="name" maxlength="255" value="<?= htmlspecialchars((string) ($t['name'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
            </div>
            <div class="field">
                <label for="oe-sub">Subdomain</label>
                <input id="oe-sub" type="text" name="subdomain" maxlength="64" pattern="[a-z0-9-]+" value="<?= htmlspecialchars((string) ($t['subdomain'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
            </div>
        </div>
        <div class="field-row">
            <div class="field">
                <label for="oe-cuisine">Cuisine</label>
                <input id="oe-cuisine" type="text" name="cuisine" maxlength="120" value="<?= htmlspecialchars((string) ($t['cuisine'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
            </div>
            <div class="field">
                <label for="oe-location">Location</label>
                <input id="oe-location" type="text" name="location" maxlength="160" value="<?= htmlspecialchars((string) ($t['location'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
            </div>
            <div class="field">
                <label for="oe-tier">Price tier (1-4)</label>
                <input id="oe-tier" type="number" name="price_tier" min="1" max="4" value="<?= (int) ($t['price_tier'] ?? 2) ?>">
            </div>
        </div>
        <div class="field-row">
            <div class="field">
                <label for="oe-phone">Phone</label>
                <input id="oe-phone" type="text" name="phone" maxlength="40" value="<?= htmlspecialchars((string) ($t['phone'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
            </div>
            <div class="field">
                <label for="oe-hours">Operating hours</label>
                <input id="oe-hours" type="text" name="operating_hours" maxlength="120" value="<?= htmlspecialchars((string) ($t['operating_hours'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
            </div>
            <div class="field">
                <label for="oe-parking">Parking</label>
                <input id="oe-parking" type="text" name="parking" maxlength="120" value="<?= htmlspecialchars((string) ($t['parking'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
            </div>
        </div>
        <div class="field">
            <label for="oe-bio">Description</label>
            <textarea id="oe-bio" name="bio" maxlength="280"><?= htmlspecialchars((string) ($t['bio'] ?? ''), ENT_QUOTES, 'UTF-8') ?></textarea>
        </div>
        <label class="checkbox-row">
            <input type="checkbox" name="is_active" value="1"<?= !empty($t['is_active']) ? ' checked' : '' ?>>
            <span>Active (accepts bookings)</span>
        </label>
        <label class="checkbox-row">
            <input type="checkbox" name="is_listed" value="1"<?= !empty($t['is_listed']) ? ' checked' : '' ?>>
            <span>Listed in the public directory</span>
        </label>
        <div class="form-error" role="alert" hidden></div>
        <button type="submit" class="btn">Save venue</button>
    </form>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
