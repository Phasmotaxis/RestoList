<?php

declare(strict_types=1);

namespace App\Core;

require_once __DIR__ . '/SafePDO.php';

use PDO;
use PDOException;

/**
 * Dual-Driver Database Connection Manager
 *
 * Implements primary MySQL connection with dynamic runtime failover
 * to SQLite3 for air-gapped, offline, or container-chaos environments.
 */
class Database
{
    private static ?PDO $pdo = null;
    private static bool $isFallback = false;

    /** Write-through SQLite replica (hot standby) of the MySQL primary. */
    private static ?PDO $replica = null;
    private static int $replicaWrites = 0;
    private static int $replicaFailures = 0;
    private static bool $replicaFailed = false;

    /**
     * Retrieve primary MySQL connection or initialize SQLite3 fallback.
     *
     * Establishes persistent PDO connection to primary MySQL database using environment configuration.
     * On MySQL failure (network timeout, auth error, unavailable host), automatically initializes
     * SQLite3 fallback and sets DB_FALLBACK_ACTIVE=true for runtime awareness.
     *
     * @return PDO Configured PDO instance (MySQL primary or SQLite3 fallback) with ERRMODE_EXCEPTION,
     *         FETCH_ASSOC, and EMULATE_PREPARES disabled for security and consistency.
     *
     * @throws PDOException If both MySQL and SQLite3 connections fail catastrophically.
     *
     * @see Database::initializeSqliteFallback() SQLite3 initialization path.
     */
    public static function getConnection(): PDO
    {
        if (self::$pdo !== null) {
            return self::$pdo;
        }

        $connection = getenv('DB_CONNECTION') ?: 'mysql';

        if ($connection === 'mysql') {
            try {
                $host = getenv('DB_HOST') ?: '127.0.0.1';
                $port = getenv('DB_PORT') ?: '3306';
                $dbname = getenv('DB_NAME') ?: 'eims_db';
                $user = getenv('DB_USER') ?: 'root';
                $pass = getenv('DB_PASS') ?: '';

                $dsn = "mysql:host={$host};port={$port};dbname={$dbname};charset=utf8mb4";
                self::$pdo = new SafePDO($dsn, $user, $pass, [
                    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                    PDO::ATTR_EMULATE_PREPARES => false,
                    PDO::ATTR_TIMEOUT => 2,
                    PDO::ATTR_STATEMENT_CLASS => [SafePDOStatement::class],
                ]);

                self::$isFallback = false;
                putenv('DB_FALLBACK_ACTIVE=false');
                $_ENV['DB_FALLBACK_ACTIVE'] = 'false';
                return self::$pdo;
            } catch (PDOException $e) {
                error_log('[ALERT] Primary MySQL connection failed: ' . $e->getMessage() . '. Initializing resilient SQLite3 fallback.');
                return self::initializeSqliteFallback();
            }
        }

        return self::initializeSqliteFallback();
    }

    /**
     * Initialize SQLite3 fallback database for air-gapped or chaos-tested environments.
     *
     * Creates and configures SQLite3 database at DB_SQLITE_PATH (default: /var/www/html/storage/fallback.sqlite),
     * with automatic fallback to system temp directory if primary path is unavailable.
     * Bootstraps schema with tenants, roles, permissions, users, and audit_logs tables.
     * Sets DB_FALLBACK_ACTIVE=true for runtime awareness of degraded mode.
     *
     * @return PDO Configured SQLite3 PDO instance with ERRMODE_EXCEPTION and FETCH_ASSOC.
     *
     * @throws PDOException If both primary and temp path SQLite3 connections fail.
     *
     * @see Database::bootstrapSqliteSchema() Schema initialization and seeding.
     */
    public static function initializeSqliteFallback(): PDO
    {
        $sqlitePath = getenv('DB_SQLITE_PATH') ?: '/var/www/html/storage/fallback.sqlite';
        $dir = dirname($sqlitePath);
        if (!is_dir($dir)) {
            @mkdir($dir, 0777, true);
        }

        try {
            self::$pdo = new SafePDO("sqlite:{$sqlitePath}", null, null, [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_STATEMENT_CLASS => [SafePDOStatement::class],
            ]);
        } catch (\PDOException $e) {
            $tempPath = sys_get_temp_dir() . '/fallback.sqlite';
            self::$pdo = new SafePDO("sqlite:{$tempPath}", null, null, [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_STATEMENT_CLASS => [SafePDOStatement::class],
            ]);
        }

        self::$isFallback = true;
        putenv('DB_FALLBACK_ACTIVE=true');
        $_ENV['DB_FALLBACK_ACTIVE'] = 'true';

        self::bootstrapSqliteSchema(self::$pdo);

        return self::$pdo;
    }

