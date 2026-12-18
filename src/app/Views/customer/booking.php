<?php

declare(strict_types=1);

use App\Core\Request;

$title = $title ?? 'Table availability';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

$slotList = is_array($slots ?? null) ? $slots : [];
$venueName = (string) ($restaurant['name'] ?? $restaurant_name ?? 'Venue');
$slug = trim((string) ($restaurant['subdomain'] ?? ''));
$venueId = (string) ($orgId ?? $restaurant_id ?? $restaurant['id'] ?? '');
$dateLabel = (string) ($date ?? '');
$partyLabel = (int) ($partySize ?? $party_size ?? 2);
$bookBase = $slug !== '' ? '/restaurants/' . rawurlencode($slug) : '/restaurants';
?>
<div class="page-shell">
    <div class="panel-head">
        <div>
            <h1>Availability for <?= htmlspecialchars($venueName, ENT_QUOTES, 'UTF-8') ?></h1>
            <p class="muted"><?= htmlspecialchars($dateLabel, ENT_QUOTES, 'UTF-8') ?> · party of <?= $partyLabel ?></p>
        </div>
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url($bookBase), ENT_QUOTES, 'UTF-8') ?>">Back to venue</a>
    </div>
    <div class="panel">
        <?php if ($slotList === []): ?>
            <div class="empty-state">No time slots are published for this date.</div>
        <?php else: ?>
            <div class="table-wrap">
                <table class="data">
                    <thead><tr><th>Time (PHT)</th><th>Availability</th><th>Action</th></tr></thead>
                    <tbody>
                        <?php foreach ($slotList as $slot): ?>
                            <tr>
                                <td class="mono"><?= htmlspecialchars((string) ($slot['label'] ?? $slot['time_pht'] ?? ''), ENT_QUOTES, 'UTF-8') ?></td>
                                <td>
                                    <span class="pill pill-<?= !empty($slot['available']) ? 'available' : 'unavailable' ?>"><?= !empty($slot['available']) ? 'Open' : 'Full' ?></span>
                                    <span class="small muted"><?= htmlspecialchars((string) ($slot['message'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                                </td>
                                <td>
                                    <?php if (!empty($slot['available'])): ?>
                                        <a class="btn btn-sm" href="<?= htmlspecialchars(Request::url($bookBase), ENT_QUOTES, 'UTF-8') ?>?date=<?= htmlspecialchars(rawurlencode($dateLabel), ENT_QUOTES, 'UTF-8') ?>&amp;time=<?= htmlspecialchars(rawurlencode((string) ($slot['time_pht'] ?? '')), ENT_QUOTES, 'UTF-8') ?>&amp;party_size=<?= $partyLabel ?>#reserve-panel">Reserve</a>
                                    <?php endif; ?>
                                </td>
                            </tr>
                        <?php endforeach; ?>
                    </tbody>
                </table>
            </div>
        <?php endif; ?>
    </div>
</div>
<?php require_once __DIR__ . '/../layouts/footer.php'; ?>
