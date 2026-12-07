<?php
$title = $title ?? 'Waitlist Portal - Customer Portal';
require_once __DIR__ . '/../layouts/header.php';
?>
<section class="card">
    <div class="card-header">
        <h2>Live Waitlist Queue</h2>
        <span class="pill-badge status-pill--info">Remote Queue Tracking</span>
    </div>
    <p class="subtitle">Remote queue registration and live position tracking.</p>

    <?php if (isset($entry)): ?>
        <div class="grid-stats">
            <div class="stat-card">
                <span class="stat-label">Queue Position</span>
                <span class="stat-number stat-value-accent">#<?= (int) ($livePos ?? $entry['position']) ?></span>
                <span class="pill-badge status-pill--warning">Status: <?= htmlspecialchars(strtoupper($entry['status']), ENT_QUOTES, 'UTF-8') ?></span>
            </div>
            <div class="stat-card">
                <span class="stat-label">Party Size</span>
                <span class="stat-number"><?= (int) $entry['party_size'] ?> Guests</span>
                <span class="subtitle"><?= htmlspecialchars($entry['restaurant_name'] ?? '', ENT_QUOTES, 'UTF-8') ?></span>
            </div>
            <div class="stat-card">
                <span class="stat-label">Est. Wait Time</span>
                <span class="stat-number stat-value-success"><?= max(5, ((int) ($livePos ?? $entry['position'])) * 15) ?> mins</span>
                <span class="subtitle">Joined: <?= htmlspecialchars($entry['join_at'], ENT_QUOTES, 'UTF-8') ?></span>
            </div>
        </div>

        <div class="action-group">
            <a href="<?= htmlspecialchars(\App\Core\Request::url('/discover'), ENT_QUOTES, 'UTF-8') ?>" class="btn-primary">Browse Other Restaurants</a>
            <form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/waitlist/' . urlencode($entry['id']) . '/cancel'), ENT_QUOTES, 'UTF-8') ?>" onsubmit="return confirm('Leave waitlist queue?');" class="inline-form">
                <?= \App\Core\Session::csrfField() ?>
                <button type="submit" class="btn-danger-outline">Leave Queue</button>
            </form>
        </div>
    <?php else: ?>
        <form method="POST" action="<?= htmlspecialchars(\App\Core\Request::url('/waitlist/' . urlencode($restaurant['id'] ?? '') . '/join'), ENT_QUOTES, 'UTF-8') ?>" class="waitlist-form">
            <?= \App\Core\Session::csrfField() ?>
            <div class="grid-form">
                <div class="form-group">
                    <label for="wl-email" class="form-label">Email Address</label>
                    <input type="email" id="wl-email" name="customer_email" required class="form-control" placeholder="guest@example.com">
                </div>
                <div class="form-group">
                    <label for="wl-party" class="form-label">Party Size</label>
                    <input type="number" id="wl-party" name="party_size" min="1" max="20" required value="2" class="form-control">
                </div>
                <?php if (!empty($zones)): ?>
                    <div class="form-group">
                        <label for="wl-zone" class="form-label">Preferred Seating Zone (Optional)</label>
                        <select id="wl-zone" name="preferred_zone" class="form-control">
                            <option value="">Any Zone</option>
                            <?php foreach ($zones as $zone): ?>
                                <option value="<?= htmlspecialchars($zone['id'], ENT_QUOTES, 'UTF-8') ?>"><?= htmlspecialchars($zone['name'], ENT_QUOTES, 'UTF-8') ?></option>
                            <?php endforeach; ?>
                        </select>
                    </div>
                <?php endif; ?>
            </div>
            <div class="action-group">
                <button type="submit" class="btn-primary">Join Waitlist</button>
                <a href="<?= htmlspecialchars(\App\Core\Request::url('/discover'), ENT_QUOTES, 'UTF-8') ?>" class="btn-secondary">Cancel</a>
            </div>
        </form>
    <?php endif; ?>
</section>
<?php
require_once __DIR__ . '/../layouts/footer.php';
?>
