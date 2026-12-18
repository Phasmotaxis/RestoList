<?php

declare(strict_types=1);

/**
 * Auth Shell Header — minimal chrome for the split-screen login surface.
 * Emits <head> via partials/header.php without the site navigation bar.
 */

require_once __DIR__ . '/../../Core/Session.php';
require_once __DIR__ . '/../../Core/Request.php';

use App\Core\Request;
use App\Core\Session;

Session::start();
$pageTitle = $title ?? null;

// Honor the persisted theme choice on auth surfaces (theme-engine.js also
// re-applies client-side; this keeps the server-rendered data-theme correct).
$authCookieTheme = $_COOKIE['theme'] ?? $_COOKIE['eims_theme'] ?? null;
$authTheme = in_array($authCookieTheme, ['lyra', 'hiraya', 'katipunan', 'default'], true)
    ? $authCookieTheme
    : 'default';
?>
<!DOCTYPE html>
<html lang="en" data-theme="<?= htmlspecialchars($authTheme, ENT_QUOTES, 'UTF-8') ?>">
<?php
require __DIR__ . '/../partials/header.php';
?>
<body class="erp-body">
