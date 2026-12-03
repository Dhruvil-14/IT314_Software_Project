# GUI Testing Execution Result

**Project:** ResQ — Disaster Response Coordination Hub  
**Test area:** Frontend GUI, Accessibility, XSS Sanitization & Responsive Layout (Playwright + Chromium)  
**Execution date:** 3 December 2026  
**Environment:** Windows 11 / PowerShell, Next.js 16.4.5 (`http://localhost:3000`), Playwright Chromium

---

## 1. Execution Summary

**Command executed:**

```powershell
cd "C:\Users\DELL\Desktop\VS Code\Git\IT314_Software_Project\frontend"
npx playwright test `
  e2e/public-alerts.spec.ts `
  e2e/citizen-information-reply.spec.ts `
  e2e/donation-receipts.spec.ts `
  e2e/keyboard-citizen.spec.ts `
  e2e/language-selector.spec.ts `
  e2e/navigation-consistency.spec.ts `
  e2e/reset-password.spec.ts `
  e2e/scroll-layout.spec.ts `
  --reporter=list,html
```

| Result | Count |
|---|---:|
| Passed | 34 |
| Failed | 0 |
| Skipped | 0 |
| Duration | 44.6 seconds |
| HTML Report | `frontend/playwright-report/index.html` |

---

## 2. Spec Breakdown

| Spec File | Passed / Total | Verified Scope |
|---|---:|---|
| `e2e/citizen-information-reply.spec.ts` | 2 / 2 | Dispatcher-to-citizen info request reply flow and inline backend refusal handling |
| `e2e/donation-receipts.spec.ts` | 3 / 3 | Empty state, confirmed donation receipt & print action, donor-friendly failure reasons |
| `e2e/keyboard-citizen.spec.ts` | 2 / 2 | Single tab-stop radio groups with arrow keys, keyboard-only reply submission |
| `e2e/language-selector.spec.ts` | 4 / 4 | English default, Gujarati persistence, native-name search, Escape/no-match, mobile touch |
| `e2e/navigation-consistency.spec.ts` | 8 / 8 | `max-w-7xl` header & branding across 6 routes, desktop links & mobile drawer |
| `e2e/public-alerts.spec.ts` | 1 / 1 | Leaflet popup XSS sanitization (`<img onerror=...>` rendered as text) and basemap repaint |
| `e2e/reset-password.spec.ts` | 2 / 2 | Token validation through Next.js BFF (`/api/...`) and missing-token guidance |
| `e2e/scroll-layout.spec.ts` | 12 / 12 | Full vertical scroll with zero horizontal overflow at `375px` and `1280px` across 6 routes |
| **Total** | **34 / 34** | **All mocked-BFF browser UI specs passed** |

---

## 3. Scope & Limitations

- The 3 full-stack scenario specs (`e2e/cyclone.spec.ts`, `e2e/industrial-fire.spec.ts`, `e2e/urban-flooding.spec.ts`) require a live backend on `:8000` and are run in CI; their backend workflows are verified in [`system-testing-result.md`](system-testing-result.md) (`backend/tests/test_scenario_dispatch_field_flow.py`).
- An HTML report was generated at `frontend/playwright-report/index.html` during this run.

---

## 4. Current Status

**Status: Fully passing (`34 passed, 0 failed` in `44.6s`).**
