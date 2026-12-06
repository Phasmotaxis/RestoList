<?php

declare(strict_types=1);

/**
 * EIMS Concurrency Stress Test — parallel reservation slot contention.
 *
 * Spawns N worker processes (default 8, pcntl_fork) that all attempt to allocate
 * the SAME dining table for the SAME 15-minute-discretized slot window against a
 * fresh database. Exactly one allocation must succeed; all others must fail
 * cleanly (double-booking / slot-conflict / busy errors, never partial writes).
 * The winner is then cancelled and a retry must succeed, proving slot release.
 *
 * Start barrier: workers block on flock(LOCK_SH) of a shared barrier file; the
 * parent holds LOCK_EX and releases it once, releasing all workers simultaneously.
 * No sleep-based races: correctness does not depend on timing.
 *
 * Usage:
 *   php dev/tests/test_concurrency.php [--driver=sqlite|mysql] [--workers=N]
 *
 * Drivers:
 *   sqlite (default): fresh file DB at /dev/shm/conc_<pid>.sqlite — always runs.
 *   mysql:            uses DB_HOST/DB_PORT/DB_NAME/DB_USER/DB_PASS env vars
 *                     (defaults match docker-compose: 127.0.0.1:3306 eims_db).
 *                     Exits 2 with a clear message when MySQL is unreachable.
 *
 * Exit codes: 0 = exactly-one-winner + clean retry; 1 = assertion failure; 2 = driver unavailable.
 */

error_reporting(E_ALL);
ini_set('display_errors', '1');

$opts = getopt('', ['driver:', 'workers:']);
$driver = strtolower((string) ($opts['driver'] ?? 'sqlite'));
$workers = max(2, (int) ($opts['workers'] ?? 8));

$root = dirname(__DIR__, 2);
$srcDir = is_dir($root . '/src/app') ? $root . '/src' : (is_dir('/var/www/html/app') ? '/var/www/html' : $root . '/src');

// ---------------------------------------------------------------------------
// Environment + autoload (worker processes re-resolve these after fork)
// ---------------------------------------------------------------------------
if ($driver === 'mysql') {
    putenv('DB_CONNECTION=mysql');
    putenv('DB_HOST=' . (getenv('DB_HOST') ?: '127.0.0.1'));
    putenv('DB_PORT=' . (getenv('DB_PORT') ?: '3306'));
    putenv('DB_NAME=' . (getenv('DB_NAME') ?: 'eims_db'));
    putenv('DB_USER=' . (getenv('DB_USER') ?: 'root'));
    putenv('DB_PASS=' . (getenv('DB_PASS') ?: ''));
} else {
    $dbPath = (is_dir('/dev/shm') ? '/dev/shm' : sys_get_temp_dir()) . '/conc_' . getmypid() . '.sqlite';
    @unlink($dbPath);
    putenv('DB_CONNECTION=sqlite');
    putenv('DB_SQLITE_PATH=' . $dbPath);
    $_ENV['DB_SQLITE_PATH'] = $dbPath;
}

require_once $srcDir . '/app/Core/Config.php';
require_once $srcDir . '/app/Core/Database.php';
require_once $srcDir . '/app/Services/TableAllocator.php';

use App\Core\Database;
use App\Services\TableAllocator;

$failures = 0;
function check(bool $cond, string $label): void
{
    global $failures;
    if ($cond) {
        echo "  [PASS] {$label}\n";
    } else {
        $failures++;
        echo "  [FAIL] {$label}\n";
    }
}

// ---------------------------------------------------------------------------
// Parent: connect, verify driver, seed contention fixture
// ---------------------------------------------------------------------------
Database::resetConnection();
try {
    $pdo = Database::getConnection();
    $pdo->query('SELECT 1');
} catch (Throwable $e) {
    fwrite(STDERR, "[SKIP] Driver '{$driver}' unreachable: " . $e->getMessage() . "\n");
    exit(2);
}

$actualDriver = Database::getDriverName();
if ($driver === 'mysql' && $actualDriver !== 'mysql') {
    fwrite(STDERR, "[SKIP] Requested mysql but connection fell back to '{$actualDriver}'.\n");
    exit(2);
}

$orgId = 'conc-org-001';
$zoneId = 'conc-zone-1';
$tableId = 'conc-tbl-1';
$startAt = '2027-06-15 18:00:00';
$endAt = '2027-06-15 19:00:00';

$ins = $actualDriver === 'sqlite' ? 'INSERT OR IGNORE' : 'INSERT IGNORE';
try {
    $pdo->exec("{$ins} INTO tenants (id, name, subdomain, is_active) VALUES ('{$orgId}', 'Concurrency Org', 'conc-org', 1)");
    $pdo->exec("{$ins} INTO dining_zones (id, org_id, name, capacity) VALUES ('{$zoneId}', '{$orgId}', 'Pit', 60)");
    $pdo->exec("{$ins} INTO dining_tables (id, org_id, zone_id, label, capacity) VALUES ('{$tableId}', '{$orgId}', '{$zoneId}', 'C1', 4)");
} catch (Throwable $e) {
    fwrite(STDERR, "[SKIP] Driver '{$driver}' schema incomplete for concurrency fixture: " . $e->getMessage() . "\n");
    fwrite(STDERR, "[INFO] Run 'just migrate' against the target database, or use --driver=sqlite.\n");
    exit(2);
}

// Detach the parent's DB handle before forking: children must never inherit
// (and later destroy) the parent's connection — a child's PDO destructor would
// close the shared socket/fd and corrupt the parent's subsequent queries.
unset($pdo);
Database::resetConnection();