    /**
     * Lazily initialize the SQLite write-through replica of the MySQL primary.
     *
     * The replica lives at DB_SQLITE_PATH — the same file the failover path
     * uses — so a MySQL outage promotes an already-populated database instead
     * of an empty schema shell. Schema is bootstrapped WITH the seed dataset
     * (REPLACE INTO statements are idempotent) so the replica mirrors the
     * primary's baseline state. Disabled when DB_REPLICA_ENABLED=false, when
     * the active driver is already SQLite, or after a fatal replica error.
     *
     * @return PDO|null Configured replica PDO, or null when mirroring is off.
     */
    private static function getReplica(): ?PDO
    {
        if (self::$replica !== null || self::$replicaFailed) {
            return self::$replica;
        }
        if (self::$isFallback || (getenv('DB_REPLICA_ENABLED') ?: 'true') === 'false') {
            return null;
        }

        $sqlitePath = getenv('DB_SQLITE_PATH') ?: '/var/www/html/storage/fallback.sqlite';
        $dir = dirname($sqlitePath);
        if (!is_dir($dir)) {
            @mkdir($dir, 0777, true);
        }

        try {
            $replica = new SafePDO("sqlite:{$sqlitePath}", null, null, [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_STATEMENT_CLASS => [SafePDOStatement::class],
            ]);
            $replica->isMirrorReplica = true;
            $freshSchema = self::bootstrapSqliteSchema($replica, true);
            self::$replica = $replica;
            if ($freshSchema && self::$pdo !== null) {
                // Snapshot the primary into the replica once so dual-write
                // replication starts from a consistent baseline. FK enforcement
                // is suspended for the bulk load because SHOW TABLES order does
                // not guarantee parents land before children.
                try {
                    $replica->exec('PRAGMA foreign_keys = OFF');
                    self::syncReplicaFromPrimary($replica);
                    $replica->exec('PRAGMA foreign_keys = ON');
                } catch (\Throwable $e) {
                    error_log('[REPLICA] initial snapshot sync failed: ' . $e->getMessage());
                }
            }
        } catch (\Throwable $e) {
            self::$replicaFailed = true;
            error_log('[REPLICA] SQLite replica initialization failed: ' . $e->getMessage());
        }

        return self::$replica;
    }

    /**
     * Mirror a successful primary write to the SQLite replica (best-effort).
     *
     * Invoked by SafePDO/SafePDOStatement after a write statement commits on
     * the MySQL primary. Only INSERT/UPDATE/DELETE/REPLACE/DDL statements are
     * mirrored; reads, transaction control, and PRAGMA statements are skipped.
     * MySQL-specific functions are translated to SQLite equivalents. Mirror
     * failures are logged and counted but never propagate — the primary write
     * is already durable, so replication lag is preferable to request failure.
     *
     * @param string $sql SQL exactly as executed on the primary.
     * @param array|null $params Bound parameter map, or null for parameterless calls.
     *
     * @return void
     */
    public static function replicateWrite(string $sql, ?array $params): void
    {
        $replica = self::getReplica();
        if ($replica === null || !self::isWriteStatement($sql)) {
            return;
        }

        try {
            $stmt = $replica->prepare(self::toSqliteDialect($sql));
            $stmt->execute($params ?? []);
            self::$replicaWrites++;
        } catch (\Throwable $e) {
            self::$replicaFailures++;
            error_log('[REPLICA] mirror failed (' . self::$replicaFailures . ' total): ' . $e->getMessage()
                . ' | SQL: ' . substr(preg_replace('/\s+/', ' ', $sql) ?? $sql, 0, 200));
        }
    }

    /**
     * Whether a statement mutates state and therefore needs mirroring.
     */
    private static function isWriteStatement(string $sql): bool
    {
        return (bool) preg_match(
            '/^\s*(INSERT|UPDATE|DELETE|REPLACE|CREATE|ALTER|DROP)\b/i',
            $sql
        );
    }

