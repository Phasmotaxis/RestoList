<?php
declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'Restaurant Analytics - Admin';
require_once __DIR__ . '/../layouts/erp-header.php';
$metrics = $metrics ?? [];

$dateFrom = htmlspecialchars((string)($metrics['date_from'] ?? ''), ENT_QUOTES, 'UTF-8');
$dateTo = htmlspecialchars((string)($metrics['date_to'] ?? ''), ENT_QUOTES, 'UTF-8');
$search = htmlspecialchars((string)($metrics['search'] ?? ''), ENT_QUOTES, 'UTF-8');
$sort = htmlspecialchars((string)($metrics['sort'] ?? 'price_centavos'), ENT_QUOTES, 'UTF-8');
$dir = htmlspecialchars((string)($metrics['dir'] ?? 'DESC'), ENT_QUOTES, 'UTF-8');
$peakHours = is_array($metrics['peak_hours'] ?? null) ? $metrics['peak_hours'] : [];
$topItems = is_array($metrics['top_items'] ?? null) ? $metrics['top_items'] : [];
$orgId = htmlspecialchars((string)($metrics['org_id'] ?? ''), ENT_QUOTES, 'UTF-8');

// Revenue is aggregated in centavos; render in Philippine pesos (₱).
$revenueCentavos = (int) ($metrics['revenue_centavos'] ?? 0);
$revenueDisplay = '₱' . number_format($revenueCentavos / 100.0, 2);

// peak_hours.hour_of_day is a UTC hour (0-23) grouped by the DB. Reservations
// are stored in UTC, so shift +8h to display the diner-facing PHT hour.
$phtHourLabel = static function ($utcHour): string {
    $pht = ((int) $utcHour + 8) % 24;
    $h12 = $pht % 12 === 0 ? 12 : $pht % 12;
    return $h12 . ':00 ' . ($pht < 12 ? 'AM' : 'PM') . ' PHT';
};
?>
<div class="erp-page-head">
    <div>
            <h1>Restaurant Operational Analytics</h1>
            <p class="erp-page-sub">Real-time metrics on seat turnover, booking trends, peak hours, and revenue</p>
        </div>
    <div class="erp-page-actions"><a href="<?= htmlspecialchars(Request::url('/admin/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">&larr; Back to Dashboard</a></div>
</div>

<div class="stats">
    <div class="stat">
        <span class="stat-label">Seat Turnover</span>
        <span class="stat-number"><?= htmlspecialchars((string)($metrics['turnover_rate'] ?? '0.0'), ENT_QUOTES, 'UTF-8') ?>x</span>
        <p class="metric-desc"><?= (int)($metrics['total_guests'] ?? 0) ?> seated / <?= (int)($metrics['total_capacity'] ?? 0) ?> seats</p>
    </div>
    <div class="stat">
        <span class="stat-label">No-Show / Cancel Rate</span>
        <span class="stat-number"><?= htmlspecialchars((string)($metrics['no_show_rate_percent'] ?? '0.0'), ENT_QUOTES, 'UTF-8') ?>%</span>
        <p class="metric-desc"><?= (int)($metrics['no_shows'] ?? 0) ?> of <?= (int)($metrics['total_all'] ?? $metrics['total_reservations'] ?? 0) ?> bookings</p>
    </div>
    <div class="stat">
        <span class="stat-label">Total Revenue</span>
        <span class="stat-number"><?= htmlspecialchars($revenueDisplay, ENT_QUOTES, 'UTF-8') ?></span>
        <p class="metric-desc"><?= (int)($metrics['revenue_centavos'] ?? 0) ?> centavos aggregated</p>
    </div>
    <div class="stat">
        <span class="stat-label">Repeat-Customer Retention</span>
        <span class="stat-number"><?= htmlspecialchars((string)($metrics['retention_rate_percent'] ?? '0.0'), ENT_QUOTES, 'UTF-8') ?>%</span>
        <p class="metric-desc"><?= (int)($metrics['repeat_customers'] ?? 0) ?> repeat / <?= (int)($metrics['unique_customers'] ?? 0) ?> unique customers</p>
    </div>
</div>

