<?php

declare(strict_types=1);

/**
 * Shared B2C restaurant presentation helpers.
 *
 * Maps a restaurant record (as produced by DiscoveryController) onto the
 * local culinary photo set shipped in /assets/images/. Matching is
 * keyword-based so it works for any tenant seeded later; unknown venues
 * fall back to the generic Filipino dining cover.
 */

if (!function_exists('eims_restaurant_cover')) {
    /**
     * Resolve a local cover image path for a restaurant card/detail view.
     *
     * @param array<string, mixed> $restaurant Restaurant row or view model.
     * @return string Root-relative asset path (always a local file).
     */
    function eims_restaurant_cover(array $restaurant): string
    {
        $haystack = mb_strtolower(
            implode(' ', array_filter([
                (string) ($restaurant['name'] ?? ''),
                (string) ($restaurant['subdomain'] ?? ''),
                (string) ($restaurant['cuisine'] ?? ''),
            ]))
        );

        // Order matters: specific cuisine keywords must precede generic ones
        // (e.g. 'samgyup sa farm' must hit samgyup before 'farm', and
        // 'pandesal' must precede 'kape' for 'Kape Pandesal' names).
        $map = [
            'kokok' => '/assets/images/kokok.jpg',
            'inasal' => '/assets/images/inasal.jpg',
            'adobo' => '/assets/images/adobo.jpg',
            'lechon' => '/assets/images/lechon.jpg',
            'sisig' => '/assets/images/sisig.jpg',
            'pandesal' => '/assets/images/pandesal.jpg',
            'silog' => '/assets/images/silog.jpg',
            'pancit' => '/assets/images/pancit.jpg',
            'noodle' => '/assets/images/pancit.jpg',
            'kare' => '/assets/images/kare-kare.jpg',
            'sinigang' => '/assets/images/sinigang.jpg',
            'bulalo' => '/assets/images/bulalo.jpg',
            'tinola' => '/assets/images/bulalo.jpg',
            'kakanin' => '/assets/images/kakanin.jpg',
            'bibingka' => '/assets/images/kakanin.jpg',
            'flan' => '/assets/images/flan.jpg',
            'turon' => '/assets/images/turon.jpg',
            'korean fried' => '/assets/images/kfc.jpg',
            'fried chicken' => '/assets/images/kfc.jpg',
            'chimaek' => '/assets/images/kfc.jpg',
            'isaw' => '/assets/images/skewers.jpg',
            'seafood' => '/assets/images/seafood.jpg',
            'fish' => '/assets/images/seafood.jpg',
            'bangus' => '/assets/images/seafood.jpg',
            'ihaw' => '/assets/images/skewers.jpg',
            'halo' => '/assets/images/halo-halo.jpg',
            'wing' => '/assets/images/wings.jpg',
            'samgyup' => '/assets/images/samgyup.jpg',
            'samg' => '/assets/images/samgyup.jpg',
            'bulgogi' => '/assets/images/samgyup.jpg',
            'korean bbq' => '/assets/images/samgyup.jpg',
            'bbq' => '/assets/images/skewers.jpg',
            'kape' => '/assets/images/coffee.jpg',
            'kapehan' => '/assets/images/coffee.jpg',
            'coffee' => '/assets/images/coffee.jpg',
            'kapeng' => '/assets/images/coffee.jpg',
            'koffee' => '/assets/images/coffee.jpg',
            'barako' => '/assets/images/coffee.jpg',
            'grill' => '/assets/images/inasal.jpg',
            'smokehouse' => '/assets/images/inasal.jpg',
            'carinderia' => '/assets/images/adobo.jpg',
            'dos tres' => '/assets/images/adobo.jpg',
            'kripy' => '/assets/images/lechon.jpg',
            'papi' => '/assets/images/lechon.jpg',
            'bistro' => '/assets/images/filipino-dining.jpg',
            'cafe' => '/assets/images/filipino-dining.jpg',
            'farm' => '/assets/images/adobo.jpg',
        ];

        foreach ($map as $needle => $path) {
            if (str_contains($haystack, $needle)) {
                return $path;
            }
        }

        return '/assets/images/filipino-dining.jpg';
    }
}

if (!function_exists('eims_price_tier')) {
    /**
     * Derive a display price tier (₱/₱₱/₱₱₱) from the restaurant name as a
     * lightweight hint. Real pricing lives in menu_items; this is decorative.
     *
     * @param array<string, mixed> $restaurant
     */
    function eims_price_tier(array $restaurant): string
    {
        $name = mb_strtolower((string) ($restaurant['name'] ?? ''));
        if (str_contains($name, 'kape') || str_contains($name, 'pandesal')) {
            return '₱₱₱';
        }
        if (str_contains($name, 'wings') || str_contains($name, 'samgyup') || str_contains($name, 'farm')) {
            return str_contains($name, 'wings') ? '₱' : '₱₱₱';
        }
        return '₱₱';
    }
}

if (!function_exists('eims_tz_pht')) {
    /**
     * Shared Asia/Manila timezone for diner-facing time display (PHT = UTC+8).
     */
    function eims_tz_pht(): \DateTimeZone
    {
        return new \DateTimeZone('Asia/Manila');
    }
}

if (!function_exists('eims_format_pht_utc')) {
    /**
     * Format a stored UTC timestamp for diners in Philippine time.
     * Accepts 'Y-m-d H:i:s' or 'Y-m-d\TH:i[:s]' input; returns e.g.
     * "Dec 10, 2026 · 7:00 PM". Returns the raw input on parse failure.
     */
    function eims_format_pht_utc(?string $utcDateTime): string
    {
        $raw = trim((string) $utcDateTime);
        if ($raw === '') {
            return '';
        }
        try {
            $normalized = str_replace('T', ' ', $raw);
            $dt = new \DateTime($normalized, new \DateTimeZone('UTC'));
            $pht = $dt->setTimezone(eims_tz_pht());
            return $pht->format('M j, Y') . ' · ' . $pht->format('g:i A');
        } catch (\Throwable $e) {
            return $raw;
        }
    }
}

if (!function_exists('eims_star_rating')) {
    /**
     * Render a star glyph string for a 0-5 rating.
     */
    function eims_star_rating(float $rating): string
    {
        $full = (int) round($rating);
        $full = max(0, min(5, $full));
        return str_repeat('★', $full) . str_repeat('☆', 5 - $full);
    }
}
