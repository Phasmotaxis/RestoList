<?php

declare(strict_types=1);

namespace App\Services;

use App\Core\Database;
use Exception;

/**
 * Atomic table allocation, release, and reschedule service.
 */
class TableAllocator
{
    private const BLOCKING_STATUSES = ['occupied', 'seated', 'cleaning', 'turnaround', 'unavailable', 'maintenance'];

    public static function allocateReservation(
        string $orgId,
        array $tableIds,
        string $startAt,
        string $endAt,
        int $partySize,
        ?string $customerId = null,
        ?string $notes = null,
        ?string $customerEmail = null,
        ?string $initialStatus = null
    ): string {
        if (empty($tableIds)) {
            throw new Exception('At least one table must be specified');
        }
        if ($partySize < 1) {
            throw new Exception('Party size must be positive');
        }

        $startTime = self::snapBoundary(new \DateTime($startAt, new \DateTimeZone('UTC')), false);
        $endTime = self::snapBoundary(new \DateTime($endAt, new \DateTimeZone('UTC')), true);
        if ($endTime <= $startTime) {
            throw new Exception('Reservation end must be after start');
        }
        $startAt = $startTime->format('Y-m-d H:i:s');
        $endAt = $endTime->format('Y-m-d H:i:s');

        $status = $initialStatus;
        if ($status === null) {
            $status = PlatformSettingsService::get('auto_confirm', 0) === 1 ? 'confirmed' : 'pending';
        }

        $pdo = Database::getConnection();
        $reservationId = bin2hex(random_bytes(18));
        $ownsTransaction = !$pdo->inTransaction();

        try {
            if ($ownsTransaction) {
                $pdo->beginTransaction();
            }

            $tableIdsSorted = array_values(array_unique(array_map('strval', $tableIds)));
            sort($tableIdsSorted);
            $tables = self::loadAndLockTables($pdo, $orgId, $tableIdsSorted);
            self::validateTables($tables, $tableIdsSorted, $partySize);

            self::assertNoOverlap($pdo, $orgId, $tableIdsSorted, $startAt, $endAt, null);
            self::insertSlots($pdo, $orgId, $tableIdsSorted, $startTime, $endTime);

            $nowUtc = gmdate('Y-m-d H:i:s');
            $resStmt = $pdo->prepare(
                'INSERT INTO reservations (id, org_id, customer_id, customer_email, party_size, start_at, end_at, status, notes, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'
            );
            $resStmt->execute([
                $reservationId,
                $orgId,
                $customerId,
                $customerEmail !== null && $customerEmail !== '' ? strtolower(trim($customerEmail)) : null,
                $partySize,
                $startAt,
                $endAt,
                $status,
                $notes,
                $nowUtc,
                $nowUtc
            ]);

            $linkStmt = $pdo->prepare('INSERT INTO reservation_tables (reservation_id, table_id) VALUES (?, ?)');
            foreach ($tableIdsSorted as $tableId) {
                $linkStmt->execute([$reservationId, $tableId]);
            }

            if ($ownsTransaction) {
                $pdo->commit();
            }
            return $reservationId;
        } catch (\Throwable $e) {
            if ($ownsTransaction && $pdo->inTransaction()) {
                $pdo->rollBack();
            }
            throw $e;
        }
    }

