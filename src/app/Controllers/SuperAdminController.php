<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Audit;
use App\Core\Database;
use App\Core\ListQuery;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Core\Validator;
use App\Middleware\RoleMiddleware;

/**
 * SuperAdminController: Unified SuperAdmin Portal (Dashboard, Organizations, Users, Audit Logs)
 *
 * Wave 1: SuperAdmin-only endpoints for tenant management and audit viewing.
 * All endpoints enforce SuperAdmin role via Session + RoleMiddleware.
 * Multi-tenant: SuperAdmin views/manages data across ALL tenants (not scoped to single tenant).
 *
 * Routes:
 * GET    /superadmin/dashboard         → dashboard()
 * GET    /superadmin/organizations     → organizations()
 * POST   /superadmin/organizations     → createOrganization()
 * GET    /superadmin/organizations/edit → editOrganization()
 * POST   /superadmin/organizations/update → updateOrganization()
 * GET    /superadmin/users             → users()
 * GET    /superadmin/audit-logs        → auditLogs()
 *
 * Security:
 * - CSRF token validation on all POST endpoints
 * - Role enforcement via RoleMiddleware + Session inspection
 * - Org-agnostic viewing; logs all changes to audit trail
 * - Error handling: 422 validation, 404 not found, 403 unauthorized, 500 server error
 */
class SuperAdminController
{
    private const SORT_COLUMNS = [
        'name' => ['u.last_name', 'u.first_name'],
        'email' => ['u.email'],
        'role' => ['u.role_mask'],
        'created' => ['u.created_at'],
    ];

    private const ROLE_FILTERS = [
        'superadmin' => RoleMiddleware::ROLE_SUPERADMIN,
        'admin' => RoleMiddleware::ROLE_ADMIN,
        'user' => RoleMiddleware::ROLE_USER,
    ];

    /**
     * Render SuperAdmin dashboard with system metrics
     *
     * GET /superadmin/dashboard
     */
    public function dashboard(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);

        $sevenDaysAgo = Database::getDriverName() === 'sqlite'
            ? "datetime('now', '-7 days')"
            : '(UTC_TIMESTAMP() - INTERVAL 7 DAY)';

        try {
            $stmt = Database::executeQuery(
                "SELECT
                    (SELECT COUNT(*) FROM tenants) AS tenant_count,
                    (SELECT COUNT(*) FROM users WHERE (role_mask & :admin_bit) <> 0) AS admin_count,
                    (SELECT COUNT(*) FROM users) AS user_count,
                    (SELECT COUNT(*) FROM audit_logs) AS audit_total_count,
                    (SELECT COUNT(*) FROM audit_logs WHERE created_at > {$sevenDaysAgo}) AS recent_audit_count",
                ['admin_bit' => RoleMiddleware::ROLE_ADMIN]
            );
            $row = $stmt->fetch() ?: [];
            $metrics = [
                'tenantsCount' => (int) ($row['tenant_count'] ?? 0),
                'adminsCount' => (int) ($row['admin_count'] ?? 0),
                'usersCount' => (int) ($row['user_count'] ?? 0),
                'logsCount' => (int) ($row['audit_total_count'] ?? 0),
            ];
        } catch (\Throwable $e) {
            error_log('[ERROR] SuperAdmin dashboard metrics query failed: ' . $e->getMessage());
            $metrics = ['tenantsCount' => 0, 'adminsCount' => 0, 'usersCount' => 0, 'logsCount' => 0];
        }
        extract($metrics);

