<?php

declare(strict_types=1);

namespace App\Services;

/**
 * Small helper for consistent JSON/HTML maintenance responses.
 */
class PlatformLockdown
{
    public static function isMaintenance(): bool
    {
        return PlatformSettingsService::get('maintenance_mode', 0) === 1;
    }
}
