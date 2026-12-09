<?php
declare(strict_types=1);

use App\Core\Session;
use App\Core\Request;

$title = $title ?? 'Dining Tables & Floor Plan - Admin';
require_once __DIR__ . '/../layouts/erp-header.php';
$tables = $tables ?? [];
$zones = $zones ?? [];
$orgId = $orgId ?? (string) Session::get('tenant_id');

$currentQ = htmlspecialchars((string)($_GET['q'] ?? ''), ENT_QUOTES, 'UTF-8');
$currentSort = htmlspecialchars((string)($_GET['sort'] ?? 'code'), ENT_QUOTES, 'UTF-8');
$currentDir = htmlspecialchars((string)($_GET['dir'] ?? 'ASC'), ENT_QUOTES, 'UTF-8');

// Live occupancy rollup for the status summary strip
$statusCounts = ['available' => 0, 'reserved' => 0, 'occupied' => 0, 'cleaning' => 0, 'blocked' => 0];
foreach ($tables as $t) {
    $st = (string) ($t['occupancy_status'] ?? 'available');
    if (isset($statusCounts[$st])) {
        $statusCounts[$st]++;
    } else {
        $statusCounts['available']++;
    }
}
$statusTotal = count($tables);
?>
<div class="erp-page-head">
    <div>
        <h1>Dining Tables &amp; Floor Plan</h1>
        <p class="erp-page-sub">Table allocation, layout grid, and live occupancy status across <?= $statusTotal ?> table<?= $statusTotal === 1 ? '' : 's' ?>.</p>
    </div>
    <div class="erp-page-actions">
        <a href="<?= htmlspecialchars(Request::url('/admin/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">&larr; Back to Dashboard</a>
    </div>
</div>

<div class="live-table-grid" aria-label="Live table status overview">
    <div class="live-table-card lt-available">
        <span class="lt-label">Available</span>
        <span class="lt-num"><?= (int) $statusCounts['available'] ?></span>
        <span class="lt-hint">Ready to seat</span>
    </div>
    <div class="live-table-card lt-reserved">
        <span class="lt-label">Reserved</span>
        <span class="lt-num"><?= (int) $statusCounts['reserved'] ?></span>
        <span class="lt-hint">Booked, awaiting guests</span>
    </div>
    <div class="live-table-card lt-occupied">
        <span class="lt-label">Occupied</span>
        <span class="lt-num"><?= (int) $statusCounts['occupied'] ?></span>
        <span class="lt-hint">Guests seated now</span>
    </div>
    <div class="live-table-card lt-cleaning">
        <span class="lt-label">Cleaning / Blocked</span>
        <span class="lt-num"><?= (int) ($statusCounts['cleaning'] + $statusCounts['blocked']) ?></span>
        <span class="lt-hint">Out of service</span>
    </div>
</div>

<div class="table-status-summary" aria-label="Table status counters">
    <span class="status-counter count-available"><span class="counter-num"><?= (int) $statusCounts['available'] ?></span> Available</span>
    <span class="status-counter count-reserved"><span class="counter-num"><?= (int) $statusCounts['reserved'] ?></span> Reserved</span>
    <span class="status-counter count-occupied"><span class="counter-num"><?= (int) $statusCounts['occupied'] ?></span> Occupied</span>
    <span class="status-counter count-cleaning"><span class="counter-num"><?= (int) $statusCounts['cleaning'] ?></span> Cleaning</span>
    <span class="status-counter count-blocked"><span class="counter-num"><?= (int) $statusCounts['blocked'] ?></span> Blocked</span>
</div>

<section class="panel">
    <div class="panel-head">
        <h3>Live Floor Plan Grid</h3>
        <span class="pill-badge status-pill--info">12 &times; 8 Grid</span>
    </div>
    <div class="floor-plan-legend">
        <span class="legend-item"><span class="legend-badge status-available"></span> Available</span>
        <span class="legend-item"><span class="legend-badge status-reserved"></span> Reserved</span>
        <span class="legend-item"><span class="legend-badge status-occupied"></span> Occupied</span>
        <span class="legend-item"><span class="legend-badge status-cleaning"></span> Cleaning</span>
        <span class="legend-item"><span class="legend-badge status-blocked"></span> Blocked</span>
    </div>
    <div class="floor-plan-grid">
        <?php foreach ($tables as $t):
            $colClass = 'gc-' . min(12, max(1, (int)($t['x_coord'] ?? 0) + 1));
            $rowClass = 'gr-' . min(8, max(1, (int)($t['y_coord'] ?? 0) + 1));
            $statusClass = $t['status_class'] ?? 'status-available';
        ?>
            <div class="floor-plan-table <?= $colClass ?> <?= $rowClass ?> <?= $statusClass ?>">
                <div class="table-label"><?= htmlspecialchars((string)$t['label'], ENT_QUOTES, 'UTF-8') ?></div>
                <div class="table-meta"><?= (int)$t['capacity'] ?>p <?= !empty($t['is_combinable']) ? '🔗' : '' ?></div>
            </div>
        <?php endforeach; ?>
    </div>
</section>

