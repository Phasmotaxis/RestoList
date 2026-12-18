<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Database;
use App\Core\ListQuery;
use App\Core\Request;
use App\Core\Response;

/**
 * Discovery Controller: Restaurant browsing, search, and availability filtering.
 *
 * Provides public access for diners to discover dining venues across the multi-tenant platform.
 * Supports keyword search, cuisine filtering, dietary tag filtering (vegan, gluten-free, halal),
 * availability filtering (7-day window), and diner review aggregation.
 */
class DiscoveryController
{
    public const SORT_ALLOWLIST = [
        'name' => 't.name',
        'cuisine_type' => 'cuisine_type',
        'city' => 'city',
        'created_at' => 't.created_at',
    ];

    /**
     * Helper: Detect JSON request format (Accept header or ?format=json).
     *
     * @return bool True if Accept header contains application/json or ?format=json parameter present.
     */
    private function isJsonRequest(): bool
    {
        return (strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false) || (isset($_GET['format']) && $_GET['format'] === 'json');
    }

    /**
     * List active restaurants with search, cuisine, dietary, and availability filtering.
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function index(Request $request, Response $response): void
    {
        $pdo = Database::getConnection();
        // /restaurants is the canonical public directory; /discover remains a
        // legacy alias whose canonical tag always points at /restaurants.
        $isDirectory = str_starts_with($request->getPath(), '/restaurants');
        // Request layer returns raw UTF-8 input; values are parameterized below
        // and escaped again at render time, so no decode step is needed here.
        $q = trim((string) ($request->getParam('q') ?? ''));
        $cuisine = trim((string) ($request->getParam('cuisine') ?? ''));
        // Dietary accepts a comma-separated list (multi-select filter modal);
        // every selected tag must match an available menu item (AND semantics).
        $dietaryRaw = (string) ($request->getParam('dietary') ?? '');
        $dietaryList = array_values(array_unique(array_filter(
            array_map('trim', explode(',', $dietaryRaw)),
            static fn(string $v): bool => $v !== ''
        )));
        $date = trim((string) ($request->getParam('date') ?? ''));
        $partySize = (int) ($request->getParam('party_size') ?? 0);
        // Preferred time (HH:MM, PHT) — normalized to a 15-minute slot inside
        // the posted 11:00-22:00 window, mirroring SlotAvailabilityController.
        // Invalid or out-of-window values disable the time filter.
        $time = trim((string) ($request->getParam('time') ?? ''));
        $slotTime = null;
        if (preg_match('/^(\d{1,2}):(\d{2})$/', $time, $tm) === 1) {
            $th = (int) $tm[1];
            $tmin = intdiv((int) $tm[2], 15) * 15;
            $mins = $th * 60 + $tmin;
            if ($th >= 0 && $th <= 23 && $mins >= 660 && $mins <= 1320) {
                $slotTime = sprintf('%02d:%02d', $th, $tmin);
            }
        }
        $page = max(1, (int) ($request->getParam('page') ?? 1));
        $perPage = max(1, min(100, (int) ($request->getParam('per_page') ?? 20)));
        $offset = ($page - 1) * $perPage;

        // Public marketplace only lists tenants flagged is_listed (NULL tolerated
        // for rows predating the column; listedClause() no-ops if column absent).
        $where = ['t.is_active = 1', self::listedClause('t')];
        $params = [];

        if ($q !== '') {
            $where[] = "(t.name LIKE :q_name ESCAPE '!' OR t.subdomain LIKE :q_sub ESCAPE '!')";
            $like = '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $q) . '%';
            $params[':q_name'] = $like;
            $params[':q_sub'] = $like;

            // Compact match so "dostres"/"dos-tres" still find "Dos Tres"
            $compactQ = preg_replace('/[^a-z0-9]/', '', strtolower($q)) ?? '';
            if ($compactQ !== '') {
                $where[count($where) - 1] = "((t.name LIKE :q_name ESCAPE '!' OR t.subdomain LIKE :q_sub ESCAPE '!') OR REPLACE(REPLACE(LOWER(t.name), ' ', ''), '-', '') LIKE :q_name_c ESCAPE '!' OR REPLACE(REPLACE(LOWER(t.subdomain), ' ', ''), '-', '') LIKE :q_sub_c ESCAPE '!')";
                $compactLike = '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $compactQ) . '%';
                $params[':q_name_c'] = $compactLike;
                $params[':q_sub_c'] = $compactLike;
            }
        }

        foreach ($dietaryList as $di => $dietaryTag) {
            $dKey = ':dietary_' . $di;
            $where[] = "EXISTS (SELECT 1 FROM menu_items mi WHERE mi.org_id = t.id AND mi.is_available = 1 AND mi.dietary_tags LIKE {$dKey} ESCAPE '!')";
            $params[$dKey] = '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $dietaryTag) . '%';
        }

        $whereSql = implode(' AND ', $where);

        $countStmt = $pdo->prepare("SELECT COUNT(*) as total FROM tenants t WHERE {$whereSql}");
        $countStmt->execute($params);
        $total = (int) ($countStmt->fetch()['total'] ?? 0);
        $totalPages = (int) ceil($total / $perPage);

        $sort = ListQuery::str($_GET['sort'] ?? $request->getParam('sort') ?? '');
        $dir = strtoupper(ListQuery::str($_GET['dir'] ?? $request->getParam('dir') ?? 'ASC'));
        $sortDir = ($dir === 'DESC') ? 'DESC' : 'ASC';
        $sortCol = self::SORT_ALLOWLIST[$sort] ?? self::SORT_ALLOWLIST['name'];
        $orderBy = "{$sortCol} {$sortDir}";

        $query = "SELECT t.id, t.name, t.subdomain, t.created_at, '' as cuisine_type, '' as city FROM tenants t WHERE {$whereSql} ORDER BY {$orderBy} LIMIT :limit OFFSET :offset";
        $stmt = $pdo->prepare($query);
        foreach ($params as $k => $v) {
            $stmt->bindValue($k, $v);
        }
        $stmt->bindValue(':limit', $perPage, \PDO::PARAM_INT);
        $stmt->bindValue(':offset', $offset, \PDO::PARAM_INT);
        $stmt->execute();
        $restaurants = $stmt->fetchAll();

        $data = [];
        foreach ($restaurants as $rest) {
            $orgId = $rest['id'];

            // Fetch review stats
            $revStmt = $pdo->prepare('SELECT COUNT(*) as cnt, AVG(rating) as avg_rating FROM reviews WHERE org_id = :org_id AND approved = 1');
            $revStmt->execute([':org_id' => $orgId]);
            $revStats = $revStmt->fetch();
            $avgRating = round((float) ($revStats['avg_rating'] ?? 0.0), 1);
            $reviewCount = (int) ($revStats['cnt'] ?? 0);

            // Fetch distinct dietary tags from available menu items
            $tagStmt = $pdo->prepare('SELECT DISTINCT dietary_tags FROM menu_items WHERE org_id = :org_id AND is_available = 1 AND dietary_tags IS NOT NULL');
            $tagStmt->execute([':org_id' => $orgId]);
            $rawTags = $tagStmt->fetchAll();
            $dietaryTags = [];
            foreach ($rawTags as $row) {
                if (!empty($row['dietary_tags'])) {
                    $tags = array_map('trim', explode(',', $row['dietary_tags']));
                    foreach ($tags as $tag) {
                        if ($tag !== '' && !in_array($tag, $dietaryTags, true)) {
                            $dietaryTags[] = $tag;
                        }
                    }
                }
            }

            // Derive cuisine tag from name/subdomain keywords
            $cuisineName = self::deriveCuisine((string) $rest['name'], (string) ($rest['subdomain'] ?? ''));

            // Availability check if date and party_size specified. When a
            // valid preferred time is present, verify a real bookable slot at
            // that PHT instant (same semantics as /discover/:id/availability);
            // otherwise fall back to the capacity-only date check.
            $hasAvailability = true;
            $checkDate = $date !== '' ? $date : ($slotTime !== null ? date('Y-m-d') : '');
            if ($checkDate !== '' && $partySize > 0) {
                $hasAvailability = $slotTime !== null
                    ? $this->checkSlotAvailability($orgId, $checkDate, $partySize, $slotTime)
                    : $this->checkDateAvailability($orgId, $checkDate, $partySize);
            }

            if (!$hasAvailability && $checkDate !== '' && $partySize > 0) {
                continue;
            }

            $data[] = [
                'id' => $rest['id'],
                'name' => $rest['name'],
                'subdomain' => $rest['subdomain'],
                'cuisine' => $cuisineName,
                'location' => !empty($rest['location']) ? (string)$rest['location'] : 'Main Dining District, Cavite',
                'phone' => !empty($rest['phone']) ? (string)$rest['phone'] : '+63 46 415 0010',
                'operating_hours' => !empty($rest['operating_hours']) ? (string)$rest['operating_hours'] : '11:00 AM – 10:00 PM PHT',
                'parking' => !empty($rest['parking']) ? (string)$rest['parking'] : 'On-site guest parking available',
                'average_rating' => $avgRating,
                'review_count' => $reviewCount,
                'dietary_tags' => $dietaryTags,
                'has_availability' => $hasAvailability,
            ];
        }

        if ($cuisine !== '') {
            $data = array_values(array_filter($data, fn($item) => strcasecmp($item['cuisine'], $cuisine) === 0));
        }

        if ($this->isJsonRequest()) {
            $response->json([
                'data' => $data,
                'pagination' => [
                    'page' => $page,
                    'per_page' => $perPage,
                    'total' => $total,
                    'pages' => $totalPages,
                ],
            ]);
            return;
        }

        $directoryPath = '/restaurants';
        $directoryLabel = $isDirectory ? 'Restaurant Directory' : 'Restaurant Discovery';
        $title = $directoryLabel . ' - Customer Portal';
        $seo = [
            'title' => $directoryLabel . ' — ' . 'Panlasang Pinoy',
            'description' => $isDirectory
                ? 'Browse every listed Filipino restaurant on Panlasang Pinoy — inasal, lechon, pulutan, and more. Filter by cuisine, location, and live availability.'
                : 'Discover and book Filipino restaurants near you — adobo, sinigang, inihaw, kakanin, and more on Panlasang Pinoy.',
            'canonical' => \App\Core\Request::url($directoryPath),
            'type' => 'website',
        ];
        require_once __DIR__ . '/../Views/customer/discover.php';
    }

    /**
     * Public restaurant directory (SEO slug surface for /restaurants).
     *
     * Thin wrapper over index(): identical filtering, canonical points at
     * /restaurants so search engines index the semantic directory URL.
     *
     * Route: GET /restaurants
     */
    public function directory(Request $request, Response $response): void
    {
        $this->index($request, $response);
    }

