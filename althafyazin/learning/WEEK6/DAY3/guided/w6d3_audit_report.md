# W6D3 - Accessibility Audit Report

## 1. Objective

The objective of this exercise was to evaluate the Student Portal's accessibility by testing keyboard navigation, checking colour contrast, and running a Lighthouse accessibility audit.

## 2. Keyboard Navigation Testing

The Student Portal was tested using the keyboard only.

| Test | Result |
|---|---|
| Navigation links reachable using Tab | Passed |
| Visible keyboard focus indicator | Passed |
| Form inputs reachable | Passed |
| Radio buttons usable | Passed |
| Dropdown usable | Passed |
| Submit button reachable | Passed |

**Observation:** No keyboard navigation problems were identified during manual testing.

## 3. Colour Contrast Testing

The page was reviewed for readability and colour contrast using Lighthouse.

- Colour contrast issues identified: None reported.
- Contrast-related changes: None required.

## 4. Lighthouse Accessibility Audit

The initial Lighthouse audit identified a touch-target issue.

**Problem identified:**
- Touch targets did not have sufficient size or spacing.
- Several navigation links, learning-resource links, and form controls were affected.

### Before Improvements

- Accessibility score: 95/100
- Touch-target warning: Present.

### Improvements Applied

The following CSS changes were implemented:

1. Increased navigation link clickable areas.
2. Added spacing between navigation links.
3. Increased learning-resource link touch areas.
4. Improved form input and button dimensions.
5. Improved keyboard focus visibility using `:focus-visible`.

### After Improvements

- Accessibility score: 100/100
- Touch-target warning: Resolved.
- Automated accessibility checks: Passed.

## 5. Before-and-After Comparison

| Metric | Before | After |
|---|---:|---:|
| Accessibility score | 95 | 100 |
| Touch-target warning | Present | Resolved |
| Keyboard navigation | No issues found | No issues found |
| Colour contrast | No issues reported | No issues reported |

## 6. Manual Verification

Lighthouse identified 10 additional items requiring manual verification.

These checks are not automatically confirmed by the Lighthouse score. Keyboard navigation was manually tested, but the remaining manual checks require separate review.

## 7. Conclusion

The Student Portal initially received an accessibility score of 95/100. Lighthouse identified insufficient touch-target size or spacing as an accessibility issue.

After improving navigation links, learning-resource links, form controls, and focus indicators, the accessibility score increased to 100/100.

This exercise demonstrated the importance of keyboard accessibility, readable colour contrast, and sufficiently sized touch targets when developing accessible web pages.