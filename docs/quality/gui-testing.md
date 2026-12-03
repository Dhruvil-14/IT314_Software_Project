# ResQ: GUI & End-to-End Browser Testing Report

GUI testing verifies the rendered Next.js 16 frontend inside headless Chromium using **Playwright**, covering interactive user flows, keyboard-only accessibility, responsive viewports, safe map text rendering, language persistence, and BFF route handling.

---

## 1. Approach

| Aspect | How it is done |
|---|---|
| Tool | Playwright (`@playwright/test`), Chromium only, one worker (`frontend/playwright.config.ts`) |
| What runs the page | The production build, started as in CI: `next build`, then `node .next/standalone/server.js` on port 3000 |
| Backend for UI tests | Not needed. The 8 UI specs intercept the BFF calls with `page.route(...)` and return fixed responses, so every test sees the same data and can force error paths (for example a backend refusal) |
| Backend for scenario specs | The 3 scenario specs send API requests to a live FastAPI + PostGIS backend (`NEXT_PUBLIC_API_URL`, default `http://localhost:8000`) and use no browser page |
| Assertions | Accessible roles and names (`getByRole`, `getByLabel`), visible text, URL, focus order, element geometry (no horizontal overflow) and stored preferences |
| Where it runs | Locally (section 4) and in CI after the frontend build (`.github/workflows/ci.yml`, Playwright step) |

---

## 2. Test suite inventory (`frontend/e2e/`)

| Spec file | Tests | What it checks | Requirements |
|---|---|---|---|
| `citizen-information-reply.spec.ts` | 2 | A dispatcher's information request appears to the citizen, who replies; a backend refusal is shown inline without losing what was typed | NU-FR-11 |
| `donation-receipts.spec.ts` | 3 | Empty state; a confirmed donation shows its receipt number and print view; failed, cancelled and expired donations show a plain reason | NU-FR-09, NU-FR-06 |
| `keyboard-citizen.spec.ts` | 2 | Radio groups are one tab stop with arrow-key movement; the information reply can be sent with the keyboard only | NU-NFR-02 |
| `language-selector.spec.ts` | 4 | English by default; Gujarati chosen by keyboard search persists across pages and a refresh; search by native name; Escape and "no match" are announced; works by touch on a phone-sized screen | NU-FR-17, NU-NFR-02 |
| `navigation-consistency.spec.ts` | 8 | The same header and brand on `/`, `/about`, `/how-to`, `/safety`, `/donate`, `/my-donations`; desktop links; mobile drawer | NU-NFR-01 |
| `public-alerts.spec.ts` | 1 | A map alert popup shows a hostile payload (`<img onerror=...>`) as text, and the map repaints after a basemap change | NU-NFR-13, NU-FR-16 |
| `reset-password.spec.ts` | 2 | The reset token is checked through the BFF (`/api/...`), not the backend port; a page without a token explains what to do | NU-FR-01 |
| `scroll-layout.spec.ts` | 12 | Full vertical scroll and no horizontal overflow on `/how-to`, `/about`, `/safety`, `/login`, `/signup`, `/forgot-password`, each at 375 px and 1280 px | NU-NFR-06 |
| `navbar-responsive-overlap.spec.ts` | 1 | Ensures header `Report` link, notification bell, and `Sign out` button never overlap at `1024 px` and `1280 px` desktop widths | NU-NFR-01, NU-NFR-06 |
| `citizen-gujarati-dashboard.spec.ts` | 1 | Ensures `CitizenDashboardView.tsx` eliminates hardcoded English UI strings and defines non-empty translations in `citizenI18n.ts` (`EN`, `HI`, `GU`) | NU-FR-17 |
| `cyclone.spec.ts` | 1 | API-level submission check: unauthenticated report 401; Jaipur report 422 `OUTSIDE_GUJARAT`; citizen refused at `/dm/incidents` (403); Porbandar report 201 and `SUBMITTED`, absent from the public feed, visible in the citizen's own view | NU-FR-03, NU-FR-04, NU-FR-16 |
| `industrial-fire.spec.ts` | 1 | Same pattern for `industrial_fire`: Delhi 422 `OUTSIDE_GUJARAT`; citizen refused at `/dm/signals` (403); Dahej report 201, absent from the public feed | NU-FR-03, NU-FR-04 |
| `urban-flooding.spec.ts` | 1 | Same pattern for `urban_flooding`: Mumbai 422 `OUTSIDE_GUJARAT`; citizen refused at `/dm/incidents` (403); Ahmedabad report 201, in the citizen's list, absent from the public feed | NU-FR-03, NU-FR-04 |
| **Total** | **39** | **35 browser UI tests (9 specs) + 1 i18n check + 3 API-level scenario specs (`13` specs)** | |

