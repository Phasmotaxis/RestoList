<?php
declare(strict_types=1);

$title = $title ?? 'Reserve a Table - Customer Portal';

$bookingRestaurantId = (string) ($_GET['restaurant_id'] ?? $restaurant['id'] ?? '');
$bookingRestaurantName = (string) ($restaurant['name'] ?? '');

require_once __DIR__ . '/../partials/restaurant_helpers.php';

$bookingCover = '';
$bookingBio = '';
if (is_array($restaurant) && $restaurant !== []) {
    $bookingCover = eims_restaurant_cover($restaurant);
    $bookingBio = trim((string) ($restaurant['bio'] ?? ''));
}
$bookingHeroText = $bookingBio !== ''
    ? $bookingBio
    : 'Real-time table reservation with instant atomic confirmation. Times are shown in Philippine time and snapped to 15-minute intervals.';

require_once __DIR__ . '/../layouts/header.php';
?>
<div class="reference-page">
<h1 class="visually-hidden"><?= $bookingRestaurantName !== '' ? htmlspecialchars($bookingRestaurantName, ENT_QUOTES, 'UTF-8') : 'Reserve a Table' ?></h1>
<section class="ref-discover">
    <?php if ($bookingCover !== ''): ?>
    <div class="booking-hero">
        <img class="booking-hero-bg" src="<?= htmlspecialchars($bookingCover, ENT_QUOTES, 'UTF-8') ?>" alt="">
        <div class="booking-hero-overlay">
            <div class="ref-kicker">Reserve</div>
            <h2>Reserve <?= htmlspecialchars($bookingRestaurantName, ENT_QUOTES, 'UTF-8') ?></h2>
            <p><?= htmlspecialchars($bookingHeroText, ENT_QUOTES, 'UTF-8') ?></p>
        </div>
    </div>
    <?php else: ?>
    <div class="ref-section-head">
        <div>
            <div class="ref-kicker dark">Reserve</div>
            <h2>Reserve a Table</h2>
            <p>Real-time table reservation with instant atomic confirmation. Times are shown in Philippine time and snapped to 15-minute intervals.</p>
        </div>
    </div>
    <?php endif; ?>

    <section class="card">
        <?php require __DIR__ . '/../partials/booking_form.php'; ?>
    </section>
</section>
</div>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
