<?php

declare(strict_types=1);

require_once __DIR__ . '/../../Core/Config.php';
require_once __DIR__ . '/../../Core/Request.php';
require_once __DIR__ . '/../../Core/Session.php';

use App\Core\Config;
use App\Core\Request;
use App\Core\Session;

$sys = Config::get('system', []);
$sysName = (string) ($sys['short_name'] ?? 'Panlasang Pinoy');
$seo = is_array($seo ?? null) ? $seo : [];
$rawTitle = trim((string) ($seo['title'] ?? ''));
if ($rawTitle === '') {
    $rawTitle = trim((string) ($title ?? $pageTitle ?? ''));
}
if ($rawTitle === '') {
    $rawTitle = $sysName;
}
$pageTitle = htmlspecialchars($rawTitle, ENT_QUOTES, 'UTF-8');
$desc = htmlspecialchars((string) ($seo['description'] ?? ($sys['description'] ?? 'Reserve a table at independent restaurants across the Philippines.')), ENT_QUOTES, 'UTF-8');
$siteUrl = rtrim((string) ($sys['site_url'] ?? ''), '/');
$canonical = trim((string) ($seo['canonical'] ?? ''));
if ($canonical === '') {
    $canonical = $siteUrl;
} elseif (!preg_match('#^https?://#i', $canonical)) {
    $canonical = $siteUrl . '/' . ltrim($canonical, '/');
}
$canonical = htmlspecialchars($canonical, ENT_QUOTES, 'UTF-8');
$logo = htmlspecialchars(Request::url('/assets/images/logo.svg'), ENT_QUOTES, 'UTF-8');
$css = htmlspecialchars(Request::url('/assets/css/eims.css'), ENT_QUOTES, 'UTF-8');
$js = htmlspecialchars(Request::url('/assets/js/eims.js'), ENT_QUOTES, 'UTF-8');
$eimsThemes = ['default', 'hiraya', 'katipunan', 'lyra'];
$activeTheme = (string) ($_COOKIE['theme'] ?? 'default');
if (!in_array($activeTheme, $eimsThemes, true)) {
    $activeTheme = 'default';
}
?>
<!DOCTYPE html>
<html lang="en" data-theme="<?= htmlspecialchars($activeTheme, ENT_QUOTES, 'UTF-8') ?>">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title><?= $pageTitle ?></title>
    <meta name="description" content="<?= $desc ?>">
    <meta name="csrf-token" content="<?= htmlspecialchars(Session::csrfToken(), ENT_QUOTES, 'UTF-8') ?>">
    <meta name="app-url-base" content="<?= htmlspecialchars(Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">
    <link rel="canonical" href="<?= $canonical ?>">
    <link rel="icon" type="image/svg+xml" href="<?= $logo ?>">
    <link rel="stylesheet" href="<?= $css ?>">
    <script defer src="<?= $js ?>"></script>
</head>
