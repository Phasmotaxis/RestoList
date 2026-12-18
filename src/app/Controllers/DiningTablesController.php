<?php

declare(strict_types=1);

namespace App\Controllers;

require_once __DIR__ . '/../Core/Database.php';
require_once __DIR__ . '/../Core/Audit.php';
require_once __DIR__ . '/../Core/Session.php';
require_once __DIR__ . '/../Middleware/RoleMiddleware.php';
require_once __DIR__ . '/../Services/FeatureFlagService.php';
require_once __DIR__ . '/../Services/VenueAccess.php';
require_once __DIR__ . '/../Services/TableAllocator.php';

use App\Core\Audit;
use App\Core\Database;
use App\Core\ListQuery;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Middleware\RoleMiddleware;
use App\Services\FeatureFlagService;
use App\Services\VenueAccess;
use App\Services\TableAllocator;

/**
 * Dining Tables Controller: Table configuration, floor plan positioning, and occupancy status.
 *
 * Implements table management per docs/SPECIFICATION.md Section 2.2.B Subdomain 1.
 */
class DiningTablesController
{
    private const SORT_ALLOWLIST = [
        'code' => 't.code',
        'label' => 't.label',
        'capacity' => 't.capacity',
        'status' => 't.status',
        'zone_id' => 't.zone_id',
        'created_at' => 't.created_at',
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
            $resolvedOrgId = $requestedOrgId ?: $sessionTenantId;
            $this->requireFloorPlanFlag($resolvedOrgId);
            return $resolvedOrgId;
        }

        if ($requestedOrgId === '') {
            $requestedOrgId = $sessionTenantId;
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

        $this->requireFloorPlanFlag($requestedOrgId);
        return $requestedOrgId;
    }

    /**
     * Enforce the enable_floor_plan feature flag for the resolved organization.
     *
     * @param string $orgId Organization identifier.
     *
     * @return void Renders HTTP 403 and exits when the module is disabled.
     */
    private function requireFloorPlanFlag(string $orgId): void
    {
        try {
            $enabled = FeatureFlagService::isEnabled($orgId, 'enable_floor_plan');
        } catch (\Throwable $e) {
            // Flag store unavailable (e.g. minimal schema): do not break core flows.
            $enabled = true;
        }

        if (!$enabled) {
            http_response_code(403);
            if ($this->isJsonRequest()) {
                header('Content-Type: application/json');
                echo json_encode(['error' => 'Forbidden', 'message' => 'Floor plan module is not enabled for this restaurant']);
                exit;
            }
            require_once __DIR__ . '/../Views/errors/403.php';
            exit;
        }
    }


    /**
     * List all dining tables with zone association and current occupancy state.
     */
    public function index(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);

        $q = trim((string) ($request->getParam('q') ?? ''));
        $sort = ListQuery::str($_GET['sort'] ?? $request->getParam('sort') ?? '');
        $dir = strtoupper(ListQuery::str($_GET['dir'] ?? $request->getParam('dir') ?? 'ASC'));
        $sortDir = ($dir === 'DESC') ? 'DESC' : 'ASC';
        $sortCol = self::SORT_ALLOWLIST[$sort] ?? null;
        $orderBy = $sortCol !== null ? "{$sortCol} {$sortDir}" : 't.zone_id ASC, t.label ASC';

        $where = ['t.org_id = :org_id', 't.archived_at IS NULL'];
        $bindings = ['org_id' => $orgId];
        if ($q !== '') {
            $where[] = '(t.label LIKE :q OR z.name LIKE :q)';
            $bindings['q'] = '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $q) . '%';
        }
        $whereSql = implode(' AND ', $where);

