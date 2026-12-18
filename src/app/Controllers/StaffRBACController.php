<?php

declare(strict_types=1);

namespace App\Controllers;

require_once __DIR__ . '/../Core/Database.php';
require_once __DIR__ . '/../Core/Audit.php';
require_once __DIR__ . '/../Core/Session.php';
require_once __DIR__ . '/../Middleware/RoleMiddleware.php';
require_once __DIR__ . '/../Services/VenueAccess.php';
require_once __DIR__ . '/../Services/FeatureFlagService.php';
require_once __DIR__ . '/../Services/MailerService.php';

use App\Core\Audit;
use App\Core\Database;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Core\Validator;
use App\Middleware\RoleMiddleware;
use App\Services\VenueAccess;
use App\Services\FeatureFlagService;
use App\Services\MailerService;

/**
 * Staff RBAC Controller: Staff provisioning, role enforcement, and access revocation.
 *
 * Implements Subdomain 5 per docs/SPECIFICATION.md Section 2.2.B.
 * Enforces role boundaries: FrontOfHouse and Kitchen cannot provision staff;
 * Manager (Admin) cannot elevate users to SuperAdmin.
 */
class StaffRBACController
{
    private const ASSIGNABLE_ROLES = [
        RoleMiddleware::ROLE_ADMIN => 'Manager / Admin',
        RoleMiddleware::ROLE_USER => 'User',
        RoleMiddleware::ROLE_FRONTOFHOUSE => 'Front of House',
        RoleMiddleware::ROLE_KITCHEN => 'Kitchen'
    ];

    private function isJsonRequest(): bool
    {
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
     * List all staff members for the restaurant.
     * Restricted to Admin (Manager) only. FrontOfHouse and Kitchen get 403.
     */
    public function index(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);

        $pageSize = 50;
        $page = max(0, (int) ($_GET['page'] ?? 0));
        $countRow = Database::executeQuery(
            'SELECT COUNT(*) AS total FROM users WHERE tenant_id = :org_id',
            ['org_id' => $orgId]
        )->fetch();
        $totalCount = (int) ($countRow['total'] ?? 0);
        $totalPages = (int) ceil($totalCount / $pageSize);
        if ($page >= $totalPages && $totalPages > 0) {
            $page = $totalPages - 1;
        }

        $stmt = Database::executeQuery(
            'SELECT id, email, first_name, last_name, role_mask, created_at
             FROM users
             WHERE tenant_id = :org_id
             ORDER BY last_name ASC, first_name ASC
             LIMIT :limit OFFSET :offset',
            ['org_id' => $orgId, 'limit' => $pageSize, 'offset' => $page * $pageSize]
        );
        $staff = $stmt->fetchAll();

        foreach ($staff as &$member) {
            $mask = (int) $member['role_mask'];
            $member['role_mask'] = $mask;
            $member['role_label'] = self::ASSIGNABLE_ROLES[$mask] ?? 'Custom Role';
        }
        unset($member);

        $invitesStmt = Database::executeQuery(
            'SELECT id, email, created_at, expires_at
             FROM org_invites
             WHERE org_id = :org_id AND claimed_by_user_id IS NULL AND expires_at > CURRENT_TIMESTAMP
             ORDER BY created_at DESC',
            ['org_id' => $orgId]
        );
        $pendingInvites = $invitesStmt->fetchAll();

        $staffFlashErrors = Session::get('staff_flash_errors');
        Session::remove('staff_flash_errors');
        $staffFlashNotice = Session::get('staff_flash_notice');
        Session::remove('staff_flash_notice');

        if ($this->isJsonRequest()) {
            $response->json([
                'org_id' => $orgId,
                'staff' => $staff,
                'pending_invites' => $pendingInvites,
                'pagination' => ['page' => $page, 'total_pages' => $totalPages, 'total_count' => $totalCount]
            ], 200);
            return;
        }

        $title = 'Staff & Role-Based Access Control';
        $pagerQuery = [];
        require_once __DIR__ . '/../Views/admin/staff.php';
    }

    /**
     * Show staff invite/creation form.
     */
    public function create(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);

