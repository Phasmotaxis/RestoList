<?php

declare(strict_types=1);

namespace App\Controllers;

require_once __DIR__ . '/../Services/DepositLedgerService.php';
require_once __DIR__ . '/../Services/LoyaltyLedgerService.php';
require_once __DIR__ . '/../Services/NotificationService.php';
require_once __DIR__ . '/../Services/MailerService.php';
require_once __DIR__ . '/../Services/PlatformSettingsService.php';

use App\Core\Audit;
use App\Core\Database;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Core\Validator;
use App\Services\DepositLedgerService;
use App\Services\FeatureFlagService;
use App\Services\LoyaltyLedgerService;
use App\Services\MailerService;
use App\Services\NotificationService;
use App\Services\PlatformSettingsService;
use App\Services\TableAllocator;

/**
 * Booking Flow Controller: Customer online table reservation lifecycle.
 *
 * Implements end-to-end customer reservation workflow:
 * - Real-time table allocation via TableAllocator (atomic double-booking prevention)
 * - Input validation (email RFC 5322, per-tenant party bounds, no past bookings)
 * - Booking confirmation with booking token and cancellation link
 * - Email confirmation flow (status update to confirmed)
 * - Self-service cancellation with atomic slot release
 */
class BookingFlowController
{
    /**
     * Detect JSON request format.
     *
     * @return bool
     */
    private function isJsonRequest(): bool
    {
        return (strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false) || (isset($_GET['format']) && $_GET['format'] === 'json');
    }

