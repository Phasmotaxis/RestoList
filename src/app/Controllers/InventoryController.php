<?php

declare(strict_types=1);

namespace App\Controllers;

require_once __DIR__ . '/../Core/Database.php';
require_once __DIR__ . '/../Core/Audit.php';
require_once __DIR__ . '/../Core/Session.php';
require_once __DIR__ . '/../Middleware/RoleMiddleware.php';
require_once __DIR__ . '/../Services/FeatureFlagService.php';
require_once __DIR__ . '/../Services/StockLedgerService.php';

use App\Core\Audit;
use App\Core\Database;
use App\Core\ListQuery;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Middleware\RoleMiddleware;
use App\Services\FeatureFlagService;
use App\Services\StockLedgerService;

/**
 * Inventory Controller: Ingredient CRUD, stock movements, and low-stock alerts.
 *
 * Backs the Inventory ERP module (ingredients, stock_movements ledger) gated behind
 * the enable_inventory_erp feature flag. Accessible to Admin, Kitchen, and SuperAdmin;
 * FrontOfHouse is denied via RoleMiddleware.
 */
class InventoryController
{
    private const SORT_ALLOWLIST = [
        'name' => 'i.name',
        'unit' => 'i.unit',
        'on_hand' => 'i.on_hand',
        'reorder_level' => 'i.reorder_level',
        'created_at' => 'i.created_at',
    ];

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
        $sessionTenantId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
        $userMask = (int) (Session::get('role_mask') ?? 0);

        if (($userMask & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN) {
            return $requestedOrgId ?: $sessionTenantId;
        }

        if ($requestedOrgId === '') {
            $requestedOrgId = $sessionTenantId;
        }

        if ($sessionTenantId !== '' && $requestedOrgId !== '' && $requestedOrgId !== $sessionTenantId) {
            $this->forbidden('Cross-tenant access prohibited');
        }

        return $requestedOrgId;
    }

