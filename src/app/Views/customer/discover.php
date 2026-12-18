<?php
declare(strict_types=1);

$title = $title ?? 'Restaurant Discovery - Customer Portal';

require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

use App\Core\Request;

$discoverUrl = Request::url('/restaurants');
$currentQ = (string) ($_GET['q'] ?? '');
$currentCuisine = (string) ($_GET['cuisine'] ?? '');

// Dietary filter accepts a comma-separated list (multi-select modal submits
// one hidden `dietary` field; direct ?dietary=a,b URLs work the same way).
$dietaryRaw = $_GET['dietary'] ?? '';
if (is_array($dietaryRaw)) { $dietaryRaw = implode(',', array_map('strval', $dietaryRaw)); }
$currentDietaryList = array_values(array_unique(array_filter(
    array_map('trim', explode(',', (string) $dietaryRaw)),
    static fn(string $v): bool => $v !== ''
)));
$currentDietary = implode(',', $currentDietaryList);

$dietaryOptions = [
    'vegan' => 'Vegan',
    'vegetarian' => 'Vegetarian',
    'gluten-free' => 'Gluten-Free',
    'halal' => 'Halal',
];
$dietaryDisplay = $currentDietaryList === []
    ? 'Any Dietary'
    : implode(', ', array_map(static fn(string $v): string => $dietaryOptions[$v] ?? $v, $currentDietaryList));

$currentDate = (string) ($_GET['date'] ?? '');
$currentDateValue = $currentDate !== '' ? $currentDate : date('Y-m-d');
$currentDateDisplay = (new \DateTimeImmutable($currentDateValue . ' 00:00:00'))->format('D, M j, Y');
$currentParty = (string) ($_GET['party_size'] ?? '');

// Distinct cuisine values present in the current result set drive the chips.
$cuisineOptions = [];
foreach ((array) ($data ?? []) as $row) {
    $c = trim((string) ($row['cuisine'] ?? ''));
    if ($c !== '' && !in_array($c, $cuisineOptions, true)) {
        $cuisineOptions[] = $c;
    }
}
sort($cuisineOptions);