    public static function rescheduleReservation(
        string $reservationId,
        string $orgId,
        array $tableIds,
        string $startAt,
        string $endAt,
        int $partySize
    ): void {
        if (empty($tableIds)) {
            throw new Exception('At least one table must be specified');
        }
        if ($partySize < 1) {
            throw new Exception('Party size must be positive');
        }

        $startTime = self::snapBoundary(new \DateTime($startAt, new \DateTimeZone('UTC')), false);
        $endTime = self::snapBoundary(new \DateTime($endAt, new \DateTimeZone('UTC')), true);
        if ($endTime <= $startTime) {
            throw new Exception('Reservation end must be after start');
        }
        $startAt = $startTime->format('Y-m-d H:i:s');
        $endAt = $endTime->format('Y-m-d H:i:s');

        $pdo = Database::getConnection();
        $ownsTransaction = !$pdo->inTransaction();

        try {
            if ($ownsTransaction) {
                $pdo->beginTransaction();
            }

            $current = $pdo->prepare('SELECT id, org_id, status FROM reservations WHERE id = ? AND org_id = ?');
            $current->execute([$reservationId, $orgId]);
            $row = $current->fetch();
            if (!$row) {
                throw new Exception('Reservation not found');
            }
            if (!in_array($row['status'], ['pending', 'confirmed'], true)) {
                throw new Exception('Reservation cannot be modified from its current status');
            }

            $oldTablesStmt = $pdo->prepare('SELECT table_id FROM reservation_tables WHERE reservation_id = ?');
            $oldTablesStmt->execute([$reservationId]);
            $oldTableIds = array_map('strval', array_column($oldTablesStmt->fetchAll(), 'table_id'));

            self::deleteReservationSlots($pdo, $reservationId);
            $pdo->prepare('DELETE FROM reservation_tables WHERE reservation_id = ?')->execute([$reservationId]);
            self::resetTables($pdo, $oldTableIds, $reservationId);

            $tableIdsSorted = array_values(array_unique(array_map('strval', $tableIds)));
            sort($tableIdsSorted);
            $tables = self::loadAndLockTables($pdo, $orgId, $tableIdsSorted);
            self::validateTables($tables, $tableIdsSorted, $partySize);
            self::assertNoOverlap($pdo, $orgId, $tableIdsSorted, $startAt, $endAt, $reservationId);
            self::insertSlots($pdo, $orgId, $tableIdsSorted, $startTime, $endTime);

            $pdo->prepare('UPDATE reservations SET party_size = ?, start_at = ?, end_at = ?, updated_at = ? WHERE id = ? AND org_id = ?')
                ->execute([$partySize, $startAt, $endAt, gmdate('Y-m-d H:i:s'), $reservationId, $orgId]);
            $linkStmt = $pdo->prepare('INSERT INTO reservation_tables (reservation_id, table_id) VALUES (?, ?)');
            foreach ($tableIdsSorted as $tableId) {
                $linkStmt->execute([$reservationId, $tableId]);
            }

            if ($ownsTransaction) {
                $pdo->commit();
            }
        } catch (\Throwable $e) {
            if ($ownsTransaction && $pdo->inTransaction()) {
                $pdo->rollBack();
            }
            throw $e;
        }
    }

    public static function getAvailableSlots(string $orgId, string $tableId, string $startAt, string $endAt): array
    {
        $startTime = self::snapBoundary(new \DateTime($startAt, new \DateTimeZone('UTC')), false);
        $endTime = self::snapBoundary(new \DateTime($endAt, new \DateTimeZone('UTC')), true);
        $slots = self::getSlotBuckets($startTime, $endTime);
        $pdo = Database::getConnection();
        $placeholders = implode(',', array_fill(0, count($slots), '?'));
        $stmt = $pdo->prepare(
            "SELECT slot_start_utc FROM reservation_slots WHERE org_id = ? AND table_id = ? AND slot_start_utc IN ({$placeholders})"
        );
        $stmt->execute(array_merge([$orgId, $tableId], $slots));
        $occupiedSlots = array_map(static fn ($r) => $r['slot_start_utc'], $stmt->fetchAll());
        return array_values(array_diff($slots, $occupiedSlots));
    }

    public static function cancelReservation(string $reservationId): void
    {
        self::terminateReservation($reservationId, 'cancelled');
    }

    public static function completeReservation(string $reservationId): void
    {
        self::terminateReservation($reservationId, 'completed');
    }

    private static function terminateReservation(string $reservationId, string $status): void
    {
        $pdo = Database::getConnection();
        $ownsTransaction = !$pdo->inTransaction();

        try {
            if ($ownsTransaction) {
                $pdo->beginTransaction();
            }

            $tableStmt = $pdo->prepare('SELECT table_id FROM reservation_tables WHERE reservation_id = ?');
            $tableStmt->execute([$reservationId]);
            $tableIds = array_map('strval', array_column($tableStmt->fetchAll(), 'table_id'));

            $pdo->prepare('UPDATE reservations SET status = ?, updated_at = ? WHERE id = ?')
                ->execute([$status, gmdate('Y-m-d H:i:s'), $reservationId]);

            self::deleteReservationSlots($pdo, $reservationId);
            $pdo->prepare('DELETE FROM reservation_tables WHERE reservation_id = ?')->execute([$reservationId]);
            self::resetTables($pdo, $tableIds, $reservationId);

            if ($ownsTransaction) {
                $pdo->commit();
            }
        } catch (\Throwable $e) {
            if ($ownsTransaction && $pdo->inTransaction()) {
                $pdo->rollBack();
            }
            throw $e;
        }
    }

