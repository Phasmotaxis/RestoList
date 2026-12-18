-- Migration 014: Editorial Daylight hospitality operations schema
-- Cross-driver compatible additions for platform settings, table status lifecycle,
-- venue display metadata, menu categories, and multi-venue admin access.

CREATE TABLE IF NOT EXISTS platform_settings (
    setting_key VARCHAR(64) PRIMARY KEY,
    setting_value VARCHAR(255) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE dining_tables ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'available';
ALTER TABLE dining_tables ADD COLUMN status_changed_at DATETIME NULL;
ALTER TABLE dining_tables ADD COLUMN current_reservation_id VARCHAR(36) NULL;

ALTER TABLE tenants ADD COLUMN cuisine VARCHAR(64) NULL;
ALTER TABLE tenants ADD COLUMN location VARCHAR(160) NULL;
ALTER TABLE tenants ADD COLUMN phone VARCHAR(32) NULL;
ALTER TABLE tenants ADD COLUMN operating_hours VARCHAR(128) NULL;
ALTER TABLE tenants ADD COLUMN parking VARCHAR(128) NULL;
ALTER TABLE tenants ADD COLUMN price_tier INTEGER NOT NULL DEFAULT 2;

ALTER TABLE menu_items ADD COLUMN category VARCHAR(64) NULL;

CREATE TABLE IF NOT EXISTS admin_venues (
    user_id VARCHAR(36) NOT NULL,
    org_id VARCHAR(36) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, org_id)
);

INSERT INTO platform_settings (setting_key, setting_value)
SELECT 'advance_booking_days', '30'
WHERE NOT EXISTS (SELECT 1 FROM platform_settings WHERE setting_key = 'advance_booking_days');

INSERT INTO platform_settings (setting_key, setting_value)
SELECT 'cancellation_cutoff_hours', '2'
WHERE NOT EXISTS (SELECT 1 FROM platform_settings WHERE setting_key = 'cancellation_cutoff_hours');

INSERT INTO platform_settings (setting_key, setting_value)
SELECT 'auto_confirm', '0'
WHERE NOT EXISTS (SELECT 1 FROM platform_settings WHERE setting_key = 'auto_confirm');

INSERT INTO platform_settings (setting_key, setting_value)
SELECT 'maintenance_mode', '0'
WHERE NOT EXISTS (SELECT 1 FROM platform_settings WHERE setting_key = 'maintenance_mode');
