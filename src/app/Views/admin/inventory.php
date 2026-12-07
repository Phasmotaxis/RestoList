<?php
declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Inventory - Admin';
require_once __DIR__ . '/../layouts/header.php';
$errors = $errors ?? [];
$ingredients = $ingredients ?? $data ?? [];
$lowStock = $lowStock ?? [];
$orgId = $orgId ?? (string) Session::get('tenant_id');
$q = $q ?? (string) ($request->getParam('q') ?? '');
$sort = $sort ?? (string) ($_GET['sort'] ?? 'name');
$dir = $dir ?? (string) ($_GET['dir'] ?? 'ASC');
$nextDir = strtoupper($dir) === 'DESC' ? 'ASC' : 'DESC';
$basePath = Request::url('/admin/restaurants/' . urlencode($orgId) . '/inventory');

$sortLink = static function (string $key, string $label) use ($basePath, $sort, $dir, $nextDir, $q): string {
    $arrow = ($sort === $key) ? ($dir === 'DESC' ? ' &#9660;' : ' &#9650;') : '';
    $qs = http_build_query(['sort' => $key, 'dir' => ($sort === $key ? $nextDir : 'ASC'), 'q' => $q]);
    return '<a href="' . htmlspecialchars($basePath . '?' . $qs, ENT_QUOTES, 'UTF-8') . '">' . $label . $arrow . '</a>';
};
?>
<section class="hero-banner">
    <div class="header-actions">
        <div>
            <h1>Inventory Management</h1>
            <p class="subtitle">Ingredients, stock on hand, and reorder alerts</p>
        </div>
        <a href="<?= htmlspecialchars(Request::url('/admin/dashboard'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">&larr; Back to Dashboard</a>
    </div>
</section>

<section class="card">
    <h3>Add Ingredient</h3>
    <form method="POST" action="<?= htmlspecialchars($basePath, ENT_QUOTES, 'UTF-8') ?>" class="form-grid-admin" novalidate>
        <?= Session::csrfField() ?>
        <div>
            <label for="name" class="form-label">Ingredient Name</label>
            <input type="text" id="name" name="name" class="form-input" required maxlength="255" placeholder="e.g. San Marzano Tomatoes">
        </div>
        <div>
            <label for="unit" class="form-label">Unit</label>
            <input type="text" id="unit" name="unit" class="form-input" required maxlength="32" placeholder="e.g. kg, L, pcs">
        </div>
        <div>
            <label for="on_hand" class="form-label">On Hand</label>
            <input type="number" id="on_hand" name="on_hand" class="form-input" min="0" step="0.01" value="0">
        </div>
        <div>
            <label for="reorder_level" class="form-label">Reorder Level</label>
            <input type="number" id="reorder_level" name="reorder_level" class="form-input" min="0" step="0.01" value="0">
        </div>
        <div class="form-full">
            <button type="submit" class="btn-primary">Create Ingredient</button>
        </div>
    </form>
</section>

<section class="card">
    <h3>Filter Ingredients</h3>
    <form method="GET" action="<?= htmlspecialchars($basePath, ENT_QUOTES, 'UTF-8') ?>" class="form-grid-admin">
        <div>
            <label for="q" class="form-label">Search</label>
            <input type="text" id="q" name="q" class="form-input" maxlength="100" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>" placeholder="Ingredient name">
        </div>
        <div>
            <label for="low_stock" class="form-label">Low Stock Only</label>
            <select id="low_stock" name="low_stock" class="form-input">
                <option value="0">All ingredients</option>
                <option value="1" <?= ($lowStockOnly ?? false) ? 'selected' : '' ?>>Below reorder level</option>
            </select>
        </div>
        <div class="form-full">
            <button type="submit" class="btn-primary">Apply Filters</button>
        </div>
    </form>
</section>

<section class="card">
    <h3>Low Stock Alerts</h3>
    <div class="table-container">
        <table class="table-data">
            <thead>
                <tr>
                    <th>Ingredient</th>
                    <th>On Hand</th>
                    <th>Reorder Level</th>
                    <th>Unit</th>
                </tr>
            </thead>
            <tbody>
                <?php if (empty($lowStock)): ?>
                    <tr><td colspan="4" class="text-center text-muted">No ingredients below reorder level.</td></tr>
                <?php else: ?>
                    <?php foreach ($lowStock as $item): ?>
                        <tr>
                            <td><strong><?= htmlspecialchars((string) $item['name'], ENT_QUOTES, 'UTF-8') ?></strong></td>
                            <td><?= htmlspecialchars((string) $item['on_hand'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars((string) $item['reorder_level'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars((string) $item['unit'], ENT_QUOTES, 'UTF-8') ?></td>
                        </tr>
                    <?php endforeach; ?>
                <?php endif; ?>
            </tbody>
        </table>
    </div>
</section>

<section class="card">
    <h3>Ingredients</h3>
    <div class="table-container">
        <table class="table-data">
            <thead>
                <tr>
                    <th><?= $sortLink('name', 'Name') ?></th>
                    <th><?= $sortLink('unit', 'Unit') ?></th>
                    <th><?= $sortLink('on_hand', 'On Hand') ?></th>
                    <th><?= $sortLink('reorder_level', 'Reorder Level') ?></th>
                    <th>Stock Movement</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <?php if (empty($ingredients)): ?>
                    <tr><td colspan="6" class="text-center text-muted">No ingredients registered yet.</td></tr>
                <?php else: ?>
                    <?php foreach ($ingredients as $ing): ?>
                        <?php $ingId = (string) $ing['id']; ?>
                        <tr>
                            <td><strong><?= htmlspecialchars((string) $ing['name'], ENT_QUOTES, 'UTF-8') ?></strong></td>
                            <td><?= htmlspecialchars((string) $ing['unit'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars((string) $ing['on_hand'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars((string) $ing['reorder_level'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td>
                                <form method="POST" action="<?= htmlspecialchars($basePath . '/' . urlencode($ingId) . '/movements', ENT_QUOTES, 'UTF-8') ?>" class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <input type="number" name="quantity_delta" class="form-input" step="0.01" required placeholder="+/- qty" aria-label="Quantity delta">
                                    <input type="text" name="reason" class="form-input" maxlength="255" placeholder="Reason" aria-label="Movement reason">
                                    <button type="submit" class="btn-sm">Record</button>
                                </form>
                            </td>
                            <td>
                                <form method="POST" action="<?= htmlspecialchars($basePath . '/' . urlencode($ingId) . '/delete', ENT_QUOTES, 'UTF-8') ?>" class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <button type="submit" class="btn-danger-sm" onclick="return confirm('Archive this ingredient?');">Archive</button>
                                </form>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                <?php endif; ?>
            </tbody>
        </table>
    </div>
</section>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
