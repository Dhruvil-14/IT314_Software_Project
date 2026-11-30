# Non-Functional Testing Report

This report consolidates all **Non-Functional Testing** performed on ResQ across Performance, Security, Reliability, Usability/Accessibility, Compatibility/Responsiveness, and Maintainability.

---

## 1. Summary Matrix

| Quality Attribute | Standard / Target | Method & Tools | Measured Result | Detailed Report |
|---|---|---|---|---|
| **Performance & Scalability** | p95 < 800 ms (public, citizen read) and < 1,500 ms (citizen write, dispatcher); < 1% errors; > 99% checks | k6 multi-profile suite (`smoke`, `load`, `stress`, `spike`, `soak`) on isolated 1 CPU / 512 MB Docker stack | Load (50 VUs): all SLOs met, public p95 **16.9 ms**, **0.00% errors**. Spike (300 VUs): public p95 **20.1 ms** on the original host (-95.3% after #219/#220); a re-run on a second host measured **821 ms**, narrowly over the public SLO, and showed a 1,000-row map default failing every spike SLO (**3,492 ms**), so the default stays 200 | [`load-test.md`](load-test.md) (sections 5, 5.1, 6) |
| **Endurance / Memory Stability** | Zero memory leaks over sustained load | k6 10-minute `soak` profile (40 VUs) | **10,721 requests**, 0% failure, backend RSS flat at **99.5 MiB** | [`load-test.md`](load-test.md) |
| **Security, RBAC & Privacy** | Zero unauthenticated operational routes; zero PII leaks; CSRF & XSS protection | OpenAPI automated RBAC matrix (`test_rbac_matrix.py`), BFF `Origin` checks, Bandit, Semgrep, Gitleaks, Trivy, `pip-audit`, `npm audit`, Playwright XSS test | Every non-public `/api/v1/*` route enforces its role & permission guards; public coords rounded to 4 decimals; XSS payload neutralized in Leaflet popups | [`security-review.md`](security-review.md) |
| **Reliability & Audit Integrity** | Append-only SHA-256 hash-chained audit logs; race-free resource allocation | `SELECT ... FOR UPDATE` concurrency tests, DB trigger immutability tests, `verify-audit` CLI, savepoint transaction tests (#206) | Concurrent over-allocation cleanly returns `409 RESOURCE_CONFLICT`; audit hash-chain intact | [`testing.md`](testing.md) |
| **Database Query Plans** | Public-map and team-recommendation queries use indexes; no sort spills to disk | `scripts/explain_queries.py` (`EXPLAIN (ANALYZE, BUFFERS)`) with 50,000 synthetic verified incidents, rolled back afterwards | All four public-map variants use an index (0.6–127 ms); the recommendation query scans the small `resources` table (145 rows) sequentially, which is expected at that size; no disk sorts (section 3) | this report |
| **Audit Chain Integrity** | Every state change is in an append-only, SHA-256 hash-chained log | `python -m app.cli verify-audit` after the full backend suite, on the same database | **1,312 records verified, chain intact** | this report |
| **Usability & Accessibility (WCAG)** | Keyboard-only operation, screen-reader announcements, no horizontal overflow | Playwright E2E accessibility & layout specs (`keyboard-citizen.spec.ts`, `language-selector.spec.ts`, `scroll-layout.spec.ts`) | Radio groups use single tab stop + arrow keys; citizen reply works keyboard-only; language selector announces no-match & Escape closes | [`gui-testing.md`](gui-testing.md) |
| **Compatibility & Responsiveness** | Clean layout across mobile (`375px`) and desktop (`1280px`) viewports | Playwright viewport tests (`scroll-layout.spec.ts`, `navigation-consistency.spec.ts`, `language-selector.spec.ts`) | Zero horizontal overflow at `375px` and `1280px` across `/how-to`, `/about`, `/safety`, `/login`, `/signup`, `/forgot-password`; touch menu verified | [`gui-testing.md`](gui-testing.md) |
| **Maintainability & Test Effectiveness** | Clean static analysis; high mutation kill rate | Ruff, mypy, Radon (avg complexity A / 3.95), `mutmut 3` (3,787 mutants) | Mutation score improved **64.2% → 84.7%** (3,205 killed) | [`static-testing.md`](static-testing.md), [`mutation-testing.md`](mutation-testing.md) |

---

## 2. Key Non-Functional Defects Found & Resolved

1. **Event-Loop Blocking on Async Routes (#207):** Google OAuth and payment webhook ran synchronous DB calls on the FastAPI event loop. Moved to `run_in_threadpool` (verified by `test_event_loop_blocking.py`).
2. **Silent Transaction Rollback on Swallowed DB Errors (#206):** `_email_copy` and `record_dispatch_progress` caught DB errors without savepoints, poisoning the outer transaction. Wrapped in `SAVEPOINT`s (verified by `test_transaction_safety.py`).
3. **JWT Clock-Skew Rejection (#214):** Docker/VM clock drift caused intermittent `401` errors on freshly issued tokens. Added 5 s leeway in `decode_token` (verified by `test_token_clock_skew.py`).
4. **Read-Only Transaction Lock Contention (#219):** `GET /api/v1/public/shelters` used `db.transaction()` instead of `db.read_only()`, creating unnecessary transaction overhead under concurrent load.
5. **Unbounded Public Map Payload (#220):** `GET /api/v1/public/incidents` returned up to 1,000 rows unconditionally; added bounded `limit` query parameter (default 200, max 1000).

---

## 3. Query plans and audit integrity (measured 30 November 2026)

Both checks ran on a fresh PostgreSQL 16 + PostGIS container (`postgis/postgis:16-3.4`) right after the full backend suite (2,432 tests) had used it.

### 3.1 Query plans

`python scripts/explain_queries.py --database-url <test database> --synthetic 50000` inserted 50,000 simulated verified incidents in one transaction, ran `ANALYZE`, explained the exact SQL the API runs, and rolled back. The planner saw 50,021 incidents and 526 team resources.

| Query (endpoint) | Access path | Execution time | Findings |
|---|---|---:|---|
| Public incidents, no filter (`GET /api/v1/public/incidents`) | Bitmap index scan on `idx_incidents_public_verified`, top-N heap sort for the 200-row limit (51 kB in memory) | 126.7 ms | none |
| Public incidents, `district=Surat` | Same index, district filter | 51.5 ms | none |
| Public incidents, `scenario=cyclone` | Bitmap index scan on `idx_incidents_scenario` | 27.4 ms | none |
| Public incidents, Ahmedabad bounding box | Bitmap index scan on the spatial index `idx_incidents_geom` | 0.6 ms | none |
| Team recommendations (`GET /api/v1/dm/incidents/{id}/team-recommendations`) | Sequential scans of `resources` (145 rows) and `agencies` (121 rows) | 79.9 ms | sequential scan flagged; expected for tables this small, and no index is needed |

The 200-row default limit (PR #221) keeps the sort in memory: the planner sorts only the rows it returns.

### 3.2 Audit chain

`python -m app.cli verify-audit` re-computed the SHA-256 chain over the audit log the test suite had written:

```text
[AUDIT INTEGRITY VERIFIED] Audit chain intact: 1312 record(s) cryptographically verified.
```

The database triggers that block `UPDATE` and `DELETE` on `audit_logs` are tested separately: `test_auth.py` checks that each audit row carries 64-character `row_hash` and `prev_hash` values and that an `UPDATE` or `DELETE` on `audit_logs` raises an error, and `test_state_change_audit.py` checks that state changes write their audit rows.
