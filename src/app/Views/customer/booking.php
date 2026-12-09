<?php
declare(strict_types=1);

$title = $title ?? 'Reserve a Table - Customer Portal';

$bookingRestaurantId = (string) ($_GET['restaurant_id'] ?? $restaurant['id'] ?? '');
$bookingRestaurantName = (string) ($restaurant['name'] ?? '');

require_once __DIR__ . '/../layouts/header.php';
?>
<div class="reference-page">
<h1 class="visually-hidden"><?= $bookingRestaurantName !== '' ? htmlspecialchars($bookingRestaurantName, ENT_QUOTES, 'UTF-8') : 'Reserve a Table' ?></h1>
<section class="ref-discover">
    <div class="ref-section-head">
        <div>
            <div class="ref-kicker dark">Reserve</div>
            <h2><?= $bookingRestaurantName !== '' ? htmlspecialchars($bookingRestaurantName, ENT_QUOTES, 'UTF-8') : 'Reserve a Table' ?></h2>
            <p>Real-time table reservation with instant atomic confirmation. Times are snapped to 15-minute intervals (UTC).</p>
        </div>
    </div>

    <section class="card">
        <?php require __DIR__ . '/../partials/booking_form.php'; ?>
    </section>
</section>
</div>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
