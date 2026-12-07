<?php
$title = '403 Forbidden - EIMS';
require_once __DIR__ . '/../layouts/header.php';
?>
<section class="card card-error">
    <div class="card-header">
        <h2 class="error-title">403 Forbidden</h2>
        <span class="pill-badge status-pill--error">Access Denied</span>
    </div>
    <p>You do not have the required permissions to access this resource.</p>
    <div class="action-group">
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Return Home</a>
    </div>
</section>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
