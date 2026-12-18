<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Database;
use App\Core\Request;
use App\Core\Response;

/**
 * Slot Availability Controller: Real-time 15-minute boundary slot availability calculation.
 *
 * Implements privacy-preserving table availability discovery for diners.
 * Hides internal floor plan coordinates and table IDs, exposing only abstract capacity counts
 * (e.g., "2 tables available for 4 people") and colored status indicators (green/yellow/red).
 */
class SlotAvailabilityController
{
    /**
     * Detect JSON request format.
     *
     * @return bool
     */
    private function isJsonRequest(): bool
    {
        return (strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false) || (isset($_GET['format']) && $_GET['format'] === 'json');
    }

    /**
     * Query real-time available booking slots for a restaurant, date, and party size.
     *
     * Route: GET /discover/:id/availability
     *
     * @param Request $request HTTP request with date and party_size query parameters.
     * @param Response $response HTTP response.
     *
     * @return void
     */
    public function getSlots(Request $request, Response $response): void
    {
        $orgId = $request->getParam('id') ?? $request->getParam('restaurant_id') ?? $request->getParam('org_id');
        if (!$orgId) {
            $response->json(['error' => 'Restaurant ID is required'], 400);
            return;
        }

        $pdo = Database::getConnection();

        // Verify restaurant exists
        $restStmt = $pdo->prepare('SELECT id, name FROM tenants WHERE (id = :id OR subdomain = :id) AND is_active = 1 AND (is_listed = 1 OR is_listed IS NULL)');
        $restStmt->execute([':id' => $orgId]);
        $restaurant = $restStmt->fetch();
        if (!$restaurant) {
            $response->json(['error' => 'Restaurant not found'], 404);
            return;
        }
        $orgId = $restaurant['id'];

        // Extract and sanitize query parameters
        $date = trim((string) ($request->getParam('date') ?? (new \DateTime('now', new \DateTimeZone('Asia/Manila')))->format('Y-m-d')));
        $dateParts = preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $date, $m) ? $m : null;
        if ($dateParts === null || !checkdate((int) $dateParts[2], (int) $dateParts[3], (int) $dateParts[1])) {
            $date = (new \DateTime('now', new \DateTimeZone('Asia/Manila')))->format('Y-m-d');
        }

        $partyMin = 1;
        $partyMax = 20;
        if (Database::columnExists('tenants', 'min_party_size') && Database::columnExists('tenants', 'max_party_size')) {
            $boundStmt = $pdo->prepare('SELECT min_party_size, max_party_size FROM tenants WHERE id = :id');
            $boundStmt->execute([':id' => $orgId]);
            $bounds = $boundStmt->fetch();
            if ($bounds) {
                $partyMin = max(1, min(50, (int) $bounds['min_party_size']));
                $partyMax = max($partyMin, min(50, (int) $bounds['max_party_size']));
            }
        }
        $partySize = max($partyMin, min($partyMax, (int) ($request->getParam('party_size') ?? 2)));

        // Retrieve active tables for this restaurant
        $tableStmt = $pdo->prepare("SELECT id, capacity, is_combinable FROM dining_tables WHERE org_id = :org_id AND archived_at IS NULL AND COALESCE(status, 'available') NOT IN ('occupied','seated','cleaning','turnaround','unavailable','maintenance') ORDER BY capacity ASC");
        $tableStmt->execute([':org_id' => $orgId]);
        $allTables = $tableStmt->fetchAll();

        // Single tables with enough capacity
        $singleTables = array_filter($allTables, fn($t) => (int) $t['capacity'] >= $partySize);

        // Combinable tables
        $combinableTables = array_values(array_filter($allTables, fn($t) => (int) ($t['is_combinable'] ?? 0) === 1));

