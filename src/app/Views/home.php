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
$heroParty = 2;
$heroTime = '19:00';
[$heroHour, $heroMinute] = array_map('intval', explode(':', $heroTime));
$heroTimeLabel = (($heroHour % 12 === 0 ? 12 : $heroHour % 12) . ':' . sprintf('%02d', $heroMinute) . ' ' . ($heroHour < 12 ? 'AM' : 'PM'));
$heroDateLabel = (new \DateTimeImmutable($today . ' 00:00:00'))->format('D, M j, Y');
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
            <form class="quick-book" id="hero-widget" method="GET" action="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">
                <div class="field">
                    <label for="home-q">Cuisine, venue, or city</label>
                    <input id="home-q" type="search" name="q" placeholder="Steakhouse, Makati, ramen">
                </div>
                <div class="field">
                    <label for="hero-guests-display">Party size</label>
                    <button type="button" id="hero-guests-display" class="booking-time-display booking-field-trigger" data-party-display data-party-picker-open data-party-one="Person" data-party-many="People"><?= $heroParty ?> People</button>
                    <input type="hidden" id="hero-guests" name="party_size" value="<?= $heroParty ?>" data-party-size>
                    <noscript>
                        <input type="number" name="party_size" min="1" max="20" value="<?= $heroParty ?>" aria-label="Party size">
                    </noscript>
                </div>
                <div class="field">
                    <label for="hero-date-display">Date</label>
                    <button type="button" id="hero-date-display" class="booking-time-display booking-field-trigger" data-date-display data-date-picker-open><?= htmlspecialchars($heroDateLabel, ENT_QUOTES, 'UTF-8') ?></button>
                    <input type="hidden" id="hero-date" name="date" value="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>" data-book-date data-min-date="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>">
                    <noscript>
                        <input type="date" name="date" value="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>" min="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>" aria-label="Date">
                    </noscript>
                </div>
                <div class="field">
                    <label for="hero-time-display">Time</label>
                    <button type="button" id="hero-time-display" class="booking-time-display booking-field-trigger" data-time-display data-time-picker-open><?= htmlspecialchars($heroTimeLabel, ENT_QUOTES, 'UTF-8') ?></button>
                    <input type="hidden" id="hero-time" name="time" value="<?= htmlspecialchars($heroTime, ENT_QUOTES, 'UTF-8') ?>" data-book-time>
                    <noscript>
                        <input type="time" name="time" value="<?= htmlspecialchars($heroTime, ENT_QUOTES, 'UTF-8') ?>" step="900" aria-label="Time">
                    </noscript>
                </div>
                <button type="submit" class="btn">Find tables</button>
            </form>
        </div>
        <div class="hero-art hero-gallery" aria-label="Filipino dishes">
            <img src="<?= htmlspecialchars(Request::url('/assets/images/adobo.jpg'), ENT_QUOTES, 'UTF-8') ?>" alt="Filipino chicken adobo" width="320" height="240">
            <img src="<?= htmlspecialchars(Request::url('/assets/images/lechon.jpg'), ENT_QUOTES, 'UTF-8') ?>" alt="Crispy lechon with rice" width="320" height="240">
            <img src="<?= htmlspecialchars(Request::url('/assets/images/sisig.jpg'), ENT_QUOTES, 'UTF-8') ?>" alt="Sizzling pork sisig" width="320" height="240">
            <img src="<?= htmlspecialchars(Request::url('/assets/images/halo-halo.jpg'), ENT_QUOTES, 'UTF-8') ?>" alt="Halo-halo Filipino dessert" width="320" height="240">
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
<?php
$partyMin = 1;
$partyMax = 20;
$selectedParty = $heroParty;
require __DIR__ . '/partials/party_picker_modal.php';
$hourStart = 11;
$hourEnd = 21;
$selectedHour = $heroHour;
$selectedMinute = $heroMinute;
require __DIR__ . '/partials/time_picker_modal.php';
require __DIR__ . '/partials/date_picker_modal.php';
require_once __DIR__ . '/layouts/footer.php';
?>