    /**
     * Show booking form or schema.
     *
     * Route: GET /bookings/new
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function showForm(Request $request, Response $response): void
    {
        $orgId = $request->getParam('restaurant_id') ?? $request->getParam('org_id');
        $pdo = Database::getConnection();

        $restaurant = null;
        if ($orgId) {
            $stmt = $pdo->prepare('SELECT id, name, subdomain, bio FROM tenants WHERE (id = :id OR subdomain = :id) AND is_active = 1 AND (is_listed = 1 OR is_listed IS NULL)');
            $stmt->execute([':id' => $orgId]);
            $restaurant = $stmt->fetch() ?: null;
        }

        if ($this->isJsonRequest()) {
            $response->json([
                'fields' => [
                    'restaurant_id' => 'string (required)',
                    'customer_email' => 'email (required)',
                    'party_size' => 'integer within tenant min/max bounds (required)',
                    'start_at_utc' => 'ISO 8601 datetime (optional when date+hour+minute given); naive = PHT wall time, explicit Z/offset = UTC',
                    'date' => 'YYYY-MM-DD in PHT (alternative to start_at_utc)',
                    'hour' => 'HH 09-22 in PHT (paired with minute)',
                    'minute' => '00|15|30|45 in PHT (paired with hour)',
                    'time' => 'HH:MM in PHT (alternative to hour+minute)',
                    'preferred_zone' => 'dining_zones.id (optional)',
                    'customer_name' => 'string (optional)',
                    'customer_phone' => 'string (optional)',
                    'notes' => 'string (optional)',
                ],
                'restaurant' => $restaurant,
            ]);
            return;
        }

        // Canonical booking surface is the restaurant storefront
        // (/restaurants/{slug}); the standalone form page permanently
        // redirects there, preserving prefill query params.
        if (!$restaurant) {
            $target = '/restaurants';
        } else {
            $slug = trim((string) ($restaurant['subdomain'] ?? ''));
            $target = '/restaurants/' . rawurlencode($slug !== '' ? $slug : (string) $restaurant['id']);
        }
        parse_str((string) ($_SERVER['QUERY_STRING'] ?? ''), $queryParams);
        unset($queryParams['restaurant_id'], $queryParams['org_id'], $queryParams['format']);
        $query = http_build_query($queryParams);
        $response->setStatusCode(301);
        $response->redirect($target . ($query !== '' ? '?' . $query : ''));
    }

    /**
     * Create reservation with atomic table allocation.
     *
     * Route: POST /bookings
     *
     * @param Request $request HTTP request with booking payload.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function create(Request $request, Response $response): void
    {
        $body = $request->getBody();
        $pdo = Database::getConnection();

        if (PlatformSettingsService::get('maintenance_mode', 0) === 1) {
            $response->json([
                'error' => 'maintenance',
                'message' => 'Online reservations are paused for scheduled maintenance. Please try again shortly.',
            ], 503);
            return;
        }

        $orgId = trim((string) ($body['org_id'] ?? $body['restaurant_id'] ?? $request->getParam('restaurant_id') ?? ''));
        $email = trim((string) ($body['customer_email'] ?? $body['email'] ?? ''));
        $rawPartySize = $body['party_size'] ?? 0;
        $partySize = is_numeric($rawPartySize) ? (int) $rawPartySize : 0;
        $startAtStr = trim((string) ($body['start_at_utc'] ?? $body['start_at'] ?? ''));
        // Guest time-picker contract: split PHT fields (date + hour + minute,
        // or date + time) are the canonical guest-facing input. Prefer them
        // over start_at_utc so no-JS submissions cannot go stale against the
        // server-prefilled hidden field.
        $dateStr = trim((string) ($body['date'] ?? ''));
        $hourStr = trim((string) ($body['hour'] ?? ''));
        $minuteStr = trim((string) ($body['minute'] ?? ''));
        $timeStr = trim((string) ($body['time'] ?? ''));
        if ($timeStr === '' && $hourStr !== '' && $minuteStr !== '') {
            $timeStr = $hourStr . ':' . $minuteStr;
        }
        if ($dateStr !== '' && preg_match('/^\d{2}:\d{2}$/', $timeStr)) {
            $startAtStr = $dateStr . 'T' . $timeStr;
        }
        $customerName = trim((string) ($body['customer_name'] ?? $body['name'] ?? ''));
        $customerPhone = trim((string) ($body['customer_phone'] ?? $body['phone'] ?? ''));
        $notes = trim((string) ($body['notes'] ?? ''));
        $tableIds = $body['table_ids'] ?? [];
        if (is_string($tableIds)) {
            $decoded = json_decode($tableIds, true);
            $tableIds = is_array($decoded) ? $decoded : [];
        }

        // Validation envelope
        $errors = [];
        $partyMin = 1;
        $partyMax = 20;

        if ($orgId === '') {
            $errors['restaurant_id'] = 'Restaurant selection is required';
        } else {
            $restStmt = $pdo->prepare('SELECT id, name FROM tenants WHERE (id = :id OR subdomain = :id) AND is_active = 1 AND (is_listed = 1 OR is_listed IS NULL)');
            $restStmt->execute([':id' => $orgId]);
            $rest = $restStmt->fetch();
            if (!$rest) {
                $errors['restaurant_id'] = 'Selected restaurant not found or inactive';
            } else {
                $orgId = $rest['id'];
                if (Database::columnExists('tenants', 'min_party_size') && Database::columnExists('tenants', 'max_party_size')) {
                    $boundStmt = $pdo->prepare('SELECT min_party_size, max_party_size FROM tenants WHERE id = :id');
                    $boundStmt->execute([':id' => $orgId]);
                    $bounds = $boundStmt->fetch();
                    if ($bounds) {
                        $partyMin = max(1, min(50, (int) $bounds['min_party_size']));
                        $partyMax = max($partyMin, min(50, (int) $bounds['max_party_size']));
                    }
                }
            }
        }

        if ($email === '' || strlen($email) > 255 || Validator::email($email) !== null) {
            $errors['customer_email'] = 'A valid email address is required';
        }

        if ($partySize < $partyMin || $partySize > $partyMax) {
            $errors['party_size'] = "Party size must be between {$partyMin} and {$partyMax} for this restaurant";
        }

        if (strlen($customerName) > 200) {
            $errors['customer_name'] = 'Name must not exceed 200 characters';
        }
        if (strlen($customerPhone) > 50) {
            $errors['customer_phone'] = 'Phone number must not exceed 50 characters';
        }
        if (strlen($notes) > 2000) {
            $errors['notes'] = 'Notes must not exceed 2000 characters';
        }

        if ($startAtStr === '') {
            $errors['start_at_utc'] = 'Start time is required';
        } else {
            try {
                // Diners submit PHT wall times (booking form contract); API
                // clients may still send explicit Z/offset UTC instants.
                $hasExplicitTz = (bool) preg_match('/(Z|[+-]\d{2}:?\d{2})$/i', trim($startAtStr));
                $startTime = new \DateTime($startAtStr, new \DateTimeZone($hasExplicitTz ? 'UTC' : 'Asia/Manila'));
                $startTime->setTimezone(new \DateTimeZone('UTC'));
                // Discretize to 15-minute boundary
                $min = (int) $startTime->format('i');
                $snappedMin = (int) floor($min / 15) * 15;
                $startTime->setTime((int) $startTime->format('H'), $snappedMin, 0);

                $now = new \DateTime('now', new \DateTimeZone('UTC'));
                // Past booking validation with 15-minute grace tolerance for clock drift
                $graceWindow = (clone $now)->sub(new \DateInterval('PT15M'));
                if ($startTime < $graceWindow) {
                    $errors['start_at_utc'] = 'Cannot book in the past';
                } else {
                    $advanceDays = max(1, PlatformSettingsService::get('advance_booking_days', 30));
                    $maxAdvance = (clone $now)->add(new \DateInterval('P' . $advanceDays . 'D'));
                    if ($startTime > $maxAdvance) {
                        $errors['start_at_utc'] = "Bookings can be made up to {$advanceDays} days in advance";
                    }
                }
            } catch (\Throwable $e) {
                $errors['start_at_utc'] = 'Invalid date format';
            }
        }

        if (!empty($errors)) {
            $response->json(['error' => 'Validation failed', 'fields' => $errors], 422);
            return;
        }

        /** @var \DateTime $startTime */
        $endTime = (clone $startTime)->add(new \DateInterval('PT90M')); // Standard 90-minute dining duration
        $startAt = $startTime->format('Y-m-d H:i:s');
        $endAt = $endTime->format('Y-m-d H:i:s');

        // Automatic table selection if not explicitly assigned; client-supplied
        // table_ids are verified against this org's active tables and capacity.
        if (empty($tableIds) || !is_array($tableIds)) {
            $tableIds = $this->findAvailableTableIds($orgId, $partySize, $startAt, $endAt);
            if (empty($tableIds)) {
                $response->json([
                    'error' => 'Validation failed',
                    'fields' => ['start_at_utc' => 'No tables available for selected time and party size'],
                ], 422);
                return;
            }
        } else {
            $requestedIds = array_values(array_unique(array_map('strval', $tableIds)));
            $placeholders = implode(',', array_fill(0, count($requestedIds), '?'));
            $tblStmt = $pdo->prepare(
                "SELECT id, capacity FROM dining_tables WHERE org_id = ? AND archived_at IS NULL AND id IN ({$placeholders})"
            );
            $tblStmt->execute(array_merge([$orgId], $requestedIds));
            $validTables = $tblStmt->fetchAll();

            if (count($validTables) !== count($requestedIds)) {
                $response->json([
                    'error' => 'Validation failed',
                    'fields' => ['table_ids' => 'One or more selected tables do not exist for this restaurant'],
                ], 422);
                return;
            }
            foreach ($validTables as $tbl) {
                if ((int) $tbl['capacity'] < $partySize) {
                    $response->json([
                        'error' => 'Validation failed',
                        'fields' => ['table_ids' => 'Selected table capacity is smaller than party size'],
                    ], 422);
                    return;
                }
            }
            $tableIds = array_column($validTables, 'id');
        }

