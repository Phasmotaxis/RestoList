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
?>
<!DOCTYPE html>
<html lang="en" data-theme="default">
<?php
require __DIR__ . '/../partials/header.php';
?>
<body class="erp-body">
