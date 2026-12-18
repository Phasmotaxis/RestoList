<?php

declare(strict_types=1);

/**
 * Shared hour + 15-minute window time-picker modal (CSP-safe, driven by eims.js).
 *
 * Expects $hourStart, $hourEnd, $selectedHour, $selectedMinute. Hooks:
 * [data-time-picker-open], [data-book-time], [data-time-display],
 * [data-time-picker-modal], [data-picker-hour], [data-picker-minute],
 * [data-time-picker-done].
 */
$hourStart = max(0, (int) ($hourStart ?? 9));
$hourEnd = min(23, max($hourStart, (int) ($hourEnd ?? 22)));
$selectedHour = max($hourStart, min($hourEnd, (int) ($selectedHour ?? 19)));
$selectedMinute = in_array((int) ($selectedMinute ?? 0), [0, 15, 30, 45], true) ? (int) ($selectedMinute ?? 0) : 0;
?>
<div class="time-picker-modal hidden" data-modal data-time-picker-modal role="dialog" aria-modal="true" aria-labelledby="time-picker-title">
    <div class="time-picker-panel">
        <div class="time-picker-head">
            <h3 id="time-picker-title">Pick a time</h3>
            <button type="button" class="btn btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close time picker">&times;</button>
        </div>
        <div class="time-picker-columns">
            <div class="time-picker-col">
                <p class="time-picker-col-label">Hour</p>
                <ul class="time-picker-list" data-picker-hours role="listbox" aria-label="Hour">
                    <?php for ($h = $hourStart; $h <= $hourEnd; $h++): ?>
                        <li><button type="button" class="time-picker-item<?= $h === $selectedHour ? ' is-active' : '' ?>" data-picker-hour="<?= sprintf('%02d', $h) ?>"><?= sprintf('%d %s', ($h % 12 === 0 ? 12 : $h % 12), $h < 12 ? 'AM' : 'PM') ?></button></li>
                    <?php endfor; ?>
                </ul>
            </div>
            <div class="time-picker-col">
                <p class="time-picker-col-label">15-minute window</p>
                <ul class="time-picker-list" data-picker-minutes role="listbox" aria-label="Minute window">
                    <?php foreach ([0 => '00', 1 => '15', 2 => '30', 3 => '45'] as $bucket => $label): ?>
                        <li><button type="button" class="time-picker-item<?= $bucket * 15 === $selectedMinute ? ' is-active' : '' ?>" data-picker-minute="<?= $label ?>">:<?= $label ?> <span class="time-picker-sub">(<?= $label ?>&ndash;<?= str_pad((string) ($bucket * 15 + 14), 2, '0', STR_PAD_LEFT); ?> min)</span></button></li>
                    <?php endforeach; ?>
                </ul>
            </div>
        </div>
        <div class="time-picker-foot">
            <button type="button" class="btn btn-sm" data-time-picker-done>Done</button>
        </div>
    </div>
</div>