        $hasStatus = Database::columnExists('dining_tables', 'status');
        $statusExpr = $hasStatus ? "COALESCE(t.status, 'available')" : "'available'";
        $changedExpr = Database::columnExists('dining_tables', 'status_changed_at') ? 't.status_changed_at' : 'NULL';
        $currentExpr = Database::columnExists('dining_tables', 'current_reservation_id') ? 't.current_reservation_id' : 'NULL';
        $tablesStmt = Database::executeQuery(
            "SELECT t.*, t.label as code, {$statusExpr} as status, {$changedExpr} as status_changed_at, {$currentExpr} as current_reservation_id, z.name as zone_name
             FROM dining_tables t
             LEFT JOIN dining_zones z ON t.zone_id = z.id
             WHERE {$whereSql}
             ORDER BY {$orderBy}",
            $bindings
        );
        $tables = $tablesStmt->fetchAll();

        $zones = Database::executeQuery(
            'SELECT id, name FROM dining_zones WHERE org_id = :org_id AND archived_at IS NULL ORDER BY name ASC',
            ['org_id' => $orgId]
        )->fetchAll();

        $now = gmdate('Y-m-d H:i:s');
        $activeResStmt = Database::executeQuery(
            "SELECT rt.table_id, r.id AS reservation_id, r.status, r.party_size, r.customer_email, r.guest_email, r.notes, r.start_at, r.end_at
             FROM reservation_tables rt
             JOIN reservations r ON rt.reservation_id = r.id
             WHERE r.org_id = :org_id
               AND r.status IN ('confirmed', 'seated')
               AND r.start_at <= :now
               AND r.end_at >= :now",
            ['org_id' => $orgId, 'now' => $now]
        );
        $activeMap = [];
        foreach ($activeResStmt->fetchAll() as $row) {
            $activeMap[$row['table_id']] = $row;
        }

        foreach ($tables as &$table) {
            $tableId = $table['id'];
            $storedStatus = strtolower((string) ($table['status'] ?? 'available'));
            if ($storedStatus === 'available' && isset($activeMap[$tableId])) {
                $resRow = $activeMap[$tableId];
                $storedStatus = $resRow['status'] === 'seated' ? 'occupied' : 'reserved';
            }
            $table['status'] = $storedStatus;
            $table['occupancy_status'] = $storedStatus;
            $table['status_class'] = 'status-' . $storedStatus;
            if (isset($activeMap[$tableId])) {
                $table['active_reservation'] = [
                    'id' => $activeMap[$tableId]['reservation_id'],
                    'party_size' => (int) $activeMap[$tableId]['party_size'],
                    'status' => $activeMap[$tableId]['status'],
                    'guest_email' => $activeMap[$tableId]['guest_email'] ?: $activeMap[$tableId]['customer_email'],
                    'notes' => $activeMap[$tableId]['notes'],
                    'start_at' => $activeMap[$tableId]['start_at'],
                    'end_at' => $activeMap[$tableId]['end_at'],
                ];
            }
            $changed = $table['status_changed_at'] ?? null;
            $table['occupied_seconds'] = $changed ? max(0, time() - strtotime($changed . ' UTC')) : null;
            $table['x_coord'] = (int) $table['x_coord'];
            $table['y_coord'] = (int) $table['y_coord'];
            $table['capacity'] = (int) $table['capacity'];
            $table['is_combinable'] = (int) $table['is_combinable'];
        }
        unset($table);

        $floorReservations = Database::executeQuery(
            "SELECT r.id, r.party_size, r.status, r.start_at, r.end_at, r.notes, COALESCE(r.guest_email, r.customer_email) AS guest_email
             FROM reservations r
             WHERE r.org_id = :org_id AND r.status IN ('pending', 'confirmed', 'seated')
             ORDER BY r.start_at ASC LIMIT 100",
            ['org_id' => $orgId]
        )->fetchAll();

        if ($this->isJsonRequest()) {
            $response->json([
                'org_id' => $orgId,
                'data' => $tables,
                'count' => count($tables)
            ], 200);
            return;
        }