    public static function tableIdsForReservation(string $reservationId): array
    {
        $rows = Database::executeQuery(
            'SELECT table_id FROM reservation_tables WHERE reservation_id = :id',
            ['id' => $reservationId]
        )->fetchAll();
        return array_map('strval', array_column($rows, 'table_id'));
    }

    private static function loadAndLockTables(\PDO $pdo, string $orgId, array $tableIds): array
    {
        $placeholders = implode(',', array_fill(0, count($tableIds), '?'));
        $hasStatus = Database::columnExists('dining_tables', 'status');
        $statusCol = $hasStatus ? 'status' : "'available' AS status";
        $sql = "SELECT id, capacity, is_combinable, archived_at, {$statusCol} FROM dining_tables WHERE org_id = ? AND id IN ({$placeholders})";
        if (Database::getDriverName() !== 'sqlite') {
            $sql .= ' FOR UPDATE';
        }
        $stmt = $pdo->prepare($sql);
        $stmt->execute(array_merge([$orgId], $tableIds));
        $rows = $stmt->fetchAll();
        $byId = [];
        foreach ($rows as $row) {
            $byId[(string) $row['id']] = $row;
        }
        return $byId;
    }

    private static function validateTables(array $tablesById, array $tableIds, int $partySize): void
    {
        foreach ($tableIds as $tableId) {
            if (!isset($tablesById[$tableId])) {
                throw new Exception('One or more selected tables do not exist for this restaurant');
            }
            $table = $tablesById[$tableId];
            if (!empty($table['archived_at'])) {
                throw new Exception('Selected table is archived');
            }
            $status = strtolower((string) ($table['status'] ?? 'available'));
            if (in_array($status, self::BLOCKING_STATUSES, true)) {
                throw new Exception("Table {$tableId} is currently {$status}");
            }
        }

        if (count($tableIds) === 1) {
            $only = $tablesById[$tableIds[0]];
            if ((int) $only['capacity'] < $partySize) {
                throw new Exception('Selected table capacity is smaller than party size');
            }
            return;
        }

        $totalCapacity = 0;
        foreach ($tableIds as $tableId) {
            $table = $tablesById[$tableId];
            if ((int) ($table['is_combinable'] ?? 0) !== 1) {
                throw new Exception('Multiple tables must be combinable');
            }
            $totalCapacity += (int) $table['capacity'];
        }
        if ($totalCapacity < $partySize) {
            throw new Exception('Combined table capacity is smaller than party size');
        }
    }

    private static function assertNoOverlap(\PDO $pdo, string $orgId, array $tableIds, string $startAt, string $endAt, ?string $excludeReservationId): void
    {
        foreach ($tableIds as $tableId) {
            $sql = 'SELECT COUNT(*) as cnt FROM reservations r INNER JOIN reservation_tables rt ON r.id = rt.reservation_id WHERE rt.table_id = ? AND r.org_id = ? AND r.status IN (\'pending\', \'confirmed\', \'seated\') AND r.start_at < ? AND r.end_at > ?';
            $params = [$tableId, $orgId, $endAt, $startAt];
            if ($excludeReservationId !== null) {
                $sql .= ' AND r.id <> ?';
                $params[] = $excludeReservationId;
            }
            $stmt = $pdo->prepare($sql);
            $stmt->execute($params);
            if ((int) ($stmt->fetch()['cnt'] ?? 0) > 0) {
                throw new Exception("Double-booking detected on table {$tableId}");
            }
        }
    }

