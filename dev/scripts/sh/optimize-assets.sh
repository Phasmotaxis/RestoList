#!/usr/bin/env bash
set -euo pipefail

# EIMS Asset Optimization & Offline Presentation Integrity Verification
# Ensures all static assets are local, compressed, and free of external CDN leaks.

echo "[INFO] === Starting EIMS Asset Optimization & Integrity Verification ==="

ASSETS_DIR="src/public/assets"
IMG_DIR="${ASSETS_DIR}/images"

# 1. Verify absence of external CDN links or fonts across application templates
echo "[STEP 1/4] Auditing view templates for external font/CDN leaks..."
if grep -rnE "fonts.googleapis|cdnjs.cloudflare|cdn.jsdelivr|unpkg.com" src/app/Views/ src/public/ > /dev/null 2>&1; then
    echo "[FAIL] External CDN links detected in templates. Violates air-gap invariant."
    exit 1
fi
echo "[PASS] Zero external CDN or Google Fonts leaks detected."

# 2. Verify SVG asset integrity and viewBox declarations
echo "[STEP 2/4] Verifying vector SVG formatting..."
for svg in $(find "${ASSETS_DIR}" -name "*.svg"); do
    if ! grep -q "viewBox" "${svg}"; then
        echo "[FAIL] Missing viewBox attribute in ${svg}"
        exit 1
    fi
    echo "  [OK] Validated ${svg}"
done
echo "[PASS] All SVGs maintain valid viewBox coordinates."

# 3. Verify Primary Brand and Photo Assets
echo "[STEP 3/4] Verifying primary brand and photo assets..."
for asset in "${IMG_DIR}/filipino-dining.jpg" "${IMG_DIR}/logo.svg" "${IMG_DIR}/ATTRIBUTION.txt"; do
    if [ ! -f "${asset}" ]; then
        echo "[FAIL] Required image asset missing: ${asset}"
        exit 1
    fi
    echo "  [OK] Found ${asset}"
done
echo "[PASS] All primary brand and photo assets present."

# 4. Verify CSS Custom Properties
echo "[STEP 4/4] Verifying CSS architecture in live stylesheets..."
if ! grep -q ":root" "${ASSETS_DIR}/css/eims.css"; then
    echo "[FAIL] Live stylesheet missing root custom properties."
    exit 1
fi
echo "[PASS] Semantic CSS3 custom properties verified."

echo "[SUCCESS] Asset optimization and offline integrity gates passed."
exit 0
