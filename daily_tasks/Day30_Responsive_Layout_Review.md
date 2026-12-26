# Sprint 3 – Day 30: Responsive Layout Review

## Objective

Review the Customer Churn Prediction dashboard pages across mobile, tablet and desktop screen sizes and identify any layout or colour contrast problems.

## Pages Reviewed

1. Dashboard
2. Training Runs
3. Models

## Responsive Testing

Tested the application using Chrome Developer Tools in responsive device mode.

### 1. Mobile Testing – 375 × 812

- Reviewed the Dashboard page.
- Checked the Training Runs form layout and input fields.
- Checked the Models page and Bootstrap table.
- Verified navigation and hamburger menu visibility.
- Checked text readability, card spacing and footer alignment.
- No obvious horizontal overflow or layout problems were observed.

### 2. Tablet Testing – 768 × 1024

- Reviewed all three application pages.
- Verified navigation layout and alignment.
- Checked form fields, buttons and content cards.
- Verified that the Models table fits within the viewport.
- Checked footer positioning and text readability.
- No obvious responsive layout problems were observed.

### 3. Desktop Testing – 1366 × 768

- Reviewed the Dashboard, Training Runs and Models pages.
- Verified horizontal navigation alignment.
- Checked heading sizes, content spacing and card dimensions.
- Verified table and form alignment.
- Checked footer positioning and overall page appearance.
- No obvious horizontal overflow or layout problems were observed.

## Colour Contrast Review

Reviewed the existing CSS custom properties and foreground/background colour combinations.

| Colour Combination | Contrast Ratio | Result |
|---|---:|---|
| Main text / Background | 9.90:1 | Pass |
| Muted text / White card | 4.76:1 | Pass |
| Navigation text / Header | 9.85:1 | Pass |
| Footer text / Footer | 12.02:1 | Pass |
| White text / Primary button | 5.17:1 | Pass |
| Heading / White card | 14.63:1 | Pass |

The assessed colour combinations meet WCAG AA contrast requirements for normal text.

## CSS Review

Reviewed the existing `static/css/style.css` file.

- Verified CSS custom properties.
- Reviewed global layout and navigation styles.
- Reviewed welcome section and training card styling.
- Reviewed tablet and mobile media queries.
- Checked text and background colour combinations.
- No unnecessary CSS modifications were required based on the review.

## Final Result

Successfully reviewed the Dashboard, Training Runs and Models pages across mobile, tablet and desktop viewport sizes.

The existing responsive layout performed well during visual inspection. The assessed colour combinations passed WCAG AA contrast requirements.

No major layout or contrast problems requiring CSS changes were identified.

**Day 30 – Responsive Layout Review: Completed.**