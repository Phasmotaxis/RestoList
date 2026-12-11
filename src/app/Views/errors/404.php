<?php
$title = '404 Not Found - EIMS';
require_once __DIR__ . '/../layouts/header.php';
?>
<section class="card card-error">
    <div class="card-header">
        <h1 class="error-title">404 Page Not Found</h1>
        <span class="pill-badge status-pill--warning">Missing Resource</span>
    </div>
    <p>The requested endpoint or resource could not be found.</p>
    <div class="action-group">
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Return Home</a>
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Browse Restaurants</a>
    </div>
</section>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