    private static function insertSlots(\PDO $pdo, string $orgId, array $tableIds, \DateTime $startTime, \DateTime $endTime): void
    {
        $slots = self::getSlotBuckets($startTime, $endTime);
        $slotStmt = $pdo->prepare('INSERT INTO reservation_slots (org_id, table_id, slot_start_utc) VALUES (?, ?, ?)');
        foreach ($tableIds as $tableId) {
            foreach ($slots as $slot) {
                try {
                    $slotStmt->execute([$orgId, $tableId, $slot]);
                } catch (\PDOException $e) {
                    if (strpos($e->getMessage(), 'UNIQUE') !== false || strpos($e->getMessage(), 'Duplicate') !== false) {
                        throw new Exception("Slot conflict on table {$tableId}");
                    }
                    throw $e;
                }
            }
        }
    }

    private static function resetTables(\PDO $pdo, array $tableIds, string $reservationId): void
    {
        if ($tableIds === []) {
            return;
        }
        $hasStatus = Database::columnExists('dining_tables', 'status');
        if (!$hasStatus) {
            return;
        }
        $hasCurrent = Database::columnExists('dining_tables', 'current_reservation_id');
        $hasChanged = Database::columnExists('dining_tables', 'status_changed_at');
        $placeholders = implode(',', array_fill(0, count($tableIds), '?'));
        $sets = ["status = CASE WHEN status IN ('occupied', 'seated') OR " . ($hasCurrent ? 'current_reservation_id = ?' : '0 = 1') . " THEN 'available' ELSE status END"];
        $params = [];
        if ($hasCurrent) {
            $params[] = $reservationId;
        }
        if ($hasCurrent) {
            $sets[] = 'current_reservation_id = CASE WHEN current_reservation_id = ? THEN NULL ELSE current_reservation_id END';
            $params[] = $reservationId;
        }
        if ($hasChanged) {
            $sets[] = 'status_changed_at = CASE WHEN status = \'cleaning\' THEN status_changed_at ELSE CURRENT_TIMESTAMP END';
        }
        $sql = "UPDATE dining_tables SET " . implode(', ', $sets) . " WHERE id IN ({$placeholders})";
        $pdo->prepare($sql)->execute(array_merge($params, $tableIds));
    }

    private static function snapBoundary(\DateTime $time, bool $ceilUp): \DateTime
    {
        $slotSeconds = 900;
        $ts = $time->getTimestamp();
        $remainder = $ts % $slotSeconds;
        if ($remainder < 0) {
            $remainder += $slotSeconds;
        }
        if ($ceilUp) {
            if ($remainder !== 0) {
                $ts += $slotSeconds - $remainder;
            }
        } else {
            $ts -= $remainder;
        }
        $snapped = clone $time;
        $snapped->setTimestamp($ts);
        return $snapped;
    }

    private static function deleteReservationSlots(\PDO $pdo, string $reservationId): void
    {
        $slotStmt = $pdo->prepare(
            'SELECT rs.org_id, rs.table_id, rs.slot_start_utc
             FROM reservation_slots rs
             INNER JOIN reservation_tables rt ON rs.table_id = rt.table_id
             INNER JOIN reservations r ON r.id = rt.reservation_id
             WHERE rt.reservation_id = ? AND rs.org_id = r.org_id AND rs.slot_start_utc >= r.start_at AND rs.slot_start_utc < r.end_at'
        );
        $slotStmt->execute([$reservationId]);
        $tuples = $slotStmt->fetchAll();
        if (empty($tuples)) {
            return;
        }
        $placeholders = implode(',', array_fill(0, count($tuples), '(?,?,?)'));
        $flat = [];
        foreach ($tuples as $tuple) {
            $flat[] = $tuple['org_id'];
            $flat[] = $tuple['table_id'];
            $flat[] = $tuple['slot_start_utc'];
        }
        $pdo->prepare("DELETE FROM reservation_slots WHERE (org_id, table_id, slot_start_utc) IN ({$placeholders})")->execute($flat);
    }

    private static function getSlotBuckets(\DateTime $start, \DateTime $end): array
    {
        $slots = [];
        $current = clone $start;
        $interval = new \DateInterval('PT15M');
        while ($current < $end) {
            $slots[] = $current->format('Y-m-d H:i:s');
            $current->add($interval);
        }
        return $slots;
    }
}
