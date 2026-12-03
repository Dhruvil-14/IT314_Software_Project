# ResQ: Unit & White-Box Testing Report

| Field | Detail |
|---|---|
| **Project** | ResQ — Disaster Response Coordination Hub (DRCH) for Gujarat |
| **Course / Institution** | IT314 Software Engineering · DA-IICT (Autumn 2026–27) |
| **Group / Instructor** | Group 30 (Leader: Siddh Shah) · Instructor: Prof. Saurabh Tiwari |
| **Document** | 13 · Unit & White-Box Testing Report (PyTest Coverage & State-Machine Path Verification) |
| **Release** | v1.0.0 |

Unit and white-box testing verifies individual functions, domain services, and route handlers either in isolation (with external dependencies replaced by test doubles) or against a PostgreSQL 16 + PostGIS test database. Test cases are derived systematically from source code structure: every conditional guard, fallback, and exception branch is exercised with explicit assertions.

---

## 1. Summary

| Suite | Tests | Result | Statement coverage | Branch coverage |
|---|---:|---|---:|---:|
| Backend (`backend/tests`, FastAPI app `app/`) | 2,432 | **2,432 passed, 0 failed** | **95.96%** (6,984 / 7,278) | **89.15%** (1,799 / 2,018) |
| AI service (`ai-workers/tests`; `service/`, `triage_service.py`, `rules.py`) | 642 | **642 passed, 0 failed** | 96.3% (569 / 591) | 93.3% (166 / 178) |
| Text-model scripts (`models/text_model/testing`) | 6 | **6 passed** | 32% of `train/` (training scripts) | see section 6 |

coverage.py reports the backend's combined figure (statements and branches together) as **94.5%**.

**Against the course target of 100% code coverage:** the backend reaches 95.96% of statements and 89.15% of branches, not 100%. The remaining 294 statements and 219 branches are listed by module in section 6, with the reason each is not covered (mostly operator commands, rare third-party answer shapes and checks that the API cannot reach).

Before the coverage work in this phase, the same backend suite had 2,223 tests with 91.89% statement and 79.83% branch coverage (combined 89.3%). The 209 tests added in nine new files (section 4) raised branch coverage by **9.3 points**.

---

## 2. Approach

| Technique | What it means here | Example |
|---|---|---|
| **Statement coverage** | Every executable line runs at least once | Measured by coverage.py over `app/` |
| **Branch coverage** | Both outcomes of every `if`, loop and boolean short-circuit are taken | `update_resource`: the version check passes and fails; units in use are below and above the new total |
| **Condition and error-path testing** | Each guard is driven to its refusal: wrong role, missing permission, missing MFA, unknown id, stale version, invalid state | `PATCH /dm/resources/{id}` answers `409 VERSION_CONFLICT` with the current version in the error details |
| **Path testing on state machines** | The allowed and refused transitions of the incident and dispatch state machines are walked end to end (section 5) | `SUBMITTED → VERIFIED → DISPATCHED → RESOLVED → CLOSED` and the refusal of any move out of a final state |
| **Isolation by test doubles** | External HTTP (classifiers, SACHET, Google Maps, Nominatim, SMTP) is replaced with `httpx.MockTransport` or `monkeypatch`, so retries, timeouts, 304 responses and malformed answers can be forced | `test_classification_clients_branches.py` feeds the client every malformed answer shape |
| **Database-backed tests** | Real PostgreSQL + PostGIS for row locks (`SELECT ... FOR UPDATE`), advisory locks, triggers that keep the audit log immutable, spatial queries and RBAC | `test_dispatch.py` sends four concurrent allocations: one `201`, three `409` |
| **Mutation feedback** | Surviving mutants pointed at weak assertions, which were then strengthened | **Document 16: Mutation Testing Report** |

Every test asserts an observable result: the status code and the error code of the standard error format, the database row, the audit entry, or the returned value. Each refused request also checks that nothing changed.

---

## 3. Environment and method of measurement

| Item | Value |
|---|---|
| Database | `postgis/postgis:16-3.4` in Docker, fresh container; `conftest.py` applies migrations 01–22 and the reference and demo seeds |
| Python and tools | Python 3.13, pytest 9.1, pytest-cov 7.1 (coverage.py 7.17), serial run (no xdist) |
| Command | `python -m pytest tests -q --cov=app --cov-branch --cov-report=term-missing --cov-report=json` from `backend/` |
| Wall time | 9 min 38 s with the database; the 1,445 tests that need no database run in 35 s on their own |
| Isolation | `conftest.py` forces `PAYMENT_GATEWAY=mock` and `CLASSIFIER_MODE=off`, and blanks the gateway, SMTP and model-service variables, so a developer's `.env.local` cannot send tests to real services (before this fix, 29 tests failed on a machine with live settings in `.env.local`) |

Of the 2,432 backend tests, **987 need PostGIS** and **1,445 do not**: with the database unreachable, the run gives 1,445 passed and 987 skipped. CI runs the full suite with `REQUIRE_DB_TESTS=1`, so a database test can never be silently skipped there.

