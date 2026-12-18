#!/usr/bin/env bash
# ==============================================================================
# Panlasang Pinoy: XAMPP Distribution Packaging Script
# Packages application source, SQL bootstrap schema, and runtime config
# into a production-ready, air-gapped zip file for Apache/MySQL (XAMPP).
# ==============================================================================

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
DIST_DIR="${REPO_ROOT}/dist"
STAGE_DIR="${REPO_ROOT}/dev/tmp/xampp-build"
ZIP_TARGET="${DIST_DIR}/dcit24-resto-erp-xampp.zip"
SQL_SOURCE="${REPO_ROOT}/database/dcit24_resto_erp.sql"

echo "[INFO] === Starting Panlasang Pinoy XAMPP Packaging ==="

# 1. Ensure target directories
mkdir -p "${DIST_DIR}" "${STAGE_DIR}"
rm -rf "${STAGE_DIR:?}"
mkdir -p "${STAGE_DIR}"

# 2. Verify the canonical SQL export exists and carries schema plus sample records
if [[ ! -s "${SQL_SOURCE}" ]]; then
    echo "[ERROR] Canonical SQL export not found: ${SQL_SOURCE}" >&2
    exit 1
fi
if ! grep -q 'CREATE TABLE' "${SQL_SOURCE}" || ! grep -q '^INSERT INTO' "${SQL_SOURCE}"; then
    echo "[ERROR] ${SQL_SOURCE} must contain both CREATE TABLE schema and INSERT sample records." >&2
    exit 1
fi

# 3. Copy application files to staging directory
echo "[INFO] Staging application source and assets..."
mkdir -p "${STAGE_DIR}/app" "${STAGE_DIR}/public" "${STAGE_DIR}/storage" "${STAGE_DIR}/database" "${STAGE_DIR}/mail/templates"

cp -R "${REPO_ROOT}/src/app/"* "${STAGE_DIR}/app/"
cp -R "${REPO_ROOT}/src/public/"* "${STAGE_DIR}/public/"
cp "${REPO_ROOT}/src/public/.htaccess" "${STAGE_DIR}/public/.htaccess"
cp "${REPO_ROOT}/.htaccess" "${STAGE_DIR}/.htaccess"
cp -R "${REPO_ROOT}/mail/templates/"* "${STAGE_DIR}/mail/templates/"
cp "${REPO_ROOT}/README.md" "${STAGE_DIR}/README.md"
cp "${SQL_SOURCE}" "${STAGE_DIR}/database/dcit24_resto_erp.sql"

# 4. Generate XAMPP-ready .env configuration
cat << 'EOF' > "${STAGE_DIR}/.env"
# Panlasang Pinoy - XAMPP Configuration
APP_ENV=production
APP_DEBUG=false
APP_URL=http://localhost/dcit24-resto-erp/public

DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=eims_db
DB_USER=root
DB_PASS=
DB_SQLITE_PATH=storage/fallback.sqlite

# Outbound email (optional): set MAIL_DRIVER=log to keep mail in
# notification_logs without SMTP, or configure Gmail SMTP below.
MAIL_DRIVER=log
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_ENCRYPTION=tls
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_FROM_ADDRESS=
SMTP_FROM_NAME="Panlasang Pinoy Reservations"
EOF

cp "${STAGE_DIR}/.env" "${STAGE_DIR}/.env.example"

# 5. Create XAMPP Setup Runbook
cat << 'EOF' > "${STAGE_DIR}/README-XAMPP.txt"
================================================================================
DCIT24 Multi-Tenant Restaurant ERP & Reservation Platform - XAMPP Setup
================================================================================

PREREQUISITES:
1. XAMPP (or WAMP/LAMP) with PHP 8.2/8.3 (pdo_mysql, pdo_sqlite enabled) and MySQL/MariaDB running.
2. Apache mod_rewrite and mod_headers enabled (enabled by default in XAMPP).

INSTALLATION INSTRUCTIONS:
1. Extract this zip archive into your XAMPP htdocs folder:
   - Windows: C:\xampp\htdocs\dcit24-resto-erp
   - Linux:   /opt/lampp/htdocs/dcit24-resto-erp

2. Open phpMyAdmin (http://localhost/phpmyadmin/):
   - Create a new database named: eims_db
   - Collation: utf8mb4_unicode_ci
   - Select eims_db, open the Import tab, and upload: database/dcit24_resto_erp.sql
   - The export creates 25 tables with 28 foreign keys and inserts the sample records
     (8 venues, 48 menu items, 8 users, 32 reservations). No separate seeder is needed.

3. Review configuration in .env:
   - DB_HOST=127.0.0.1
   - DB_PORT=3306
   - DB_NAME=eims_db
   - DB_USER=root
   - DB_PASS= (leave empty if default XAMPP root without password)

4. Access the application in your browser:
   - http://localhost/dcit24-resto-erp/public/
   - http://localhost/dcit24-resto-erp/ also works through the root .htaccess rewrite.

DEFAULT DEMO CREDENTIALS (8 accounts, all password DemoPass!2026):
- SuperAdmin:   superadmin@panlasangpinoy.ph / DemoPass!2026
- Admin:        admin@panlasangpinoy.ph / DemoPass!2026
- FrontOfHouse: foh@panlasangpinoy.ph / DemoPass!2026
- Kitchen:      kitchen@panlasangpinoy.ph / DemoPass!2026
- Ops Admin:    ops@panlasangpinoy.ph / DemoPass!2026
- Diners:       diner1@example.com, diner2@example.com, diner3@example.com / DemoPass!2026
================================================================================
EOF

# 6. Build zip archive
echo "[INFO] Creating zip archive at ${ZIP_TARGET}..."
rm -f "${ZIP_TARGET}"
(cd "${STAGE_DIR}" && zip -qr "${ZIP_TARGET}" .)

# 7. Verify zip package
if [[ -f "${ZIP_TARGET}" ]]; then
    ZIP_SIZE=$(ls -lh "${ZIP_TARGET}" | awk '{print $5}')
    echo "[SUCCESS] Packaged ${ZIP_TARGET} (${ZIP_SIZE})"
    unzip -t "${ZIP_TARGET}" > /dev/null
    echo "[SUCCESS] Archive integrity verified (exit 0)."
else
    echo "[ERROR] Failed to create ${ZIP_TARGET}" >&2
    exit 1
fi

# 8. Clean up staging directory
rm -rf "${STAGE_DIR}"
echo "[SUCCESS] Packaging complete."
