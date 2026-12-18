<?php

declare(strict_types=1);

/**
 * Shared calendar date-picker modal (CSP-safe, driven by eims.js).
 *
 * Hooks: [data-date-picker-open], [data-book-date], [data-date-display],
 * [data-date-picker-modal], [data-date-prev|next], [data-date-grid],
 * [data-date-day], [data-date-done]. The owning hidden date input must carry
 * data-min-date="YYYY-MM-DD". Render at most once per page.
 */
?>
<div class="time-picker-modal date-picker-modal hidden" data-modal data-date-picker-modal role="dialog" aria-modal="true" aria-labelledby="date-picker-title">
    <div class="time-picker-panel date-picker-panel">
        <div class="time-picker-head">
            <h3 id="date-picker-title">Pick a date</h3>
            <button type="button" class="btn btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close date picker">&times;</button>
        </div>
        <div class="date-picker-nav">
            <button type="button" class="date-picker-nav-btn" data-date-prev aria-label="Previous month">&#8249;</button>
            <span class="date-picker-month" data-date-month-label></span>
            <button type="button" class="date-picker-nav-btn" data-date-next aria-label="Next month">&#8250;</button>
        </div>
        <div class="date-picker-weekdays" aria-hidden="true">
            <span>Su</span><span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span>
        </div>
        <div class="date-picker-grid" data-date-grid role="grid" aria-label="Choose a date"></div>
        <div class="time-picker-foot">
            <button type="button" class="btn btn-sm" data-date-done>Done</button>
        </div>
    </div>
</div>
