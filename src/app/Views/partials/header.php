<?php

declare(strict_types=1);

/**
 * Global Header Partial
 * Dynamically resolves meta properties via App\Core\Config and an optional
 * $seo array controllers/views populate for per-page titles, descriptions,
 * canonical URLs, Open Graph/Twitter cards, and Schema.org JSON-LD blocks.
 */

require_once __DIR__ . '/../../Core/Config.php';
require_once __DIR__ . '/../../Core/Request.php';
require_once __DIR__ . '/../../Core/Session.php';

use App\Core\Config;
use App\Core\Request;

$sys = Config::get('system', []);
$sysName = (string) ($sys['short_name'] ?? 'Panlasang Pinoy');
$sysTagline = (string) ($sys['tagline'] ?? 'The taste of Filipino hospitality.');

$seo = is_array($seo ?? null) ? $seo : [];

// Title: explicit $seo['title'] wins, then legacy $pageTitle, then site name.
$rawTitle = trim((string) ($seo['title'] ?? ''));
if ($rawTitle === '') {
    $legacy = trim((string) ($pageTitle ?? ''));
    $rawTitle = $legacy !== '' ? $legacy : $sysName;
}
$pageTitle = htmlspecialchars($rawTitle, ENT_QUOTES, 'UTF-8');

$author = htmlspecialchars($sys['author'] ?? 'Phasmotaxis Team', ENT_QUOTES, 'UTF-8');
$defaultDesc = (string) ($sys['description'] ?? 'Panlasang Pinoy — The taste of Filipino hospitality.');
$desc = htmlspecialchars((string) ($seo['description'] ?? $defaultDesc), ENT_QUOTES, 'UTF-8');
$domain = htmlspecialchars($sys['domain'] ?? 'panlasang-pinoy.lyra-on.top', ENT_QUOTES, 'UTF-8');
$bannerPath = (string) ($sys['banner_image'] ?? '/assets/images/banner.png');
$logo = htmlspecialchars($sys['logo_image'] ?? '/assets/images/icons/logo.png', ENT_QUOTES, 'UTF-8');