The scenario specs stop at the citizen's `SUBMITTED` view. The full lifecycle (verify, dispatch, field progress, resolve, close) is tested at system level by `scripts/scenario_run.py` and `backend/tests/test_scenario_dispatch_field_flow.py` (see **Document 14: System & Black-Box Testing Report**).

---

## 3. Execution results

The 8 core mocked-BFF UI specs were executed and archived cleanly in [`results/gui-testing-result.md`](results/gui-testing-result.md) (`44.6 s`, `34 passed, 0 failed, 0 skipped` against `next build --webpack` + `node .next/standalone/server.js`):

| Item | Value |
|---|---|
| Build | `npm run build` (`next build --webpack`), clean |
| Server | `node .next/standalone/server.js` on `127.0.0.1:3000`, with `.next/static` and `public` copied into the standalone folder |
| Browser | Playwright Chromium, headless, 1 worker |
| Result | **34 passed, 0 failed, 0 skipped** |
| Duration | 1.6 minutes (most tests 0.7–2.5 s; the longest, the information-reply flow, 12.4 s) |

| Spec | Passed |
|---|---|
| citizen-information-reply | 2 / 2 |
| donation-receipts | 3 / 3 |
| keyboard-citizen | 2 / 2 |
| language-selector | 4 / 4 |
| navigation-consistency | 8 / 8 |
| public-alerts | 1 / 1 |
| reset-password | 2 / 2 |
| scroll-layout | 12 / 12 |

The 3 scenario specs need a live backend and run in CI with it. `npm run lint` (ESLint) passed with 0 errors and 0 warnings on the same tree. Together with `navbar-responsive-overlap.spec.ts` (added in PR #238 to verify responsive header spacing at `1024px` and `1280px`) and `citizen-gujarati-dashboard.spec.ts` (`EN / HI / GU` `citizenI18n.ts` completeness), the full repository Playwright inventory stands at **13 spec files / 39 tests**.

The frontend has no separate component unit runner (no Jest or Vitest); Playwright serves as the frontend verification tool while backend API behaviour is covered by the Python suite (**Document 13: Unit & White-Box Testing Report**).

---

## 4. How to run

```bash
cd frontend
npm ci
npm run build
cp -r .next/static .next/standalone/.next/static
cp -r public .next/standalone/public
PORT=3000 HOSTNAME=127.0.0.1 node .next/standalone/server.js &
PLAYWRIGHT_BASE_URL=http://127.0.0.1:3000 npx playwright test --reporter=list
```

To run only the browser UI specs, list them after `npx playwright test` (for example `e2e/scroll-layout.spec.ts`). The scenario specs also need the backend at `NEXT_PUBLIC_API_URL`. On Windows, pin `PLAYWRIGHT_BASE_URL` to `127.0.0.1`, because `localhost` may resolve to IPv6 first.

---

## 5. Limits

- Chromium only; Firefox and WebKit are not run (`NU-NFR-06` is Partial in **Document 08: Requirements Not Implemented**).
- Accessibility is checked on the main citizen flows only; there is no full WCAG audit.
- The dispatcher, field and admin screens are covered by backend tests of their APIs, not by browser tests.