    /**
     * Enforce RBAC (Admin, Kitchen, SuperAdmin) and the enable_inventory_erp feature flag.
     */
    private function authorize(Request $request, array $params = []): string
    {
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_KITCHEN]);
        $orgId = $this->getAuthorizedOrgId($request, $params);

        try {
            $enabled = FeatureFlagService::isEnabled($orgId, 'enable_inventory_erp');
        } catch (\Throwable $e) {
            // Flag store unavailable (e.g. minimal schema): do not break core flows.
            $enabled = true;
        }

        if (!$enabled) {
            $this->forbidden('Inventory ERP module is not enabled for this restaurant');
        }

        return $orgId;
    }

    private function forbidden(string $message): void
    {
        http_response_code(403);
        if ($this->isJsonRequest()) {
            header('Content-Type: application/json');
            echo json_encode(['error' => 'Forbidden', 'message' => $message]);
            exit;
        }
        require_once __DIR__ . '/../Views/errors/403.php';
        exit;
    }

    /**
     * List ingredients with search, low-stock filter, and allowlisted sort.
     */
    public function index(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);

        $q = trim((string) ($request->getParam('q') ?? ''));
        $lowStockOnly = (string) ($request->getParam('low_stock') ?? '') === '1';
        $sort = ListQuery::str($_GET['sort'] ?? $request->getParam('sort') ?? '');
        $dir = strtoupper(ListQuery::str($_GET['dir'] ?? $request->getParam('dir') ?? 'ASC'));
        $sortDir = ($dir === 'DESC') ? 'DESC' : 'ASC';
        $sortCol = self::SORT_ALLOWLIST[$sort] ?? self::SORT_ALLOWLIST['name'];
        $orderBy = "{$sortCol} {$sortDir}";

        $where = ['i.org_id = :org_id', 'i.archived_at IS NULL'];
        $bindings = ['org_id' => $orgId];

        if ($q !== '') {
            $where[] = 'i.name LIKE :q';
            $bindings['q'] = '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $q) . '%';
        }
        if ($lowStockOnly) {
            $where[] = 'i.on_hand <= i.reorder_level';
        }
        $whereSql = implode(' AND ', $where);

        $stmt = Database::executeQuery(
            "SELECT i.* FROM ingredients i WHERE {$whereSql} ORDER BY {$orderBy}",
            $bindings
        );
        $ingredients = $stmt->fetchAll();

        $lowStock = StockLedgerService::getLowStockIngredients($orgId);

        if ($this->isJsonRequest()) {
            $response->json([
                'org_id' => $orgId,
                'data' => $ingredients,
                'low_stock' => $lowStock,
                'count' => count($ingredients),
            ], 200);
            return;
        }

        $title = 'Inventory - Ingredients';
        require_once __DIR__ . '/../Views/admin/inventory.php';
    }

    /**
     * Create a new ingredient.
     */
    public function store(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);
        Session::verifyCsrf();
        $body = $request->getBody();

        $name = trim((string) ($body['name'] ?? ''));
        $unit = trim((string) ($body['unit'] ?? ''));
        $onHand = (float) ($body['on_hand'] ?? 0);
        $reorderLevel = (float) ($body['reorder_level'] ?? 0);

        $fields = [];
        if ($name === '' || strlen($name) > 255) {
            $fields['name'] = 'Ingredient name must be between 1 and 255 characters';
        }
        if ($unit === '' || strlen($unit) > 32) {
            $fields['unit'] = 'Unit must be between 1 and 32 characters (e.g. kg, L, pcs)';
        }
        if ($onHand < 0 || $reorderLevel < 0) {
            $fields['quantity'] = 'Quantities must be non-negative';
        }

        if (!empty($fields)) {
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
            return;
        }

        $id = bin2hex(random_bytes(18));
        Database::executeQuery(
            'INSERT INTO ingredients (id, org_id, name, unit, on_hand, reorder_level, created_at) VALUES (:id, :org_id, :name, :unit, :on_hand, :reorder_level, CURRENT_TIMESTAMP)',
            [
                'id' => $id,
                'org_id' => $orgId,
                'name' => $name,
                'unit' => $unit,
                'on_hand' => $onHand,
                'reorder_level' => $reorderLevel,
            ]
        );

        Audit::record($orgId, 'CREATE', 'ingredients', $id, json_encode([
            'name' => $name,
            'unit' => $unit,
            'on_hand' => $onHand,
            'reorder_level' => $reorderLevel,
        ]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/inventory');
            return;
        }

        $response->json([
            'id' => $id,
            'org_id' => $orgId,
            'name' => $name,
            'unit' => $unit,
            'on_hand' => $onHand,
            'reorder_level' => $reorderLevel,
            'status' => 'created',
        ], 201);
    }

    /**
     * Update an existing ingredient.
     */
    public function update(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);
        Session::verifyCsrf();
        $ingredientId = (string) ($params['ingredient_id'] ?? $request->getParam('ingredient_id') ?? '');
        $body = $request->getBody();

        $stmt = Database::executeQuery(
            'SELECT * FROM ingredients WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $ingredientId, 'org_id' => $orgId]
        );
        $existing = $stmt->fetch();

        if (!$existing) {
            $response->json(['error' => 'Ingredient not found'], 404);
            return;
        }

        $name = trim((string) ($body['name'] ?? $existing['name']));
        $unit = trim((string) ($body['unit'] ?? $existing['unit']));
        $reorderLevel = isset($body['reorder_level']) ? (float) $body['reorder_level'] : (float) $existing['reorder_level'];

        $fields = [];
        if ($name === '' || strlen($name) > 255) {
            $fields['name'] = 'Ingredient name must be between 1 and 255 characters';
        }
        if ($unit === '' || strlen($unit) > 32) {
            $fields['unit'] = 'Unit must be between 1 and 32 characters';
        }
        if ($reorderLevel < 0) {
            $fields['reorder_level'] = 'Reorder level must be non-negative';
        }

        if (!empty($fields)) {
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
            return;
        }

        Database::executeQuery(
            'UPDATE ingredients SET name = :name, unit = :unit, reorder_level = :reorder_level WHERE id = :id AND org_id = :org_id',
            [
                'name' => $name,
                'unit' => $unit,
                'reorder_level' => $reorderLevel,
                'id' => $ingredientId,
                'org_id' => $orgId,
            ]
        );

        Audit::record($orgId, 'UPDATE', 'ingredients', $ingredientId, json_encode([
            'before' => ['name' => $existing['name'], 'unit' => $existing['unit'], 'reorder_level' => $existing['reorder_level']],
            'after' => ['name' => $name, 'unit' => $unit, 'reorder_level' => $reorderLevel],
        ]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/inventory');
            return;
        }

        $response->json([
            'id' => $ingredientId,
            'org_id' => $orgId,
            'name' => $name,
            'unit' => $unit,
            'reorder_level' => $reorderLevel,
            'status' => 'updated',
        ], 200);
    }

    /**
     * Soft-delete (archive) an ingredient.
     */
    public function delete(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);
        Session::verifyCsrf();
        $ingredientId = (string) ($params['ingredient_id'] ?? $request->getParam('ingredient_id') ?? '');

        $stmt = Database::executeQuery(
            'SELECT * FROM ingredients WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $ingredientId, 'org_id' => $orgId]
        );
        $existing = $stmt->fetch();

        if (!$existing) {
            $response->json(['error' => 'Ingredient not found'], 404);
            return;
        }

        Database::executeQuery(
            'UPDATE ingredients SET archived_at = CURRENT_TIMESTAMP WHERE id = :id AND org_id = :org_id',
            ['id' => $ingredientId, 'org_id' => $orgId]
        );

        Audit::record($orgId, 'DELETE', 'ingredients', $ingredientId, json_encode(['archived_at' => date('Y-m-d H:i:s')]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/inventory');
            return;
        }

        $response->json(['status' => 'deleted', 'id' => $ingredientId], 200);
    }

    /**
     * Record a manual stock movement (receipt, adjustment, waste, sample).
     */
    public function recordMovement(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);
        Session::verifyCsrf();
        $ingredientId = (string) ($params['ingredient_id'] ?? $request->getParam('ingredient_id') ?? '');
        $body = $request->getBody();

        $quantityDelta = (float) ($body['quantity_delta'] ?? 0);
        $reason = trim((string) ($body['reason'] ?? ''));

        if ($quantityDelta == 0.0) {
            $response->json(['error' => 'Validation failed', 'fields' => ['quantity_delta' => 'Quantity delta must be non-zero']], 422);
            return;
        }
        // Bound movement magnitude to the DECIMAL(10,2) stock envelope and
        // reject deltas that would drive on_hand negative (no movement type
        // explicitly permits negative stock).
        if (abs($quantityDelta) > 1000000.0) {
            $response->json(['error' => 'Validation failed', 'fields' => ['quantity_delta' => 'Quantity delta must not exceed 1000000 in absolute value']], 422);
            return;
        }
        if (strlen($reason) > 255) {
            $response->json(['error' => 'Validation failed', 'fields' => ['reason' => 'Reason must be 255 characters or fewer']], 422);
            return;
        }

        $stmt = Database::executeQuery(
            'SELECT id FROM ingredients WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $ingredientId, 'org_id' => $orgId]
        );
        if (!$stmt->fetch()) {
            $response->json(['error' => 'Ingredient not found'], 404);
            return;
        }

        $onHandBefore = StockLedgerService::getOnHand($orgId, $ingredientId);
        if ($onHandBefore + $quantityDelta < 0) {
            $response->json(['error' => 'Validation failed', 'fields' => ['quantity_delta' => 'Movement would result in negative stock']], 422);
            return;
        }

        $movementId = StockLedgerService::recordMovement($orgId, $ingredientId, $quantityDelta, $reason);
        $onHand = StockLedgerService::getOnHand($orgId, $ingredientId);

        Audit::record($orgId, 'STOCK_MOVEMENT', 'stock_movements', $movementId, json_encode([
            'ingredient_id' => $ingredientId,
            'quantity_delta' => $quantityDelta,
            'reason' => $reason,
        ]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/inventory');
            return;
        }

        $response->json([
            'id' => $movementId,
            'org_id' => $orgId,
            'ingredient_id' => $ingredientId,
            'quantity_delta' => $quantityDelta,
            'on_hand' => $onHand,
            'status' => 'recorded',
        ], 201);
    }

    /**
     * List ingredients below their reorder point.
     */
    public function lowStock(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);

        $items = StockLedgerService::getLowStockIngredients($orgId);

        if ($this->isJsonRequest()) {
            $response->json([
                'org_id' => $orgId,
                'data' => $items,
                'count' => count($items),
            ], 200);
            return;
        }

        $title = 'Low Stock Alerts';
        $ingredients = $items;
        $lowStock = $items;
        require_once __DIR__ . '/../Views/admin/inventory.php';
    }
}
