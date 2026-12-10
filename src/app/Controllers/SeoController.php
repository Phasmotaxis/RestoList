<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Database;
use App\Core\Request;
use App\Core\Response;

/**
 * SEO Controller: dynamic sitemap.xml and robots.txt for the public surface.
 *
 * Emits crawl directives that keep token-bearing URLs (bookings, waitlists,
 * admin consoles, API endpoints) out of the index while exposing the public
 * restaurant directory and per-restaurant slug pages.
 */
class SeoController
{
    /**
     * Generate sitemap.xml listing static public pages and listed restaurants.
     *
     * Route: GET /sitemap.xml
     */
    public function sitemap(Request $request, Response $response): void
    {
        $origin = $this->absoluteOrigin();
        $urls = [];

        // Static public entries.
        $static = [
            ['loc' => '/', 'changefreq' => 'weekly', 'priority' => '1.0'],
            ['loc' => '/restaurants', 'changefreq' => 'daily', 'priority' => '0.9'],
            ['loc' => '/discover', 'changefreq' => 'daily', 'priority' => '0.8'],
            ['loc' => '/bookings/new', 'changefreq' => 'monthly', 'priority' => '0.6'],
        ];
        foreach ($static as $entry) {
            $urls[] = $entry + ['lastmod' => null];
        }

        // Listed restaurant slug pages (is_listed honored when column exists).
        try {
            $listed = Database::columnExists('tenants', 'is_listed')
                ? ' AND (is_listed = 1 OR is_listed IS NULL)'
                : '';
            $stmt = Database::executeQuery(
                "SELECT subdomain, updated_at, created_at FROM tenants WHERE is_active = 1{$listed} ORDER BY name ASC"
            );
            foreach ($stmt->fetchAll() as $row) {
                $slug = trim((string) ($row['subdomain'] ?? ''));
                if ($slug === '') {
                    continue;
                }
                $urls[] = [
                    'loc' => '/restaurants/' . rawurlencode($slug),
                    'lastmod' => $this->lastmod($row['updated_at'] ?? null) ?? $this->lastmod($row['created_at'] ?? null),
                    'changefreq' => 'weekly',
                    'priority' => '0.8',
                ];
            }
        } catch (\Throwable $e) {
            // Sitemap must degrade gracefully; static entries still emit.
        }

        $xml = '<?xml version="1.0" encoding="UTF-8"?>' . "\n"
            . '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' . "\n";
        foreach ($urls as $entry) {
            $xml .= "  <url>\n";
            // absoluteOrigin() already includes the deployment base path; loc is root-relative.
            $xml .= '    <loc>' . htmlspecialchars($origin . $entry['loc'], ENT_XML1 | ENT_QUOTES, 'UTF-8') . "</loc>\n";
            if (!empty($entry['lastmod'])) {
                $xml .= '    <lastmod>' . htmlspecialchars((string) $entry['lastmod'], ENT_XML1 | ENT_QUOTES, 'UTF-8') . "</lastmod>\n";
            }
            $xml .= '    <changefreq>' . htmlspecialchars((string) $entry['changefreq'], ENT_XML1 | ENT_QUOTES, 'UTF-8') . "</changefreq>\n";
            $xml .= '    <priority>' . htmlspecialchars((string) $entry['priority'], ENT_XML1 | ENT_QUOTES, 'UTF-8') . "</priority>\n";
            $xml .= "  </url>\n";
        }
        $xml .= '</urlset>' . "\n";

        if (!headers_sent()) {
            header('Content-Type: application/xml; charset=utf-8');
        }
        echo $xml;
        exit;
    }

    /**
     * Generate robots.txt allowing public surfaces and disallowing private/token routes.
     *
     * Route: GET /robots.txt
     */
    public function robots(Request $request, Response $response): void
    {
        $lines = [
            'User-agent: *',
            'Allow: /',
            'Disallow: /admin/',
            'Disallow: /superadmin/',
            'Disallow: /api/',
            'Disallow: /bookings/',
            'Disallow: /waitlist/',
            'Disallow: /customer/',
            'Disallow: /user/',
            'Disallow: /login',
            'Disallow: /logout',
            'Disallow: /verify-email',
            'Disallow: /invite/',
            'Disallow: /health',
            'Disallow: /diagnostics/',
            '',
            'Sitemap: ' . $this->absoluteOrigin() . '/sitemap.xml',
            '',
        ];

        if (!headers_sent()) {
            header('Content-Type: text/plain; charset=utf-8');
        }
        echo implode("\n", $lines);
        exit;
    }

    /**
     * Normalize a DB timestamp into W3C datetime (Y-m-d) for <lastmod>.
     */
    private function lastmod(mixed $value): ?string
    {
        if (!is_string($value) || trim($value) === '') {
            return null;
        }
        $ts = strtotime($value);
        return $ts === false ? null : date('Y-m-d', $ts);
    }

    /**
     * Absolute origin (scheme://host[/base]) matching partials/header.php.
     */
    private function absoluteOrigin(): string
    {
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
        return $scheme . '://' . $host . Request::getBasePath();
    }
}
