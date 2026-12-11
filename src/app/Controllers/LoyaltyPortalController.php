<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Audit;
use App\Core\Database;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Services\CustomerAccessService;
use App\Services\FeatureFlagService;
use App\Services\LoyaltyLedgerService;

/**
 * Loyalty Portal Controller: Feature-gated customer loyalty points and rewards.
 *
 * Enforces feature flag guard: operations are strictly rejected if the restaurant has
 * disabled loyalty programs. Calculates net points from append-only loyalty_ledger.
 */
class LoyaltyPortalController
{
    /**
     * Check if loyalty feature is enabled for restaurant.
     *
     * @param string $orgId Organization identifier.
     *
     * @return bool True if loyalty enabled.
     */
    private function isFeatureEnabled(string $orgId): bool
    {
        return FeatureFlagService::isEnabled($orgId, 'loyalty')
            || FeatureFlagService::isEnabled($orgId, 'enable_loyalty');
    }

    /**
     * Resolve or register customer by email.
     */
    private function resolveCustomerId(\PDO $pdo, string $orgId, string $customerId, string $email, bool $allowCreate = true): string
    {
        if ($customerId !== '') {
            $ownStmt = $pdo->prepare('SELECT id FROM users WHERE id = :id AND tenant_id = :org_id');
            $ownStmt->execute([':id' => $customerId, ':org_id' => $orgId]);
            if ($ownStmt->fetch()) {
                return $customerId;
            }
            $customerId = '';
        }

        if ($email === '') {
            $sessionCustomerId = CustomerAccessService::sessionCustomerId($pdo, $orgId);
            if ($sessionCustomerId !== null) {
                return $sessionCustomerId;
            }
            return '';
        }

        $uStmt = $pdo->prepare('SELECT id FROM users WHERE email = :email AND tenant_id = :org_id');
        $uStmt->execute([':email' => $email, ':org_id' => $orgId]);
        $uRow = $uStmt->fetch();
        if ($uRow) {
            return (string) $uRow['id'];
        }

        if (!$allowCreate) {
            return '';
        }

        $newId = bin2hex(random_bytes(18));
        $insUser = $pdo->prepare('INSERT INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask, created_at) VALUES (?, ?, ?, ?, ?, ?, 4, CURRENT_TIMESTAMP)');
        $insUser->execute([
            $newId,
            $orgId,
            $email,
            password_hash(bin2hex(random_bytes(16)), PASSWORD_BCRYPT),
            'Guest',
            'Diner',
        ]);
        return $newId;
    }