        // Bind a customer identity only when the booking email matches the
        // authenticated session user. Unauthenticated guests get customer_id
        // NULL so checkout cannot attach another customer's deposit/loyalty
        // ledger to a reservation made under their email address.
        $customerId = null;
        $sessionUserId = (string) (Session::get('user_id') ?? '');
        $sessionEmail = strtolower(trim((string) (Session::get('email') ?? '')));
        if ($sessionUserId !== '' && $sessionEmail !== '' && hash_equals($sessionEmail, strtolower($email))) {
            $ownStmt = $pdo->prepare('SELECT id FROM users WHERE id = :id AND tenant_id = :org_id');
            $ownStmt->execute([':id' => $sessionUserId, ':org_id' => $orgId]);
            if ($ownStmt->fetch()) {
                $customerId = $sessionUserId;
            }
        }

        // Build reservation notes with contact details
        $combinedNotes = "Guest: {$customerName} | Phone: {$customerPhone}";
        if ($notes !== '') {
            $combinedNotes .= " | Notes: {$notes}";
        }

        // Preferred dining zone preference (reservations has no dedicated
        // column; the zone name is folded into notes for staff visibility).
        $preferredZoneId = trim((string) ($body['preferred_zone'] ?? ''));
        if ($preferredZoneId !== '') {
            try {
                $zoneStmt = $pdo->prepare(
                    'SELECT z.name FROM dining_zones z WHERE z.id = :zid AND z.org_id = :org AND z.archived_at IS NULL'
                );
                $zoneStmt->execute([':zid' => $preferredZoneId, ':org' => $orgId]);
                $zoneName = (string) ($zoneStmt->fetchColumn() ?: '');
                if ($zoneName !== '') {
                    $combinedNotes .= " | Zone: {$zoneName}";
                }
            } catch (\Throwable $e) {
                // Zone lookup is advisory only.
            }
        }

        // Atomically allocate reservation
        $autoConfirm = PlatformSettingsService::get('auto_confirm', 0) === 1;
        $initialStatus = $autoConfirm ? 'confirmed' : 'pending';
        try {
            $reservationId = TableAllocator::allocateReservation(
                $orgId,
                $tableIds,
                $startAt,
                $endAt,
                $partySize,
                $customerId,
                $combinedNotes,
                $email,
                $initialStatus
            );
        } catch (\Throwable $e) {
            $response->json([
                'error' => 'Reservation conflict',
                'message' => $e->getMessage() ?: 'Table already booked for the selected time window. Please choose another slot.',
            ], 409);
            return;
        }

        // A successful booking supersedes any open waitlist entries for this customer.
        if ($customerId !== null && $customerId !== '') {
            $pdo->prepare(
                "UPDATE waitlist_entries SET status = 'removed'
                 WHERE org_id = :org_id AND customer_id = :customer_id AND status IN ('waiting', 'notified')"
            )->execute([':org_id' => $orgId, ':customer_id' => $customerId]);
        }

        // Audit log
        Audit::log(
            $orgId,
            $customerId,
            'CREATE',
            'reservation',
            $reservationId,
            "Reservation {$reservationId} allocated for party of {$partySize} at {$startAt}"
        );

        $phtDisplay = (clone $startTime)->setTimezone(new \DateTimeZone('Asia/Manila'))->format('F j, Y \a\t g:i A PHT');
        NotificationService::record(
            $orgId,
            'email',
            $email,
            'Reservation received',
            "Reservation {$reservationId} for party of {$partySize} on {$phtDisplay} is {$initialStatus}."
        );
        if ($customerPhone !== '') {
            NotificationService::record(
                $orgId,
                'sms',
                $customerPhone,
                'Reservation received',
                "Reservation {$reservationId} for party of {$partySize} on {$phtDisplay} is pending confirmation."
            );
        }

        // Persist the guest contact email (migration 011 column) so transactional
        // mail can reach guests who are not registered users.
        try {
            if (Database::columnExists('reservations', 'guest_email')) {
                Database::executeQuery(
                    'UPDATE reservations SET guest_email = :email WHERE id = :id',
                    ['email' => $email, 'id' => $reservationId]
                );
            }
        } catch (\Throwable $e) {
            // Column-gated write; never break booking on schema drift.
        }

        // Dispatch booking confirmation email. Failure must never break checkout.
        try {
            $restaurantName = (string) ($rest['name'] ?? 'Panlasang Pinoy partner restaurant');
            $phtTime = (clone $startTime)->setTimezone(new \DateTimeZone('Asia/Manila'))->format('F j, Y \a\t g:i A');
            $manageUrl = \App\Core\Request::url('/bookings/' . $reservationId);
            $body = '<p>Your table reservation is confirmed.</p>'
                . '<ul>'
                . '<li><strong>Booking code:</strong> ' . htmlspecialchars($reservationId, ENT_QUOTES, 'UTF-8') . '</li>'
                . '<li><strong>Restaurant:</strong> ' . htmlspecialchars($restaurantName, ENT_QUOTES, 'UTF-8') . '</li>'
                . '<li><strong>Date &amp; time (PHT):</strong> ' . htmlspecialchars($phtTime, ENT_QUOTES, 'UTF-8') . '</li>'
                . '<li><strong>Party size:</strong> ' . $partySize . '</li>'
                . '</ul>';
            MailerService::sendTemplated(
                $email,
                'Reservation ' . $reservationId . ' — ' . $restaurantName,
                'Reservation received',
                $body,
                'Manage booking',
                $manageUrl,
                $orgId
            );
        } catch (\Throwable $e) {
            // Mail transport failures are non-fatal.
        }

