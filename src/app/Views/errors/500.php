<?php
$title = '500 Internal Error - EIMS';
require_once __DIR__ . '/../layouts/header.php';
?>
<section class="card card-error">
    <div class="card-header">
        <h1 class="error-title">500 Internal Server Error</h1>
        <span class="pill-badge status-pill--error">System Fault</span>
    </div>
    <p>An unexpected error occurred. Give this request ID to the administrator:</p>
    <p><code><?= htmlspecialchars((string) ($safeRequestId ?? 'unavailable'), ENT_QUOTES, 'UTF-8') ?></code></p>
    <div class="action-group">
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Return Home</a>
    </div>
</section>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