    /**
     * Get diner loyalty points balance and ledger history.
     *
     * Route: GET /loyalty/points
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function getPoints(Request $request, Response $response): void
    {
        $orgId = trim((string) ($request->getParam('org_id') ?? $request->getParam('restaurant_id') ?? ''));
        if ($orgId === '') {
            $response->json(['error' => 'Organization ID is required'], 400);
            return;
        }

        // Feature flag enforcement
        if (!$this->isFeatureEnabled($orgId)) {
            $response->json([
                'error' => 'Feature disabled',
                'message' => 'Loyalty program is not enabled for this restaurant.',
                'feature' => 'loyalty',
            ], 403);
            return;
        }

        $email = trim((string) ($request->getParam('customer_email') ?? $request->getParam('email') ?? ''));
        $customerId = trim((string) ($request->getParam('customer_id') ?? ''));

        $pdo = Database::getConnection();

        // Authorization guard: loyalty ledgers are private. Callers must be an
        // org member session or hold a booking token bound to this email.
        $sessionCustomerId = CustomerAccessService::sessionCustomerId($pdo, $orgId);
        $bookingToken = trim((string) ($request->getParam('booking_token') ?? $request->getParam('token') ?? $request->getParam('reservation_token') ?? ''));
        if ($sessionCustomerId === null && !CustomerAccessService::hasValidBookingToken($pdo, $orgId, $email, $bookingToken)) {
            $response->json([
                'error' => 'Authentication required',
                'message' => 'Sign in or provide a valid booking token to view loyalty points.',
            ], 401);
            return;
        }
        // Authenticated members can only ever see their own ledger.
        if ($sessionCustomerId !== null) {
            $customerId = $sessionCustomerId;
        }

        $customerId = $this->resolveCustomerId($pdo, $orgId, $customerId, $email, false);

        if ($customerId === '') {
            $response->json([
                'org_id' => $orgId,
                'customer_id' => null,
                'balance_points' => 0,
                'ledger' => [],
            ], 200);
            return;
        }

        // Token-authorized guests may only touch the account bound to their email.
        if ($sessionCustomerId === null) {
            $mailStmt = $pdo->prepare('SELECT email FROM users WHERE id = :id AND tenant_id = :org_id');
            $mailStmt->execute([':id' => $customerId, ':org_id' => $orgId]);
            $mailRow = $mailStmt->fetch();
            if (!$mailRow || !hash_equals(strtolower((string) $mailRow['email']), strtolower($email))) {
                $response->json(['error' => 'Forbidden', 'message' => 'Booking token does not match this customer account.'], 403);
                return;
            }
        }

        // Calculate running balance and fetch recent ledger history via LoyaltyLedgerService
        $balancePoints = LoyaltyLedgerService::getBalance($orgId, $customerId);
        $history = LoyaltyLedgerService::getLedger($orgId, $customerId, 50);

        $response->json([
            'org_id' => $orgId,
            'customer_id' => $customerId,
            'balance_points' => $balancePoints,
            'ledger' => $history,
        ], 200);
    }

    /**
     * Redeem diner loyalty points for rewards.
     *
     * Route: POST /loyalty/redeem
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function redeem(Request $request, Response $response): void
    {
        $body = $request->getBody();
        $orgId = trim((string) ($body['org_id'] ?? $body['restaurant_id'] ?? ''));

        if ($orgId === '') {
            $response->json(['error' => 'Organization ID is required'], 400);
            return;
        }

        // Feature flag enforcement
        if (!$this->isFeatureEnabled($orgId)) {
            $response->json([
                'error' => 'Feature disabled',
                'message' => 'Loyalty program is not enabled for this restaurant.',
                'feature' => 'loyalty',
            ], 403);
            return;
        }

        $pointsToRedeem = (int) ($body['points'] ?? $body['points_delta'] ?? 0);
        $email = trim((string) ($body['customer_email'] ?? $body['email'] ?? ''));
        $customerId = trim((string) ($body['customer_id'] ?? ''));
        $rewardReason = trim((string) ($body['reason'] ?? $body['reward_description'] ?? 'Reward redemption'));

        $errors = [];
        if ($pointsToRedeem <= 0) {
            $errors['points'] = 'Points to redeem must be a positive integer';
        }

        $pdo = Database::getConnection();

        // Authorization guard: point redemption spends customer value, so
        // callers must be an org member session or hold a booking token bound
        // to this email.
        $sessionCustomerId = CustomerAccessService::sessionCustomerId($pdo, $orgId);
        $bookingToken = trim((string) ($request->getParam('booking_token') ?? $request->getParam('token') ?? $request->getParam('reservation_token') ?? ''));
        if ($sessionCustomerId === null && !CustomerAccessService::hasValidBookingToken($pdo, $orgId, $email, $bookingToken)) {
            $response->json([
                'error' => 'Authentication required',
                'message' => 'Sign in or provide a valid booking token to redeem loyalty points.',
            ], 401);
            return;
        }
        // Authenticated members can only ever act on their own ledger.
        if ($sessionCustomerId !== null) {
            $customerId = $sessionCustomerId;
        }

        $customerId = $this->resolveCustomerId($pdo, $orgId, $customerId, $email);

        if ($customerId === '') {
            $errors['customer_id'] = 'Valid customer email or customer_id is required';
        }

        if (!empty($errors)) {
            $response->json(['error' => 'Validation failed', 'fields' => $errors], 422);
            return;
        }

        // Token-authorized guests may only touch the account bound to their email.
        if ($sessionCustomerId === null) {
            $mailStmt = $pdo->prepare('SELECT email FROM users WHERE id = :id AND tenant_id = :org_id');
            $mailStmt->execute([':id' => $customerId, ':org_id' => $orgId]);
            $mailRow = $mailStmt->fetch();
            if (!$mailRow || !hash_equals(strtolower((string) $mailRow['email']), strtolower($email))) {
                $response->json(['error' => 'Forbidden', 'message' => 'Booking token does not match this customer account.'], 403);
                return;
            }
        }

        // Check sufficient point balance via LoyaltyLedgerService
        $currentBalance = LoyaltyLedgerService::getBalance($orgId, $customerId);

        if ($currentBalance < $pointsToRedeem) {
            $response->json([
                'error' => 'Insufficient points',
                'current_balance' => $currentBalance,
                'requested_points' => $pointsToRedeem,
            ], 422);
            return;
        }

        try {
            $ledgerId = LoyaltyLedgerService::redeemPoints($orgId, $customerId, $pointsToRedeem, $rewardReason);
        } catch (\RuntimeException $e) {
            $response->json([
                'error' => 'Insufficient points',
                'current_balance' => $currentBalance,
                'requested_points' => $pointsToRedeem,
            ], 422);
            return;
        }

        Audit::log(
            $orgId,
            $customerId,
            'REDEEM',
            'loyalty_ledger',
            $ledgerId,
            "Redeemed {$pointsToRedeem} points for customer {$customerId}"
        );

        $newBalance = $currentBalance - $pointsToRedeem;

        $response->json([
            'id' => $ledgerId,
            'org_id' => $orgId,
            'customer_id' => $customerId,
            'points_redeemed' => $pointsToRedeem,
            'new_balance' => $newBalance,
            'reason' => $rewardReason,
        ], 200);
    }

    /**
     * Award loyalty points to a diner.
     *
     * Route: POST /loyalty/earn
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function earn(Request $request, Response $response): void
    {
        $body = $request->getBody();
        $orgId = trim((string) ($body['org_id'] ?? $body['restaurant_id'] ?? ''));

        if ($orgId === '') {
            $response->json(['error' => 'Organization ID is required'], 400);
            return;
        }

        // Feature flag enforcement
        if (!$this->isFeatureEnabled($orgId)) {
            $response->json([
                'error' => 'Feature disabled',
                'message' => 'Loyalty program is not enabled for this restaurant.',
                'feature' => 'loyalty',
            ], 403);
            return;
        }

        $points = (int) ($body['points'] ?? 0);
        $email = trim((string) ($body['customer_email'] ?? $body['email'] ?? ''));
        $customerId = trim((string) ($body['customer_id'] ?? ''));
        $reason = trim((string) ($body['reason'] ?? 'Dining rewards earned'));
        $bookingToken = trim((string) ($body['booking_token'] ?? $body['token'] ?? $body['reservation_token'] ?? $request->getParam('booking_token') ?? $request->getParam('token') ?? $request->getParam('reservation_token') ?? ''));

        if ($points <= 0 || $points > 5000) {
            $response->json(['error' => 'Points to award must be a positive integer no greater than 5000'], 422);
            return;
        }

        $pdo = Database::getConnection();

        // Authorization guard: point awards credit customer value, so callers
        // must present a booking manage token bound to this email. Session
        // membership alone is NOT sufficient — self-service earn is only
        // legitimate against a real, completed reservation.
        if ($bookingToken === '' || !CustomerAccessService::hasValidBookingToken($pdo, $orgId, $email, $bookingToken)) {
            $response->json([
                'error' => 'Authentication required',
                'message' => 'A valid booking token bound to this email is required to award loyalty points.',
            ], 401);
            return;
        }

        // The backing reservation must exist in a completed/visited state.
        // Pending, confirmed-but-not-seated, cancelled, and no_show bookings
        // never accrue self-service points.
        $resStmt = $pdo->prepare('SELECT id, status FROM reservations WHERE id = :id AND org_id = :org_id');
        $resStmt->execute([':id' => $bookingToken, ':org_id' => $orgId]);
        $earnReservation = $resStmt->fetch();
        if (!$earnReservation || !in_array((string) $earnReservation['status'], ['completed', 'seated'], true)) {
            $response->json([
                'error' => 'Reservation not eligible',
                'message' => 'Loyalty points can only be earned for a completed or visited reservation.',
            ], 422);
            return;
        }

        // Authenticated members can only ever act on their own ledger.
        $sessionCustomerId = CustomerAccessService::sessionCustomerId($pdo, $orgId);
        if ($sessionCustomerId !== null) {
            $customerId = $sessionCustomerId;
        }

        $customerId = $this->resolveCustomerId($pdo, $orgId, $customerId, $email);

        if ($customerId === '') {
            $response->json(['error' => 'Customer identification is required'], 400);
            return;
        }

        // Token-authorized guests may only touch the account bound to their email.
        if ($sessionCustomerId === null) {
            $mailStmt = $pdo->prepare('SELECT email FROM users WHERE id = :id AND tenant_id = :org_id');
            $mailStmt->execute([':id' => $customerId, ':org_id' => $orgId]);
            $mailRow = $mailStmt->fetch();
            if (!$mailRow || !hash_equals(strtolower((string) $mailRow['email']), strtolower($email))) {
                $response->json(['error' => 'Forbidden', 'message' => 'Booking token does not match this customer account.'], 403);
                return;
            }
        }

        // Idempotent per reservation: the reservation token is embedded in the
        // ledger reason so at most one positive earn entry can exist per
        // reservation (checkout accrual already writes "Reservation {token}
        // checkout loyalty reward", which this pattern also matches).
        $ledgerReason = $reason . ' [reservation ' . $bookingToken . ']';
        if (strlen($ledgerReason) > 255) {
            $ledgerReason = substr($ledgerReason, 0, 255);
        }

        $isDriverSqlite = (Database::getDriverName() === 'sqlite');
        $ownsTransaction = !$pdo->inTransaction();
        $beganViaExec = false;
        if ($ownsTransaction) {
            if ($isDriverSqlite) {
                $pdo->exec('BEGIN IMMEDIATE');
                $beganViaExec = true;
            } else {
                $pdo->beginTransaction();
            }
        }

        try {
            // Re-check under the transaction to close the check-then-insert race.
            $dupStmt = $pdo->prepare(
                'SELECT id FROM loyalty_ledger
                 WHERE org_id = :org_id AND customer_id = :customer_id
                   AND points_delta > 0 AND reason LIKE :reason
                 LIMIT 1'
            );
            $dupStmt->execute([
                ':org_id' => $orgId,
                ':customer_id' => $customerId,
                ':reason' => '%' . $bookingToken . '%',
            ]);
            if ($dupStmt->fetch()) {
                if ($ownsTransaction) {
                    if ($beganViaExec) {
                        $pdo->exec('ROLLBACK');
                    } elseif ($pdo->inTransaction()) {
                        $pdo->rollBack();
                    }
                }
                $response->json([
                    'error' => 'Already awarded',
                    'message' => 'Loyalty points were already awarded for this reservation.',
                ], 409);
                return;
            }

            $ledgerId = LoyaltyLedgerService::earnPoints($orgId, $customerId, $points, $ledgerReason);

            if ($ownsTransaction) {
                if ($beganViaExec) {
                    $pdo->exec('COMMIT');
                } else {
                    $pdo->commit();
                }
            }
        } catch (\Throwable $e) {
            if ($ownsTransaction && ($beganViaExec || $pdo->inTransaction())) {
                if ($beganViaExec) {
                    $pdo->exec('ROLLBACK');
                } else {
                    $pdo->rollBack();
                }
            }
            throw $e;
        }

        Audit::log(
            $orgId,
            $customerId,
            'EARN',
            'loyalty_ledger',
            $ledgerId,
            "Awarded {$points} points to customer {$customerId} for reservation {$bookingToken}"
        );

        $newBalance = LoyaltyLedgerService::getBalance($orgId, $customerId);

        $response->json([
            'id' => $ledgerId,
            'org_id' => $orgId,
            'customer_id' => $customerId,
            'points_awarded' => $points,
            'new_balance' => $newBalance,
            'reason' => $reason,
        ], 201);
    }
}
