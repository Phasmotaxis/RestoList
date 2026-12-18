<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Floor board';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$zones = is_array($zones ?? null) ? $zones : [];
$isFormMode = isset($table) && is_array($table);
$mask = (int) (Session::get('role_mask') ?? 0);
$canManageTables = ($mask & 1) === 1 || ($mask & 2) === 2;
?>
<?php if ($isFormMode): ?>
    <?php
    $tableId = (string) ($table['id'] ?? '');
    $isEdit = $tableId !== '';
    $action = $isEdit
        ? '/admin/tables/' . rawurlencode($tableId) . '/update'
        : '/admin/tables';
    ?>
    <div class="panel-head">
        <div>
            <h1><?= $isEdit ? 'Edit table' : 'New table' ?></h1>
            <p class="muted">Table layout, seating capacity, and zone placement.</p>
        </div>
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>">Back to floor board</a>
    </div>
    <div class="panel">
        <form method="POST" action="<?= htmlspecialchars(Request::url($action), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field-row">
                <div class="field">
                    <label for="tbl-label">Label</label>
                    <input id="tbl-label" type="text" name="label" maxlength="64" value="<?= htmlspecialchars((string) ($table['label'] ?? ''), ENT_QUOTES, 'UTF-8') ?>" required>
                </div>
                <div class="field">
                    <label for="tbl-cap">Seats</label>
                    <input id="tbl-cap" type="number" name="capacity" min="1" max="20" value="<?= (int) ($table['capacity'] ?? 4) ?>" required>
                </div>
                <div class="field">
                    <label for="tbl-zone">Zone</label>
                    <select id="tbl-zone" name="zone_id">
                        <option value="">Unassigned</option>
                        <?php foreach ($zones as $z): ?>
                            <option value="<?= htmlspecialchars((string) $z['id'], ENT_QUOTES, 'UTF-8') ?>"<?= (string) ($table['zone_id'] ?? '') === (string) $z['id'] ? ' selected' : '' ?>><?= htmlspecialchars((string) $z['name'], ENT_QUOTES, 'UTF-8') ?></option>
                        <?php endforeach; ?>
                    </select>
                </div>
            </div>
            <div class="field-row">
                <div class="field">
                    <label for="tbl-x">Grid column (0-11)</label>
                    <input id="tbl-x" type="number" name="x_coord" min="0" max="11" value="<?= (int) ($table['x_coord'] ?? 0) ?>">
                </div>
                <div class="field">
                    <label for="tbl-y">Grid row (0-7)</label>
                    <input id="tbl-y" type="number" name="y_coord" min="0" max="7" value="<?= (int) ($table['y_coord'] ?? 0) ?>">
                </div>
            </div>
            <label class="checkbox-row">
                <input type="hidden" name="is_combinable" value="0">
                <input type="checkbox" name="is_combinable" value="1"<?= !empty($table['is_combinable']) ? ' checked' : '' ?>>
                <span>Combinable with adjacent tables</span>
            </label>
            <div class="form-error" role="alert" hidden></div>
            <button type="submit" class="btn"><?= $isEdit ? 'Save table' : 'Create table' ?></button>
        </form>
    </div>
