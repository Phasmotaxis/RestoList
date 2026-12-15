<?php

declare(strict_types=1);

/**
 * Shared guest reservation form (POST /bookings).
 *
 * Expected variables (all optional except where noted):
 *   $bookingRestaurantId   string  tenant id / subdomain (hidden field)
 *   $bookingRestaurantName string  display name for the heading/hint
 *   $bookingPrefill        array   optional prefill: party_size, date, time
 *
 * Diners pick Date + Party Size + Hour (09-22) + 15-minute window
 * (00/15/30/45), all in Philippine time (PHT, UTC+8). The selects submit
 * `date`, `hour`, `minute`, and `preferred_zone`; a hidden `start_at_utc`
 * field carries the canonical PHT wall instant (`YYYY-MM-DDTHH:MM`) that
 * app.js keeps in sync for API-style consumers. The server accepts either
 * the split fields or an explicit `start_at_utc`/`start_at` value.
 */

$bookingRestaurantId = (string) ($bookingRestaurantId ?? ($_GET['restaurant_id'] ?? ''));
$bookingRestaurantName = (string) ($bookingRestaurantName ?? '');
$bookingPrefill = is_array($bookingPrefill ?? null) ? $bookingPrefill : [];

// Per-tenant party size bounds (migration 013). Falls back to 1-20 when the
// restaurant is unknown (generic form) or the columns are not migrated yet.
$partyMin = 1;
$partyMax = 20;
if ($bookingRestaurantId !== '') {
    try {
        if (\App\Core\Database::columnExists('tenants', 'min_party_size') && \App\Core\Database::columnExists('tenants', 'max_party_size')) {
            $boundStmt = \App\Core\Database::getConnection()->prepare(
                'SELECT min_party_size, max_party_size FROM tenants WHERE (id = :id OR subdomain = :id)'
            );
            $boundStmt->execute([':id' => $bookingRestaurantId]);
            $bounds = $boundStmt->fetch();
            if ($bounds) {
                $partyMin = max(1, min(50, (int) $bounds['min_party_size']));
                $partyMax = max($partyMin, min(50, (int) $bounds['max_party_size']));
            }
        }
    } catch (\Throwable $e) {
        $partyMin = 1;
        $partyMax = 20;
    }
}

$phtNow = new \DateTime('now', new \DateTimeZone('Asia/Manila'));
$prefillParty = max($partyMin, min($partyMax, (int) ($bookingPrefill['party_size'] ?? $_GET['party_size'] ?? 2)));
$prefillDate = (string) ($bookingPrefill['date'] ?? $_GET['date'] ?? $phtNow->format('Y-m-d'));
if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $prefillDate)) {
    $prefillDate = $phtNow->format('Y-m-d');
}

// Default 19:00 PHT (7:00 PM); hour range mirrors the picker (09-22).
$prefillTime = (string) ($bookingPrefill['time'] ?? $_GET['time'] ?? '19:00');
if (!preg_match('/^(\d{2}):(\d{2})$/', $prefillTime, $tm)) {
    $tm = ['19', '00'];
}
$prefillHour = (int) $tm[1];
$prefillMinute = (int) $tm[2];
if ($prefillHour < 9 || $prefillHour > 22) {
    $prefillHour = 19;
}
$minuteBuckets = [0, 15, 30, 45];
$prefillMinute = (int) (floor($prefillMinute / 15) * 15);
if (!in_array($prefillMinute, $minuteBuckets, true)) {
    $prefillMinute = 0;
}
$prefillStartAt = sprintf('%sT%02d:%02d', $prefillDate, $prefillHour, $prefillMinute);

// Readonly time field label, e.g. "7:00 - 7:14 PM" (15-minute window end).
$minuteWindowEnd = ['00' => '14', '15' => '29', '30' => '44', '45' => '59'];
$prefillH12 = $prefillHour % 12 === 0 ? 12 : $prefillHour % 12;
$prefillSuffix = $prefillHour < 12 ? 'AM' : 'PM';
$prefillMinuteKey = sprintf('%02d', $prefillMinute);
$prefillTimeDisplay = $prefillH12 . ':' . $prefillMinuteKey . ' - ' . $prefillH12 . ':' . $minuteWindowEnd[$prefillMinuteKey] . ' ' . $prefillSuffix;

