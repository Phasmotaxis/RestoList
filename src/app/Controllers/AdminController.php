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
use App\Services\MailerService;
use App\Services\PlatformSettingsService;
use App\Services\VenueAccess;
use PDOException;

/**
 * Tenant Admin Controller: Organization user management and audit oversight.
 *
 * Provides tenant-scoped dashboards, user CRUD operations (create, read, update, delete),
 * and audit log visibility. Admin role cannot assign SuperAdmin (prevents privilege escalation).
 */
class AdminController
{
    private const SORT_COLUMNS = [
        'name' => ['u.last_name', 'u.first_name'],
        'email' => ['u.email'],
        'role' => ['u.role_mask'],
        'created' => ['u.created_at'],
    ];

    private const ROLE_FILTERS = [
        'admin' => RoleMiddleware::ROLE_ADMIN,
        'user' => RoleMiddleware::ROLE_USER,
    ];

    /** Roles a tenant admin may assign. SuperAdmin is never assignable here. */
    private const ASSIGNABLE_ROLES = [RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_USER];

    /**
     * Helper: Detect JSON request format (Accept header or ?format=json).
     *
     * @return bool true if Accept header contains application/json or ?format=json parameter present.
     */
    private function isJsonRequest(): bool
    {
        return (strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false)
            || (strpos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') !== false)
            || (isset($_GET['format']) && $_GET['format'] === 'json');
    }

    /**
     * Render tenant admin dashboard: org overview, user count, recent audit logs.
     *
     * Requires Admin role. Displays tenant info, user count, and 10 recent audit entries.
     *
     * @param Request $request HTTP request object.
     * @param Response $response HTTP response object.
     *
     * @return void Requires admin dashboard view.
     *
     * @throws Exit On role check failure (HTTP 403).
     */
    public function dashboard(Request $request, Response $response): void
    {
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE, RoleMiddleware::ROLE_KITCHEN]);
        $tenantId = Session::get('tenant_id');

        $tenant = Database::executeQuery('SELECT * FROM tenants WHERE id = :id', ['id' => $tenantId])->fetch();
        $userCount = (int) (Database::executeQuery('SELECT COUNT(*) as count FROM users WHERE tenant_id = :id', ['id' => $tenantId])->fetch()['count'] ?? 0);
        $recentLogs = Database::executeQuery('SELECT * FROM audit_logs WHERE tenant_id = :id ORDER BY created_at DESC LIMIT 10', ['id' => $tenantId])->fetchAll();

