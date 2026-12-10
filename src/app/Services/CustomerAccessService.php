<?php

declare(strict_types=1);

namespace App\Services;

use App\Core\Session;

/**
 * Customer Access Service: Authorization guard for diner-private ledgers.
 *
 * Deposit and loyalty endpoints expose per-customer financial data, so they
 * must never resolve a customer purely from caller-supplied email/customer_id.
 * A request is authorized when either:
 *
 *  1. The caller holds an authenticated session user that belongs to the
 *     requested organization (sessionCustomerId() returns that user's id), or
 *  2. The caller presents a booking manage token (the reservation id sent in
 *     the confirmation email) that belongs to the org AND is bound to the
 *     requested customer email — either via reservations.customer_email
 *     (guest bookings) or via the reservation's linked user account.
 */
final class CustomerAccessService
{
    /**
     * Resolve the authenticated session user's id when that user is a member
     * of the given organization. Returns null for guests and for session users
     * that do not belong to this tenant.
     */
    public static function sessionCustomerId(\PDO $pdo, string $orgId): ?string
    {
        $sessionUserId = trim((string) (Session::get('user_id') ?? ''));
        if ($sessionUserId === '') {
            return null;
        }

        $stmt = $pdo->prepare('SELECT id FROM users WHERE id = :id AND tenant_id = :org_id');
        $stmt->execute([':id' => $sessionUserId, ':org_id' => $orgId]);
        $row = $stmt->fetch();

        return $row ? (string) $row['id'] : null;
    }

    /**
     * Verify a booking manage token is bound to the requested customer email.
     * The token is the reservation id (unguessable 36-char hex) issued in the
     * booking confirmation email; email match prevents token holders from
     * pivoting to arbitrary customer accounts.
     */
    public static function hasValidBookingToken(\PDO $pdo, string $orgId, string $email, string $token): bool
    {
        $token = trim($token);
        $email = strtolower(trim($email));
        if ($token === '' || $email === '') {
            return false;
        }

        $stmt = $pdo->prepare(
            'SELECT r.id
             FROM reservations r
             LEFT JOIN users u ON r.customer_id = u.id
             WHERE r.id = :token
               AND r.org_id = :org_id
               AND (
                    LOWER(COALESCE(r.customer_email, \'\')) = :email
                    OR LOWER(COALESCE(u.email, \'\')) = :email2
               )'
        );
        $stmt->execute([
            ':token' => $token,
            ':org_id' => $orgId,
            ':email' => $email,
            ':email2' => $email,
        ]);

        return (bool) $stmt->fetch();
    }
}
