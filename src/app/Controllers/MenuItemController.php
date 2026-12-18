<?php

declare(strict_types=1);

namespace App\Controllers;

require_once __DIR__ . '/../Core/Database.php';
require_once __DIR__ . '/../Core/Audit.php';
require_once __DIR__ . '/../Core/Session.php';
require_once __DIR__ . '/../Middleware/RoleMiddleware.php';
require_once __DIR__ . '/../Services/VenueAccess.php';

use App\Core\Audit;
use App\Core\Database;
use App\Core\ListQuery;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Middleware\RoleMiddleware;
use App\Services\VenueAccess;

class MenuItemController
{
    private const SORT_ALLOWLIST = ['name' => 'm.name', 'price_centavos' => 'm.price_centavos', 'category' => 'm.category'];

    private function isJsonRequest(): bool
    {
        if (php_sapi_name() === 'cli') {
            return true;
        }
        return (strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false)
            || (strpos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') !== false)
            || (isset($_GET['format']) && $_GET['format'] === 'json');
    }

    private function getAuthorizedOrgId(Request $request, array $params = []): string
    {
        $requestedOrgId = (string) ($params['id'] ?? $request->getParam('id') ?? Session::get('tenant_id') ?? Session::get('org_id') ?? '');
        if ($requestedOrgId === '') {
            $requestedOrgId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
        }
        if ($requestedOrgId !== '' && !VenueAccess::canAccess($requestedOrgId)) {
            http_response_code(403);
            if ($this->isJsonRequest()) {
                header('Content-Type: application/json');
                echo json_encode(['error' => 'Forbidden', 'message' => 'Cross-tenant access prohibited']);
                exit;
            }
            require_once __DIR__ . '/../Views/errors/403.php';
            exit;
        }
        return $requestedOrgId;
    }

    public function index(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE, RoleMiddleware::ROLE_KITCHEN]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $q = trim((string) ($request->getParam('q') ?? ''));
        $category = trim((string) ($request->getParam('category') ?? ''));
        $sort = ListQuery::str($_GET['sort'] ?? $request->getParam('sort') ?? '');
        $dir = strtoupper(ListQuery::str($_GET['dir'] ?? $request->getParam('dir') ?? 'ASC'));
        $sortCol = self::SORT_ALLOWLIST[$sort] ?? self::SORT_ALLOWLIST['category'];
        $orderBy = $sortCol . ' ' . ($dir === 'DESC' ? 'DESC' : 'ASC');

        $where = ['m.org_id = :org_id', 'm.archived_at IS NULL'];
        $bindings = ['org_id' => $orgId];
        if ($q !== '') {
            $where[] = "(m.name LIKE :q ESCAPE '!' OR m.description LIKE :q ESCAPE '!')";
            $bindings['q'] = '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $q) . '%';
        }
        if ($category !== '') {
            $where[] = 'm.category = :category';
            $bindings['category'] = $category;
        }
        $items = Database::executeQuery(
            'SELECT m.* FROM menu_items m WHERE ' . implode(' AND ', $where) . " ORDER BY {$orderBy}",
            $bindings
        )->fetchAll() ?: [];
        foreach ($items as &$item) {
            $item['price_centavos'] = (int) $item['price_centavos'];
            $item['is_available'] = (int) $item['is_available'];
        }
        unset($item);
        $categories = array_values(array_unique(array_filter(array_map(
            static fn(array $row): string => (string) ($row['category'] ?? ''),
            $items
        ))));
        $orgName = (string) (Database::executeQuery('SELECT name FROM tenants WHERE id = :id', ['id' => $orgId])->fetch()['name'] ?? '');

        if ($this->isJsonRequest()) {
            $response->json(['org_id' => $orgId, 'data' => $items, 'count' => count($items)], 200);
            return;
        }
        $title = 'Menu';
        require_once __DIR__ . '/../Views/admin/menu_86.php';
    }

