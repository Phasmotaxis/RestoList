<?php

declare(strict_types=1);

$title = 'Global Audit Logs - SuperAdmin';
require_once __DIR__ . '/../layouts/erp-header.php';
?>
<div class="erp-page-head">
    <div><h1>Global Security Audit Stream</h1>
    <p class="erp-page-sub">System-wide immutable security and administrative event ledger</p></div>
    <div class="erp-page-actions">
        <a href="/superadmin/dashboard" class="btn-secondary">&larr; Back to Dashboard</a>
    </div>
</div>

<section class="panel">
    <div class="tablewrap">
        <table class="erp-table">
            <thead>
                <tr>
                    <th>Event ID</th>
                    <th>Action</th>
                    <th>Tenant</th>
                    <th>Entity</th>
                    <th>Details</th>
                    <th>IP Address</th>
                    <th>Timestamp</th>
                </tr>
            </thead>
            <tbody>
                <?php foreach (($logs ?? []) as $log): ?>
                    <tr>
                        <td><code><?= htmlspecialchars($log['id'], ENT_QUOTES, 'UTF-8') ?></code></td>
                        <td><code class="code-action"><?= htmlspecialchars($log['action'], ENT_QUOTES, 'UTF-8') ?></code></td>
                        <td><span class="pill-badge status-pill--info"><?= htmlspecialchars($log['tenant_name'] ?? 'N/A', ENT_QUOTES, 'UTF-8') ?></span></td>
                        <td class="u-break"><?= htmlspecialchars($log['entity'] . ':' . ($log['entity_id'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="u-break"><?= htmlspecialchars($log['details'] ?? '', ENT_QUOTES, 'UTF-8') ?></td>
                        <td><code><?= htmlspecialchars($log['ip_address'] ?? '127.0.0.1', ENT_QUOTES, 'UTF-8') ?></code></td>
                        <td class="u-break"><?= htmlspecialchars($log['created_at'], ENT_QUOTES, 'UTF-8') ?></td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php
    $pageSize = 50;
    $pagerQuery = [];
    require __DIR__ . '/../partials/pagination.php';
    ?>
</section>
<?php
require_once __DIR__ . '/../layouts/erp-footer.php';
?>
