-- Migration 011: Guest booking email on reservations
-- Stores the booking contact email on reservations so diner-private portals
-- (deposit balance, loyalty points) can authorize guest callers holding the
-- booking manage token without exposing arbitrary customer ledgers.
-- Existing rows stay NULL; the token check also matches via the linked
-- users account for reservations created by authenticated customers.
--
-- Idempotent on MySQL via information_schema check (MySQL has no
-- ADD COLUMN IF NOT EXISTS). On SQLite the statements below are skipped by
-- the runner; fresh SQLite schemas get the column from
-- src/database/dcit24_resto_erp.sql and existing files are ALTERed once.
SET @eims_col_exists := (
    SELECT COUNT(*)
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = 'reservations'
      AND COLUMN_NAME = 'customer_email'
);
SET @eims_ddl := IF(
    @eims_col_exists = 0,
    'ALTER TABLE reservations ADD COLUMN customer_email VARCHAR(255) NULL AFTER customer_id',
    'SELECT 1'
);
PREPARE eims_stmt FROM @eims_ddl;
EXECUTE eims_stmt;
DEALLOCATE PREPARE eims_stmt;
