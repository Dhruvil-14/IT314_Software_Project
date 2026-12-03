# ResQ: Non-Functional Testing Report

| Field | Detail |
|---|---|
| **Project** | ResQ — Disaster Response Coordination Hub (DRCH) for Gujarat |
| **Course / Institution** | IT314 Software Engineering · DA-IICT (Autumn 2026–27) |
| **Group / Instructor** | Group 30 (Leader: Siddh Shah) · Instructor: Prof. Saurabh Tiwari |
| **Document** | 17 · Non-Functional Testing Report (Performance, Security, Reliability, Usability, Compatibility & Maintainability) |
| **Release** | v1.0.0 |

This report consolidates all **Non-Functional Testing** performed on ResQ across Performance & Scalability, Endurance & Volume Stability, Security & Privacy, Reliability & Audit Integrity, Database Query Plans, Usability/Accessibility, Compatibility, and Maintainability.

---

## 1. Summary Matrix

| Quality Attribute | Standard / Target | Method & Tools | Measured Result | Detailed Report |
|---|---|---|---|---|
| **Performance & Scalability** | p95 < 800 ms (public, citizen read) and < 1,500 ms (citizen write, dispatcher); < 1% errors; > 99% checks | k6 multi-profile suite (`smoke`, `load`, `stress`, `spike`, `soak`) on 1 CPU / 512 MB Docker stack; Apache JMeter `5.6.3` (`Smoke`, `Load`, `Stress`, `Spike`, `Endurance`, `Volume`) against live Render staging | **k6:** Load (50 VUs) met all SLOs (`16.9 ms` public p95, `0.00%` err); Spike (300 VUs) cut public p95 **95.3%** (`423.6 → 20.1 ms`; second-host re-run kept `limit=200` default). **JMeter (9,371 live samples):** `0.00%` err on Smoke (`947 ms` avg), Load (`499 ms`), Spike (`850 ms`, `32.79 req/s`), Volume (`521 ms`); `0.067%` (1/1,500) on 30-thread Stress (`621 ms` avg) | **Document 18: Load & Performance Testing Report** (Sections 5–7) |
| **Endurance & Volume Stability** | Zero memory leaks or error creep under sustained cloud & container load | k6 10-min `soak` (40 VUs, Docker); Apache JMeter 15-min `Endurance` (5 threads) & `Volume` (5 threads × 20 loops) on live Render staging | **k6 soak:** `10,721` reqs, `0%` err, RSS flat at **99.5 MiB**. **JMeter Endurance:** `6,114` reqs over 15 min, `486 ms` avg, `0.000%` err, `10.18 req/s`. **JMeter Volume:** `500` reqs, `521 ms` avg, `0.00%` err, `11.4 req/s` | **Document 18: Load & Performance Testing Report** (Sections 6, 7) |
| **Security, RBAC & Privacy** | Zero unauthenticated operational routes; zero PII leaks; CSRF & XSS protection | OpenAPI automated RBAC matrix (`test_rbac_matrix.py`), BFF `Origin` checks, Bandit, Semgrep, Gitleaks, Trivy, `pip-audit`, `npm audit`, Playwright XSS test | Every non-public `/api/v1/*` route enforces its role & permission guards; public coords rounded to 4 decimals; XSS payload neutralized in Leaflet popups | **Security & Privacy Review Report** |
| **Reliability & Audit Integrity** | Append-only SHA-256 hash-chained audit logs; race-free resource allocation | `SELECT ... FOR UPDATE` concurrency tests, DB trigger immutability tests, `verify-audit` CLI, savepoint transaction tests | Concurrent over-allocation cleanly returns `409 RESOURCE_CONFLICT`; audit hash-chain intact | **Test Suite Reference** |
| **Database Query Plans** | Public-map and team-recommendation queries use indexes; no sort spills to disk | `scripts/explain_queries.py` (`EXPLAIN (ANALYZE, BUFFERS)`) with 50,000 synthetic verified incidents, rolled back afterwards | All four public-map variants use an index (0.6–127 ms); the recommendation query scans the small `resources` table (145 rows) sequentially, which is expected at that size; no disk sorts (Section 3) | This report |
| **Audit Chain Integrity** | Every state change is in an append-only, SHA-256 hash-chained log | `python -m app.cli verify-audit` after the full backend suite, on the same database | **1,312 records verified, chain intact** | This report |
| **Usability & Accessibility (WCAG)** | Keyboard-only operation, screen-reader announcements, no horizontal overflow | Playwright E2E accessibility & layout specs (`keyboard-citizen.spec.ts`, `language-selector.spec.ts`, `scroll-layout.spec.ts`) | Radio groups use single tab stop + arrow keys; citizen reply works keyboard-only; language selector announces no-match & Escape closes | **Document 15: GUI Testing Report** |
| **Compatibility & Responsiveness** | Clean layout across mobile (`375px`) and desktop (`1280px`) viewports | Playwright viewport tests (`scroll-layout.spec.ts`, `navigation-consistency.spec.ts`, `language-selector.spec.ts`) | Zero horizontal overflow at `375px` and `1280px` across `/how-to`, `/about`, `/safety`, `/login`, `/signup`, `/forgot-password`; touch menu verified | **Document 15: GUI Testing Report** |
| **Maintainability & Test Effectiveness** | Clean static analysis; high mutation kill rate | Ruff, mypy, Radon (avg complexity A / 3.95), `mutmut 3` (3,787 mutants) | Mutation score improved **64.2% → 84.7%** (3,205 killed) | **Documents 16 & 19: Mutation & Static Testing** |

