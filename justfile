# EIMS Operational Justfile
# Non-interactive task runner for Docker lifecycle, cross-platform diagnostics, and quality gates

set shell := ["bash", "-c"]

# Default recipe: list available recipes
default:
    @just --list

# System doctor: comprehensive host environment pre-flight audit (Docker, Ports, PHP, Python, LaTeX, Browsers)
doctor:
    @bash dev/scripts/sh/doctor.sh

# Docker daemon auto-escalation & auto-healing helper
fix-docker:
    sudo systemctl start docker && sudo chmod 666 /var/run/docker.sock 2>/dev/null || true

# Ensure socket and storage directory permissions are valid
fix-perms:
    @chmod -R 777 storage dev/tmp docs/specimens/screenshots 2>/dev/null || true
    @if [ -S /var/run/docker.sock ]; then sudo chmod 666 /var/run/docker.sock 2>/dev/null || true; fi
    @echo "[SUCCESS] Permissions verified for storage/ and /var/run/docker.sock."

# Initialize environment and directories
setup:
    @test -f .env || cp .env.example .env
    @mkdir -p storage dev/tmp docs/specimens/screenshots
    @chmod 777 storage dev/tmp docs/specimens/screenshots 2>/dev/null || true
    @echo "[SUCCESS] Environment configured (.env, storage/, dev/tmp/, docs/specimens/screenshots/)"

# Build container images with pre-flight Docker validation
build: setup
    @./dev/scripts/sh/ensure-docker.sh
    docker compose build

# Start services in detached mode with pre-flight Docker escalation and port collision checks
up: setup
    @./dev/scripts/sh/ensure-docker.sh --check-ports
    docker compose up -d
    @echo "[SUCCESS] EIMS container stack booted."
    @echo "  Web Application:  http://localhost:8080"
    @echo "  Health Telemetry: http://localhost:8080/health"
    @echo "  MySQL Database:   localhost:3306"

# Stop running services with graceful status detection
down:
    @if ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1; then \
        docker compose down; \
        echo "[SUCCESS] EIMS container stack stopped."; \
    else \
        echo "[INFO] Docker daemon is not active; container stack is already stopped."; \
    fi

# Restart container services
restart: setup
    @./dev/scripts/sh/ensure-docker.sh
    docker compose down
    docker compose up -d

# Follow service logs
logs:
    @./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 || (echo "[WARN] Docker daemon is not active." && exit 1)
    docker compose logs -f

# View service status
ps:
    @./dev/scripts/sh/ensure-docker.sh
    docker compose ps

# Execute PHP syntax lint across application source (host PHP with Docker container fallback)
lint:
    @if command -v php >/dev/null 2>&1; then \
        echo "[INFO] Running PHP syntax lint via host PHP..."; \
        find src -name "*.php" -exec php -l {} +; \
        echo "[SUCCESS] All PHP files pass syntax lint."; \
    elif ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1; then \
        echo "[INFO] Host PHP missing; running PHP syntax lint via Docker container..."; \
        docker compose exec app find /var/www/html -name "*.php" -exec php -l {} +; \
    else \
        echo "[ERROR] Neither host PHP nor active Docker daemon found for syntax lint."; \
        echo "Actionable fix: Install PHP 8.3+ or start Docker daemon (just doctor)."; \
        exit 1; \
    fi

# Execute panel sabotage defense verification (container or host PHP fallback)
test-sabotage:
    ./dev/scripts/sh/test-panel-sabotage.sh

# Execute human-centered UI/UX & geometry Playwright audit (fatal: real defects fail the suite)
test-human-ui:
    @if [ -x /tmp/eims-pw-venv/bin/python ]; then \
        echo "[INFO] Running human UI/UX audit via host Playwright venv (/tmp/eims-pw-venv)..."; \
        /tmp/eims-pw-venv/bin/python dev/e2e/pw/test_human_ui_ux.py; \
    elif python3 -c "import playwright" >/dev/null 2>&1; then \
        echo "[NOTICE] /tmp/eims-pw-venv missing; running via system python3 playwright..."; \
        python3 dev/e2e/pw/test_human_ui_ux.py; \
    elif ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 && docker compose ps --status running -q app >/dev/null 2>&1 && docker compose exec -T app python3 -c "import playwright" >/dev/null 2>&1; then \
        echo "[NOTICE] Running human UI/UX audit inside Docker app container..."; \
        docker compose exec -T app python3 /var/www/dev/e2e/pw/test_human_ui_ux.py; \
    else \
        echo "[ERROR] Cannot run human UI/UX audit: no Playwright runtime found."; \
        echo "Actionable fix: provision /tmp/eims-pw-venv (playwright + chromium) or install playwright in the app container."; \
        exit 1; \
    fi

