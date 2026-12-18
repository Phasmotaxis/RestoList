<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Waitlist';
$seo = ['title' => 'Waitlist | Panlasang Pinoy'];
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

$isTracking = isset($entry) || isset($payload);
$payloadData = is_array($payload ?? null) ? $payload : [];
$entryData = is_array($entry ?? null) ? $entry : [];
$token = (string) ($payloadData['id'] ?? $entryData['id'] ?? '');
?>
<div class="page-shell narrow">
    <?php if ($isTracking): ?>
        <?php $status = (string) ($payloadData['status'] ?? $entryData['status'] ?? 'waiting'); ?>
        <div class="panel">
            <p class="small muted mono">WAITLIST STATUS</p>
            <h1><?= htmlspecialchars((string) ($payloadData['restaurant_name'] ?? $entryData['restaurant_name'] ?? 'Waitlist entry'), ENT_QUOTES, 'UTF-8') ?></h1>
            <div class="stat-grid">
                <div class="stat-tile">
                    <div class="stat-label">Queue position</div>
                    <div class="stat-value"><?= (int) ($payloadData['position'] ?? $entryData['position'] ?? 0) ?></div>
                </div>
                <div class="stat-tile">
                    <div class="stat-label">Estimated wait</div>
                    <div class="stat-value"><?= (int) ($payloadData['estimated_wait_minutes'] ?? $entryData['estimated_wait_minutes'] ?? 0) ?> min</div>
                </div>
                <div class="stat-tile">
                    <div class="stat-label">Party size</div>
                    <div class="stat-value"><?= (int) ($payloadData['party_size'] ?? $entryData['party_size'] ?? 0) ?></div>
                </div>
            </div>
            <p class="muted">Status: <span class="pill pill-<?= eims_status_class($status) ?>"><?= htmlspecialchars(ucfirst($status), ENT_QUOTES, 'UTF-8') ?></span></p>
            <p class="small muted">Entry reference <span class="code-chip"><?= htmlspecialchars($token, ENT_QUOTES, 'UTF-8') ?></span></p>
            <?php if ($status === 'waiting'): ?>
                <form method="POST" action="<?= htmlspecialchars(Request::url('/waitlist/' . rawurlencode($token) . '/cancel'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-confirm="Leave the waitlist queue?" data-success-message="Removed from waitlist">
                    <?= Session::csrfField() ?>
                    <button type="submit" class="btn btn-danger">Leave waitlist</button>
                </form>
            <?php endif; ?>
        </div>
    <?php else: ?>
        <?php $venueName = (string) ($restaurant['name'] ?? 'Venue'); $restId = (string) ($restaurant['id'] ?? ''); $zoneList = is_array($zones ?? null) ? $zones : []; ?>
        <div class="panel">
            <p class="small muted mono">VIRTUAL QUEUE</p>
            <h1>Join the waitlist at <?= htmlspecialchars($venueName, ENT_QUOTES, 'UTF-8') ?></h1>
            <p class="muted">We will hold your spot in line and show your live position. No account needed.</p>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/waitlist/' . rawurlencode($restId) . '/join'), ENT_QUOTES, 'UTF-8') ?>" data-waitlist-form data-success-message="Joined the waitlist">
                <?= Session::csrfField() ?>
                <div class="field">
                    <label for="wl-email">Email address</label>
                    <input id="wl-email" type="email" name="customer_email" required autocomplete="email">
                </div>
                <div class="field-row">
                    <div class="field">
                        <label for="wl-party">Party size</label>
                        <input id="wl-party" type="number" name="party_size" min="1" max="20" value="2" required>
                    </div>
                    <div class="field">
                        <label for="wl-zone">Preferred zone</label>
                        <select id="wl-zone" name="preferred_zone">
                            <option value="">Any zone</option>
                            <?php foreach ($zoneList as $zone): ?>
                                <option value="<?= htmlspecialchars((string) $zone['id'], ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars((string) $zone['name'], ENT_QUOTES, 'UTF-8') ?></option>
                            <?php endforeach; ?>
                        </select>
                    </div>
                </div>
                <div id="waitlist-errors" class="form-error" role="alert" hidden></div>
                <button type="submit" class="btn btn-block">Join waitlist</button>
            </form>
        </div>
    <?php endif; ?>
</div>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
