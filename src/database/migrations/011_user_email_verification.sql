-- Migration 011: User Email Verification & Guest Booking Email
-- Adds email verification columns to users and guest contact columns to
-- reservations. ADD COLUMN is valid in both MySQL 8.0 and SQLite 3.
ALTER TABLE users ADD COLUMN email_verified_at DATETIME NULL;
ALTER TABLE users ADD COLUMN email_verify_token_hash VARCHAR(64) NULL;

ALTER TABLE reservations ADD COLUMN guest_email VARCHAR(255) NULL;
ALTER TABLE reservations ADD COLUMN guest_email_verified_at DATETIME NULL;
