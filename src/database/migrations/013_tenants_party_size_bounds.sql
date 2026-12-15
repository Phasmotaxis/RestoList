-- Migration 013: Per-tenant party size bounds
-- Restaurants set their own minimum/maximum online party size (e.g. a
-- neighborhood carinderia may cap at 8, a samgyup house may allow 20).
-- Defaults preserve sane marketplace behavior: 1-12 guests.
-- Idempotent on MySQL via information_schema checks (MySQL has no
-- ADD COLUMN IF NOT EXISTS). On SQLite the guarded statements are skipped
-- by the runner; fresh SQLite schemas get the columns from
-- src/database/dcit24_resto_erp.sql and existing files are ALTERed once.
SET @eims_min_exists := (
    SELECT COUNT(*)
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = 'tenants'
      AND COLUMN_NAME = 'min_party_size'
);
SET @eims_ddl := IF(
    @eims_min_exists = 0,
    'ALTER TABLE tenants ADD COLUMN min_party_size TINYINT UNSIGNED NOT NULL DEFAULT 1 AFTER bio',
    'SELECT 1'
);
PREPARE eims_stmt FROM @eims_ddl;
EXECUTE eims_stmt;
DEALLOCATE PREPARE eims_stmt;

SET @eims_max_exists := (
    SELECT COUNT(*)
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = 'tenants'
      AND COLUMN_NAME = 'max_party_size'
);
SET @eims_ddl := IF(
    @eims_max_exists = 0,
    'ALTER TABLE tenants ADD COLUMN max_party_size TINYINT UNSIGNED NOT NULL DEFAULT 12 AFTER min_party_size',
    'SELECT 1'
);
PREPARE eims_stmt FROM @eims_ddl;
EXECUTE eims_stmt;
DEALLOCATE PREPARE eims_stmt;
