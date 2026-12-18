<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Reservations';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$isEdit = isset($res) && is_array($res);
?>
<?php if ($isEdit): ?>
    <?php $resId = (string) ($res['id'] ?? ''); ?>
    <div class="panel-head">
        <div>
            <h1>Edit reservation</h1>
            <p class="muted">Reference <span class="mono"><?= htmlspecialchars($resId, ENT_QUOTES, 'UTF-8') ?></span> · <span class="pill pill-<?= eims_status_class((string) $res['status']) ?>"><?= htmlspecialchars(ucfirst(str_replace('_', ' ', (string) $res['status'])), ENT_QUOTES, 'UTF-8') ?></span></p>
        </div>
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>">Back to queue</a>
    </div>
    <div class="panel">
        <dl class="kv">
            <dt>When (PHT)</dt><dd class="mono"><?= htmlspecialchars(eims_format_pht_utc((string) ($res['start_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></dd>
            <dt>Tables</dt><dd><?= htmlspecialchars((string) ($res['table_labels'] ?? 'Unassigned'), ENT_QUOTES, 'UTF-8') ?></dd>
            <dt>Guest email</dt><dd><?= htmlspecialchars((string) (($res['guest_email'] ?? '') ?: ($res['customer_email'] ?? '')), ENT_QUOTES, 'UTF-8') ?></dd>
        </dl>
        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode($orgId) . '/reservations/' . rawurlencode($resId) . '/update'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>">
            <?= Session::csrfField() ?>
            <div class="field-row">
                <div class="field">
                    <label for="res-party">Party size</label>
                    <input id="res-party" type="number" name="party_size" min="1" max="20" value="<?= (int) ($res['party_size'] ?? 1) ?>" required>
                </div>
                <div class="field">
                    <label for="res-status">Status</label>
                    <select id="res-status" name="status">
                        <?php $curStatus = (string) ($res['status'] ?? 'pending'); ?>
                        <?php foreach (['pending', 'confirmed', 'seated', 'cancelled'] as $st): ?>
                            <option value="<?= $st ?>"<?= $curStatus === $st ? ' selected' : '' ?>><?= htmlspecialchars(ucfirst($st), ENT_QUOTES, 'UTF-8') ?></option>
                        <?php endforeach; ?>
                    </select>
                </div>
            </div>
            <div class="field">
                <label for="res-notes">Notes</label>
                <textarea id="res-notes" name="notes" maxlength="2000"><?= htmlspecialchars((string) ($res['notes'] ?? ''), ENT_QUOTES, 'UTF-8') ?></textarea>
            </div>
            <div class="form-error" role="alert" hidden></div>
            <button type="submit" class="btn">Save reservation</button>
        </form>
    </div>
<?php else: ?>
    <?php
    $reservations = is_array($reservations ?? null) ? $reservations : [];
    $availableTables = is_array($availableTables ?? null) ? $availableTables : [];
    $date = (string) ($date ?? '');
    $status = (string) ($status ?? '');
    $q = (string) ($q ?? '');
    $page = (int) ($page ?? 1);
    $pages = (int) ($pages ?? 0);
    $total = (int) ($total ?? count($reservations));
    $pagerQuery = is_array($pagerQuery ?? null) ? $pagerQuery : [];
    $exportQuery = http_build_query(array_filter(['date' => $date, 'status' => $status]));
    $statuses = ['pending', 'confirmed', 'seated', 'completed', 'cancelled', 'no_show'];
    ?>
    <div class="panel-head">
        <div>
            <h1>Reservations</h1>
            <p class="muted"><?= $total ?> records in view. Transition bookings inline; every status change is audited.</p>
        </div>
        <div class="topbar-actions">
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/reservations/export') . ($exportQuery !== '' ? '?' . $exportQuery : ''), ENT_QUOTES, 'UTF-8') ?>">Export CSV</a>
            <button type="button" class="btn" data-drawer-target="reservation-new">New reservation</button>
        </div>
    </div>

    <form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>">
        <div class="field grow">
            <label for="rq">Search reference, email, notes</label>
            <input id="rq" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>">
        </div>
        <div class="field">
            <label for="rdate">Date (UTC)</label>
            <input id="rdate" type="date" name="date" value="<?= htmlspecialchars($date, ENT_QUOTES, 'UTF-8') ?>">
        </div>
        <div class="field">
            <label for="rstatus">Status</label>
            <select id="rstatus" name="status" data-auto-submit>
                <option value="">All statuses</option>
                <?php foreach ($statuses as $st): ?>
                    <option value="<?= $st ?>"<?= $status === $st ? ' selected' : '' ?>><?= htmlspecialchars(ucfirst(str_replace('_', ' ', $st)), ENT_QUOTES, 'UTF-8') ?></option>
                <?php endforeach; ?>
            </select>
        </div>
        <button type="submit" class="btn btn-secondary">Filter</button>
    </form>

    <?php if ($reservations === []): ?>
        <div class="empty-state">No reservations match this view.</div>
    <?php else: ?>
        <div class="table-wrap">
            <table class="data">
                <thead>
                    <tr>
                        <th>Reference</th>
                        <th>When (PHT)</th>
                        <th>Party</th>
                        <th>Guest</th>
                        <th>Tables</th>
                        <th>Status</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    <?php foreach ($reservations as $row): ?>
                        <?php
                        $rId = (string) $row['id'];
                        $rState = (string) ($row['status'] ?? 'pending');
                        $email = (string) (($row['guest_email'] ?? '') ?: ($row['customer_email'] ?? ''));
                        $terminal = in_array($rState, ['completed', 'cancelled', 'no_show'], true);
                        $base = '/admin/reservations/' . rawurlencode($rId);
                        ?>
                        <tr>
                            <td class="mono small"><?= htmlspecialchars($rId, ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="mono small"><?= htmlspecialchars(eims_format_pht_utc((string) ($row['start_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="mono"><?= (int) ($row['party_size'] ?? 0) ?></td>
                            <td class="small"><?= htmlspecialchars($email !== '' ? $email : 'Guest', ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="small"><?= htmlspecialchars((string) ($row['table_labels'] ?? 'Unassigned'), ENT_QUOTES, 'UTF-8') ?></td>
                            <td><span class="pill pill-<?= eims_status_class($rState) ?>"><?= htmlspecialchars(ucfirst(str_replace('_', ' ', $rState)), ENT_QUOTES, 'UTF-8') ?></span></td>
                            <td>
                                <div class="table-actions">
                                    <?php if ($rState === 'pending'): ?>
                                        <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/confirm'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form">
                                            <?= Session::csrfField() ?>
                                            <button type="submit" class="btn btn-sm">Confirm</button>
                                        </form>
                                    <?php elseif ($rState === 'confirmed'): ?>
                                        <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/seat'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form">
                                            <?= Session::csrfField() ?>
                                            <button type="submit" class="btn btn-sm">Seat</button>
                                        </form>
                                    <?php elseif ($rState === 'seated'): ?>
                                        <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/complete'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form" data-confirm="Complete this visit, release the tables, and settle the bill?" data-confirm-label="Complete">
                                            <?= Session::csrfField() ?>
                                            <button type="submit" class="btn btn-sm">Complete</button>
                                        </form>
                                    <?php endif; ?>
                                    <?php if (!$terminal): ?>
                                        <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/cancel'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form" data-confirm="Cancel this reservation and release its tables?" data-confirm-label="Cancel booking">
                                            <?= Session::csrfField() ?>
                                            <button type="submit" class="btn btn-sm btn-secondary">Cancel</button>
                                        </form>
                                        <form method="POST" action="<?= htmlspecialchars(Request::url($base . '/no-show'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form" data-confirm="Mark this guest as a no-show and release the tables?" data-confirm-label="Mark no-show">
                                            <?= Session::csrfField() ?>
                                            <button type="submit" class="btn btn-sm btn-ghost">No-show</button>
                                        </form>
                                    <?php endif; ?>
                                    <a class="btn btn-sm btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/restaurants/' . rawurlencode($orgId) . '/reservations/' . rawurlencode($rId) . '/edit'), ENT_QUOTES, 'UTF-8') ?>">Edit</a>
                                </div>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
        <?php if ($pages > 1): ?>
            <nav class="pagination" aria-label="Pagination">
                <?php for ($p = 1; $p <= $pages; $p++): ?>
                    <?php $qs = http_build_query(array_merge($pagerQuery, ['page' => $p])); ?>
                    <a href="<?= htmlspecialchars(Request::url('/admin/reservations') . '?' . $qs, ENT_QUOTES, 'UTF-8') ?>"<?= $p === $page ? ' class="current"' : '' ?>><?= $p ?></a>
                <?php endfor; ?>
            </nav>
        <?php endif; ?>
    <?php endif; ?>

    <div class="drawer-backdrop" id="reservation-new" hidden>
        <aside class="drawer wide" role="dialog" aria-modal="true" aria-labelledby="res-new-title">
            <div class="drawer-head">
                <h2 id="res-new-title">New reservation</h2>
                <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
            </div>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/reservations'), ENT_QUOTES, 'UTF-8') ?>">
                <?= Session::csrfField() ?>
                <div class="field">
                    <label for="nr-email">Guest email</label>
                    <input id="nr-email" type="email" name="customer_email" required>
                </div>
                <div class="field-row">
                    <div class="field">
                        <label for="nr-date">Date</label>
                        <input id="nr-date" type="date" name="date" required>
                    </div>
                    <div class="field">
                        <label for="nr-time">Time (PHT)</label>
                        <input id="nr-time" type="time" name="time" step="900" value="19:00" required>
                    </div>
                    <div class="field">
                        <label for="nr-party">Party size</label>
                        <input id="nr-party" type="number" name="party_size" min="1" max="20" value="2" required>
                    </div>
                </div>
                <fieldset class="field">
                    <legend class="small">Tables</legend>
                    <div class="table-selector">
                        <?php foreach ($availableTables as $tbl): ?>
                            <?php $tid = (string) $tbl['id']; ?>
                            <div class="table-option">
                                <input type="checkbox" name="table_ids[]" id="nt-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>" value="<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>">
                                <label for="nt-<?= htmlspecialchars($tid, ENT_QUOTES, 'UTF-8') ?>">
                                    <span class="mono"><?= htmlspecialchars((string) $tbl['label'], ENT_QUOTES, 'UTF-8') ?></span> · seats <?= (int) $tbl['capacity'] ?>
                                    <br><span class="small muted"><?= htmlspecialchars((string) ($tbl['zone_name'] ?? 'Dining room'), ENT_QUOTES, 'UTF-8') ?></span>
                                </label>
                            </div>
                        <?php endforeach; ?>
                    </div>
                </fieldset>
                <div class="field">
                    <label for="nr-notes">Notes</label>
                    <textarea id="nr-notes" name="notes" maxlength="2000"></textarea>
                </div>
                <div class="form-error" role="alert" hidden></div>
                <button type="submit" class="btn btn-block">Create reservation</button>
            </form>
        </aside>
    </div>
<?php endif; ?>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