        $title = 'Dining Tables & Floor Plan';
        require_once __DIR__ . '/../Views/admin/tables.php';
    }

    /**
     * Show create table form or schema.
     */
    public function create(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);

        $zones = Database::executeQuery(
            'SELECT id, name FROM dining_zones WHERE org_id = :org_id AND archived_at IS NULL ORDER BY name ASC',
            ['org_id' => $orgId]
        )->fetchAll();

        if ($this->isJsonRequest()) {
            $response->json([
                'fields' => [
                    'label' => 'string (1-64 chars, required)',
                    'capacity' => 'integer (1-20, required)',
                    'zone_id' => 'string (optional zone ID)',
                    'is_combinable' => 'boolean/integer (0 or 1, default 0)',
                    'x_coord' => 'integer (0-11, default 0)',
                    'y_coord' => 'integer (0-7, default 0)'
                ],
                'available_zones' => $zones
            ], 200);
            return;
        }

        $title = 'Create Dining Table';
        $table = ['id' => '', 'label' => '', 'capacity' => 4, 'zone_id' => '', 'is_combinable' => 0, 'x_coord' => 0, 'y_coord' => 0];
        require_once __DIR__ . '/../Views/admin/tables.php';
    }

    /**
     * Store a newly created dining table.
     */
    public function store(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $body = $request->getBody();

        $label = trim((string) ($body['label'] ?? $body['table_number'] ?? ''));
        $capacity = (int) ($body['capacity'] ?? 0);
        $zoneId = !empty($body['zone_id']) ? (string) $body['zone_id'] : null;
        $isCombinable = !empty($body['is_combinable']) ? 1 : 0;
        $xCoord = isset($body['x_coord']) ? (int) $body['x_coord'] : 0;
        $yCoord = isset($body['y_coord']) ? (int) $body['y_coord'] : 0;

        $fields = [];
        if ($label === '' || strlen($label) > 64) {
            $fields['label'] = 'Table label is required and must not exceed 64 characters';
        }
        if ($capacity < 1 || $capacity > 20) {
            $fields['capacity'] = 'Table capacity must be between 1 and 20';
        }
        if ($xCoord < 0 || $xCoord > 11) {
            $fields['x_coord'] = 'Grid column coordinate must be between 0 and 11';
        }
        if ($yCoord < 0 || $yCoord > 7) {
            $fields['y_coord'] = 'Grid row coordinate must be between 0 and 7';
        }

        if ($zoneId !== null) {
            $zoneCheck = Database::executeQuery(
                'SELECT id FROM dining_zones WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
                ['id' => $zoneId, 'org_id' => $orgId]
            )->fetch();
            if (!$zoneCheck) {
                $fields['zone_id'] = 'Selected dining zone does not exist in this organization';
            }
        }

        if (!empty($fields)) {
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
            return;
        }

        $tableId = 'tbl-' . bin2hex(random_bytes(8));
        Database::executeQuery(
            "INSERT INTO dining_tables (id, org_id, zone_id, label, capacity, x_coord, y_coord, is_combinable, status, created_at)
             VALUES (:id, :org_id, :zone_id, :label, :capacity, :x, :y, :combinable, 'available', CURRENT_TIMESTAMP)",
            [
                'id' => $tableId,
                'org_id' => $orgId,
                'zone_id' => $zoneId,
                'label' => $label,
                'capacity' => $capacity,
                'x' => $xCoord,
                'y' => $yCoord,
                'combinable' => $isCombinable
            ]
        );

        Audit::record($orgId, 'CREATE', 'dining_tables', $tableId, json_encode([
            'label' => $label,
            'capacity' => $capacity,
            'zone_id' => $zoneId,
            'x_coord' => $xCoord,
            'y_coord' => $yCoord,
            'is_combinable' => $isCombinable
        ]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/tables');
            return;
        }

        $response->json([
            'id' => $tableId,
            'org_id' => $orgId,
            'zone_id' => $zoneId,
            'label' => $label,
            'capacity' => $capacity,
            'x_coord' => $xCoord,
            'y_coord' => $yCoord,
            'is_combinable' => $isCombinable,
            'created_at' => gmdate('Y-m-d H:i:s')
        ], 201);
    }

    /**
     * Show edit table form or fetch table JSON.
     */
    public function edit(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $tableId = (string) ($params['table_id'] ?? $request->getParam('table_id') ?? '');

        $stmt = Database::executeQuery(
            'SELECT * FROM dining_tables WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $tableId, 'org_id' => $orgId]
        );
        $table = $stmt->fetch();

        if (!$table) {
            $response->json(['error' => 'Dining table not found'], 404);
            return;
        }

        if ($this->isJsonRequest()) {
            $response->json(['data' => $table], 200);
            return;
        }

        $zones = Database::executeQuery(
            'SELECT id, name FROM dining_zones WHERE org_id = :org_id AND archived_at IS NULL ORDER BY name ASC',
            ['org_id' => $orgId]
        )->fetchAll();

        $title = 'Edit Dining Table';
        require_once __DIR__ . '/../Views/admin/tables.php';
    }

    /**
     * Update dining table attributes.
     */
    public function update(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $tableId = (string) ($params['table_id'] ?? $request->getParam('table_id') ?? '');
        $body = $request->getBody();

        $stmt = Database::executeQuery(
            'SELECT * FROM dining_tables WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $tableId, 'org_id' => $orgId]
        );
        $existing = $stmt->fetch();

        if (!$existing) {
            $response->json(['error' => 'Dining table not found'], 404);
            return;
        }

        $label = trim((string) ($body['label'] ?? $body['table_number'] ?? $existing['label']));
        $capacity = isset($body['capacity']) ? (int) $body['capacity'] : (int) $existing['capacity'];
        $zoneId = array_key_exists('zone_id', $body) ? ($body['zone_id'] ?: null) : $existing['zone_id'];
        $isCombinable = isset($body['is_combinable']) ? ((int) $body['is_combinable'] ? 1 : 0) : (int) $existing['is_combinable'];
        $xCoord = isset($body['x_coord']) ? (int) $body['x_coord'] : (int) $existing['x_coord'];
        $yCoord = isset($body['y_coord']) ? (int) $body['y_coord'] : (int) $existing['y_coord'];

        $fields = [];
        if ($label === '' || strlen($label) > 64) {
            $fields['label'] = 'Table label is required and must not exceed 64 characters';
        }
        if ($capacity < 1 || $capacity > 20) {
            $fields['capacity'] = 'Table capacity must be between 1 and 20';
        }
        if ($xCoord < 0 || $xCoord > 11) {
            $fields['x_coord'] = 'Grid column coordinate must be between 0 and 11';
        }
        if ($yCoord < 0 || $yCoord > 7) {
            $fields['y_coord'] = 'Grid row coordinate must be between 0 and 7';
        }

        if (!empty($fields)) {
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
            return;
        }

        // Mutation guard: prevent archiving if future active reservations exist
        if (!empty($body['archived']) || !empty($body['is_archived']) || !empty($body['archived_at'])) {
            $now = gmdate('Y-m-d H:i:s');
            $activeResStmt = Database::executeQuery(
                'SELECT COUNT(*) as cnt FROM reservations r
                 JOIN reservation_tables rt ON r.id = rt.reservation_id
                 WHERE rt.table_id = :table_id AND r.org_id = :org_id
                   AND r.end_at > :now
                   AND r.status IN (\'pending\', \'confirmed\', \'seated\')',
                ['table_id' => $tableId, 'org_id' => $orgId, 'now' => $now]
            );
            $resCount = (int) ($activeResStmt->fetch()['cnt'] ?? 0);
            if ($resCount > 0) {
                $response->json(['error' => 'Cannot archive table: active future reservations exist.'], 422);
                return;
            }
        }

        // Mutation guard: prevent reducing table capacity below party size of active future bookings
        if ($capacity < (int) $existing['capacity']) {
            $now = gmdate('Y-m-d H:i:s');
            $capCheckStmt = Database::executeQuery(
                'SELECT COUNT(*) as cnt FROM reservations r
                 JOIN reservation_tables rt ON r.id = rt.reservation_id
                 WHERE rt.table_id = :table_id AND r.org_id = :org_id
                   AND r.end_at > :now
                   AND r.status IN (\'pending\', \'confirmed\', \'seated\')
                   AND r.party_size > :capacity',
                ['table_id' => $tableId, 'org_id' => $orgId, 'now' => $now, 'capacity' => $capacity]
            );
            $capConflict = (int) ($capCheckStmt->fetch()['cnt'] ?? 0);
            if ($capConflict > 0) {
                $response->json(['error' => 'Cannot reduce table capacity below party size of active future reservations.'], 422);
                return;
            }
        }

        Database::executeQuery(
            'UPDATE dining_tables SET label = :label, capacity = :capacity, zone_id = :zone_id,
                    is_combinable = :combinable, x_coord = :x, y_coord = :y
             WHERE id = :id AND org_id = :org_id',
            [
                'id' => $tableId,
                'org_id' => $orgId,
                'label' => $label,
                'capacity' => $capacity,
                'zone_id' => $zoneId,
                'combinable' => $isCombinable,
                'x' => $xCoord,
                'y' => $yCoord
            ]
        );

        Audit::record($orgId, 'UPDATE', 'dining_tables', $tableId, json_encode([
            'before' => $existing,
            'after' => ['label' => $label, 'capacity' => $capacity, 'zone_id' => $zoneId, 'x_coord' => $xCoord, 'y_coord' => $yCoord]
        ]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/tables');
            return;
        }

        $response->json(['status' => 'updated', 'id' => $tableId], 200);
    }

    /**
     * Soft-delete dining table.
     */
    public function delete(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $tableId = (string) ($params['table_id'] ?? $request->getParam('table_id') ?? '');

        $stmt = Database::executeQuery(
            'SELECT * FROM dining_tables WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $tableId, 'org_id' => $orgId]
        );
        $existing = $stmt->fetch();

        if (!$existing) {
            $response->json(['error' => 'Dining table not found'], 404);
            return;
        }

        // Mutation guard: block archive if active future reservations exist
        $now = gmdate('Y-m-d H:i:s');
        $activeResStmt = Database::executeQuery(
            'SELECT COUNT(*) as cnt FROM reservations r
             JOIN reservation_tables rt ON r.id = rt.reservation_id
             WHERE rt.table_id = :table_id AND r.org_id = :org_id
               AND r.end_at > :now
               AND r.status IN (\'pending\', \'confirmed\', \'seated\')',
            ['table_id' => $tableId, 'org_id' => $orgId, 'now' => $now]
        );
        $resCount = (int) ($activeResStmt->fetch()['cnt'] ?? 0);
        if ($resCount > 0) {
            $response->json(['error' => 'Cannot archive table: active future reservations exist.'], 422);
            return;
        }

        Database::executeQuery(
            'UPDATE dining_tables SET archived_at = :archived_at WHERE id = :id AND org_id = :org_id',
            ['archived_at' => $now, 'id' => $tableId, 'org_id' => $orgId]
        );

        Audit::record($orgId, 'DELETE', 'dining_tables', $tableId, json_encode(['archived_at' => $now]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/tables');
            return;
        }

        $response->json(['status' => 'deleted', 'id' => $tableId], 200);
    }

    /**
     * Archive table alias (per mutation guard contract).
     */
    public function archive(Request $request, Response $response, array $params = []): void
    {
        $this->delete($request, $response, $params);
    }

    /**
     * Transition a table's operational status (available/occupied/cleaning/reserved).
     * Route: POST /admin/tables/:table_id/status
     */
    public function transition(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $tableId = (string) ($params['table_id'] ?? $request->getParam('table_id') ?? '');
        $body = $request->getBody();
        $next = strtolower(trim((string) ($body['status'] ?? '')));
        $aliases = ['seated' => 'occupied', 'turnaround' => 'cleaning', 'free' => 'available'];
        $next = $aliases[$next] ?? $next;
        $allowed = ['available', 'occupied', 'cleaning', 'reserved'];
        if (!in_array($next, $allowed, true)) {
            $response->json(['error' => 'Validation failed', 'fields' => ['status' => 'Status must be one of available, occupied, cleaning, reserved']], 422);
            return;
        }
        $table = Database::executeQuery(
            'SELECT * FROM dining_tables WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $tableId, 'org_id' => $orgId]
        )->fetch();
        if (!$table) {
            $response->json(['error' => 'Dining table not found'], 404);
            return;
        }
        $previous = (string) ($table['status'] ?? 'available');
        $sets = ['status = :status'];
        $bind = ['status' => $next, 'id' => $tableId, 'org_id' => $orgId];
        if (Database::columnExists('dining_tables', 'status_changed_at')) {
            $sets[] = 'status_changed_at = :changed';
            $bind['changed'] = gmdate('Y-m-d H:i:s');
        }
        if (Database::columnExists('dining_tables', 'current_reservation_id') && in_array($next, ['available', 'cleaning'], true)) {
            if ($next === 'available') {
                $sets[] = 'current_reservation_id = NULL';
            }
        }
        Database::executeQuery(
            'UPDATE dining_tables SET ' . implode(', ', $sets) . ' WHERE id = :id AND org_id = :org_id',
            $bind
        );
        Audit::record($orgId, 'TABLE_STATUS', 'dining_tables', $tableId, "Table {$table['label']} status {$previous} -> {$next}");
        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/tables');
            return;
        }
        $response->json([
            'id' => $tableId,
            'label' => $table['label'],
            'previous_status' => $previous,
            'status' => $next,
            'status_changed_at' => gmdate('Y-m-d H:i:s'),
        ], 200);
    }

    /**
     * Assign a reservation or walk-in guest to a table and occupy it.
     * Route: POST /admin/tables/:table_id/assign
     */
    public function assign(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $tableId = (string) ($params['table_id'] ?? $request->getParam('table_id') ?? '');
        $body = $request->getBody();
        $table = Database::executeQuery(
            'SELECT * FROM dining_tables WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $tableId, 'org_id' => $orgId]
        )->fetch();
        if (!$table) {
            $response->json(['error' => 'Dining table not found'], 404);
            return;
        }
        $resId = trim((string) ($body['reservation_id'] ?? ''));
        try {
            if ($resId !== '') {
                $res = Database::executeQuery(
                    'SELECT * FROM reservations WHERE id = :id AND org_id = :org_id',
                    ['id' => $resId, 'org_id' => $orgId]
                )->fetch();
                if (!$res) {
                    $response->json(['error' => 'Reservation not found'], 404);
                    return;
                }
                if (in_array($res['status'], ['completed', 'cancelled', 'no_show'], true)) {
                    $response->json(['error' => 'Cannot assign a closed reservation'], 422);
                    return;
                }
                $currentTables = TableAllocator::tableIdsForReservation($resId);
                if ($currentTables !== [$tableId]) {
                    TableAllocator::rescheduleReservation(
                        $resId,
                        $orgId,
                        [$tableId],
                        (string) $res['start_at'],
                        (string) $res['end_at'],
                        (int) $res['party_size']
                    );
                }
                Database::executeQuery(
                    "UPDATE reservations SET status = 'seated', updated_at = CURRENT_TIMESTAMP WHERE id = :id AND org_id = :org_id",
                    ['id' => $resId, 'org_id' => $orgId]
                );
            } else {
                $partySize = max(1, (int) ($body['party_size'] ?? 2));
                $guestName = trim((string) ($body['guest_name'] ?? 'Walk-in guest'));
                $guestEmail = trim((string) ($body['guest_email'] ?? ''));
                $start = new \DateTime('now', new \DateTimeZone('UTC'));
                $min = (int) $start->format('i');
                $start->setTime((int) $start->format('H'), (int) floor($min / 15) * 15, 0);
                $end = (clone $start)->add(new \DateInterval('PT90M'));
                $resId = TableAllocator::allocateReservation(
                    $orgId,
                    [$tableId],
                    $start->format('Y-m-d H:i:s'),
                    $end->format('Y-m-d H:i:s'),
                    $partySize,
                    null,
                    'Walk-in: ' . $guestName,
                    $guestEmail !== '' ? $guestEmail : null,
                    'seated'
                );
            }
            if (Database::columnExists('dining_tables', 'status')) {
                $sets = ["status = 'occupied'"];
                $bind = ['id' => $tableId, 'org_id' => $orgId];
                if (Database::columnExists('dining_tables', 'status_changed_at')) {
                    $sets[] = 'status_changed_at = :changed';
                    $bind['changed'] = gmdate('Y-m-d H:i:s');
                }
                if (Database::columnExists('dining_tables', 'current_reservation_id')) {
                    $sets[] = 'current_reservation_id = :res';
                    $bind['res'] = $resId;
                }
                Database::executeQuery('UPDATE dining_tables SET ' . implode(', ', $sets) . ' WHERE id = :id AND org_id = :org_id', $bind);
            }
        } catch (\Throwable $e) {
            $response->json(['error' => 'Assignment failed', 'message' => $e->getMessage()], 409);
            return;
        }
        Audit::record($orgId, 'TABLE_ASSIGN', 'dining_tables', $tableId, "Assigned reservation {$resId} to table {$table['label']}");
        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/tables');
            return;
        }
        $response->json([
            'id' => $tableId,
            'label' => $table['label'],
            'status' => 'occupied',
            'current_reservation_id' => $resId,
            'reservation_id' => $resId,
        ], 200);
    }

    /**
     * Get table layout coordinates.
     */
    public function getCoordinates(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $tableId = (string) ($params['table_id'] ?? $request->getParam('table_id') ?? '');

        $stmt = Database::executeQuery(
            'SELECT id, label, x_coord, y_coord, zone_id FROM dining_tables WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $tableId, 'org_id' => $orgId]
        );
        $table = $stmt->fetch();

        if (!$table) {
            $response->json(['error' => 'Dining table not found'], 404);
            return;
        }

        $response->json([
            'id' => $table['id'],
            'label' => $table['label'],
            'x_coord' => (int) $table['x_coord'],
            'y_coord' => (int) $table['y_coord'],
            'zone_id' => $table['zone_id']
        ], 200);
    }

    /**
     * Update table layout coordinates (drag-drop repositioning).
     */
    public function updateCoordinates(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $tableId = (string) ($params['table_id'] ?? $request->getParam('table_id') ?? '');
        $body = $request->getBody();

        $xCoord = (int) ($body['x_coord'] ?? -1);
        $yCoord = (int) ($body['y_coord'] ?? -1);

        if ($xCoord < 0 || $xCoord > 11 || $yCoord < 0 || $yCoord > 7) {
            $response->json(['error' => 'Invalid coordinates. Must be 0 <= x <= 11 and 0 <= y <= 7'], 422);
            return;
        }

        Database::executeQuery(
            'UPDATE dining_tables SET x_coord = :x, y_coord = :y WHERE id = :id AND org_id = :org_id AND archived_at IS NULL',
            ['id' => $tableId, 'org_id' => $orgId, 'x' => $xCoord, 'y' => $yCoord]
        );

        Audit::record($orgId, 'UPDATE_COORDINATES', 'dining_tables', $tableId, json_encode(['x_coord' => $xCoord, 'y_coord' => $yCoord]));

        $response->json([
            'id' => $tableId,
            'x_coord' => $xCoord,
            'y_coord' => $yCoord,
            'status' => 'updated'
        ], 200);
    }
}
