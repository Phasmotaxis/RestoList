# Subsystem Contract: Relational Database & Offline Persistence


> **Repository hub:** [README.md](../../../../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../../../../README.md#1-documentation-map)).
- **Parent Specification**: [System Architecture](../architecture.md)
- **Active Task Ledger**: [Subsystem Tasks](../../ai/tasks.md)
- **Changelog Tracker**: [Project Changelog](../../../CHANGELOG.md)
- **Target Implementation**: `src/app/Core/Database.php`

---

## 1. Interface Specification
The Database subsystem provides a unified PDO connection abstraction supporting dynamic engine failover from MySQL 8.0 to SQLite3.

```php
namespace App\Core;

use PDO;

interface DatabaseConnectionInterface
{
    public static function getConnection(): PDO;
    public static function isFallbackActive(): bool;
    public static function executeQuery(string $sql, array $params = []): \PDOStatement;
    public static function getReplicaStats(): array;
}
```

## 2. Invariants & Failover Semantics
1. **Primary Engine**: MySQL 8.0 accessed via `PDO_MYSQL` driver using credentials from environment variables (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASS`).
2. **Fallback Engine**: SQLite3 accessed via `PDO_SQLITE` driver pointing to an isolated local file (e.g. `storage/fallback.sqlite`).
3. **Automatic Failover**: If the primary MySQL connection fails with a `\PDOException`, the connection manager must:
   - Log the failure state with diagnostic details.
   - Initialize the SQLite fallback database.
   - Run baseline schema migrations if tables are absent.
   - Set internal status flag `is_fallback = true`.
4. **Statement Execution**: Prepared statements must always be used for parameterized inputs to prevent SQL injection vulnerabilities.
5. **Write-Through Replication**: While the MySQL primary is healthy, every successful write statement (`INSERT`/`UPDATE`/`DELETE`/`REPLACE`/DDL issued via `prepare()->execute()` or `exec()`) is mirrored best-effort to the SQLite replica at `DB_SQLITE_PATH` — the same file the failover path promotes, so an outage serves an already-populated database. Mirroring is performed by `SafePDO`/`SafePDOStatement` after primary commit; replica statements carry `isMirrorReplica` to prevent replication loops. On first replica initialization the schema is bootstrapped (master DDL + dual-driver migrations + seeds) and a one-time `INSERT OR REPLACE` snapshot sync copies every primary table with FK enforcement suspended; column sets are intersected with `PRAGMA table_info` so residual drift degrades to partial copies. MySQL idioms are translated (`INSERT IGNORE`→`INSERT OR IGNORE`, plain `INSERT`→`INSERT OR REPLACE`, `NOW()`/`UTC_TIMESTAMP()`/`CURDATE()`/`LAST_INSERT_ID()`→SQLite equivalents). Mirror failures are logged and counted via `Database::getReplicaStats()` but never propagate — the primary write is already durable. Disable with `DB_REPLICA_ENABLED=false`. Reads, transaction control (`BEGIN`/`COMMIT`/`ROLLBACK`), and `PRAGMA` are never mirrored; statements executed via `bindValue()`+`execute()` without a params array are not mirrored.
6. **Failback Semantics**: Replication is one-directional (MySQL → SQLite). Rows written while the fallback is active remain in the SQLite file and are not automatically merged back into MySQL on recovery; operators reconcile manually if needed.

## 3. Schema Invariants
- Multi-tenancy must be enforced via `tenant_id` foreign keys on tenant-scoped tables.
- Foreign keys must be indexed and enforce referential integrity (`ON DELETE RESTRICT` or `ON DELETE CASCADE` as specified).
