<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;

$title = $title ?? 'Reviews';
require_once __DIR__ . '/../partials/restaurant_helpers.php';
require_once __DIR__ . '/../layouts/erp-header.php';

$orgId = (string) ($orgId ?? Session::get('tenant_id') ?? '');
$reviews = is_array($reviews ?? null) ? $reviews : [];
$notice = (string) (Session::get('review_flash_notice') ?? '');
Session::remove('review_flash_notice');
$pendingCount = 0;
foreach ($reviews as $rev) {
    if ((int) ($rev['approved'] ?? 0) === 0) {
        $pendingCount++;
    }
}
?>
<div class="panel-head">
    <div>
        <h1>Reviews</h1>
        <p class="muted"><?= count($reviews) ?> guest reviews · <?= $pendingCount ?> awaiting moderation.</p>
    </div>
</div>

<?php if ($notice !== ''): ?>
    <div class="alert alert-success" role="status"><?= htmlspecialchars($notice, ENT_QUOTES, 'UTF-8') ?></div>
<?php endif; ?>

<?php if ($reviews === []): ?>
    <div class="empty-state">No reviews submitted for this venue yet.</div>
<?php else: ?>
    <div class="card-grid">
        <?php foreach ($reviews as $rev): ?>
            <?php
            $rid = (string) $rev['id'];
            $approved = (int) ($rev['approved'] ?? 0) === 1;
            $rating = (int) ($rev['rating'] ?? 0);
            $reviewer = trim((string) ($rev['first_name'] ?? '') . ' ' . (string) ($rev['last_name'] ?? ''));
            if ($reviewer === '') {
                $reviewer = (string) (($rev['reviewer_email'] ?? '') ?: 'Guest');
            }
            $spam = !empty($rev['is_spam_suspect']);
            $responseText = (string) ($rev['restaurant_response'] ?? '');
            ?>
            <article class="review-card">
                <div class="panel-head">
                    <div>
                        <strong><?= htmlspecialchars($reviewer, ENT_QUOTES, 'UTF-8') ?></strong>
                        <div class="review-stars" aria-label="<?= $rating ?> out of 5 stars"><?= htmlspecialchars(eims_star_rating((float) $rating), ENT_QUOTES, 'UTF-8') ?></div>
                    </div>
                    <div class="topbar-actions">
                        <?php if ($spam): ?><span class="pill pill-cancelled">Spam risk</span><?php endif; ?>
                        <span class="pill pill-<?= $approved ? 'approved' : 'pending' ?>"><?= $approved ? 'Published' : 'Pending' ?></span>
                    </div>
                </div>
                <p><?= nl2br(htmlspecialchars((string) ($rev['comment'] ?? ''), ENT_QUOTES, 'UTF-8')) ?></p>
                <p class="small muted mono"><?= htmlspecialchars(eims_format_pht_utc((string) ($rev['created_at'] ?? '')), ENT_QUOTES, 'UTF-8') ?></p>
                <?php if ($responseText !== ''): ?>
                    <div class="response-box">
                        <strong class="small">Management response</strong>
                        <p class="small"><?= nl2br(htmlspecialchars($responseText, ENT_QUOTES, 'UTF-8')) ?></p>
                    </div>
                <?php endif; ?>
                <div class="table-actions">
                    <?php if (!$approved): ?>
                        <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/reviews/' . rawurlencode($rid) . '/approve'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/reviews'), ENT_QUOTES, 'UTF-8') ?>" data-success-message="Review approved and published." class="inline-form">
                            <?= Session::csrfField() ?>
                            <button type="submit" class="btn btn-sm">Approve</button>
                        </form>
                    <?php endif; ?>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/reviews/' . rawurlencode($rid) . '/reject'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/reviews'), ENT_QUOTES, 'UTF-8') ?>" data-confirm="Reject and remove this review?" data-confirm-label="Reject" data-success-message="Review rejected and removed." class="inline-form">
                        <?= Session::csrfField() ?>
                        <button type="submit" class="btn btn-sm btn-secondary">Reject</button>
                    </form>
                </div>
                <details class="inline-details small">
                    <summary><?= $responseText !== '' ? 'Update response' : 'Write response' ?></summary>
                    <form method="POST" action="<?= htmlspecialchars(Request::url('/admin/reviews/' . rawurlencode($rid) . '/reply'), ENT_QUOTES, 'UTF-8') ?>" data-async-form data-redirect="<?= htmlspecialchars(Request::url('/admin/reviews'), ENT_QUOTES, 'UTF-8') ?>" data-success-message="Management response published.">
                        <?= Session::csrfField() ?>
                        <div class="field">
                            <label for="resp-<?= htmlspecialchars($rid, ENT_QUOTES, 'UTF-8') ?>">Response</label>
                            <textarea id="resp-<?= htmlspecialchars($rid, ENT_QUOTES, 'UTF-8') ?>" name="response" maxlength="1000" required><?= htmlspecialchars($responseText, ENT_QUOTES, 'UTF-8') ?></textarea>
                        </div>
                        <div class="form-error" role="alert" hidden></div>
                        <button type="submit" class="btn btn-sm">Publish response</button>
                    </form>
                </details>
            </article>
        <?php endforeach; ?>
    </div>
<?php endif; ?>
<?php require_once __DIR__ . '/../layouts/erp-footer.php'; ?>
