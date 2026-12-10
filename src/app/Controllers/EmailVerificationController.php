<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Audit;
use App\Core\Database;
use App\Core\LoginThrottle;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;
use App\Middleware\AuthMiddleware;
use App\Services\MailerService;

/**
 * Email Verification Controller: token-based email verification and resend.
 *
 * GET  /verify-email?token=...   — consumes a SHA-256-hashed verification token
 *                                  stored on users.email_verify_token_hash (or an
 *                                  org_invites staff invite token).
 * POST /verify-email/resend      — re-dispatches a verification email. Restricted
 *                                  to the session user's own address, or to a guest
 *                                  email proven via a valid booking manage token.
 * GET  /invite/:token            — staff invite acceptance (requires login; invite
 *                                  email must match the authenticated session).
 */
class EmailVerificationController
{
    /**
     * Consume a verification/invite token and render the outcome page.
     *
     * Route: GET /verify-email?token=...
     */
    public function verify(Request $request, Response $response): void
    {
        $token = trim((string) $request->getParam('token'));
        $view = [
            'verified' => false,
            'title' => 'Verify Email - Panlasang Pinoy',
            'message' => 'This verification link is invalid or has already been used.',
        ];

        if ($token !== '') {
            $hash = hash('sha256', $token);
            $view = $this->consumeUserToken($hash, $view);
            if (!$view['verified']) {
                $inviteView = $this->consumeInviteToken($hash);
                if ($inviteView !== null) {
                    $view = $inviteView;
                }
            }
        }

        $response->setStatusCode($view['verified'] ? 200 : 400);
        require_once __DIR__ . '/../Views/auth/verify_email.php';
    }

    /**
     * Look up and consume a users.email_verify_token_hash token.
     *
     * @param string $hash SHA-256 token hash.
     * @param array $view View state to merge into on success.
     * @return array Updated view state.
     */
    private function consumeUserToken(string $hash, array $view): array
    {
        try {
            if (!Database::columnExists('users', 'email_verify_token_hash')) {
                return $view;
            }
            $stmt = Database::executeQuery(
                'SELECT id, email, tenant_id FROM users WHERE email_verify_token_hash = :hash LIMIT 1',
                ['hash' => $hash]
            );
            $user = $stmt->fetch();
            if (!$user) {
                return $view;
            }

            Database::executeQuery(
                'UPDATE users SET email_verified_at = CURRENT_TIMESTAMP, email_verify_token_hash = NULL WHERE id = :id',
                ['id' => $user['id']]
            );

            Audit::log(
                (string) ($user['tenant_id'] ?? ''),
                (string) $user['id'],
                'VERIFY_EMAIL',
                'users',
                (string) $user['id'],
                'Email address verified via token link'
            );

            $view['verified'] = true;
            $view['title'] = 'Email Verified - Panlasang Pinoy';
            $view['message'] = 'Your email address has been verified. You can now sign in with confidence.';
            return $view;
        } catch (\Throwable $e) {
            return $view;
        }
    }