echo "[INFO] Concurrency stress: driver={$actualDriver} workers={$workers} table={$tableId} window={$startAt}..{$endAt}\n";

// ---------------------------------------------------------------------------
// Fork N workers behind a flock start barrier
// ---------------------------------------------------------------------------
$tmpDir = is_dir('/dev/shm') ? '/dev/shm' : sys_get_temp_dir();
$barrierPath = $tmpDir . '/conc_barrier_' . getmypid() . '.lock';
$resultDir = $tmpDir . '/conc_results_' . getmypid();
@mkdir($resultDir, 0777, true);

$barrier = fopen($barrierPath, 'c');
if ($barrier === false || !flock($barrier, LOCK_EX)) {
    fwrite(STDERR, "[FAIL] Could not establish start barrier.\n");
    exit(1);
}

$childPids = [];
for ($i = 0; $i < $workers; $i++) {
    $pid = pcntl_fork();
    if ($pid === -1) {
        fwrite(STDERR, "[FAIL] pcntl_fork failed at worker {$i}.\n");
        exit(1);
    }
    if ($pid === 0) {
        // ---- CHILD ----
        try {
            // Drop the inherited barrier fd: it shares the parent's locked open
            // file description, which would keep LOCK_EX held forever.
            if (isset($barrier) && is_resource($barrier)) {
                fclose($barrier);
            }
            // Fresh connection: never reuse the parent's inherited PDO handle.
            Database::resetConnection();
            $childPdo = Database::getConnection();
            $childPdo->query('SELECT 1');

            // Start barrier: block until parent releases the exclusive lock.
            $bar = fopen($barrierPath, 'r');
            if ($bar !== false) {
                flock($bar, LOCK_SH);
                fclose($bar);
            }

            $resId = TableAllocator::allocateReservation(
                $orgId,
                [$tableId],
                $startAt,
                $endAt,
                2,
                null,
                'concurrency-worker'
            );
            file_put_contents($resultDir . "/res_{$i}.txt", 'OK ' . $resId . "\n");
        } catch (Throwable $e) {
            file_put_contents($resultDir . "/res_{$i}.txt", 'FAIL ' . get_class($e) . ': ' . $e->getMessage() . "\n");
        }
        exit(0);
    }
    $childPids[] = $pid;
}

// Release barrier: every blocked worker proceeds simultaneously.
flock($barrier, LOCK_UN);
fclose($barrier);

$statuses = [];
foreach ($childPids as $pid) {
    pcntl_waitpid($pid, $status);
    $statuses[$pid] = pcntl_wexitstatus($status);
}
@unlink($barrierPath);

// ---------------------------------------------------------------------------
// Collect worker results
// ---------------------------------------------------------------------------
$wins = [];
$losses = [];
for ($i = 0; $i < $workers; $i++) {
    $file = $resultDir . "/res_{$i}.txt";
    $line = is_file($file) ? trim((string) file_get_contents($file)) : 'MISSING';
    @unlink($file);
    if (str_starts_with($line, 'OK ')) {
        $wins[] = substr($line, 3);
    } else {
        $losses[] = $line;
    }
}
@rmdir($resultDir);

echo "  Workers reporting OK: " . count($wins) . " / {$workers}\n";
foreach ($losses as $idx => $msg) {
    echo "  [LOSS {$idx}] " . substr($msg, 0, 140) . "\n";
}

check(count($wins) === 1, 'Exactly one worker wins the slot race');
check(count($losses) === $workers - 1, 'All remaining workers fail cleanly');
foreach ($losses as $msg) {
    check($msg !== 'MISSING' && !str_starts_with($msg, 'OK '), 'Every loser recorded a clean failure (no crashes/missing output)');
}

// ---------------------------------------------------------------------------
// Cancel the winner and prove a retry succeeds (slot release)
// ---------------------------------------------------------------------------
$pdo = Database::getConnection();
if (count($wins) === 1) {
    TableAllocator::cancelReservation($wins[0]);
    try {
        $retryId = TableAllocator::allocateReservation($orgId, [$tableId], $startAt, $endAt, 2, null, 'concurrency-retry');
        check(strlen($retryId) === 36, 'Retry allocation succeeds after winner cancellation');
        TableAllocator::cancelReservation($retryId);
    } catch (Throwable $e) {
        check(false, 'Retry allocation succeeds after winner cancellation (' . $e->getMessage() . ')');
    }
} else {
    check(false, 'Retry allocation succeeds after winner cancellation (no winner to cancel)');
}

// Cleanup contention fixture so reruns are deterministic.
try {
    $pdo->exec("DELETE FROM reservation_slots WHERE org_id = '{$orgId}'");
    $pdo->exec("DELETE FROM reservation_tables WHERE reservation_id IN (SELECT id FROM reservations WHERE org_id = '{$orgId}')");
    $pdo->exec("DELETE FROM reservations WHERE org_id = '{$orgId}'");
    $pdo->exec("DELETE FROM dining_tables WHERE org_id = '{$orgId}'");
    $pdo->exec("DELETE FROM dining_zones WHERE org_id = '{$orgId}'");
    $pdo->exec("DELETE FROM tenants WHERE id = '{$orgId}'");
} catch (Throwable $e) {
    // Cleanup is best-effort; fresh sqlite files make it moot.
}

if ($driver === 'sqlite' && isset($dbPath)) {
    @unlink($dbPath);
}

echo "\n================================================================================\n";
if ($failures === 0) {
    echo "[SUCCESS] Concurrency stress passed: 1 winner, " . ($workers - 1) . " clean losers, retry OK (exit 0).\n";
    exit(0);
}
echo "[FAILURE] {$failures} concurrency assertion(s) failed (exit 1).\n";
exit(1);
