<?php
declare(strict_types=1);

$title = $title ?? 'Restaurant Discovery - Customer Portal';

require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

use App\Core\Request;

$discoverUrl = Request::url('/restaurants');
$currentQ = (string) ($_GET['q'] ?? '');
$currentCuisine = (string) ($_GET['cuisine'] ?? '');
$currentDietary = (string) ($_GET['dietary'] ?? '');
$currentDate = (string) ($_GET['date'] ?? '');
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
        <form method="GET" action="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>" class="search-form discover-form">
            <div class="discover-row discover-row--top">
                <div class="form-group">
                    <label for="search-query" class="form-label">Search Venue</label>
                    <input type="text" id="search-query" name="q" value="<?= htmlspecialchars($currentQ, ENT_QUOTES, 'UTF-8') ?>" placeholder="Search by name or keyword..." class="form-control">
                </div>
                <a href="<?= htmlspecialchars($discoverUrl, ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Reset Filters</a>
            </div>
            <div class="discover-row">
                <div class="form-group">
                    <label for="dietary-filter" class="form-label">Dietary Preference</label>
                    <select id="dietary-filter" name="dietary" class="form-control">
                        <option value="">Any Dietary</option>
                        <option value="vegan" <?= $currentDietary === 'vegan' ? 'selected' : '' ?>>Vegan</option>
                        <option value="vegetarian" <?= $currentDietary === 'vegetarian' ? 'selected' : '' ?>>Vegetarian</option>
                        <option value="gluten-free" <?= $currentDietary === 'gluten-free' ? 'selected' : '' ?>>Gluten-Free</option>
                        <option value="halal" <?= $currentDietary === 'halal' ? 'selected' : '' ?>>Halal</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="date-filter" class="form-label">Date</label>
                    <input type="date" id="date-filter" name="date" value="<?= htmlspecialchars($currentDate !== '' ? $currentDate : date('Y-m-d'), ENT_QUOTES, 'UTF-8') ?>" class="form-control">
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
</div>

<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