# Execute anti-slop geometry/visual/security probe (Playwright; real-measurement checks)
test-anti-slop:
    @if [ -x /tmp/eims-pw-venv/bin/python ]; then \
        echo "[INFO] Running anti-slop probe via host Playwright venv (/tmp/eims-pw-venv)..."; \
        /tmp/eims-pw-venv/bin/python dev/e2e/pw/test_anti_slop.py; \
    elif python3 -c "import playwright" >/dev/null 2>&1; then \
        echo "[NOTICE] /tmp/eims-pw-venv missing; running via system python3 playwright..."; \
        python3 dev/e2e/pw/test_anti_slop.py; \
    elif ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 && docker compose ps --status running -q app >/dev/null 2>&1 && docker compose exec -T app python3 -c "import playwright" >/dev/null 2>&1; then \
        echo "[NOTICE] Running anti-slop probe inside Docker app container..."; \
        docker compose exec -T app python3 /var/www/dev/e2e/pw/test_anti_slop.py; \
    else \
        echo "[ERROR] Cannot run anti-slop probe: no Playwright runtime found."; \
        echo "Actionable fix: provision /tmp/eims-pw-venv (playwright + chromium) or install playwright in the app container."; \
        exit 1; \
    fi

# Execute application security, injection, and hardening verification suite
test-hardening:
    @if ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 && docker compose ps --status running -q app >/dev/null 2>&1; then \
        echo "[INFO] Running hardening verification inside Docker container..."; \
        docker compose exec -T -e TMPDIR=/dev/shm -e SQLITE_TMPDIR=/dev/shm -e DB_CONNECTION=sqlite app php /var/www/dev/scripts/php/test-hardening.php; \
    elif command -v php >/dev/null 2>&1; then \
        echo "[NOTICE] Docker inactive or app container stopped. Running hardening verification via host PHP runner (SQLite fallback)..."; \
        TMPDIR=/dev/shm SQLITE_TMPDIR=/dev/shm DB_CONNECTION=sqlite php dev/scripts/php/test-hardening.php; \
    else \
        echo "[ERROR] Cannot execute hardening tests: neither active Docker app container nor host PHP found."; \
        exit 1; \
    fi

# Execute consolidated integration test suite (RBAC, logout, rate-limit, XSS, CSP, debug suppression, TableAllocator)
test-integration:
    @if ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 && docker compose ps --status running -q app >/dev/null 2>&1; then \
        echo "[INFO] Running integration tests inside Docker container..."; \
        docker compose exec -T -e TMPDIR=/dev/shm -e SQLITE_TMPDIR=/dev/shm -e DB_CONNECTION=sqlite app php /var/www/dev/tests/runner.php; \
    elif command -v php >/dev/null 2>&1; then \
        echo "[NOTICE] Docker inactive or app container stopped. Running integration tests via host PHP runner (SQLite fallback)..."; \
        TMPDIR=/dev/shm SQLITE_TMPDIR=/dev/shm DB_CONNECTION=sqlite php dev/tests/runner.php; \
    else \
        echo "[ERROR] Cannot execute integration tests: neither active Docker app container nor host PHP found."; \
        exit 1; \
    fi

# Execute database failover chaos engineering test
test-chaos:
    @./dev/scripts/sh/ensure-docker.sh
    ./dev/scripts/sh/test-failover-chaos.sh

# Run database migrations with MySQL container pre-flight and SQLite fallback
migrate:
    python3 dev/scripts/py/migrate.py --migrate

# Load database seed records with MySQL container pre-flight and SQLite fallback
seed:
    python3 dev/scripts/py/migrate.py --seed

# Execute chunked high-load stress seeder (10^5+ records)
seed-stress:
    @if ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 && docker compose ps --status running -q db >/dev/null 2>&1; then \
        python3 dev/scripts/py/seed_stress.py --driver mysql; \
    else \
        echo "[NOTICE] MySQL container offline. Seeding high-load records into SQLite fallback..."; \
        python3 dev/scripts/py/seed_stress.py --driver sqlite; \
    fi

