<?php
declare(strict_types=1);

$title = 'Panlasang Pinoy — Lasang Pinoy. Sarap Pinoy. Sama-sama.';

// SEO: Organization + WebSite JSON-LD emitted by partials/header.php.
$sysCfg = \App\Core\Config::get('system', []);
$sysName = (string) ($sysCfg['short_name'] ?? 'Panlasang Pinoy');
$seo = [
    'title' => $title,
    'description' => (string) ($sysCfg['description'] ?? 'Panlasang Pinoy — The taste of Filipino hospitality.'),
    'canonical' => '/',
    'type' => 'website',
    'jsonld' => [
        [
            '@context' => 'https://schema.org',
            '@type' => 'Organization',
            'name' => $sysName,
            'url' => '/',
            'logo' => (string) ($sysCfg['logo_image'] ?? '/assets/images/icons/logo.png'),
        ],
        [
            '@context' => 'https://schema.org',
            '@type' => 'WebSite',
            'name' => $sysName,
            'url' => '/',
            'potentialAction' => [
                '@type' => 'SearchAction',
                'target' => '/restaurants?q={search_term_string}',
                'query-input' => 'required name=search_term_string',
            ],
        ],
    ],
];

require_once __DIR__ . '/partials/restaurant_helpers.php';
require_once __DIR__ . '/../Core/Database.php';

use App\Core\Database;
use App\Core\Request;

/*
 * Public storefront data: top-rated active tenants and latest approved
 * reviews. Queried defensively — if the database is unreachable the page
 * still renders its editorial sections with an empty discovery grid.
 */
$featuredRestaurants = [];
$previewReviews = [];
$platformRating = 0.0;
$platformReviewCount = 0;

try {
    $pdo = Database::getConnection();

    $featStmt = $pdo->query(
        "SELECT t.id, t.name, t.subdomain,
                (SELECT COUNT(*) FROM reviews r WHERE r.org_id = t.id AND r.approved = 1) AS review_count,
                (SELECT AVG(rating) FROM reviews r WHERE r.org_id = t.id AND r.approved = 1) AS avg_rating
         FROM tenants t
         WHERE t.is_active = 1 AND (t.is_listed = 1 OR t.is_listed IS NULL)
         ORDER BY COALESCE((SELECT AVG(rating) FROM reviews r WHERE r.org_id = t.id AND r.approved = 1), 0) DESC, t.name ASC
         LIMIT 6"
    );
    $featuredRestaurants = $featStmt ? $featStmt->fetchAll() : [];

    $revStmt = $pdo->query(
        "SELECT r.rating, r.comment, r.created_at, u.first_name, t.name AS restaurant_name
         FROM reviews r
         INNER JOIN tenants t ON r.org_id = t.id
         LEFT JOIN users u ON r.customer_id = u.id
         WHERE r.approved = 1
         ORDER BY r.created_at DESC
         LIMIT 3"
    );
    $previewReviews = $revStmt ? $revStmt->fetchAll() : [];

    $aggStmt = $pdo->query(
        "SELECT COUNT(*) AS cnt, AVG(rating) AS avg_rating FROM reviews WHERE approved = 1"
    );
    $agg = $aggStmt ? $aggStmt->fetch() : null;
    if ($agg) {
        $platformReviewCount = (int) ($agg['cnt'] ?? 0);
        $platformRating = round((float) ($agg['avg_rating'] ?? 0.0), 1);
    }
} catch (\Throwable $e) {
    $featuredRestaurants = [];
    $previewReviews = [];
}

$today = date('Y-m-d');
$discoverUrl = Request::url('/restaurants');
$bookingUrl = Request::url('/restaurants');

// Hero "Find your table" widget state — mirrors the booking pickers:
// party stepper (1-10), calendar date, and hour + 15-minute window time
// (11:00-21:45). `time` submits as HH:MM, a dining preference carried to
// /restaurants alongside party_size/date/q.
$heroParty = 2;
$heroTime = '19:00';
$heroTimeParts = array_pad(explode(':', $heroTime), 2, '00');
$heroHour = (int) $heroTimeParts[0];
$heroMinute = (int) $heroTimeParts[1];
$heroH12 = $heroHour % 12 === 0 ? 12 : $heroHour % 12;
$heroTimeLabel = sprintf('%d:%02d %s', $heroH12, $heroMinute, $heroHour < 12 ? 'AM' : 'PM');
$heroDateLabel = (new \DateTimeImmutable($today . ' 00:00:00'))->format('D, M j, Y');
$heroTimeOptions = [];
for ($h = 11; $h <= 21; $h++) {
    $h12 = $h % 12 === 0 ? 12 : $h % 12;
    $suffix = $h < 12 ? 'AM' : 'PM';
    foreach ([0, 15, 30, 45] as $m) {
        $heroTimeOptions[] = [
            'value' => sprintf('%02d:%02d', $h, $m),
            'label' => sprintf('%d:%02d %s', $h12, $m, $suffix),
        ];
    }
}

