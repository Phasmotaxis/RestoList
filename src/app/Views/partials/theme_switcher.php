<?php

declare(strict_types=1);

$currentTheme = isset($activeTheme) && in_array((string) $activeTheme, ['default', 'hiraya', 'katipunan', 'lyra'], true) ? (string) $activeTheme : 'default';
?>
<label class="sr-only" for="theme-select">Color theme</label>
<select id="theme-select" class="theme-select" data-theme-select aria-label="Color theme">
    <option value="default"<?= $currentTheme === 'default' ? ' selected' : '' ?>>Panlasang Pinoy (Warm Heritage)</option>
    <option value="hiraya"<?= $currentTheme === 'hiraya' ? ' selected' : '' ?>>Manila Bistro (Light)</option>
    <option value="katipunan"<?= $currentTheme === 'katipunan' ? ' selected' : '' ?>>Katipunan Grill (Rustic Smokehouse)</option>
    <option value="lyra"<?= $currentTheme === 'lyra' ? ' selected' : '' ?>>Midnight Salo-Salo (Dark)</option>
</select>
