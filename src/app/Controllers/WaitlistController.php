<?php

declare(strict_types=1);

namespace App\Controllers;

require_once __DIR__ . '/../Core/Database.php';
require_once __DIR__ . '/../Core/Audit.php';
require_once __DIR__ . '/../Core/Session.php';
require_once __DIR__ . '/../Middleware/RoleMiddleware.php';
require_once __DIR__ . '/../Services/TableAllocator.php';
require_once __DIR__ . '/../Services/NotificationService.php';
require_once __DIR__ . '/../Services/MailerService.php';
require_once __DIR__ . '/../Services/VenueAccess.php';

use App\Core\Audit;
use App\Core\Database;
use App\Core\ListQuery;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Middleware\RoleMiddleware;
use App\Services\MailerService;
use App\Services\NotificationService;
use App\Services\TableAllocator;
use App\Services\VenueAccess;

/**
 * Waitlist Controller: Real-time walk-in queue, position management, and backfill.
 *
 * Implements Subdomain 3 per docs/SPECIFICATION.md Section 2.2.B.
 */
class WaitlistController
{
    private const SORT_ALLOWLIST = [
        'created_at' => 'w.created_at',
        'party_size' => 'w.party_size',
        'position' => 'w.position',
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

    /**
     * List active waitlist entries. Auto-expires stale entries older than 24 hours.
     */
    public function index(Request $request, Response $response, array $params = []): void
    {
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);

        // Auto-expire entries waiting longer than 24 hours
        try {
            $cutoff = gmdate('Y-m-d H:i:s', time() - 86400);
            Database::executeQuery(
                "UPDATE waitlist_entries SET status = 'expired'
                 WHERE org_id = :org_id AND status = 'waiting' AND join_at < :cutoff",
                ['org_id' => $orgId, 'cutoff' => $cutoff]
            );
        } catch (\Throwable $e) {
            // Ignore date format drift on legacy rows.
        }

        $q = trim((string) ($request->getParam('q') ?? ''));
        $status = trim((string) ($request->getParam('status') ?? ''));
        $sort = ListQuery::str($_GET['sort'] ?? $request->getParam('sort') ?? '');
        $dir = strtoupper(ListQuery::str($_GET['dir'] ?? $request->getParam('dir') ?? 'ASC'));
        $sortDir = ($dir === 'DESC') ? 'DESC' : 'ASC';
        $sortCol = self::SORT_ALLOWLIST[$sort] ?? null;
        $orderBy = $sortCol !== null ? "{$sortCol} {$sortDir}" : 'w.position ASC, w.join_at ASC';

        $where = ['w.org_id = :org_id'];
        $bindings = ['org_id' => $orgId];

        if ($status !== '' && in_array($status, ['waiting', 'notified', 'cancelled', 'seated', 'expired'], true)) {
            $where[] = 'w.status = :status';
            $bindings['status'] = $status;
        } else {
            $where[] = 'w.status IN ("waiting", "notified")';
        }

        if ($q !== '') {
            $where[] = '(w.preferred_zone LIKE :q OR z.name LIKE :q)';
            $bindings['q'] = '%' . str_replace(['!', '%', '_'], ['!!', '!%', '!_'], $q) . '%';
        }
        $whereSql = implode(' AND ', $where);

        $stmt = Database::executeQuery(
            "SELECT w.*, z.name as zone_name
             FROM waitlist_entries w
             LEFT JOIN dining_zones z ON w.preferred_zone = z.id
             WHERE {$whereSql}
             ORDER BY {$orderBy}",
            $bindings
        );
        $entries = $stmt->fetchAll();

        foreach ($entries as &$entry) {
            $entry['party_size'] = (int) $entry['party_size'];
            $entry['position'] = (int) $entry['position'];
        }
        unset($entry);

        if ($this->isJsonRequest()) {
            $response->json([
                'org_id' => $orgId,
                'data' => $entries,
                'count' => count($entries)
            ], 200);
            return;
        }

        $zones = Database::executeQuery(
            'SELECT id, name FROM dining_zones WHERE org_id = :org_id AND archived_at IS NULL ORDER BY name ASC',
            ['org_id' => $orgId]
        )->fetchAll() ?: [];
        $title = 'Waitlist & Walk-ins';
        require_once __DIR__ . '/../Views/admin/waitlist.php';
    }

