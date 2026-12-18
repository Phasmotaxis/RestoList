<?php

declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'Venue';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$restaurants = is_array($restaurants ?? null) ? $restaurants : [];
?>
<div class="panel-head">
    <div>
        <h1>Venue</h1>
        <p class="muted">Public profile and console modules for the active venue.</p>
    </div>
</div>

<?php if ($restaurants === []): ?>
    <div class="empty-state">No venue profile is linked to this account.</div>
<?php else: ?>
    <div class="card-grid">
        <?php foreach ($restaurants as $venue): ?>
            <?php
            $slug = (string) ($venue['subdomain'] ?? '');
            $bio = (string) ($venue['bio'] ?? '');
            ?>
            <article class="card venue-card">
                <img class="cover" src="<?= htmlspecialchars(Request::url(eims_restaurant_cover($venue)), ENT_QUOTES, 'UTF-8') ?>" alt="">
                <div class="venue-card-body">
                    <div class="panel-head">
                        <h2><?= htmlspecialchars((string) ($venue['name'] ?? 'Venue'), ENT_QUOTES, 'UTF-8') ?></h2>
                        <span class="pill pill-<?= !empty($venue['is_active']) ? 'active' : 'suspended' ?>"><?= !empty($venue['is_active']) ? 'Active' : 'Paused' ?></span>
                    </div>
                    <p class="venue-meta small">
                        <?= htmlspecialchars((string) (($venue['cuisine'] ?? '') ?: 'Dining'), ENT_QUOTES, 'UTF-8') ?>
                        <?php if (!empty($venue['location'])): ?> · <?= htmlspecialchars((string) $venue['location'], ENT_QUOTES, 'UTF-8') ?><?php endif; ?>
                    </p>
                    <?php if ($bio !== ''): ?><p class="small"><?= htmlspecialchars($bio, ENT_QUOTES, 'UTF-8') ?></p><?php endif; ?>
                    <div class="table-actions">
                        <?php if ($slug !== ''): ?>
                            <a class="btn btn-sm btn-secondary" href="<?= htmlspecialchars(Request::url('/restaurants/' . rawurlencode($slug)), ENT_QUOTES, 'UTF-8') ?>">View public page</a>
                        <?php endif; ?>
                        <a class="btn btn-sm btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/settings'), ENT_QUOTES, 'UTF-8') ?>">Venue settings</a>
                        <a class="btn btn-sm btn-ghost" href="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>">Floor board</a>
                    </div>
                </div>
            </article>
        <?php endforeach; ?>
    </div>
<?php endif; ?>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
