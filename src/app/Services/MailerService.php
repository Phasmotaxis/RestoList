<?php

declare(strict_types=1);

namespace App\Services;

use App\Core\Database;

/**
 * Mailer Service: Dependency-free outbound email dispatch.
 *
 * Pure PHP SMTP client (fsockopen) supporting STARTTLS (port 587) and implicit
 * SSL (port 465 / SMTP_ENCRYPTION=ssl) with AUTH LOGIN. When MAIL_DRIVER=log or
 * SMTP credentials are absent, dispatch degrades to a persisted 'logged' record
 * in notification_logs so air-gapped/offline deployments never fatal.
 *
 * Configuration sources (first match wins): process environment, then the
 * repository .env file (KEY=VALUE lines). Never logs credentials.
 */
class MailerService
{
    private const DEFAULT_FROM_NAME = 'Panlasang Pinoy Reservations';
    private const CONNECT_TIMEOUT = 15;
    private const IO_TIMEOUT = 15;

    /** @var array<string, string>|null Parsed .env cache. */
    private static ?array $dotenvCache = null;

    private static bool $logsTableReady = false;

    /**
     * Send an email. Never throws: transport and persistence failures are
     * captured in the returned result and logged to notification_logs.
     *
     * @param string $to Recipient email address.
     * @param string $subject Message subject.
     * @param string $htmlBody HTML body part.
     * @param string $textBody Plain-text body part (auto-derived when empty).
     * @param string|null $orgId Tenant/organization identifier for log attribution.
     *
     * @return array{status: string, code: int, response: string}
     *         status is 'sent', 'logged' (mock/log driver), or 'failed'.
     */
    public static function send(
        string $to,
        string $subject,
        string $htmlBody,
        string $textBody = '',
        ?string $orgId = null
    ): array {
        $to = trim($to);
        $subject = trim($subject);
        $htmlBody = (string) $htmlBody;
        $textBody = trim($textBody) !== '' ? $textBody : self::htmlToText($htmlBody);

        if ($to === '' || !filter_var($to, FILTER_VALIDATE_EMAIL)) {
            return self::finish($orgId, $to, $subject, $htmlBody, 'failed', 0, 'Invalid recipient address');
        }

        $driver = strtolower(self::env('MAIL_DRIVER', 'smtp'));
        $username = self::env('SMTP_USERNAME');
        $password = self::env('SMTP_PASSWORD');

        // Log/mock mode: no real transport. Keeps offline CI and unconfigured
        // deployments fully functional while preserving an audit trail.
        if ($driver === 'log' || $username === '' || $password === '') {
            return self::finish($orgId, $to, $subject, $htmlBody, 'logged', 0, 'Mail driver in log mode (SMTP credentials not configured)');
        }

        try {
            $result = self::smtpSend($to, $subject, $htmlBody, $textBody, $username, $password);
        } catch (\Throwable $e) {
            $result = ['status' => 'failed', 'code' => 0, 'response' => 'SMTP exception: ' . $e->getMessage()];
        }

        return self::finish($orgId, $to, $subject, $htmlBody, $result['status'], $result['code'], $result['response']);
    }

    /**
     * Dispatch a password/verification style email built from a shared layout.
     *
     * @param string $to Recipient.
     * @param string $heading Email heading.
     * @param string $bodyParagraphs HTML paragraphs (already escaped by caller where needed).
     * @param string $ctaLabel Optional call-to-action button label.
     * @param string $ctaUrl Optional call-to-action URL.
     * @param string|null $orgId Tenant identifier.
     *
     * @return array{status: string, code: int, response: string}
     */
    public static function sendTemplated(
        string $to,
        string $subject,
        string $heading,
        string $bodyHtml,
        string $ctaLabel = '',
        string $ctaUrl = '',
        ?string $orgId = null
    ): array {
        $html = self::renderTemplated($heading, $bodyHtml, $ctaLabel, $ctaUrl);
        $text = trim(strip_tags(str_replace(['<br>', '<br/>', '<br />', '</p>', '</h1>', '</div>'], ["\n", "\n", "\n", "\n\n", "\n\n", "\n"], $html)));

        return self::send($to, $subject, $html, $text, $orgId);
    }

