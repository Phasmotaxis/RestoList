<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Waitlist';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$entries = is_array($entries ?? null) ? $entries : [];
$zones = is_array($zones ?? null) ? $zones : [];
$q = (string) ($q ?? '');
$status = (string) ($status ?? '');
$today = (new DateTimeImmutable('now', eims_tz_pht()))->format('Y-m-d');
?>
<div class="panel-head">
    <div>
        <h1>Waitlist</h1>
        <p class="muted"><?= count($entries) ?> active entries. Entries older than 24 hours expire automatically.</p>
    </div>
    <button type="button" class="btn" data-drawer-target="waitlist-add">Add party</button>
</div>

<form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/admin/waitlist'), ENT_QUOTES, 'UTF-8') ?>">
    <div class="field grow">
        <label for="wq">Search zone</label>
        <input id="wq" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>">
    </div>
    <div class="field">
        <label for="wstatus">Status</label>
        <select id="wstatus" name="status" data-auto-submit>
            <option value="">Active queue</option>
            <?php foreach (['waiting', 'notified', 'cancelled', 'seated', 'expired'] as $st): ?>
                <option value="<?= $st ?>"<?= $status === $st ? ' selected' : '' ?>><?= htmlspecialchars(ucfirst($st), ENT_QUOTES, 'UTF-8') ?></option>
            <?php endforeach; ?>
        </select>
    </div>
    <button type="submit" class="btn btn-secondary">Filter</button>
</form>

<?php if ($entries === []): ?>
    <div class="empty-state">The queue is empty for this view.</div>
<?php else: ?>
    <div class="table-wrap">
        <table class="data">
            <thead>
                <tr>
                    <th>Pos</th>
                    <th>Party</th>
                    <th>Preferred zone</th>
                    <th>Joined (PHT)</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <?php foreach ($entries as $entry): ?>
                    <?php
                    $eid = (string) $entry['id'];
                    $estate = (string) ($entry['status'] ?? 'waiting');
                    $zoneLabel = (string) (($entry['zone_name'] ?? '') ?: ($entry['preferred_zone'] ?? 'No preference'));
                    $base = '/admin/waitlist/' . rawurlencode($eid);
                    $activeEntry = in_array($estate, ['waiting', 'notified'], true);
                    ?>
                    <tr>
                        <td class="mono">#<?= (int) ($entry['position'] ?? 0) ?></td>
                        <td class="mono"><?= (int) ($entry['party_size'] ?? 0) ?></td>
                        <td class="small"><?= htmlspecialchars($zoneLabel !== '' ? $zoneLabel : 'No preference', ENT_QUOTES, 'UTF-8') ?></td>
                        <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($entry['join_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                        <td><span class="pill pill-<?= eims_status_class($estate) ?>"><?= htmlspecialchars(ucfirst($estate), ENT_QUOTES, 'UTF-8') ?></span></td>
                        <td>
                            <div class="table-actions">
                                <?php if ($activeEntry): ?>
                                    <?php if ($estate === 'waiting'): ?>
                                        <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/notify'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form">
                                            <?= Session::csrfField() ?>
                                            <button type="submit" class="btn btn-sm btn-secondary">Notify</button>
                                        </form>
                                    <?php endif; ?>
                                    <details class="inline-details">
                                        <summary class="btn btn-sm">Promote</summary>
                                        <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/promote'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form">
                                            <?= Session::csrfField() ?>
                                            <div class="field-row">
                                                <div class="field">
                                                    <label for="pd-<?= htmlspecialchars($eid, ENT_QUOTES, 'UTF-8') ?>">Date</label>
                                                    <input id="pd-<?= htmlspecialchars($eid, ENT_QUOTES, 'UTF-8') ?>" type="date" name="date" value="<?= htmlspecialchars($today, ENT_QUOTES, 'UTF-8') ?>" required>
                                                </div>
                                                <div class="field">
                                                    <label for="pt-<?= htmlspecialchars($eid, ENT_QUOTES, 'UTF-8') ?>">Time (PHT)</label>
                                                    <input id="pt-<?= htmlspecialchars($eid, ENT_QUOTES, 'UTF-8') ?>" type="time" name="time" step="900" value="19:00" required>
                                                </div>
                                            </div>
                                            <button type="submit" class="btn btn-sm">Confirm table</button>
                                        </form>
                                    </details>
                                    <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/position'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form">
                                        <?= Session::csrfField() ?>
                                        <label class="sr-only" for="pp-<?= htmlspecialchars($eid, ENT_QUOTES, 'UTF-8') ?>">Position</label>
                                        <input id="pp-<?= htmlspecialchars($eid, ENT_QUOTES, 'UTF-8') ?>" class="input-narrow mono" type="number" name="position" min="1" value="<?= (int) ($entry['position'] ?? 1) ?>">
                                        <button type="submit" class="btn btn-sm btn-ghost">Set pos</button>
                                    </form>
                                    <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/remove'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-confirm="Remove this party from the waitlist?" data-confirm-label="Remove" data-success-message="Party removed from the waitlist" class="inline-form">
                                        <?= Session::csrfField() ?>
                                        <button type="submit" class="btn btn-sm btn-ghost">Remove</button>
                                    </form>
                                <?php else: ?>
                                    <span class="small muted">Closed</span>
                                <?php endif; ?>
                            </div>
                        </td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
<?php endif; ?>

<div class="drawer-backdrop" id="waitlist-add" hidden>
    <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="wl-add-title">
        <div class="drawer-head">
            <h2 id="wl-add-title">Add party to waitlist</h2>
            <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
        </div>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/waitlist'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/waitlist'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field">
                <label for="wl-party">Party size</label>
                <input id="wl-party" type="number" name="party_size" min="1" max="20" value="2" required>
            </div>
            <div class="field">
                <label for="wl-zone">Preferred zone</label>
                <select id="wl-zone" name="preferred_zone">
                    <option value="">No preference</option>
                    <?php foreach ($zones as $z): ?>
                        <option value="<?= htmlspecialchars((string) $z['id'], ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars((string) $z['name'], ENT_QUOTES, 'UTF-8') ?></option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="form-error" role="alert" hidden></div>
            <button type="submit" class="btn btn-block">Add to queue</button>
        </form>
    </aside>
</div>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