    /**
     * Add party to waitlist.
     */
    public function add(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $body = $request->getBody();

        $partySize = (int) ($body['party_size'] ?? 0);
        $preferredZone = !empty($body['preferred_zone']) ? (string) $body['preferred_zone'] : null;
        $customerId = !empty($body['customer_id']) ? (string) $body['customer_id'] : null;

        $fields = [];
        if ($partySize < 1 || $partySize > 20) {
            $fields['party_size'] = 'Party size must be between 1 and 20';
        }

        if (!empty($fields)) {
            $response->json(['error' => 'Validation failed', 'fields' => $fields], 422);
            return;
        }

        $maxStmt = Database::executeQuery(
            'SELECT COALESCE(MAX(position), 0) as max_pos FROM waitlist_entries WHERE org_id = :org_id AND status = "waiting"',
            ['org_id' => $orgId]
        );
        $nextPos = ((int) ($maxStmt->fetch()['max_pos'] ?? 0)) + 1;

        $id = 'wl-' . bin2hex(random_bytes(8));
        Database::executeQuery(
            'INSERT INTO waitlist_entries (id, org_id, customer_id, party_size, preferred_zone, position, status, join_at)
             VALUES (:id, :org_id, :customer_id, :party_size, :zone, :position, "waiting", CURRENT_TIMESTAMP)',
            [
                'id' => $id,
                'org_id' => $orgId,
                'customer_id' => $customerId,
                'party_size' => $partySize,
                'zone' => $preferredZone,
                'position' => $nextPos
            ]
        );

        Audit::record($orgId, 'ADD_WAITLIST', 'waitlist_entries', $id, json_encode([
            'party_size' => $partySize,
            'position' => $nextPos,
            'preferred_zone' => $preferredZone
        ]));

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/waitlist');
            return;
        }

