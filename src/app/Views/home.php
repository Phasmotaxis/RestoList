<?php

declare(strict_types=1);

use App\Core\Request;

$title = 'Panlasang Pinoy | Reserve a table tonight';
$seo = [
    'title' => $title,
    'description' => 'Browse independent restaurants across the Philippines, see open time slots, and reserve a table in under a minute.',
];
require_once __DIR__ . '/partials/restaurant_helpers.php';
require_once __DIR__ . '/layouts/header.php';

$featuredVenues = is_array($featuredVenues ?? null) ? $featuredVenues : [];
$guestReviews = is_array($guestReviews ?? null) ? $guestReviews : [];
$maintenanceMode = (bool) ($maintenanceMode ?? false);
$today = (new \DateTimeImmutable('now', eims_tz_pht()))->format('Y-m-d');
?>
<div class="page-shell">
    <?php if ($maintenanceMode): ?>
        <div class="alert alert-warning" role="status">Online reservations are paused for scheduled maintenance. Browsing stays open; new bookings resume shortly.</div>
    <?php endif; ?>
    <section class="home-hero">
        <div>
            <p class="small muted mono">TABLES ACROSS THE CITY</p>
            <h1>Find an open table without the phone tag.</h1>
            <p>Compare kitchens by neighborhood, check real-time table availability, and lock in your seating window in two minutes.</p>
            <form class="quick-book" method="GET" action="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">
                <div class="field">
                    <label for="home-q">Cuisine, venue, or city</label>
                    <input id="home-q" type="search" name="q" placeholder="Steakhouse, Makati, ramen">
                </div>
                <div class="field">
                    <label for="home-date">Date</label>
                    <input id="home-date" type="date" name="date" value="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>">
                </div>
                <div class="field">
                    <label for="home-party">Party</label>
                    <input id="home-party" type="number" name="party_size" min="1" max="20" value="2">
                </div>
                <button type="submit" class="btn">Find tables</button>
            </form>
        </div>
        <div class="hero-art">
            <img src="<?= htmlspecialchars(Request::url('/assets/images/banner.svg'), ENT_QUOTES, 'UTF-8') ?>" alt="Editorial layout of a table setting and reservation card" width="1280" height="640">
        </div>
    </section>

    <section class="section" aria-labelledby="featured-title">
        <div class="section-head">
            <div>
                <h2 id="featured-title">Venues with open tables</h2>
                <p class="muted">Handpicked dining rooms, counters, and courtyards across Metro Manila, Cebu, and Iloilo.</p>
            </div>
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">View all venues</a>
        </div>
        <?php if ($featuredVenues === []): ?>
            <div class="empty-state">No venues are listed yet. Check back soon.</div>
        <?php else: ?>
            <div class="card-grid">
                <?php foreach ($featuredVenues as $venue): ?>
                    <?php $cover = eims_restaurant_cover($venue); $slug = (string) ($venue['subdomain'] ?: $venue['id']); ?>
                    <article class="card venue-card">
                        <img class="cover" src="<?= htmlspecialchars(Request::url($cover), ENT_QUOTES, 'UTF-8') ?>" alt="">
                        <div class="venue-card-body">
                            <div class="venue-meta">
                                <span class="pill pill-neutral"><?= htmlspecialchars((string) ($venue['cuisine'] ?? 'Dining'), ENT_QUOTES, 'UTF-8') ?></span>
                                <span class="mono"><?= htmlspecialchars(eims_price_tier($venue), ENT_QUOTES, 'UTF-8') ?></span>
                            </div>
                            <h3><?= htmlspecialchars((string) $venue['name'], ENT_QUOTES, 'UTF-8') ?></h3>
                            <p class="muted small"><?= htmlspecialchars((string) ($venue['location'] ?? ''), ENT_QUOTES, 'UTF-8') ?></p>
                            <p class="small"><?= htmlspecialchars((string) ($venue['bio'] ?? ''), ENT_QUOTES, 'UTF-8') ?></p>
                            <div class="venue-meta small">
                                <?php if ((float) ($venue['average_rating'] ?? 0) > 0): ?>
                                    <span class="review-stars" aria-label="<?= htmlspecialchars((string) $venue['average_rating'], ENT_QUOTES, 'UTF-8') ?> out of 5"><?= eims_star_rating((float) $venue['average_rating']) ?></span>
                                    <span class="mono"><?= htmlspecialchars((string) $venue['average_rating'], ENT_QUOTES, 'UTF-8') ?> (<?= (int) $venue['review_count'] ?>)</span>
                                <?php else: ?>
                                    <span>New venue</span>
                                <?php endif; ?>
                            </div>
                            <div class="card-actions">
                                <a class="btn btn-sm" href="<?= htmlspecialchars(Request::url('/restaurants/' . rawurlencode($slug)), ENT_QUOTES, 'UTF-8') ?>">View tables</a>
                            </div>
                        </div>
                    </article>
                <?php endforeach; ?>
            </div>
        <?php endif; ?>
    </section>

    <section class="section" aria-labelledby="reviews-title">
        <div class="section-head">
            <div>
                <h2 id="reviews-title">Recent guest notes</h2>
                <p class="muted">Verified comments from diners who booked through the platform.</p>
            </div>
        </div>
        <?php if ($guestReviews === []): ?>
            <div class="empty-state">No guest reviews published yet.</div>
        <?php else: ?>
            <div class="card-grid">
                <?php foreach ($guestReviews as $review): ?>
                    <blockquote class="review-card">
                        <div class="review-stars" aria-label="<?= (int) $review['rating'] ?> out of 5 stars"><?= eims_star_rating((float) $review['rating']) ?></div>
                        <p><?= htmlspecialchars((string) $review['comment'], ENT_QUOTES, 'UTF-8') ?></p>
                        <footer class="small muted"><?= htmlspecialchars((string) $review['venue_name'], ENT_QUOTES, 'UTF-8') ?> · <time class="mono"><?= htmlspecialchars(eims_format_pht_utc((string) $review['created_at']), ENT_QUOTES, 'UTF-8') ?></time></footer>
                    </blockquote>
                <?php endforeach; ?>
            </div>
        <?php endif; ?>
    </section>
</div>
<?php require_once __DIR__ . '/layouts/footer.php'; ?>