    /**
     * Resolve a restaurant by its public slug (/restaurants/:slug).
     *
     * Delegates to show(), which already matches tenants by id OR subdomain.
     *
     * Route: GET /restaurants/:slug
     */
    public function showBySlug(Request $request, Response $response, array $params = []): void
    {
        $slug = trim((string) ($params['slug'] ?? $request->getParam('slug') ?? ''));
        if ($slug === '') {
            $response->setStatusCode(404);
            require_once __DIR__ . '/../Views/errors/404.php';
            return;
        }
        $request->setParams(['id' => $slug, '_slug_route' => true]);
        $this->show($request, $response);
    }

    /**
     * Show single restaurant details, operating hours, phone, parking, and approved reviews.
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function show(Request $request, Response $response): void
    {
        $id = $request->getParam('id') ?? $request->getParam('restaurant_id');
        if (!$id) {
            if ($this->isJsonRequest()) {
                $response->json(['error' => 'Restaurant ID is required'], 400);
            }
            $response->setStatusCode(400);
            return;
        }

        $pdo = Database::getConnection();
        $stmt = $pdo->prepare('SELECT * FROM tenants WHERE (id = :id OR subdomain = :id) AND is_active = 1 AND (is_listed = 1 OR is_listed IS NULL)');
        $stmt->execute([':id' => $id]);
        $restaurant = $stmt->fetch();

        if (!$restaurant) {
            if ($this->isJsonRequest()) {
                $response->json(['error' => 'Restaurant not found'], 404);
            }
            $response->setStatusCode(404);
            require_once __DIR__ . '/../Views/errors/404.php';
            return;
        }

        // Canonical SEO surface: HTML page views always live at
        // /restaurants/{subdomain}. Legacy /discover/{id|slug} URLs and
        // non-canonical /restaurants/{tenant-id} URLs get a permanent
        // redirect; JSON API consumers keep the legacy contract.
        $publicSlug = trim((string) ($restaurant['subdomain'] ?? ''));
        $requestedKey = (string) $id;
        $isCanonicalSlugRoute = (bool) $request->getParam('_slug_route')
            && ($publicSlug === '' || strcasecmp($requestedKey, $publicSlug) === 0);
        if (!$this->isJsonRequest() && !$isCanonicalSlugRoute) {
            $targetSlug = $publicSlug !== '' ? $publicSlug : $requestedKey;
            $target = '/restaurants/' . rawurlencode($targetSlug);
            $qs = (string) ($_SERVER['QUERY_STRING'] ?? '');
            if ($qs !== '') {
                $target .= '?' . $qs;
            }
            $response->setStatusCode(301);
            $response->redirect($target);
            return;
        }

        $orgId = $restaurant['id'];

        // Reviews
        $revStmt = $pdo->prepare('SELECT r.id, r.rating, r.comment, r.created_at, r.restaurant_response, r.response_at, u.first_name, u.last_name FROM reviews r LEFT JOIN users u ON r.customer_id = u.id WHERE r.org_id = :org_id AND r.approved = 1 ORDER BY r.created_at DESC LIMIT 25');
        $revStmt->execute([':org_id' => $orgId]);
        $reviews = $revStmt->fetchAll();

        // Rating average
        $avgStmt = $pdo->prepare('SELECT COUNT(*) as cnt, AVG(rating) as avg_rating FROM reviews WHERE org_id = :org_id AND approved = 1');
        $avgStmt->execute([':org_id' => $orgId]);
        $avgRow = $avgStmt->fetch();
        $avgRating = round((float) ($avgRow['avg_rating'] ?? 0.0), 1);
        $reviewCount = (int) ($avgRow['cnt'] ?? 0);

        // Menu preview
        $menuStmt = $pdo->prepare('SELECT id, name, description, price_centavos, dietary_tags, allergen_tags, is_available FROM menu_items WHERE org_id = :org_id AND is_available = 1 AND archived_at IS NULL ORDER BY name ASC LIMIT 10');
        $menuStmt->execute([':org_id' => $orgId]);
        $menuItems = $menuStmt->fetchAll();

        $restaurantData = [
            'id' => $restaurant['id'],
            'name' => $restaurant['name'],
            'subdomain' => $restaurant['subdomain'],
            'cuisine' => !empty($restaurant['cuisine']) ? (string)$restaurant['cuisine'] : (!empty($restaurant['cuisine_type']) ? (string)$restaurant['cuisine_type'] : (str_contains($restaurant['name'], 'Pizza') ? 'Italian' : 'Contemporary Dining')),
            'location' => !empty($restaurant['location']) ? (string)$restaurant['location'] : 'Main Campus Square, Cavite',
            'phone' => !empty($restaurant['phone']) ? (string)$restaurant['phone'] : '+63 46 415 0010',
            'operating_hours' => !empty($restaurant['operating_hours']) ? (string)$restaurant['operating_hours'] : '11:00 AM – 10:00 PM PHT',
            'parking' => !empty($restaurant['parking']) ? (string)$restaurant['parking'] : 'Dedicated customer parking lot and bicycle racks available',
            'bio' => trim((string) ($restaurant['bio'] ?? '')),
            'average_rating' => $avgRating,
            'review_count' => $reviewCount,
            'reviews' => $reviews,
            'menu_preview' => $menuItems,
        ];

        if ($this->isJsonRequest()) {
            $response->json($restaurantData, 200);
            return;
        }

        require_once __DIR__ . '/../Views/partials/restaurant_helpers.php';
        $canonicalSlug = trim((string) ($restaurant['subdomain'] ?? ''));
        $canonicalPath = '/restaurants/' . rawurlencode($canonicalSlug !== '' ? $canonicalSlug : (string) $restaurant['id']);
        $coverPath = eims_restaurant_cover($restaurantData);

        $restaurantName = (string) $restaurant['name'];
        $cuisine = (string) $restaurantData['cuisine'];
        $location = (string) $restaurantData['location'];
        $rating = (float) $restaurantData['average_rating'];
        $reviewCount = (int) $restaurantData['review_count'];

        $description = $restaurantName . ' — ' . $cuisine . ' in ' . $location . '.';
        if ($reviewCount > 0) {
            $description .= ' Rated ' . number_format($rating, 1) . '/5 from ' . $reviewCount . ' reviews.';
        }
        $description .= ' Book a table on Panlasang Pinoy.';

        $title = $restaurantName . ' — ' . $cuisine . ' in ' . $location . ' | Panlasang Pinoy';
        $seo = [
            'title' => $title,
            'description' => $description,
            'canonical' => \App\Core\Request::url($canonicalPath),
            'type' => 'restaurant',
            'image' => \App\Core\Request::url($coverPath),
            'jsonld' => [$this->restaurantJsonLd($restaurantData, $canonicalPath, $coverPath)],
        ];
        require_once __DIR__ . '/../Views/customer/restaurant.php';
    }

    /**
     * Search restaurants endpoint (alias to index).
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function search(Request $request, Response $response): void
    {
        $this->index($request, $response);
    }

    /**
     * Check if a restaurant has at least one free slot on a specific date for a given party size.
     *
     * @param string $orgId Organization identifier.
     * @param string $date Date string (YYYY-MM-DD).
     * @param int $partySize Number of guests.
     *
     * @return bool True if available slots exist.
     */
    private function checkDateAvailability(string $orgId, string $date, int $partySize): bool
    {
        $pdo = Database::getConnection();

        // Check tables with sufficient capacity
        $tableStmt = $pdo->prepare('SELECT id FROM dining_tables WHERE org_id = :org_id AND capacity >= :capacity AND archived_at IS NULL');
        $tableStmt->execute([':org_id' => $orgId, ':capacity' => $partySize]);
        $tables = $tableStmt->fetchAll();

        if (empty($tables)) {
            // Check combinable tables
            $combStmt = $pdo->prepare('SELECT SUM(capacity) as total_cap FROM dining_tables WHERE org_id = :org_id AND is_combinable = 1 AND archived_at IS NULL');
            $combStmt->execute([':org_id' => $orgId]);
            $combCap = (int) ($combStmt->fetch()['total_cap'] ?? 0);
            if ($combCap < $partySize) {
                return false;
            }
        }

        return true;
    }