    /**
     * Render the transactional email layout from mail/templates/transactional.html.
     * Email clients require inline CSS, so the template lives outside src/ to keep
     * served-page markup free of inline style attributes (CSP invariant).
     */
    private static function renderTemplated(string $heading, string $bodyHtml, string $ctaLabel, string $ctaUrl): string
    {
        $template = self::emailTemplate();
        if ($template === null) {
            // Deploy fallback: semantic HTML without inline styles still renders.
            $cta = ($ctaLabel !== '' && $ctaUrl !== '')
                ? '<p><a href="' . htmlspecialchars($ctaUrl, ENT_QUOTES, 'UTF-8') . '">' . htmlspecialchars($ctaLabel, ENT_QUOTES, 'UTF-8') . '</a></p>'
                : '';
            return '<!DOCTYPE html><html><body><h1>' . htmlspecialchars($heading, ENT_QUOTES, 'UTF-8') . '</h1>' . $bodyHtml . $cta . '</body></html>';
        }

        $cta = '';
        if (preg_match('/<!--\s*CTA\s*-->(.*?)<!--\s*\/CTA\s*-->/s', $template, $m) === 1) {
            if ($ctaLabel !== '' && $ctaUrl !== '') {
                $cta = strtr($m[1], [
                    '{{CTA_LABEL}}' => htmlspecialchars($ctaLabel, ENT_QUOTES, 'UTF-8'),
                    '{{CTA_URL}}' => htmlspecialchars($ctaUrl, ENT_QUOTES, 'UTF-8'),
                ]);
            }
            $template = str_replace($m[0], '{{CTA}}', $template);
        }

        return strtr($template, [
            '{{HEADING}}' => htmlspecialchars($heading, ENT_QUOTES, 'UTF-8'),
            '{{BODY}}' => $bodyHtml,
            '{{CTA}}' => $cta,
        ]);
    }

    /**
     * Locate the transactional email template across supported layouts:
     * repository/docker root (mail/), XAMPP package root, or MAIL_TEMPLATE_DIR.
     */
    private static function emailTemplate(): ?string
    {
        $override = self::env('MAIL_TEMPLATE_DIR');
        $candidates = [];
        if ($override !== '') {
            $candidates[] = rtrim($override, '/') . '/transactional.html';
        }
        $candidates[] = dirname(__DIR__, 3) . '/mail/templates/transactional.html';
        $candidates[] = dirname(__DIR__, 2) . '/mail/templates/transactional.html';

        foreach ($candidates as $path) {
            if (is_file($path) && is_readable($path)) {
                $contents = @file_get_contents($path);
                if ($contents !== false) {
                    return $contents;
                }
            }
        }
        return null;
    }