        $responseData = [
            'id' => $reservationId,
            'token' => $reservationId,
            'org_id' => $orgId,
            'table_ids' => $tableIds,
            'party_size' => $partySize,
            'customer_email' => $email,
            'customer_name' => $customerName,
            'start_at_utc' => $startAt,
            'end_at_utc' => $endAt,
            'status' => $initialStatus,
            'confirmation_url' => "/bookings/{$reservationId}/confirm",
            'cancellation_url' => "/bookings/{$reservationId}/cancel",
            'view_url' => "/bookings/{$reservationId}",
        ];

        if (!$this->isJsonRequest()) {
            $response->redirect("/bookings/{$reservationId}");
            return;
        }

        $response->json($responseData, 201);
    }

    /**
     * Show booking confirmation details.
     *
     * Route: GET /bookings/:token
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function showConfirmation(Request $request, Response $response): void
    {
        $token = $request->getParam('token') ?? $request->getParam('id');
        if (!$token) {
            $response->json(['error' => 'Booking token is required'], 400);
            return;
        }

        $pdo = Database::getConnection();
        $stmt = $pdo->prepare('SELECT r.*, t.name as restaurant_name, u.email as user_email, u.first_name, u.last_name FROM reservations r INNER JOIN tenants t ON r.org_id = t.id LEFT JOIN users u ON r.customer_id = u.id WHERE r.id = :id');
        $stmt->execute([':id' => $token]);
        $booking = $stmt->fetch();

        if (!$booking) {
            $response->json(['error' => 'Reservation not found'], 404);
            return;
        }

        $responseData = [
            'id' => $booking['id'],
            'token' => $booking['id'],
            'org_id' => $booking['org_id'],
            'restaurant_name' => $booking['restaurant_name'],
            'party_size' => (int) $booking['party_size'],
            'customer_email' => $this->resolveBookingEmail($pdo, $booking),
            'start_at_utc' => $booking['start_at'],
            'end_at_utc' => $booking['end_at'],
            'status' => $booking['status'],
            'notes' => $booking['notes'],
            'created_at' => $booking['created_at'],
            'cancellation_url' => "/bookings/{$booking['id']}/cancel",
            'confirmation_url' => "/bookings/{$booking['id']}/confirm",
        ];

        if ($this->isJsonRequest()) {
            $response->json($responseData, 200);
            return;
        }

        $title = 'Booking Confirmation - Customer Portal';
        require_once __DIR__ . '/../Views/customer/booking_confirmation.php';
    }

    /**
     * Confirm reservation via email link.
     *
     * Route: GET /bookings/:token/confirm
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function confirmEmail(Request $request, Response $response): void
    {
        $token = $request->getParam('token') ?? $request->getParam('id');
        if (!$token) {
            $response->json(['error' => 'Booking token is required'], 400);
            return;
        }

        $pdo = Database::getConnection();
        $stmt = $pdo->prepare('SELECT id, org_id, customer_id, status FROM reservations WHERE id = :id');
        $stmt->execute([':id' => $token]);
        $booking = $stmt->fetch();

        if (!$booking) {
            $response->json(['error' => 'Reservation not found'], 404);
            return;
        }

        if (!in_array($booking['status'], ['pending', 'awaiting_confirmation'], true)) {
            $response->json(['error' => "Reservation cannot be confirmed from status '{$booking['status']}'"], 409);
            return;
        }

        $updateStmt = $pdo->prepare("UPDATE reservations SET status = :status, updated_at = CURRENT_TIMESTAMP WHERE id = :id AND status IN ('pending', 'awaiting_confirmation')");
        $updateStmt->execute([':status' => 'confirmed', ':id' => $token]);

        $confirmEmail = $this->resolveBookingEmail($pdo, $booking);
        if ($confirmEmail !== '') {
            NotificationService::record(
                (string) $booking['org_id'],
                'email',
                $confirmEmail,
                'Reservation confirmed',
                "Reservation {$token} has been confirmed. We look forward to seeing you."
            );
            try {
                MailerService::sendTemplated(
                    $confirmEmail,
                    'Reservation ' . $token . ' confirmed',
                    'Reservation confirmed',
                    '<p>Your reservation <strong>' . htmlspecialchars($token, ENT_QUOTES, 'UTF-8') . '</strong> has been confirmed. We look forward to seeing you.</p>',
                    'Manage booking',
                    \App\Core\Request::url('/bookings/' . $token),
                    (string) $booking['org_id']
                );
            } catch (\Throwable $e) {
                // Mail failures are non-fatal.
            }
        }

        Audit::log(
            $booking['org_id'],
            null,
            'CONFIRM',
            'reservation',
            $token,
            "Reservation {$token} confirmed via email link verification"
        );

        if (!$this->isJsonRequest()) {
            $response->redirect("/bookings/{$token}");
            return;
        }

        $response->json([
            'message' => 'Reservation confirmed successfully',
            'id' => $token,
            'status' => 'confirmed',
        ], 200);
    }

    /**
     * Cancel reservation and atomically release all booked slots.
     *
     * Route: POST /bookings/:token/cancel
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function cancel(Request $request, Response $response): void
    {
        $token = $request->getParam('token') ?? $request->getParam('id');
        if (!$token) {
            $response->json(['error' => 'Booking token is required'], 400);
            return;
        }

        $pdo = Database::getConnection();
        $stmt = $pdo->prepare('SELECT id, org_id, customer_id, status FROM reservations WHERE id = :id');
        $stmt->execute([':id' => $token]);
        $booking = $stmt->fetch();

        if (!$booking) {
            $response->json(['error' => 'Reservation not found'], 404);
            return;
        }

        if (!in_array($booking['status'], ['pending', 'confirmed'], true)) {
            $response->json(['error' => "Reservation cannot be cancelled from status '{$booking['status']}'"], 409);
            return;
        }

        // Capability check: the booking UUID alone is not sufficient to mutate
        // a reservation. The caller must also prove knowledge of the guest
        // contact email bound to this booking.
        if (!$this->verifyBookingEmail($request, $response, $pdo, $booking)) {
            return;
        }

        $cutoffHours = max(0, PlatformSettingsService::get('cancellation_cutoff_hours', 2));
        if ($cutoffHours > 0) {
            $startStmt = $pdo->prepare('SELECT start_at FROM reservations WHERE id = :id');
            $startStmt->execute([':id' => $token]);
            $startAt = (string) ($startStmt->fetchColumn() ?: '');
            if ($startAt !== '') {
                $deadline = (new \DateTime($startAt, new \DateTimeZone('UTC')))->sub(new \DateInterval('PT' . $cutoffHours . 'H'));
                if (new \DateTime('now', new \DateTimeZone('UTC')) > $deadline) {
                    $response->json([
                        'error' => 'Cancellation window closed',
                        'message' => "Online cancellation closes {$cutoffHours} hour(s) before the reservation. Please contact the restaurant directly.",
                    ], 422);
                    return;
                }
            }
        }

        try {
            TableAllocator::cancelReservation($token);
        } catch (\Throwable $e) {
            $response->json(['error' => 'Failed to cancel reservation'], 500);
            return;
        }

        $cancelEmail = $this->resolveBookingEmail($pdo, $booking);
        if ($cancelEmail !== '') {
            NotificationService::record(
                (string) $booking['org_id'],
                'email',
                $cancelEmail,
                'Reservation cancelled',
                "Reservation {$token} has been cancelled and all table slots released."
            );
            try {
                MailerService::sendTemplated(
                    $cancelEmail,
                    'Reservation ' . $token . ' cancelled',
                    'Reservation cancelled',
                    '<p>Your reservation <strong>' . htmlspecialchars($token, ENT_QUOTES, 'UTF-8')
                        . '</strong> has been cancelled and all table slots have been released.</p>',
                    '',
                    '',
                    (string) $booking['org_id']
                );
            } catch (\Throwable $e) {
                // Mail failures are non-fatal.
            }
        }

        Audit::log(
            $booking['org_id'],
            null,
            'CANCEL',
            'reservation',
            $token,
            "Reservation {$token} cancelled and slots released"
        );

        $response->json([
            'message' => 'Reservation cancelled successfully',
            'id' => $token,
            'status' => 'cancelled',
        ], 200);
    }

    /**
     * Diner checkout: settle deposit, accrue loyalty points, and complete reservation.
     *
     * Route: POST /bookings/:token/checkout
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function checkout(Request $request, Response $response): void
    {
        $token = $request->getParam('token') ?? $request->getParam('id');
        if (!$token) {
            $response->json(['error' => 'Booking token is required'], 400);
            return;
        }

        $body = $request->getBody();
        $pdo = Database::getConnection();
        $stmt = $pdo->prepare('SELECT id, org_id, customer_id, party_size, status FROM reservations WHERE id = :id');
        $stmt->execute([':id' => $token]);
        $booking = $stmt->fetch();

        if (!$booking) {
            $response->json(['error' => 'Reservation not found'], 404);
            return;
        }

        if (in_array($booking['status'], ['completed', 'cancelled', 'no_show'], true)) {
            $response->json(['error' => "Reservation already {$booking['status']}"], 422);
            return;
        }

        // Capability check: checkout settles deposits and accrues loyalty
        // points, so the booking UUID alone is not sufficient. The caller must
        // also prove knowledge of the guest contact email bound to this booking.
        if (!$this->verifyBookingEmail($request, $response, $pdo, $booking)) {
            return;
        }

        $orgId = (string) $booking['org_id'];
        $customerId = $booking['customer_id'] ? (string) $booking['customer_id'] : null;
        $partySize = (int) ($booking['party_size'] ?? 1);
        $billCentavos = max(0, min(5000000, (int) ($body['bill_centavos'] ?? ($partySize * 2500))));

        // Atomic checkout: slot release + deposit settlement + loyalty accrual in one transaction.
        $ownsTransaction = !$pdo->inTransaction();
        if ($ownsTransaction) {
            $pdo->beginTransaction();
        }

        try {
            // Re-verify status under a row lock to prevent concurrent checkout/cancel double-settlement
            $driver = (string) $pdo->getAttribute(\PDO::ATTR_DRIVER_NAME);
            $lockStmt = $pdo->prepare('SELECT status FROM reservations WHERE id = :id' . ($driver === 'mysql' ? ' FOR UPDATE' : ''));
            $lockStmt->execute([':id' => $token]);
            $lockedStatus = (string) $lockStmt->fetchColumn();
            if (in_array($lockedStatus, ['completed', 'cancelled', 'no_show'], true)) {
                if ($ownsTransaction) {
                    $pdo->rollBack();
                }
                $response->json(['error' => "Reservation already {$lockedStatus}"], 422);
                return;
            }

            TableAllocator::completeReservation($token);

            $depositApplied = 0;
            if (FeatureFlagService::isEnabled($orgId, 'deposits') || FeatureFlagService::isEnabled($orgId, 'enable_deposits')) {
                if ($customerId) {
                    $depositBalance = DepositLedgerService::getBalance($orgId, $customerId);
                    if ($depositBalance > 0) {
                        $depositApplied = min($depositBalance, $billCentavos);
                        DepositLedgerService::applyDeposit(
                            $orgId,
                            $customerId,
                            $depositApplied,
                            "Applied deposit to reservation {$token} checkout"
                        );
                    }
                }
            }

            $pointsAwarded = 0;
            if (FeatureFlagService::isEnabled($orgId, 'loyalty') || FeatureFlagService::isEnabled($orgId, 'enable_loyalty')) {
                if ($customerId) {
                    $pointsAwarded = max(50, (int) round($billCentavos / 100));
                    LoyaltyLedgerService::earnPoints(
                        $orgId,
                        $customerId,
                        $pointsAwarded,
                        "Reservation {$token} checkout loyalty reward"
                    );
                }
            }

            if ($ownsTransaction) {
                $pdo->commit();
            }
        } catch (\Throwable $e) {
            if ($ownsTransaction && $pdo->inTransaction()) {
                $pdo->rollBack();
            }
            $response->json(['error' => 'Checkout failed'], 500);
            return;
        }

        Audit::log(
            $orgId,
            $customerId,
            'CHECKOUT',
            'reservation',
            $token,
            "Reservation {$token} checked out and completed"
        );

        $response->json([
            'id' => $token,
            'status' => 'completed',
            'bill_centavos' => $billCentavos,
            'deposit_applied_centavos' => $depositApplied,
            'loyalty_points_awarded' => $pointsAwarded,
        ], 200);
    }

    /**
     * Guest lookup by booking reference + contact email.
     * Route: POST /bookings/lookup
     */
    public function lookup(Request $request, Response $response): void
    {
        $body = $request->getBody();
        $ref = trim((string) ($body['ref'] ?? $body['booking_id'] ?? $body['id'] ?? ''));
        $email = strtolower(trim((string) ($body['email'] ?? $body['customer_email'] ?? '')));
        if ($ref === '' || $email === '') {
            $response->json(['error' => 'Validation failed', 'fields' => [
                'ref' => $ref === '' ? 'Booking reference is required' : null,
                'email' => $email === '' ? 'Email address is required' : null,
            ]], 422);
            return;
        }
        $pdo = Database::getConnection();
        $stmt = $pdo->prepare(
            'SELECT r.*, t.name AS restaurant_name, t.subdomain AS restaurant_slug, u.email AS user_email
             FROM reservations r INNER JOIN tenants t ON r.org_id = t.id
             LEFT JOIN users u ON r.customer_id = u.id
             WHERE r.id = :id LIMIT 1'
        );
        $stmt->execute([':id' => $ref]);
        $booking = $stmt->fetch();
        if (!$booking) {
            $response->json(['error' => 'Reservation not found'], 404);
            return;
        }
        $bookingEmail = strtolower(trim($this->resolveBookingEmail($pdo, $booking)));
        if ($bookingEmail === '' || !hash_equals($bookingEmail, $email)) {
            $response->json(['error' => 'Forbidden', 'message' => 'Email does not match this booking.'], 403);
            return;
        }
        $response->json($this->formatGuestBooking($pdo, $booking), 200);
    }

    /**
     * Guest self-service reschedule with full conflict and capacity re-validation.
     * Route: POST /bookings/:token/reschedule
     */
    public function reschedule(Request $request, Response $response): void
    {
        $token = $request->getParam('token') ?? $request->getParam('id');
        if (!$token) {
            $response->json(['error' => 'Booking token is required'], 400);
            return;
        }
        $pdo = Database::getConnection();
        $stmt = $pdo->prepare('SELECT * FROM reservations WHERE id = :id');
        $stmt->execute([':id' => $token]);
        $booking = $stmt->fetch();
        if (!$booking) {
            $response->json(['error' => 'Reservation not found'], 404);
            return;
        }
        if (!in_array($booking['status'], ['pending', 'confirmed'], true)) {
            $response->json(['error' => "Reservation cannot be changed from status '{$booking['status']}'"], 409);
            return;
        }
        if (!$this->verifyBookingEmail($request, $response, $pdo, $booking)) {
            return;
        }
        $body = $request->getBody();
        $partySize = isset($body['party_size']) ? (int) $body['party_size'] : (int) $booking['party_size'];
        $dateStr = trim((string) ($body['date'] ?? ''));
        $timeStr = trim((string) ($body['time'] ?? ''));
        $startRaw = trim((string) ($body['start_at_utc'] ?? $body['start_at'] ?? ''));
        if ($dateStr !== '' && preg_match('/^\d{2}:\d{2}$/', $timeStr)) {
            $startRaw = $dateStr . 'T' . $timeStr;
        }
        if ($startRaw === '') {
            $response->json(['error' => 'Validation failed', 'fields' => ['date' => 'A new date and time is required']], 422);
            return;
        }
        $orgId = (string) $booking['org_id'];
        $restStmt = $pdo->prepare('SELECT id, name, min_party_size, max_party_size FROM tenants WHERE id = :id AND is_active = 1');
        $restStmt->execute([':id' => $orgId]);
        $rest = $restStmt->fetch();
        if (!$rest) {
            $response->json(['error' => 'Restaurant is unavailable'], 404);
            return;
        }
        $partyMin = max(1, (int) ($rest['min_party_size'] ?? 1));
        $partyMax = max($partyMin, (int) ($rest['max_party_size'] ?? 20));
        if ($partySize < $partyMin || $partySize > $partyMax) {
            $response->json(['error' => 'Validation failed', 'fields' => ['party_size' => "Party size must be between {$partyMin} and {$partyMax}"]], 422);
            return;
        }
        try {
            $hasTz = (bool) preg_match('/(Z|[+-]\d{2}:?\d{2})$/i', $startRaw);
            $startTime = new \DateTime($startRaw, new \DateTimeZone($hasTz ? 'UTC' : 'Asia/Manila'));
            $startTime->setTimezone(new \DateTimeZone('UTC'));
            $min = (int) $startTime->format('i');
            $startTime->setTime((int) $startTime->format('H'), (int) floor($min / 15) * 15, 0);
            $now = new \DateTime('now', new \DateTimeZone('UTC'));
            if ($startTime < (clone $now)->sub(new \DateInterval('PT15M'))) {
                $response->json(['error' => 'Validation failed', 'fields' => ['date' => 'Cannot reschedule into the past']], 422);
                return;
            }
            $advanceDays = max(1, PlatformSettingsService::get('advance_booking_days', 30));
            if ($startTime > (clone $now)->add(new \DateInterval('P' . $advanceDays . 'D'))) {
                $response->json(['error' => 'Validation failed', 'fields' => ['date' => "Bookings can be made up to {$advanceDays} days in advance"]], 422);
                return;
            }
        } catch (\Throwable $e) {
            $response->json(['error' => 'Validation failed', 'fields' => ['date' => 'Invalid date or time']], 422);
            return;
        }
        $endTime = (clone $startTime)->add(new \DateInterval('PT90M'));
        $startAt = $startTime->format('Y-m-d H:i:s');
        $endAt = $endTime->format('Y-m-d H:i:s');
        $tableIds = $body['table_ids'] ?? [];
        if (!is_array($tableIds) || $tableIds === []) {
            $tableIds = $this->findAvailableTableIds($orgId, $partySize, $startAt, $endAt, $token);
        }
        if (empty($tableIds)) {
            $response->json(['error' => 'Reservation conflict', 'message' => 'No tables are available for the requested time and party size.'], 409);
            return;
        }
        try {
            TableAllocator::rescheduleReservation($token, $orgId, array_map('strval', $tableIds), $startAt, $endAt, $partySize);
        } catch (\Throwable $e) {
            $response->json(['error' => 'Reservation conflict', 'message' => $e->getMessage()], 409);
            return;
        }
        Audit::log($orgId, null, 'RESCHEDULE', 'reservation', $token, "Guest rescheduled reservation to {$startAt} for party of {$partySize}");
        $stmt2 = $pdo->prepare(
            'SELECT r.*, t.name AS restaurant_name, t.subdomain AS restaurant_slug, u.email AS user_email
             FROM reservations r INNER JOIN tenants t ON r.org_id = t.id LEFT JOIN users u ON r.customer_id = u.id WHERE r.id = :id'
        );
        $stmt2->execute([':id' => $token]);
        $fresh = $stmt2->fetch();
        $response->json(['message' => 'Reservation updated', 'booking' => $this->formatGuestBooking($pdo, $fresh ?: $booking)], 200);
    }

    private function formatGuestBooking(\PDO $pdo, array $booking): array
    {
        $tableRows = $pdo->prepare('SELECT t.label FROM reservation_tables rt INNER JOIN dining_tables t ON t.id = rt.table_id WHERE rt.reservation_id = ?');
        $tableRows->execute([$booking['id']]);
        $tables = array_column($tableRows->fetchAll(), 'label');
        return [
            'id' => $booking['id'],
            'token' => $booking['id'],
            'org_id' => $booking['org_id'],
            'restaurant_name' => $booking['restaurant_name'] ?? '',
            'restaurant_slug' => $booking['restaurant_slug'] ?? '',
            'party_size' => (int) $booking['party_size'],
            'customer_email' => $this->resolveBookingEmail($pdo, $booking),
            'start_at_utc' => $booking['start_at'],
            'end_at_utc' => $booking['end_at'],
            'status' => $booking['status'],
            'notes' => $booking['notes'],
            'tables' => $tables,
            'created_at' => $booking['created_at'],
            'cancellation_url' => "/bookings/{$booking['id']}/cancel",
            'confirmation_url' => "/bookings/{$booking['id']}/confirm",
        ];
    }

    /**
     * Verify the caller knows the guest contact email bound to a reservation.
     *
     * Emits a 422 (missing field) or 403 (mismatch) response and returns false
     * on failure; returns true when the supplied email matches the booking's
     * resolved contact email via constant-time comparison.
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     * @param \PDO $pdo Database connection.
     * @param array $booking Reservation row (id/org_id/customer_id).
     *
     * @return bool True when email capability verified.
     */
    private function verifyBookingEmail(Request $request, Response $response, \PDO $pdo, array $booking): bool
    {
        $body = $request->getBody();
        $email = strtolower(trim((string) ($body['email'] ?? $body['customer_email'] ?? '')));
        if ($email === '') {
            $response->json([
                'error' => 'Validation failed',
                'fields' => ['email' => 'The guest email used for this booking is required'],
            ], 422);
            return false;
        }

        $bookingEmail = strtolower(trim($this->resolveBookingEmail($pdo, $booking)));
        if ($bookingEmail === '' || !hash_equals($bookingEmail, $email)) {
            $response->json(['error' => 'Forbidden', 'message' => 'Email does not match this booking.'], 403);
            return false;
        }

        return true;
    }

    /**
     * Resolve a booking's contact email: guest_email first (migration 011),
     * then the linked customer user record.
     *
     * @param \PDO $pdo Database connection.
     * @param array $booking Reservation row (must contain id/org_id/customer_id).
     *
     * @return string Recipient email or empty string.
     */
    private function resolveBookingEmail(\PDO $pdo, array $booking): string
    {
        try {
            if (Database::columnExists('reservations', 'guest_email')) {
                $stmt = $pdo->prepare('SELECT guest_email FROM reservations WHERE id = :id LIMIT 1');
                $stmt->execute([':id' => $booking['id']]);
                $guest = $stmt->fetchColumn();
                if (is_string($guest) && filter_var($guest, FILTER_VALIDATE_EMAIL)) {
                    return $guest;
                }
            }
        } catch (\Throwable $e) {
            // Fall through to user lookup.
        }
        return $this->resolveCustomerEmail($pdo, (string) $booking['org_id'], $booking['customer_id'] ?? null);
    }

    /**
     * Resolve a customer's email address from their user record.
     *
     * @param \PDO $pdo Database connection.
     * @param string $orgId Organization identifier.
     * @param ?string $customerId Customer user primary key.
     *
     * @return string Customer email or empty string when unresolvable.
     */
    private function resolveCustomerEmail(\PDO $pdo, string $orgId, ?string $customerId): string
    {
        if (!$customerId) {
            return '';
        }
        try {
            $stmt = $pdo->prepare('SELECT email FROM users WHERE id = :id AND tenant_id = :org_id LIMIT 1');
            $stmt->execute([':id' => $customerId, ':org_id' => $orgId]);
            $email = $stmt->fetchColumn();
            return $email ? (string) $email : '';
        } catch (\Throwable $e) {
            return '';
        }
    }

    /**
     * Locate available table(s) matching party capacity for target window.
     *
     * @param string $orgId Organization identifier.
     * @param int $partySize Guest count.
     * @param string $startAt Window start time (UTC).
     * @param string $endAt Window end time (UTC).
     *
     * @return array<string> List of matched table IDs or empty array if none available.
     */
    private function findAvailableTableIds(string $orgId, int $partySize, string $startAt, string $endAt, ?string $excludeReservationId = null): array
    {
        $pdo = Database::getConnection();
        $hasStatus = Database::columnExists('dining_tables', 'status');
        $statusClause = $hasStatus ? " AND COALESCE(status, 'available') NOT IN ('occupied','seated','cleaning','turnaround','unavailable','maintenance')" : '';
        $conflictSql = 'SELECT COUNT(*) as cnt FROM reservation_slots rs INNER JOIN reservation_tables rt ON rs.table_id = rt.table_id AND rt.reservation_id = rs.org_id INNER JOIN reservations r ON r.id = rt.reservation_id WHERE 1=0';
        $tableConflictSql = 'SELECT COUNT(*) as cnt FROM reservation_slots rs WHERE rs.org_id = :org_id AND rs.table_id = :table_id AND rs.slot_start_utc >= :start AND rs.slot_start_utc < :end';

        $stmt = $pdo->prepare("SELECT id, capacity FROM dining_tables WHERE org_id = :org_id AND capacity >= :capacity AND archived_at IS NULL{$statusClause} ORDER BY capacity ASC");
        $stmt->execute([':org_id' => $orgId, ':capacity' => $partySize]);
        foreach ($stmt->fetchAll() as $candidate) {
            if (!$this->tableHasConflict($pdo, $orgId, (string) $candidate['id'], $startAt, $endAt, $excludeReservationId)) {
                return [(string) $candidate['id']];
            }
        }

        $combStmt = $pdo->prepare("SELECT id, capacity FROM dining_tables WHERE org_id = :org_id AND is_combinable = 1 AND archived_at IS NULL{$statusClause} ORDER BY capacity DESC");
        $combStmt->execute([':org_id' => $orgId]);
        $selected = [];
        $accumulated = 0;
        foreach ($combStmt->fetchAll() as $ct) {
            if (!$this->tableHasConflict($pdo, $orgId, (string) $ct['id'], $startAt, $endAt, $excludeReservationId)) {
                $selected[] = (string) $ct['id'];
                $accumulated += (int) $ct['capacity'];
                if ($accumulated >= $partySize) {
                    return $selected;
                }
            }
        }
        return [];
    }

    private function tableHasConflict(\PDO $pdo, string $orgId, string $tableId, string $startAt, string $endAt, ?string $excludeReservationId): bool
    {
        $sql = 'SELECT COUNT(*) as cnt FROM reservation_slots rs INNER JOIN reservation_tables rt ON rt.table_id = rs.table_id INNER JOIN reservations r ON r.id = rt.reservation_id AND r.org_id = rs.org_id WHERE rs.org_id = :org_id AND rs.table_id = :table_id AND rs.slot_start_utc >= :start AND rs.slot_start_utc < :end AND r.status IN (\'pending\',\'confirmed\',\'seated\')';
        $params = [':org_id' => $orgId, ':table_id' => $tableId, ':start' => $startAt, ':end' => $endAt];
        if ($excludeReservationId !== null) {
            $sql .= ' AND r.id <> :exclude_id';
            $params[':exclude_id'] = $excludeReservationId;
        }
        $stmt = $pdo->prepare($sql);
        $stmt->execute($params);
        return (int) ($stmt->fetch()['cnt'] ?? 0) > 0;
    }
}
