#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${MYSQL_DATABASE:-eims_db}"
SEED_DIR="${EIMS_SEED_DIR:-/seed}"

export MYSQL_PWD="${MYSQL_ROOT_PASSWORD:-}"

run_sql() {
    mysql --protocol=socket -uroot "${DB_NAME}" --force < "$1"
}

for sql_file in \
    "${SEED_DIR}/dcit24_resto_erp.sql" \
    "${SEED_DIR}"/migrations/*.sql \
    "${SEED_DIR}"/seeds/*.sql
do
    if [ -f "${sql_file}" ]; then
        echo "[panlasang-init] applying ${sql_file}"
        run_sql "${sql_file}"
    fi
done

echo "[panlasang-init] database bootstrap complete"
