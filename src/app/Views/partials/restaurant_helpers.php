<?php

declare(strict_types=1);

/**
 * Shared venue presentation helpers for the clean-room editorial UI.
 */

if (!function_exists('eims_restaurant_cover')) {
    /** Resolve a deterministic local SVG cover for a venue record. */
    function eims_restaurant_cover(array $restaurant, ?array &$usedImages = null): string
    {
        static $map = [
            'ember-rye' => 'ember', 'miso-modern' => 'miso', 'casa-verde' => 'verde',
            'tide-tamarind' => 'tide', 'ocho-coffee-lab' => 'ocho', 'saffron-courtyard' => 'saffron',
            'nori-ash' => 'nori', 'banawe-noodle-bar' => 'noodle',
        ];
        static $keys = ['ember', 'miso', 'verde', 'tide', 'ocho', 'saffron', 'nori', 'noodle'];
        $seed = strtolower(trim((string) ($restaurant['subdomain'] ?? $restaurant['id'] ?? 'venue')));
        $key = $map[$seed] ?? null;
        if ($key === null) {
            foreach ($map as $needle => $candidate) {
                if (str_contains($seed, $needle)) {
                    $key = $candidate;
                    break;
                }
            }
        }
        if ($key === null) {
            $key = $keys[abs(crc32($seed)) % count($keys)];
        }
        if ($usedImages !== null) {
            $base = $key;
            $i = 0;
            while (isset($usedImages['/assets/images/covers/' . $key . '.svg'])) {
                $i++;
                $key = $keys[(array_search($base, $keys, true) + $i) % count($keys)];
            }
            $usedImages['/assets/images/covers/' . $key . '.svg'] = true;
        }
        return '/assets/images/covers/' . $key . '.svg';
    }
}

if (!function_exists('eims_price_tier')) {
    function eims_price_tier(array $restaurant): string
    {
        if (isset($restaurant['price_tier']) && is_numeric($restaurant['price_tier'])) {
            $tier = max(1, min(4, (int) $restaurant['price_tier']));
            return str_repeat('₱', $tier);
        }
        $seed = (string) ($restaurant['subdomain'] ?? $restaurant['name'] ?? '');
        return str_repeat('₱', 1 + (abs(crc32($seed)) % 3));
    }
}

if (!function_exists('eims_tz_pht')) {
    function eims_tz_pht(): \DateTimeZone
    {
        return new \DateTimeZone('Asia/Manila');
    }
}

if (!function_exists('eims_format_pht_utc')) {
    function eims_format_pht_utc(?string $utcDateTime): string
    {
        $raw = trim((string) $utcDateTime);
        if ($raw === '') {
            return '';
        }
        try {
            $dt = new \DateTime(str_replace('T', ' ', $raw), new \DateTimeZone('UTC'));
            return $dt->setTimezone(eims_tz_pht())->format('M j, Y · g:i A');
        } catch (\Throwable $e) {
            return $raw;
        }
    }
}

if (!function_exists('eims_star_rating')) {
    function eims_star_rating(float $rating): string
    {
        $full = max(0, min(5, (int) round($rating)));
        return str_repeat('★', $full) . str_repeat('☆', 5 - $full);
    }
}

if (!function_exists('eims_format_centavos')) {
    function eims_format_centavos(int|string|null $centavos): string
    {
        return '₱' . number_format(((int) $centavos) / 100, 2);
    }
}

if (!function_exists('eims_status_class')) {
    function eims_status_class(string $status): string
    {
        $s = strtolower(trim($status));
        $map = [
            'available' => 'available', 'completed' => 'completed', 'approved' => 'approved', 'confirmed' => 'confirmed',
            'reserved' => 'reserved', 'pending' => 'pending', 'waiting' => 'waiting',
            'occupied' => 'occupied', 'seated' => 'seated', 'active' => 'active',
            'cleaning' => 'cleaning', 'turnaround' => 'turnaround', 'cancelled' => 'cancelled', 'canceled' => 'cancelled',
            'suspended' => 'suspended', 'inactive' => 'inactive', 'unavailable' => 'unavailable', 'maintenance' => 'unavailable',
            'rejected' => 'rejected', 'no-show' => 'no-show', 'no_show' => 'no-show',
        ];
        return $map[$s] ?? 'neutral';
    }
}
