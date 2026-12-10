<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Database;
use App\Core\ListQuery;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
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
 *
 * @author DCIT24 Wave 1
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
                'SELECT id, name, subdomain, is_active, created_at FROM tenants ORDER BY created_at DESC'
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
            Database::executeQuery(
                'INSERT INTO tenants (id, name, subdomain, is_active, created_at) VALUES (:id, :name, :subdomain, 1, CURRENT_TIMESTAMP)',
                [
                    'id' => $id,
                    'name' => $name,
                    'subdomain' => $subdomain,
                ]
            );

            $response->redirect('/superadmin/organizations');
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
                'SELECT id, name, subdomain, is_active FROM tenants WHERE id = :id',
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

        $isActive = isset($body['is_active']) ? 1 : 0;

        try {
            Database::executeQuery(
                'UPDATE tenants SET name = :name, subdomain = :subdomain, is_active = :is_active WHERE id = :id',
                [
                    'id' => $tenantId,
                    'name' => $name,
                    'subdomain' => $subdomain,
                    'is_active' => $isActive,
                ]
            );

            $response->redirect('/superadmin/organizations');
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