    public function list86(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE, RoleMiddleware::ROLE_KITCHEN]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $items = Database::executeQuery(
            "SELECT * FROM menu_items WHERE org_id = :org_id AND is_available = 0 AND archived_at IS NULL ORDER BY category ASC, name ASC",
            ['org_id' => $orgId]
        )->fetchAll() ?: [];
        if ($this->isJsonRequest()) {
            $response->json(['org_id' => $orgId, 'data' => $items, 'count' => count($items)], 200);
            return;
        }
        $title = '86 Board';
        require_once __DIR__ . '/../Views/admin/menu_86.php';
    }

    public function toggle86(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_KITCHEN]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $itemId = (string) ($params['item_id'] ?? $request->getParam('item_id') ?? '');
        $body = $request->getBody();
        $reason = trim((string) ($body['reason'] ?? ''));
        $item = Database::executeQuery('SELECT * FROM menu_items WHERE id = :id AND org_id = :org_id AND archived_at IS NULL', ['id' => $itemId, 'org_id' => $orgId])->fetch();
        if (!$item) {
            $response->json(['error' => 'Menu item not found'], 404);
            return;
        }
        $newStatus = ((int) $item['is_available'] === 1) ? 0 : 1;
        Database::executeQuery('UPDATE menu_items SET is_available = :status WHERE id = :id AND org_id = :org_id', ['status' => $newStatus, 'id' => $itemId, 'org_id' => $orgId]);
        Audit::record($orgId, 'TOGGLE_86', 'menu_items', $itemId, json_encode(['before' => (int) $item['is_available'], 'after' => $newStatus, 'reason' => $reason]));
        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/menu');
            return;
        }
        $response->json(['id' => $itemId, 'name' => $item['name'], 'is_available' => $newStatus, 'status_label' => ($newStatus === 1 ? 'available' : '86')], 200);
    }

    public function store(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $body = $request->getBody();
        $name = trim((string) ($body['name'] ?? ''));
        $description = trim((string) ($body['description'] ?? ''));
        $priceCentavos = (int) ($body['price_centavos'] ?? 0);
        if (isset($body['price']) && !isset($body['price_centavos'])) {
            $priceCentavos = (int) round((float) $body['price'] * 100);
        }
        $category = trim((string) ($body['category'] ?? 'Mains'));
        $dietaryTags = trim((string) ($body['dietary_tags'] ?? ''));
        $allergenTags = trim((string) ($body['allergen_tags'] ?? ''));

        $fields = [];
        if ($name === '' || strlen($name) > 255) {
            $fields['name'] = 'Item name is required (max 255 chars)';
        }
        if ($priceCentavos < 0) {
            $fields['price_centavos'] = 'Price must be non-negative';
        }
        if (!empty($fields)) {
            if (!$this->isJsonRequest()) {
                Session::set('menu_flash', ['ok' => false, 'message' => implode(' ', $fields)]);
                $response->redirect('/admin/menu');
                return;
            }
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
            return;
        }
        $itemId = 'item-' . bin2hex(random_bytes(8));
        $hasCategory = Database::columnExists('menu_items', 'category');
        if ($hasCategory) {
            Database::executeQuery(
                'INSERT INTO menu_items (id, org_id, name, description, price_centavos, category, is_available, dietary_tags, allergen_tags, created_at) VALUES (:id, :org_id, :name, :desc, :price, :category, 1, :dietary, :allergens, CURRENT_TIMESTAMP)',
                ['id' => $itemId, 'org_id' => $orgId, 'name' => $name, 'desc' => $description, 'price' => $priceCentavos, 'category' => $category !== '' ? $category : 'Mains', 'dietary' => $dietaryTags, 'allergens' => $allergenTags]
            );
        } else {
            Database::executeQuery(
                'INSERT INTO menu_items (id, org_id, name, description, price_centavos, is_available, dietary_tags, allergen_tags, created_at) VALUES (:id, :org_id, :name, :desc, :price, 1, :dietary, :allergens, CURRENT_TIMESTAMP)',
                ['id' => $itemId, 'org_id' => $orgId, 'name' => $name, 'desc' => $description, 'price' => $priceCentavos, 'dietary' => $dietaryTags, 'allergens' => $allergenTags]
            );
        }
        Audit::record($orgId, 'CREATE', 'menu_items', $itemId, json_encode(['name' => $name, 'price_centavos' => $priceCentavos]));
        if (!$this->isJsonRequest()) {
            Session::set('menu_flash', ['ok' => true, 'message' => 'Menu item added.']);
            $response->redirect('/admin/menu');
            return;
        }
        $response->json(['id' => $itemId, 'org_id' => $orgId, 'name' => $name, 'price_centavos' => $priceCentavos, 'category' => $category, 'is_available' => 1], 201);
    }

    public function update(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $itemId = (string) ($params['item_id'] ?? $request->getParam('item_id') ?? '');
        $body = $request->getBody();
        $item = Database::executeQuery('SELECT * FROM menu_items WHERE id = :id AND org_id = :org_id AND archived_at IS NULL', ['id' => $itemId, 'org_id' => $orgId])->fetch();
        if (!$item) {
            if (!$this->isJsonRequest()) {
                $response->redirect('/admin/menu');
                return;
            }
            $response->json(['error' => 'Menu item not found'], 404);
            return;
        }
        $name = trim((string) ($body['name'] ?? $item['name']));
        $description = trim((string) ($body['description'] ?? (string) ($item['description'] ?? '')));
        $priceCentavos = array_key_exists('price_centavos', $body) ? (int) $body['price_centavos'] : (int) $item['price_centavos'];
        if (array_key_exists('price', $body) && !array_key_exists('price_centavos', $body)) {
            $priceCentavos = (int) round((float) $body['price'] * 100);
        }
        $category = trim((string) ($body['category'] ?? (string) ($item['category'] ?? 'Mains')));
        $dietary = trim((string) ($body['dietary_tags'] ?? (string) ($item['dietary_tags'] ?? '')));
        $allergens = trim((string) ($body['allergen_tags'] ?? (string) ($item['allergen_tags'] ?? '')));
        $fields = [];
        if ($name === '' || strlen($name) > 255) {
            $fields['name'] = 'Item name is required (max 255 chars)';
        }
        if ($priceCentavos < 0) {
            $fields['price_centavos'] = 'Price must be non-negative';
        }
        if (!empty($fields)) {
            if (!$this->isJsonRequest()) {
                Session::set('menu_flash', ['ok' => false, 'message' => implode(' ', $fields)]);
                $response->redirect('/admin/menu');
                return;
            }
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
            return;
        }
        if (Database::columnExists('menu_items', 'category')) {
            Database::executeQuery(
                'UPDATE menu_items SET name = :name, description = :desc, price_centavos = :price, category = :category, dietary_tags = :dietary, allergen_tags = :allergens WHERE id = :id AND org_id = :org_id',
                ['name' => $name, 'desc' => $description, 'price' => $priceCentavos, 'category' => $category !== '' ? $category : 'Mains', 'dietary' => $dietary, 'allergens' => $allergens, 'id' => $itemId, 'org_id' => $orgId]
            );
        } else {
            Database::executeQuery(
                'UPDATE menu_items SET name = :name, description = :desc, price_centavos = :price, dietary_tags = :dietary, allergen_tags = :allergens WHERE id = :id AND org_id = :org_id',
                ['name' => $name, 'desc' => $description, 'price' => $priceCentavos, 'dietary' => $dietary, 'allergens' => $allergens, 'id' => $itemId, 'org_id' => $orgId]
            );
        }
        Audit::record($orgId, 'UPDATE', 'menu_items', $itemId, json_encode(['name' => $name, 'price_centavos' => $priceCentavos, 'category' => $category]));
        if (!$this->isJsonRequest()) {
            Session::set('menu_flash', ['ok' => true, 'message' => 'Menu item updated.']);
            $response->redirect('/admin/menu');
            return;
        }
        $response->json(['id' => $itemId, 'name' => $name, 'description' => $description, 'price_centavos' => $priceCentavos, 'category' => $category, 'dietary_tags' => $dietary, 'allergen_tags' => $allergens], 200);
    }

    public function delete(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $itemId = (string) ($params['item_id'] ?? $request->getParam('item_id') ?? '');
        $item = Database::executeQuery('SELECT * FROM menu_items WHERE id = :id AND org_id = :org_id AND archived_at IS NULL', ['id' => $itemId, 'org_id' => $orgId])->fetch();
        if (!$item) {
            if (!$this->isJsonRequest()) {
                $response->redirect('/admin/menu');
                return;
            }
            $response->json(['error' => 'Menu item not found'], 404);
            return;
        }
        Database::executeQuery('UPDATE menu_items SET archived_at = CURRENT_TIMESTAMP WHERE id = :id AND org_id = :org_id', ['id' => $itemId, 'org_id' => $orgId]);
        Audit::record($orgId, 'DELETE', 'menu_items', $itemId, json_encode(['archived_at' => gmdate('Y-m-d H:i:s')]));
        if (!$this->isJsonRequest()) {
            Session::set('menu_flash', ['ok' => true, 'message' => 'Menu item archived.']);
            $response->redirect('/admin/menu');
            return;
        }
        $response->json(['status' => 'deleted', 'id' => $itemId], 200);
    }
}