**Note on 4 errors in the Windows run:** the four parametrised cases of `test_ingestion_adversarial.py::test_sanitiser_stays_fast_on_hostile_long_input` pass, but on Windows pytest cannot write their very long test ids into the `PYTEST_CURRENT_TEST` environment variable (limit 32,767 characters) during teardown. This is a platform limit of the local machine; CI runs on Linux, where the variable has no such limit.

### 3.1 Coverage by package (backend)

| Package | Files | Statements | Branches |
|---|---:|---:|---:|
| `app/*.py` (config, security, audit, geo, uploads, rate limit, CLI, …) | 13 | 93.3% (1,113 / 1,193) | 84.6% (286 / 338) |
| `app/payments` | 4 | 96.2% (200 / 208) | 100% (28 / 28) |
| `app/routers` (citizen, auth, public, field, donations, admin, …) | 8 | 97.0% (1,449 / 1,494) | 89.9% (320 / 356) |
| `app/routers/dm` (dispatcher console) | 18 | 98.3% (1,753 / 1,783) | 93.3% (433 / 464) |
| `app/schemas` | 3 | 100% (143 / 143) | — |
| `app/services` | 14 | 94.2% (1,355 / 1,438) | 85.3% (389 / 456) |
| `app/services/classification` | 6 | 94.1% (428 / 455) | 88.5% (138 / 156) |
| `app/services/ingest` | 6 | 96.3% (543 / 564) | 93.2% (205 / 220) |
| **Total** | **72** | **95.96%** | **89.15%** |

---

## 4. Coverage added in this phase

### 4.1 Phase 1 statement-coverage additions

| Module | Before | After (statements) | White-box paths covered | Test file |
|---|---|---|---|---|
| `app/services/spatial_sync.py` | 0% | **100%** | ETag/Last-Modified 304 skip, HTTP error fallback, GeoJSON parse errors, empty features, district upserts | `test_spatial_sync.py` |
| `app/routers/dm/staff.py` | 40% | **100%** | Direct provisioning with MFA, email invitation, duplicate email 409, invalid permission 422, self-modification 400, MFA reset revokes sessions | `test_dm_staff.py` |
| `app/routers/dm/ingestion.py` | 58% | **100%** | `DISPATCH`/`SUPERVISOR` permission guard, no-database fallback, `run_ingestion("ALL")` | `test_dm_ingestion_router.py` |
| `app/migrate.py` | 0% | **93%** | Advisory lock acquire and release (also on error), incremental tracking, reference vs development-only seeds | `test_migrate.py` |
| `app/geo.py` | 57% | **97%** | PostGIS polygon cache loading, Google Maps → Nominatim fallback, district caching | `test_geo_cache_and_geocoding.py` |
| `app/services/email.py` | 68% | **100%** | SMTP SSL (465), STARTTLS with login (587), HTML part, transport failure returns `False` | `test_email_smtp.py` |
| `app/errors.py` | 80% | **100%** | `ConfigError` (503), `psycopg.Error` (503), unhandled exception (500) | `test_error_handlers.py` |

### 4.2 Final branch-coverage expansion

The modules with the most missed branches were tested from their uncovered lines. Branch figures are covered / total.

| Module | Branches before | Branches after | Main paths now tested | Test file (tests) |
|---|---:|---:|---|---|
| `routers/dm/resources.py` | 9 / 36 | **36 / 36** | All list filters; unknown or inactive agency; version conflict; units in use below a new total; status rules when capacity changes; reserve and release with double-release refusal | `test_dm_resources_router.py` (34) |
| `routers/dm/signals.py` | 15 / 26 | **26 / 26** | Promote and dismiss of unknown signals; missing ingest account (503, nothing written); delete rules: permission, rationale, replay source, already promoted, tombstone and audit | `test_dm_signals_branches.py` (11) |
| `routers/dm/dispatches.py` | 32 / 44 | **44 / 44** | Duplicate resource lines; unknown agency; queue filters; escalation permission and state; agency messages (wrong incident, inactive recipient, double outcome) | `test_dm_dispatches_branches.py` (11) |
| `routers/dm/ai.py` | 35 / 46 | **46 / 46** | Decision rules (MODIFIED without fields, applying a rejection, missing version); stale version; out-of-scope; an applied decision changes scenario and priority but never the status | `test_dm_ai_branches.py` (12) |
| `services/classification/clients.py` | 28 / 38 | **38 / 38** | Every malformed classifier answer; probability checks and clamping; blank text after scrubbing sends nothing; URL normalisation | `test_classification_clients_branches.py` (24) |
| `services/ingest/sachet.py` | 66 / 114 | **113 / 114** | CAP parsing (missing identifier or info block, area and centroid fallbacks, circle and polygon); RSS/Atom link filtering; HTTP 304, 503, oversize and redirect; local-file paths | `test_sachet_adapter.py` (49) |
| `routers/dm/aid.py` | 32 / 68 | **66 / 68** | Needs, allocations, delivery events and campaigns: every refusal (`DUPLICATE_NEED`, `OVER_ALLOCATED`, `NEED_CLOSED`, `INCOMPATIBLE_AID`, `CAMPAIGN_ACTIVE`, …) with audit rows | `test_dm_aid_router.py` (35) |
| `routers/dm/content.py` | 25 / 58 | **55 / 58** | Public updates and safety content: draft, edit, approve, publish, archive, with every `409` and the publisher permission | `test_dm_content_router.py` (27) |
| `routers/dm/incidents.py` | 52 / 68 | **57 / 68** | Date, text, priority and radius filters; unpaired coordinates; priority with a rejection | `test_dm_incidents_branches.py` (6) |

