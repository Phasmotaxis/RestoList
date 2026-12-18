<?php

declare(strict_types=1);

use App\Core\Request;

$pageCode = (string) ($pageCode ?? 'Error');
$pageHeading = (string) ($pageHeading ?? 'Request could not be completed');
$pageMessage = (string) ($pageMessage ?? 'Please try again.');
$homeUrl = function_exists('url') ? url('/') : '/';
$cssUrl = function_exists('url') ? url('/assets/css/eims.css') : '/assets/css/eims.css';
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title><?= htmlspecialchars($pageCode . ' | Panlasang Pinoy', ENT_QUOTES, 'UTF-8') ?></title>
    <link rel="stylesheet" href="<?= htmlspecialchars($cssUrl, ENT_QUOTES, 'UTF-8') ?>">
</head>
<body>
<main class="page-shell narrow" id="main-content">
    <div class="panel error-panel">
        <p class="mono muted"><?= htmlspecialchars($pageCode, ENT_QUOTES, 'UTF-8') ?></p>
        <h1><?= htmlspecialchars($pageHeading, ENT_QUOTES, 'UTF-8') ?></h1>
        <p class="muted"><?= htmlspecialchars($pageMessage, ENT_QUOTES, 'UTF-8') ?></p>
        <div class="topbar-actions">
            <a class="btn" href="<?= htmlspecialchars($homeUrl, ENT_QUOTES, 'UTF-8') ?>">Return to home</a>
            <a class="btn btn-secondary" href="<?= htmlspecialchars(function_exists('url') ? url('/restaurants') : '/restaurants', ENT_QUOTES, 'UTF-8') ?>">Browse venues</a>
        </div>
    </div>
</main>
</body>
</html>