// Readonly date field label, e.g. "Sun, Dec 15, 2026" (PHT wall date).
$prefillDateDisplay = (new \DateTimeImmutable($prefillDate . ' 00:00:00', new \DateTimeZone('Asia/Manila')))->format('D, M j, Y');

$availabilityBase = '';
if ($bookingRestaurantId !== '') {
    $availabilityBase = \App\Core\Request::url('/discover/' . urlencode($bookingRestaurantId) . '/availability');
}

// Preferred dining zones for this restaurant (empty when unknown/unavailable).
$zoneOptions = [];
if ($bookingRestaurantId !== '') {
    try {
        $zoneStmt = \App\Core\Database::getConnection()->prepare(
            'SELECT z.id, z.name FROM dining_zones z INNER JOIN tenants t ON t.id = z.org_id WHERE (t.id = :id OR t.subdomain = :id) AND t.is_active = 1 AND z.archived_at IS NULL ORDER BY z.name ASC'
        );
        $zoneStmt->execute([':id' => $bookingRestaurantId]);
        $zoneOptions = $zoneStmt->fetchAll() ?: [];
    } catch (\Throwable $e) {
        $zoneOptions = [];
    }
}
$prefillZone = (string) ($bookingPrefill['preferred_zone'] ?? $_GET['zone'] ?? '');

