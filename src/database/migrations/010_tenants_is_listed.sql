-- Migration 010: Tenant marketplace listing flag
-- Adds tenants.is_listed so operators can hide a tenant from the public
-- discovery marketplace without deactivating the tenant itself.
-- Existing rows default to listed (1); public queries also tolerate NULL.
--
-- Idempotent on MySQL via information_schema check (MySQL has no
-- ADD COLUMN IF NOT EXISTS). On SQLite the statements below are skipped by
-- the runner; fresh SQLite schemas get the column from
-- src/database/dcit24_resto_erp.sql and existing files are ALTERed once.
SET @eims_col_exists := (
    SELECT COUNT(*)
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = 'tenants'
      AND COLUMN_NAME = 'is_listed'
);
SET @eims_ddl := IF(
    @eims_col_exists = 0,
    'ALTER TABLE tenants ADD COLUMN is_listed TINYINT(1) NOT NULL DEFAULT 1 AFTER is_active',
    'SELECT 1'
);
PREPARE eims_stmt FROM @eims_ddl;
EXECUTE eims_stmt;
DEALLOCATE PREPARE eims_stmt;
