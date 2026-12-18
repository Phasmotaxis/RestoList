<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Database;
use App\Core\ListQuery;
use App\Core\Request;
use App\Core\Response;
use App\Services\PlatformLockdown;

/**
 * Public venue discovery: directory search, filters, and venue detail payloads.
 */
class DiscoveryController
{
    private const SORT_ALLOWLIST = [
        'name' => 't.name',
        'cuisine_type' => 't.cuisine',
        'city' => 't.location',
        'price_tier' => 't.price_tier',
        'created_at' => 't.created_at',
    ];

    private const BLOCKING_TABLE_STATUSES = ['occupied', 'seated', 'cleaning', 'turnaround', 'unavailable', 'maintenance'];

    private function isJsonRequest(): bool
    {
        return (strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false)
            || (isset($_GET['format']) && $_GET['format'] === 'json');
    }

    public function index(Request $request, Response $response): void
    {
        $pdo = Database::getConnection();
        $isDirectory = str_starts_with($request->getPath(), '/restaurants');
        $q = trim((string) ($request->getParam('q') ?? ''));
        $cuisine = trim((string) ($request->getParam('cuisine') ?? ''));
        $dietaryList = array_values(array_unique(array_filter(
            array_map('trim', explode(',', (string) ($request->getParam('dietary') ?? ''))),
            static fn(string $v): bool => $v !== ''
        )));
        $date = trim((string) ($request->getParam('date') ?? ''));
        $partySize = (int) ($request->getParam('party_size') ?? 0);
        $minCapacity = (int) ($request->getParam('min_capacity') ?? 0);
        $priceTier = (int) ($request->getParam('price') ?? $request->getParam('price_tier') ?? 0);
        if ($priceTier < 1 || $priceTier > 4) {
            $priceTier = 0;
        }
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

        $where = ['t.is_active = 1', self::listedClause('t')];
        $params = [];
        $likeEscape = static fn(string $v): string => '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $v) . '%';

        if ($q !== '') {
            $where[] = "(t.name LIKE :q_name ESCAPE '!' OR t.subdomain LIKE :q_sub ESCAPE '!' OR t.cuisine LIKE :q_cuisine ESCAPE '!' OR t.location LIKE :q_loc ESCAPE '!')";
            $params[':q_name'] = $likeEscape($q);
            $params[':q_sub'] = $likeEscape($q);
            $params[':q_cuisine'] = $likeEscape($q);
            $params[':q_loc'] = $likeEscape($q);
        }
        if ($cuisine !== '') {
            $where[] = 'LOWER(t.cuisine) = LOWER(:cuisine)';
            $params[':cuisine'] = $cuisine;
        }
        if ($priceTier > 0) {
            $where[] = 't.price_tier = :price_tier';
            $params[':price_tier'] = $priceTier;
        }
        $capNeed = max($partySize, $minCapacity);
        if ($capNeed > 0) {
            $where[] = 'EXISTS (SELECT 1 FROM dining_tables dt WHERE dt.org_id = t.id AND dt.archived_at IS NULL AND dt.capacity >= :cap_need)';
            $params[':cap_need'] = $capNeed;
        }
        foreach ($dietaryList as $di => $dietaryTag) {
            $dKey = ':dietary_' . $di;
            $where[] = "EXISTS (SELECT 1 FROM menu_items mi WHERE mi.org_id = t.id AND mi.is_available = 1 AND mi.dietary_tags LIKE {$dKey} ESCAPE '!')";
            $params[$dKey] = $likeEscape($dietaryTag);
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

        $query = "SELECT t.id, t.name, t.subdomain, t.created_at, t.cuisine, t.location, t.phone, t.operating_hours, t.parking, t.bio, t.price_tier
                  FROM tenants t WHERE {$whereSql} ORDER BY {$sortCol} {$sortDir} LIMIT :limit OFFSET :offset";
        $stmt = $pdo->prepare($query);
        foreach ($params as $k => $v) {
            $stmt->bindValue($k, $v);
        }
        $stmt->bindValue(':limit', $perPage, \PDO::PARAM_INT);
        $stmt->bindValue(':offset', $offset, \PDO::PARAM_INT);
        $stmt->execute();
        $restaurants = $stmt->fetchAll() ?: [];

        $data = [];
        foreach ($restaurants as $rest) {
            $orgId = $rest['id'];
            $revStmt = $pdo->prepare('SELECT COUNT(*) as cnt, AVG(rating) as avg_rating FROM reviews WHERE org_id = :org_id AND approved = 1');
            $revStmt->execute([':org_id' => $orgId]);
            $revStats = $revStmt->fetch() ?: [];
            $avgRating = round((float) ($revStats['avg_rating'] ?? 0.0), 1);
            $reviewCount = (int) ($revStats['cnt'] ?? 0);

            $tagStmt = $pdo->prepare('SELECT DISTINCT dietary_tags FROM menu_items WHERE org_id = :org_id AND is_available = 1 AND dietary_tags IS NOT NULL');
            $tagStmt->execute([':org_id' => $orgId]);
            $dietaryTags = [];
            foreach ($tagStmt->fetchAll() ?: [] as $row) {
                foreach (array_map('trim', explode(',', (string) $row['dietary_tags'])) as $tag) {
                    if ($tag !== '' && !in_array($tag, $dietaryTags, true)) {
                        $dietaryTags[] = $tag;
                    }
                }
            }

            $hasAvailability = true;
            $checkDate = $date !== '' ? $date : ($slotTime !== null ? (new \DateTime('now', new \DateTimeZone('Asia/Manila')))->format('Y-m-d') : '');
            if ($checkDate !== '' && $partySize > 0) {
                $hasAvailability = $slotTime !== null
                    ? $this->checkSlotAvailability($orgId, $checkDate, $partySize, $slotTime)
                    : $this->checkDateAvailability($orgId, $checkDate, $partySize);
                if (!$hasAvailability) {
                    continue;
                }
            }

            $data[] = [
                'id' => $rest['id'],
                'name' => $rest['name'],
                'subdomain' => $rest['subdomain'],
                'cuisine' => (string) ($rest['cuisine'] ?? 'Contemporary Dining'),
                'location' => (string) ($rest['location'] ?? 'Metro Manila'),
                'phone' => (string) ($rest['phone'] ?? ''),
                'operating_hours' => (string) ($rest['operating_hours'] ?? '11:00 - 22:00 PHT'),
                'parking' => (string) ($rest['parking'] ?? ''),
                'bio' => trim((string) ($rest['bio'] ?? '')),
                'price_tier' => (int) ($rest['price_tier'] ?? 2),
                'average_rating' => $avgRating,
                'review_count' => $reviewCount,
                'dietary_tags' => $dietaryTags,
                'has_availability' => $hasAvailability,
                'cover' => $this->coverFor($rest['subdomain'] ?? '', $rest['cuisine'] ?? ''),
            ];
        }

        if ($this->isJsonRequest()) {
            $response->json([
                'data' => $data,
                'pagination' => ['page' => $page, 'per_page' => $perPage, 'total' => $total, 'pages' => $totalPages],
            ]);
            return;
        }

        $directoryPath = '/restaurants';
        $directoryLabel = 'Venue Directory';
        $title = $directoryLabel;
        $maintenanceMode = PlatformLockdown::isMaintenance();
        $cuisineOptions = $this->distinctValues('cuisine');
        $seo = [
            'title' => 'Find a table tonight | Panlasang Pinoy',
            'description' => 'Search restaurants by cuisine, neighborhood, price tier, and open time slots, then reserve a table in under a minute.',
            'canonical' => \App\Core\Request::url($directoryPath),
            'type' => 'website',
        ];
        require_once __DIR__ . '/../Views/customer/discover.php';
    }

    public function directory(Request $request, Response $response): void
    {
        $this->index($request, $response);
    }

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

    public function show(Request $request, Response $response): void
    {
        $id = $request->getParam('id') ?? $request->getParam('restaurant_id');
        if (!$id) {
            if ($this->isJsonRequest()) {
                $response->json(['error' => 'Restaurant ID is required'], 400);
                return;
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
                return;
            }
            $response->setStatusCode(404);
            require_once __DIR__ . '/../Views/errors/404.php';
            return;
        }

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
            $response->redirect($target, 301);
            return;
        }

        $orgId = $restaurant['id'];
        $revStmt = $pdo->prepare('SELECT r.id, r.rating, r.comment, r.created_at, r.restaurant_response, r.response_at, u.first_name, u.last_name FROM reviews r LEFT JOIN users u ON r.customer_id = u.id WHERE r.org_id = :org_id AND r.approved = 1 ORDER BY r.created_at DESC LIMIT 25');
        $revStmt->execute([':org_id' => $orgId]);
        $reviews = $revStmt->fetchAll() ?: [];

        $avgStmt = $pdo->prepare('SELECT COUNT(*) as cnt, AVG(rating) as avg_rating FROM reviews WHERE org_id = :org_id AND approved = 1');
        $avgStmt->execute([':org_id' => $orgId]);
        $avgRow = $avgStmt->fetch() ?: [];
        $avgRating = round((float) ($avgRow['avg_rating'] ?? 0.0), 1);
        $reviewCount = (int) ($avgRow['cnt'] ?? 0);

        $menuStmt = $pdo->prepare('SELECT id, name, description, price_centavos, category, dietary_tags, allergen_tags, is_available FROM menu_items WHERE org_id = :org_id AND is_available = 1 AND archived_at IS NULL ORDER BY COALESCE(category, \'Menu\') ASC, name ASC');
        $menuStmt->execute([':org_id' => $orgId]);
        $menuItems = $menuStmt->fetchAll() ?: [];

        $tablesStmt = $pdo->prepare('SELECT t.id, t.label, t.capacity, t.is_combinable, t.status, z.name AS zone_name
            FROM dining_tables t LEFT JOIN dining_zones z ON t.zone_id = z.id
            WHERE t.org_id = :org_id AND t.archived_at IS NULL ORDER BY z.name ASC, t.capacity ASC, t.label ASC');
        $tablesStmt->execute([':org_id' => $orgId]);
        $tables = $tablesStmt->fetchAll() ?: [];

        $restaurantData = [
            'id' => $restaurant['id'],
            'name' => $restaurant['name'],
            'subdomain' => $restaurant['subdomain'],
            'cuisine' => (string) ($restaurant['cuisine'] ?? 'Contemporary Dining'),
            'location' => (string) ($restaurant['location'] ?? 'Metro Manila'),
            'phone' => (string) ($restaurant['phone'] ?? ''),
            'operating_hours' => (string) ($restaurant['operating_hours'] ?? '11:00 - 22:00 PHT'),
            'parking' => (string) ($restaurant['parking'] ?? ''),
            'bio' => trim((string) ($restaurant['bio'] ?? '')),
            'price_tier' => (int) ($restaurant['price_tier'] ?? 2),
            'min_party_size' => (int) ($restaurant['min_party_size'] ?? 1),
            'max_party_size' => (int) ($restaurant['max_party_size'] ?? 20),
            'average_rating' => $avgRating,
            'review_count' => $reviewCount,
            'reviews' => $reviews,
            'menu_preview' => $menuItems,
            'tables' => $tables,
            'maintenance_mode' => PlatformLockdown::isMaintenance(),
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
        $seo = [
            'title' => $restaurantName . ' | ' . $cuisine . ' in ' . $location,
            'description' => $restaurantName . ' in ' . $location . '. ' . $cuisine . '. View the menu, pick a table, and book online.',
            'canonical' => \App\Core\Request::url($canonicalPath),
            'type' => 'restaurant',
            'image' => \App\Core\Request::url($coverPath),
            'jsonld' => [$this->restaurantJsonLd($restaurantData, $canonicalPath, $coverPath)],
        ];
        $title = $restaurantName;
        require_once __DIR__ . '/../Views/customer/restaurant.php';
    }

    public function search(Request $request, Response $response): void
    {
        $this->index($request, $response);
    }

    private function tableStatusClause(string $alias): string
    {
        return Database::columnExists('dining_tables', 'status')
            ? " AND COALESCE({$alias}.status, 'available') NOT IN ('occupied','seated','cleaning','turnaround','unavailable','maintenance')"
            : '';
    }

    private function checkDateAvailability(string $orgId, string $date, int $partySize): bool
    {
        $pdo = Database::getConnection();
        $tableStmt = $pdo->prepare('SELECT id, capacity, is_combinable FROM dining_tables WHERE org_id = :org_id AND archived_at IS NULL' . $this->tableStatusClause('dining_tables'));
        $tableStmt->execute([':org_id' => $orgId]);
        $tables = $tableStmt->fetchAll() ?: [];
        $singleCap = 0;
        $combCap = 0;
        foreach ($tables as $tbl) {
            if ((int) $tbl['capacity'] >= $partySize) {
                return true;
            }
            if ((int) ($tbl['is_combinable'] ?? 0) === 1) {
                $combCap += (int) $tbl['capacity'];
            }
        }
        return $combCap >= $partySize;
    }

    private function checkSlotAvailability(string $orgId, string $date, int $partySize, string $timeHhmm): bool
    {
        $pdo = Database::getConnection();
        if (preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $date, $dm) !== 1 || !checkdate((int) $dm[2], (int) $dm[3], (int) $dm[1])) {
            return true;
        }
        $phtTz = new \DateTimeZone('Asia/Manila');
        $utcTz = new \DateTimeZone('UTC');
        try {
            $slotPht = new \DateTime("{$date} {$timeHhmm}:00", $phtTz);
        } catch (\Throwable $e) {
            return true;
        }
        $slotStartUtc = (clone $slotPht)->setTimezone($utcTz)->format('Y-m-d H:i:s');

        $tableStmt = $pdo->prepare('SELECT id, capacity, is_combinable FROM dining_tables WHERE org_id = :org_id AND archived_at IS NULL' . $this->tableStatusClause('dining_tables'));
        $tableStmt->execute([':org_id' => $orgId]);
        $tables = $tableStmt->fetchAll() ?: [];
        $occStmt = $pdo->prepare('SELECT table_id FROM reservation_slots WHERE org_id = :org_id AND slot_start_utc = :slot');
        $occStmt->execute([':org_id' => $orgId, ':slot' => $slotStartUtc]);
        $occupied = [];
        foreach ($occStmt->fetchAll() ?: [] as $row) {
            $occupied[$row['table_id']] = true;
        }
        $freeCombCap = 0;
        foreach ($tables as $tbl) {
            if (isset($occupied[$tbl['id']])) {
                continue;
            }
            if ((int) $tbl['capacity'] >= $partySize) {
                return true;
            }
            if ((int) ($tbl['is_combinable'] ?? 0) === 1) {
                $freeCombCap += (int) $tbl['capacity'];
            }
        }
        return $freeCombCap >= $partySize;
    }

    /** @return list<string> */
    private function distinctValues(string $column): array
    {
        $allowed = ['cuisine', 'location'];
        if (!in_array($column, $allowed, true)) {
            return [];
        }
        try {
            $rows = Database::executeQuery("SELECT DISTINCT {$column} AS v FROM tenants WHERE is_active = 1 AND {$column} IS NOT NULL AND {$column} <> '' ORDER BY {$column}")->fetchAll() ?: [];
            return array_values(array_map(static fn(array $r): string => (string) $r['v'], $rows));
        } catch (\Throwable $e) {
            return [];
        }
    }

    private function coverFor(string $subdomain, string $cuisine): string
    {
        return '/assets/images/covers/' . rawurlencode($this->artKey($subdomain . '-' . $cuisine)) . '.svg';
    }

    private function artKey(string $seed): string
    {
        $map = ['ember-rye' => 'ember', 'miso-modern' => 'miso', 'casa-verde' => 'verde', 'tide-tamarind' => 'tide', 'ocho-coffee-lab' => 'ocho', 'saffron-courtyard' => 'saffron', 'nori-ash' => 'nori', 'banawe-noodle-bar' => 'noodle'];
        foreach ($map as $needle => $key) {
            if (str_contains(strtolower($seed), $needle)) {
                return $key;
            }
        }
        $all = array_values($map);
        return $all[abs(crc32(strtolower($seed))) % count($all)];
    }

    private static function listedClause(string $alias): string
    {
        static $hasListed = null;
        if ($hasListed === null) {
            $hasListed = Database::columnExists('tenants', 'is_listed');
        }
        return $hasListed ? "({$alias}.is_listed = 1 OR {$alias}.is_listed IS NULL)" : '1 = 1';
    }

    private function restaurantJsonLd(array $restaurantData, string $canonicalPath, string $coverPath): array
    {
        $origin = $this->absoluteOrigin();
        $schema = [
            '@context' => 'https://schema.org',
            '@type' => 'Restaurant',
            'name' => (string) ($restaurantData['name'] ?? ''),
            'servesCuisine' => (string) ($restaurantData['cuisine'] ?? ''),
            'url' => $origin . $canonicalPath,
            'image' => $origin . $coverPath,
            'address' => ['@type' => 'PostalAddress', 'addressLocality' => (string) ($restaurantData['location'] ?? ''), 'addressCountry' => 'PH'],
        ];
        $menuItems = is_array($restaurantData['menu_preview'] ?? null) ? $restaurantData['menu_preview'] : [];
        $schemas = [];
        foreach ($menuItems as $item) {
            $schemas[] = [
                '@type' => 'MenuItem',
                'name' => (string) ($item['name'] ?? ''),
                'offers' => ['@type' => 'Offer', 'price' => number_format(((int) ($item['price_centavos'] ?? 0)) / 100, 2, '.', ''), 'priceCurrency' => 'PHP'],
            ];
        }
        if ($schemas !== []) {
            $schema['hasMenu'] = ['@type' => 'Menu', 'hasMenuSection' => [['@type' => 'MenuSection', 'name' => 'Menu', 'hasMenuItem' => $schemas]]];
        }
        $rating = (float) ($restaurantData['average_rating'] ?? 0.0);
        $reviewCount = (int) ($restaurantData['review_count'] ?? 0);
        if ($reviewCount > 0 && $rating > 0) {
            $schema['aggregateRating'] = ['@type' => 'AggregateRating', 'ratingValue' => $rating, 'reviewCount' => $reviewCount, 'bestRating' => 5, 'worstRating' => 1];
        }
        return $schema;
    }

    private function absoluteOrigin(): string
    {
        $scheme = ((!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https')) ? 'https' : 'http';
        $host = preg_replace('/[^a-zA-Z0-9.\-:\[\]]/', '', (string) ($_SERVER['HTTP_HOST'] ?? 'localhost')) ?? 'localhost';
        return $scheme . '://' . $host . \App\Core\Request::getBasePath();
    }
}
