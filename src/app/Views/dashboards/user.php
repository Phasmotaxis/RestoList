<?php

declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'My workspace';
$seo = ['title' => 'My workspace | Panlasang Pinoy'];
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

$user = is_array($user ?? null) ? $user : [];
$activities = is_array($activities ?? null) ? $activities : [];
?>
<div class="page-shell">
    <div class="panel-head">
        <div>
            <h1>Hello, <?= htmlspecialchars((string) ($user['first_name'] ?? 'guest'), ENT_QUOTES, 'UTF-8') ?></h1>
            <p class="muted"><?= htmlspecialchars((string) ($user['email'] ?? ''), ENT_QUOTES, 'UTF-8') ?> · <?= htmlspecialchars((string) ($user['tenant_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></p>
        </div>
        <div class="topbar-actions">
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Find a table</a>
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/user/export'), ENT_QUOTES, 'UTF-8') ?>">Export my data</a>
        </div>
    </div>
    <div class="panel">
        <h2>Recent activity</h2>
        <?php if ($activities === []): ?>
            <div class="empty-state">No account activity recorded yet.</div>
        <?php else: ?>
            <div class="table-wrap">
                <table class="data">
                    <thead><tr><th>When (PHT)</th><th>Action</th><th>Details</th></tr></thead>
                    <tbody>
                        <?php foreach ($activities as $act): ?>
                            <tr>
                                <td class="mono"><?= htmlspecialchars(eims_format_pht_utc((string) ($act['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                                <td><span class="pill pill-neutral"><?= htmlspecialchars((string) ($act['action'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span></td>
                                <td><?= htmlspecialchars((string) ($act['details'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                            </tr>
                        <?php endforeach; ?>
                    </tbody>
                </table>
            </div>
        <?php endif; ?>
    </div>
</div>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