<section class="panel">
    <div class="panel-head">
        <h3>Add New Dining Table</h3>
    </div>
    <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/restaurants/' . urlencode($orgId) . '/tables'), ENT_QUOTES, 'UTF-8') ?>" class="form-grid-admin" novalidate>
        <?= Session::csrfField() ?>
        <div>
            <label for="label" class="form-label">Table Label / Number</label>
            <input type="text" id="label" name="label" class="form-input" required maxlength="64" placeholder="e.g. T-1, Patio-4">
        </div>
        <div>
            <label for="capacity" class="form-label">Seat Capacity</label>
            <input type="number" id="capacity" name="capacity" class="form-input" required min="1" max="20" value="4">
        </div>
        <div>
            <label for="zone_id" class="form-label">Dining Zone</label>
            <select id="zone_id" name="zone_id" class="form-input">
                <option value="">-- Unassigned --</option>
                <?php foreach ($zones as $z): ?>
                    <option value="<?= htmlspecialchars((string)$z['id'], ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars((string)$z['name'], ENT_QUOTES, 'UTF-8') ?></option>
                <?php endforeach; ?>
            </select>
        </div>
        <div>
            <label for="is_combinable" class="form-label">Combinable Table?</label>
            <select id="is_combinable" name="is_combinable" class="form-input">
                <option value="0">Standalone</option>
                <option value="1">Combinable (Can merge for large parties)</option>
            </select>
        </div>
        <div>
            <label for="x_coord" class="form-label">Grid Column (0–11)</label>
            <input type="number" id="x_coord" name="x_coord" class="form-input" min="0" max="11" value="0">
        </div>
        <div>
            <label for="y_coord" class="form-label">Grid Row (0–7)</label>
            <input type="number" id="y_coord" name="y_coord" class="form-input" min="0" max="7" value="0">
        </div>
        <div class="form-full">
            <button type="submit" class="btn-primary">Add Table</button>
        </div>
    </form>
</section>

<section class="panel">
    <div class="panel-head">
        <h3>Filter &amp; Search Tables</h3>
    </div>
    <form method="GET" action="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>" class="form-grid-admin">
        <div>
            <label for="filter_q" class="form-label">Search Table Label / Zone</label>
            <input type="text" id="filter_q" name="q" value="<?= $currentQ ?>" class="form-input" placeholder="Search tables...">
        </div>
        <div>
            <label for="filter_sort" class="form-label">Sort By</label>
            <select id="filter_sort" name="sort" class="form-input">
                <option value="code" <?= $currentSort === 'code' ? 'selected' : '' ?>>Table Label</option>
                <option value="capacity" <?= $currentSort === 'capacity' ? 'selected' : '' ?>>Capacity</option>
            </select>
        </div>
        <div>
            <label for="filter_dir" class="form-label">Sort Direction</label>
            <select id="filter_dir" name="dir" class="form-input">
                <option value="ASC" <?= $currentDir === 'ASC' ? 'selected' : '' ?>>Ascending &uarr;</option>
                <option value="DESC" <?= $currentDir === 'DESC' ? 'selected' : '' ?>>Descending &darr;</option>
            </select>
        </div>
        <div class="form-full">
            <button type="submit" class="btn-primary">Apply Filters</button>
            <a href="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Reset</a>
        </div>
    </form>
</section>

<section class="panel">
    <div class="panel-head">
        <h3>Table Roster</h3>
        <span class="pill-badge status-pill--accent"><?= $statusTotal ?> total</span>
    </div>
    <div class="tablewrap">
        <table class="erp-table">
            <thead>
                <tr>
                    <th>Table Label</th>
                    <th>Zone</th>
                    <th>Capacity</th>
                    <th>Combinable</th>
                    <th>Grid Pos</th>
                    <th>Current Status</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <?php if (empty($tables)): ?>
                    <tr>
                        <td colspan="7" class="text-center text-muted">No tables registered yet.</td>
                    </tr>
                <?php else: ?>
                    <?php foreach ($tables as $table): ?>
                        <tr>
                            <td><strong><?= htmlspecialchars((string)$table['label'], ENT_QUOTES, 'UTF-8') ?></strong></td>
                            <td><?= htmlspecialchars((string)($table['zone_name'] ?? 'Unassigned'), ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= (int)$table['capacity'] ?> seats</td>
                            <td><?= !empty($table['is_combinable']) ? 'Yes' : 'No' ?></td>
                            <td>(<?= (int)$table['x_coord'] ?>, <?= (int)$table['y_coord'] ?>)</td>
                            <td>
                                <?php
                                $tableStatusClass = (string)($table['status_class'] ?? 'status-available');
                                $tablePillClass = match ($tableStatusClass) {
                                    'status-reserved' => 'status-pill--warning',
                                    'status-occupied' => 'status-pill--error',
                                    'status-blocked' => 'status-pill--info',
                                    'status-cleaning' => 'status-pill--accent',
                                    default => 'status-pill--success',
                                };
                                ?>
                                <span class="pill-badge <?= $tablePillClass ?>"><?= htmlspecialchars((string)($table['occupancy_status'] ?? 'available'), ENT_QUOTES, 'UTF-8') ?></span>
                            </td>
                            <td>
                                <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/restaurants/' . urlencode($orgId) . '/tables/' . urlencode((string)$table['id']) . '/delete'), ENT_QUOTES, 'UTF-8') ?>" class="inline-form" data-confirm="Archive this table?">
                                    <?= Session::csrfField() ?>
                                    <button type="submit" class="btn-danger-sm">Delete</button>
                                </form>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                <?php endif; ?>
            </tbody>
        </table>
    </div>
</section>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
