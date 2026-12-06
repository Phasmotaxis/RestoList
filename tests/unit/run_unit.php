<?php

declare(strict_types=1);

/**
 * EIMS Unit Test Suite — plain PHP assertions, zero framework.
 *
 * Runs domain services against a dedicated SQLite database file under /dev/shm
 * (DB_CONNECTION=sqlite, DB_SQLITE_PATH=/dev/shm/unit_<pid>.sqlite).
 * Covers: ListQuery allowlists, LoginThrottle counters, Validator rules,
 * Session CSRF roundtrip, FeatureFlagService toggles, TableAllocator slot
 * bucketing, and the three append-only ledger services (Deposit, Loyalty, Stock).
 *
 * Exit code: 0 when every assertion passes, 1 otherwise.
 */

error_reporting(E_ALL);
ini_set('display_errors', '1');

$root = dirname(__DIR__, 2);
$srcDir = $root . '/src';
if (!is_dir($srcDir . '/app')) {
    // Container layout fallback: /var/www/html is the src root.
    $srcDir = is_dir('/var/www/html/app') ? '/var/www/html' : $srcDir;
}

putenv('DB_CONNECTION=sqlite');
$unitDbPath = (is_dir('/dev/shm') ? '/dev/shm' : sys_get_temp_dir()) . '/unit_' . getmypid() . '.sqlite';
@unlink($unitDbPath);
putenv('DB_SQLITE_PATH=' . $unitDbPath);
$_ENV['DB_SQLITE_PATH'] = $unitDbPath;

require_once $srcDir . '/app/Core/Config.php';
require_once $srcDir . '/app/Core/Database.php';
require_once $srcDir . '/app/Core/Session.php';
require_once $srcDir . '/app/Core/ListQuery.php';
require_once $srcDir . '/app/Core/LoginThrottle.php';
require_once $srcDir . '/app/Core/Validator.php';
require_once $srcDir . '/app/Services/FeatureFlagService.php';
require_once $srcDir . '/app/Services/TableAllocator.php';
require_once $srcDir . '/app/Services/DepositLedgerService.php';
require_once $srcDir . '/app/Services/LoyaltyLedgerService.php';
require_once $srcDir . '/app/Services/StockLedgerService.php';

use App\Core\Database;
use App\Core\ListQuery;
use App\Core\LoginThrottle;
use App\Core\Session;
use App\Core\Validator;
use App\Services\DepositLedgerService;
use App\Services\FeatureFlagService;
use App\Services\LoyaltyLedgerService;
use App\Services\StockLedgerService;
use App\Services\TableAllocator;

$assertions = 0;
$failures = 0;

function check(bool $cond, string $label): void
{
    global $assertions, $failures;
    $assertions++;
    if ($cond) {
        echo "  [PASS] {$label}\n";
    } else {
        $failures++;
        echo "  [FAIL] {$label}\n";
    }
}

// ---------------------------------------------------------------------------
// Bootstrap SQLite schema (master DDL only, no seed pollution)
// ---------------------------------------------------------------------------
Database::resetConnection();
$pdo = Database::getConnection();
check(Database::getDriverName() === 'sqlite', 'Unit DB driver is sqlite');

$orgId = 'unit-org-001';
$tenantId = $orgId;
$userId = 'unit-user-001';

$pdo->exec("INSERT OR IGNORE INTO tenants (id, name, subdomain, is_active) VALUES ('{$tenantId}', 'Unit Test Org', 'unit-test', 1)");
$pdo->exec("INSERT OR IGNORE INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask) VALUES ('{$userId}', '{$tenantId}', 'unit@example.com', 'x', 'Unit', 'User', 4)");
$pdo->exec("INSERT OR IGNORE INTO dining_zones (id, org_id, name, capacity) VALUES ('unit-zone-1', '{$orgId}', 'Main', 40)");
$pdo->exec("INSERT OR IGNORE INTO dining_tables (id, org_id, zone_id, label, capacity) VALUES ('unit-tbl-1', '{$orgId}', 'unit-zone-1', 'U1', 4)");
$pdo->exec("INSERT OR IGNORE INTO ingredients (id, org_id, name, unit, on_hand, reorder_level) VALUES ('unit-ing-1', '{$orgId}', 'Flour', 'kg', 10.00, 2.00)");