    /**
     * Pure-PHP SMTP submission over fsockopen.
     *
     * @return array{status: string, code: int, response: string}
     */
    private static function smtpSend(
        string $to,
        string $subject,
        string $htmlBody,
        string $textBody,
        string $username,
        string $password
    ): array {
        $host = self::env('SMTP_HOST', 'smtp.gmail.com');
        $port = (int) self::env('SMTP_PORT', '587');
        if ($port <= 0 || $port > 65535) {
            $port = 587;
        }
        $encryption = strtolower(self::env('SMTP_ENCRYPTION', 'tls'));
        $useSsl = ($port === 465 || $encryption === 'ssl');

        $remote = ($useSsl ? 'ssl://' : '') . $host . ':' . $port;
        $errno = 0;
        $errstr = '';
        $socket = @fsockopen($remote, $port, $errno, $errstr, self::CONNECT_TIMEOUT);
        if ($socket === false) {
            return ['status' => 'failed', 'code' => $errno, 'response' => 'Connection failed: ' . $errstr];
        }
        stream_set_timeout($socket, self::IO_TIMEOUT);

        try {
            $greeting = self::readResponse($socket);
            if ($greeting['code'] !== 220) {
                return ['status' => 'failed', 'code' => $greeting['code'], 'response' => $greeting['response']];
            }

            $ehlo = self::sendCommand($socket, 'EHLO ' . self::clientHostname(), [250]);
            if ($ehlo['code'] !== 250) {
                return ['status' => 'failed', 'code' => $ehlo['code'], 'response' => $ehlo['response']];
            }

            // STARTTLS upgrade for submission ports; implicit SSL connects encrypted already.
            if (!$useSsl) {
                $starttls = self::sendCommand($socket, 'STARTTLS', [220]);
                if ($starttls['code'] !== 220) {
                    return ['status' => 'failed', 'code' => $starttls['code'], 'response' => $starttls['response']];
                }
                if (!stream_socket_enable_crypto($socket, true, STREAM_CRYPTO_METHOD_TLS_CLIENT)) {
                    return ['status' => 'failed', 'code' => 0, 'response' => 'TLS negotiation failed'];
                }
                $ehlo2 = self::sendCommand($socket, 'EHLO ' . self::clientHostname(), [250]);
                if ($ehlo2['code'] !== 250) {
                    return ['status' => 'failed', 'code' => $ehlo2['code'], 'response' => $ehlo2['response']];
                }
            }

            $auth = self::sendCommand($socket, 'AUTH LOGIN', [334]);
            if ($auth['code'] !== 334) {
                return ['status' => 'failed', 'code' => $auth['code'], 'response' => $auth['response']];
            }
            $userResp = self::sendCommand($socket, base64_encode($username), [334]);
            if ($userResp['code'] !== 334) {
                return ['status' => 'failed', 'code' => $userResp['code'], 'response' => $userResp['response']];
            }
            // Credentials are transmitted base64 per RFC 4954; responses never echo secrets.
            $passResp = self::sendCommand($socket, base64_encode($password), [235]);
            if ($passResp['code'] !== 235) {
                return ['status' => 'failed', 'code' => $passResp['code'], 'response' => 'AUTH failed: ' . $passResp['response']];
            }

            $from = self::env('SMTP_FROM_ADDRESS');
            if ($from === '' || !filter_var($from, FILTER_VALIDATE_EMAIL)) {
                $from = $username;
            }

            $fromResp = self::sendCommand($socket, 'MAIL FROM:<' . $from . '>', [250]);
            if ($fromResp['code'] !== 250) {
                return ['status' => 'failed', 'code' => $fromResp['code'], 'response' => $fromResp['response']];
            }
            $rcptResp = self::sendCommand($socket, 'RCPT TO:<' . $to . '>', [250, 251]);
            if (!in_array($rcptResp['code'], [250, 251], true)) {
                return ['status' => 'failed', 'code' => $rcptResp['code'], 'response' => $rcptResp['response']];
            }
            $dataResp = self::sendCommand($socket, 'DATA', [354]);
            if ($dataResp['code'] !== 354) {
                return ['status' => 'failed', 'code' => $dataResp['code'], 'response' => $dataResp['response']];
            }

            $message = self::buildMessage($from, $to, $subject, $htmlBody, $textBody);
            fwrite($socket, self::dotStuff($message) . "\r\n.\r\n");
            $dataDone = self::readResponse($socket);
            if ($dataDone['code'] !== 250) {
                self::sendCommand($socket, 'QUIT', [221]);
                return ['status' => 'failed', 'code' => $dataDone['code'], 'response' => $dataDone['response']];
            }

            self::sendCommand($socket, 'QUIT', [221]);
            return ['status' => 'sent', 'code' => 250, 'response' => $dataDone['response']];
        } finally {
            fclose($socket);
        }
    }