        $response->json([
            'id' => $id,
            'org_id' => $orgId,
            'party_size' => $partySize,
            'position' => $nextPos,
            'status' => 'waiting',
            'join_at' => date('Y-m-d H:i:s')
        ], 201);
    }

    /**
     * Update waitlist queue position.
     */
    public function updatePosition(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $entryId = (string) ($params['entry_id'] ?? $request->getParam('entry_id') ?? '');
        $body = $request->getBody();

        $newPosition = max(1, (int) ($body['position'] ?? 1));

        $stmt = Database::executeQuery(
            'SELECT * FROM waitlist_entries WHERE id = :id AND org_id = :org_id',
            ['id' => $entryId, 'org_id' => $orgId]
        );
        $entry = $stmt->fetch();

        if (!$entry) {
            $response->json(['error' => 'Waitlist entry not found'], 404);
            return;
        }

        Database::executeQuery(
            'UPDATE waitlist_entries SET position = :pos WHERE id = :id AND org_id = :org_id',
            ['pos' => $newPosition, 'id' => $entryId, 'org_id' => $orgId]
        );

        Audit::record($orgId, 'REORDER_WAITLIST', 'waitlist_entries', $entryId, "Position moved to {$newPosition}");

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/waitlist');
            return;
        }

        $response->json([
            'id' => $entryId,
            'position' => $newPosition,
            'status' => 'updated'
        ], 200);
    }

    /**
     * Dispatch notification to waitlisted guest when table is ready.
     */
    public function notify(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $entryId = (string) ($params['entry_id'] ?? $request->getParam('entry_id') ?? '');

        $stmt = Database::executeQuery(
            'SELECT * FROM waitlist_entries WHERE id = :id AND org_id = :org_id',
            ['id' => $entryId, 'org_id' => $orgId]
        );
        $entry = $stmt->fetch();

        if (!$entry) {
            $response->json(['error' => 'Waitlist entry not found'], 404);
            return;
        }

        Database::executeQuery(
            'UPDATE waitlist_entries SET status = "notified" WHERE id = :id AND org_id = :org_id',
            ['id' => $entryId, 'org_id' => $orgId]
        );

        Audit::record($orgId, 'NOTIFY_WAITLIST', 'waitlist_entries', $entryId, 'Notification dispatched to customer');

        // Dispatch "table ready" email when the waitlisted party has a resolvable
        // email address. Mail failures never break the notify flow.
        try {
            $recipient = self::resolveWaitlistRecipient($orgId, $entry);
            if (filter_var($recipient, FILTER_VALIDATE_EMAIL)) {
                MailerService::sendTemplated(
                    $recipient,
                    'Your table is ready — Panlasang Pinoy',
                    'Table ready',
                    '<p>A table is ready for your party of <strong>' . (int) $entry['party_size']
                        . '</strong>. Please proceed to the host stand to be seated.</p>',
                    '',
                    '',
                    $orgId
                );
            }
        } catch (\Throwable $e) {
            // Mail transport failures are non-fatal.
        }

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/waitlist');
            return;
        }

        $response->json([
            'id' => $entryId,
            'status' => 'notified',
            'message' => 'Notification dispatched to customer'
        ], 200);
    }

    /**
     * Remove party from waitlist.
     */
    public function remove(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $entryId = (string) ($params['entry_id'] ?? $request->getParam('entry_id') ?? '');

        $stmt = Database::executeQuery(
            'SELECT * FROM waitlist_entries WHERE id = :id AND org_id = :org_id',
            ['id' => $entryId, 'org_id' => $orgId]
        );
        $entry = $stmt->fetch();

        if (!$entry) {
            $response->json(['error' => 'Waitlist entry not found'], 404);
            return;
        }

        Database::executeQuery(
            'UPDATE waitlist_entries SET status = "cancelled" WHERE id = :id AND org_id = :org_id',
            ['id' => $entryId, 'org_id' => $orgId]
        );

        Audit::record($orgId, 'REMOVE_WAITLIST', 'waitlist_entries', $entryId, 'Removed from waitlist');

        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/waitlist');
            return;
        }

        $response->json(['status' => 'removed', 'id' => $entryId], 200);
    }

    /**
     * Promote a waitlist entry to a confirmed reservation with explicit date/time.
     * Route: POST /admin/waitlist/:entry_id/promote
     */
    public function promote(Request $request, Response $response, array $params = []): void
    {
        Session::verifyCsrf();
        RoleMiddleware::hasAnyRole([RoleMiddleware::ROLE_ADMIN, RoleMiddleware::ROLE_FRONTOFHOUSE]);
        $orgId = $this->getAuthorizedOrgId($request, $params);
        $entryId = (string) ($params['entry_id'] ?? $request->getParam('entry_id') ?? '');
        $entry = Database::executeQuery(
            'SELECT * FROM waitlist_entries WHERE id = :id AND org_id = :org_id',
            ['id' => $entryId, 'org_id' => $orgId]
        )->fetch();
        if (!$entry) {
            $response->json(['error' => 'Waitlist entry not found'], 404);
            return;
        }
        if (in_array($entry['status'], ['cancelled', 'seated', 'expired'], true)) {
            $response->json(['error' => 'Waitlist entry is no longer active'], 422);
            return;
        }
        $body = $request->getBody();
        $date = trim((string) ($body['date'] ?? ''));
        $time = trim((string) ($body['time'] ?? ''));
        if ($date !== '' && preg_match('/^\d{2}:\d{2}$/', $time)) {
            $startTime = new \DateTime($date . 'T' . $time, new \DateTimeZone('Asia/Manila'));
            $startTime->setTimezone(new \DateTimeZone('UTC'));
        } else {
            $startTime = new \DateTime('now', new \DateTimeZone('UTC'));
        }
        $min = (int) $startTime->format('i');
        $startTime->setTime((int) $startTime->format('H'), (int) floor($min / 15) * 15, 0);
        $endTime = (clone $startTime)->add(new \DateInterval('PT90M'));
        $startAt = $startTime->format('Y-m-d H:i:s');
        $endAt = $endTime->format('Y-m-d H:i:s');
        $partySize = (int) $entry['party_size'];

        $tableIds = $body['table_ids'] ?? [];
        if (is_string($tableIds)) {
            $decoded = json_decode($tableIds, true);
            $tableIds = is_array($decoded) ? $decoded : [];
        }
        if (!is_array($tableIds) || $tableIds === []) {
            $hasStatus = Database::columnExists('dining_tables', 'status');
            $statusClause = $hasStatus ? " AND COALESCE(status,'available') NOT IN ('occupied','seated','cleaning','turnaround','unavailable','maintenance')" : '';
            $candidates = Database::getConnection()->prepare(
                "SELECT id FROM dining_tables WHERE org_id = :org_id AND archived_at IS NULL AND capacity >= :cap{$statusClause} ORDER BY capacity ASC"
            );
            $candidates->execute([':org_id' => $orgId, ':cap' => $partySize]);
            foreach ($candidates->fetchAll() as $cand) {
                $conflict = Database::executeQuery(
                    "SELECT COUNT(*) AS cnt FROM reservation_slots WHERE org_id = :org_id AND table_id = :tid AND slot_start_utc >= :start AND slot_start_utc < :end",
                    ['org_id' => $orgId, 'tid' => $cand['id'], 'start' => $startAt, 'end' => $endAt]
                )->fetch();
                if ((int) ($conflict['cnt'] ?? 0) === 0) {
                    $tableIds = [(string) $cand['id']];
                    break;
                }
            }
        }
        if ($tableIds === []) {
            $response->json(['error' => 'No table available for this party at the selected time'], 409);
            return;
        }
        try {
            $resId = TableAllocator::allocateReservation(
                $orgId,
                array_map('strval', $tableIds),
                $startAt,
                $endAt,
                $partySize,
                $entry['customer_id'] ?: null,
                $entry['notes'] ?? 'Promoted from waitlist ' . $entryId,
                null,
                'confirmed'
            );
        } catch (\Throwable $e) {
            $response->json(['error' => 'Promotion conflict', 'message' => $e->getMessage()], 409);
            return;
        }
        Database::executeQuery(
            "UPDATE waitlist_entries SET status = 'seated', promoted_to_reservation_id = :res WHERE id = :id AND org_id = :org_id",
            ['res' => $resId, 'id' => $entryId, 'org_id' => $orgId]
        );
        Audit::record($orgId, 'WAITLIST_PROMOTE', 'waitlist_entries', $entryId, "Promoted to reservation {$resId}");
        if (!$this->isJsonRequest()) {
            $response->redirect('/admin/waitlist');
            return;
        }
        $response->json([
            'id' => $entryId,
            'reservation_id' => $resId,
            'status' => 'seated',
            'start_at_utc' => $startAt,
            'table_ids' => $tableIds,
        ], 200);
    }

    /**
     * Backfill matching waitlist entry when a table is freed by cancellation.
     *
     * @param string $orgId Organization boundary.
     * @param int $freedCapacity Total party capacity freed.
     * @param array $freedTableIds Array of table IDs freed.
     * @return array|null Backfilled entry details or null.
     */
    public static function autoBackfill(string $orgId, int $freedCapacity, array $freedTableIds): ?array
    {
        if (empty($freedTableIds) || $freedCapacity <= 0) {
            return null;
        }

        $stmt = Database::executeQuery(
            'SELECT * FROM waitlist_entries
             WHERE org_id = :org_id
               AND status = "waiting"
               AND party_size <= :cap
             ORDER BY position ASC, join_at ASC
             LIMIT 1',
            ['org_id' => $orgId, 'cap' => $freedCapacity]
        );
        $candidate = $stmt->fetch();

        if (!$candidate) {
            return null;
        }

        // Allocate a new reservation for the freed table(s) aligned to UTC quarter-hour.
        $start = new \DateTime('now', new \DateTimeZone('UTC'));
        $min = (int) $start->format('i');
        $start->setTime((int) $start->format('H'), (int) floor($min / 15) * 15, 0);
        $startAt = $start->format('Y-m-d H:i:s');
        $endAt = (clone $start)->add(new \DateInterval('PT90M'))->format('Y-m-d H:i:s');

        try {
            $resId = TableAllocator::allocateReservation(
                $orgId,
                $freedTableIds,
                $startAt,
                $endAt,
                (int) $candidate['party_size'],
                $candidate['customer_id'],
                'Auto-backfilled from waitlist position ' . $candidate['position'],
                null,
                'confirmed'
            );

            Database::executeQuery(
                'UPDATE waitlist_entries
                 SET status = "notified", promoted_to_reservation_id = :res_id
                 WHERE id = :id',
                ['res_id' => $resId, 'id' => $candidate['id']]
            );

            Audit::record(
                $orgId,
                'WAITLIST_BACKFILL',
                'waitlist_entries',
                $candidate['id'],
                "Promoted to reservation {$resId}"
            );

            $recipient = self::resolveWaitlistRecipient($orgId, $candidate);
            NotificationService::record(
                $orgId,
                'sms',
                $recipient,
                'Waitlist table ready',
                "A table is ready for your party of {$candidate['party_size']}. Reservation {$resId} has been created for you."
            );
            if (filter_var($recipient, FILTER_VALIDATE_EMAIL)) {
                try {
                    MailerService::sendTemplated(
                        $recipient,
                        'Your table is ready — Panlasang Pinoy',
                        'Table ready',
                        '<p>A table is ready for your party of <strong>' . (int) $candidate['party_size']
                            . '</strong>. Reservation <strong>' . htmlspecialchars($resId, ENT_QUOTES, 'UTF-8')
                            . '</strong> has been created for you.</p>',
                        'View booking',
                        \App\Core\Request::url('/bookings/' . $resId),
                        $orgId
                    );
                } catch (\Throwable $e) {
                    // Mail failures are non-fatal.
                }
            }

            return [
                'waitlist_id' => $candidate['id'],
                'reservation_id' => $resId,
                'party_size' => (int) $candidate['party_size'],
                'table_ids' => $freedTableIds
            ];
        } catch (\Throwable $e) {
            return null;
        }
    }

    /**
     * Resolve a waitlist candidate's contact recipient (customer email or entry reference).
     *
     * @param string $orgId Organization boundary.
     * @param array $candidate Waitlist entry row.
     *
     * @return string Recipient identifier for notification dispatch.
     */
    private static function resolveWaitlistRecipient(string $orgId, array $candidate): string
    {
        $customerId = $candidate['customer_id'] ?? null;
        if ($customerId) {
            try {
                $stmt = Database::executeQuery(
                    'SELECT email FROM users WHERE id = :id AND tenant_id = :org_id LIMIT 1',
                    ['id' => $customerId, 'org_id' => $orgId]
                );
                $email = $stmt->fetchColumn();
                if ($email) {
                    return (string) $email;
                }
            } catch (\Throwable $e) {
                // Fall through to entry reference
            }
            return (string) $customerId;
        }
        return 'waitlist-' . (string) ($candidate['id'] ?? 'unknown');
    }
}