    /**
     * Check whether a restaurant can seat the party at one specific PHT
     * 15-minute slot on a given date — the same instant-level semantics as
     * SlotAvailabilityController::getSlots (free single table, else enough
     * free combinable capacity).
     *
     * @param string $orgId Tenant id.
     * @param string $date Y-m-d PHT wall date.
     * @param int $partySize Requested party size.
     * @param string $timeHhmm PHT slot start, HH:MM on a 15-minute boundary.
     *
     * @return bool True if at least one booking unit is free at that instant.
     */
    private function checkSlotAvailability(string $orgId, string $date, int $partySize, string $timeHhmm): bool
    {
        $pdo = Database::getConnection();

        if (preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $date, $dm) !== 1
            || !checkdate((int) $dm[2], (int) $dm[3], (int) $dm[1])) {
            return $this->checkDateAvailability($orgId, $date, $partySize);
        }

        // PHT wall instant -> UTC slot_start_utc (reservation_slots storage).
        $phtTz = new \DateTimeZone('Asia/Manila');
        $utcTz = new \DateTimeZone('UTC');
        try {
            $slotPht = new \DateTime("{$date} {$timeHhmm}:00", $phtTz);
        } catch (\Throwable $e) {
            return $this->checkDateAvailability($orgId, $date, $partySize);
        }
        $slotStartUtc = (clone $slotPht)->setTimezone($utcTz)->format('Y-m-d H:i:s');