    /**
     * Look up and consume an org_invites token (staff invite acceptance via link).
     *
     * @param string $hash SHA-256 token hash.
     * @return array|null View state on match, null when no invite matches.
     */
    private function consumeInviteToken(string $hash): ?array
    {
        try {
            $stmt = Database::executeQuery(
                'SELECT id, org_id, email, expires_at, claimed_by_user_id FROM org_invites WHERE token_hash = :hash LIMIT 1',
                ['hash' => $hash]
            );
            $invite = $stmt->fetch();
            if (!$invite) {
                return null;
            }

            if (strtotime((string) $invite['expires_at']) < time()) {
                return [
                    'verified' => false,
                    'title' => 'Invite Expired - Panlasang Pinoy',
                    'message' => 'This staff invite has expired. Please ask your administrator to send a new one.',
                ];
            }

            // Invite acceptance requires an authenticated session whose email
            // matches the invited address (prevents token theft by third parties).
            $sessionEmail = strtolower(trim((string) Session::get('email', '')));
            $inviteEmail = strtolower(trim((string) $invite['email']));
            if ($sessionEmail === '' || !hash_equals($inviteEmail, $sessionEmail)) {
                return [
                    'verified' => false,
                    'title' => 'Sign In Required - Panlasang Pinoy',
                    'message' => 'This invite was sent to ' . $invite['email']
                        . '. Please sign in with that email address to accept it.',
                ];
            }

            $userId = (string) Session::get('user_id', '');
            if ($userId === '') {
                return [
                    'verified' => false,
                    'title' => 'Sign In Required - Panlasang Pinoy',
                    'message' => 'Please sign in with the invited email address to accept this invite.',
                ];
            }

            if (!empty($invite['claimed_by_user_id']) && !hash_equals((string) $invite['claimed_by_user_id'], $userId)) {
                return [
                    'verified' => false,
                    'title' => 'Invite Already Used - Panlasang Pinoy',
                    'message' => 'This invite has already been claimed by another account.',
                ];
            }

            Database::executeQuery(
                'UPDATE org_invites SET claimed_by_user_id = :uid WHERE id = :id',
                ['uid' => $userId, 'id' => $invite['id']]
            );

            Audit::log(
                (string) $invite['org_id'],
                $userId,
                'ACCEPT_INVITE',
                'org_invites',
                (string) $invite['id'],
                'Staff invite accepted via email link'
            );

            return [
                'verified' => true,
                'title' => 'Invite Accepted - Panlasang Pinoy',
                'message' => 'Your staff invite has been accepted. Welcome to the team!',
            ];
        } catch (\Throwable $e) {
            return null;
        }
    }

    /**
     * Re-dispatch a verification email (rate-limited, session-scoped).
     *
     * Route: POST /verify-email/resend
     */
    public function resend(Request $request, Response $response): void
    {
        Session::verifyCsrf();

        $target = $this->resolveResendTarget($request);
        if ($target === null) {
            $this->respond($request, $response, false, 'We could not verify a recipient for this request.', 400);
            return;
        }

        ['user' => $user, 'email' => $email] = $target;
        $ip = LoginThrottle::resolveClientIp();

        if (LoginThrottle::isBlocked($ip, $email)) {
            $this->respond($request, $response, false, 'Too many requests. Please try again later.', 429);
            return;
        }

        if (!Database::columnExists('users', 'email_verify_token_hash')) {
            $this->respond($request, $response, false, 'Email verification is not available yet.', 503);
            return;
        }

        // Already verified: no need to spam another token.
        if (Database::columnExists('users', 'email_verified_at')
            && $this->isEmailVerified((string) $user['id'])) {
            $this->respond($request, $response, true, 'This email address is already verified.', 200);
            return;
        }

        $rawToken = bin2hex(random_bytes(32));
        $tokenHash = hash('sha256', $rawToken);

        try {
            Database::executeQuery(
                'UPDATE users SET email_verify_token_hash = :hash WHERE id = :id',
                ['hash' => $tokenHash, 'id' => $user['id']]
            );
        } catch (\Throwable $e) {
            $this->respond($request, $response, false, 'Could not store verification token. Please try again.', 500);
            return;
        }

        $verifyUrl = \App\Core\Request::url('/verify-email?token=' . $rawToken);
        $orgId = (string) ($user['tenant_id'] ?? '');
        $safeEmail = htmlspecialchars($email, ENT_QUOTES, 'UTF-8');
        $body = '<p>Hi ' . htmlspecialchars(trim((string) ($user['first_name'] ?? 'there')), ENT_QUOTES, 'UTF-8')
            . ',</p><p>Please confirm this email address for your Panlasang Pinoy account (' . $safeEmail . ').</p>';

        try {
            MailerService::sendTemplated(
                $email,
                'Verify your Panlasang Pinoy email',
                'Confirm your email address',
                $body,
                'Verify email address',
                $verifyUrl,
                $orgId !== '' ? $orgId : null
            );
        } catch (\Throwable $e) {
            // Mail failure must not break the request; the token is already stored.
        }

        // Count the dispatch as a throttled attempt (windowed by LoginThrottle).
        LoginThrottle::recordFailure($ip, $email);

        Audit::log(
            $orgId !== '' ? $orgId : null,
            (string) $user['id'],
            'RESEND_VERIFY_EMAIL',
            'users',
            (string) $user['id'],
            'Verification email re-dispatched'
        );

        $this->respond($request, $response, true, 'If an account exists for that address, a verification email is on its way.', 200);
    }