$chipQuery = static function (string $cuisine) use ($currentQ, $currentDietary, $currentDate, $currentParty): string {
    $params = [];
    if ($currentQ !== '') { $params['q'] = $currentQ; }
    if ($cuisine !== '') { $params['cuisine'] = $cuisine; }
    if ($currentDietary !== '') { $params['dietary'] = $currentDietary; }
    if ($currentDate !== '') { $params['date'] = $currentDate; }
    if ($currentParty !== '') { $params['party_size'] = $currentParty; }
    return http_build_query($params);
};
?>
<div class="reference-page">
<h1 class="visually-hidden">Discover Filipino Restaurants</h1>
<section class="ref-discover" id="discover">
    <div class="ref-section-head">
        <div>
            <div class="ref-kicker dark">Lasang Pilipino</div>
            <h2>Discover Filipino food near you.</h2>
            <p>Adobo, sinigang, inihaw, kakanin, and more — all bookable online.</p>
        </div>
        <div class="ref-filters" role="group" aria-label="Cuisine filters">
            <a class="ref-filter chip<?= $currentCuisine === '' ? ' active' : '' ?>" href="<?= htmlspecialchars($discoverUrl . ($chipQuery('') !== '' ? '?' . $chipQuery('') : ''), ENT_QUOTES, 'UTF-8') ?>">All</a>
            <?php foreach ($cuisineOptions as $cuisineOption): ?>
                <a class="ref-filter chip<?= strcasecmp($currentCuisine, $cuisineOption) === 0 ? ' active' : '' ?>" href="<?= htmlspecialchars($discoverUrl . '?' . $chipQuery($cuisineOption), ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars($cuisineOption, ENT_QUOTES, 'UTF-8') ?></a>
            <?php endforeach; ?>
        </div>
    </div>

    <section class="card">
        <form method="GET" action="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>" class="search-form discover-form" id="discover-form">
            <div class="discover-row discover-row--top">
                <div class="form-group">
                    <label for="search-query" class="form-label">Search Venue</label>
                    <input type="text" id="search-query" name="q" value="<?= htmlspecialchars($currentQ, ENT_QUOTES, 'UTF-8') ?>" placeholder="Search by name or keyword..." class="form-control">
                </div>
                <a href="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Reset Filters</a>
            </div>
            <div class="discover-row">
                <div class="form-group">
                    <label for="dietary-filter-display" class="form-label">Dietary Preference</label>
                    <button type="button" id="dietary-filter-display" class="booking-time-display booking-field-trigger" data-dietary-picker-open title="Click to pick dietary preferences"><?= htmlspecialchars($dietaryDisplay, ENT_QUOTES, 'UTF-8') ?></button>
                    <input type="hidden" id="dietary-filter-value" name="dietary" value="<?= htmlspecialchars($currentDietary, ENT_QUOTES, 'UTF-8') ?>">
                    <noscript>
                        <select id="dietary-filter" name="dietary" class="form-control">
                            <option value="">Any Dietary</option>
                            <?php foreach ($dietaryOptions as $dv => $dl): ?>
                                <option value="<?= htmlspecialchars($dv, ENT_QUOTES, 'UTF-8') ?>"<?= in_array($dv, $currentDietaryList, true) ? ' selected' : '' ?>><?= htmlspecialchars($dl, ENT_QUOTES, 'UTF-8') ?></option>
                            <?php endforeach; ?>
                        </select>
                    </noscript>
                </div>
                <div class="form-group">
                    <label for="date-filter-display" class="form-label">Date</label>
                    <button type="button" id="date-filter-display" class="booking-time-display booking-field-trigger" data-date-picker-open title="Click to pick a date"><?= htmlspecialchars($currentDateDisplay, ENT_QUOTES, 'UTF-8') ?></button>
                    <input type="hidden" id="date-filter" name="date" value="<?= htmlspecialchars($currentDateValue, ENT_QUOTES, 'UTF-8') ?>" data-min-date="<?= htmlspecialchars(date('Y-m-d'), ENT_QUOTES, 'UTF-8') ?>">
                    <noscript>
                        <input type="date" id="date-filter-noscript" name="date" value="<?= htmlspecialchars($currentDateValue, ENT_QUOTES, 'UTF-8') ?>" class="form-control">
                    </noscript>
                </div>
                <div class="form-group">
                    <label for="party-size-filter" class="form-label">Party Size</label>
                    <input type="number" id="party-size-filter" name="party_size" min="1" max="20" value="<?= htmlspecialchars($currentParty !== '' ? $currentParty : '2', ENT_QUOTES, 'UTF-8') ?>" class="form-control">
                </div>
                <button type="submit" class="btn-primary">Search Availability</button>
            </div>
        </form>
    </section>

    <div class="restaurants-list ref-restaurants" id="restaurant-grid">
        <?php $usedCovers = []; ?>
        <?php if (empty($data)): ?>
            <section class="card empty-state">
                <h3>No restaurants found</h3>
                <p class="subtitle">Try adjusting your filters or search terms.</p>
            </section>
        <?php else: ?>
            <?php foreach ($data as $restaurant): ?>
                <?php
                $rid = (string) $restaurant['id'];
                $rName = (string) $restaurant['name'];
                $cover = eims_restaurant_cover($restaurant, $usedCovers);
                $rSlug = trim((string) ($restaurant['subdomain'] ?? '')) !== '' ? (string) $restaurant['subdomain'] : $rid;
                $detailUrl = Request::url('/restaurants/' . rawurlencode($rSlug));
                $bookUrl = $detailUrl . '#reserve';
                $waitlistUrl = Request::url('/waitlist/' . urlencode($rid) . '/join');
                $availUrl = Request::url('/discover/' . urlencode($rid) . '/availability');
                $tags = is_array($restaurant['dietary_tags'] ?? null) ? $restaurant['dietary_tags'] : [];
                ?>
                <article class="restaurant" data-restaurant-id="<?= htmlspecialchars($rid, ENT_QUOTES, 'UTF-8') ?>" data-availability-url="<?= htmlspecialchars($availUrl, ENT_QUOTES, 'UTF-8') ?>">
                    <a class="foodcover" href="<?= htmlspecialchars($detailUrl, ENT_QUOTES, 'UTF-8') ?>" aria-label="View <?= htmlspecialchars($rName, ENT_QUOTES, 'UTF-8') ?>">
                        <img src="<?= htmlspecialchars($cover, ENT_QUOTES, 'UTF-8') ?>" alt="<?= htmlspecialchars($rName, ENT_QUOTES, 'UTF-8') ?> cover" loading="lazy">
                        <span class="pill"><?= htmlspecialchars((string) ($restaurant['cuisine'] ?? 'Filipino'), ENT_QUOTES, 'UTF-8') ?></span>
                    </a>
                    <div class="restaurant-body">
                        <div class="row">
                            <h3><a class="link-plain" href="<?= htmlspecialchars($detailUrl, ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars($rName, ENT_QUOTES, 'UTF-8') ?></a></h3>
                            <b>&#9733; <?= htmlspecialchars(number_format((float) ($restaurant['average_rating'] ?? 0.0), 1), ENT_QUOTES, 'UTF-8') ?></b>
                        </div>
                        <div class="muted small">
                            <?= htmlspecialchars((string) ($restaurant['location'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
                            &middot; <?= htmlspecialchars((string) ($restaurant['operating_hours'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
                        </div>
                        <?php if (!empty($tags)): ?>
                            <div class="meta tags-group">
                                <?php foreach (array_slice($tags, 0, 4) as $tag): ?>
                                    <span class="pill gray"><?= htmlspecialchars((string) $tag, ENT_QUOTES, 'UTF-8') ?></span>
                                <?php endforeach; ?>
                            </div>
                        <?php endif; ?>
                        <div class="row">
                            <span class="small muted avail-count"><?php if (!empty($restaurant['has_availability'])): ?>Checking live tables&hellip;<?php else: ?>Availability checked on booking<?php endif; ?></span>
                            <span class="restaurant-actions">
                                <a class="btn smallbtn green-dark" href="<?= htmlspecialchars($bookUrl, ENT_QUOTES, 'UTF-8') ?>">View &amp; book</a>
                                <a class="btn smallbtn secondary" href="<?= htmlspecialchars($waitlistUrl, ENT_QUOTES, 'UTF-8') ?>">Waitlist</a>
                            </span>
                        </div>
                    </div>
                </article>
            <?php endforeach; ?>
        <?php endif; ?>
    </div>

    <?php if (isset($totalPages) && $totalPages > 1): ?>
        <nav class="pagination-nav" aria-label="Page navigation">
            <ul class="pagination">
                <?php for ($p = 1; $p <= $totalPages; $p++): ?>
                    <li class="page-item <?= ($p === $page) ? 'active' : '' ?>">
                        <a href="?page=<?= $p ?>&amp;q=<?= urlencode($currentQ) ?>&amp;cuisine=<?= urlencode($currentCuisine) ?>&amp;dietary=<?= urlencode($currentDietary) ?>" class="page-link"><?= $p ?></a>
                    </li>
                <?php endfor; ?>
            </ul>
        </nav>
    <?php endif; ?>
</section>

<?php require_once __DIR__ . '/../partials/date_picker_modal.php'; ?>

<div class="time-picker-modal dietary-picker-modal hidden" data-modal data-dietary-picker-modal role="dialog" aria-modal="true" aria-labelledby="dietary-picker-title">
    <div class="time-picker-panel dietary-picker-panel">
        <div class="time-picker-head">
            <h3 id="dietary-picker-title">Dietary preferences</h3>
            <button type="button" class="btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close dietary picker">&times;</button>
        </div>
        <ul class="dietary-picker-list" role="group" aria-label="Dietary preferences">
            <?php foreach ($dietaryOptions as $dv => $dl): ?>
                <li><label class="dietary-picker-item"><input type="checkbox" data-dietary-option="<?= htmlspecialchars($dv, ENT_QUOTES, 'UTF-8') ?>" data-dietary-label="<?= htmlspecialchars($dl, ENT_QUOTES, 'UTF-8') ?>"<?= in_array($dv, $currentDietaryList, true) ? ' checked' : '' ?>><span><?= htmlspecialchars($dl, ENT_QUOTES, 'UTF-8') ?></span></label></li>
            <?php endforeach; ?>
        </ul>
        <div class="time-picker-foot">
            <button type="button" class="btn-primary btn-sm" data-dietary-done>Done</button>
        </div>
    </div>
</div>
</div>

<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
