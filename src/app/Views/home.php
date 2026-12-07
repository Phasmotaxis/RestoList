<?php
$title = 'Home - Enterprise Information Management System';
require_once __DIR__ . '/layouts/header.php';
?>
<section class="hero-banner">
    <h1>Enterprise Information Management System</h1>
    <p class="subtitle">Cavite State University &bull; DCIT24 Information Management &bull; Clean-Room Architecture</p>
    <p>A multi-tenant institutional resource platform engineered for strict data isolation, role-based access control, dual-engine relational persistence, and live defense against runtime disruption.</p>
    <div class="action-group">
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/discover'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Discover Restaurants &rarr;</a>
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Staff &amp; Admin Login &rarr;</a>
        <a href="<?= htmlspecialchars(\App\Core\Request::url('/health'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Health Telemetry</a>
    </div>
</section>

<div class="grid-stats">
    <div class="stat-card">
        <span class="stat-label">Service Status</span>
        <span class="stat-number stat-value-success">Operational (200 OK)</span>
        <span class="subtitle">Primary Nginx 1.25 + PHP 8.3-FPM</span>
    </div>
    <div class="stat-card">
        <span class="stat-label">Data Persistence</span>
        <span class="stat-number">Dual-Driver Engine</span>
        <span class="subtitle">MySQL 8.0 Primary with SQLite3 Fallback</span>
    </div>
    <div class="stat-card">
        <span class="stat-label">Security Kernel</span>
        <span class="stat-number stat-value-accent">Bitmask RBAC</span>
        <span class="subtitle">SuperAdmin, Org Admin, Standard User</span>
    </div>
</div>

<section class="card">
    <div class="card-header">
        <h3>Diagnostic &amp; Evaluation Verification</h3>
        <span class="pill-badge status-pill--warning">Examiner Tooling</span>
    </div>
    <p>For panel examiners testing system defense resilience:</p>
    <p><a href="<?= htmlspecialchars(\App\Core\Request::url('/diagnostics/sabotage'), ENT_QUOTES, 'UTF-8') ?>" class="link-danger">Trigger Panel Sabotage Test &rarr;</a> <span class="subtitle">(Interception by ErrorHandler visual shield)</span></p>
</section>
<?php
require_once __DIR__ . '/layouts/footer.php';
?>