    /**
     * Resolve which user account may receive a resent verification email.
     *
     * Priority: authenticated session user, then a guest email proven by a valid
     * booking manage token (reservations.id) matching reservations.guest_email.
     *
     * @return array{user: array, email: string}|null
     */
    private function resolveResendTarget(Request $request): ?array
    {
        $sessionUserId = (string) Session::get('user_id', '');
        if ($sessionUserId !== '') {
            $user = $this->findUserById($sessionUserId);
            if ($user !== null) {
                return ['user' => $user, 'email' => (string) $user['email']];
            }
            return null;
        }

        $email = strtolower(trim((string) $request->getParam('email', '')));
        $manageToken = trim((string) $request->getParam('manage_token', ''));
        if ($email === '' || $manageToken === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
            return null;
        }

        try {
            if (!Database::columnExists('reservations', 'guest_email')) {
                return null;
            }
            $stmt = Database::executeQuery(
                'SELECT guest_email, org_id FROM reservations WHERE id = :id LIMIT 1',
                ['id' => $manageToken]
            );
            $booking = $stmt->fetch();
            if (!$booking || !hash_equals(strtolower((string) $booking['guest_email']), $email)) {
                return null;
            }
            // Only resend when the guest email belongs to a registered account.
            $user = $this->findUserByEmail($email);
            if ($user === null) {
                return null;
            }
            return ['user' => $user, 'email' => $email];
        } catch (\Throwable $e) {
            return null;
        }
    }

    /**
     * @return array<string, mixed>|null
     */
    private function findUserById(string $id): ?array
    {
        try {
            $stmt = Database::executeQuery(
                'SELECT id, tenant_id, email, first_name FROM users WHERE id = :id LIMIT 1',
                ['id' => $id]
            );
            $row = $stmt->fetch();
            return $row ?: null;
        } catch (\Throwable $e) {
            return null;
        }
    }

    /**
     * @return array<string, mixed>|null
     */
    private function findUserByEmail(string $email): ?array
    {
        try {
            $stmt = Database::executeQuery(
                'SELECT id, tenant_id, email, first_name FROM users WHERE email = :email LIMIT 1',
                ['email' => $email]
            );
            $row = $stmt->fetch();
            return $row ?: null;
        } catch (\Throwable $e) {
            return null;
        }
    }

    /**
     * Check whether a user's email_verified_at is populated (column-gated).
     */
    private function isEmailVerified(string $userId): bool
    {
        try {
            $stmt = Database::executeQuery(
                'SELECT email_verified_at FROM users WHERE id = :id LIMIT 1',
                ['id' => $userId]
            );
            $value = $stmt->fetchColumn();
            return $value !== false && $value !== null && $value !== '';
        } catch (\Throwable $e) {
            return false;
        }
    }

    /**
     * Emit JSON for API clients or render the verify page with a flash message.
     */
    private function respond(Request $request, Response $response, bool $ok, string $message, int $status): void
    {
        if ((strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false) || (isset($_GET['format']) && $_GET['format'] === 'json')) {
            $response->json(['ok' => $ok, 'message' => $message], $status);
            return;
        }
        Session::set('verify_flash', ['ok' => $ok, 'message' => $message]);
        $response->redirect('/verify-email?resent=1');
    }
}