        $tableStmt = $pdo->prepare('SELECT id, capacity, is_combinable FROM dining_tables WHERE org_id = :org_id AND archived_at IS NULL');
        $tableStmt->execute([':org_id' => $orgId]);
        $tables = $tableStmt->fetchAll() ?: [];

        $singleTables = [];
        $combinableTables = [];
        foreach ($tables as $tbl) {
            if ((int) $tbl['capacity'] >= $partySize) {
                $singleTables[] = $tbl;
            }
            if ((int) ($tbl['is_combinable'] ?? 0) === 1) {
                $combinableTables[] = $tbl;
            }
        }

        $occStmt = $pdo->prepare('SELECT table_id FROM reservation_slots WHERE org_id = :org_id AND slot_start_utc = :slot');
        $occStmt->execute([':org_id' => $orgId, ':slot' => $slotStartUtc]);
        $occupied = [];
        while ($row = $occStmt->fetch()) {
            $occupied[$row['table_id']] = true;
        }

        foreach ($singleTables as $tbl) {
            if (!isset($occupied[$tbl['id']])) {
                return true;
            }
        }

        $freeCombinableCap = 0;
        foreach ($combinableTables as $tbl) {
            if (!isset($occupied[$tbl['id']])) {
                $freeCombinableCap += (int) $tbl['capacity'];
            }
        }