$activeRestaurants = [];
if ($bookingRestaurantId === '') {
    try {
        $rStmt = \App\Core\Database::getConnection()->query('SELECT id, name FROM tenants WHERE is_active = 1 AND (is_listed = 1 OR is_listed IS NULL) ORDER BY name ASC');
        $activeRestaurants = $rStmt->fetchAll() ?: [];
    } catch (\Throwable $e) {
        $activeRestaurants = [];
    }
}
?>
<form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/bookings'), ENT_QUOTES, 'UTF-8') ?>" class="booking-form" data-booking-form
      data-restaurant-id="<?= htmlspecialchars($bookingRestaurantId, ENT_QUOTES, 'UTF-8') ?>"
      data-availability-base="<?= htmlspecialchars($availabilityBase, ENT_QUOTES, 'UTF-8') ?>">
    <?= \App\Core\Session::csrfField() ?>
    <?php if ($bookingRestaurantId === ''): ?>
    <div class="formgroup">
        <label for="book-restaurant">Select Restaurant</label>
        <select id="book-restaurant" name="restaurant_id" class="form-control" required>
            <option value="">-- Choose a restaurant partner --</option>
            <?php foreach ($activeRestaurants as $rst): ?>
                <option value="<?= htmlspecialchars((string) $rst['id'], ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars((string) $rst['name'], ENT_QUOTES, 'UTF-8') ?></option>
            <?php endforeach; ?>
        </select>
    </div>
    <?php else: ?>
    <input type="hidden" name="restaurant_id" value="<?= htmlspecialchars($bookingRestaurantId, ENT_QUOTES, 'UTF-8') ?>">
    <?php endif; ?>
    <input type="hidden" name="start_at_utc" data-start-at value="<?= htmlspecialchars($prefillStartAt, ENT_QUOTES, 'UTF-8') ?>">

    <fieldset class="booking-fieldset">
        <legend>Party &amp; Schedule</legend>
        <div class="formgrid booking-schedule-grid">
            <div class="formgroup">
                <label for="bookingPartyDisplay">Party size</label>
                <button type="button" id="bookingPartyDisplay" class="booking-time-display booking-field-trigger" data-party-display data-party-picker-open title="Click to pick party size"><?= $prefillParty ?> <?= $prefillParty === 1 ? 'guest' : 'guests' ?></button>
                <input type="hidden" id="book-party" name="party_size" value="<?= $prefillParty ?>" data-party-size>
            </div>
            <div class="formgroup">
                <label for="bookingDateDisplay">Date</label>
                <button type="button" id="bookingDateDisplay" class="booking-time-display booking-field-trigger" data-date-display data-date-picker-open title="Click to pick a date"><?= htmlspecialchars($prefillDateDisplay, ENT_QUOTES, 'UTF-8') ?></button>
                <input type="hidden" id="book-date" name="date" value="<?= htmlspecialchars($prefillDate, ENT_QUOTES, 'UTF-8') ?>" data-book-date data-min-date="<?= htmlspecialchars($phtNow->format('Y-m-d'), ENT_QUOTES, 'UTF-8') ?>">
            </div>
            <div class="formgroup booking-time-group">
                <label for="bookingTimeDisplay">Time</label>
                <output id="bookingTimeDisplay" class="booking-time-display" data-time-display title="To change this, click the 'Pick Time' button next to me :3"><?= htmlspecialchars($prefillTimeDisplay, ENT_QUOTES, 'UTF-8') ?></output>
                <input type="hidden" name="hour" data-book-hour value="<?= sprintf('%02d', $prefillHour) ?>">
                <input type="hidden" name="minute" data-book-minute value="<?= sprintf('%02d', $prefillMinute) ?>">
            </div>
            <div class="formgroup booking-pick-group">
                <label aria-hidden="true">&nbsp;</label>
                <button type="button" class="btn-secondary time-picker-trigger" id="time-picker-open" data-time-picker-open>Pick Time &#9662;</button>
            </div>
        </div>
        <div class="booking-availability-grid">
            <p class="availability-note" id="availability-note" data-availability-note hidden></p>
            <p class="availability-pill" id="slot-availability-pill" data-availability-pill hidden></p>
        </div>
    </fieldset>

    <fieldset class="booking-fieldset">
        <legend>Your Details</legend>
        <div class="formgrid booking-details-grid">
            <div class="formgroup">
                <label for="book-name">Full name</label>
                <input type="text" id="book-name" name="customer_name" class="form-control" placeholder="Jane Doe" autocomplete="name">
            </div>
            <div class="formgroup">
                <label for="book-email">Email address</label>
                <input type="email" id="book-email" name="customer_email" required class="form-control" placeholder="diner@example.com" autocomplete="email">
            </div>
            <div class="formgroup">
                <label for="book-phone">Contact phone</label>
                <input type="tel" id="book-phone" name="customer_phone" class="form-control" placeholder="+63 912 345 6789" autocomplete="tel">
            </div>
            <?php if (!empty($zoneOptions)): ?>
            <div class="formgroup">
                <label for="book-zone">Preferred dining zone</label>
                <select id="book-zone" name="preferred_zone" class="form-control">
                    <option value="">Any available zone</option>
                    <?php foreach ($zoneOptions as $zone): ?>
                        <option value="<?= htmlspecialchars((string) $zone['id'], ENT_QUOTES, 'UTF-8') ?>"<?= $prefillZone === (string) $zone['id'] ? ' selected' : '' ?>><?= htmlspecialchars((string) $zone['name'], ENT_QUOTES, 'UTF-8') ?></option>
                    <?php endforeach; ?>
                </select>
            </div>
            <?php endif; ?>
            <div class="formgroup booking-notes-group">
                <label for="book-notes">Special requests / dietary needs</label>
                <textarea id="book-notes" name="notes" rows="2" class="form-control" placeholder="e.g. Birthday celebration, booth preference, peanut allergy..."></textarea>
            </div>
        </div>
    </fieldset>

    <div class="action-group booking-action-group">
        <button type="submit" class="btn-primary booking-submit">Confirm Reservation</button>
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary booking-cancel">Cancel</a>
    </div>
</form>

