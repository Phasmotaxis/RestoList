<?php

declare(strict_types=1);

/**
 * Shared venue presentation helpers for the clean-room editorial UI.
 */

if (!function_exists('eims_restaurant_cover')) {
    /**
     * Resolve a local Wikimedia Commons food photo for a venue record.
     * Credits and licenses live in /assets/images/ATTRIBUTION.txt.
     */
    function eims_restaurant_cover(array $restaurant, ?array &$usedImages = null): string
    {
        $subdomain = mb_strtolower(trim((string) ($restaurant['subdomain'] ?? '')));

        static $partnerCovers = [
            'kokoks' => '/assets/images/kokok.jpg',
            'dos-tres' => '/assets/images/sinigang.jpg',
            'kripy-papi' => '/assets/images/lechon.jpg',
            'kape-pandesal' => '/assets/images/pandesal.jpg',
            'on-d-wings' => '/assets/images/wings.jpg',
            'samgyup-farm' => '/assets/images/samgyup.jpg',
            'hiraya-bistro' => '/assets/images/filipino-dining.jpg',
            'katipunan-grill' => '/assets/images/inasal.jpg',
            'ember-rye' => '/assets/images/crispy-pata.jpg',
            'miso-modern' => '/assets/images/siomai.jpg',
            'casa-verde' => '/assets/images/pasta.jpg',
            'tide-tamarind' => '/assets/images/seafood.jpg',
            'ocho-coffee-lab' => '/assets/images/coffee.jpg',
            'saffron-courtyard' => '/assets/images/kare-kare.jpg',
            'nori-ash' => '/assets/images/skewers.jpg',
            'banawe-noodle-bar' => '/assets/images/pancit.jpg',
        ];

        $cover = $partnerCovers[$subdomain] ?? null;

        if ($cover === null) {
            $haystack = mb_strtolower(
                implode(' ', array_filter([
                    (string) ($restaurant['name'] ?? ''),
                    (string) ($restaurant['subdomain'] ?? ''),
                    (string) ($restaurant['cuisine'] ?? ''),
                ]))
            );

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
                'cantonese' => '/assets/images/pancit.jpg',
                'kare' => '/assets/images/kare-kare.jpg',
                'indian' => '/assets/images/kare-kare.jpg',
                'curry' => '/assets/images/kare-kare.jpg',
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
                'robata' => '/assets/images/skewers.jpg',
                'izakaya' => '/assets/images/siomai.jpg',
                'japanese' => '/assets/images/siomai.jpg',
                'halo' => '/assets/images/halo-halo.jpg',
                'wing' => '/assets/images/wings.jpg',
                'samgyup' => '/assets/images/samgyup.jpg',
                'samg' => '/assets/images/samgyup.jpg',
                'bulgogi' => '/assets/images/samgyup.jpg',
                'korean bbq' => '/assets/images/samgyup.jpg',
                'bbq' => '/assets/images/skewers.jpg',
                'steak' => '/assets/images/crispy-pata.jpg',
                'grill' => '/assets/images/inasal.jpg',
                'crispy' => '/assets/images/crispy-pata.jpg',
                'pata' => '/assets/images/crispy-pata.jpg',
                'afritada' => '/assets/images/afritada.jpg',
                'mechado' => '/assets/images/mechado.jpg',
                'caldereta' => '/assets/images/mechado.jpg',
                'paksiw' => '/assets/images/paksiw.jpg',
                'lumpia' => '/assets/images/lumpia.jpg',
                'siomai' => '/assets/images/siomai.jpg',
                'siomay' => '/assets/images/siomai.jpg',
                'mami' => '/assets/images/mami.jpg',
                'empanada' => '/assets/images/empanada.jpg',
                'puto' => '/assets/images/puto.jpg',
                'kinilaw' => '/assets/images/kinilaw.jpg',
                'mediterranean' => '/assets/images/pasta.jpg',
                'pizza' => '/assets/images/pizza.jpg',
                'burger' => '/assets/images/burger.jpg',
                'pasta' => '/assets/images/pasta.jpg',
                'spaghetti' => '/assets/images/pasta.jpg',
                'carbonara' => '/assets/images/pasta.jpg',
                'longganisa' => '/assets/images/longganisa.jpg',
                'tocino' => '/assets/images/tocino.jpg',
                'tsokolate' => '/assets/images/tsokolate.jpg',
                'chocolate' => '/assets/images/tsokolate.jpg',
                'tablea' => '/assets/images/tsokolate.jpg',
                'sago' => '/assets/images/sago-gulaman.jpg',
                'gulaman' => '/assets/images/sago-gulaman.jpg',
                'biko' => '/assets/images/biko.jpg',
                'ensaymada' => '/assets/images/ensaymada.jpg',
                'ice candy' => '/assets/images/halo-halo.jpg',
                'kape' => '/assets/images/coffee.jpg',
                'kapehan' => '/assets/images/coffee.jpg',
                'coffee' => '/assets/images/coffee.jpg',
                'kapeng' => '/assets/images/coffee.jpg',
                'koffee' => '/assets/images/coffee.jpg',
                'barako' => '/assets/images/coffee.jpg',
                'cafe' => '/assets/images/coffee.jpg',
                'smokehouse' => '/assets/images/inasal.jpg',
                'carinderia' => '/assets/images/adobo.jpg',
                'dos tres' => '/assets/images/adobo.jpg',
                'kripy' => '/assets/images/lechon.jpg',
                'papi' => '/assets/images/lechon.jpg',
                'bistro' => '/assets/images/filipino-dining.jpg',
                'farm' => '/assets/images/adobo.jpg',
            ];

            foreach ($map as $needle => $path) {
                if (str_contains($haystack, $needle)) {
                    $cover = $path;
                    break;
                }
            }

            $cover ??= '/assets/images/filipino-dining.jpg';
        }

        if ($usedImages !== null) {
            if (isset($usedImages[$cover])) {
                $cover = eims_restaurant_cover_pool_pick(
                    $subdomain !== '' ? $subdomain : (string) ($restaurant['id'] ?? $cover),
                    $usedImages
                );
            }
            $usedImages[$cover] = true;
        }

        return $cover;
    }
}