    /**
     * Translate common MySQL idioms in a write statement to SQLite dialect.
     */
    private static function toSqliteDialect(string $sql): string
    {
        $sql = preg_replace('/\bINSERT\s+IGNORE\s+INTO\b/i', 'INSERT OR IGNORE INTO', $sql) ?? $sql;
        // Mirror inserts as REPLACE so a row already landed via the initial
        // snapshot (or a prior mirror) converges instead of erroring on the
        // unique constraint — the primary remains the source of truth.
        $sql = preg_replace('/^\s*INSERT\s+INTO\b/i', 'INSERT OR REPLACE INTO', $sql, 1) ?? $sql;
        $sql = str_ireplace('UTC_TIMESTAMP()', "datetime('now')", $sql);
        $sql = preg_replace('/\bNOW\(\)/i', "datetime('now')", $sql) ?? $sql;
        $sql = preg_replace('/\bCURDATE\(\)/i', "date('now')", $sql) ?? $sql;
        $sql = str_ireplace('LAST_INSERT_ID()', 'last_insert_rowid()', $sql);
        return $sql;
    }

    /**
     * Replica health counters for diagnostics and the chaos runbook.
     *
     * @return array{enabled: bool, driver: string|null, writes: int, failures: int}
     */
    public static function getReplicaStats(): array
    {
        return [
            'enabled' => self::getReplica() !== null,
            'driver' => self::$replica === null ? null : 'sqlite',
            'writes' => self::$replicaWrites,
            'failures' => self::$replicaFailures,
        ];
    }