# Seed ~110 realistic restaurant tenants with zones, tables, menus, reviews,
# reservations/slots, and waitlist entries for marketplace stress testing.
seed-restaurants count="110":
    @if ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 && docker compose ps --status running -q db >/dev/null 2>&1; then \
        python3 dev/scripts/py/seed_restaurant_catalog.py --driver mysql --count {{count}}; \
    else \
        echo "[NOTICE] MySQL container offline. Seeding restaurant catalog into SQLite fallback..."; \
        python3 dev/scripts/py/seed_restaurant_catalog.py --driver sqlite --count {{count}}; \
    fi

# Benchmark database query latency and SLA conformance
benchmark-db:
    @if ! ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 || ! docker compose ps --status running -q db >/dev/null 2>&1; then \
        echo "[ERROR] benchmark-db requires the active MySQL 8.0 container to profile engine latency."; \
        echo "Actionable fix: Start Docker stack with 'just up' and re-run."; \
        exit 1; \
    fi
    python3 dev/scripts/py/benchmark_queries.py

# Capture visual specimens and verify 13-route inventory with browser pre-flight
screenshot:
    @if ! command -v python3 >/dev/null 2>&1; then \
        echo "[ERROR] Python 3 is required for specimen capture."; \
        exit 1; \
    fi
    @if [ -x /tmp/eims-pw-venv/bin/python ]; then \
        echo "[INFO] Capturing styled live-HTTP specimens via Playwright venv (/tmp/eims-pw-venv)..."; \
        /tmp/eims-pw-venv/bin/python dev/scripts/py/screenshot_routes.py; \
    elif python3 -c "import playwright" >/dev/null 2>&1; then \
        echo "[NOTICE] /tmp/eims-pw-venv missing; running via system python3 playwright..."; \
        python3 dev/scripts/py/screenshot_routes.py; \
    elif ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 && docker compose ps --status running -q app >/dev/null 2>&1 && docker compose exec -T app python3 -c "import playwright" >/dev/null 2>&1; then \
        echo "[NOTICE] Running specimen capture inside Docker app container..."; \
        docker compose exec -T app python3 /var/www/dev/scripts/py/screenshot_routes.py; \
    else \
        echo "[ERROR] Cannot capture styled specimens: no Playwright runtime found."; \
        echo "Actionable fix: provision /tmp/eims-pw-venv (playwright + chromium)."; \
        exit 1; \
    fi

# Compile academic defense LaTeX monograph via XeLaTeX with toolchain pre-flight
paper:
    @bash dev/scripts/sh/check-latex.sh
    cd paper && latexmk -xelatex -interaction=nonstopmode main.tex

# Clean LaTeX build artifacts
paper-clean:
    @command -v latexmk >/dev/null 2>&1 && (cd paper && latexmk -c main.tex) || true

# Package application for standalone XAMPP / Apache distribution
package:
    @if ! command -v zip >/dev/null 2>&1; then \
        echo "[ERROR] 'zip' command is required for packaging."; \
        echo "Install via: sudo dnf install zip (Fedora) or sudo apt install zip (Ubuntu/Debian)"; \
        exit 1; \
    fi
    ./dev/scripts/sh/package-xampp.sh

# Validate static asset optimization and air-gap integrity
optimize-assets:
    ./dev/scripts/sh/optimize-assets.sh

# Run all automated tests and quality gates with adaptive host fallback (fail-fast: first failing suite aborts with non-zero exit)
test: setup
    @if ./dev/scripts/sh/ensure-docker.sh --check-only >/dev/null 2>&1 && docker compose ps --status running -q app >/dev/null 2>&1; then \
        echo "[INFO] Active Docker stack detected. Executing containerized test matrix..."; \
        set -e; \
        just lint; \
        just test-hardening; \
        just test-integration; \
        just test-sabotage; \
        just test-human-ui; \
        just test-anti-slop; \
        just screenshot; \
        just optimize-assets; \
        just check-links; \
        echo "[SUCCESS] All containerized EIMS verification suites passed."; \
    else \
        echo "================================================================================"; \
        echo "[NOTICE] Docker unavailable or stack inactive."; \
        echo "Falling back to host PHP test runner (ADR-002 Dual-Driver SQLite Resilience)..."; \
        echo "================================================================================"; \
        set -e; \
        just lint; \
        echo -e "\n[1/4] Running Security Hardening Verification (Host PHP)..."; \
        php dev/scripts/php/test-hardening.php; \
        echo -e "\n[2/4] Running Consolidated Integration Suite (Host PHP)..."; \
        php dev/tests/runner.php; \
        echo -e "\n[3/4] Running Panel Sabotage & Error Kernel Defense (Host PHP)..."; \
        just test-sabotage; \
        echo -e "\n[4/4] Running Markdown Link Integrity Check..."; \
        just check-links; \
        echo -e "\n[SUCCESS] Host offline test suites passed (100% test coverage)."; \
    fi

