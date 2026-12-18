<?php

declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'Audit log';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$logs = is_array($logs ?? null) ? $logs : [];
$page = (int) ($page ?? 0);
$totalPages = (int) ($totalPages ?? 0);
?>
<div class="panel-head">
    <div>
        <h1>Audit log</h1>
        <p class="muted">Immutable ledger of staff and platform actions. Page <?= $page + 1 ?><?= $totalPages > 0 ? ' of ' . $totalPages : '' ?>.</p>
    </div>
    <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/superadmin/audit-logs/export'), ENT_QUOTES, 'UTF-8') ?>">Export CSV</a>
</div>

<?php if ($logs === []): ?>
    <div class="empty-state">No audit entries recorded yet.</div>
<?php else: ?>
    <div class="table-wrap">
        <table class="data">
            <thead>
                <tr><th>When (PHT)</th><th>Venue</th><th>Action</th><th>Entity</th><th>Details</th><th>IP</th></tr>
            </thead>
            <tbody>
                <?php foreach ($logs as $log): ?>
                    <tr>
                        <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($log['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="small"><?= htmlspecialchars((string) (($log['tenant_name'] ?? '') ?: 'Platform'), ENT_QUOTES, 'UTF-8') ?></td>
                        <td><span class="pill pill-neutral mono"><?= htmlspecialchars((string) ($log['action'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span></td>
                        <td class="small">
                            <?= htmlspecialchars((string) ($log['entity'] ?? ''), ENT_QUOTES, 'UTF-8') ?>
                            <?php if (!empty($log['entity_id'])): ?>
                                <br><span class="mono muted"><?= htmlspecialchars((string) $log['entity_id'], ENT_QUOTES, 'UTF-8') ?></span>
                            <?php endif; ?>
                        </td>
                        <td class="small"><?= htmlspecialchars((string) ($log['details'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="mono small"><?= htmlspecialchars((string) (($log['ip_address'] ?? '') ?: '—'), ENT_QUOTES, 'UTF-8') ?></td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php if ($totalPages > 1): ?>
        <nav class="pagination" aria-label="Pagination">
            <?php for ($p = 0; $p < $totalPages; $p++): ?>
                <a href="<?= htmlspecialchars(Request::url('/superadmin/audit-logs') . '?page=' . $p, ENT_QUOTES, 'UTF-8') ?>"<?= $p === $page ? ' class="current"' : '' ?>><?= $p + 1 ?></a>
            <?php endfor; ?>
        </nav>
    <?php endif; ?>
<?php endif; ?>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
