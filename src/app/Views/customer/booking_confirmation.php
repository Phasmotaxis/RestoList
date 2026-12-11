<?php
declare(strict_types=1);

$title = $title ?? 'Reservation Confirmed - Customer Portal';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

use App\Core\Request;
?>
<div class="reference-page">
<h1 class="visually-hidden">Booking Confirmation</h1>
<section class="ref-discover">
    <div class="ref-section-head">
        <div>
            <div class="ref-kicker dark">Reservation request received</div>
            <h2>You&rsquo;re one step closer to a great meal.</h2>
            <p>Your booking request has been recorded. Keep your booking reference and email to look up or cancel your reservation.</p>
        </div>
    </div>

    <section class="card">
        <div class="card-header">
            <h2><?= htmlspecialchars($responseData['restaurant_name'] ?? 'Restaurant', ENT_QUOTES, 'UTF-8') ?></h2>
            <span class="pill-badge status-pill--success"><?= htmlspecialchars(strtoupper($responseData['status'] ?? 'PENDING'), ENT_QUOTES, 'UTF-8') ?></span>
        </div>

        <div class="grid-stats">
            <div class="stat-card">
                <span class="stat-label">Party Size</span>
                <span class="stat-number"><?= (int) ($responseData['party_size'] ?? 1) ?> Guests</span>
            </div>
            <div class="stat-card">
                <span class="stat-label">Date &amp; Time (PHT)</span>
                <span class="stat-number"><?= htmlspecialchars(eims_format_pht_utc((string) ($responseData['start_at_utc'] ?? '')), ENT_QUOTES, 'UTF-8') ?></span>
            </div>
            <div class="stat-card">
                <span class="stat-label">Booking Reference</span>
                <code class="stat-number booking-ref"><?= htmlspecialchars($responseData['id'] ?? '', ENT_QUOTES, 'UTF-8') ?></code>
            </div>
            <div class="stat-card">
                <span class="stat-label">Email</span>
                <span class="stat-number"><?= htmlspecialchars($responseData['customer_email'] ?? '', ENT_QUOTES, 'UTF-8') ?></span>
            </div>
        </div>

        <?php if (!empty($responseData['notes'])): ?>
            <p><strong>Notes / Requests:</strong> <?= htmlspecialchars($responseData['notes'], ENT_QUOTES, 'UTF-8') ?></p>
        <?php endif; ?>

        <?php if (in_array(strtolower((string) ($responseData['status'] ?? '')), ['pending', 'confirmed'], true)): ?>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/bookings/' . urlencode((string) $responseData['id']) . '/confirm'), ENT_QUOTES, 'UTF-8') ?>" class="inline-form">
                <?= \App\Core\Session::csrfField() ?>
                <button type="submit" class="btn secondary">Confirm via email link</button>
            </form>
        <?php endif; ?>

        <div class="action-group">
            <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Browse Restaurants</a>
            <?php if (in_array(strtolower((string) ($responseData['status'] ?? '')), ['pending', 'confirmed'], true)): ?>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/bookings/' . urlencode($responseData['id']) . '/cancel'), ENT_QUOTES, 'UTF-8') ?>" class="cancel-form" data-confirm="Are you sure you want to cancel this reservation?">
                <?= \App\Core\Session::csrfField() ?>
                <div class="formgroup">
                    <label for="cancel-email">Email used for this booking</label>
                    <input type="email" id="cancel-email" name="email" required class="form-control" autocomplete="email" placeholder="guest@example.com" value="<?= htmlspecialchars((string) ($responseData['customer_email'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
                </div>
                <button type="submit" class="btn-danger-outline">Cancel Reservation</button>
            </form>
            <?php endif; ?>
        </div>
    </section>
</section>
</div>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