        return $freeCombinableCap >= $partySize;
    }

    /**
     * Directory visibility clause honoring tenants.is_listed when present.
     *
     * Defensive against the concurrently-added is_listed column (migration 010):
     * falls back to a tautology when the column does not exist yet.
     */
    private static function listedClause(string $alias): string
    {
        static $hasListed = null;
        if ($hasListed === null) {
            $hasListed = Database::columnExists('tenants', 'is_listed');
        }
        return $hasListed ? "({$alias}.is_listed = 1 OR {$alias}.is_listed IS NULL)" : '1 = 1';
    }

    /**
     * Build a Schema.org Restaurant JSON-LD document for a restaurant detail page.
     *
     * @param array $restaurantData View model produced by show().
     * @param string $canonicalPath Canonical path (e.g. /restaurants/kokoks).
     * @param string $coverPath Local cover asset path.
     * @return array<string, mixed>
     */
    private function restaurantJsonLd(array $restaurantData, string $canonicalPath, string $coverPath): array
    {
        $origin = $this->absoluteOrigin();
        $schema = [
            '@context' => 'https://schema.org',
            '@type' => 'Restaurant',
            'name' => (string) ($restaurantData['name'] ?? ''),
            'servesCuisine' => (string) ($restaurantData['cuisine'] ?? 'Filipino'),
            'url' => $origin . $canonicalPath,
            'image' => $origin . $coverPath,
        ];

        $location = trim((string) ($restaurantData['location'] ?? ''));
        if ($location !== '') {
            $schema['address'] = [
                '@type' => 'PostalAddress',
                'addressLocality' => $location,
                'addressCountry' => 'PH',
            ];
        }

        $phone = trim((string) ($restaurantData['phone'] ?? ''));
        if ($phone !== '') {
            $schema['telephone'] = $phone;
        }

        $openingHours = $this->parseOpeningHours((string) ($restaurantData['operating_hours'] ?? ''));
        if ($openingHours !== null) {
            $schema['openingHoursSpecification'] = [$openingHours];
        }

        $menuItems = is_array($restaurantData['menu_preview'] ?? null) ? $restaurantData['menu_preview'] : [];
        $prices = [];
        $menuItemSchemas = [];
        foreach ($menuItems as $item) {
            $centavos = (int) ($item['price_centavos'] ?? 0);
            if ($centavos > 0) {
                $prices[] = $centavos;
            }
            $menuItemSchemas[] = [
                '@type' => 'MenuItem',
                'name' => (string) ($item['name'] ?? ''),
                'offers' => [
                    '@type' => 'Offer',
                    'price' => number_format($centavos / 100, 2, '.', ''),
                    'priceCurrency' => 'PHP',
                ],
            ];
        }
        if ($prices !== []) {
            $min = min($prices);
            $max = max($prices);
            $schema['priceRange'] = $min === $max
                ? '₱' . number_format($min / 100, 0)
                : '₱' . number_format($min / 100, 0) . '–₱' . number_format($max / 100, 0);
        }
        if ($menuItemSchemas !== []) {
            $schema['hasMenu'] = [
                '@type' => 'Menu',
                'hasMenuSection' => [[
                    '@type' => 'MenuSection',
                    'name' => 'Menu',
                    'hasMenuItem' => $menuItemSchemas,
                ]],
            ];
        }

        $rating = (float) ($restaurantData['average_rating'] ?? 0.0);
        $reviewCount = (int) ($restaurantData['review_count'] ?? 0);
        if ($reviewCount > 0 && $rating > 0) {
            $schema['aggregateRating'] = [
                '@type' => 'AggregateRating',
                'ratingValue' => $rating,
                'reviewCount' => $reviewCount,
                'bestRating' => 5,
                'worstRating' => 1,
            ];
        }

        return $schema;
    }

    /**
     * Parse "HH:MM - HH:MM" operating hours into an openingHoursSpecification.
     */
    private function parseOpeningHours(string $hours): ?array
    {
        if (preg_match('/(\d{1,2}):(\d{2})\s*[-–—]\s*(\d{1,2}):(\d{2})/', $hours, $m) !== 1) {
            return null;
        }
        $opens = sprintf('%02d:%s', (int) $m[1], $m[2]);
        $closes = sprintf('%02d:%s', (int) $m[3], $m[4]);
        if ((int) $m[1] > 23 || (int) $m[3] > 23 || (int) $m[2] > 59 || (int) $m[4] > 59) {
            return null;
        }
        return [
            '@type' => 'OpeningHoursSpecification',
            'dayOfWeek' => ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            'opens' => $opens,
            'closes' => $closes,
        ];
    }

    /**
     * Absolute origin (scheme://host[/base]) for JSON-LD URL fields.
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
        return $scheme . '://' . $host . \App\Core\Request::getBasePath();
    }

    /**
     * Derive a display cuisine tag from restaurant name/subdomain keywords.
     */
    private static function deriveCuisine(string $name, string $subdomain): string
    {
        $hay = strtolower($name . ' ' . $subdomain);
        return match (true) {
            str_contains($hay, 'inasal'), str_contains($hay, 'kokoks') => 'Inasal',
            str_contains($hay, 'lechon'), str_contains($hay, 'kripy') => 'Lechon',
            str_contains($hay, 'pandesal'), str_contains($hay, 'kape'), str_contains($hay, 'coffee') => 'Pandesal & Kape',
            str_contains($hay, 'wing') => 'Chicken Wings',
            str_contains($hay, 'samgyup'), str_contains($hay, 'bulgogi'), str_contains($hay, 'grill') => 'Grilled',
            str_contains($hay, 'adobo'), str_contains($hay, 'sinigang'), str_contains($hay, 'kare'),
            str_contains($hay, 'lutong'), str_contains($hay, 'dostres'), str_contains($hay, 'dos-tres') => 'Lutong Ulam',
            str_contains($hay, 'pizza'), str_contains($hay, 'italian') => 'Italian',
            str_contains($hay, 'bistro'), str_contains($hay, 'cafe') => 'Cafe',
            default => 'Filipino',
        };
    }
}
