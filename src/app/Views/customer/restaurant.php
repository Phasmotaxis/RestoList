<?php
declare(strict_types=1);

$title = $title ?? 'Restaurant Details - Customer Portal';

require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

use App\Core\Request;

$rid = (string) ($restaurantData['id'] ?? '');
$rName = (string) ($restaurantData['name'] ?? 'Restaurant Details');
$cover = eims_restaurant_cover($restaurantData);
$rSlug = trim((string) ($restaurantData['subdomain'] ?? '')) !== '' ? (string) $restaurantData['subdomain'] : $rid;
$detailUrl = Request::url('/restaurants/' . rawurlencode($rSlug));
$menuUrl = Request::url('/discover/' . urlencode($rid) . '/menu');
$waitlistUrl = Request::url('/waitlist/' . urlencode($rid) . '/join');
$menuItems = is_array($restaurantData['menu_preview'] ?? null) ? $restaurantData['menu_preview'] : [];
$reviews = is_array($restaurantData['reviews'] ?? null) ? $restaurantData['reviews'] : [];

$bookingRestaurantId = $rid;
$bookingRestaurantName = $rName;
$bookingPrefill = ['party_size' => 2];

$pricePhp = static function (int $centavos): string {
    return '₱' . number_format($centavos / 100.0, 2);
};
?>
<div class="reference-page">
<section class="ref-discover">
    <div class="ref-section-head">
        <div>
            <div class="ref-kicker dark"><?= htmlspecialchars((string) ($restaurantData['cuisine'] ?? 'Filipino'), ENT_QUOTES, 'UTF-8') ?> &middot; <?= htmlspecialchars((string) ($restaurantData['location'] ?? ''), ENT_QUOTES, 'UTF-8') ?></div>
            <h1><?= htmlspecialchars($rName, ENT_QUOTES, 'UTF-8') ?></h1>
            <p>
                &#9733; <?= htmlspecialchars(number_format((float) ($restaurantData['average_rating'] ?? 0.0), 1), ENT_QUOTES, 'UTF-8') ?>
                (<?= (int) ($restaurantData['review_count'] ?? 0) ?> verified reviews)
                &middot; <?= htmlspecialchars((string) ($restaurantData['operating_hours'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
            </p>
        </div>
        <div class="ref-filters">
            <a class="ref-filter" href="#reserve">Reserve a table &#8599;</a>
            <a class="ref-filter" href="<?= htmlspecialchars($waitlistUrl, ENT_QUOTES, 'UTF-8') ?>">Join waitlist</a>
            <a class="ref-filter" href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">&larr; All restaurants</a>
        </div>
    </div>

    <div class="restaurant restaurant-hero-card">
        <div class="foodcover restaurant-hero-cover">
            <img src="<?= htmlspecialchars($cover, ENT_QUOTES, 'UTF-8') ?>" alt="<?= htmlspecialchars($rName, ENT_QUOTES, 'UTF-8') ?> cover">
        </div>
        <div class="restaurant-body">
            <div class="meta">
                <span>&#128222; <?= htmlspecialchars((string) ($restaurantData['phone'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                <span>&#128663; <?= htmlspecialchars((string) ($restaurantData['parking'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                <span>&#127860; <?= htmlspecialchars((string) ($restaurantData['operating_hours'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
            </div>
            <?php $rBio = trim((string) ($restaurantData['bio'] ?? '')); ?>
            <?php if ($rBio !== ''): ?>
                <p class="restaurant-bio"><?= htmlspecialchars($rBio, ENT_QUOTES, 'UTF-8') ?></p>
            <?php endif; ?>
        </div>
    </div>

    <section class="card u-mt-15" id="menu">
        <div class="card-header">
            <h3>Digital Menu</h3>
            <span class="pill-badge status-pill--success">Live 86-list sync</span>
        </div>
        <p class="subtitle">Real-time menu synchronized with kitchen inventory. Items marked 86 are sold out right now.</p>

        <div class="digital-menu-list" id="digital-menu-list" data-menu-url="<?= htmlspecialchars($menuUrl, ENT_QUOTES, 'UTF-8') ?>">
            <?php if (empty($menuItems)): ?>
                <p class="subtitle">No menu items listed yet.</p>
            <?php else: ?>
                <?php foreach ($menuItems as $index => $item): ?>
                    <article class="digital-menu-item">
                        <div class="digital-menu-number"><?= str_pad((string) ($index + 1), 2, '0', STR_PAD_LEFT) ?></div>
                        <div class="digital-menu-copy">
                            <h4><?= htmlspecialchars((string) $item['name'], ENT_QUOTES, 'UTF-8') ?></h4>
                            <?php if (!empty($item['description'])): ?>
                                <p><?= htmlspecialchars((string) $item['description'], ENT_QUOTES, 'UTF-8') ?></p>
                            <?php endif; ?>
                            <?php
                            $dietary = $item['dietary_tags'] ?? '';
                            $allergens = $item['allergen_tags'] ?? '';
                            if (is_array($dietary)) { $dietary = implode(', ', $dietary); }
                            if (is_array($allergens)) { $allergens = implode(', ', $allergens); }
                            ?>
                            <?php if ($dietary !== '' || $allergens !== ''): ?>
                                <span class="menu-availability"><?= htmlspecialchars(trim((string) $dietary . ($allergens !== '' ? ' · contains ' . $allergens : '')), ENT_QUOTES, 'UTF-8') ?></span>
                            <?php endif; ?>
                            <span class="menu-availability">&#9679; Available</span>
                        </div>
                        <strong class="digital-menu-price"><?= $pricePhp((int) $item['price_centavos']) ?></strong>
                    </article>
                <?php endforeach; ?>
            <?php endif; ?>
        </div>
        <p class="availability-note" id="menu-sync-note" hidden></p>
    </section>

    <section class="card u-mt-15" id="reserve">
        <div class="card-header">
            <h3>Reserve your table</h3>
            <span class="pill-badge status-pill--accent">Instant confirmation</span>
        </div>
        <p class="subtitle">Pick a date and party size — live 15-minute slot availability is checked against the floor plan before you confirm.</p>
        <?php require __DIR__ . '/../partials/booking_form.php'; ?>
    </section>

    <section class="card u-mt-15" id="reviews">
        <div class="card-header">
            <h3>Guest Reviews</h3>
            <span class="rating-bar"><?= htmlspecialchars(number_format((float) ($restaurantData['average_rating'] ?? 0.0), 1), ENT_QUOTES, 'UTF-8') ?> &#9733; average</span>
        </div>
        <?php if (empty($reviews)): ?>
            <p class="subtitle">No reviews yet. Be the first to share your dining experience!</p>
        <?php else: ?>
            <div class="ref-review-grid">
                <?php foreach (array_slice($reviews, 0, 6) as $rev): ?>
                    <article class="ref-review-card">
                        <div class="ref-review-stars" aria-label="<?= (int) $rev['rating'] ?> out of 5 stars"><?= eims_star_rating((float) $rev['rating']) ?></div>
                        <p class="ref-review-comment">&ldquo;<?= htmlspecialchars((string) ($rev['comment'] ?? ''), ENT_QUOTES, 'UTF-8') ?>&rdquo;</p>
                        <div class="ref-review-meta">
                            <strong><?= htmlspecialchars((string) ($rev['first_name'] ?? 'Verified Diner'), ENT_QUOTES, 'UTF-8') ?></strong>
                            <span><?= htmlspecialchars(eims_format_pht_utc((string) ($rev['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></span>
                        </div>
                        <?php if (!empty($rev['restaurant_response'])): ?>
                            <div class="restaurant-response">
                                <strong>Response from Management:</strong>
                                <p><?= htmlspecialchars((string) $rev['restaurant_response'], ENT_QUOTES, 'UTF-8') ?></p>
                            </div>
                        <?php endif; ?>
                    </article>
                <?php endforeach; ?>
            </div>
        <?php endif; ?>

        <hr>

        <div class="review-form-card">
            <h4>Write a review</h4>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/reviews'), ENT_QUOTES, 'UTF-8') ?>" class="review-form">
                <?= \App\Core\Session::csrfField() ?>
                <input type="hidden" name="org_id" value="<?= htmlspecialchars($rid, ENT_QUOTES, 'UTF-8') ?>">
                <div class="formgrid">
                    <div class="formgroup">
                        <label for="rev-email">Your email (required)</label>
                        <input type="email" id="rev-email" name="customer_email" required class="form-control" placeholder="guest@example.com">
                    </div>
                    <div class="formgroup">
                        <label for="rev-rating">Rating</label>
                        <select id="rev-rating" name="rating" required class="form-control">
                            <option value="5">5 - Exceptional</option>
                            <option value="4">4 - Very Good</option>
                            <option value="3">3 - Satisfactory</option>
                            <option value="2">2 - Fair</option>
                            <option value="1">1 - Poor</option>
                        </select>
                    </div>
                </div>
                <div class="formgroup formgroup--full">
                    <label for="rev-comment">Review comments (minimum 10 characters)</label>
                    <textarea id="rev-comment" name="comment" required minlength="10" rows="3" class="form-control" placeholder="Share your dining experience..."></textarea>
                </div>
                <button type="submit" class="btn-primary">Submit Review</button>
            </form>
        </div>
    </section>
</section>
</div>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
