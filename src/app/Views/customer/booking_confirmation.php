<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Booking confirmation';
$seo = ['title' => 'Booking details | Panlasang Pinoy'];
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

$b = is_array($responseData ?? null) ? $responseData : [];
$reference = (string) ($b['id'] ?? $b['token'] ?? '');
$status = (string) ($b['status'] ?? 'pending');
?>
<div class="page-shell narrow">
    <div class="panel">
        <p class="small muted mono">RESERVATION DETAILS</p>
        <h1><?= htmlspecialchars((string) ($b['restaurant_name'] ?? 'Your reservation'), ENT_QUOTES, 'UTF-8') ?></h1>
        <div class="panel-head">
            <span class="pill pill-<?= eims_status_class($status) ?>"><?= htmlspecialchars(ucfirst($status), ENT_QUOTES, 'UTF-8') ?></span>
            <span class="code-chip" data-copy="<?= htmlspecialchars($reference, ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars($reference, ENT_QUOTES, 'UTF-8') ?></span>
        </div>
        <dl class="kv">
            <dt>Reference</dt><dd class="mono"><?= htmlspecialchars($reference, ENT_QUOTES, 'UTF-8') ?></dd>
            <dt>Date and time (PHT)</dt><dd class="mono"><?= htmlspecialchars(eims_format_pht_utc((string) ($b['start_at_utc'] ?? '')), ENT_QUOTES, 'UTF-8') ?></dd>
            <dt>Party size</dt><dd class="mono"><?= (int) ($b['party_size'] ?? 0) ?> guests</dd>
            <dt>Email</dt><dd><?= htmlspecialchars((string) ($b['customer_email'] ?? ''), ENT_QUOTES, 'UTF-8') ?></dd>
            <?php if (!empty($b['notes'])): ?>
                <dt>Notes</dt><dd><?= htmlspecialchars((string) $b['notes'], ENT_QUOTES, 'UTF-8') ?></dd>
            <?php endif; ?>
        </dl>
        <?php if ($status === 'pending'): ?>
            <div class="alert alert-info">This reservation is pending venue confirmation. Keep the reference above to look it up, change plans, or cancel.</div>
        <?php endif; ?>
        <p class="small muted">Save your reference code. To reschedule or cancel, verify your booking email below.</p>
    </div>

    <?php if (in_array($status, ['pending', 'confirmed'], true)): ?>
    <div class="card-grid">
        <div class="panel">
            <h2>Reschedule</h2>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/bookings/' . rawurlencode($reference) . '/reschedule'), ENT_QUOTES, 'UTF-8') ?>" data-reschedule-form data-token="<?= htmlspecialchars($reference, ENT_QUOTES, 'UTF-8') ?>" data-success-message="Reservation updated">
                <?= Session::csrfField() ?>
                <div class="field">
                    <label for="rs-email">Booking email</label>
                    <input id="rs-email" type="email" name="email" required autocomplete="email">
                </div>
                <div class="field-row">
                    <div class="field">
                        <label for="rs-date">New date</label>
                        <input id="rs-date" type="date" name="date" required>
                    </div>
                    <div class="field">
                        <label for="rs-time">New time (PHT)</label>
                        <input id="rs-time" type="time" name="time" step="900" required>
                    </div>
                    <div class="field">
                        <label for="rs-party">Party size</label>
                        <input id="rs-party" type="number" name="party_size" min="1" max="20" value="<?= (int) ($b['party_size'] ?? 2) ?>" required>
                    </div>
                </div>
                <button type="submit" class="btn btn-secondary btn-block">Update reservation</button>
            </form>
        </div>
        <div class="panel">
            <h2>Cancel reservation</h2>
            <p class="small muted">Cancelling releases your table immediately. The online window closes before the booking time as configured by the venue.</p>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/bookings/' . rawurlencode($reference) . '/cancel'), ENT_QUOTES, 'UTF-8') ?>" data-cancel-booking-form data-token="<?= htmlspecialchars($reference, ENT_QUOTES, 'UTF-8') ?>" data-confirm="Cancel this reservation and release the table?" data-success-message="Reservation cancelled">
                <?= Session::csrfField() ?>
                <div class="field">
                    <label for="cx-email">Booking email</label>
                    <input id="cx-email" type="email" name="email" required autocomplete="email">
                </div>
                <button type="submit" class="btn btn-danger btn-block">Cancel reservation</button>
            </form>
        </div>
    </div>
    <?php endif; ?>
</div>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
