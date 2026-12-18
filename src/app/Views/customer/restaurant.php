<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

$venue = is_array($restaurantData ?? null) ? $restaurantData : [];
$cover = $coverPath ?? eims_restaurant_cover($venue);
$slug = (string) (($venue['subdomain'] ?? '') !== '' ? $venue['subdomain'] : ($venue['id'] ?? ''));
$venueName = (string) ($venue['name'] ?? $restaurantName ?? 'Venue');
$maintenance = (bool) ($venue['maintenance_mode'] ?? false);
$menu = is_array($venue['menu_preview'] ?? null) ? $venue['menu_preview'] : [];
$tables = is_array($venue['tables'] ?? null) ? $venue['tables'] : [];
$reviews = is_array($venue['reviews'] ?? null) ? $venue['reviews'] : [];
$today = (new \DateTimeImmutable('now', eims_tz_pht()))->format('Y-m-d');
$getStr = static fn(string $key, string $default = ''): string => is_scalar($_GET[$key] ?? null) ? trim((string) $_GET[$key]) : $default;
$selDate = $getStr('date', $today);
if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $selDate)) {
    $selDate = $today;
}
$selTime = $getStr('time', '19:00');
if (!preg_match('/^(\d{2}):(\d{2})$/', $selTime, $timeMatch)) {
    $selTime = '19:00';
    $timeMatch = ['19', '00'];
}
$venuePartyMin = max(1, (int) ($venue['min_party_size'] ?? 1));
$venuePartyMax = max($venuePartyMin, (int) ($venue['max_party_size'] ?? 20));
$selParty = (string) max($venuePartyMin, min($venuePartyMax, (int) $getStr('party_size', (string) max(1, (int) ($venue['min_party_size'] ?? 2)))));
$selHour = max(9, min(22, (int) $timeMatch[1]));
$selMinute = (int) (floor((int) $timeMatch[2] / 15) * 15);
$selTime = sprintf('%02d:%02d', $selHour, $selMinute);
$selDateLabel = (new \DateTimeImmutable($selDate . ' 00:00:00'))->format('D, M j, Y');
$selTimeLabel = (($selHour % 12 === 0 ? 12 : $selHour % 12) . ':' . sprintf('%02d', $selMinute) . ' ' . ($selHour < 12 ? 'AM' : 'PM'));
$groupedMenu = [];
foreach ($menu as $item) {
    $cat = trim((string) ($item['category'] ?? '')) ?: 'Menu';
    $groupedMenu[$cat][] = $item;
}
ksort($groupedMenu);
$blocking = ['occupied', 'seated', 'cleaning', 'turnaround', 'unavailable', 'maintenance'];
?>
<div class="page-shell">
    <?php if ($maintenance): ?>
        <div class="alert alert-warning" role="status">Online reservations are paused for scheduled maintenance. You can browse the menu and check back shortly.</div>
    <?php endif; ?>
    <div class="venue-hero">
        <div>
            <div class="venue-meta">
                <span class="pill pill-neutral"><?= htmlspecialchars((string) ($venue['cuisine'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                <span class="mono"><?= htmlspecialchars(eims_price_tier($venue), ENT_QUOTES, 'UTF-8') ?></span>
                <span><?= htmlspecialchars((string) ($venue['location'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
            </div>
            <h1><?= htmlspecialchars($venueName, ENT_QUOTES, 'UTF-8') ?></h1>
            <p><?= htmlspecialchars((string) ($venue['bio'] ?? ''), ENT_QUOTES, 'UTF-8') ?></p>
            <dl class="kv">
                <dt>Hours</dt><dd><?= htmlspecialchars((string) ($venue['operating_hours'] ?? ''), ENT_QUOTES, 'UTF-8') ?></dd>
                <dt>Phone</dt><dd class="mono"><?= htmlspecialchars((string) ($venue['phone'] ?? ''), ENT_QUOTES, 'UTF-8') ?></dd>
                <dt>Parking</dt><dd><?= htmlspecialchars((string) ($venue['parking'] ?? ''), ENT_QUOTES, 'UTF-8') ?></dd>
                <dt>Party bounds</dt><dd class="mono"><?= (int) ($venue['min_party_size'] ?? 1) ?>–<?= (int) ($venue['max_party_size'] ?? 20) ?> guests</dd>
                <dt>Rating</dt>
                <dd>
                    <?php if ((float) ($venue['average_rating'] ?? 0) > 0): ?>
                        <span class="review-stars" aria-label="<?= htmlspecialchars((string) $venue['average_rating'], ENT_QUOTES, 'UTF-8') ?> out of 5"><?= eims_star_rating((float) $venue['average_rating']) ?></span>
                        <span class="mono"><?= htmlspecialchars((string) $venue['average_rating'], ENT_QUOTES, 'UTF-8') ?> (<?= (int) ($venue['review_count'] ?? 0) ?>)</span>
                    <?php else: ?>
                        <span class="muted">New venue</span>
                    <?php endif; ?>
                </dd>
            </dl>
            <div class="topbar-actions">
                <a class="btn" href="#reserve-panel" data-tab-open="reserve">Reserve a table</a>
                <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/waitlist/' . rawurlencode($slug) . '/join'), ENT_QUOTES, 'UTF-8') ?>">Join waitlist</a>
            </div>
        </div>
        <img class="cover" src="<?= htmlspecialchars(Request::url($cover), ENT_QUOTES, 'UTF-8') ?>" alt="">
    </div>

    <div data-tab-group>
        <div class="tabs" role="tablist" aria-label="Venue sections">
            <button type="button" class="tab-btn" role="tab" aria-selected="true" data-tab="overview">Overview &amp; Menu</button>
            <button type="button" class="tab-btn" role="tab" aria-selected="false" data-tab="reserve">Reserve a Table</button>
            <button type="button" class="tab-btn" role="tab" aria-selected="false" data-tab="reviews">Reviews &amp; Waitlist</button>
        </div>

        <section class="tab-panel" data-tab-panel="overview" role="tabpanel">
            <h2>Menu</h2>
            <?php if ($groupedMenu === []): ?>
                <div class="empty-state">Menu items are being updated.</div>
            <?php else: ?>
                <?php foreach ($groupedMenu as $category => $items): ?>
                    <h3 class="menu-category-title"><?= htmlspecialchars((string) $category, ENT_QUOTES, 'UTF-8') ?></h3>
                    <div class="menu-grid">
                        <?php foreach ($items as $item): ?>
                            <article class="menu-item">
                                <div class="item-head">
                                    <h4><?= htmlspecialchars((string) $item['name'], ENT_QUOTES, 'UTF-8') ?></h4>
                                    <span class="price"><?= htmlspecialchars(eims_format_centavos($item['price_centavos'] ?? 0), ENT_QUOTES, 'UTF-8') ?></span>
                                </div>
                                <p class="small muted"><?= htmlspecialchars((string) ($item['description'] ?? ''), ENT_QUOTES, 'UTF-8') ?></p>
                                <div class="venue-meta small">
                                    <?php foreach (array_filter(array_map('trim', explode(',', (string) ($item['dietary_tags'] ?? '')))) as $tag): ?>
                                        <span class="pill pill-available"><?= htmlspecialchars($tag, ENT_QUOTES, 'UTF-8') ?></span>
                                    <?php endforeach; ?>
                                    <?php if (!empty($item['allergen_tags'])): ?>
                                        <span class="muted">Allergens: <?= htmlspecialchars((string) $item['allergen_tags'], ENT_QUOTES, 'UTF-8') ?></span>
                                    <?php endif; ?>
                                </div>
                            </article>
                        <?php endforeach; ?>
                    </div>
                <?php endforeach; ?>
            <?php endif; ?>
        </section>

        <section class="tab-panel" id="reserve-panel" data-tab-panel="reserve" role="tabpanel" hidden>
            <div class="workbench">
                <div class="panel">
                    <div class="panel-head"><h2>Select a table</h2></div>
                    <p class="small muted">Tables marked unavailable are currently occupied, cleaning, or out of service.</p>
                    <div class="table-selector" data-table-selector>
                        <?php foreach ($tables as $tbl): ?>
                            <?php
                            $status = strtolower((string) ($tbl['status'] ?? 'available'));
                            $isFree = !in_array($status, $blocking, true);
                            $tid = (string) $tbl['id'];
                            $cap = (int) $tbl['capacity'];
                            ?>
                            <div class="table-option">
                                <input type="radio" name="table_ids[]" id="tbl-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>" value="<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>" data-capacity="<?= $cap ?>" form="booking-form"<?= $isFree ? '' : ' disabled' ?>>
                                <label for="tbl-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>">
                                    <span class="mono"><?= htmlspecialchars((string) $tbl['label'], ENT_QUOTES, 'UTF-8') ?></span> · seats <?= $cap ?>
                                    <br><span class="small muted"><?= htmlspecialchars((string) ($tbl['zone_name'] ?? 'Dining room'), ENT_QUOTES, 'UTF-8') ?></span>
                                    <br><span class="pill pill-<?= eims_status_class($status) ?>"><?= htmlspecialchars(ucfirst($status), ENT_QUOTES, 'UTF-8') ?></span>
                                </label>
                            </div>
                        <?php endforeach; ?>
                    </div>
                    <p class="small muted">Optional: leave all tables unselected and we will assign the best fit automatically.</p>
                </div>
                <div class="panel">
                    <div class="panel-head"><h2>Reservation details</h2></div>
                    <form id="booking-form" method="POST" action="<?= htmlspecialchars(Request::url('/bookings'), ENT_QUOTES, 'UTF-8') ?>" data-booking-form>
                        <?= Session::csrfField() ?>
                        <input type="hidden" name="restaurant_id" value="<?= htmlspecialchars((string) ($venue['id'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
                        <div class="field">
                            <label for="b-email">Email address</label>
                            <input id="b-email" type="email" name="customer_email" required autocomplete="email" placeholder="you@example.com">
                        </div>
                        <div class="field-row">
                            <div class="field">
                                <label for="b-name">Guest name</label>
                                <input id="b-name" type="text" name="customer_name" maxlength="200" autocomplete="name">
                            </div>
                            <div class="field">
                                <label for="b-phone">Phone</label>
                                <input id="b-phone" type="tel" name="customer_phone" maxlength="50" autocomplete="tel">
                            </div>
                        </div>
                        <div class="field-row">
                            <div class="field">
                                <label for="b-party-display">Party size</label>
                                <button type="button" id="b-party-display" class="booking-time-display booking-field-trigger" data-party-display data-party-picker-open data-party-one="guest" data-party-many="guests"><?= htmlspecialchars($selParty, ENT_QUOTES, 'UTF-8') ?> <?= (int) $selParty === 1 ? 'guest' : 'guests' ?></button>
                                <input type="hidden" id="b-party" name="party_size" value="<?= htmlspecialchars($selParty, ENT_QUOTES, 'UTF-8') ?>" data-party-size>
                                <noscript>
                                    <input type="number" name="party_size" min="<?= $venuePartyMin ?>" max="<?= $venuePartyMax ?>" value="<?= htmlspecialchars($selParty, ENT_QUOTES, 'UTF-8') ?>" aria-label="Party size" required>
                                </noscript>
                            </div>
                            <div class="field">
                                <label for="b-date-display">Date</label>
                                <button type="button" id="b-date-display" class="booking-time-display booking-field-trigger" data-date-display data-date-picker-open><?= htmlspecialchars($selDateLabel, ENT_QUOTES, 'UTF-8') ?></button>
                                <input type="hidden" id="b-date" name="date" value="<?= htmlspecialchars($selDate, ENT_QUOTES, 'UTF-8') ?>" data-book-date data-min-date="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>">
                                <noscript>
                                    <input type="date" name="date" value="<?= htmlspecialchars($selDate, ENT_QUOTES, 'UTF-8') ?>" min="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>" aria-label="Date" required>
                                </noscript>
                            </div>
                            <div class="field">
                                <label for="b-time-display">Time (PHT)</label>
                                <button type="button" id="b-time-display" class="booking-time-display booking-field-trigger" data-time-display data-time-picker-open><?= htmlspecialchars($selTimeLabel, ENT_QUOTES, 'UTF-8') ?></button>
                                <input type="hidden" id="b-time" name="time" value="<?= htmlspecialchars($selTime, ENT_QUOTES, 'UTF-8') ?>" data-book-time>
                                <noscript>
                                    <input type="time" name="time" step="900" value="<?= htmlspecialchars($selTime, ENT_QUOTES, 'UTF-8') ?>" aria-label="Time (PHT)" required>
                                </noscript>
                            </div>
                        </div>
                        <div class="field">
                            <label for="b-notes">Notes for the team</label>
                            <textarea id="b-notes" name="notes" maxlength="2000" placeholder="Allergies, celebration, seating preference"></textarea>
                        </div>
                        <div id="booking-errors" class="form-error" role="alert" hidden></div>
                        <button type="submit" class="btn btn-block"<?= $maintenance ? ' disabled' : '' ?>>Request reservation</button>
                    </form>
                </div>
            </div>
        </section>

        <section class="tab-panel" id="reviews" data-tab-panel="reviews" role="tabpanel" hidden>
            <div class="workbench">
                <div>
                    <h2>Guest reviews</h2>
                    <?php if ($reviews === []): ?>
                        <div class="empty-state">No published reviews yet.</div>
                    <?php else: ?>
                        <div class="card-grid">
                            <?php foreach ($reviews as $rev): ?>
                                <article class="review-card">
                                    <div class="review-stars" aria-label="<?= (int) $rev['rating'] ?> out of 5 stars"><?= eims_star_rating((float) $rev['rating']) ?></div>
                                    <p><?= htmlspecialchars((string) $rev['comment'], ENT_QUOTES, 'UTF-8') ?></p>
                                    <?php if (!empty($rev['restaurant_response'])): ?>
                                        <div class="response-box"><strong>Venue reply:</strong> <?= htmlspecialchars((string) $rev['restaurant_response'], ENT_QUOTES, 'UTF-8') ?></div>
                                    <?php endif; ?>
                                    <footer class="small muted">
                                        <?= htmlspecialchars(trim((string) (($rev['first_name'] ?? '') . ' ' . ($rev['last_name'] ?? ''))) ?: 'Guest', ENT_QUOTES, 'UTF-8') ?>
                                        · <time class="mono"><?= htmlspecialchars(eims_format_pht_utc((string) ($rev['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></time>
                                    </footer>
                                </article>
                            <?php endforeach; ?>
                        </div>
                    <?php endif; ?>
                    <div class="panel">
                        <h3>Waitlist</h3>
                        <p class="small muted">Fully booked at your preferred hour? Join the virtual queue and track your spot live.</p>
                        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/waitlist/' . rawurlencode($slug) . '/join'), ENT_QUOTES, 'UTF-8') ?>">Join waitlist</a>
                    </div>
                </div>
                <div class="panel">
                    <h2>Write a review</h2>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/discover/' . rawurlencode((string) ($venue['id'] ?? '')) . '/reviews'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-reload="false" data-success-message="Review submitted for moderation">
                        <?= Session::csrfField() ?>
                        <div class="field">
                            <label for="rev-rating">Rating</label>
                            <select id="rev-rating" name="rating" required>
                                <?php for ($i = 5; $i >= 1; $i--): ?>
                                    <option value="<?= $i ?>"><?= str_repeat('★', $i) ?> (<?= $i ?>)</option>
                                <?php endfor; ?>
                            </select>
                        </div>
                        <div class="field">
                            <label for="rev-email">Email address</label>
                            <input id="rev-email" type="email" name="customer_email" required autocomplete="email">
                        </div>
                        <div class="field">
                            <label for="rev-reservation">Reservation reference (optional)</label>
                            <input id="rev-reservation" type="text" name="reservation_id">
                        </div>
                        <div class="field">
                            <label for="rev-comment">Your review</label>
                            <textarea id="rev-comment" name="comment" minlength="10" required></textarea>
                        </div>
                        <p class="alert alert-info hidden" data-success-notice role="status"></p>
                        <button type="submit" class="btn btn-block">Submit review</button>
                    </form>
                </div>
            </div>
        </section>
    </div>
</div>
<?php
$partyMin = $venuePartyMin;
$partyMax = $venuePartyMax;
$selectedParty = (int) $selParty;
require __DIR__ . '/../partials/party_picker_modal.php';
$hourStart = 9;
$hourEnd = 22;
$selectedHour = $selHour;
$selectedMinute = $selMinute;
require __DIR__ . '/../partials/time_picker_modal.php';
require __DIR__ . '/../partials/date_picker_modal.php';
require_once __DIR__ . '/../layouts/footer.php';
?>