    /**
     * Build a MIME multipart/alternative message (text/plain + text/html).
     */
    private static function buildMessage(string $from, string $to, string $subject, string $htmlBody, string $textBody): string
    {
        $fromName = self::env('SMTP_FROM_NAME', self::DEFAULT_FROM_NAME);
        $boundary = '=_panlasang_' . bin2hex(random_bytes(12));

        $headers = [];
        $headers[] = 'Date: ' . date('r');
        $headers[] = 'From: ' . self::encodeHeaderValue($fromName) . ' <' . $from . '>';
        $headers[] = 'To: <' . $to . '>';
        $headers[] = 'Subject: ' . self::encodeHeaderValue($subject);
        $headers[] = 'Message-ID: <' . bin2hex(random_bytes(12)) . '@panlasangpinoy.local>';
        $headers[] = 'MIME-Version: 1.0';
        $headers[] = 'Content-Type: multipart/alternative; boundary="' . $boundary . '"';

        $plain = self::normalizeCrlf($textBody);
        $html = self::normalizeCrlf($htmlBody);

        $body = '--' . $boundary . "\r\n"
            . "Content-Type: text/plain; charset=UTF-8\r\n"
            . "Content-Transfer-Encoding: 8bit\r\n\r\n"
            . $plain . "\r\n"
            . '--' . $boundary . "\r\n"
            . "Content-Type: text/html; charset=UTF-8\r\n"
            . "Content-Transfer-Encoding: 8bit\r\n\r\n"
            . $html . "\r\n"
            . '--' . $boundary . "--\r\n";

        return implode("\r\n", $headers) . "\r\n\r\n" . $body;
    }

    /**
     * RFC 5321 dot-stuffing: prefix lines beginning with '.' with an extra dot.
     */
    private static function dotStuff(string $message): string
    {
        return preg_replace('/^\./m', '..', $message) ?? $message;
    }

    /**
     * Send a single SMTP command line and read the server reply.
     *
     * @param resource $socket
     * @param int[] $expectedCodes Acceptable reply codes.
     * @return array{code: int, response: string}
     */
    private static function sendCommand($socket, string $command, array $expectedCodes = []): array
    {
        fwrite($socket, $command . "\r\n");
        $reply = self::readResponse($socket);
        if ($expectedCodes !== [] && !in_array($reply['code'], $expectedCodes, true)) {
            // Caller inspects code; no exception so credentials stay out of traces.
        }
        return $reply;
    }

    /**
     * Read a (possibly multi-line) SMTP reply; returns final code + joined text.
     *
     * @param resource $socket
     * @return array{code: int, response: string}
     */
    private static function readResponse($socket): array
    {
        $response = '';
        $code = 0;
        while (!feof($socket)) {
            $line = fgets($socket, 515);
            if ($line === false) {
                break;
            }
            $response .= rtrim($line, "\r\n") . "\n";
            if (preg_match('/^(\d{3})([ -])/', $line, $m)) {
                $code = (int) $m[1];
                if ($m[2] === ' ') {
                    break; // Final line of reply.
                }
            }
        }
        return ['code' => $code, 'response' => trim($response)];
    }

    /**
     * Normalize line endings to CRLF for SMTP DATA transmission.
     */
    private static function normalizeCrlf(string $body): string
    {
        return str_replace(["\r\n", "\r", "\n"], "\r\n", $body);
    }

    /**
     * RFC 2047 encode a header value when it contains non-ASCII characters.
     */
    private static function encodeHeaderValue(string $value): string
    {
        if (preg_match('/[^\x20-\x7E]/', $value) !== 1) {
            return $value;
        }
        return '=?UTF-8?B?' . base64_encode($value) . '?=';
    }

    /**
     * Best-effort EHLO/HELO identity from the request host.
     */
    private static function clientHostname(): string
    {
        $host = (string) ($_SERVER['SERVER_NAME'] ?? $_SERVER['HTTP_HOST'] ?? 'localhost');
        $host = preg_replace('/[^a-zA-Z0-9.\-]/', '', explode(':', $host)[0]) ?? 'localhost';
        return $host !== '' ? $host : 'localhost';
    }

    /**
     * Persist dispatch outcome to notification_logs. Swallows all failures so
     * mail transport problems can never break the primary request flow.
     *
     * @return array{status: string, code: int, response: string}
     */
    private static function finish(?string $orgId, string $to, string $subject, string $htmlBody, string $status, int $code, string $response): array
    {
        try {
            self::ensureNotificationLogsTable();
            $resolvedOrg = $orgId !== null && $orgId !== '' ? $orgId : self::resolveDefaultOrgId();
            Database::executeQuery(
                'INSERT INTO notification_logs (id, org_id, channel, recipient, subject, body, status, created_at) VALUES (:id, :org_id, :channel, :recipient, :subject, :body, :status, CURRENT_TIMESTAMP)',
                [
                    'id' => 'mail-' . bin2hex(random_bytes(12)),
                    'org_id' => $resolvedOrg,
                    'channel' => 'email',
                    'recipient' => substr($to, 0, 255),
                    'subject' => substr($subject, 0, 255),
                    'body' => substr($htmlBody, 0, 60000),
                    'status' => substr($status, 0, 16),
                ]
            );
        } catch (\Throwable $e) {
            // Audit persistence must never break the request.
        }

        return ['status' => $status, 'code' => $code, 'response' => $response];
    }