if (!function_exists('eims_restaurant_cover_pool_pick')) {
    /** Deterministically pick an unused licensed photo from the local pool. */
    function eims_restaurant_cover_pool_pick(string $seed, array $usedImages): string
    {
        static $pool = [
            '/assets/images/adobo.jpg', '/assets/images/afritada.jpg', '/assets/images/biko.jpg',
            '/assets/images/bulalo.jpg', '/assets/images/burger.jpg', '/assets/images/coffee.jpg',
            '/assets/images/crispy-pata.jpg', '/assets/images/empanada.jpg', '/assets/images/ensaymada.jpg',
            '/assets/images/filipino-dining.jpg', '/assets/images/flan.jpg', '/assets/images/halo-halo.jpg',
            '/assets/images/inasal.jpg', '/assets/images/kakanin.jpg', '/assets/images/kare-kare.jpg',
            '/assets/images/kfc.jpg', '/assets/images/kinilaw.jpg', '/assets/images/kokok.jpg',
            '/assets/images/lechon.jpg', '/assets/images/longganisa.jpg', '/assets/images/lumpia.jpg',
            '/assets/images/mami.jpg', '/assets/images/mechado.jpg', '/assets/images/pandesal.jpg',
            '/assets/images/pancit.jpg', '/assets/images/paksiw.jpg', '/assets/images/pasta.jpg',
            '/assets/images/pizza.jpg', '/assets/images/puto.jpg', '/assets/images/sago-gulaman.jpg',
            '/assets/images/samgyup.jpg', '/assets/images/seafood.jpg', '/assets/images/silog.jpg',
            '/assets/images/siomai.jpg', '/assets/images/sisig.jpg', '/assets/images/sinigang.jpg',
            '/assets/images/skewers.jpg', '/assets/images/tocino.jpg', '/assets/images/tsokolate.jpg',
            '/assets/images/turon.jpg', '/assets/images/wings.jpg',
        ];

        $count = count($pool);
        $start = abs(crc32($seed)) % $count;
        for ($i = 0; $i < $count; $i++) {
            $candidate = $pool[($start + $i) % $count];
            if (!isset($usedImages[$candidate])) {
                return $candidate;
            }
        }

        return $pool[$start];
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