        if ($this->isJsonRequest()) {
            $response->json([
                'assignable_roles' => self::ASSIGNABLE_ROLES,
                'fields' => [
                    'email' => 'valid email string (required)',
                    'role_mask' => 'integer: 2 (Admin), 4 (User), 8 (FrontOfHouse), 16 (Kitchen)',
                    'first_name' => 'string (optional)',
                    'last_name' => 'string (optional)'
                ]
            ], 200);
            return;
        }

        $title = 'Invite Staff Member';
        require_once __DIR__ . '/../Views/admin/staff.php';
    }

    /**
     * Invite new staff member.
     */
    public function invite(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $body = $request->getBody();

        $email = trim((string) ($body['email'] ?? ''));
        $roleMask = (int) ($body['role_mask'] ?? RoleMiddleware::ROLE_FRONTOFHOUSE);
        $backUrl = '/admin/restaurants/' . urlencode($orgId) . '/staff';

        $fields = [];
        if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
            $fields['email'] = 'Valid email address is required';
        }

        // Privilege escalation defense: cannot assign SuperAdmin
        if (!array_key_exists($roleMask, self::ASSIGNABLE_ROLES) || ($roleMask & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN) {
            $fields['role_mask'] = 'Invalid role selected. SuperAdmin role cannot be assigned';
        }

        if (!empty($fields)) {
            if (!$this->isJsonRequest()) {
                Session::set('staff_flash_errors', $fields);
                $response->redirect($backUrl);
                return;
            }
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
            return;
        }

        $inviteId = 'inv-' . bin2hex(random_bytes(8));
        $rawToken = bin2hex(random_bytes(32));
        $tokenHash = hash('sha256', $rawToken);
        $expiresAt = date('Y-m-d H:i:s', strtotime('+7 days'));

        Database::executeQuery(
            'INSERT INTO org_invites (id, org_id, email, token_hash, expires_at, created_at)
             VALUES (:id, :org_id, :email, :token_hash, :expires_at, CURRENT_TIMESTAMP)',
            [
                'id' => $inviteId,
                'org_id' => $orgId,
                'email' => $email,
                'token_hash' => $tokenHash,
                'expires_at' => $expiresAt
            ]
        );

        Audit::record($orgId, 'INVITE_STAFF', 'org_invites', $inviteId, json_encode([
            'email' => $email,
            'role_mask' => $roleMask,
            'role_label' => self::ASSIGNABLE_ROLES[$roleMask]
        ]));

        // Dispatch the invite email with the acceptance link. Mail failures are
        // swallowed: the invite row is already persisted and remains usable.
        try {
            $inviteUrl = \App\Core\Request::url('/invite/' . $rawToken);
            $roleLabel = self::ASSIGNABLE_ROLES[$roleMask] ?? 'Staff';
            $body = '<p>You have been invited to join a restaurant team on Panlasang Pinoy as <strong>'
                . htmlspecialchars($roleLabel, ENT_QUOTES, 'UTF-8') . '</strong>.</p>'
                . '<p>Accept the invite by signing in with this email address (' . htmlspecialchars($email, ENT_QUOTES, 'UTF-8')
                . ') and opening the link below. The invite expires on ' . htmlspecialchars($expiresAt, ENT_QUOTES, 'UTF-8') . '.</p>';
            MailerService::sendTemplated(
                $email,
                'You are invited to join Panlasang Pinoy',
                'Staff invite',
                $body,
                'Accept invite',
                $inviteUrl,
                $orgId
            );
        } catch (\Throwable $e) {
            // Never break the invite flow on mail transport errors.
        }

        if (!$this->isJsonRequest()) {
            Session::set('staff_flash_notice', 'Staff invite dispatched to ' . $email . '.');
            $response->redirect($backUrl);
            return;
        }

        $response->json([
            'id' => $inviteId,
            'email' => $email,
            'role_mask' => $roleMask,
            'role_label' => self::ASSIGNABLE_ROLES[$roleMask],
            'token' => $rawToken,
            'expires_at' => $expiresAt,
            'status' => 'invited'
        ], 201);
    }

    /**
     * Revoke staff member access.
     */
    public function revokeAccess(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $userId = (string) ($params['user_id'] ?? $request->getParam('user_id') ?? '');
        $backUrl = '/admin/restaurants/' . urlencode($orgId) . '/staff';

        $stmt = Database::executeQuery(
            'SELECT * FROM users WHERE id = :id AND tenant_id = :org_id',
            ['id' => $userId, 'org_id' => $orgId]
        );
        $user = $stmt->fetch();

        if (!$user) {
            if (!$this->isJsonRequest()) {
                Session::set('staff_flash_errors', ['_form' => 'Staff user not found in this organization.']);
                $response->redirect($backUrl);
                return;
            }
            $response->json(['error' => 'Staff user not found in this organization'], 404);
            return;
        }

        // Protection: Cannot revoke a SuperAdmin via tenant admin endpoint
        if (((int) $user['role_mask'] & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN) {
            if (!$this->isJsonRequest()) {
                Session::set('staff_flash_errors', ['_form' => 'SuperAdmin privileges cannot be modified by tenant admins.']);
                $response->redirect($backUrl);
                return;
            }
            $response->json(['error' => 'SuperAdmin privileges cannot be modified by tenant admins'], 403);
            return;
        }

        Database::executeQuery(
            'UPDATE users SET role_mask = 0 WHERE id = :id AND tenant_id = :org_id',
            ['id' => $userId, 'org_id' => $orgId]
        );

        Audit::record($orgId, 'REVOKE_STAFF', 'users', $userId, 'Staff permissions revoked (role_mask set to 0)');

        if (!$this->isJsonRequest()) {
            Session::set('staff_flash_notice', 'Staff access revoked.');
            $response->redirect($backUrl);
            return;
        }

        $response->json(['status' => 'revoked', 'user_id' => $userId], 200);
    }

    /**
     * Update staff role assignment.
     */
    public function updateRole(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $userId = (string) ($params['user_id'] ?? $request->getParam('user_id') ?? '');
        $backUrl = '/admin/restaurants/' . urlencode($orgId) . '/staff';
        $body = $request->getBody();

        $newRole = (int) ($body['role_mask'] ?? 0);

        if (!array_key_exists($newRole, self::ASSIGNABLE_ROLES) || ($newRole & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN) {
            if (!$this->isJsonRequest()) {
                Session::set('staff_flash_errors', ['role_mask' => 'Invalid or forbidden role selected.']);
                $response->redirect($backUrl);
                return;
            }
            $response->json(['error' => 'Validation failed', 'fields' => ['role_mask' => 'Invalid or forbidden role mask']], 422);
            return;
        }

        $stmt = Database::executeQuery(
            'SELECT * FROM users WHERE id = :id AND tenant_id = :org_id',
            ['id' => $userId, 'org_id' => $orgId]
        );
        $user = $stmt->fetch();

        if (!$user) {
            if (!$this->isJsonRequest()) {
                Session::set('staff_flash_errors', ['_form' => 'Staff user not found in this organization.']);
                $response->redirect($backUrl);
                return;
            }
            $response->json(['error' => 'Staff user not found in this organization'], 404);
            return;
        }

        if (((int) $user['role_mask'] & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN) {
            if (!$this->isJsonRequest()) {
                Session::set('staff_flash_errors', ['_form' => 'SuperAdmin privileges cannot be modified by tenant admins.']);
                $response->redirect($backUrl);
                return;
            }
            $response->json(['error' => 'SuperAdmin privileges cannot be modified by tenant admins'], 403);
            return;
        }

        Database::executeQuery(
            'UPDATE users SET role_mask = :role WHERE id = :id AND tenant_id = :org_id',
            ['role' => $newRole, 'id' => $userId, 'org_id' => $orgId]
        );

        Audit::record($orgId, 'UPDATE_ROLE', 'users', $userId, json_encode([
            'before' => (int) $user['role_mask'],
            'after' => $newRole,
            'role_label' => self::ASSIGNABLE_ROLES[$newRole]
        ]));

        if (!$this->isJsonRequest()) {
            Session::set('staff_flash_notice', 'Role updated to ' . self::ASSIGNABLE_ROLES[$newRole] . '.');
            $response->redirect($backUrl);
            return;
        }

        $response->json([
            'status' => 'updated',
            'user_id' => $userId,
            'role_mask' => $newRole,
            'role_label' => self::ASSIGNABLE_ROLES[$newRole]
        ], 200);
    }
}