    /**
     * Ensure notification_logs exists (mirrors migration 009; the SQLite
     * bootstrap path may skip numbered migrations, so create idempotently).
     */
    private static function ensureNotificationLogsTable(): void
    {
        if (self::$logsTableReady) {
            return;
        }
        $pdo = Database::getConnection();
        $pdo->exec('CREATE TABLE IF NOT EXISTS notification_logs (
            id VARCHAR(36) PRIMARY KEY,
            org_id VARCHAR(36) NOT NULL,
            channel VARCHAR(16) NOT NULL,
            recipient VARCHAR(255) NOT NULL,
            subject VARCHAR(255),
            body TEXT,
            status VARCHAR(16) NOT NULL DEFAULT \'sent\',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );');
        self::$logsTableReady = true;
    }

    /**
     * Resolve a tenant id for unattributed system mail (first active tenant).
     */
    private static function resolveDefaultOrgId(): string
    {
        try {
            $stmt = Database::executeQuery('SELECT id FROM tenants WHERE is_active = 1 ORDER BY created_at ASC LIMIT 1');
            $id = $stmt->fetchColumn();
            return $id ? (string) $id : 'system';
        } catch (\Throwable $e) {
            return 'system';
        }
    }

    /**
     * Strip HTML to a readable plain-text fallback.
     */
    private static function htmlToText(string $html): string
    {
        $text = preg_replace('/<\s*(script|style)[^>]*>.*?<\s*\/\s*\1\s*>/is', '', $html) ?? $html;
        $text = preg_replace('/<\s*br\s*\/?>/i', "\n", $text) ?? $text;
        $text = preg_replace('/<\s*\/\s*(p|div|h[1-6]|li|tr)\s*>/i', "\n", $text) ?? $text;
        $text = html_entity_decode(strip_tags($text), ENT_QUOTES, 'UTF-8');
        $text = preg_replace("/\n{3,}/", "\n\n", $text) ?? $text;
        return trim($text);
    }

    /**
     * Read configuration value: process env first, then .env file fallback.
     */
    private static function env(string $key, string $default = ''): string
    {
        $value = getenv($key);
        if ($value !== false && $value !== '') {
            return $value;
        }
        $value = $_ENV[$key] ?? $_SERVER[$key] ?? null;
        if (is_string($value) && $value !== '') {
            return $value;
        }
        $dotenv = self::dotenv();
        return $dotenv[$key] ?? $default;
    }

    /**
     * Lazily parse the repository .env file (KEY=VALUE, '#' comments).
     *
     * @return array<string, string>
     */
    private static function dotenv(): array
    {
        if (self::$dotenvCache !== null) {
            return self::$dotenvCache;
        }
        self::$dotenvCache = [];
        $path = dirname(__DIR__, 3) . '/.env';
        if (!is_file($path) || !is_readable($path)) {
            return self::$dotenvCache;
        }
        $lines = @file($path, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
        if ($lines === false) {
            return self::$dotenvCache;
        }
        foreach ($lines as $line) {
            $line = trim($line);
            if ($line === '' || str_starts_with($line, '#') || !str_contains($line, '=')) {
                continue;
            }
            [$k, $v] = explode('=', $line, 2);
            $k = trim($k);
            $v = trim($v);
            if ($v !== '' && (($v[0] === '"' && str_ends_with($v, '"')) || ($v[0] === "'" && str_ends_with($v, "'")))) {
                $v = substr($v, 1, -1);
            }
            if ($k !== '') {
                self::$dotenvCache[$k] = $v;
            }
        }
        return self::$dotenvCache;
    }
}
