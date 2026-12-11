<?php
declare(strict_types=1);

$title = $title ?? 'Waitlist Portal - Customer Portal';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/header.php';

use App\Core\Request;
?>
<div class="reference-page">
<h1 class="visually-hidden">Waitlist</h1>
<section class="ref-discover">
    <div class="ref-section-head">
        <div>
            <div class="ref-kicker dark">Live waitlist</div>
            <h2>Remote queue tracking.</h2>
            <p>Join the queue when every table is booked — we&rsquo;ll hold your spot and show your live position.</p>
        </div>
    </div>

    <section class="card">
        <div class="card-header">
            <h2>Live Waitlist Queue</h2>
            <span class="pill-badge status-pill--info">Remote Queue Tracking</span>
        </div>

        <?php if (isset($entry)): ?>
            <div class="grid-stats">
                <div class="stat-card">
                    <span class="stat-label">Queue Position</span>
                    <span class="stat-number stat-value-accent">#<?= (int) ($livePos ?? $entry['position']) ?></span>
                    <span class="pill-badge status-pill--warning">Status: <?= htmlspecialchars(strtoupper((string) $entry['status']), ENT_QUOTES, 'UTF-8') ?></span>
                </div>
                <div class="stat-card">
                    <span class="stat-label">Party Size</span>
                    <span class="stat-number"><?= (int) $entry['party_size'] ?> Guests</span>
                    <span class="subtitle"><?= htmlspecialchars((string) ($entry['restaurant_name'] ?? ''), ENT_QUOTES, 'UTF-8') ?></span>
                </div>
                <div class="stat-card">
                    <span class="stat-label">Est. Wait Time</span>
                    <span class="stat-number stat-value-success"><?= max(5, ((int) ($livePos ?? $entry['position'])) * 15) ?> mins</span>
                    <span class="subtitle">Joined: <?= htmlspecialchars(eims_format_pht_utc((string) ($entry['join_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></span>
                </div>
            </div>

            <div class="action-group">
                <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Browse Other Restaurants</a>
                <?php if (in_array(strtolower((string) ($entry['status'] ?? '')), ['waiting', 'notified'], true)): ?>
                <form method="POST" action="<?= htmlspecialchars(Request::url('/waitlist/' . urlencode((string) $entry['id']) . '/cancel'), ENT_QUOTES, 'UTF-8') ?>" class="inline-form" data-confirm="Leave the waitlist queue?">
                    <?= \App\Core\Session::csrfField() ?>
                    <button type="submit" class="btn-danger-outline">Leave Queue</button>
                </form>
                <?php endif; ?>
            </div>
        <?php else: ?>
            <form method="POST" action="<?= htmlspecialchars(Request::url('/waitlist/' . urlencode((string) ($restaurant['id'] ?? '')) . '/join'), ENT_QUOTES, 'UTF-8') ?>" class="waitlist-form">
                <?= \App\Core\Session::csrfField() ?>
                <div class="formgrid">
                    <div class="formgroup">
                        <label for="wl-email">Email address</label>
                        <input type="email" id="wl-email" name="customer_email" required class="form-control" placeholder="guest@example.com">
                    </div>
                    <div class="formgroup">
                        <label for="wl-party">Party size</label>
                        <select id="wl-party" name="party_size" class="form-control">
                            <?php for ($n = 1; $n <= 20; $n++): ?>
                                <option value="<?= $n ?>"<?= $n === 2 ? ' selected' : '' ?>><?= $n ?> <?= $n === 1 ? 'guest' : 'guests' ?></option>
                            <?php endfor; ?>
                        </select>
                    </div>
                    <?php if (!empty($zones)): ?>
                        <div class="formgroup">
                            <label for="wl-zone">Preferred seating zone (optional)</label>
                            <select id="wl-zone" name="preferred_zone" class="form-control">
                                <option value="">Any Zone</option>
                                <?php foreach ($zones as $zone): ?>
                                    <option value="<?= htmlspecialchars((string) $zone['id'], ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars((string) $zone['name'], ENT_QUOTES, 'UTF-8') ?></option>
                                <?php endforeach; ?>
                            </select>
                        </div>
                    <?php endif; ?>
                </div>
                <div class="action-group">
                    <button type="submit" class="btn-primary">Join Waitlist</button>
                    <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Cancel</a>
                </div>
            </form>
        <?php endif; ?>
    </section>
</section>
</div>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
