<?php

declare(strict_types=1);

namespace App\Services;

use App\Core\Database;

/**
 * Notification Service: Mocked outbound notification dispatch with persistent audit log.
 *
 * Records customer-facing notifications (booking confirmations, cancellations, waitlist
 * promotions) into the notification_logs table. No real SMS/email gateway is attached in
 * this environment: every dispatch is logged with status 'mocked' so operators can audit
 * what would have been sent. Logging failures are swallowed so notifications never break
 * the primary business flow.
 */
class NotificationService
{
    /**
     * Record a mocked notification dispatch.
     *
     * @param string $orgId Tenant/organization identifier.
     * @param string $channel Delivery channel ('sms' or 'email').
     * @param string $recipient Recipient address (email or phone number).
     * @param string $subject Notification subject/title.
     * @param string $body Notification body text.
     * @param string $status Dispatch status (default 'mocked').
     *
     * @return void
     */
    public static function record(
        string $orgId,
        string $channel,
        string $recipient,
        string $subject,
        string $body,
        string $status = 'mocked'
    ): void {
        try {
            Database::executeQuery(
                'INSERT INTO notification_logs (id, org_id, channel, recipient, subject, body, status, created_at) VALUES (:id, :org_id, :channel, :recipient, :subject, :body, :status, CURRENT_TIMESTAMP)',
                [
                    'id' => bin2hex(random_bytes(18)),
                    'org_id' => $orgId,
                    'channel' => $channel,
                    'recipient' => $recipient,
                    'subject' => $subject,
                    'body' => $body,
                    'status' => $status,
                ]
            );
        } catch (\Throwable $e) {
            // Notification logging must never break the main flow.
        }
    }
}
