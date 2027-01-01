# Accessibility & Responsive Audit — RET-CP-05

## Pages Audited
- `templates/base.html`
- `templates/models.html`
- `templates/training_runs.html`

## Viewports Tested
- Phone: `375px`
- Tablet: `768px`
- Desktop: `1280px`

## Summary
| Area | Status | Notes |
| :--- | :--- | :--- |
| Shared theme & layout | Pass | Uses common `theme.css`, `base.js`, and Bootstrap 5.3 navbar/footer across all pages |
| Skip link & focus rings | Pass | `.skip-link` and `2px solid var(--color-primary)` `:focus-visible` outlines active |
| Color contrast (Light & Dark) | Pass | Semantic CSS tokens meet WCAG AA (`>= 4.5:1`) in both themes |
| Form accessibility | Pass | Explicit `<label for="...">`, HTML5 validation, and `role="alert"` / `role="status"` banners |
| Mobile responsiveness | Pass | Responsive Bootstrap grid (`col-12 col-md-6`, `col-xl-3`) and `.table-responsive` wrapper prevent overflow |