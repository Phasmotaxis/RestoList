<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Audit;
use App\Core\Database;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Core\Validator;
use App\Services\CustomerAccessService;
use App\Services\DepositLedgerService;
use App\Services\FeatureFlagService;

/**
 * Deposit Portal Controller: Feature-gated diner deposit ledger operations.
 *
 * Enforces feature flag guard: operations are strictly rejected if the restaurant has
 * disabled deposits. Maintains append-only immutable financial records in deposit_ledger.
 */
class DepositPortalController
{
    /**
     * Check if deposits feature is enabled for restaurant.
     *
     * @param string $orgId Organization identifier.
     *
     * @return bool True if deposits enabled.
     */
    private function isFeatureEnabled(string $orgId): bool
    {
        return FeatureFlagService::isEnabled($orgId, 'deposits')
            || FeatureFlagService::isEnabled($orgId, 'enable_deposits');
    }

    /**
     * Get diner deposit balance and ledger history.
     *
     * Route: GET /deposits/balance
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function getBalance(Request $request, Response $response): void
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
                'message' => 'Deposits are not enabled for this restaurant.',
                'feature' => 'deposits',
            ], 403);
            return;
        }

        $email = trim((string) ($request->getParam('customer_email') ?? $request->getParam('email') ?? ''));
        $customerId = trim((string) ($request->getParam('customer_id') ?? ''));

        $pdo = Database::getConnection();

        // Authorization guard: deposit ledgers are private. Callers must be an
        // org member session or hold a booking token bound to this email.
        $sessionCustomerId = CustomerAccessService::sessionCustomerId($pdo, $orgId);
        $bookingToken = trim((string) ($request->getParam('booking_token') ?? $request->getParam('token') ?? $request->getParam('reservation_token') ?? ''));
        if ($sessionCustomerId === null && !CustomerAccessService::hasValidBookingToken($pdo, $orgId, $email, $bookingToken)) {
            $response->json([
                'error' => 'Authentication required',
                'message' => 'Sign in or provide a valid booking token to view deposit information.',
            ], 401);
            return;
        }
        // Authenticated members can only ever see their own ledger.
        if ($sessionCustomerId !== null) {
            $customerId = $sessionCustomerId;
        }

        if ($customerId === '' && $email !== '') {
            $uStmt = $pdo->prepare('SELECT id FROM users WHERE email = :email AND tenant_id = :org_id');
            $uStmt->execute([':email' => $email, ':org_id' => $orgId]);
            $uRow = $uStmt->fetch();
            if ($uRow) {
                $customerId = $uRow['id'];
            }
        }

        if ($customerId === '') {
            $sessionCustomerId = CustomerAccessService::sessionCustomerId($pdo, $orgId);
            if ($sessionCustomerId !== null) {
                $customerId = $sessionCustomerId;
            }
        }

        if ($customerId === '') {
            $response->json(['error' => 'Customer identification (customer_id or email) is required'], 400);
            return;
        }

        $targetStmt = $pdo->prepare('SELECT email FROM users WHERE id = :id AND tenant_id = :org_id');
        $targetStmt->execute([':id' => $customerId, ':org_id' => $orgId]);
        $targetUser = $targetStmt->fetch();
        if (!$targetUser) {
            $response->json(['error' => 'Customer not found for this restaurant'], 404);
            return;
        }

        // Token-authorized guests may only touch the account bound to their email.
        if ($sessionCustomerId === null
            && !hash_equals(strtolower((string) $targetUser['email']), strtolower($email))) {
            $response->json(['error' => 'Forbidden', 'message' => 'Booking token does not match this customer account.'], 403);
            return;
        }

        // Calculate running balance and fetch recent ledger history via DepositLedgerService
        $balanceCentavos = DepositLedgerService::getBalance($orgId, $customerId);
        $history = DepositLedgerService::getLedger($orgId, $customerId, 50);

        $formattedHistory = [];
        foreach ($history as $row) {
            $cents = (int) $row['amount_centavos'];
            $formattedHistory[] = [
                'id' => $row['id'],
                'amount_centavos' => $cents,
                'amount_formatted' => sprintf('$%.2f', $cents / 100.0),
                'action' => $row['action'],
                'reason' => $row['reason'],
                'created_at' => $row['created_at'],
            ];
        }

        $response->json([
            'org_id' => $orgId,
            'customer_id' => $customerId,
            'balance_centavos' => $balanceCentavos,
            'balance_formatted' => sprintf('$%.2f', $balanceCentavos / 100.0),
            'ledger' => $formattedHistory,
        ], 200);
    }

    /**
     * Place deposit hold for reservation.
     *
     * Route: POST /deposits/hold
     *
     * @param Request $request HTTP request.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function hold(Request $request, Response $response): void
    {
        Session::verifyCsrf();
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
                'message' => 'Deposits are not enabled for this restaurant.',
                'feature' => 'deposits',
            ], 403);
            return;
        }

        $amountCentavos = (int) ($body['amount_centavos'] ?? 0);
        $email = trim((string) ($body['customer_email'] ?? $body['email'] ?? ''));
        $customerId = trim((string) ($body['customer_id'] ?? ''));
        $reservationId = trim((string) ($body['reservation_id'] ?? ''));
        $reason = trim((string) ($body['reason'] ?? 'Reservation deposit hold'));

        $errors = [];
        if ($amountCentavos <= 0) {
            $errors['amount_centavos'] = 'Deposit amount must be a positive integer in centavos';
        } elseif ($amountCentavos > 5000000) {
            $errors['amount_centavos'] = 'Deposit amount exceeds the maximum allowed';
        }

        $pdo = Database::getConnection();

        // Authorization guard: deposit holds move money, so callers must be an
        // org member session or hold a booking token bound to this email.
        $sessionCustomerId = CustomerAccessService::sessionCustomerId($pdo, $orgId);
        $bookingToken = trim((string) ($request->getParam('booking_token') ?? $request->getParam('token') ?? $request->getParam('reservation_token') ?? ''));
        if ($sessionCustomerId === null && !CustomerAccessService::hasValidBookingToken($pdo, $orgId, $email, $bookingToken)) {
            $response->json([
                'error' => 'Authentication required',
                'message' => 'Sign in or provide a valid booking token to place a deposit hold.',
            ], 401);
            return;
        }
        // Authenticated members can only ever act on their own ledger.
        if ($sessionCustomerId !== null) {
            $customerId = $sessionCustomerId;
        }

        if ($customerId !== '') {
            $ownStmt = $pdo->prepare('SELECT id FROM users WHERE id = :id AND tenant_id = :org_id');
            $ownStmt->execute([':id' => $customerId, ':org_id' => $orgId]);
            if (!$ownStmt->fetch()) {
                $customerId = '';
            }
        }

        if ($customerId === '' && $email !== '') {
            $uStmt = $pdo->prepare('SELECT id FROM users WHERE email = :email AND tenant_id = :org_id');
            $uStmt->execute([':email' => $email, ':org_id' => $orgId]);
            $uRow = $uStmt->fetch();
            if ($uRow) {
                $customerId = $uRow['id'];
            } else {
                $customerId = bin2hex(random_bytes(18));
                $insUser = $pdo->prepare('INSERT INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask, created_at) VALUES (?, ?, ?, ?, ?, ?, 4, CURRENT_TIMESTAMP)');
                $insUser->execute([
                    $customerId,
                    $orgId,
                    $email,
                    password_hash(bin2hex(random_bytes(16)), PASSWORD_BCRYPT),
                    'Guest',
                    'Diner',
                ]);
            }
        }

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

        $fullReason = $reservationId !== '' ? "{$reason} (Res: {$reservationId})" : $reason;

        $ledgerId = DepositLedgerService::holdDeposit($orgId, $customerId, $amountCentavos, $fullReason);

        Audit::log(
            $orgId,
            $customerId,
            'HOLD',
            'deposit_ledger',
            $ledgerId,
            "Held deposit of {$amountCentavos} centavos for customer {$customerId}"
        );

        $newBalance = DepositLedgerService::getBalance($orgId, $customerId);

        $response->json([
            'id' => $ledgerId,
            'org_id' => $orgId,
            'customer_id' => $customerId,
            'action' => 'hold',
            'amount_centavos' => $amountCentavos,
            'amount_formatted' => sprintf('$%.2f', $amountCentavos / 100.0),
            'new_balance_centavos' => $newBalance,
            'new_balance_formatted' => sprintf('$%.2f', $newBalance / 100.0),
            'reason' => $fullReason,
        ], 201);
    }
}