echo "\n=== ListQuery ===\n";

// Valid sort/dir/role honored.
$_GET = ['q' => '  Anna  ', 'sort' => 'name', 'dir' => 'desc', 'role' => 'admin'];
$r = ListQuery::fromRequest(
    ['name' => ['users.first_name', 'users.last_name'], 'email' => ['users.email']],
    ['admin' => 2, 'user' => 4]
);
check($r['q'] === 'Anna', 'ListQuery trims search term');
check($r['sort'] === 'name' && $r['dir'] === 'DESC', 'ListQuery honors whitelisted sort + DESC dir');
check($r['orderBy'] === 'users.first_name DESC, users.last_name DESC', 'ListQuery builds ORDER BY from whitelisted columns only');
check($r['role'] === 'admin' && $r['roleMask'] === 2, 'ListQuery resolves role mask');
check($r['likePattern'] === '%Anna%', 'ListQuery wraps term in LIKE wildcards');

// Injection attempts fall back to defaults and are LIKE-escaped.
$_GET = ['q' => "x%' OR 1=1 --", 'sort' => 'password; DROP TABLE users', 'dir' => 'sideways', 'role' => 'superuser'];
$r = ListQuery::fromRequest(
    ['name' => ['users.first_name']],
    ['admin' => 2]
);
check($r['sort'] === 'name', 'ListQuery rejects non-whitelisted sort column');
check($r['dir'] === 'ASC', 'ListQuery rejects non-ASC/DESC direction');
check($r['role'] === '' && $r['roleMask'] === null, 'ListQuery rejects non-whitelisted role');
check($r['likePattern'] === "%x!%'!_ OR 1=1 --%" || str_contains($r['likePattern'], '!%') || str_contains($r['likePattern'], '%!'), 'ListQuery escapes LIKE metacharacters');
check(!str_contains($r['orderBy'], 'DROP'), 'ListQuery orderBy contains no user input');
$_GET = [];

echo "\n=== Validator ===\n";

check(Validator::email('admin@example.com') === null, 'Validator::email accepts valid address');
check(Validator::email('') === 'Email is required.', 'Validator::email rejects empty');
check(Validator::email('not-an-email') !== null, 'Validator::email rejects malformed');
check(Validator::email(str_repeat('a', 250) . '@b.co') !== null, 'Validator::email rejects >255 chars');
check(Validator::password('Short1!') !== null, 'Validator::password rejects <12 chars');
check(Validator::password(str_repeat('a', 73)) !== null, 'Validator::password rejects >72 bytes');
check(Validator::password('Correct-Horse-Battery') === null, 'Validator::password accepts 12-72 chars');
check(Validator::subdomain('cvsu-main') === null, 'Validator::subdomain accepts valid slug');
check(Validator::subdomain('Bad_Name') !== null, 'Validator::subdomain rejects underscore');
check(Validator::subdomain('-lead') !== null, 'Validator::subdomain rejects leading hyphen');
check(Validator::name('', 'Tenant') === 'Tenant is required.', 'Validator::name rejects empty');
check(Validator::name(str_repeat('x', 200), 'Name', 128) !== null, 'Validator::name rejects over-length');

echo "\n=== LoginThrottle ===\n";

$throttleIp = '203.0.113.99';
$throttleEmail = 'throttle@example.com';
check(LoginThrottle::isBlocked($throttleIp, $throttleEmail) === false, 'LoginThrottle: fresh IP+email not blocked');
for ($i = 0; $i < LoginThrottle::MAX_FAILURES_PER_EMAIL; $i++) {
    LoginThrottle::recordFailure($throttleIp, $throttleEmail);
}
check(LoginThrottle::isBlocked($throttleIp, $throttleEmail) === true, 'LoginThrottle: blocks after MAX_FAILURES_PER_EMAIL email failures');
check(LoginThrottle::isBlocked($throttleIp, 'bystander@example.com') === false, 'LoginThrottle: same IP under MAX_FAILURES_PER_IP does not block unrelated email');
LoginThrottle::reset($throttleEmail);
check(LoginThrottle::isBlocked($throttleIp, $throttleEmail) === false, 'LoginThrottle: email-scope reset unblocks when IP count still under cap');