        // Generate 15-minute slots across the restaurant's posted hours in
        // Philippine time (PHT, Asia/Manila): 11:00-22:00 PHT. Slot instants
        // are stored/compared in UTC; `time` stays the UTC HH:MM used by the
        // booking form's start_at_utc contract, while `label`/`time_pht`
        // carry the diner-facing PHT display values.
        $phtTz = new \DateTimeZone('Asia/Manila');
        $utcTz = new \DateTimeZone('UTC');
        $windowStartPht = new \DateTime("{$date} 11:00:00", $phtTz);
        $windowEndPht = new \DateTime("{$date} 22:00:00", $phtTz);
        $interval = new \DateInterval('PT15M');

        // Preload all booked slots covering the requested PHT day. The PHT day
        // spans parts of two UTC dates, so bound the query by the converted
        // UTC window instead of the raw date string.
        $rangeStart = (new \DateTime("{$date} 00:00:00", $phtTz))->setTimezone($utcTz)->format('Y-m-d H:i:s');
        $rangeEnd = (new \DateTime("{$date} 23:59:59", $phtTz))->setTimezone($utcTz)->format('Y-m-d H:i:s');
        $slotQuery = $pdo->prepare('SELECT table_id, slot_start_utc FROM reservation_slots WHERE org_id = :org_id AND slot_start_utc BETWEEN :start AND :end');
        $slotQuery->execute([
            ':org_id' => $orgId,
            ':start' => $rangeStart,
            ':end' => $rangeEnd,
        ]);

        $occupiedMap = [];
        while ($row = $slotQuery->fetch()) {
            $occupiedMap[$row['slot_start_utc']][$row['table_id']] = true;
        }

        $slots = [];
        $current = clone $windowStartPht;
        while ($current <= $windowEndPht) {
            $utcInstant = (clone $current)->setTimezone($utcTz);
            $slotStartUtc = $utcInstant->format('Y-m-d H:i:s');
            $timeDisplay = $utcInstant->format('H:i');
            $timePht = $current->format('H:i');
            $labelPht = $current->format('g:i A');

            $occupiedForThisSlot = $occupiedMap[$slotStartUtc] ?? [];

            // Count available single tables
            $freeSingleCount = 0;
            foreach ($singleTables as $tbl) {
                if (!isset($occupiedForThisSlot[$tbl['id']])) {
                    $freeSingleCount++;
                }
            }

            // Check combinable sets if needed
            $combinableAvailable = false;
            if ($freeSingleCount === 0 && !empty($combinableTables)) {
                $freeCombinableCap = 0;
                foreach ($combinableTables as $ct) {
                    if (!isset($occupiedForThisSlot[$ct['id']])) {
                        $freeCombinableCap += (int) $ct['capacity'];
                    }
                }
                if ($freeCombinableCap >= $partySize) {
                    $combinableAvailable = true;
                }
            }

            $totalAvailableUnits = $freeSingleCount + ($combinableAvailable ? 1 : 0);
            $isAvailable = $totalAvailableUnits > 0;

            $statusColor = 'red';
            if ($totalAvailableUnits > 1) {
                $statusColor = 'green';
            } elseif ($totalAvailableUnits === 1) {
                $statusColor = 'yellow';
            }

            $message = $isAvailable
                ? "{$totalAvailableUnits} table" . ($totalAvailableUnits > 1 ? 's' : '') . " available for {$partySize} people"
                : 'Fully booked';

            $slots[] = [
                'time' => $timeDisplay,
                'time_pht' => $timePht,
                'label' => $labelPht,
                'slot_start_utc' => $slotStartUtc,
                'start_at_utc' => $utcInstant->format('Y-m-d\\TH:i'),
                'available' => $isAvailable,
                'tables_available' => $totalAvailableUnits,
                'status' => $statusColor,
                'message' => $message,
            ];

            $current->add($interval);
        }

        $responsePayload = [
            'restaurant_id' => $orgId,
            'restaurant_name' => $restaurant['name'],
            'date' => $date,
            'party_size' => $partySize,
            'slots' => $slots,
        ];

        if ($this->isJsonRequest()) {
            $response->json($responsePayload, 200);
            return;
        }

        $title = "Availability: {$restaurant['name']} - Customer Portal";
        require_once __DIR__ . '/../Views/customer/booking.php';
    }
}
