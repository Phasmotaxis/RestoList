-- Migration 009: Login Attempts & Notification Logs
-- login_attempts mirrors LoginThrottle::ensureTable() schema (dual-driver via MySQL version comment).
CREATE TABLE IF NOT EXISTS login_attempts (
    id INTEGER PRIMARY KEY /*!40101 AUTO_INCREMENT */,
    scope VARCHAR(8) NOT NULL,
    subject VARCHAR(255) NOT NULL,
    attempted_at INT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_login_attempts_lookup ON login_attempts(scope, subject, attempted_at);

CREATE TABLE IF NOT EXISTS notification_logs (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    channel VARCHAR(16) NOT NULL,
    recipient VARCHAR(255) NOT NULL,
    subject VARCHAR(255),
    body TEXT,
    status VARCHAR(16) NOT NULL DEFAULT 'sent',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_notification_logs_org_created ON notification_logs(org_id, created_at);
