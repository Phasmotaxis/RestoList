<?php

declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'My reservations';
$seo = ['title' => 'My reservations | Panlasang Pinoy'];
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

$reservations = is_array($reservations ?? null) ? $reservations : [];
?>
<div class="page-shell">
    <div class="panel-head">
        <div>
            <h1>My reservations</h1>
            <p class="muted">Upcoming and past bookings linked to your account.</p>
        </div>
        <div class="topbar-actions">
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Find a table</a>
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/user/export'), ENT_QUOTES, 'UTF-8') ?>">Export my data</a>
        </div>
    </div>
    <?php if ($reservations === []): ?>
        <div class="empty-state">No reservations yet. Explore venues to book your first table.</div>
    <?php else: ?>
        <div class="table-wrap">
            <table class="data">
                <thead><tr><th>Reference</th><th>Venue</th><th>When (PHT)</th><th>Party</th><th>Status</th><th>Action</th></tr></thead>
                <tbody>
                    <?php foreach ($reservations as $res): ?>
                        <?php $status = (string) ($res['status'] ?? 'pending'); ?>
                        <tr>
                            <td class="mono"><?= htmlspecialchars((string) $res['id'], ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars((string) ($res['restaurant_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="mono"><?= htmlspecialchars(eims_format_pht_utc((string) ($res['start_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="mono"><?= (int) ($res['party_size'] ?? 0) ?></td>
                            <td><span class="pill pill-<?= eims_status_class($status) ?>"><?= htmlspecialchars(ucfirst(str_replace('_', ' ', $status)), ENT_QUOTES, 'UTF-8') ?></span></td>
                            <td><a class="btn btn-secondary btn-sm" href="<?= htmlspecialchars(Request::url('/bookings/' . rawurlencode((string) $res['id'])), ENT_QUOTES, 'UTF-8') ?>">Manage</a></td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>
</div>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