        require_once __DIR__ . '/../Views/dashboards/admin.php';
    }

    /**
     * List tenant users with search, sort, role filter (paginated).
     *
     * Requires Admin role. Renders user list view with search/sort query params.
     *
     * @param Request $request HTTP request (GET params: q, sort, dir, role, page, limit).
     * @param Response $response HTTP response object.
     *
     * @return void Requires users list view.
     */
    public function users(Request $request, Response $response): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $this->renderUsers($response, [], [], 200);
    }

    /**
     * Create new tenant user via POST (email, names, password, role).
     *
     * Requires Admin role and valid CSRF token. Validates email, names (UTF-8), password strength,
     * and role (Admin or User only; SuperAdmin cannot be assigned). On validation error, re-renders form with errors.
     * On success, creates user with bcrypt hashed password and logs audit trail.
     *
     * @param Request $request HTTP request with POST body (email, first_name, last_name, password, role_mask).
     * @param Response $response HTTP response object.
     *
     * @return void Redirects on success or re-renders form with errors.
     *
     * @throws Exit On CSRF failure or role check failure (HTTP 403).
     */
    public function createUser(Request $request, Response $response): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        Session::verifyCsrf();
        $tenantId = Session::get('tenant_id');

        $body = $request->getBody();
        $old = [
            'email' => trim((string) ($body['email'] ?? '')),
            'first_name' => trim((string) ($body['first_name'] ?? '')),
            'last_name' => trim((string) ($body['last_name'] ?? '')),
            'role_mask' => (string) ($body['role_mask'] ?? RoleMiddleware::ROLE_USER),
        ];
        $password = (string) ($body['password'] ?? '');
        $roleMask = (int) $old['role_mask'];

        $errors = array_filter([
            'email' => Validator::email($old['email']),
            'first_name' => Validator::name($old['first_name'], 'First name'),
            'last_name' => Validator::name($old['last_name'], 'Last name'),
            'password' => Validator::password($password),
            'role_mask' => in_array($roleMask, self::ASSIGNABLE_ROLES, true) ? null : 'Choose a valid role.',
        ]);
        if ($errors !== []) {
            $this->renderUsers($response, $errors, $old, 422);
            return;
        }

        $id = 'usr-' . bin2hex(random_bytes(6));
        try {
            Database::executeQuery(
                'INSERT INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask) VALUES (:id, :tenant_id, :email, :password_hash, :first_name, :last_name, :role_mask)',
                [
                    'id' => $id,
                    'tenant_id' => $tenantId,
                    'email' => $old['email'],
                    'password_hash' => password_hash($password, PASSWORD_BCRYPT),
                    'first_name' => $old['first_name'],
                    'last_name' => $old['last_name'],
                    'role_mask' => $roleMask,
                ]
            );
        } catch (PDOException $e) {
            if (Validator::isUniqueViolation($e)) {
                $this->renderUsers($response, ['email' => 'This email address is already registered.'], $old, 422);
                return;
            }
            throw $e;
        }

        Audit::record((string) $tenantId, 'USER_CREATE', 'users', $id, 'Admin provisioned a tenant user');

        if ($this->isJsonRequest()) {
            $response->json(['status' => 'created', 'user_id' => $id], 201);
            return;
        }

        $response->redirect('/admin/users');
    }

    public function editUser(Request $request, Response $response): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $user = $this->findManageableUser(ListQuery::str($_GET['id'] ?? ''));
        if ($user === null) {
            $this->renderNotFound($response);
            return;
        }
        $this->renderEdit($response, $user, [], 200);
    }

    public function updateUser(Request $request, Response $response): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        Session::verifyCsrf();
        $tenantId = (string) Session::get('tenant_id');
        $body = $request->getBody();

        $current = $this->findManageableUser((string) ($body['id'] ?? ''));
        if ($current === null) {
            $this->renderNotFound($response);
            return;
        }

        $submitted = [
            'first_name' => trim((string) ($body['first_name'] ?? '')),
            'last_name' => trim((string) ($body['last_name'] ?? '')),
            'role_mask' => (int) ($body['role_mask'] ?? 0),
        ];
        $password = (string) ($body['password'] ?? '');

        $errors = array_filter([
            'first_name' => Validator::name($submitted['first_name'], 'First name'),
            'last_name' => Validator::name($submitted['last_name'], 'Last name'),
            'role_mask' => $this->roleError($current, $submitted['role_mask']),
            'password' => $password !== '' ? Validator::password($password) : null,
        ]);
        if ($errors !== []) {
            $this->renderEdit($response, array_merge($current, $submitted), $errors, 422);
            return;
        }

        $labels = ['first_name' => 'First name', 'last_name' => 'Last name', 'role_mask' => 'Role mask'];
        $changes = [];
        foreach ($labels as $field => $label) {
            if ((string) $current[$field] !== (string) $submitted[$field]) {
                $changes[] = "{$label}: {$current[$field]} -> {$submitted[$field]}";
            }
        }
        if ($password !== '') {
            $changes[] = 'Password: updated';
        }

        if ($changes !== []) {
            $sql = 'UPDATE users SET first_name = :first_name, last_name = :last_name, role_mask = :role_mask';
            $params = [
                'first_name' => $submitted['first_name'],
                'last_name' => $submitted['last_name'],
                'role_mask' => $submitted['role_mask'],
                'id' => $current['id'],
                'tenant_id' => $tenantId,
            ];
            if ($password !== '') {
                $sql .= ', password_hash = :password_hash';
                $params['password_hash'] = password_hash($password, PASSWORD_BCRYPT);
            }
            $sql .= ' WHERE id = :id AND tenant_id = :tenant_id';
            Database::executeQuery($sql, $params);
            foreach ($changes as $change) {
                Audit::record($tenantId, 'USER_UPDATE', 'users', (string) $current['id'], $change);
            }
        }

        $response->redirect('/admin/users');
    }

    public function deleteUser(Request $request, Response $response): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        Session::verifyCsrf();
        $tenantId = (string) Session::get('tenant_id');
        $body = $request->getBody();

        $current = $this->findManageableUser((string) ($body['id'] ?? ''));
        if ($current === null) {
            $this->renderNotFound($response);
            return;
        }

        $errors = [];
        if ((string) $current['id'] === (string) Session::get('user_id')) {
            $errors['_form'] = 'You cannot delete your own account.';
        } elseif ((string) ($body['confirm'] ?? '') !== '1') {
            $errors['confirm'] = 'Tick the confirmation box to delete this user.';
        }
        if ($errors !== []) {
            $this->renderEdit($response, $current, $errors, 422);
            return;
        }

        Database::executeQuery(
            'DELETE FROM users WHERE id = :id AND tenant_id = :tenant_id',
            ['id' => $current['id'], 'tenant_id' => $tenantId]
        );
        Audit::record($tenantId, 'USER_DELETE', 'users', (string) $current['id'], 'Admin deleted a tenant user');

        $response->redirect('/admin/users');
    }

    /**
     * Loads a user only when it belongs to the caller's tenant and is not a SuperAdmin.
     */
    private function findManageableUser(string $id): ?array
    {
        $row = Database::executeQuery(
            'SELECT id, email, first_name, last_name, role_mask FROM users WHERE id = :id AND tenant_id = :tenant_id',
            ['id' => $id, 'tenant_id' => Session::get('tenant_id')]
        )->fetch();

        if ($row === false) {
            return null;
        }
        if (((int) $row['role_mask'] & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN) {
            return null;
        }
        return $row;
    }

    private function roleError(array $current, int $role): ?string
    {
        if ($role === (int) $current['role_mask'] && $role !== 0) {
            return null;
        }
        if (!in_array($role, self::ASSIGNABLE_ROLES, true)) {
            return 'Choose a valid role.';
        }
        if ((string) $current['id'] === (string) Session::get('user_id') && $role !== (int) $current['role_mask']) {
            return 'You cannot change your own role.';
        }
        return null;
    }

    private function renderUsers(Response $response, array $errors, array $old, int $status): void
    {
        $tenantId = Session::get('tenant_id');
        $list = ListQuery::fromRequest(self::SORT_COLUMNS, self::ROLE_FILTERS);

        $where = 'u.tenant_id = :tenant_id';
        $params = ['tenant_id' => $tenantId];
        if ($list['q'] !== '') {
            // Each named placeholder is used once; PDO with emulated prepares off rejects reuse.
            $where .= " AND (u.email LIKE :q_email ESCAPE '!' OR u.first_name LIKE :q_first ESCAPE '!' OR u.last_name LIKE :q_last ESCAPE '!')";
            $params += ['q_email' => $list['likePattern'], 'q_first' => $list['likePattern'], 'q_last' => $list['likePattern']];
        }
        if ($list['roleMask'] !== null) {
            $where .= ' AND u.role_mask = :role_mask';
            $params['role_mask'] = $list['roleMask'];
        }

        $pageSize = 50;
        $page = max(0, (int) ($_GET['page'] ?? 0));
        $countRow = Database::executeQuery("SELECT COUNT(*) AS total FROM users u WHERE {$where}", $params)->fetch();
        $totalCount = (int) ($countRow['total'] ?? 0);
        $totalPages = (int) ceil($totalCount / $pageSize);
        if ($page >= $totalPages && $totalPages > 0) {
            $page = $totalPages - 1;
        }

        $sql = "SELECT u.id, u.email, u.first_name, u.last_name, u.role_mask, u.created_at FROM users u WHERE {$where} ORDER BY {$list['orderBy']} LIMIT :limit OFFSET :offset";
        $params['limit'] = $pageSize;
        $params['offset'] = $page * $pageSize;
        $users = Database::executeQuery($sql, $params)->fetchAll();

        if ($this->isJsonRequest()) {
            $response->json($errors === [] ? ['users' => $users, 'pagination' => ['page' => $page, 'total_pages' => $totalPages, 'total_count' => $totalCount]] : ['errors' => $errors], $status);
        }

        $sortLabels = ['name' => 'Name', 'email' => 'Email', 'role' => 'Role', 'created' => 'Registered'];
        $pagerQuery = array_filter(['q' => $list['q'], 'role' => $list['role'], 'sort' => $list['sort'], 'dir' => $list['dir']], static fn ($v) => $v !== '' && $v !== null);
        http_response_code($status);
        require_once __DIR__ . '/../Views/admin/users.php';
    }

    private function renderEdit(Response $response, array $user, array $errors, int $status): void
    {
        http_response_code($status);
        require_once __DIR__ . '/../Views/admin/user_edit.php';
    }

    /**
     * Tenant settings page (minimal): mail transport test console.
     *
     * Route: GET /admin/settings
     */
    public function settings(Request $request, Response $response): void
    {
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $title = 'Settings - Admin';
        $mailFlash = Session::get('mail_test_flash');
        Session::remove('mail_test_flash');
        $mailResult = is_array($mailFlash) ? $mailFlash : null;
        $bioFlash = Session::get('bio_flash');
        Session::remove('bio_flash');
        $bioResult = is_array($bioFlash) ? $bioFlash : null;
        $partyFlash = Session::get('party_flash');
        Session::remove('party_flash');
        $partyResult = is_array($partyFlash) ? $partyFlash : null;

        $tenant = null;
        $orgId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
        if ($orgId !== '') {
            $hasBounds = Database::columnExists('tenants', 'min_party_size') && Database::columnExists('tenants', 'max_party_size');
            $cols = $hasBounds ? 'id, name, bio, min_party_size, max_party_size' : 'id, name, bio';
            $stmt = Database::getConnection()->prepare("SELECT {$cols} FROM tenants WHERE id = :id");
            $stmt->execute([':id' => $orgId]);
            $tenant = $stmt->fetch() ?: null;
        }
        $platformSettings = PlatformSettingsService::all();
        $platformFlash = Session::get('platform_flash');
        Session::remove('platform_flash');
        $venues = VenueAccess::venuesForUser(
            (string) Session::get('user_id', ''),
            (int) Session::get('role_mask', 0),
            $tenantId = (string) (Session::get('tenant_id') ?? '')
        );

        require_once __DIR__ . '/../Views/admin/settings.php';
    }

    /**
     * Update the tenant's public bio/tagline shown on the booking hero.
     *
     * Route: POST /admin/settings/bio
     */
    public function updateBio(Request $request, Response $response): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);

        $orgId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
        $bio = trim((string) $request->getParam('bio', ''));

        if (mb_strlen($bio) > 280) {
            Session::set('bio_flash', ['ok' => false, 'message' => 'Bio must be 280 characters or fewer.']);
            $response->redirect('/admin/settings');
            return;
        }

        if ($orgId === '') {
            Session::set('bio_flash', ['ok' => false, 'message' => 'No tenant is associated with your session.']);
            $response->redirect('/admin/settings');
            return;
        }

        try {
            $stmt = Database::getConnection()->prepare('UPDATE tenants SET bio = :bio WHERE id = :id');
            $stmt->execute([':bio' => $bio !== '' ? $bio : null, ':id' => $orgId]);
        } catch (\Throwable $e) {
            Session::set('bio_flash', ['ok' => false, 'message' => 'Could not save the bio. Please try again.']);
            $response->redirect('/admin/settings');
            return;
        }

        Audit::log(
            $orgId,
            (string) Session::get('user_id', ''),
            'UPDATE_BIO',
            'settings',
            'tenant',
            'Tenant bio updated'
        );

        Session::set('bio_flash', ['ok' => true, 'message' => $bio !== '' ? 'Bio saved.' : 'Bio cleared.']);
        $response->redirect('/admin/settings');
    }

    /**
     * Update the tenant's online party size bounds (min/max guests per booking).
     *
     * Route: POST /admin/settings/party-limits
     */
    public function updatePartyLimits(Request $request, Response $response): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);

        $orgId = (string) (Session::get('tenant_id') ?? Session::get('org_id') ?? '');
        $min = (int) $request->getParam('min_party_size', 0);
        $max = (int) $request->getParam('max_party_size', 0);

        $fail = function (string $message) use ($response): void {
            Session::set('party_flash', ['ok' => false, 'message' => $message]);
            $response->redirect('/admin/settings');
        };

        if ($orgId === '') {
            $fail('No tenant is associated with your session.');
            return;
        }
        if (!Database::columnExists('tenants', 'min_party_size') || !Database::columnExists('tenants', 'max_party_size')) {
            $fail('Party size limits are not available yet (migration pending).');
            return;
        }
        if ($min < 1 || $min > 50 || $max < 1 || $max > 50) {
            $fail('Party size bounds must each be between 1 and 50.');
            return;
        }
        if ($min > $max) {
            $fail('Minimum party size cannot exceed the maximum.');
            return;
        }

        try {
            $stmt = Database::getConnection()->prepare('UPDATE tenants SET min_party_size = :min, max_party_size = :max WHERE id = :id');
            $stmt->execute([':min' => $min, ':max' => $max, ':id' => $orgId]);
        } catch (\Throwable $e) {
            $fail('Could not save party size limits. Please try again.');
            return;
        }

        Audit::log(
            $orgId,
            (string) Session::get('user_id', ''),
            'UPDATE_PARTY_LIMITS',
            'settings',
            'tenant',
            "Party size bounds set to {$min}-{$max}"
        );

        Session::set('party_flash', ['ok' => true, 'message' => "Party size limits saved ({$min}–{$max} guests)."]);
        $response->redirect('/admin/settings');
    }

    /**
     * Send a test email to the authenticated admin's own address.
     *
     * Route: POST /admin/settings/test-email
     */
    public function testEmail(Request $request, Response $response): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);

        $email = strtolower(trim((string) Session::get('email', '')));
        $orgId = (string) (Session::get('tenant_id') ?? '');

        if ($email === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
            Session::set('mail_test_flash', ['ok' => false, 'message' => 'No valid account email is associated with your session.']);
            $response->redirect('/admin/settings');
            return;
        }

        $result = ['status' => 'failed', 'code' => 0, 'response' => 'not attempted'];
        try {
            $result = MailerService::sendTemplated(
                $email,
                'Panlasang Pinoy mail test',
                'Mail transport test',
                '<p>This is a test message from the Panlasang Pinoy ERP. If you received it, outbound mail delivery is working.</p>',
                '',
                '',
                $orgId !== '' ? $orgId : null
            );
        } catch (\Throwable $e) {
            $result = ['status' => 'failed', 'code' => 0, 'response' => $e->getMessage()];
        }

        $ok = in_array($result['status'], ['sent', 'logged'], true);
        $label = $result['status'] === 'sent' ? 'sent' : ($result['status'] === 'logged' ? 'logged (SMTP not configured)' : 'failed');
        Session::set('mail_test_flash', [
            'ok' => $ok,
            'message' => 'Test email to ' . $email . ' ' . $label . '.',
            'status' => $result['status'],
        ]);

        Audit::log(
            $orgId !== '' ? $orgId : null,
            (string) Session::get('user_id', ''),
            'TEST_EMAIL',
            'settings',
            'mail',
            'Test email dispatch: ' . $result['status']
        );

        $response->redirect('/admin/settings');
    }

    /**
     * Update platform booking policy settings. Route: POST /admin/settings/platform
     */
    public function updatePlatformSettings(Request $request, Response $response): void
    {
        Session::verifyCsrf();
        RoleMiddleware::handle(RoleMiddleware::ROLE_ADMIN);
        $body = $request->getBody();
        $input = [];
        if (isset($body['advance_booking_days'])) {
            $days = (int) $body['advance_booking_days'];
            if ($days < 1 || $days > 365) {
                Session::set('platform_flash', ['ok' => false, 'message' => 'Advance booking window must be 1-365 days.']);
                $response->redirect('/admin/settings');
                return;
            }
            $input['advance_booking_days'] = (string) $days;
        }
        if (isset($body['cancellation_cutoff_hours'])) {
            $hours = (int) $body['cancellation_cutoff_hours'];
            if ($hours < 0 || $hours > 168) {
                Session::set('platform_flash', ['ok' => false, 'message' => 'Cancellation cutoff must be 0-168 hours.']);
                $response->redirect('/admin/settings');
                return;
            }
            $input['cancellation_cutoff_hours'] = (string) $hours;
        }
        $input['auto_confirm'] = !empty($body['auto_confirm']) && (string) $body['auto_confirm'] !== '0' ? '1' : '0';
        $input['maintenance_mode'] = !empty($body['maintenance_mode']) && (string) $body['maintenance_mode'] !== '0' ? '1' : '0';
        PlatformSettingsService::update($input);
        Audit::log((string) (Session::get('tenant_id') ?? ''), (string) Session::get('user_id', ''), 'UPDATE_PLATFORM_SETTINGS', 'settings', 'platform', json_encode($input));
        Session::set('platform_flash', ['ok' => true, 'message' => 'Platform booking settings saved.']);
        $response->redirect('/admin/settings');
    }

    /**
     * Switch active venue for a multi-venue administrator. Route: POST /admin/switch-venue
     */
    public function switchVenue(Request $request, Response $response): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE, RoleMiddleware::ROLE_KITCHEN]);
        $orgId = trim((string) $request->getParam('org_id', ''));
        if ($orgId === '' || !VenueAccess::switchTo($orgId)) {
            http_response_code(403);
            $response->json(['error' => 'Venue access denied'], 403);
            return;
        }
        Audit::log($orgId, (string) Session::get('user_id', ''), 'SWITCH_VENUE', 'tenants', $orgId, 'Switched active venue');
        $back = (string) ($request->getParam('redirect', '/admin/dashboard'));
        if (!str_starts_with($back, '/') || str_starts_with($back, '//')) {
            $back = '/admin/dashboard';
        }
        $response->redirect($back);
    }

    private function renderNotFound(Response $response): void
    {
        $response->setStatusCode(404);
        require_once __DIR__ . '/../Views/errors/404.php';
    }
}
