<?php

declare(strict_types=1);

/**
 * Shared party-size option-list modal (CSP-safe, driven by eims.js).
 *
 * Expects $partyMin, $partyMax, $selectedParty. Hooks:
 * [data-party-picker-open], [data-party-size], [data-party-display],
 * [data-party-picker-modal], [data-party-option], [data-party-done].
 */
$partyMin = max(1, (int) ($partyMin ?? 1));
$partyMax = max($partyMin, (int) ($partyMax ?? 20));
$selectedParty = max($partyMin, min($partyMax, (int) ($selectedParty ?? 2)));
?>
<div class="time-picker-modal party-picker-modal hidden" data-modal data-party-picker-modal role="dialog" aria-modal="true" aria-labelledby="party-picker-title">
    <div class="time-picker-panel party-picker-panel">
        <div class="time-picker-head">
            <h3 id="party-picker-title">Party size</h3>
            <button type="button" class="btn btn-secondary btn-sm time-picker-close" data-modal-close aria-label="Close party size picker">&times;</button>
        </div>
        <ul class="party-picker-list" data-party-list role="listbox" aria-label="Party size">
            <?php for ($n = $partyMin; $n <= $partyMax; $n++): ?>
                <li><button type="button" class="party-picker-item<?= $n === $selectedParty ? ' is-active' : '' ?>" data-party-option="<?= $n ?>" role="option" aria-selected="<?= $n === $selectedParty ? 'true' : 'false' ?>"><?= $n ?> <?= $n === 1 ? 'guest' : 'guests' ?></button></li>
            <?php endfor; ?>
        </ul>
        <div class="time-picker-foot">
            <button type="button" class="btn btn-sm" data-party-done>Done</button>
        </div>
    </div>
</div>
