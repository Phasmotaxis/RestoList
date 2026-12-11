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
 * Purchase Order Controller: Supplier purchase order lifecycle for Inventory ERP.
 *
 * Supports listing, creation, and receiving of purchase orders. Receiving a PO posts a
 * positive stock movement via StockLedgerService and marks the order received, atomically.
 * Gated behind the enable_inventory_erp feature flag; Admin, Kitchen, and SuperAdmin only.
 */
class PurchaseOrderController
{
    private const SORT_ALLOWLIST = [
        'created_at' => 'po.created_at',
        'status' => 'po.status',
        'quantity' => 'po.quantity',
        'ingredient' => 'i.name',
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
     * List purchase orders with ingredient names, status filter, search, and allowlisted sort.
     */
    public function index(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);

        $q = trim((string) ($request->getParam('q') ?? ''));
        $status = trim((string) ($request->getParam('status') ?? ''));
        $sort = ListQuery::str($_GET['sort'] ?? $request->getParam('sort') ?? '');
        $dir = strtoupper(ListQuery::str($_GET['dir'] ?? $request->getParam('dir') ?? 'DESC'));
        $sortDir = ($dir === 'ASC') ? 'ASC' : 'DESC';
        $sortCol = self::SORT_ALLOWLIST[$sort] ?? self::SORT_ALLOWLIST['created_at'];
        $orderBy = "{$sortCol} {$sortDir}";

        $where = ['po.org_id = :org_id'];
        $bindings = ['org_id' => $orgId];

        if ($status !== '' && in_array($status, ['pending', 'received', 'cancelled'], true)) {
            $where[] = 'po.status = :status';
            $bindings['status'] = $status;
        }
        if ($q !== '') {
            $where[] = 'i.name LIKE :q';
            $bindings['q'] = '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $q) . '%';
        }
        $whereSql = implode(' AND ', $where);

        $stmt = Database::executeQuery(
            "SELECT po.*, i.name AS ingredient_name, i.unit AS ingredient_unit
             FROM purchase_orders po
             INNER JOIN ingredients i ON po.ingredient_id = i.id
             WHERE {$whereSql}
             ORDER BY {$orderBy}",
            $bindings
        );
        $orders = $stmt->fetchAll();

        if ($this->isJsonRequest()) {
            $response->json([
                'org_id' => $orgId,
                'data' => $orders,
                'count' => count($orders),
            ], 200);
            return;
        }

        $ingredients = Database::executeQuery(
            'SELECT id, name, unit FROM ingredients WHERE org_id = :org_id AND archived_at IS NULL ORDER BY name ASC',
            ['org_id' => $orgId]
        )->fetchAll();

        $title = 'Purchase Orders';
        require_once __DIR__ . '/../Views/admin/purchase_orders.php';
    }

    /**
     * Create a new purchase order for an ingredient.
     */
    public function store(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);
        Session::verifyCsrf();
        $body = $request->getBody();

        $ingredientId = trim((string) ($body['ingredient_id'] ?? ''));
        $rawQuantity = $body['quantity'] ?? null;
        $quantity = is_numeric($rawQuantity) ? (float) $rawQuantity : 0.0;

        $fields = [];
        if ($ingredientId === '') {
            $fields['ingredient_id'] = 'Ingredient is required';
        }
        // Bound to the purchase_orders.quantity DECIMAL(10,2) envelope with a
        // sane business cap so oversized values cannot overflow the column.
        if (!is_numeric($rawQuantity) || $quantity <= 0 || $quantity > 100000) {
            $fields['quantity'] = 'Quantity must be a number greater than 0 and at most 100000';
        }

        if (!empty($fields)) {
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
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

        $poId = bin2hex(random_bytes(18));
        Database::executeQuery(
            'INSERT INTO purchase_orders (id, org_id, ingredient_id, quantity, status, created_at) VALUES (:id, :org_id, :ingredient_id, :quantity, "pending", CURRENT_TIMESTAMP)',
            [
                'id' => $poId,
                'org_id' => $orgId,
                'ingredient_id' => $ingredientId,
                'quantity' => $quantity,
            ]
        );

        Audit::record($orgId, 'CREATE', 'purchase_orders', $poId, json_encode([
            'ingredient_id' => $ingredientId,
            'quantity' => $quantity,
        ]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/purchase-orders');
            return;
        }

        $response->json([
            'id' => $poId,
            'org_id' => $orgId,
            'ingredient_id' => $ingredientId,
            'quantity' => $quantity,
            'status' => 'pending',
        ], 201);
    }

    /**
     * Receive a purchase order: post stock movement and mark received atomically.
     */
    public function receive(Request $request, Response $response, array $params = []): void
    {
        $orgId = $this->authorize($request, $params);
        Session::verifyCsrf();
        $poId = (string) ($params['po_id'] ?? $request->getParam('po_id') ?? '');

        $stmt = Database::executeQuery(
            'SELECT * FROM purchase_orders WHERE id = :id AND org_id = :org_id',
            ['id' => $poId, 'org_id' => $orgId]
        );
        $po = $stmt->fetch();

        if (!$po) {
            $response->json(['error' => 'Purchase order not found'], 404);
            return;
        }

        if ($po['status'] === 'received') {
            $response->json(['error' => 'Purchase order already received'], 422);
            return;
        }
        if ($po['status'] === 'cancelled') {
            $response->json(['error' => 'Cannot receive a cancelled purchase order'], 422);
            return;
        }

        $pdo = Database::getConnection();
        $ownsTransaction = !$pdo->inTransaction();
        if ($ownsTransaction) {
            $pdo->beginTransaction();
        }

        try {
            $movementId = StockLedgerService::recordMovement(
                $orgId,
                (string) $po['ingredient_id'],
                (float) $po['quantity'],
                "PO {$poId} received"
            );

            Database::executeQuery(
                'UPDATE purchase_orders SET status = "received", received_at = CURRENT_TIMESTAMP WHERE id = :id AND org_id = :org_id',
                ['id' => $poId, 'org_id' => $orgId]
            );

            if ($ownsTransaction) {
                $pdo->commit();
            }
        } catch (\Throwable $e) {
            if ($ownsTransaction && $pdo->inTransaction()) {
                $pdo->rollBack();
            }
            $response->json(['error' => 'Failed to receive purchase order', 'details' => $e->getMessage()], 500);
            return;
        }

        Audit::record($orgId, 'RECEIVE', 'purchase_orders', $poId, json_encode([
            'ingredient_id' => $po['ingredient_id'],
            'quantity' => $po['quantity'],
            'movement_id' => $movementId,
        ]));

        $onHand = StockLedgerService::getOnHand($orgId, (string) $po['ingredient_id']);

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/purchase-orders');
            return;
        }

        $response->json([
            'id' => $poId,
            'org_id' => $orgId,
            'status' => 'received',
            'movement_id' => $movementId,
            'on_hand' => $onHand,
        ], 200);
    }
}
