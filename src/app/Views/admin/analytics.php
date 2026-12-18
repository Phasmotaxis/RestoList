<?php

declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'Analytics';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$m = is_array($metrics ?? null) ? $metrics : [];
$peakHours = is_array($m['peak_hours'] ?? null) ? $m['peak_hours'] : [];
$topItems = is_array($m['top_items'] ?? null) ? $m['top_items'] : [];
$dateFrom = (string) ($m['date_from'] ?? '');
$dateTo = (string) ($m['date_to'] ?? '');
$search = (string) ($m['search'] ?? '');
$sort = (string) ($m['sort'] ?? 'price_centavos');
$dir = (string) ($m['dir'] ?? 'DESC');
?>
<div class="panel-head">
    <div>
        <h1>Analytics</h1>
        <p class="muted">Capacity, turnover, no-show exposure, and menu pricing in one view.</p>
    </div>
</div>

<form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/admin/analytics'), ENT_QUOTES, 'UTF-8') ?>">
    <div class="field">
        <label for="af-from">From</label>
        <input id="af-from" type="date" name="date_from" value="<?= htmlspecialchars($dateFrom, ENT_QUOTES, 'UTF-8') ?>">
    </div>
    <div class="field">
        <label for="af-to">To</label>
        <input id="af-to" type="date" name="date_to" value="<?= htmlspecialchars($dateTo, ENT_QUOTES, 'UTF-8') ?>">
    </div>
    <div class="field grow">
        <label for="af-q">Menu search</label>
        <input id="af-q" type="search" name="q" value="<?= htmlspecialchars($search, ENT_QUOTES, 'UTF-8') ?>">
    </div>
    <div class="field">
        <label for="af-sort">Sort items</label>
        <select id="af-sort" name="sort">
            <option value="price_centavos"<?= $sort === 'price_centavos' ? ' selected' : '' ?>>Price</option>
            <option value="name"<?= $sort === 'name' ? ' selected' : '' ?>>Name</option>
            <option value="created_at"<?= $sort === 'created_at' ? ' selected' : '' ?>>Newest</option>
        </select>
    </div>
    <div class="field">
        <label for="af-dir">Direction</label>
        <select id="af-dir" name="dir">
            <option value="DESC"<?= $dir === 'DESC' ? ' selected' : '' ?>>Descending</option>
            <option value="ASC"<?= $dir === 'ASC' ? ' selected' : '' ?>>Ascending</option>
        </select>
    </div>
    <button type="submit" class="btn btn-secondary">Apply</button>
</form>

<div class="stat-grid">
    <div class="stat-tile">
        <span class="small muted">Seated capacity</span>
        <strong class="mono"><?= (int) ($m['total_capacity'] ?? 0) ?></strong>
    </div>
    <div class="stat-tile">
        <span class="small muted">Confirmed + seated bookings</span>
        <strong class="mono"><?= (int) ($m['total_reservations'] ?? 0) ?></strong>
    </div>
    <div class="stat-tile">
        <span class="small muted">Guests booked</span>
        <strong class="mono"><?= (int) ($m['total_guests'] ?? 0) ?></strong>
    </div>
    <div class="stat-tile">
        <span class="small muted">Turnover rate</span>
        <strong class="mono"><?= htmlspecialchars(number_format((float) ($m['turnover_rate'] ?? 0), 2), ENT_QUOTES, 'UTF-8') ?>×</strong>
    </div>
    <div class="stat-tile">
        <span class="small muted">No-show / cancellation rate</span>
        <strong class="mono"><?= htmlspecialchars(number_format((float) ($m['no_show_rate_percent'] ?? 0), 1), ENT_QUOTES, 'UTF-8') ?>%</strong>
        <span class="small muted"><?= (int) ($m['no_shows'] ?? 0) ?> of all bookings</span>
    </div>
    <div class="stat-tile">
        <span class="small muted">Deposits received</span>
        <strong class="mono"><?= htmlspecialchars((string) ($m['revenue_formatted'] ?? '₱0.00'), ENT_QUOTES, 'UTF-8') ?></strong>
    </div>
    <div class="stat-tile">
        <span class="small muted">Repeat customers</span>
        <strong class="mono"><?= htmlspecialchars(number_format((float) ($m['retention_rate_percent'] ?? 0), 1), ENT_QUOTES, 'UTF-8') ?>%</strong>
        <span class="small muted"><?= (int) ($m['repeat_customers'] ?? 0) ?> of <?= (int) ($m['unique_customers'] ?? 0) ?> known guests</span>
    </div>
</div>

<div class="card-grid">
    <section class="panel">
        <h2>Peak booking hours (UTC)</h2>
        <?php if ($peakHours === []): ?>
            <p class="muted small">No reservations in this range.</p>
        <?php else: ?>
            <div class="table-wrap">
                <table class="data">
                    <thead><tr><th>Hour</th><th>Bookings</th><th>Guests</th></tr></thead>
                    <tbody>
                        <?php foreach ($peakHours as $row): ?>
                            <tr>
                                <td class="mono"><?= htmlspecialchars(sprintf('%02d:00', (int) ($row['hour_of_day'] ?? 0)), ENT_QUOTES, 'UTF-8') ?></td>
                                <td class="mono"><?= (int) ($row['reservation_count'] ?? 0) ?></td>
                                <td class="mono"><?= (int) ($row['total_guests'] ?? 0) ?></td>
                            </tr>
                        <?php endforeach; ?>
                    </tbody>
                </table>
            </div>
        <?php endif; ?>
    </section>

    <section class="panel">
        <h2>Menu items</h2>
        <?php if ($topItems === []): ?>
            <p class="muted small">No menu items match the filter.</p>
        <?php else: ?>
            <div class="table-wrap">
                <table class="data">
                    <thead><tr><th>Item</th><th>Price</th><th>Status</th></tr></thead>
                    <tbody>
                        <?php foreach ($topItems as $item): ?>
                            <tr>
                                <td><?= htmlspecialchars((string) ($item['name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                                <td class="mono"><?= htmlspecialchars((string) ($item['price_formatted'] ?? eims_format_centavos($item['price_centavos'] ?? 0)), ENT_QUOTES, 'UTF-8') ?></td>
                                <td><span class="pill pill-<?= !empty($item['is_available']) ? 'available' : 'cancelled' ?>"><?= !empty($item['is_available']) ? 'Available' : '86' ?></span></td>
                            </tr>
                        <?php endforeach; ?>
                    </tbody>
                </table>
            </div>
        <?php endif; ?>
    </section>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
