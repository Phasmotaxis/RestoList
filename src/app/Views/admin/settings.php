<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Settings';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$tenant = is_array($tenant ?? null) ? $tenant : [];
$platformSettings = is_array($platformSettings ?? null) ? $platformSettings : [];
$venues = is_array($venues ?? null) ? $venues : [];
$flashBlocks = [
    'platform' => is_array($platformFlash ?? null) ? $platformFlash : null,
    'bio' => is_array($bioResult ?? null) ? $bioResult : null,
    'party' => is_array($partyResult ?? null) ? $partyResult : null,
    'mail' => is_array($mailResult ?? null) ? $mailResult : null,
];
$activeVenueId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
?>
<div class="panel-head">
    <div>
        <h1>Settings</h1>
        <p class="muted">Booking policy, venue profile, and mail transport checks.</p>
    </div>
</div>

<?php foreach ($flashBlocks as $flash): ?>
    <?php if ($flash !== null): ?>
        <div class="alert <?= !empty($flash['ok']) ? 'alert-success' : 'alert-error' ?>" role="<?= !empty($flash['ok']) ? 'status' : 'alert' ?>">
            <?= htmlspecialchars((string) ($flash['message'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
        </div>
    <?php endif; ?>
<?php endforeach; ?>

<div class="card-grid">
    <section class="panel">
        <h2>Platform booking policy</h2>
        <p class="muted small">Applies to every public booking flow. Maintenance mode blocks new bookings while staff keep full console access.</p>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/settings/platform'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field-row">
                <div class="field">
                    <label for="ps-advance">Advance booking window (days)</label>
                    <input id="ps-advance" type="number" name="advance_booking_days" min="1" max="365" value="<?= (int) ($platformSettings['advance_booking_days'] ?? 30) ?>" required>
                </div>
                <div class="field">
                    <label for="ps-cutoff">Cancellation cutoff (hours)</label>
                    <input id="ps-cutoff" type="number" name="cancellation_cutoff_hours" min="0" max="168" value="<?= (int) ($platformSettings['cancellation_cutoff_hours'] ?? 2) ?>" required>
                </div>
            </div>
            <label class="checkbox-row">
                <input type="hidden" name="auto_confirm" value="0">
                <input type="checkbox" name="auto_confirm" value="1"<?= !empty($platformSettings['auto_confirm']) ? ' checked' : '' ?>>
                <span>Auto-confirm new reservations</span>
            </label>
            <label class="checkbox-row">
                <input type="hidden" name="maintenance_mode" value="0">
                <input type="checkbox" name="maintenance_mode" value="1"<?= !empty($platformSettings['maintenance_mode']) ? ' checked' : '' ?>>
                <span>Maintenance mode (pause public bookings)</span>
            </label>
            <button type="submit" class="btn">Save policy</button>
        </form>
    </section>

    <section class="panel">
        <h2>Venue profile</h2>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/settings/bio'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field">
                <label for="bio">Short description</label>
                <textarea id="bio" name="bio" maxlength="280"><?= htmlspecialchars((string) ($tenant['bio'] ?? ''), ENT_QUOTES, 'UTF-8') ?></textarea>
                <p class="small muted">Up to 280 characters. Displayed on the public venue page.</p>
            </div>
            <button type="submit" class="btn btn-secondary">Save description</button>
        </form>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/settings/party-limits'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field-row">
                <div class="field">
                    <label for="min-party">Minimum party size</label>
                    <input id="min-party" type="number" name="min_party_size" min="1" max="50" value="<?= (int) ($tenant['min_party_size'] ?? 1) ?>" required>
                </div>
                <div class="field">
                    <label for="max-party">Maximum party size</label>
                    <input id="max-party" type="number" name="max_party_size" min="1" max="50" value="<?= (int) ($tenant['max_party_size'] ?? 20) ?>" required>
                </div>
            </div>
            <button type="submit" class="btn btn-secondary">Save party limits</button>
        </form>
    </section>

    <section class="panel">
        <h2>Mail transport</h2>
        <p class="muted small">Send a test message to your account email to confirm outbound delivery.</p>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/settings/test-email'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <button type="submit" class="btn btn-secondary">Send test email</button>
        </form>
    </section>

    <section class="panel">
        <h2>Your venues</h2>
        <?php if ($venues === []): ?>
            <p class="muted small">No venues assigned to this account.</p>
        <?php else: ?>
            <ul class="kv">
                <?php foreach ($venues as $venue): ?>
                    <li>
                        <?= htmlspecialchars((string) ($venue['name'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
                        <?php if ((string) ($venue['id'] ?? '') === $activeVenueId): ?><span class="pill pill-active">Active</span><?php endif; ?>
                        <?php if (isset($venue['is_active']) && !$venue['is_active']): ?><span class="pill pill-suspended">Paused</span><?php endif; ?>
                    </li>
                <?php endforeach; ?>
            </ul>
        <?php endif; ?>
        <p class="small muted">Switch venues from the header selector.</p>
    </section>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