        require_once __DIR__ . '/../Views/dashboards/superadmin.php';
    }

    /**
     * List all organizations
     *
     * GET /superadmin/organizations
     */
    public function organizations(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);

        try {
            $stmt = Database::executeQuery(
                'SELECT id, name, subdomain, is_active, is_listed, cuisine, location, created_at FROM tenants ORDER BY created_at DESC'
            );
            $tenants = $stmt->fetchAll() ?: [];
        } catch (\Throwable $e) {
            error_log('[ERROR] Organizations list query failed: ' . $e->getMessage());
            $tenants = [];
        }

        require_once __DIR__ . '/../Views/superadmin/organizations.php';
    }

    /**
     * Create new organization
     *
     * POST /superadmin/organizations
     */
    public function createOrganization(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);
        Session::verifyCsrf();

        $body = $request->getBody();
        $name = trim((string) ($body['name'] ?? ''));
        $subdomain = trim((string) ($body['subdomain'] ?? ''));

        if (empty($name) || empty($subdomain)) {
            $response->json(['error' => 'Name and subdomain are required'], 422);
            return;
        }

        if (!preg_match('/^[a-z0-9][a-z0-9-]{0,62}$/', $subdomain)) {
            $response->json(['error' => 'Subdomain must be lowercase alphanumeric with hyphens (e.g. bistro-sample)'], 422);
            return;
        }

        try {
            $id = 'tenant-' . bin2hex(random_bytes(8));
            $cuisine = trim((string) ($body['cuisine'] ?? ''));
            $location = trim((string) ($body['location'] ?? ''));
            Database::executeQuery(
                'INSERT INTO tenants (id, name, subdomain, is_active, is_listed, cuisine, location, created_at) VALUES (:id, :name, :subdomain, 1, 1, :cuisine, :location, CURRENT_TIMESTAMP)',
                [
                    'id' => $id,
                    'name' => $name,
                    'subdomain' => $subdomain,
                    'cuisine' => $cuisine !== '' ? $cuisine : 'Contemporary Dining',
                    'location' => $location !== '' ? $location : 'Metro Manila',
                ]
            );
            Audit::log(null, (string) Session::get('user_id', ''), 'ORG_CREATE', 'tenants', $id, "Created venue {$name}");

            if ($this->isJsonRequest()) {
                $response->json(['status' => 'created', 'id' => $id], 201);
                return;
            }
            $response->redirect('/superadmin/organizations');
        } catch (\PDOException $e) {
            if (Validator::isUniqueViolation($e)) {
                $response->json(['error' => 'Subdomain is already in use'], 422);
                return;
            }
            error_log('[ERROR] Create organization failed: ' . $e->getMessage());
            $response->json(['error' => 'Failed to create organization'], 500);
        } catch (\Throwable $e) {
            error_log('[ERROR] Create organization failed: ' . $e->getMessage());
            $response->json(['error' => 'Failed to create organization'], 500);
        }
    }

    /**
     * Show organization edit form
     *
     * GET /superadmin/organizations/edit?id=...
     */
    public function editOrganization(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);

        $tenantId = trim(ListQuery::str($_GET['id'] ?? ''));
        if (empty($tenantId)) {
            $response->json(['error' => 'Tenant ID is required'], 400);
            return;
        }

        try {
            $stmt = Database::executeQuery(
                'SELECT id, name, subdomain, is_active, is_listed, cuisine, location, price_tier, phone, operating_hours, parking, bio FROM tenants WHERE id = :id',
                ['id' => $tenantId]
            );
            $tenant = $stmt->fetch();

            if (!$tenant) {
                $response->json(['error' => 'Organization not found'], 404);
                return;
            }

            require_once __DIR__ . '/../Views/superadmin/organization_edit.php';
        } catch (\Throwable $e) {
            error_log('[ERROR] Edit organization form failed: ' . $e->getMessage());
            $response->json(['error' => 'Failed to load organization'], 500);
        }
    }

    /**
     * Update organization
     *
     * POST /superadmin/organizations/update
     */
    public function updateOrganization(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);
        Session::verifyCsrf();

        $body = $request->getBody();
        $tenantId = trim((string) ($body['id'] ?? ''));
        $name = trim((string) ($body['name'] ?? ''));
        $subdomain = trim((string) ($body['subdomain'] ?? ''));

        if (empty($tenantId) || empty($name) || empty($subdomain)) {
            $response->json(['error' => 'All fields are required'], 422);
            return;
        }

        if (!preg_match('/^[a-z0-9][a-z0-9-]{0,62}$/', $subdomain)) {
            $response->json(['error' => 'Subdomain must be lowercase alphanumeric with hyphens (e.g. bistro-sample)'], 422);
            return;
        }

        $isActive = (!empty($body['is_active']) && $body['is_active'] !== '0' && $body['is_active'] !== 'false') ? 1 : 0;
        $isListed = (!empty($body['is_listed']) && $body['is_listed'] !== '0' && $body['is_listed'] !== 'false') ? 1 : 0;
        $cuisine = trim((string) ($body['cuisine'] ?? ''));
        $location = trim((string) ($body['location'] ?? ''));
        $priceTier = max(1, min(4, (int) ($body['price_tier'] ?? 2)));
        $phone = trim((string) ($body['phone'] ?? ''));
        $hours = trim((string) ($body['operating_hours'] ?? ''));
        $parking = trim((string) ($body['parking'] ?? ''));
        $bio = trim((string) ($body['bio'] ?? ''));

        try {
            Database::executeQuery(
                'UPDATE tenants SET name = :name, subdomain = :subdomain, is_active = :is_active, is_listed = :is_listed, cuisine = :cuisine, location = :location, price_tier = :price_tier, phone = :phone, operating_hours = :hours, parking = :parking, bio = :bio WHERE id = :id',
                [
                    'id' => $tenantId,
                    'name' => $name,
                    'subdomain' => $subdomain,
                    'is_active' => $isActive,
                    'is_listed' => $isListed,
                    'cuisine' => $cuisine,
                    'location' => $location,
                    'price_tier' => $priceTier,
                    'phone' => $phone,
                    'hours' => $hours,
                    'parking' => $parking,
                    'bio' => $bio !== '' ? $bio : null,
                ]
            );
            Audit::log($tenantId, (string) Session::get('user_id', ''), 'ORG_UPDATE', 'tenants', $tenantId, $isActive ? 'Venue updated' : 'Venue suspended');
            if ($this->isJsonRequest()) {
                $response->json(['status' => 'updated', 'id' => $tenantId, 'is_active' => $isActive], 200);
                return;
            }
            $response->redirect('/superadmin/organizations');
        } catch (\PDOException $e) {
            if (Validator::isUniqueViolation($e)) {
                $response->json(['error' => 'Subdomain is already in use'], 422);
                return;
            }
            error_log('[ERROR] Update organization failed: ' . $e->getMessage());
            $response->json(['error' => 'Failed to update organization'], 500);
        } catch (\Throwable $e) {
            error_log('[ERROR] Update organization failed: ' . $e->getMessage());
            $response->json(['error' => 'Failed to update organization'], 500);
        }
    }

    /**
     * List all users across all tenants
     *
     * GET /superadmin/users
     */
    public function users(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);

        $list = ListQuery::fromRequest(self::SORT_COLUMNS, self::ROLE_FILTERS);

        $where = '1 = 1';
        $params = [];
        if ($list['q'] !== '') {
            $where .= " AND (u.email LIKE :q_email ESCAPE '!' OR u.first_name LIKE :q_first ESCAPE '!' OR u.last_name LIKE :q_last ESCAPE '!')";
            $params += ['q_email' => $list['likePattern'], 'q_first' => $list['likePattern'], 'q_last' => $list['likePattern']];
        }
        if ($list['roleMask'] !== null) {
            $where .= ' AND u.role_mask = :role_mask';
            $params['role_mask'] = $list['roleMask'];
        }

        $pageSize = 50;
        $page = max(0, (int) ($_GET['page'] ?? 0));
        try {
            $countRow = Database::executeQuery("SELECT COUNT(*) AS total FROM users u LEFT JOIN tenants t ON t.id = u.tenant_id WHERE {$where}", $params)->fetch();
            $totalCount = (int) ($countRow['total'] ?? 0);
            $totalPages = (int) ceil($totalCount / $pageSize);
            if ($page >= $totalPages && $totalPages > 0) {
                $page = $totalPages - 1;
            }

            $sql = "SELECT u.id, u.tenant_id, t.name AS tenant_name, u.email, u.first_name, u.last_name, u.role_mask, u.created_at FROM users u LEFT JOIN tenants t ON t.id = u.tenant_id WHERE {$where} ORDER BY {$list['orderBy']} LIMIT :limit OFFSET :offset";
            $params['limit'] = $pageSize;
            $params['offset'] = $page * $pageSize;
            $users = Database::executeQuery($sql, $params)->fetchAll() ?: [];
        } catch (\Throwable $e) {
            error_log('[ERROR] Users list query failed: ' . $e->getMessage());
            $users = [];
            $totalCount = 0;
            $totalPages = 0;
            $page = 0;
        }

        try {
            $tenants = Database::executeQuery('SELECT id, name, subdomain FROM tenants ORDER BY name ASC')->fetchAll() ?: [];
        } catch (\Throwable $e) {
            $tenants = [];
        }
        $sortLabels = ['name' => 'Name', 'email' => 'Email', 'role' => 'Role', 'created' => 'Registered'];
        $pagerQuery = array_filter(['q' => $list['q'], 'role' => $list['role'], 'sort' => $list['sort'], 'dir' => $list['dir']], static fn ($v) => $v !== '' && $v !== null);
        require_once __DIR__ . '/../Views/superadmin/users.php';
    }

    /**
     * View audit logs across all tenants
     *
     * GET /superadmin/audit-logs?page=0
     */
    public function auditLogs(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);

        $limit = 50;
        $page = (int) ($_GET['page'] ?? 0);
        $offset = $page * $limit;

        try {
            $stmt = Database::executeQuery(
                'SELECT a.id, a.tenant_id, t.name AS tenant_name, a.user_id, a.action, a.entity, a.entity_id, a.details, a.ip_address, a.created_at FROM audit_logs a LEFT JOIN tenants t ON t.id = a.tenant_id ORDER BY a.created_at DESC LIMIT :limit OFFSET :offset',
                [
                    'limit' => $limit,
                    'offset' => $offset,
                ]
            );
            $logs = $stmt->fetchAll() ?: [];

            $countStmt = Database::executeQuery('SELECT COUNT(*) AS total FROM audit_logs');
            $countRow = $countStmt->fetch();
            $totalCount = (int) ($countRow['total'] ?? 0);
            $totalPages = (int) ceil($totalCount / $limit);
        } catch (\Throwable $e) {
            error_log('[ERROR] Audit logs query failed: ' . $e->getMessage());
            $logs = [];
            $totalPages = 0;
            $page = 0;
        }

        require_once __DIR__ . '/../Views/superadmin/audit_logs.php';
    }

    /**
     * Export the immutable audit log as formula-safe CSV. Route: GET /superadmin/audit-logs/export
     */
    public function exportAuditLogs(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);
        $logs = Database::executeQuery(
            'SELECT a.id, a.tenant_id, t.name AS tenant_name, a.user_id, u.email AS actor_email, a.action, a.entity, a.entity_id, a.details, a.ip_address, a.created_at
             FROM audit_logs a
             LEFT JOIN tenants t ON t.id = a.tenant_id
             LEFT JOIN users u ON u.id = a.user_id
             ORDER BY a.created_at DESC LIMIT 10000'
        )->fetchAll() ?: [];
        $safe = static function ($value): string {
            $str = (string) ($value ?? '');
            if ($str !== '' && in_array($str[0], ['=', '+', '-', '@', "\t", "\r"], true)) {
                return "'" . $str;
            }
            return $str;
        };
        header('Content-Type: text/csv; charset=UTF-8');
        header('Content-Disposition: attachment; filename="audit-logs.csv"');
        $out = fopen('php://output', 'w');
        fwrite($out, "\xEF\xBB\xBF");
        fputcsv($out, ['id', 'tenant_id', 'tenant_name', 'user_id', 'actor_email', 'action', 'entity', 'entity_id', 'details', 'ip_address', 'created_at']);
        foreach ($logs as $row) {
            fputcsv($out, array_map($safe, [
                $row['id'], $row['tenant_id'], $row['tenant_name'], $row['user_id'], $row['actor_email'],
                $row['action'], $row['entity'], $row['entity_id'], $row['details'], $row['ip_address'], $row['created_at'],
            ]));
        }
        fclose($out);
        Audit::log(null, (string) Session::get('user_id', ''), 'EXPORT_AUDIT_CSV', 'audit_logs', 'export', 'Audit log CSV export');
        exit;
    }

    /**
     * Update a platform user (role/tenant/name/password). Route: POST /superadmin/users/update
     */
    public function updateUser(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);
        Session::verifyCsrf();
        $body = $request->getBody();
        $userId = trim((string) ($body['id'] ?? ''));
        $user = Database::executeQuery('SELECT id, email, tenant_id, role_mask FROM users WHERE id = :id', ['id' => $userId])->fetch();
        if (!$user) {
            http_response_code(404);
            $response->json(['error' => 'User not found'], 404);
            return;
        }
        $roleMask = (int) ($body['role_mask'] ?? $user['role_mask']);
        $tenantId = trim((string) ($body['tenant_id'] ?? $user['tenant_id'] ?? ''));
        if ($tenantId !== '') {
            $exists = Database::executeQuery('SELECT id FROM tenants WHERE id = :id', ['id' => $tenantId])->fetch();
            if (!$exists) {
                $response->json(['error' => 'Tenant not found'], 422);
                return;
            }
        } else {
            $tenantId = null;
        }
        $password = (string) ($body['password'] ?? '');
        $sql = 'UPDATE users SET role_mask = :role_mask, tenant_id = :tenant_id';
        $params = ['role_mask' => $roleMask, 'tenant_id' => $tenantId, 'id' => $userId];
        if ($password !== '') {
            $sql .= ', password_hash = :password_hash';
            $params['password_hash'] = password_hash($password, PASSWORD_BCRYPT);
        }
        $sql .= ' WHERE id = :id';
        Database::executeQuery($sql, $params);
        // Maintain multi-venue access mapping for admin-level users.
        if (($roleMask & RoleMiddleware::ROLE_ADMIN) === RoleMiddleware::ROLE_ADMIN && $tenantId !== null) {
            try {
                Database::executeQuery(
                    'INSERT INTO admin_venues (user_id, org_id, created_at) VALUES (:u, :o, CURRENT_TIMESTAMP)',
                    ['u' => $userId, 'o' => $tenantId]
                );
            } catch (\Throwable $e) {
                // Mapping already exists.
            }
        }
        Audit::log($tenantId, (string) Session::get('user_id', ''), 'USER_UPDATE', 'users', $userId, "Role {$roleMask}; tenant {$tenantId}");
        if ($this->isJsonRequest()) {
            $response->json(['status' => 'updated', 'id' => $userId, 'role_mask' => $roleMask, 'tenant_id' => $tenantId], 200);
            return;
        }
        $response->redirect('/superadmin/users');
    }

    /**
     * Delete a platform user. Route: POST /superadmin/users/delete
     */
    public function deleteUser(Request $request, Response $response): void
    {
        Session::start();
        $this->enforceRole(RoleMiddleware::ROLE_SUPERADMIN);
        Session::verifyCsrf();
        $userId = trim((string) ($request->getParam('id', '')));
        if ($userId === (string) Session::get('user_id', '')) {
            http_response_code(422);
            $response->json(['error' => 'You cannot delete your own account'], 422);
            return;
        }
        Database::executeQuery('DELETE FROM admin_venues WHERE user_id = :id', ['id' => $userId]);
        Database::executeQuery('DELETE FROM users WHERE id = :id', ['id' => $userId]);
        Audit::log(null, (string) Session::get('user_id', ''), 'USER_DELETE', 'users', $userId, 'SuperAdmin deleted user');
        if ($this->isJsonRequest()) {
            $response->json(['status' => 'deleted'], 200);
            return;
        }
        $response->redirect('/superadmin/users');
    }

    private function isJsonRequest(): bool
    {
        return (strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false)
            || (strpos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') !== false)
            || (isset($_GET['format']) && $_GET['format'] === 'json');
    }

    /**
     * Enforce SuperAdmin role; exit with 403 if not granted
     */
    private function enforceRole(int $requiredRole): void
    {
        $mask = (int) Session::get('role_mask', 0);
        if (($mask & $requiredRole) !== $requiredRole) {
            http_response_code(403);
            exit('Access denied: SuperAdmin role required');
        }
    }
}
