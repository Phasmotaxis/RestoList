<?php

declare(strict_types=1);

// Shared ERP pager. Expects: $page (0-based int), $totalPages (int), $totalCount (int),
// $pageSize (int), $pagerQuery (array of extra GET params to preserve, without 'page').
$totalPages = (int) ($totalPages ?? 0);
if ($totalPages <= 1) {
    return;
}
$page = max(0, (int) ($page ?? 0));
$totalCount = (int) ($totalCount ?? 0);
$pageSize = max(1, (int) ($pageSize ?? 50));
$pagerQuery = is_array($pagerQuery ?? null) ? $pagerQuery : [];
unset($pagerQuery['page']);

$from = $totalCount === 0 ? 0 : $page * $pageSize + 1;
$to = min($totalCount, ($page + 1) * $pageSize);

$pagerHref = static function (int $targetPage) use ($pagerQuery): string {
    $qs = http_build_query($pagerQuery + ['page' => $targetPage]);
    return '?' . $qs;
};
?>
<nav class="erp-pager" aria-label="Pagination">
    <p class="erp-pager-summary">Showing <?= $from ?>&ndash;<?= $to ?> of <?= $totalCount ?> entries</p>
    <div class="erp-pager-links">
        <?php if ($page > 0): ?>
            <a class="btn-secondary erp-pager-btn" href="<?= htmlspecialchars($pagerHref($page - 1), ENT_QUOTES, 'UTF-8') ?>">&larr; Previous</a>
        <?php endif; ?>
        <?php
        $winStart = max(0, $page - 2);
        $winEnd = min($totalPages - 1, $page + 2);
        for ($i = $winStart; $i <= $winEnd; $i++):
            $isCurrent = $i === $page;
        ?>
            <a class="erp-pager-num<?= $isCurrent ? ' is-current' : '' ?>" href="<?= htmlspecialchars($pagerHref($i), ENT_QUOTES, 'UTF-8') ?>"<?= $isCurrent ? ' aria-current="page"' : '' ?>><?= $i + 1 ?></a>
        <?php endfor; ?>
        <?php if ($page < $totalPages - 1): ?>
            <a class="btn-secondary erp-pager-btn" href="<?= htmlspecialchars($pagerHref($page + 1), ENT_QUOTES, 'UTF-8') ?>">Next &rarr;</a>
        <?php endif; ?>
    </div>
</nav>
