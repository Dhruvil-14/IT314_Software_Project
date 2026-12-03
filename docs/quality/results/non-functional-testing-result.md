# Non-Functional Testing Execution Result

**Project:** ResQ — Disaster Response Coordination Hub  
**Test area:** Performance/Load (k6), Security/RBAC, Reliability, Usability/Accessibility & Static Analysis  
**Consolidated date:** 3 December 2026

---

## 1. Performance & Load Testing (`load-results/` + `scripts/load/resq_load.js`)

Raw k6 JSON outputs, backend logs, and container resource CSVs are stored in `load-results/`:
- `smoke.json`, `smoke-backend.log`, `smoke-resources.csv`
- `load.json`, `load-backend.log`, `load-resources.csv`
- `stress.json`, `stress-backend.log`, `stress-resources.csv`
- `spike.json`, `spike-backend.log`, `spike-resources.csv`
- `soak.json`, `soak-backend.log`, `soak-resources.csv`

Verified results from [`../load-test.md`](../load-test.md) and `load-results/load.json`:
- **Load profile (50 VUs):** 100% HTTP check pass rate across all endpoints (`public shelters`, `public map`, `public map by district`, `my reports`, `public alerts`, `dashboard`, `submit report`, `my notifications`, `public updates`, `incident queue`, `dispatches`, `resources`); public p95 `16.9 ms`, `0.00%` errors.
- **Spike profile (300 VUs):** Public p95 `20.1 ms` on the original host (-95.3% after #219/#220); `821 ms` on a second host (narrowly over 800 ms SLO).
- **Soak profile (40 VUs, ~10 min):** `10,721` requests, `0%` failure, backend RSS flat at `99.5 MiB`.

---

## 2. Security, RBAC & Privacy

- **Automated RBAC Matrix (`backend/tests/test_rbac_matrix.py`):** **381 / 381 passed** against `drch_test_db` on 3 December 2026 (recorded in [`system-testing-result.md`](system-testing-result.md)), verifying `401` on unauthenticated calls, `403` on cross-role access, and admin (`APP_MGMT`) isolation from operational routes.
- **Static & Dependency Gates ([`../static-testing.md`](../static-testing.md)):** Ruff, Bandit, Semgrep, `pip-audit`, `npm audit`, Trivy, Gitleaks, ESLint, and TypeScript (`tsc --noEmit`) documented and triaged.

---

## 3. Usability, Accessibility & Responsiveness

- **Playwright Accessibility & Layout Specs ([`gui-testing-result.md`](gui-testing-result.md)):**
  - `e2e/keyboard-citizen.spec.ts` (**2 / 2 passed**)
  - `e2e/language-selector.spec.ts` (**4 / 4 passed**)
  - `e2e/scroll-layout.spec.ts` (**12 / 12 passed** across `375px` and `1280px`)
  - `e2e/public-alerts.spec.ts` (**1 / 1 passed** — XSS neutralization)

---

## 4. Current Status

**Status: Evidence collected across Performance (`load-results/`), Security/RBAC (`381/381` local PostGIS), and Accessibility/Responsiveness (`34/34` Playwright).**