The few branches still open in these modules are not reachable through the API. Examples are a "not found" check that runs right after a successful insert in the same transaction, and a guard made unreachable by a database `CHECK` constraint.

---

## 5. Path testing on the state machines

coverage.py measures statements and branches; it does not measure paths. For the two state machines that carry the human-in-the-loop rules, the paths were listed from the transition tables in the code and each was matched to a test.

**Incident** (`app/services/incidents.py`, `TRANSITIONS`):

| Path | Tested in |
|---|---|
| `SUBMITTED → VERIFIED → DISPATCHED → RESOLVED → CLOSED`, with each stage visible to the reporter | `test_incident_lifecycle.py`, `test_scenario_dispatch_field_flow.py` |
| `SUBMITTED → NEEDS_INFORMATION`, the citizen replies (text or corrected location), then a decision | `test_incidents.py::test_information_request_and_rejection`, `test_citizen_incidents.py::test_reply_to_information_request` |
| `SUBMITTED → REJECTED`, then reopen | `test_incidents.py` |
| Closed without being resolved (no resolved stage shown) | `test_incident_lifecycle.py` |
| Any move out of a final state, and priority on a rejected incident, refused (`409 INVALID_TRANSITION`) | `test_incidents.py`, `test_dm_incidents_branches.py` |

**Dispatch** (`app/services/dispatch.py`, `DISPATCH_TRANSITIONS`):

| Path | Tested in |
|---|---|
| `REQUESTED → ACKNOWLEDGED → DISPATCHED → COMPLETED` (resources released, incident left open for the dispatcher) | `test_dispatch_transitions.py`, `test_scenario_dispatch_field_flow.py` |
| `REQUESTED → REJECTED` with a reason (resources released) | `test_dispatch_transitions.py` |
| `ACKNOWLEDGED` or `DISPATCHED → FAILED` | `test_dispatch.py` |
| Acknowledgement when not `REQUESTED`, and any move out of a final state, refused | `test_dispatch_transitions.py`; the transition table itself in `test_units.py` |
| Another team cannot see or act on the dispatch | `test_scenario_dispatch_field_flow.py` |

Every transition writes an audit row in the same transaction; `test_state_change_audit.py` checks that, and the full run ended with the audit chain intact (detailed in **Document 17: Non-Functional Testing Report**).

---

## 6. Modules with the most uncovered branches

| Module | Branches | Why the rest is not covered |
|---|---:|---|
| `services/ingestion.py` | 93 / 130 | Scheduler and adapter error paths that need a running feed or a timed lock; the next candidate for tests |
| `geo.py` | 91 / 114 | Fallbacks between Google Maps, Nominatim and the PostGIS cache for rare answer shapes |
| `routers/auth.py` | 86 / 102 | Google sign-in and email-verification edge cases |
| `cli.py` | 25 / 38 | Operator commands that print and exit |
| `services/classification/worker.py` | 25 / 36 | Retry back-off timing and sweep corner cases |

The AI service's few uncovered lines are the real calls to external LLM providers (`service/llm.py`), which tests replace with fakes. The `models/text_model/train/` scripts (32% covered) are offline training programs: their tests check the data split and the help-need evaluation, not a full training run.

---

## 7. Defects found by these tests

Writing tests from the code exposed defects recorded in the central QA Defect List and left untouched in the codebase pending owner sign-off:

| ID | Severity | Finding |
|---|---|---|
| D-28 | P1 | Reserving or releasing a resource against a dispatch needs only the DM role, not the `DISPATCH` permission |
| D-25 | P2 | Renaming a campaign skips the duplicate-title check that creation applies |
| D-26 | P2 | Reopening a need skips the duplicate-need check |
| D-27 | P2 | A Windows drive path as the SACHET feed is treated as a URL |
| D-29 | P2 | Editing a public update does not trim the title and body |

The test environment defect (live settings in `.env.local` leaking into tests) was fixed in `conftest.py`.

---

## 8. How to reproduce

```bash
docker run -d --name resq-test-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=drch_test -p 5432:5432 postgis/postgis:16-3.4
cd backend
export TEST_DATABASE_URL="postgresql://postgres:postgres@localhost:5432/drch_test"
python -m pytest tests -q --cov=app --cov-branch --cov-report=term-missing

cd ../ai-workers
python -m pytest tests -q --cov=service --cov=triage_service --cov=rules --cov-branch
```

Refer to the **Test Suite Reference** for fixture architecture, CI skipped-test guards (`REQUIRE_DB_TESTS=1`), and guarded seed-reset commands.
