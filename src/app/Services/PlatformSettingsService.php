<?php

declare(strict_types=1);

namespace App\Services;

use App\Core\Database;

/**
 * Typed access to platform-wide reservation policy settings.
 */
class PlatformSettingsService
{
    private const DEFAULTS = [
        'advance_booking_days' => 30,
        'cancellation_cutoff_hours' => 2,
        'auto_confirm' => 0,
        'maintenance_mode' => 0,
    ];

    public static function all(): array
    {
        $settings = self::DEFAULTS;
        try {
            $rows = Database::executeQuery('SELECT setting_key, setting_value FROM platform_settings')->fetchAll();
            foreach ($rows as $row) {
                $key = (string) ($row['setting_key'] ?? '');
                if (array_key_exists($key, $settings)) {
                    $settings[$key] = (int) $row['setting_value'];
                }
            }
        } catch (\Throwable $e) {
            // Fall back to defaults when migration has not been applied.
        }
        return $settings;
    }

    public static function get(string $key, int $default = 0): int
    {
        $settings = self::all();
        return array_key_exists($key, $settings) ? (int) $settings[$key] : $default;
    }

    public static function set(string $key, int $value): void
    {
        if (!array_key_exists($key, self::DEFAULTS)) {
            throw new \InvalidArgumentException('Unknown platform setting');
        }
        $existing = Database::executeQuery(
            'SELECT setting_key FROM platform_settings WHERE setting_key = :k',
            ['k' => $key]
        )->fetch();
        if ($existing) {
            Database::executeQuery(
                'UPDATE platform_settings SET setting_value = :v, updated_at = CURRENT_TIMESTAMP WHERE setting_key = :k',
                ['v' => (string) $value, 'k' => $key]
            );
            return;
        }
        Database::executeQuery(
            'INSERT INTO platform_settings (setting_key, setting_value) VALUES (:k, :v)',
            ['k' => $key, 'v' => (string) $value]
        );
    }

    public static function update(array $values): array
    {
        foreach ($values as $key => $value) {
            if (array_key_exists($key, self::DEFAULTS)) {
                self::set($key, (int) $value);
            }
        }
        return self::all();
    }
}
