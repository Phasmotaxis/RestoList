<?php

declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'Venue Directory';
$seo = $seo ?? ['title' => 'Find a table tonight | Panlasang Pinoy'];
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

$venues = is_array($data ?? null) ? $data : [];
$cuisineOptions = is_array($cuisineOptions ?? null) ? $cuisineOptions : [];
$maintenanceMode = (bool) ($maintenanceMode ?? false);
$today = (new \DateTimeImmutable('now', eims_tz_pht()))->format('Y-m-d');
$getStr = static fn(string $key, string $default = ''): string => is_scalar($_GET[$key] ?? null) ? trim((string) $_GET[$key]) : $default;
$q = $getStr('q');
$cuisine = $getStr('cuisine');
$price = $getStr('price');
$date = $getStr('date') ?: $today;
$time = $getStr('time');
$party = $getStr('party_size');
$minCap = $getStr('min_capacity');
$dietary = $getStr('dietary');
$page = max(1, (int) ($_GET['page'] ?? 1));
$totalPages = (int) ($pagination['pages'] ?? ceil(count($venues) / 20));
$totalCount = (int) ($pagination['total'] ?? count($venues));
$usedCovers = [];
?>
<div class="page-shell">
    <?php if ($maintenanceMode): ?>
        <div class="alert alert-warning" role="status">Online reservations are paused for scheduled maintenance. You can still browse venues and menus.</div>
    <?php endif; ?>
    <div class="result-head">
        <div>
            <h1>Venue directory</h1>
            <p class="muted"><?= (int) $totalCount ?> venues match your filters. Prices in Philippine pesos.</p>
        </div>
        <a class="btn btn-secondary btn-sm" href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Reset filters</a>
    </div>
    <div class="workbench">
        <aside class="filter-rail" aria-label="Filter venues">
            <h2>Filter</h2>
            <form method="GET" action="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">
                <div class="field">
                    <label for="f-q">Search</label>
                    <input id="f-q" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>" placeholder="Name, cuisine, city">
                </div>
                <div class="field">
                    <label for="f-cuisine">Cuisine</label>
                    <select id="f-cuisine" name="cuisine" data-auto-submit>
                        <option value="">All cuisines</option>
                        <?php foreach ($cuisineOptions as $opt): ?>
                            <?php $optStr = is_array($opt) ? (string) ($opt['cuisine'] ?? '') : (string) $opt; ?>
                            <?php if ($optStr === '') continue; ?>
                            <option value="<?= htmlspecialchars($optStr, ENT_QUOTES, 'UTF-8') ?>"<?= strcasecmp($cuisine, $optStr) === 0 ? ' selected' : '' ?>><?= htmlspecialchars($optStr, ENT_QUOTES, 'UTF-8') ?></option>
                        <?php endforeach; ?>
                    </select>
                </div>
                <div class="field">
                    <label for="f-price">Price tier</label>
                    <select id="f-price" name="price" data-auto-submit>
                        <option value="">Any price</option>
                        <?php foreach ([1 => '₱', 2 => '₱₱', 3 => '₱₱₱', 4 => '₱₱₱₱'] as $val => $label): ?>
                            <option value="<?= $val ?>"<?= $price === (string) $val ? ' selected' : '' ?>><?= $label ?></option>
                        <?php endforeach; ?>
                    </select>
                </div>
                <div class="field">
                    <label for="f-date">Date</label>
                    <input id="f-date" type="date" name="date" value="<?= htmlspecialchars($date, ENT_QUOTES, 'UTF-8') ?>">
                </div>
                <div class="field-row">
                    <div class="field">
                        <label for="f-time">Time (PHT)</label>
                        <input id="f-time" type="time" name="time" step="900" value="<?= htmlspecialchars($time, ENT_QUOTES, 'UTF-8') ?>">
                    </div>
                    <div class="field">
                        <label for="f-party">Party size</label>
                        <input id="f-party" type="number" name="party_size" min="1" max="20" value="<?= htmlspecialchars($party, ENT_QUOTES, 'UTF-8') ?>">
                    </div>
                </div>
                <div class="field">
                    <label for="f-cap">Minimum table capacity</label>
                    <input id="f-cap" type="number" name="min_capacity" min="1" max="20" value="<?= htmlspecialchars($minCap, ENT_QUOTES, 'UTF-8') ?>">
                </div>
                <fieldset class="field">
                    <legend class="small">Dietary</legend>
                    <?php foreach (['vegan' => 'Vegan', 'vegetarian' => 'Vegetarian', 'gluten-free' => 'Gluten-free'] as $val => $label): ?>
                        <label class="checkbox-row">
                            <input type="checkbox" name="dietary" value="<?= $val ?>"<?= $dietary === $val ? ' checked' : '' ?>>
                            <span><?= $label ?></span>
                        </label>
                    <?php endforeach; ?>
                </fieldset>
                <button type="submit" class="btn btn-block">Apply filters</button>
            </form>
        </aside>
        <section aria-label="Venues">
            <?php if ($venues === []): ?>
                <div class="empty-state">
                    <h2>No venues match those filters</h2>
                    <p>Try a wider time window, fewer guests, or another neighborhood.</p>
                </div>
            <?php else: ?>
                <div class="card-grid">
                    <?php foreach ($venues as $venue): ?>
                        <?php
                        $cover = (string) ($venue['cover'] ?? eims_restaurant_cover($venue, $usedCovers));
                        $slug = (string) (($venue['subdomain'] ?? '') !== '' ? $venue['subdomain'] : ($venue['id'] ?? ''));
                        $detailUrl = Request::url('/restaurants/' . rawurlencode($slug));
                        $tags = is_array($venue['dietary_tags'] ?? null) ? $venue['dietary_tags'] : [];
                        ?>
                        <article class="card venue-card">
                            <img class="cover" src="<?= htmlspecialchars(Request::url($cover), ENT_QUOTES, 'UTF-8') ?>" alt="">
                            <div class="venue-card-body">
                                <div class="venue-meta">
                                    <span class="pill pill-neutral"><?= htmlspecialchars((string) ($venue['cuisine'] ?? 'Dining'), ENT_QUOTES, 'UTF-8') ?></span>
                                    <span class="mono"><?= htmlspecialchars(eims_price_tier($venue), ENT_QUOTES, 'UTF-8') ?></span>
                                    <span><?= htmlspecialchars((string) ($venue['location'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                                </div>
                                <h2><a href="<?= htmlspecialchars($detailUrl, ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars((string) ($venue['name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></a></h2>
                                <p class="small"><?= htmlspecialchars((string) ($venue['bio'] ?? ''), ENT_QUOTES, 'UTF-8') ?></p>
                                <div class="venue-meta small">
                                    <?php if ((float) ($venue['average_rating'] ?? 0) > 0): ?>
                                        <span class="review-stars" aria-label="<?= htmlspecialchars((string) $venue['average_rating'], ENT_QUOTES, 'UTF-8') ?> out of 5"><?= eims_star_rating((float) $venue['average_rating']) ?></span>
                                        <span class="mono"><?= htmlspecialchars((string) $venue['average_rating'], ENT_QUOTES, 'UTF-8') ?></span>
                                        <span>(<?= (int) ($venue['review_count'] ?? 0) ?>)</span>
                                    <?php endif; ?>
                                    <span><?= htmlspecialchars((string) ($venue['operating_hours'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                                </div>
                                <?php if ($tags !== []): ?>
                                    <div class="venue-meta small">
                                        <?php foreach ($tags as $tag): ?>
                                            <span class="pill pill-available"><?= htmlspecialchars((string) $tag, ENT_QUOTES, 'UTF-8') ?></span>
                                        <?php endforeach; ?>
                                    </div>
                                <?php endif; ?>
                                <div class="slot-chips" data-live-slots="<?= htmlspecialchars(Request::url('/discover/' . rawurlencode((string) $venue['id']) . '/availability'), ENT_QUOTES, 'UTF-8') ?>" data-date="<?= htmlspecialchars($date, ENT_QUOTES, 'UTF-8') ?>" data-party="<?= htmlspecialchars($party !== '' ? $party : '2', ENT_QUOTES, 'UTF-8') ?>" data-book-base="<?= htmlspecialchars($detailUrl, ENT_QUOTES, 'UTF-8') ?>"></div>
                                <div class="card-actions">
                                    <a class="btn btn-sm" href="<?= htmlspecialchars($detailUrl, ENT_QUOTES, 'UTF-8') ?>">View tables</a>
                                    <a class="btn btn-secondary btn-sm" href="<?= htmlspecialchars(Request::url('/waitlist/' . rawurlencode($slug) . '/join'), ENT_QUOTES, 'UTF-8') ?>">Join waitlist</a>
                                </div>
                            </div>
                        </article>
                    <?php endforeach; ?>
                </div>
                <?php if ($totalPages > 1): ?>
                    <?php
                    $qsBase = $_GET;
                    $linkFor = static function (int $p) use ($qsBase): string {
                        $qsBase['page'] = $p;
                        return Request::url('/restaurants') . '?' . http_build_query($qsBase);
                    };
                    ?>
                    <nav class="pagination" aria-label="Pagination">
                        <?php if ($page > 1): ?>
                            <a href="<?= htmlspecialchars($linkFor($page - 1), ENT_QUOTES, 'UTF-8') ?>">Previous</a>
                        <?php endif; ?>
                        <span class="current mono">Page <?= $page ?> of <?= $totalPages ?></span>
                        <?php if ($page < $totalPages): ?>
                            <a href="<?= htmlspecialchars($linkFor($page + 1), ENT_QUOTES, 'UTF-8') ?>">Next</a>
                        <?php endif; ?>
                    </nav>
                <?php endif; ?>
            <?php endif; ?>
        </section>
    </div>
</div>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