// Push the same IP to the per-IP cap using distinct emails (each email stays under its own cap).
for ($i = 0; $i < LoginThrottle::MAX_FAILURES_PER_IP - 5; $i++) {
    LoginThrottle::recordFailure($throttleIp, "ipfill{$i}@example.com");
}
check(LoginThrottle::isBlocked($throttleIp, 'fresh@example.com') === true, 'LoginThrottle: blocks any email once IP hits MAX_FAILURES_PER_IP');

// IP under cap with distinct emails: neither scope trips.
$ip2 = '198.51.100.7';
for ($i = 0; $i < LoginThrottle::MAX_FAILURES_PER_IP - 1; $i++) {
    LoginThrottle::recordFailure($ip2, "under{$i}@example.com");
}
check(LoginThrottle::isBlocked($ip2, 'victim@example.com') === false, 'LoginThrottle: 9 distinct-email IP failures stay unblocked');
check(LoginThrottle::isBlocked($ip2, 'under0@example.com') === false, 'LoginThrottle: single failure per email stays under email cap');

echo "\n=== Session / CSRF ===\n";

$csrf = Session::csrfToken();
check(strlen($csrf) === 64 && ctype_xdigit($csrf), 'Session::csrfToken returns 64-char hex token');
check(Session::csrfToken() === $csrf, 'Session::csrfToken is stable within session');
$field = Session::csrfField();
check(str_contains($field, 'name="_csrf"') && str_contains($field, $csrf), 'Session::csrfField embeds token in hidden input');

// Acceptance path: matching token returns without output/exit.
Session::set('_csrf', 'unit-known-token');
$_POST['_csrf'] = 'unit-known-token';
ob_start();
Session::verifyCsrf();
$csrfAcceptOut = ob_get_clean();
check($csrfAcceptOut === '', 'Session::verifyCsrf accepts matching token silently');

