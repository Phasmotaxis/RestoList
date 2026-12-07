<?php
declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Purchase Orders - Admin';
require_once __DIR__ . '/../layouts/header.php';
$orders = $orders ?? $data ?? [];
$ingredients = $ingredients ?? [];
$orgId = $orgId ?? (string) Session::get('tenant_id');
$q = $q ?? (string) ($request->getParam('q') ?? '');
$status = $status ?? (string) ($request->getParam('status') ?? '');
$sort = $sort ?? (string) ($_GET['sort'] ?? 'created_at');
$dir = $dir ?? (string) ($_GET['dir'] ?? 'DESC');
$nextDir = strtoupper($dir) === 'DESC' ? 'ASC' : 'DESC';
$basePath = Request::url('/admin/restaurants/' . urlencode($orgId) . '/purchase-orders');

$sortLink = static function (string $key, string $label) use ($basePath, $sort, $dir, $nextDir, $q, $status): string {
    $arrow = ($sort === $key) ? ($dir === 'DESC' ? ' &#9660;' : ' &#9650;') : '';
    $qs = http_build_query(['sort' => $key, 'dir' => ($sort === $key ? $nextDir : 'ASC'), 'q' => $q, 'status' => $status]);
    return '<a href="' . htmlspecialchars($basePath . '?' . $qs, ENT_QUOTES, 'UTF-8') . '">' . $label . $arrow . '</a>';
};
?>
<section class="hero-banner">
    <div class="header-actions">
        <div>
            <h1>Purchase Orders</h1>
            <p class="subtitle">Supplier orders and ingredient receiving for inventory</p>
        </div>
        <a href="<?= htmlspecialchars(Request::url('/admin/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">&larr; Back to Dashboard</a>
    </div>
</section>

<section class="card">
    <h3>Create Purchase Order</h3>
    <form method="POST" action="<?= htmlspecialchars($basePath, ENT_QUOTES, 'UTF-8') ?>" class="form-grid-admin" novalidate>
        <?= Session::csrfField() ?>
        <div>
            <label for="ingredient_id" class="form-label">Ingredient</label>
            <select id="ingredient_id" name="ingredient_id" class="form-input" required>
                <option value="">Select ingredient</option>
                <?php foreach ($ingredients as $ing): ?>
                    <option value="<?= htmlspecialchars((string) $ing['id'], ENT_QUOTES, 'UTF-8') ?>">
                        <?= htmlspecialchars((string) $ing['name'] . ' (' . $ing['unit'] . ')', ENT_QUOTES, 'UTF-8') ?>
                    </option>
                <?php endforeach; ?>
            </select>
        </div>
        <div>
            <label for="quantity" class="form-label">Quantity</label>
            <input type="number" id="quantity" name="quantity" class="form-input" min="0.01" step="0.01" required placeholder="e.g. 25">
        </div>
        <div class="form-full">
            <button type="submit" class="btn-primary">Create Purchase Order</button>
        </div>
    </form>
</section>

<section class="card">
    <h3>Filter Orders</h3>
    <form method="GET" action="<?= htmlspecialchars($basePath, ENT_QUOTES, 'UTF-8') ?>" class="form-grid-admin">
        <div>
            <label for="q" class="form-label">Search</label>
            <input type="text" id="q" name="q" class="form-input" maxlength="100" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>" placeholder="Ingredient name">
        </div>
        <div>
            <label for="status" class="form-label">Status</label>
            <select id="status" name="status" class="form-input">
                <option value="">All statuses</option>
                <option value="pending" <?= $status === 'pending' ? 'selected' : '' ?>>Pending</option>
                <option value="received" <?= $status === 'received' ? 'selected' : '' ?>>Received</option>
                <option value="cancelled" <?= $status === 'cancelled' ? 'selected' : '' ?>>Cancelled</option>
            </select>
        </div>
        <div class="form-full">
            <button type="submit" class="btn-primary">Apply Filters</button>
        </div>
    </form>
</section>

<section class="card">
    <h3>Purchase Orders</h3>
    <div class="table-container">
        <table class="table-data">
            <thead>
                <tr>
                    <th><?= $sortLink('created_at', 'Created') ?></th>
                    <th><?= $sortLink('ingredient', 'Ingredient') ?></th>
                    <th><?= $sortLink('quantity', 'Quantity') ?></th>
                    <th><?= $sortLink('status', 'Status') ?></th>
                    <th>Received At</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <?php if (empty($orders)): ?>
                    <tr><td colspan="6" class="text-center text-muted">No purchase orders yet.</td></tr>
                <?php else: ?>
                    <?php foreach ($orders as $po): ?>
                        <tr>
                            <td><?= htmlspecialchars(substr((string) $po['created_at'], 0, 16), ENT_QUOTES, 'UTF-8') ?></td>
                            <td><strong><?= htmlspecialchars((string) $po['ingredient_name'], ENT_QUOTES, 'UTF-8') ?></strong></td>
                            <td><?= htmlspecialchars((string) $po['quantity'], ENT_QUOTES, 'UTF-8') ?> <?= htmlspecialchars((string) ($po['ingredient_unit'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                            <td>
                                <?php
                                $poStatus = (string) $po['status'];
                                $poPillClass = match ($poStatus) {
                                    'received' => 'status-pill--success',
                                    'cancelled' => 'status-pill--error',
                                    default => 'status-pill--warning',
                                };
                                ?>
                                <span class="pill-badge <?= $poPillClass ?>"><?= htmlspecialchars(ucfirst($poStatus), ENT_QUOTES, 'UTF-8') ?></span>
                            </td>
                            <td><?= htmlspecialchars((string) ($po['received_at'] ?? '—'), ENT_QUOTES, 'UTF-8') ?></td>
                            <td>
                                <?php if ($po['status'] === 'pending'): ?>
                                    <form method="POST" action="<?= htmlspecialchars($basePath . '/' . urlencode((string) $po['id']) . '/receive', ENT_QUOTES, 'UTF-8') ?>" class="inline-form">
                                        <?= Session::csrfField() ?>
                                        <button type="submit" class="btn-sm" onclick="return confirm('Receive this order and add stock?');">Receive</button>
                                    </form>
                                <?php else: ?>
                                    <span class="text-muted">—</span>
                                <?php endif; ?>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                <?php endif; ?>
            </tbody>
        </table>
    </div>
</section>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