// Absolute URL resolution for canonical/OG (scheme + host + request path).
$scheme = 'http';
if (
    (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
    || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https')
    || (($_SERVER['SERVER_PORT'] ?? '') === '443')
) {
    $scheme = 'https';
}
$host = (string) ($_SERVER['HTTP_HOST'] ?? 'localhost');
$host = preg_replace('/[^a-zA-Z0-9.\-:\[\]]/', '', $host) ?? 'localhost';
$requestPath = (string) (parse_url((string) ($_SERVER['REQUEST_URI'] ?? '/'), PHP_URL_PATH) ?: '/');
$basePath = Request::getBasePath();
if ($basePath !== '' && str_starts_with($requestPath, $basePath)) {
    $requestPath = substr($requestPath, strlen($basePath));
    if ($requestPath === '' || $requestPath === false) {
        $requestPath = '/';
    }
}
$origin = $scheme . '://' . $host . ($basePath !== '' ? $basePath : '');

$canonicalPath = trim((string) ($seo['canonical'] ?? ''));
if ($canonicalPath === '') {
    $canonicalPath = $requestPath;
}
if (!str_starts_with($canonicalPath, 'http')) {
    $canonicalPath = $origin . '/' . ltrim($canonicalPath, '/');
}
$canonical = htmlspecialchars($canonicalPath, ENT_QUOTES, 'UTF-8');

$ogType = htmlspecialchars((string) ($seo['type'] ?? 'website'), ENT_QUOTES, 'UTF-8');
$ogTitle = htmlspecialchars((string) ($seo['og_title'] ?? $rawTitle), ENT_QUOTES, 'UTF-8');
$ogDesc = htmlspecialchars((string) ($seo['og_description'] ?? ($seo['description'] ?? $defaultDesc)), ENT_QUOTES, 'UTF-8');

$ogImagePath = trim((string) ($seo['image'] ?? ''));
if ($ogImagePath === '') {
    $ogImagePath = $bannerPath;
}
if (!str_starts_with($ogImagePath, 'http')) {
    $ogImagePath = $origin . '/' . ltrim($ogImagePath, '/');
}
$ogImage = htmlspecialchars($ogImagePath, ENT_QUOTES, 'UTF-8');

$jsonLdBlocks = [];
if (isset($seo['jsonld']) && is_array($seo['jsonld'])) {
    $absolutize = static function (array $node) use (&$absolutize, $origin): array {
        foreach (['url', 'image', 'logo', 'target'] as $key) {
            if (isset($node[$key]) && is_string($node[$key]) && str_starts_with($node[$key], '/')) {
                $node[$key] = $origin . $node[$key];
            }
        }
        foreach ($node as $k => $v) {
            if (is_array($v)) {
                $node[$k] = $absolutize($v);
            }
        }
        return $node;
    };
    foreach ($seo['jsonld'] as $block) {
        if (is_array($block)) {
            $jsonLdBlocks[] = $absolutize($block);
        }
    }
}
?>
<head>
    <meta name="apple-mobile-web-app-title" content="<?= $pageTitle ?>" />
    <meta name="twitter:title" content="<?= $pageTitle ?>" />
    <meta property="og:site_name" content="<?= htmlspecialchars($sysName, ENT_QUOTES, 'UTF-8') ?>" />
    <meta property="og:title" content="<?= $ogTitle ?>" />
    <title><?= $pageTitle ?></title>

    <meta name="author" content="<?= $author ?>">

    <meta name="description" content="<?= $desc ?>" />
    <meta property="og:description" content="<?= $ogDesc ?>" />

    <meta name="twitter:site:domain" content="<?= $domain ?>" />
    <meta name="twitter:url" content="<?= $canonical ?>" />
    <meta property="og:url" content="<?= $canonical ?>" />
    <link rel="canonical" href="<?= $canonical ?>" />

    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:image" content="<?= $ogImage ?>" />
    <meta name="twitter:title" content="<?= $ogTitle ?>" />
    <meta name="twitter:description" content="<?= $ogDesc ?>" />
    <meta property="og:image" content="<?= $ogImage ?>" />
    <meta property="og:image:width" content="1280" />
    <meta property="og:image:height" content="800" />

    <link rel="icon" type="image/x-icon" href="<?= $logo ?>">
    <link rel="apple-touch-icon" sizes="180x180" href="<?= $logo ?>" />

    <meta property="og:type" content="<?= $ogType ?>" />

    <?php foreach ($jsonLdBlocks as $jsonLd): ?>
    <script type="application/ld+json"><?= json_encode($jsonLd, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT) ?></script>
    <?php endforeach; ?>

    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no" />
    <meta name="csrf-token" content="<?= htmlspecialchars(\App\Core\Session::csrfToken(), ENT_QUOTES, 'UTF-8') ?>" />
    <meta name="app-url-base" content="<?= htmlspecialchars(\App\Core\Request::url('/'), ENT_QUOTES, 'UTF-8') ?>" />

    <link rel="stylesheet" href="<?= htmlspecialchars(\App\Core\Request::url('/assets/css/base.css'), ENT_QUOTES, 'UTF-8') ?>" />
    <link rel="stylesheet" href="<?= htmlspecialchars(\App\Core\Request::url('/assets/css/app.css'), ENT_QUOTES, 'UTF-8') ?>" />
    <link rel="stylesheet" href="<?= htmlspecialchars(\App\Core\Request::url('/assets/css/erp-panlasang.css'), ENT_QUOTES, 'UTF-8') ?>" />
    <link rel="stylesheet" href="<?= htmlspecialchars(\App\Core\Request::url('/assets/css/themes/default.css'), ENT_QUOTES, 'UTF-8') ?>" />
    <link rel="stylesheet" href="<?= htmlspecialchars(\App\Core\Request::url('/assets/css/themes/lyra.css'), ENT_QUOTES, 'UTF-8') ?>" />
    <link rel="stylesheet" href="<?= htmlspecialchars(\App\Core\Request::url('/assets/css/themes/hiraya.css'), ENT_QUOTES, 'UTF-8') ?>" />
    <link rel="stylesheet" href="<?= htmlspecialchars(\App\Core\Request::url('/assets/css/themes/katipunan.css'), ENT_QUOTES, 'UTF-8') ?>" />
    <script src="<?= htmlspecialchars(\App\Core\Request::url('/assets/css/theme-engine.js'), ENT_QUOTES, 'UTF-8') ?>"></script>
    <script defer src="<?= htmlspecialchars(\App\Core\Request::url('/assets/js/app.js'), ENT_QUOTES, 'UTF-8') ?>"></script>
</head>
