-- Migration 012: Tenant storefront bio
-- Short Spotify-style tagline edited by the restaurant in /admin/settings and
-- shown to diners on the booking hero and storefront pages.
-- ADD COLUMN is valid in both MySQL 8.0 and SQLite 3.
ALTER TABLE tenants ADD COLUMN bio VARCHAR(280) NULL;
