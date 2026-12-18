<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$is86Board = !isset($categories);
$title = $title ?? ($is86Board ? '86 Board' : 'Menu');
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$items = is_array($items ?? null) ? $items : [];
$categories = $is86Board ? [] : (is_array($categories ?? null) ? $categories : []);
$orgName = (string) ($orgName ?? '');
$q = (string) ($q ?? '');
$category = (string) ($category ?? '');
?>
<?php if ($is86Board): ?>
    <div class="panel-head">
        <div>
            <h1>86 Board</h1>
            <p class="muted">Items currently marked unavailable for service. Restore when stock returns.</p>
        </div>
        <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>">Full menu</a>
    </div>
    <?php if ($items === []): ?>
        <div class="empty-state">Nothing is 86 right now. Every menu item is available.</div>
    <?php else: ?>
        <div class="table-wrap">
            <table class="data">
                <thead>
                    <tr><th>Item</th><th>Category</th><th>Price</th><th>Status</th><th>Actions</th></tr>
                </thead>
                <tbody>
                    <?php foreach ($items as $item): ?>
                        <?php $iid = (string) $item['id']; ?>
                        <tr>
                            <td><strong><?= htmlspecialchars((string) $item['name'], ENT_QUOTES, 'UTF-8') ?></strong><br><span class="small muted"><?= htmlspecialchars((string) ($item['description'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span></td>
                            <td class="small"><?= htmlspecialchars((string) ($item['category'] ?? 'Mains'), ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="mono"><?= htmlspecialchars(eims_format_centavos($item['price_centavos'] ?? 0), ENT_QUOTES, 'UTF-8') ?></td>
                            <td><span class="pill pill-cancelled">86</span></td>
                            <td>
                                <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/menu/' . rawurlencode($iid) . '/toggle-86'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form">
                                    <?= Session::csrfField() ?>
                                    <button type="submit" class="btn btn-sm">Restore</button>
                                </form>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>
<?php else: ?>
    <div class="panel-head">
        <div>
            <h1>Menu</h1>
            <p class="muted"><?= htmlspecialchars($orgName !== '' ? $orgName : 'Venue', ENT_QUOTES, 'UTF-8') ?> · <?= count($items) ?> items on record. Changes publish to the public venue page immediately.</p>
        </div>
        <div class="topbar-actions">
            <a class="btn btn-secondary" href="<?= htmlspecialchars(Request::url('/admin/menu/86'), ENT_QUOTES, 'UTF-8') ?>">86 board</a>
            <button type="button" class="btn" data-drawer-target="menu-add">Add item</button>
        </div>
    </div>

    <form class="filter-bar" method="GET" action="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>">
        <div class="field grow">
            <label for="mq">Search menu</label>
            <input id="mq" type="search" name="q" value="<?= htmlspecialchars($q, ENT_QUOTES, 'UTF-8') ?>">
        </div>
        <div class="field">
            <label for="mcat">Category</label>
            <select id="mcat" name="category" data-auto-submit>
                <option value="">All categories</option>
                <?php foreach ($categories as $cat): ?>
                    <option value="<?= htmlspecialchars($cat, ENT_QUOTES, 'UTF-8') ?>"<?= $category === $cat ? ' selected' : '' ?>><?= htmlspecialchars($cat, ENT_QUOTES, 'UTF-8') ?></option>
                <?php endforeach; ?>
            </select>
        </div>
        <button type="submit" class="btn btn-secondary">Filter</button>
    </form>

    <?php if ($items === []): ?>
        <div class="empty-state">No menu items match this view.</div>
    <?php else: ?>
        <div class="table-wrap">
            <table class="data">
                <thead>
                    <tr><th>Item</th><th>Category</th><th>Price</th><th>Status</th><th>Actions</th></tr>
                </thead>
                <tbody>
                    <?php foreach ($items as $item): ?>
                        <?php
                        $iid = (string) $item['id'];
                        $available = ((int) ($item['is_available'] ?? 1)) === 1;
                        $tags = array_filter([(string) ($item['dietary_tags'] ?? ''), (string) ($item['allergen_tags'] ?? '')]);
                        ?>
                        <tr>
                            <td>
                                <strong><?= htmlspecialchars((string) $item['name'], ENT_QUOTES, 'UTF-8') ?></strong>
                                <br><span class="small muted"><?= htmlspecialchars((string) ($item['description'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                                <?php if ($tags !== []): ?>
                                    <br><span class="small muted"><?= htmlspecialchars(implode(' · ', $tags), ENT_QUOTES, 'UTF-8') ?></span>
                                <?php endif; ?>
                            </td>
                            <td class="small"><?= htmlspecialchars((string) ($item['category'] ?? 'Mains'), ENT_QUOTES, 'UTF-8') ?></td>
                            <td class="mono"><?= htmlspecialchars(eims_format_centavos($item['price_centavos'] ?? 0), ENT_QUOTES, 'UTF-8') ?></td>
                            <td><span class="pill pill-<?= $available ? 'available' : 'cancelled' ?>"><?= $available ? 'Available' : '86' ?></span></td>
                            <td>
                                <div class="table-actions">
                                    <button type="button" class="btn btn-sm btn-secondary"
                                        data-menu-edit
                                        data-id="<?= htmlspecialchars($iid, ENT_QUOTES, 'UTF-8') ?>"
                                        data-name="<?= htmlspecialchars((string) $item['name'], ENT_QUOTES, 'UTF-8') ?>"
                                        data-description="<?= htmlspecialchars((string) ($item['description'] ?? ''), ENT_QUOTES, 'UTF-8') ?>"
                                        data-price="<?= (int) ($item['price_centavos'] ?? 0) ?>"
                                        data-category="<?= htmlspecialchars((string) ($item['category'] ?? 'Mains'), ENT_QUOTES, 'UTF-8') ?>"
                                        data-dietary-tags="<?= htmlspecialchars((string) ($item['dietary_tags'] ?? ''), ENT_QUOTES, 'UTF-8') ?>"
                                        data-allergen-tags="<?= htmlspecialchars((string) ($item['allergen_tags'] ?? ''), ENT_QUOTES, 'UTF-8') ?>"
                                        data-action="<?= htmlspecialchars(Request::url('/admin/menu/' . rawurlencode($iid) . '/update'), ENT_QUOTES, 'UTF-8') ?>">Edit</button>
                                    <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/menu/' . rawurlencode($iid) . '/toggle-86'), ENT_QUOTES, 'UTF-8') ?>" data-async-form class="inline-form">
                                        <?= Session::csrfField() ?>
                                        <?php if ($available): ?>
                                            <label class="sr-only" for="r86-<?= htmlspecialchars($iid, ENT_QUOTES, 'UTF-8') ?>">86 reason</label>
                                            <input id="r86-<?= htmlspecialchars($iid, ENT_QUOTES, 'UTF-8') ?>" class="input-narrow" type="text" name="reason" placeholder="Reason">
                                            <button type="submit" class="btn btn-sm btn-ghost">86</button>
                                        <?php else: ?>
                                            <button type="submit" class="btn btn-sm">Restore</button>
                                        <?php endif; ?>
                                    </form>
                                    <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/menu/' . rawurlencode($iid) . '/delete'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-confirm="Archive <?= htmlspecialchars((string) $item['name'], ENT_QUOTES, 'UTF-8') ?>?" data-confirm-label="Archive" class="inline-form">
                                        <?= Session::csrfField() ?>
                                        <button type="submit" class="btn btn-sm btn-ghost">Archive</button>
                                    </form>
                                </div>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    <?php endif; ?>

    <div class="drawer-backdrop" id="menu-add" hidden>
        <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="menu-add-title">
            <div class="drawer-head">
                <h2 id="menu-add-title">Add menu item</h2>
                <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
            </div>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>">
                <?= Session::csrfField() ?>
                <div class="field">
                    <label for="ma-name">Name</label>
                    <input id="ma-name" type="text" name="name" maxlength="120" required>
                </div>
                <div class="field">
                    <label for="ma-desc">Description</label>
                    <textarea id="ma-desc" name="description" maxlength="500"></textarea>
                </div>
                <div class="field-row">
                    <div class="field">
                        <label for="ma-price">Price (PHP)</label>
                        <input id="ma-price" type="number" name="price" min="0" step="0.01" required>
                    </div>
                    <div class="field">
                        <label for="ma-cat">Category</label>
                        <input id="ma-cat" type="text" name="category" maxlength="60" value="Mains">
                    </div>
                </div>
                <div class="field-row">
                    <div class="field">
                        <label for="ma-diet">Dietary tags</label>
                        <input id="ma-diet" type="text" name="dietary_tags" maxlength="120">
                    </div>
                    <div class="field">
                        <label for="ma-allergen">Allergen tags</label>
                        <input id="ma-allergen" type="text" name="allergen_tags" maxlength="120">
                    </div>
                </div>
                <div class="form-error" role="alert" hidden></div>
                <button type="submit" class="btn btn-block">Create item</button>
            </form>
        </aside>
    </div>

    <div class="drawer-backdrop" id="menu-edit-drawer" hidden>
        <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="menu-edit-title">
            <div class="drawer-head">
                <h2 id="menu-edit-title">Edit menu item</h2>
                <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
            </div>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/menu'), ENT_QUOTES, 'UTF-8') ?>">
                <?= Session::csrfField() ?>
                <input type="hidden" data-menu-field="id" name="id" value="">
                <div class="field">
                    <label for="me-name">Name</label>
                    <input id="me-name" type="text" name="name" data-menu-field="name" maxlength="120" required>
                </div>
                <div class="field">
                    <label for="me-desc">Description</label>
                    <textarea id="me-desc" name="description" data-menu-field="description" maxlength="500"></textarea>
                </div>
                <div class="field-row">
                    <div class="field">
                        <label for="me-price">Price (PHP)</label>
                        <input id="me-price" type="number" name="price" data-menu-field="price" min="0" step="0.01" required>
                    </div>
                    <div class="field">
                        <label for="me-cat">Category</label>
                        <input id="me-cat" type="text" name="category" data-menu-field="category" maxlength="60">
                    </div>
                </div>
                <div class="field-row">
                    <div class="field">
                        <label for="me-diet">Dietary tags</label>
                        <input id="me-diet" type="text" name="dietary_tags" data-menu-field="dietary_tags" maxlength="120">
                    </div>
                    <div class="field">
                        <label for="me-allergen">Allergen tags</label>
                        <input id="me-allergen" type="text" name="allergen_tags" data-menu-field="allergen_tags" maxlength="120">
                    </div>
                </div>
                <div class="form-error" role="alert" hidden></div>
                <button type="submit" class="btn btn-block">Save changes</button>
            </form>
        </aside>
    </div>
<?php endif; ?>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