require_once __DIR__ . '/layouts/header.php';
?>
<div class="reference-page">
    <section class="ref-hero">
        <div class="ref-intro">
            <div class="ref-kicker">
                <span></span> Lasang Pinoy, Sarap Pinoy <span></span>
            </div>
            <h1>A Taste of<br><em>the Philippines</em></h1>
            <p>
                Celebrate Filipino food, warm hospitality, and the dishes that bring
                <br class="desktop-break">
                family and friends together around one table.
            </p>
        </div>

        <div class="ref-gallery" aria-label="Popular Filipino dishes">
            <div class="ref-photo"><img src="/assets/images/adobo.jpg" alt="Filipino chicken adobo" loading="lazy"></div>
            <div class="ref-photo"><img src="/assets/images/lechon.jpg" alt="Crispy lechon kawali" loading="lazy"></div>
            <div class="ref-photo"><img src="/assets/images/sisig.jpg" alt="Sizzling pork sisig" loading="lazy"></div>
            <div class="ref-photo photo-d"><img src="/assets/images/halo-halo.jpg" alt="Halo-halo Filipino dessert" loading="lazy"></div>
        </div>

        <form class="ref-booking" id="reservation-widget" method="GET" action="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>">
            <div class="ref-book-fields">
                <div class="ref-field">
                    <label for="hero-guests-display">Party size</label>
                    <button type="button" id="hero-guests-display" class="booking-time-display booking-field-trigger ref-field-trigger" data-hero-party-open title="Click to pick party size"><?= $heroParty ?> <?= $heroParty === 1 ? 'Person' : 'People' ?></button>
                    <input type="hidden" id="hero-guests" name="party_size" value="<?= $heroParty ?>">
                    <noscript>
                        <select name="party_size" aria-label="Party size">
                            <?php for ($n = 1; $n <= 10; $n++): ?>
                                <option value="<?= $n ?>"<?= $n === $heroParty ? ' selected' : '' ?>><?= $n ?> <?= $n === 1 ? 'Person' : 'People' ?></option>
                            <?php endfor; ?>
                        </select>
                    </noscript>
                </div>
                <div class="ref-field">
                    <label for="hero-date-display">Date</label>
                    <button type="button" id="hero-date-display" class="booking-time-display booking-field-trigger ref-field-trigger" data-date-picker-open title="Click to pick a date"><?= htmlspecialchars($heroDateLabel, ENT_QUOTES, 'UTF-8') ?></button>
                    <input type="hidden" id="hero-date" name="date" value="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>" data-min-date="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>">
                    <noscript>
                        <input type="date" name="date" value="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>" min="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>" aria-label="Date">
                    </noscript>
                </div>
                <div class="ref-field">
                    <label for="hero-time-display">Time</label>
                    <button type="button" id="hero-time-display" class="booking-time-display booking-field-trigger ref-field-trigger" data-hero-time-open title="Click to pick a time"><?= htmlspecialchars($heroTimeLabel, ENT_QUOTES, 'UTF-8') ?></button>
                    <input type="hidden" id="hero-time" name="time" value="<?= htmlspecialchars($heroTime, ENT_QUOTES, 'UTF-8') ?>">
                    <noscript>
                        <select name="time" aria-label="Time">
                            <?php foreach ($heroTimeOptions as $opt): ?>
                                <option value="<?= htmlspecialchars($opt['value'], ENT_QUOTES, 'UTF-8') ?>"<?= $opt['value'] === $heroTime ? ' selected' : '' ?>><?= htmlspecialchars($opt['label'], ENT_QUOTES, 'UTF-8') ?></option>
                            <?php endforeach; ?>
                        </select>
                    </noscript>
                </div>
                <div class="ref-field">
                    <label for="hero-place">Find a place</label>
                    <input id="hero-place" name="q" placeholder="Restaurant or cuisine">
                </div>
            </div>
            <button type="submit" class="ref-submit">Find your table <span>&rarr;</span></button>
        </form>

        <div class="ref-trust">
            <span>&#10022; Curated restaurants</span>
            <span>&#10022; Easy online booking</span>
            <span>&#10022; Made for good moments</span>
        </div>
    </section>

    <section class="ref-about" id="about">
        <div class="ref-about-media">
            <div class="ref-about-image">
                <img src="/assets/images/filipino-dining.jpg" alt="Filipino family-style dining table" loading="lazy">
            </div>
            <?php if ($platformReviewCount > 0): ?>
            <div class="ref-rating">
                <strong><?= htmlspecialchars((string) $platformRating, ENT_QUOTES, 'UTF-8') ?> <span>&#9733;&#9733;&#9733;&#9733;&#9733;</span></strong>
                <small>LOVED BY LOCAL DINERS</small>
            </div>
            <?php endif; ?>
        </div>

        <div class="ref-about-copy">
            <div class="ref-kicker dark">Salo-Salo Starts Here</div>
            <h2>Filipino favorites.<br><em>Made for sharing.</em></h2>
            <p>
                From intimate dinners to lively celebrations, Panlasang Pinoy brings the
                city's most inviting restaurants together in one beautifully simple place —
                browse real menus, reserve a table in minutes, and skip the waitlist guesswork.
            </p>
            <a href="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>" class="ref-inline-link">
                Explore the collection <span>&#8599;</span>
            </a>
        </div>
    </section>

    <section class="ref-discover" id="discover">
        <div class="ref-section-head">
            <div>
                <div class="ref-kicker dark">Lasang Pilipino</div>
                <h2>Discover Filipino food near you.</h2>
                <p>Adobo, sinigang, inihaw, kakanin, and more — all bookable online.</p>
            </div>
            <div class="ref-filters">
                <a class="ref-filter" href="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>">View all restaurants</a>
                <a class="ref-filter ref-filter-cta" href="<?= htmlspecialchars($bookingUrl, ENT_QUOTES, 'UTF-8') ?>">Book a table &#8599;</a>
            </div>
        </div>

        <?php if (empty($featuredRestaurants)): ?>
            <div class="empty">Our restaurant partners are setting up their pages — check back soon, or browse the full directory.</div>
            <div class="action-group u-mt-1">
                <a href="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>" class="btn">Browse restaurants &rarr;</a>
            </div>
        <?php else: ?>
        <div class="ref-restaurants">
            <?php
            // Seed the set with the editorial photos already used above the fold
            // (hero collage + about band) so no cover repeats anywhere on the page.
            $usedCovers = [
                '/assets/images/adobo.jpg' => true,
                '/assets/images/lechon.jpg' => true,
                '/assets/images/sisig.jpg' => true,
                '/assets/images/halo-halo.jpg' => true,
                '/assets/images/filipino-dining.jpg' => true,
            ];
            ?>
            <?php foreach ($featuredRestaurants as $restaurant): ?>
                <?php
                $rid = (string) $restaurant['id'];
                $rName = (string) $restaurant['name'];
                $haystack = mb_strtolower($rName . ' ' . (string) ($restaurant['subdomain'] ?? ''));
                $cuisine = 'Filipino';
                if (str_contains($haystack, 'pizza') || str_contains($haystack, 'italian')) {
                    $cuisine = 'Italian';
                } elseif (str_contains($haystack, 'bistro') || str_contains($haystack, 'cafe') || str_contains($haystack, 'kape')) {
                    $cuisine = 'Cafe & Kape';
                } elseif (str_contains($haystack, 'samgyup') || str_contains($haystack, 'korean') || str_contains($haystack, 'bulgogi')) {
                    $cuisine = 'Korean Grill';
                }
                $rating = round((float) ($restaurant['avg_rating'] ?? 0.0), 1);
                $reviewCount = (int) ($restaurant['review_count'] ?? 0);
                $cover = eims_restaurant_cover($restaurant, $usedCovers);
                $rSlug = trim((string) ($restaurant['subdomain'] ?? '')) !== '' ? (string) $restaurant['subdomain'] : $rid;
                $detailUrl = Request::url('/restaurants/' . rawurlencode($rSlug));
                $bookUrl = $detailUrl . '#reserve';
                ?>
                <article class="restaurant" data-restaurant-id="<?= htmlspecialchars($rid, ENT_QUOTES, 'UTF-8') ?>" data-availability-url="<?= htmlspecialchars(Request::url('/discover/' . urlencode($rid) . '/availability'), ENT_QUOTES, 'UTF-8') ?>">
                    <a class="foodcover" href="<?= htmlspecialchars($detailUrl, ENT_QUOTES, 'UTF-8') ?>" aria-label="View <?= htmlspecialchars($rName, ENT_QUOTES, 'UTF-8') ?>">
                        <img src="<?= htmlspecialchars($cover, ENT_QUOTES, 'UTF-8') ?>" alt="<?= htmlspecialchars($rName, ENT_QUOTES, 'UTF-8') ?> cover" loading="lazy">
                        <span class="pill"><?= htmlspecialchars($cuisine, ENT_QUOTES, 'UTF-8') ?></span>
                    </a>
                    <div class="restaurant-body">
                        <div class="row">
                            <h3><a href="<?= htmlspecialchars($detailUrl, ENT_QUOTES, 'UTF-8') ?>" class="link-plain"><?= htmlspecialchars($rName, ENT_QUOTES, 'UTF-8') ?></a></h3>
                            <b>&#9733; <?= htmlspecialchars((string) $rating, ENT_QUOTES, 'UTF-8') ?></b>
                        </div>
                        <div class="muted small">Indang Cavite &middot; <?= eims_price_tier($restaurant) ?></div>
                        <div class="meta">
                            <span>&#9679; <?= $reviewCount > 0 ? (int) $reviewCount . ' verified review' . ($reviewCount === 1 ? '' : 's') : 'New to Panlasang Pinoy' ?></span>
                        </div>
                        <div class="row">
                            <span class="small muted avail-count">Checking live availability&hellip;</span>
                            <a class="btn smallbtn green-dark" href="<?= htmlspecialchars($bookUrl, ENT_QUOTES, 'UTF-8') ?>">View &amp; book</a>
                        </div>
                    </div>
                </article>
            <?php endforeach; ?>
        </div>
        <div class="action-group u-mt-15">
            <a href="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>" class="btn secondary">See all restaurants &rarr;</a>
        </div>
        <?php endif; ?>
    </section>

    <section class="ref-experience" id="experience">
        <div class="ref-kicker">Simple as masarap</div>
        <h2>Book a table.<br><em>Gather around.</em></h2>
        <div class="ref-steps">
            <article>
                <div><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/><path d="M8.5 11h5M11 8.5v5"/></svg></div>
                <h3>Discover</h3>
                <p>Explore restaurants and menus that suit your mood.</p>
            </article>
            <span class="ref-step-star" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M12 1.5l2.7 7.8 7.8 2.7-7.8 2.7L12 22.5l-2.7-7.8-7.8-2.7 7.8-2.7z"/></svg></span>
            <article>
                <div><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="16" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="m9.5 15.5 2 2 3.5-3.5"/></svg></div>
                <h3>Reserve</h3>
                <p>Choose your date, time, party size, and preferences.</p>
            </article>
            <span class="ref-step-star" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M12 1.5l2.7 7.8 7.8 2.7-7.8 2.7L12 22.5l-2.7-7.8-7.8-2.7 7.8-2.7z"/></svg></span>
            <article>
                <div><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 3.5 2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.8z"/></svg></div>
                <h3>Enjoy</h3>
                <p>Arrive, settle in, and make the moment yours.</p>
            </article>
        </div>
    </section>

    <section class="ref-reviews" id="reviews">
        <div class="ref-reviews-head">
            <div>
                <div class="ref-kicker dark">Real dining experiences</div>
                <h2>Notes from our guests.</h2>
                <p>Stories and ratings shared by diners in our community.</p>
            </div>
            <a class="ref-review-button" href="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>">Write a review <span>&#8599;</span></a>
        </div>
        <div class="ref-review-grid">
            <?php if (empty($previewReviews)): ?>
                <article class="ref-review-empty">
                    <div class="ref-review-stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
                    <h3>Be the first to share your experience.</h3>
                    <p>After dining at one of our partner restaurants, share your experience and help other guests choose where to eat.</p>
                </article>
            <?php else: ?>
                <?php foreach ($previewReviews as $review): ?>
                    <article class="ref-review-card">
                        <div class="ref-review-stars" aria-label="<?= (int) $review['rating'] ?> out of 5 stars">
                            <?= eims_star_rating((float) $review['rating']) ?>
                        </div>
                        <p class="ref-review-comment">&ldquo;<?= htmlspecialchars(mb_strimwidth((string) $review['comment'], 0, 180, '…', 'UTF-8'), ENT_QUOTES, 'UTF-8') ?>&rdquo;</p>
                        <div class="ref-review-meta">
                            <strong><?= htmlspecialchars((string) ($review['first_name'] ?? 'Verified Diner'), ENT_QUOTES, 'UTF-8') ?></strong>
                            <span><?= htmlspecialchars((string) ($review['restaurant_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                        </div>
                        <small><?= htmlspecialchars(eims_format_pht_utc((string) ($review['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></small>
                    </article>
                <?php endforeach; ?>
            <?php endif; ?>
        </div>
    </section>

</div>

<?php require_once __DIR__ . '/partials/date_picker_modal.php'; ?>

<div class="time-picker-modal party-picker-modal hidden" data-modal id="hero-party-picker-modal" role="dialog" aria-modal="true" aria-labelledby="hero-party-picker-title">
    <div class="time-picker-panel party-picker-panel">
        <div class="time-picker-head">
            <h3 id="hero-party-picker-title">Party size</h3>
            <button type="button" class="btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close party size picker">&times;</button>
        </div>
        <ul class="party-picker-list" role="listbox" aria-label="Party size">
            <?php for ($n = 1; $n <= 10; $n++): ?>
                <li><button type="button" class="party-picker-item<?= $n === $heroParty ? ' is-active' : '' ?>" data-hero-party-option="<?= $n ?>" role="option" aria-selected="<?= $n === $heroParty ? 'true' : 'false' ?>"><?= $n ?> <?= $n === 1 ? 'guest' : 'guests' ?></button></li>
            <?php endfor; ?>
        </ul>
        <div class="time-picker-foot">
            <button type="button" class="btn-primary btn-sm" data-hero-party-done>Done</button>
        </div>
    </div>
</div>

<div class="time-picker-modal hidden" data-modal id="hero-time-picker-modal" role="dialog" aria-modal="true" aria-labelledby="hero-time-picker-title">
    <div class="time-picker-panel">
        <div class="time-picker-head">
            <h3 id="hero-time-picker-title">Pick a time</h3>
            <button type="button" class="btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close time picker">&times;</button>
        </div>
        <div class="time-picker-columns">
            <div class="time-picker-col">
                <p class="time-picker-col-label">Hour</p>
                <ul class="time-picker-list" role="listbox" aria-label="Hour">
                    <?php for ($h = 11; $h <= 21; $h++): ?>
                        <li><button type="button" class="time-picker-item" data-hero-hour="<?= sprintf('%02d', $h) ?>"><?= sprintf('%d %s', ($h % 12 === 0 ? 12 : $h % 12), $h < 12 ? 'AM' : 'PM') ?></button></li>
                    <?php endfor; ?>
                </ul>
            </div>
            <div class="time-picker-col">
                <p class="time-picker-col-label">15-minute window</p>
                <ul class="time-picker-list" role="listbox" aria-label="Minute window">
                    <li><button type="button" class="time-picker-item" data-hero-minute="00">:00 <span class="time-picker-sub">(00&ndash;14 min)</span></button></li>
                    <li><button type="button" class="time-picker-item" data-hero-minute="15">:15 <span class="time-picker-sub">(15&ndash;29 min)</span></button></li>
                    <li><button type="button" class="time-picker-item" data-hero-minute="30">:30 <span class="time-picker-sub">(30&ndash;44 min)</span></button></li>
                    <li><button type="button" class="time-picker-item" data-hero-minute="45">:45 <span class="time-picker-sub">(45&ndash;59 min)</span></button></li>
                </ul>
            </div>
        </div>
        <div class="time-picker-foot">
            <button type="button" class="btn-primary btn-sm" data-hero-time-done>Done</button>
        </div>
    </div>
</div>

<?php
require_once __DIR__ . '/layouts/footer.php';
?>
