<?php

declare(strict_types=1);

/**
 * EIMS Autoloader — single source of truth for class loading.
 *
 * Maps the `App\` namespace onto `src/app/` using the directory layout:
 *   App\Core\Foo          → app/Core/Foo.php
 *   App\Middleware\Bar    → app/Middleware/Bar.php
 *   App\Controllers\Baz   → app/Controllers/Baz.php
 *   App\Services\Qux      → app/Services/Qux.php
 *
 * Every entry point (web gateway `src/public/index.php`, test runners under
 * `dev/tests/`) requires THIS file once — never list class files manually.
 * Views (`app/Views/*.php`) are templates, not classes: controllers still
 * `require` them by path inside handler methods.
 *
 * Adding a new class = create the file in the matching directory. Nothing else.
 */

spl_autoload_register(static function (string $class): void {
    $prefix = 'App\\';
    if (!str_starts_with($class, $prefix)) {
        return;
    }
    $relative = str_replace('\\', '/', substr($class, \strlen($prefix)));
    $file = __DIR__ . '/' . $relative . '.php';
    if (is_file($file)) {
        require_once $file;
    }
});