---

## 2. Key Non-Functional Defects Found & Resolved

1. **Event-Loop Blocking on Async Routes:** Google OAuth and payment webhooks ran synchronous DB calls on the FastAPI event loop. Offloaded to `run_in_threadpool` (verified by `test_event_loop_blocking.py`).
2. **Silent Transaction Rollback on Swallowed DB Errors:** `_email_copy` and `record_dispatch_progress` caught DB errors without savepoints, poisoning the outer transaction. Wrapped in `SAVEPOINT`s (verified by `test_transaction_safety.py`).
3. **JWT Clock-Skew Rejection:** Container VM clock drift caused intermittent `401` errors on freshly issued tokens. Added `5 s` leeway in `decode_token` (verified by `test_token_clock_skew.py`).
4. **Read-Only Transaction Lock Contention:** `GET /api/v1/public/shelters` used `db.transaction()` instead of `db.read_only()`, creating unnecessary transaction overhead under concurrent load.
5. **Unbounded Public Map Payload:** `GET /api/v1/public/incidents` returned up to `1,000` rows unconditionally; added bounded `limit` query parameter (default `200`, max `1,000`).

---

## 3. Query plans and audit integrity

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

The `200`-row default keeps the sort in memory: the planner sorts only the rows it returns.

### 3.2 Audit chain

`python -m app.cli verify-audit` re-computed the SHA-256 chain over the audit log the test suite had written:

```text
[AUDIT INTEGRITY VERIFIED] Audit chain intact: 1312 record(s) cryptographically verified.
```

The database triggers that block `UPDATE` and `DELETE` on `audit_logs` are tested separately: `test_auth.py` checks that each audit row carries 64-character `row_hash` and `prev_hash` values and that an `UPDATE` or `DELETE` on `audit_logs` raises an error, and `test_state_change_audit.py` checks that state changes write their audit rows.

---

## 4. Live Staging Performance, Endurance & Volume Verification (Apache JMeter 5.6.3)

To complement the isolated Docker/k6 benchmarks with live-internet telemetry against Render + Neon PostgreSQL/PostGIS (`https://drch-backend-latest.onrender.com`), all six Apache JMeter `5.6.3` profiles (`ResQ_Performance_Testing.jmx`) were executed against the staging deployment (**9,371 HTTP samples total**, HTTP `200` response assertions):

| JMeter Profile | Config (Threads / Ramp / Loops or Duration) | Total Samples | Avg Latency | Max Latency | Error Rate | Throughput |
|---|---|---:|---:|---:|---:|---:|
| **Smoke Test** (7 endpoints incl. auth & create) | 1 / 1 s / 1 | 7 | 947 ms | 2,033 ms | 0.00% | 1.1 req/s |
| **Load Test** (5 read endpoints) | 10 / 20 s / 10 | 500 | 499 ms | 1,167 ms | 0.000% | 8.52 req/s |
| **Stress Test** (5 read endpoints) | 30 / 30 s / 10 | 1,500 | 621 ms | 4,508 ms | 0.067% (1 err) | 26.71 req/s |
| **Spike Test** (5 read endpoints) | 30 / 1 s / 5 | 750 | 850 ms | 1,666 ms | 0.000% | 32.79 req/s |
| **Endurance Test** (5 read endpoints) | 5 / 10 s / 15 min | 6,114 | 486 ms | 1,331 ms | 0.000% | 10.18 req/s |
| **Volume Test** (5 read endpoints) | 5 / 10 s / 20 | 500 | 521 ms | 1,076 ms | 0.00% | 11.4 req/s |

Key non-functional findings added by the live JMeter suite (full per-endpoint breakdown in **Document 18: Load & Performance Testing Report, Section 7**):
1. **Authentication & Write Overhead vs Reads on Live Staging:** In the Smoke flow, `POST /api/v1/auth/login` took `2,033 ms` (Argon2id + Neon RTT) and `POST /api/v1/incidents` took `1,330 ms` (PostGIS geofence + transaction + audit chain), while citizen/public reads remained at `530–1,005 ms` on cold start and `347–585 ms` average once warm.
2. **Sustained Cloud Endurance & Volume Reliability:** `6,114` continuous requests over 15 minutes (`Endurance`) and `500` repeated requests (`Volume`) completed with **0 errors**, confirming no Neon connection starvation or response-time drift over time.
3. **Free-Tier Cloud Concurrency Limit Under Stress:** Rapid 30-thread burst traffic (`Spike`) completed `750` requests at `32.79 req/s` with `0.000%` errors, while prolonged 30-thread `Stress` produced a single error on `GET /api/v1/public/incidents` (`1/300 = 0.333%`, `4,508 ms` max), highlighting single-instance free-tier Render limits.
