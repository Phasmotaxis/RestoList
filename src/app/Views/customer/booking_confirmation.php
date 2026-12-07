<?php
$title = $title ?? 'Reservation Confirmed - Customer Portal';
require_once __DIR__ . '/../layouts/header.php';
?>
<section class="card">
    <div class="card-header">
        <h2>Reservation Details</h2>
        <span class="pill-badge status-pill--success"><?= htmlspecialchars(strtoupper($responseData['status'] ?? 'CONFIRMED'), ENT_QUOTES, 'UTF-8') ?></span>
    </div>

    <p class="subtitle">Thank you for dining with us! Your reservation is securely held in our system.</p>

    <div class="grid-stats">
        <div class="stat-card">
            <span class="stat-label">Restaurant</span>
            <span class="stat-number"><?= htmlspecialchars($responseData['restaurant_name'] ?? 'Restaurant', ENT_QUOTES, 'UTF-8') ?></span>
        </div>
        <div class="stat-card">
            <span class="stat-label">Party Size</span>
            <span class="stat-number"><?= (int) ($responseData['party_size'] ?? 1) ?> Guests</span>
        </div>
        <div class="stat-card">
            <span class="stat-label">Date &amp; Time (UTC)</span>
            <span class="stat-number"><?= htmlspecialchars($responseData['start_at_utc'] ?? '', ENT_QUOTES, 'UTF-8') ?></span>
        </div>
        <div class="stat-card">
            <span class="stat-label">Booking Reference</span>
            <code class="stat-number"><?= htmlspecialchars($responseData['id'] ?? '', ENT_QUOTES, 'UTF-8') ?></code>
        </div>
    </div>

    <?php if (!empty($responseData['notes'])): ?>
        <p><strong>Notes / Requests:</strong> <?= htmlspecialchars($responseData['notes'], ENT_QUOTES, 'UTF-8') ?></p>
    <?php endif; ?>

    <div class="action-group">
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/discover'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Return to Discovery</a>
        <form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/bookings/' . urlencode($responseData['id']) . '/cancel'), ENT_QUOTES, 'UTF-8') ?>" onsubmit="return confirm('Are you sure you want to cancel this reservation?');" class="inline-form">
            <?= \App\Core\Session::csrfField() ?>
            <button type="submit" class="btn-danger-outline">Cancel Reservation</button>
        </form>
    </div>
</section>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