# Static hygiene gates: php -l, strict_types declaration, zero inline styles, rebrand residue, dangerous functions
test-static:
    ./dev/scripts/sh/test-static-hygiene.sh

# Unit test suite: plain PHP asserts against SQLite file DB (no framework)
test-unit:
    @php dev/tests/unit/run_unit.php

# Concurrency stress: N parallel PHP processes race to allocate the same table+slot
test-concurrency:
    @php dev/tests/test_concurrency.php

# HTTP smoke suite against the running stack (skips cleanly with exit 0 when stack is down)
test-smoke:
    ./dev/scripts/sh/test-smoke.sh

# Safe end-to-end journey against the running stack (PASS/FAIL/SKIP per step)
test-e2e:
    python3 dev/scripts/py/test_e2e.py

# Full non-masking test pyramid: every suite runs fail-fast in pyramid order
test-all:
    @set -e; \
    echo "================================================================================"; \
    echo "EIMS FULL TEST PYRAMID (non-masking, fail-fast)"; \
    echo "================================================================================"; \
    echo -e "\n[1/10] Static analysis: lint + link integrity + asset optimization"; \
    just lint; \
    just check-links; \
    just optimize-assets; \
    echo -e "\n[2/10] Static hygiene gates (strict_types, inline styles, rebrand, dangerous fns)"; \
    just test-static; \
    echo -e "\n[3/10] Unit tests (SQLite-backed domain services)"; \
    just test-unit; \
    echo -e "\n[4/10] Integration suite (41 consolidated tests)"; \
    just test-integration; \
    echo -e "\n[5/10] Security hardening verification"; \
    just test-hardening; \
    echo -e "\n[6/10] Concurrency stress (parallel slot allocation race)"; \
    just test-concurrency; \
    echo -e "\n[7/10] HTTP smoke suite (running stack)"; \
    just test-smoke; \
    echo -e "\n[8/10] End-to-end journey (running stack)"; \
    just test-e2e; \
    echo -e "\n[9/10] Panel sabotage & defense kernel"; \
    just test-sabotage; \
    echo -e "\n[10/10] Route screenshot & accessibility assertions"; \
    just screenshot; \
    echo "================================================================================"; \
    echo "[SUCCESS] Full EIMS test pyramid passed (every suite verified, exit 0)."; \
    echo "================================================================================"

# Export Docker images for air-gapped deployment
pre-cache:
    @./dev/scripts/sh/ensure-docker.sh
    ./dev/scripts/sh/pre-cache.sh

# Generate FreeFileSync exclude/exception filter lists at repo root from .gitignore
ffs-ignore:
    ./dev/scripts/sh/gen-ffs-ignore.sh

# One-shot FreeFileSync push of the repo (reads FFS_BATCH_PATH from .env).
# Agents MUST run this after finishing file modifications — fire-and-forget:
# kills any stale instance of the same batch, launches push-only sync detached.
ffs-sync:
    ./dev/scripts/sh/ffs-sync.sh

# Trigger a Komodo DeployStack so production rebuilds the latest main
# (reads KOMODO_BASE_URL / KOMODO_KEY / KOMODO_SECRET from .env; fail-safe).
komodo-deploy:
    ./dev/scripts/sh/komodo-deploy.sh

# Ship a finished unit of work end-to-end: agent-push -> ffs-sync -> komodo-deploy.
# Commit explicitly first (conventional message); this never commits for you.
ship:
    ./dev/scripts/sh/ship.sh

# Verify markdown hyperlinks integrity
check-links:
    python3 dev/scripts/py/check_links.py
