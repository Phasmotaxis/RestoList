# Theming Guide

- **Root Navigation**: [README](../../README.md)
- **Design System**: [DESIGN](../DESIGN.md)

## 1. Where Styles Live

One stylesheet: `src/public/assets/css/eims.css`. No per-tenant theme files, no inline `style` attributes, no external fonts or CDNs.

## 2. Token Editing

Override the custom properties in `:root`:

- Canvas/surfaces: `--canvas`, `--surface`, `--recessed`, `--hairline`
- Text: `--ink`, `--slate`
- Accent: `--accent`, `--accent-hover`, `--accent-soft`
- Status pairs: `--teal-ink/--teal-bg` (available/approved), `--indigo-ink/--indigo-bg` (reserved/confirmed), `--amber-ink/--amber-bg` (seated/occupied), `--slate-ink/--slate-bg` (cleaning/turnaround), `--crimson-ink/--crimson-bg` (cancelled/suspended)
- Typography: `--font-sans`, `--font-mono`
- Geometry: `--radius-sm`, `--radius-md`, `--radius-lg`, `--shadow-drawer`, `--topbar-h`

## 3. Rules

1. No inline styles or inline event handlers (enforced by `dev/scripts/sh/test-static-hygiene.sh`).
2. Status must pair color with text label (`pill` classes).
3. New components use existing tokens and class patterns; keep contrast ≥ 4.5:1 for body text.
4. Artwork: add original SVG under `src/public/assets/images/` and map venue slugs in `eims_restaurant_cover()`.
