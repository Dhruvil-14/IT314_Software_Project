# Testing Execution Results Index (`docs/quality/results/`)

This directory contains the verified execution result logs for all IT314 testing categories:

| IT314 Category | Result File | Latest Verified Result |
|---|---|---|
| **Unit Testing** | [`unit-testing-result.md`](unit-testing-result.md) | PostGIS full-suite run: `2,258 passed, 4 setup errors` (Windows path-length on `test_sanitiser_stays_fast_on_hostile_long_input`), `0 failed, 0 skipped` |
| **White-Box Testing & Code Coverage** | [`unit-testing-result.md`](unit-testing-result.md) | `89%` combined statement & branch coverage (`7,311` statements / `589` missed; `2,028` branches / `276` missed); HTML report at `backend/htmlcov/index.html` *(Note: 100% overall coverage is **not** claimed)* |
| **System Testing** | [`system-testing-result.md`](system-testing-result.md) | `391 passed, 0 failed, 0 skipped` against `drch_test_db` (`387` DB-backed + `4` non-DB) + `ruff check` passed |
| **Black-Box Test Cases (EP & BVA)** | [`system-testing-result.md`](system-testing-result.md) | `7/7` in `tests/test_system_blackbox_acceptance.py` + `BB-01`–`BB-50` in [`../system-testing.md`](../system-testing.md) |
| **Acceptance-Level Test Cases** | [`system-testing-result.md`](system-testing-result.md) | `3/3` in `tests/test_scenario_dispatch_field_flow.py` (`AT-01`–`AT-20` in [`../system-testing.md`](../system-testing.md)) |
| **GUI Testing** | [`gui-testing-result.md`](gui-testing-result.md) | `34 passed, 0 failed` in `44.6s` (Playwright Chromium); HTML report at `frontend/playwright-report/index.html` |
| **Mutation Testing** | [`mutation-testing-result.md`](mutation-testing-result.md) | `app.security*` verified locally: `92 killed, 26 survived` (`78.0%`); full 15-module run (`84.7%`, `3,205/3,787` killed) in [`../mutation-testing.md`](../mutation-testing.md) |
| **Non-Functional Testing** | [`non-functional-testing-result.md`](non-functional-testing-result.md) | k6 artifacts in `load-results/`, `381/381` RBAC matrix, and `34/34` Playwright accessibility/layout specs |
