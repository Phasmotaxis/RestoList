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
 * The canonical submitted field remains `start_at_utc`, but diners enter and
 * see Philippine time (PHT, UTC+8): the datetime-local input and slot chips
 * carry PHT wall times, and the server converts naive values to UTC on submit
 * (explicit Z/offset values are still honored for API clients). When JS is
 * available, the slot picker queries GET /discover/{id}/availability and fills
 * the field with the matching PHT instant automatically.
 */

$bookingRestaurantId = (string) ($bookingRestaurantId ?? ($_GET['restaurant_id'] ?? ''));
$bookingRestaurantName = (string) ($bookingRestaurantName ?? '');
$bookingPrefill = is_array($bookingPrefill ?? null) ? $bookingPrefill : [];

$phtNow = new \DateTime('now', new \DateTimeZone('Asia/Manila'));
$prefillParty = max(1, min(20, (int) ($bookingPrefill['party_size'] ?? $_GET['party_size'] ?? 2)));
$prefillDate = (string) ($bookingPrefill['date'] ?? $_GET['date'] ?? $phtNow->format('Y-m-d'));
if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $prefillDate)) {
    $prefillDate = $phtNow->format('Y-m-d');
}
// Default 19:00 PHT (7:00 PM), inside the PHT availability window.
$prefillTime = (string) ($bookingPrefill['time'] ?? $_GET['time'] ?? '19:00');
if (!preg_match('/^\d{2}:\d{2}$/', $prefillTime)) {
    $prefillTime = '19:00';
}

$availabilityBase = '';
if ($bookingRestaurantId !== '') {
    $availabilityBase = \App\Core\Request::url('/discover/' . urlencode($bookingRestaurantId) . '/availability');
}

// Preferred-time options mirror the PHT availability window (11:00-22:00
// PHT). Option values are PHT HH:MM wall times — the same contract as the
// datetime-local field and slot chips — so date+value yields the PHT instant
// the server converts to UTC on submit.
$phtTz = new \DateTimeZone('Asia/Manila');
$timeOptions = [];
for ($mins = 11 * 60; $mins <= 21 * 60 + 45; $mins += 15) {
    $phtH = intdiv($mins, 60);
    $phtM = $mins % 60;
    $phtDt = new \DateTime(sprintf('%s %02d:%02d:00', $prefillDate, $phtH, $phtM), $phtTz);
    $timeOptions[] = [
        'pht' => $phtDt->format('H:i'),
        'label' => $phtDt->format('g:i A'),
    ];
}
$validPhtTimes = array_column($timeOptions, 'pht');
if (!in_array($prefillTime, $validPhtTimes, true)) {
    $prefillTime = '19:00';
}
?>
<form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/bookings'), ENT_QUOTES, 'UTF-8') ?>" class="booking-form" data-booking-form
      data-restaurant-id="<?= htmlspecialchars($bookingRestaurantId, ENT_QUOTES, 'UTF-8') ?>"
      data-availability-base="<?= htmlspecialchars($availabilityBase, ENT_QUOTES, 'UTF-8') ?>">
    <?= \App\Core\Session::csrfField() ?>
    <input type="hidden" name="restaurant_id" value="<?= htmlspecialchars($bookingRestaurantId, ENT_QUOTES, 'UTF-8') ?>">

    <fieldset class="booking-fieldset">
        <legend>Schedule &amp; Party</legend>
        <div class="formgrid">
            <div class="formgroup">
                <label for="book-party">Party size (1 - 20)</label>
                <select id="book-party" name="party_size" class="form-control" data-party-size>
                    <?php for ($n = 1; $n <= 20; $n++): ?>
                        <option value="<?= $n ?>"<?= $n === $prefillParty ? ' selected' : '' ?>><?= $n ?> <?= $n === 1 ? 'guest' : 'guests' ?></option>
                    <?php endfor; ?>
                </select>
            </div>
            <div class="formgroup">
                <label for="book-date">Date (PHT)</label>
                <input type="date" id="book-date" class="form-control" min="<?= htmlspecialchars($phtNow->format('Y-m-d'), ENT_QUOTES, 'UTF-8') ?>" value="<?= htmlspecialchars($prefillDate, ENT_QUOTES, 'UTF-8') ?>" data-book-date>
            </div>
            <div class="formgroup">
                <label for="book-time">Preferred time (PHT)</label>
                <select id="book-time" class="form-control" data-book-time>
                    <?php foreach ($timeOptions as $opt): ?>
                        <option value="<?= htmlspecialchars($opt['pht'], ENT_QUOTES, 'UTF-8') ?>"<?= $opt['pht'] === $prefillTime ? ' selected' : '' ?>><?= htmlspecialchars($opt['label'], ENT_QUOTES, 'UTF-8') ?></option>
                    <?php endforeach; ?>
                </select>
            </div>
        </div>

        <div class="slot-picker" id="slot-picker" data-slot-picker hidden></div>
        <p class="availability-note" id="availability-note" data-availability-note hidden></p>

        <div class="formgroup">
            <label for="book-start">Exact date &amp; time (PHT)</label>
            <input type="datetime-local" id="book-start" name="start_at_utc" required class="form-control" data-start-at value="<?= htmlspecialchars($prefillDate . 'T' . $prefillTime, ENT_QUOTES, 'UTF-8') ?>">
            <small class="muted">All times are Philippine time (PHT) and snap to 15-minute intervals. Picking a slot above fills this field automatically.</small>
        </div>
    </fieldset>

    <fieldset class="booking-fieldset">
        <legend>Your Details</legend>
        <div class="formgrid">
            <div class="formgroup">
                <label for="book-email">Email address (for confirmation)</label>
                <input type="email" id="book-email" name="customer_email" required class="form-control" placeholder="diner@example.com" autocomplete="email">
            </div>
            <div class="formgroup">
                <label for="book-name">Full name</label>
                <input type="text" id="book-name" name="customer_name" class="form-control" placeholder="Jane Doe" autocomplete="name">
            </div>
            <div class="formgroup">
                <label for="book-phone">Contact phone</label>
                <input type="tel" id="book-phone" name="customer_phone" class="form-control" placeholder="+63 912 345 6789" autocomplete="tel">
            </div>
        </div>

        <div class="formgroup">
            <label for="book-notes">Special requests / dietary needs</label>
            <textarea id="book-notes" name="notes" rows="2" class="form-control" placeholder="e.g. Birthday celebration, booth preference, peanut allergy..."></textarea>
        </div>
    </fieldset>

    <div class="action-group">
        <button type="submit" class="btn-primary">Confirm Reservation</button>
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/discover'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Cancel</a>
    </div>
</form>