<?php else: ?>
    <?php
    $tables = is_array($tables ?? null) ? $tables : [];
    $floorReservations = is_array($floorReservations ?? null) ? $floorReservations : [];
    $q = (string) ($q ?? '');
    $grouped = [];
    foreach ($tables as $t) {
        $zn = (string) (($t['zone_name'] ?? '') ?: 'Dining room');
        $grouped[$zn][] = $t;
    }
    ksort($grouped);
    $legend = [
        'available' => 'Available', 'reserved' => 'Reserved', 'occupied' => 'Occupied',
        'cleaning' => 'Cleaning', 'unavailable' => 'Out of service',
    ];
    ?>
    <div class="panel-head">
        <div>
            <h1>Floor board</h1>
            <p class="muted"><?= count($tables) ?> tables across <?= count($grouped) ?> zones. Status transitions write immediately to the database.</p>
        </div>
        <div class="topbar-actions">
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/zones'), ENT_QUOTES, 'UTF-8') ?>">Manage zones</a>
            <?php if ($canManageTables): ?>
                <a class="btn" href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode($orgId) . '/tables/create'), ENT_QUOTES, 'UTF-8') ?>">New table</a>
            <?php endif; ?>
        </div>
    </div>

    <form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/admin/tables'), ENT_QUOTES, 'UTF-8') ?>">
        <div class="field grow">
            <label for="tq">Filter by table or zone</label>
            <input id="tq" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>">
        </div>
        <button type="submit" class="btn btn-secondary">Filter</button>
    </form>

    <div class="slot-chips" aria-label="Status legend">
        <?php foreach ($legend as $key => $label): ?>
            <span class="pill pill-<?= eims_status_class($key) ?>"><?= htmlspecialchars($label, ENT_QUOTES, 'UTF-8') ?></span>
        <?php endforeach; ?>
    </div>

    <?php if ($grouped === []): ?>
        <div class="empty-state">No tables configured for this venue yet.</div>
    <?php else: ?>
        <?php foreach ($grouped as $zoneName => $rows): ?>
            <section class="zone-section">
                <h2 class="menu-category-title"><?= htmlspecialchars($zoneName, ENT_QUOTES, 'UTF-8') ?></h2>
                <div class="zone-grid">
                    <?php foreach ($rows as $t): ?>
                        <?php
                        $tid = (string) $t['id'];
                        $status = strtolower((string) ($t['status'] ?? 'available'));
                        $active = is_array($t['active_reservation'] ?? null) ? $t['active_reservation'] : null;
                        $actionUrl = '/admin/tables/' . rawurlencode($tid) . '/status';
                        ?>
                        <article class="floor-card status-<?= htmlspecialchars($status, ENT_QUOTES, 'UTF-8') ?>">
                            <div class="floor-card-head">
                                <strong class="mono"><?= htmlspecialchars((string) $t['label'], ENT_QUOTES, 'UTF-8') ?></strong>
                                <span class="pill pill-<?= eims_status_class($status) ?>"><?= htmlspecialchars(ucfirst($status), ENT_QUOTES, 'UTF-8') ?></span>
                            </div>
                            <div class="floor-meta small">
                                <span>Seats <span class="mono"><?= (int) $t['capacity'] ?></span></span>
                                <?php if (!empty($t['is_combinable'])): ?><span>· Combinable</span><?php endif; ?>
                                <?php if (!empty($t['occupied_seconds'])): ?><span>· <span class="mono"><?= (int) floor(((int) $t['occupied_seconds']) / 60) ?>m</span> in state</span><?php endif; ?>
                            </div>
                            <?php if ($active !== null): ?>
                                <div class="recessed small">
                                    <strong class="mono"><?= htmlspecialchars((string) $active['id'], ENT_QUOTES, 'UTF-8') ?></strong>
                                    · party <?= (int) $active['party_size'] ?>
                                    <?php if ((string) ($active['guest_email'] ?? '') !== ''): ?>
                                        <br><?= htmlspecialchars((string) $active['guest_email'], ENT_QUOTES, 'UTF-8') ?>
                                    <?php endif; ?>
                                    <br><?= htmlspecialchars(eims_format_pht_utc((string) ($active['start_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?>
                                </div>
                            <?php endif; ?>
                            <div class="floor-actions">
                                <?php if ($status !== 'available'): ?>
                                    <button type="button" class="btn btn-sm" data-table-action data-url="<?= htmlspecialchars(Request::url($actionUrl), ENT_QUOTES, 'UTF-8') ?>" data-status="available">Mark available</button>
                                <?php endif; ?>
                                <?php if ($status !== 'occupied'): ?>
                                    <button type="button" class="btn btn-sm btn-secondary" data-table-action data-url="<?= htmlspecialchars(Request::url($actionUrl), ENT_QUOTES, 'UTF-8') ?>" data-status="occupied">Seat walk-in</button>
                                <?php endif; ?>
                                <?php if ($status !== 'cleaning'): ?>
                                    <button type="button" class="btn btn-sm btn-secondary" data-table-action data-url="<?= htmlspecialchars(Request::url($actionUrl), ENT_QUOTES, 'UTF-8') ?>" data-status="cleaning">Cleaning</button>
                                <?php endif; ?>
                                <?php if ($status !== 'reserved'): ?>
                                    <button type="button" class="btn btn-sm btn-ghost" data-table-action data-url="<?= htmlspecialchars(Request::url($actionUrl), ENT_QUOTES, 'UTF-8') ?>" data-status="reserved">Reserved</button>
                                <?php endif; ?>
                            </div>
                            <details class="inline-details small">
                                <summary>Assign guest or edit</summary>
                                <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/tables/' . rawurlencode($tid) . '/assign'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <div class="field">
                                        <label for="assign-res-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>">Link existing reservation</label>
                                        <select id="assign-res-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>" name="reservation_id">
                                            <option value="">Walk-in below</option>
                                            <?php foreach ($floorReservations as $fr): ?>
                                                <option value="<?= htmlspecialchars((string) $fr['id'], ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars((string) $fr['id'], ENT_QUOTES, 'UTF-8') ?> · party <?= (int) $fr['party_size'] ?> · <?= htmlspecialchars((string) ($fr['guest_email'] ?? 'Guest'), ENT_QUOTES, 'UTF-8') ?></option>
                                            <?php endforeach; ?>
                                        </select>
                                    </div>
                                    <div class="field-row">
                                        <div class="field">
                                            <label for="assign-party-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>">Walk-in party</label>
                                            <input id="assign-party-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>" type="number" name="party_size" min="1" max="<?= (int) $t['capacity'] ?>" value="2">
                                        </div>
                                        <div class="field">
                                            <label for="assign-name-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>">Guest name</label>
                                            <input id="assign-name-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>" type="text" name="guest_name" maxlength="120">
                                        </div>
                                    </div>
                                    <div class="field">
                                        <label for="assign-email-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>">Guest email</label>
                                        <input id="assign-email-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>" type="email" name="guest_email">
                                    </div>
                                    <div class="form-error" role="alert" hidden></div>
                                    <button type="submit" class="btn btn-sm btn-block">Assign</button>
                                </form>
                                <?php if ($canManageTables): ?>
                                <div class="table-actions">
                                    <a class="btn btn-sm btn-ghost" href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode($orgId) . '/tables/' . rawurlencode($tid) . '/edit'), ENT_QUOTES, 'UTF-8') ?>">Edit table</a>
                                    <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/tables/' . rawurlencode($tid) . '/delete'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-confirm="Archive table <?= htmlspecialchars((string) $t['label'], ENT_QUOTES, 'UTF-8') ?>?" data-confirm-label="Archive" class="inline-form">
                                        <?= Session::csrfField() ?>
                                        <button type="submit" class="btn btn-sm btn-ghost">Archive</button>
                                    </form>
                                </div>
                                <?php endif; ?>
                            </details>
                        </article>
                    <?php endforeach; ?>
                </div>
            </section>
        <?php endforeach; ?>
    <?php endif; ?>
<?php endif; ?>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