<div class="time-picker-modal hidden" data-modal data-time-picker-modal role="dialog" aria-modal="true" aria-labelledby="time-picker-title">
    <div class="time-picker-panel">
        <div class="time-picker-head">
            <h3 id="time-picker-title">Pick a time</h3>
            <button type="button" class="btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close time picker">&times;</button>
        </div>
        <div class="time-picker-columns">
            <div class="time-picker-col">
                <p class="time-picker-col-label">Hour</p>
                <ul class="time-picker-list" data-picker-hours role="listbox" aria-label="Hour">
                    <?php for ($h = 9; $h <= 22; $h++): ?>
                        <li><button type="button" class="time-picker-item" data-picker-hour="<?= sprintf('%02d', $h) ?>"><?= sprintf('%d %s', ($h % 12 === 0 ? 12 : $h % 12), $h < 12 ? 'AM' : 'PM') ?></button></li>
                    <?php endfor; ?>
                </ul>
            </div>
            <div class="time-picker-col">
                <p class="time-picker-col-label">15-minute window</p>
                <ul class="time-picker-list" data-picker-minutes role="listbox" aria-label="Minute window">
                    <li><button type="button" class="time-picker-item" data-picker-minute="00">:00 <span class="time-picker-sub">(00&ndash;14 min)</span></button></li>
                    <li><button type="button" class="time-picker-item" data-picker-minute="15">:15 <span class="time-picker-sub">(15&ndash;29 min)</span></button></li>
                    <li><button type="button" class="time-picker-item" data-picker-minute="30">:30 <span class="time-picker-sub">(30&ndash;44 min)</span></button></li>
                    <li><button type="button" class="time-picker-item" data-picker-minute="45">:45 <span class="time-picker-sub">(45&ndash;59 min)</span></button></li>
                </ul>
            </div>
        </div>
        <div class="time-picker-foot">
            <button type="button" class="btn-primary btn-sm" data-time-picker-done>Done</button>
        </div>
    </div>
</div>

<div class="time-picker-modal date-picker-modal hidden" data-modal data-date-picker-modal role="dialog" aria-modal="true" aria-labelledby="date-picker-title">
    <div class="time-picker-panel date-picker-panel">
        <div class="time-picker-head">
            <h3 id="date-picker-title">Pick a date</h3>
            <button type="button" class="btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close date picker">&times;</button>
        </div>
        <div class="date-picker-nav">
            <button type="button" class="date-picker-nav-btn" data-date-prev aria-label="Previous month">&#8249;</button>
            <span class="date-picker-month" data-date-month-label></span>
            <button type="button" class="date-picker-nav-btn" data-date-next aria-label="Next month">&#8250;</button>
        </div>
        <div class="date-picker-weekdays" aria-hidden="true">
            <span>Su</span><span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span>
        </div>
        <div class="date-picker-grid" data-date-grid role="grid" aria-label="Choose a date"></div>
        <div class="time-picker-foot">
            <button type="button" class="btn-primary btn-sm" data-date-done>Done</button>
        </div>
    </div>
</div>

<div class="time-picker-modal party-picker-modal hidden" data-modal data-party-picker-modal role="dialog" aria-modal="true" aria-labelledby="party-picker-title">
    <div class="time-picker-panel party-picker-panel">
        <div class="time-picker-head">
            <h3 id="party-picker-title">Party size</h3>
            <button type="button" class="btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close party size picker">&times;</button>
        </div>
        <ul class="party-picker-list" data-party-list role="listbox" aria-label="Party size">
            <?php for ($n = $partyMin; $n <= $partyMax; $n++): ?>
                <li><button type="button" class="party-picker-item<?= $n === $prefillParty ? ' is-active' : '' ?>" data-party-option="<?= $n ?>" role="option" aria-selected="<?= $n === $prefillParty ? 'true' : 'false' ?>"><?= $n ?> <?= $n === 1 ? 'guest' : 'guests' ?></button></li>
            <?php endfor; ?>
        </ul>
        <div class="time-picker-foot">
            <button type="button" class="btn-primary btn-sm" data-party-done>Done</button>
        </div>
    </div>
</div>