    /**
     * Bootstrap SQLite3 schema with idempotent table creation and seed data.
     *
     * Creates PRAGMA foreign_keys constraint tables: tenants (multi-tenant scope), roles (RBAC),
     * permissions (bitwise access control), users (authentication), and audit_logs (append-only
     * activity trail). Seeds baseline roles and permissions; tenants are bootstrapped if not present.
     * Subsequent invocations are safe no-ops (idempotent via IF NOT EXISTS and INSERT OR IGNORE).
     *
     * @param PDO $pdo Initialized SQLite3 PDO connection.
     * @param bool $withSeeds When true, also apply the master schema's seed
     *        dataset (used for the write-through replica so failover promotes
     *        a populated database; REPLACE INTO keeps it idempotent).
     *
     * @return bool True when the schema was freshly created by this call
     *         (callers use this to trigger a one-time primary snapshot sync).
     *
     * @throws PDOException If table creation or constraint violations occur.
     */
    private static function bootstrapSqliteSchema(PDO $pdo, bool $withSeeds = false): bool
    {
        // Idempotent: skip if tenants table already exists from prior invocation.
        $check = $pdo->query("SELECT name FROM sqlite_master WHERE type='table' AND name='tenants'")->fetch();
        if ($check) {
            return false;
        }

        // Enable foreign key constraint enforcement (SQLite3 default is OFF).
        $pdo->exec('PRAGMA foreign_keys = ON;');

        // Check for unified master schema (22 operational tables + seed dataset)
        $masterSchemaCandidates = [
            __DIR__ . '/../../database/dcit24_resto_erp.sql',
            dirname(__DIR__, 3) . '/database/dcit24_resto_erp.sql',
            dirname(__DIR__, 2) . '/database/dcit24_resto_erp.sql',
        ];

        foreach ($masterSchemaCandidates as $schemaPath) {
            if (file_exists($schemaPath)) {
                $sql = file_get_contents($schemaPath);
                if ($sql !== false && $sql !== '') {
                    $cleanSql = preg_replace('/SET\s+FOREIGN_KEY_CHECKS\s*=\s*[01];/i', '', $sql);
                    $cleanSql = str_ireplace('AUTO_INCREMENT', 'AUTOINCREMENT', $cleanSql);
                    // Split DDL from seed dataset so tables are created without seed data pollution in test runs
                    $parts = preg_split('/--\s*=+[\r\n]+--\s*REALISTIC SEED DATASET/i', $cleanSql);
                    $ddl = $parts[0] ?? $cleanSql;
                    $pdo->exec($ddl);
                    // The master schema predates migrations 010-011; apply the
                    // dual-driver migration files so the SQLite schema carries
                    // the same columns as the migrated MySQL primary.
                    self::applySqliteMigrations($pdo);
                    if ($withSeeds && isset($parts[1]) && trim($parts[1]) !== '') {
                        // Seed rows reference parents inserted later in the
                        // same script; suspend FK checks for the bulk load.
                        $pdo->exec('PRAGMA foreign_keys = OFF');
                        self::execSqliteScript($pdo, $parts[1], 'seed dataset');
                        $pdo->exec('PRAGMA foreign_keys = ON');
                    }
                    return true;
                }
            }
        }

        // Fallback baseline schema if master SQL is unreadable
        // Tenants: Multi-tenant isolation boundary. Each restaurant, cafeteria, or commissary is a tenant.
        $pdo->exec('CREATE TABLE IF NOT EXISTS tenants (
            id VARCHAR(36) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            subdomain VARCHAR(64) NOT NULL UNIQUE,
            is_active BOOLEAN NOT NULL DEFAULT 1,
            is_listed BOOLEAN NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );');

        // Roles: RBAC role registry (SuperAdmin, Admin, User).
        $pdo->exec('CREATE TABLE IF NOT EXISTS roles (
            id INT PRIMARY KEY,
            name VARCHAR(64) NOT NULL UNIQUE,
            mask INT NOT NULL UNIQUE,
            description VARCHAR(255)
        );');

        // Permissions: Bitwise permission masks (TENANT_MANAGE, USER_MANAGE, DATA_READ, DATA_WRITE).
        $pdo->exec('CREATE TABLE IF NOT EXISTS permissions (
            id INT PRIMARY KEY,
            name VARCHAR(64) NOT NULL UNIQUE,
            mask INT NOT NULL UNIQUE,
            description VARCHAR(255)
        );');

        // Users: Tenant user accounts with role_mask for permission evaluation.
        $pdo->exec('CREATE TABLE IF NOT EXISTS users (
            id VARCHAR(36) PRIMARY KEY,
            tenant_id VARCHAR(36) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            first_name VARCHAR(128) NOT NULL,
            last_name VARCHAR(128) NOT NULL,
            role_mask INT NOT NULL DEFAULT 4,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
        );');

        // Audit logs: Append-only activity trail for compliance and debugging.
        $pdo->exec('CREATE TABLE IF NOT EXISTS audit_logs (
            id VARCHAR(36) PRIMARY KEY,
            tenant_id VARCHAR(36) NOT NULL,
            user_id VARCHAR(36),
            action VARCHAR(128) NOT NULL,
            entity VARCHAR(64) NOT NULL,
            entity_id VARCHAR(36),
            details TEXT,
            ip_address VARCHAR(45),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
        );');

        // Index for audit log queries filtered by timestamp (recent activity, pagination).
        $pdo->exec('CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);');

        // Seed baseline RBAC roles: SuperAdmin (cross-tenant), Admin (tenant-scoped), User (standard).
        $pdo->exec("INSERT OR IGNORE INTO roles (id, name, mask, description) VALUES
            (1, 'SuperAdmin', 1, 'Full cross-tenant system control'),
            (2, 'Admin', 2, 'Tenant administrator'),
            (3, 'User', 4, 'Standard tenant user');");

        // Seed baseline permissions for CRUD operations on tenant data and configuration.
        $pdo->exec("INSERT OR IGNORE INTO permissions (id, name, mask, description) VALUES
            (1, 'TENANT_MANAGE', 1, 'Manage tenant configuration'),
            (2, 'USER_MANAGE', 2, 'Provision and edit tenant users'),
            (3, 'DATA_READ', 4, 'Read operational tenant data'),
            (4, 'DATA_WRITE', 8, 'Create and update operational tenant data');");

        // Seed baseline tenants: CvSU main campus and College of Education branches.
        $pdo->exec("INSERT OR IGNORE INTO tenants (id, name, subdomain, is_active) VALUES
            ('tenant-cvsu-main-001', 'Cavite State University Main Campus', 'cvsu-main', 1),
            ('tenant-cvsu-educ-002', 'CvSU College of Education', 'cvsu-educ', 1);");

        // SuperAdmin user creation is deferred to src/database/bootstrap_superadmin.php
        // to allow operator-supplied password at deployment time.

        return true;
    }

    /**
     * Apply src/database/migrations/*.sql to a SQLite connection.
     *
     * Migration files are written ANSI-SQL dual-driver (MySQL 8.0 + SQLite 3),
     * but they are not idempotent (plain ALTER TABLE ADD COLUMN), so each
     * statement is executed independently and per-statement failures
     * (duplicate column, table already exists) are tolerated.
     *
     * @param PDO $pdo SQLite connection with the master schema already applied.
     *
     * @return void
     */
    private static function applySqliteMigrations(PDO $pdo): void
    {
        $migrationDir = dirname(__DIR__, 2) . '/database/migrations';
        if (!is_dir($migrationDir)) {
            return;
        }

        $files = glob($migrationDir . '/*.sql') ?: [];
        sort($files);
        foreach ($files as $file) {
            $sql = file_get_contents($file);
            if ($sql === false) {
                continue;
            }
            self::execSqliteScript($pdo, $sql, basename($file));

            // Migrations 010/011 hide their DDL inside MySQL prepared-statement
            // blocks (PREPARE/EXECUTE) so information_schema guards can skip
            // already-applied columns. SQLite has no PREPARE, so the runner
            // skips those statements — recover the literal ALTER/CREATE text
            // and apply it directly (duplicate-column errors are tolerated).
            if (preg_match_all("/'((?:ALTER|CREATE)\s+TABLE[^']+)'/i", $sql, $quoted)) {
                foreach ($quoted[1] as $statement) {
                    $statement = trim((string) preg_replace('/\s+AFTER\s+\w+\s*$/i', '', $statement));
                    try {
                        $pdo->exec($statement);
                    } catch (\Throwable $e) {
                        error_log('[DB] sqlite migration literal skipped (' . basename($file) . '): ' . $e->getMessage());
                    }
                }
            }
        }
    }

    /**
     * Execute a semicolon-separated SQL script on SQLite, statement by statement.
     *
     * Each chunk is anchored at its first SQL keyword so leading comment blocks
     * (including non-'--' annotation lines like '(Parents strictly inserted
     * before children)') cannot produce syntax errors. Per-statement failures
     * are logged and tolerated — migration/seed scripts are not idempotent.
     *
     * @param PDO $pdo SQLite connection.
     * @param string $sql Raw script contents.
     * @param string $context Label used in skip logs (filename or 'seed dataset').
     *
     * @return void
     */
    private static function execSqliteScript(PDO $pdo, string $sql, string $context): void
    {
        foreach (preg_split('/;\s*[\r\n]+/', $sql) ?: [] as $chunk) {
            if (!preg_match('/\b(REPLACE|INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|PRAGMA)\b/i', $chunk, $m, PREG_OFFSET_CAPTURE)) {
                continue;
            }
            $statement = substr($chunk, $m[0][1]);
            $statement = trim((string) preg_replace('/\s*--[^\n]*$/', '', $statement));
            if ($statement === '') {
                continue;
            }
            try {
                $pdo->exec($statement);
            } catch (\Throwable $e) {
                error_log('[DB] sqlite script statement skipped (' . $context . '): ' . $e->getMessage());
            }
        }
    }

    /**
     * One-time snapshot sync: copy every primary table into the fresh replica.
     *
     * Runs only when the replica schema was just created, so steady-state
     * replication is handled by dual-write mirroring instead. Uses
     * INSERT OR REPLACE keyed on each table's primary key; per-table failures
     * are logged and skipped so one incompatible table cannot abort the sync.
     *
     * @param PDO $replica Initialized replica connection (isMirrorReplica=true).
     *
     * @return void
     */
    private static function syncReplicaFromPrimary(PDO $replica): void
    {
        $primary = self::$pdo;
        if ($primary === null) {
            return;
        }

        $tables = $primary->query('SHOW TABLES')->fetchAll(PDO::FETCH_COLUMN) ?: [];
        foreach ($tables as $table) {
            try {
                $table = str_replace('`', '', (string) $table);
                // Intersect primary columns with the replica's actual schema so
                // residual drift (runtime-created columns, missed migrations)
                // degrades to a partial copy instead of a failed statement.
                $replicaColumns = $replica
                    ->query('PRAGMA table_info(`' . $table . '`)')
                    ->fetchAll(PDO::FETCH_COLUMN, 1) ?: [];
                if ($replicaColumns === []) {
                    continue; // Table absent on replica (e.g. runtime-created).
                }
                $replicaColumns = array_flip($replicaColumns);

                $rows = $primary->query('SELECT * FROM `' . $table . '`')->fetchAll(PDO::FETCH_ASSOC);
                if ($rows === []) {
                    continue;
                }
                $columns = [];
                foreach (array_keys($rows[0]) as $col) {
                    if (isset($replicaColumns[$col])) {
                        $columns[] = '`' . str_replace('`', '', $col) . '`';
                    }
                }
                if ($columns === []) {
                    continue;
                }
                $commonCols = array_map(static fn (string $c): string => trim($c, '`'), $columns);
                $placeholders = implode(',', array_fill(0, count($columns), '?'));
                $insert = $replica->prepare(
                    'INSERT OR REPLACE INTO `' . $table . '` ('
                    . implode(',', $columns) . ") VALUES ({$placeholders})"
                );
                foreach ($rows as $row) {
                    $insert->execute(array_map(static fn (string $c) => $row[$c] ?? null, $commonCols));
                }
            } catch (\Throwable $e) {
                error_log('[REPLICA] snapshot sync skipped table ' . $table . ': ' . $e->getMessage());
            }
        }
    }

    /**
     * Query fallback status: true if SQLite3 is active, false if MySQL primary is active.
     *
     * @return bool true if fallback is active, false if primary is in use.
     */
    public static function isFallbackActive(): bool
    {
        return self::$isFallback;
    }

    /**
     * Retrieve active database driver name for runtime diagnostics and UI indication.
     *
     * @return string 'sqlite' (SQLite3 fallback), 'mysql' (MySQL primary), or 'disconnected' (no connection established).
     */
    public static function getDriverName(): string
    {
        if (self::$isFallback) {
            return 'sqlite';
        }
        if (self::$pdo === null) {
            return 'disconnected';
        }
        return self::$pdo->getAttribute(PDO::ATTR_DRIVER_NAME) ?: 'mysql';
    }

    /**
     * Reset connection state (test isolation and chaos recovery).
     *
     * Clears PDO singleton and fallback flag, resets DB_FALLBACK_ACTIVE=false in $_ENV and putenv().
     * Used for test teardown and manual failover recovery scenarios.
     *
     * @return void
     */
    public static function resetConnection(): void
    {
        self::$pdo = null;
        self::$isFallback = false;
        putenv('DB_FALLBACK_ACTIVE=false');
        $_ENV['DB_FALLBACK_ACTIVE'] = 'false';

        if (class_exists(\App\Services\FeatureFlagService::class)) {
            \App\Services\FeatureFlagService::flushAll();
        }
    }

    /**
     * Check whether a column exists on a table (dual-driver: MySQL SHOW COLUMNS / SQLite PRAGMA).
     *
     * Used for forward-compatible schema probes so code can degrade gracefully when a
     * migration has not yet been applied to the active database.
     *
     * @param string $table Table name.
     * @param string $column Column name.
     *
     * @return bool True if the column exists; false on any probe failure.
     */
    public static function columnExists(string $table, string $column): bool
    {
        static $cache = [];
        $key = $table . '.' . $column;
        if (array_key_exists($key, $cache)) {
            return $cache[$key];
        }

        try {
            $pdo = self::getConnection();
            if (self::getDriverName() === 'sqlite') {
                $stmt = $pdo->prepare('PRAGMA table_info(' . $table . ')');
                $stmt->execute();
                foreach ($stmt->fetchAll() as $col) {
                    if (($col['name'] ?? '') === $column) {
                        return $cache[$key] = true;
                    }
                }
                return $cache[$key] = false;
            }

            // SHOW COLUMNS ... LIKE does not accept bound parameters in MySQL;
            // identifiers are whitelisted before literal interpolation.
            if (!preg_match('/^[A-Za-z0-9_]+$/', $table) || !preg_match('/^[A-Za-z0-9_]+$/', $column)) {
                return $cache[$key] = false;
            }
            $stmt = $pdo->prepare(
                'SELECT COUNT(*) AS c FROM information_schema.COLUMNS'
                . ' WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = :tbl AND COLUMN_NAME = :col'
            );
            $stmt->execute([':tbl' => $table, ':col' => $column]);
            $row = $stmt->fetch();
            return $cache[$key] = (int) ($row['c'] ?? 0) > 0;
        } catch (\Throwable $e) {
            return $cache[$key] = false;
        }
    }

    /**
     * Execute parameterized SQL query with automatic parameter binding.
     *
     * Prepares SQL statement and executes with provided parameters using bound placeholders
     * (prevents SQL injection). Returns PDOStatement for result iteration.
     *
     * @param string $sql Parameterized SQL query with :named or ? placeholders.
     * @param array $params Named parameter map (e.g. ['id' => '123', 'status' => 'active']) or indexed array for ? placeholders.
     *
     * @return \PDOStatement Executed statement ready for fetchAll(), fetch(), rowCount(), etc.
     *
     * @throws PDOException If query preparation or execution fails.
     */
    public static function executeQuery(string $sql, array $params = []): \PDOStatement
    {
        $stmt = self::getConnection()->prepare($sql);
        $stmt->execute($params);
        return $stmt;
    }
}