// Rejection path runs in a subprocess because verifyCsrf() exits after rendering 403.
$rejectScript = $srcDir . '/app/Core/Session.php';
$proc = proc_open(
    [PHP_BINARY, '-r', 'require ' . var_export($rejectScript, true) . ';'
        . ' \App\Core\Session::set("_csrf", "known");'
        . ' $_POST["_csrf"] = "forged";'
        . ' \App\Core\Session::verifyCsrf();'
        . ' echo "REACHED-END";'],
    [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']],
    $pipes
);
if (is_resource($proc)) {
    fclose($pipes[0]);
    $out = stream_get_contents($pipes[1]);
    fclose($pipes[1]);
    fclose($pipes[2]);
    proc_close($proc);
    check(!str_contains((string) $out, 'REACHED-END'), 'Session::verifyCsrf rejects forged token before script end');
    check(str_contains((string) $out, '403'), 'Session::verifyCsrf rejection renders 403 response');
} else {
    check(false, 'Session::verifyCsrf rejection subprocess could not start');
    check(false, 'Session::verifyCsrf rejection renders 403 response');
}
unset($_POST['_csrf']);

echo "\n=== FeatureFlagService ===\n";

$flagOrg = 'unit-flag-org';
$pdo->exec("INSERT OR IGNORE INTO tenants (id, name, subdomain, is_active) VALUES ('{$flagOrg}', 'Flag Org', 'flag-org', 1)");
FeatureFlagService::clearCache($flagOrg);
check(FeatureFlagService::isEnabled($flagOrg, 'floor_plan') === false, 'FeatureFlagService: unknown flag defaults disabled');
FeatureFlagService::toggle($flagOrg, 'floor_plan', true);
check(FeatureFlagService::isEnabled($flagOrg, 'floor_plan') === true, 'FeatureFlagService: toggle(true) enables flag');
FeatureFlagService::toggle($flagOrg, 'floor_plan', false);
check(FeatureFlagService::isEnabled($flagOrg, 'floor_plan') === false, 'FeatureFlagService: toggle(false) disables flag');
$all = FeatureFlagService::getAllFlags($flagOrg);
check(isset($all['floor_plan']) && $all['floor_plan'] === false, 'FeatureFlagService::getAllFlags reflects toggle state');

echo "\n=== TableAllocator ===\n";

// Slot bucketing via reflection (private getSlotBuckets).
$ref = new ReflectionMethod(TableAllocator::class, 'getSlotBuckets');
$slots = $ref->invoke(null, new DateTime('2026-12-01 18:00:00', new DateTimeZone('UTC')), new DateTime('2026-12-01 19:15:00', new DateTimeZone('UTC')));
check(count($slots) === 5, 'TableAllocator buckets 18:00-19:15 into 5 fifteen-minute slots');
check($slots[0] === '2026-12-01 18:00:00' && $slots[4] === '2026-12-01 19:00:00', 'TableAllocator slot boundaries are 15-min aligned');
$slots2 = $ref->invoke(null, new DateTime('2026-12-01 18:07:00', new DateTimeZone('UTC')), new DateTime('2026-12-01 18:22:00', new DateTimeZone('UTC')));
check($slots2 === ['2026-12-01 18:07:00'], 'TableAllocator buckets relative to window start in 15-min steps');

// Empty table list rejected.
try {
    TableAllocator::allocateReservation($orgId, [], '2026-12-10 18:00:00', '2026-12-10 19:00:00', 2);
    check(false, 'TableAllocator rejects empty table list');
} catch (Throwable $e) {
    check(str_contains($e->getMessage(), 'table'), 'TableAllocator rejects empty table list');
}

// Happy path allocation.
$resId = TableAllocator::allocateReservation($orgId, ['unit-tbl-1'], '2026-12-10 18:00:00', '2026-12-10 19:00:00', 2, $userId, 'unit test');
check(strlen($resId) === 36, 'TableAllocator returns 36-char reservation id');
$avail = TableAllocator::getAvailableSlots($orgId, 'unit-tbl-1', '2026-12-10 18:00:00', '2026-12-10 19:00:00');
check(count($avail) === 0, 'TableAllocator reports no available slots after booking');

// Double-booking on overlapping window rejected.
try {
    TableAllocator::allocateReservation($orgId, ['unit-tbl-1'], '2026-12-10 18:30:00', '2026-12-10 19:30:00', 2);
    check(false, 'TableAllocator rejects overlapping double-booking');
} catch (Throwable $e) {
    check(true, 'TableAllocator rejects overlapping double-booking');
}

// Non-overlapping adjacent window allowed.
$resId2 = TableAllocator::allocateReservation($orgId, ['unit-tbl-1'], '2026-12-10 19:00:00', '2026-12-10 20:00:00', 2);
check(strlen($resId2) === 36, 'TableAllocator allows adjacent non-overlapping booking');

// Cancel frees slots for retry.
TableAllocator::cancelReservation($resId);
$availAfterCancel = TableAllocator::getAvailableSlots($orgId, 'unit-tbl-1', '2026-12-10 18:00:00', '2026-12-10 19:00:00');
check(count($availAfterCancel) === 4, 'TableAllocator cancel releases slot buckets');
$resId3 = TableAllocator::allocateReservation($orgId, ['unit-tbl-1'], '2026-12-10 18:00:00', '2026-12-10 19:00:00', 2);
check(strlen($resId3) === 36, 'TableAllocator retry succeeds after cancel');

echo "\n=== DepositLedgerService ===\n";

$depCust = 'unit-dep-cust';
$pdo->exec("INSERT OR IGNORE INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask) VALUES ('{$depCust}', '{$orgId}', 'dep@example.com', 'x', 'Dep', 'Cust', 32)");
check(DepositLedgerService::getBalance($orgId, $depCust) === 0, 'DepositLedger: new customer balance is 0 centavos');
try {
    DepositLedgerService::holdDeposit($orgId, $depCust, 0);
    check(false, 'DepositLedger rejects non-positive hold');
} catch (InvalidArgumentException $e) {
    check(true, 'DepositLedger rejects non-positive hold');
}
DepositLedgerService::holdDeposit($orgId, $depCust, 100000, 'unit hold');
check(DepositLedgerService::getBalance($orgId, $depCust) === 100000, 'DepositLedger hold credits balance');
DepositLedgerService::holdDeposit($orgId, $depCust, 50000, 'unit hold 2');
check(DepositLedgerService::getBalance($orgId, $depCust) === 150000, 'DepositLedger accumulates holds');
DepositLedgerService::refundDeposit($orgId, $depCust, 30000, 'unit refund');
check(DepositLedgerService::getBalance($orgId, $depCust) === 120000, 'DepositLedger refund debits balance');
try {
    DepositLedgerService::refundDeposit($orgId, $depCust, 999999, 'overdraw');
    check(false, 'DepositLedger rejects refund exceeding balance');
} catch (InvalidArgumentException $e) {
    check(true, 'DepositLedger rejects refund exceeding balance');
}
check(DepositLedgerService::getBalance($orgId, $depCust) === 120000, 'DepositLedger balance unchanged after rejected refund');
$ledgerRows = DepositLedgerService::getLedger($orgId, $depCust);
check(count($ledgerRows) === 3, 'DepositLedger records one row per accepted movement');

echo "\n=== LoyaltyLedgerService ===\n";

$loyCust = 'unit-loy-cust';
$pdo->exec("INSERT OR IGNORE INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask) VALUES ('{$loyCust}', '{$orgId}', 'loy@example.com', 'x', 'Loy', 'Cust', 32)");
check(LoyaltyLedgerService::getBalance($orgId, $loyCust) === 0, 'LoyaltyLedger: new customer balance is 0 points');
try {
    LoyaltyLedgerService::earnPoints($orgId, $loyCust, -5);
    check(false, 'LoyaltyLedger rejects non-positive earn');
} catch (RuntimeException $e) {
    check(true, 'LoyaltyLedger rejects non-positive earn');
}
LoyaltyLedgerService::earnPoints($orgId, $loyCust, 120, 'unit earn');
LoyaltyLedgerService::earnPoints($orgId, $loyCust, 80, 'unit earn 2');
check(LoyaltyLedgerService::getBalance($orgId, $loyCust) === 200, 'LoyaltyLedger sums earned points');
LoyaltyLedgerService::redeemPoints($orgId, $loyCust, 50, 'unit redeem');
check(LoyaltyLedgerService::getBalance($orgId, $loyCust) === 150, 'LoyaltyLedger redeem debits points');
try {
    LoyaltyLedgerService::redeemPoints($orgId, $loyCust, 500, 'overspend');
    check(false, 'LoyaltyLedger rejects redemption exceeding balance');
} catch (RuntimeException $e) {
    check(true, 'LoyaltyLedger rejects redemption exceeding balance');
}
check(LoyaltyLedgerService::getBalance($orgId, $loyCust) === 150, 'LoyaltyLedger balance unchanged after rejected redeem');

echo "\n=== StockLedgerService ===\n";

check(StockLedgerService::getOnHand($orgId, 'unit-ing-1') === 10.0, 'StockLedger: seeded on_hand is 10.0');
StockLedgerService::recordMovement($orgId, 'unit-ing-1', 5.5, 'unit receipt');
check(StockLedgerService::getOnHand($orgId, 'unit-ing-1') === 15.5, 'StockLedger positive movement adds stock');
StockLedgerService::recordMovement($orgId, 'unit-ing-1', -2.5, 'unit waste');
check(abs(StockLedgerService::getOnHand($orgId, 'unit-ing-1') - 13.0) < 0.001, 'StockLedger negative movement removes stock');
$history = StockLedgerService::getMovementHistory($orgId, 'unit-ing-1');
check(count($history) === 2, 'StockLedger movement history returns recorded rows');
$low = StockLedgerService::getLowStockIngredients($orgId);
$foundLow = false;
foreach ($low as $row) {
    if ($row['id'] === 'unit-ing-1') {
        $foundLow = true;
    }
}
check($foundLow === false, 'StockLedger low-stock excludes ingredient above reorder level');
StockLedgerService::recordMovement($orgId, 'unit-ing-1', -12.0, 'unit drain');
$low2 = StockLedgerService::getLowStockIngredients($orgId);
$foundLow2 = false;
foreach ($low2 as $row) {
    if ($row['id'] === 'unit-ing-1') {
        $foundLow2 = true;
    }
}
check($foundLow2 === true, 'StockLedger low-stock includes ingredient at/below reorder level');

echo "\n================================================================================\n";
echo "UNIT TEST SUMMARY\n";
echo "================================================================================\n";
echo "Assertions: {$assertions}\n";
echo "Passed: " . ($assertions - $failures) . "\n";
echo "Failed: {$failures}\n\n";

@unlink($unitDbPath);

if ($failures === 0) {
    echo "[SUCCESS] All unit tests passed ({$assertions} assertions, exit 0).\n";
    exit(0);
}
echo "[FAILURE] {$failures} unit assertion(s) failed (exit 1).\n";
exit(1);
