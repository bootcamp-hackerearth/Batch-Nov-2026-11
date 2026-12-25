# W6D3 Accessibility & Responsive Audit Report — RET-CP-05

| Check Area | Before | After |
| :--- | :--- | :--- |
| Keyboard Navigation | Focus indicator faint on navbar links and buttons | Added explicit `:focus-visible` outline (`3px solid #f59e0b`) |
| Colour Contrast | Muted helper text and badge contrast below 4.5:1 | Updated muted text and badge colours to meet WCAG AA contrast |
| Semantic Landmarks | Generic wrapper divs around main page sections | Added `<header>`, `<nav aria-label="Main navigation">`, `<main>`, and `<footer>` |
| Form Accessibility | Input fields relied only on placeholders | Paired every input with an explicit `<label for="...">` matching its `id` |
| Responsive Viewports | Form inputs crowded on `375px` phone screen | Applied Bootstrap `col-md-*` grid with `g-3` spacing and `box-sizing: border-box` |
| Table Overflow | Wide tables risked horizontal page scrolling on mobile | Wrapped data tables inside `.table-responsive` container |