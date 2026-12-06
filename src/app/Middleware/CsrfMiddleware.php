<?php

declare(strict_types=1);

namespace App\Middleware;

use App\Core\Audit;
use App\Core\Session;

/**
 * CSRF Middleware: Universal state-changing request guard.
 *
 * Verifies the per-session CSRF token on every non-safe HTTP method (POST, PUT, PATCH, DELETE)
 * before route dispatch. Accepts the token via the `_csrf` POST field (standard HTML forms)
 * or the `X-CSRF-Token` request header (JSON/AJAX clients). Comparison uses hash_equals()
 * to prevent timing attacks. Failures are logged to the audit trail and rendered as HTTP 403.
 */
class CsrfMiddleware
{
    /**
     * HTTP methods that mutate state and therefore require a valid CSRF token.
     */
    private const STATE_CHANGING_METHODS = ['POST', 'PUT', 'PATCH', 'DELETE'];

    /**
     * Enforce CSRF verification for state-changing requests; safe methods pass through.
     *
     * Reads the expected token from the session (lazily created on first access) and the
     * submitted token from `$_POST['_csrf']` or the `X-CSRF-Token` header. On mismatch,
     * records a CSRF_REJECT audit entry, emits HTTP 403, renders the 403 error view, and exits.
     *
     * @return void Exits with HTTP 403 on validation failure; returns normally for safe methods or valid tokens.
     */
    public static function handle(): void
    {
        $method = strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET'));
        if (!in_array($method, self::STATE_CHANGING_METHODS, true)) {
            return;
        }

        $expected = Session::csrfToken();
        $submitted = $_POST['_csrf'] ?? ($_SERVER['HTTP_X_CSRF_TOKEN'] ?? '');
        $submitted = is_string($submitted) ? $submitted : '';

        if ($submitted === '' || !hash_equals($expected, $submitted)) {
            self::reject();
        }
    }

    /**
     * Record the rejection in the audit trail and render HTTP 403.
     *
     * Audit failures are swallowed so the 403 response is always emitted even if the
     * audit_logs table is unavailable (e.g. SQLite fallback mid-failover).
     *
     * @return void Never returns; exits after rendering the 403 view.
     */
    private static function reject(): void
    {
        try {
            $path = (string) (parse_url((string) ($_SERVER['REQUEST_URI'] ?? ''), PHP_URL_PATH) ?: '/');
            Audit::log(null, null, 'CSRF_REJECT', 'http_request', $path, json_encode([
                'method' => strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? '')),
                'ip' => $_SERVER['REMOTE_ADDR'] ?? '127.0.0.1',
            ]));
        } catch (\Throwable) {
            // Audit must never mask the 403 response.
        }

        http_response_code(403);
        require __DIR__ . '/../Views/errors/403.php';
        exit;
    }
}
