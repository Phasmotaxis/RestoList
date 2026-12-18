# Accessibility Audit Report

- **Root Navigation**: [README](../../../README.md)
- **Design System**: [DESIGN](../../DESIGN.md)

Audit scope: rebuilt Editorial Daylight & Obsidian Hospitality OS UI.

## Static Checks

- No inline styles or inline event handlers in views/public assets.
- Every form control has an associated `<label for>` or wrapping label.
- Global `:focus-visible` outline defined in `eims.css`; no `outline: none` without replacement.
- Skip link to `#main-content` on every layout.
- Status pills carry text labels, not color alone.
- Custom confirm modal replaces native `confirm()`/`prompt()`/`alert()`; Escape closes drawers/modals.

## Runtime Checks (Playwright)

Each route is loaded at 1440×900, 768×1024, and 390×844 and checked for:
- horizontal overflow (`document.documentElement.scrollWidth <= window.innerWidth`)
- console errors and failed network requests (status ≥ 400 except expected auth redirects)
- broken images
- accessible names on interactive controls

Results are attached to the E2E test output and `dev/e2e/pw/` reports.
