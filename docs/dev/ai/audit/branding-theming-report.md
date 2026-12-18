# Branding, Visual System & Theming Audit Report

> **Repository hub:** [README.md](../../../../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../../../../README.md#1-documentation-map)).
- **Date**: 2026-12-18
- **Author**: Lyra Phasma
- **Target Subsystem**: Presentation layer (`src/public/assets/css/**`, `src/public/assets/js/**`, `src/app/Views/**`)
- **Status**: SUPERSEDED BY ADR-014 — Clean-Room Editorial Daylight Design System
- **Reference**: ADR-001 (Zero External Frameworks), ADR-004 (Zero Inline Styles & Strict CSP), ADR-005 (Air-Gapped CDN Independence), ADR-014 (Editorial Daylight)

---

## 1. Current Architecture

The original multi-theme implementation was removed during the clean-room UI rebuild. The presentation layer now ships one local stylesheet and one local script:

- `src/public/assets/css/eims.css` — single Editorial Daylight design system with `:root` custom properties for canvas/surfaces, ink/slate text, the vermilion accent, status pairs (teal, indigo, amber, slate, crimson), typography stacks, radii, and focus rings.
- `src/public/assets/js/eims.js` — vanilla interaction layer exposing `window.EIMS.apiFetch()` (CSRF header injection), `window.EIMS.toast()`, and accessible custom confirmation dialogs.
- `src/public/assets/css/diagnostic.css` — isolated high-contrast stylesheet for the debug-only `ErrorHandler` diagnostic screen.
- `src/public/assets/images/` — original SVG identity assets (`logo.svg`, `banner.svg`) and eight per-venue cover illustrations (`covers/*.svg`).

## 2. Tokens & Contrast Contract

- **Canvas**: `#F8F9FA`; **surface**: `#FFFFFF`; **recessed**: `#EEF1F5`; **hairline**: `#E2E5EA`.
- **Ink**: `#0F1419`; **slate**: `#52606D`.
- **Accent**: Signal Vermilion `#C93B2B` (hover `#A82E20`).
- **Status pairs**: available teal `#0F766E`/`#CCFBF1`; reserved indigo `#4338CA`/`#E0E7FF`; seated/occupied amber `#B45309`/`#FEF3C7`; cleaning/turnaround slate `#475569`/`#E2E8F0`; cancelled/suspended crimson `#BE123C`/`#FFE4E6`.
- **Typography**: local geometric sans stack with system fallback; tabular monospace numerals for codes, prices, timestamps, capacities, and KPIs.
- Status is always paired with a visible text label; no status is communicated by color alone.

## 3. Enforcement

1. Zero inline `style="..."` attributes and zero inline event handlers across views.
2. Zero external fonts, frameworks, or CDNs; strict CSP assets served from `/assets/`.
3. No per-tenant theme files, no client-side theme switcher, and no localStorage mock persistence.
4. Automated checks: `just lint`, `just test-static`, Playwright UI/UX audit (`dev/e2e/pw/test_human_ui_ux.py`), anti-slop audit (`dev/e2e/pw/test_anti_slop.py`).

## 4. Verification Evidence

- `just lint` — exit 0.
- `just test-static` — 8/8 gates pass, including zero inline styles and gitleaks.
- `python3 dev/e2e/pw/test_human_ui_ux.py` — 65/65 pass.
- `python3 dev/e2e/pw/test_anti_slop.py` — 31/31 pass.
- Design guide: `docs/DESIGN.md`; token guide: `docs/dev/theming-guide.md`; ADR-014 in `docs/dev/specifications/architecture.md`.