<section class="panel">
    <h3>Filter &amp; Date Range</h3>
    <form method="GET" action="<?= htmlspecialchars(Request::url('/admin/restaurants/' . $orgId . '/analytics'), ENT_QUOTES, 'UTF-8') ?>" class="form-grid-admin">
        <div>
            <label for="filter_date_from" class="form-label">Date From (YYYY-MM-DD)</label>
            <input type="date" id="filter_date_from" name="date_from" value="<?= $dateFrom ?>" class="form-input">
        </div>
        <div>
            <label for="filter_date_to" class="form-label">Date To (YYYY-MM-DD)</label>
            <input type="date" id="filter_date_to" name="date_to" value="<?= $dateTo ?>" class="form-input">
        </div>
        <div>
            <label for="filter_q" class="form-label">Menu Item Search</label>
            <input type="text" id="filter_q" name="q" value="<?= $search ?>" class="form-input" placeholder="Filter top items...">
        </div>
        <div>
            <label for="filter_sort" class="form-label">Sort Top Items By</label>
            <select id="filter_sort" name="sort" class="form-input">
                <option value="price_centavos" <?= $sort === 'price_centavos' ? 'selected' : '' ?>>Price</option>
                <option value="name" <?= $sort === 'name' ? 'selected' : '' ?>>Name</option>
                <option value="created_at" <?= $sort === 'created_at' ? 'selected' : '' ?>>Date Added</option>
            </select>
        </div>
        <div>
            <label for="filter_dir" class="form-label">Sort Direction</label>
            <select id="filter_dir" name="dir" class="form-input">
                <option value="DESC" <?= $dir === 'DESC' ? 'selected' : '' ?>>Descending &darr;</option>
                <option value="ASC" <?= $dir === 'ASC' ? 'selected' : '' ?>>Ascending &uarr;</option>
            </select>
        </div>
        <div class="form-full">
            <button type="submit" class="btn-primary">Apply Filters</button>
            <a href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . $orgId . '/analytics'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Reset</a>
        </div>
    </form>
</section>

<section class="panel">
    <h3>Peak Booking Hours</h3>
    <div class="tablewrap"><table class="erp-table">
        <thead>
            <tr>
                <th>Hour (PHT)</th>
                <th>Reservations</th>
                <th>Total Guests</th>
            </tr>
        </thead>
        <tbody>
            <?php if (empty($peakHours)): ?>
                <tr><td colspan="3" class="text-center text-muted">No reservation data for the selected range.</td></tr>
            <?php else: ?>
                <?php foreach ($peakHours as $row): ?>
                    <tr>
                        <td><?= htmlspecialchars($phtHourLabel($row['hour_of_day'] ?? 0), ENT_QUOTES, 'UTF-8') ?></td>
                        <td><?= (int)$row['reservation_count'] ?></td>
                        <td><?= (int)$row['total_guests'] ?></td>
                    </tr>
                <?php endforeach; ?>
            <?php endif; ?>
        </tbody>
    </table></div>
</section>

<section class="panel">
    <h3>Top Menu Items</h3>
    <div class="tablewrap"><table class="erp-table">
        <thead>
            <tr>
                <th>Item</th>
                <th>Price</th>
                <th>Availability</th>
            </tr>
        </thead>
        <tbody>
            <?php if (empty($topItems)): ?>
                <tr><td colspan="3" class="text-center text-muted">No menu items match the current filters.</td></tr>
            <?php else: ?>
                <?php foreach ($topItems as $item): ?>
                    <tr>
                        <td><?= htmlspecialchars((string)$item['name'], ENT_QUOTES, 'UTF-8') ?></td>
                        <td><?= htmlspecialchars((string)$item['price_formatted'], ENT_QUOTES, 'UTF-8') ?></td>
                        <td>
                            <?php if ($item['is_available']): ?>
                                <span class="pill-badge status-pill--success">Available</span>
                            <?php else: ?>
                                <span class="pill-badge status-pill--error">86'd</span>
                            <?php endif; ?>
                        </td>
                    </tr>
                <?php endforeach; ?>
            <?php endif; ?>
        </tbody>
    </table></div>
</section>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
