# System & Black-Box Testing Report

System testing validates the **complete, integrated ResQ platform** (Next.js BFF + FastAPI + PostGIS) from an external user's perspective without relying on internal implementation details. It covers **Black-Box Test Cases** (equivalence partitioning, boundary value analysis, positive/negative partitions, state transitions), **Acceptance Level Test Cases**, and **Defect Linkage** mapped to the three supported disaster scenarios (`cyclone`, `industrial_fire`, `urban_flooding`).

---

## 1. Execution Mechanisms & Test Environment

| Mechanism | Scope | Target Environment | Evidence |
|---|---|---|---|
| **HTTP Black-Box Smoke** | Core citizen-to-map loop over live HTTP | Local Docker / Staging | `scripts/smoke.py` |
| **End-to-End Scenario Runner** | Full `SUBMITTED → VERIFIED → DISPATCHED → RESOLVED → CLOSED` lifecycle (3 consecutive runs) | Staging only (creates real operational records) | `scripts/scenario_run.py` |
| **Full-Stack Integration Scenarios** | PostGIS-backed end-to-end API flows for Cyclone, Industrial Fire, Urban Flooding | CI / Local PostGIS (`TEST_DATABASE_URL`) | `backend/tests/test_scenario_dispatch_field_flow.py`, `frontend/e2e/cyclone.spec.ts`, `frontend/e2e/industrial-fire.spec.ts`, `frontend/e2e/urban-flooding.spec.ts` |
| **OpenAPI RBAC Matrix** | Every `/api/v1/*` route tested for `401`/`403` role & permission boundaries | CI / Local PostGIS | `backend/tests/test_rbac_matrix.py` |
| **System Black-Box & BVA Suite** | Schema EP/BVA, auth/MFA, AI advisory gate, field stealth isolation | Local (`TestClient`) + CI PostGIS | `backend/tests/test_system_blackbox_acceptance.py` |

---

## 2. Black-Box Test Cases (EP, BVA, Positive & Negative)

| TC-ID | Objective | Preconditions | Input (Partition / Boundary) | Execution Steps | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|---|
| **BB-01** | Verify valid Gujarat incident submission (`POST /api/v1/incidents`) | Authenticated `NORMAL_USER` | `scenario="cyclone"`, Porbandar `(21.6417, 69.6293)`, `description` 10–2000 chars | `POST /api/v1/incidents` with bearer token & `Idempotency-Key` | `201 Created`, `status="SUBMITTED"`, district resolved | Verified in `test_citizen_incidents.py` & `cyclone.spec.ts`; schema BVA passed locally | **PASS** (CI PostGIS / Local BVA) |
| **BB-02** | Reject out-of-Gujarat coordinates (Geofence negative boundary) | Authenticated `NORMAL_USER` | Jaipur `(26.9124, 75.7873)` | `POST /api/v1/incidents` | `422 Unprocessable Entity`, `OUTSIDE_GUJARAT` | Verified in `scripts/smoke.py` & `cyclone.spec.ts` | **PASS** (CI PostGIS) |
| **BB-03** | Enforce scenario enum & description/people BVA (`IncidentCreate`) | None (schema) / Authenticated user | Valid: `cyclone`, `industrial_fire`, `urban_flooding`, `description` 10 & 2000 chars, `people_affected` 0 & 1,000,000; Invalid: `earthquake`, 9 & 2001 chars, `-1` & `1,000,001` | Validate via `IncidentCreate` & `POST /api/v1/incidents` | Valid accepted; invalid rejected (`422` / `ValidationError`) | `test_bb_incident_schema_equivalence_and_bva` passed locally | **PASS** (Local) |
| **BB-04** | Enforce incident submission idempotency | Authenticated `NORMAL_USER` | Replay identical `Idempotency-Key` header | Send `POST /api/v1/incidents` twice with same key | Returns original incident; no duplicate row | Verified in `scripts/smoke.py` & `test_citizen_incidents.py` | **PASS** (CI PostGIS) |
| **BB-05** | Enforce public map privacy, coordinate rounding & bounded `limit` (`GET /api/v1/public/incidents`) | Mix of `SUBMITTED` & `VERIFIED` incidents | Unverified vs verified; `limit` omitted (200), `limit=2`, `limit=0`, `limit=1001` | `GET /api/v1/public/incidents` | Unverified hidden; PII stripped; 4-decimal coords; `limit<1` or `>1000` → `422` | Verified in `test_public_api.py` (skipped locally when PostGIS offline; green in CI) | **SKIPPED locally** (PostGIS offline) / **PASS** (CI) |
| **BB-06** | Enforce signup validation, lockout & DM MFA (`POST /api/v1/auth/signup`, `/login`, `/mfa/verify`) | Registered citizen & DM staff | Invalid email/phone/blank name; weak password; 5 wrong passwords; DM login + wrong/valid TOTP | Call `/auth/signup`, `/auth/login`, `/auth/mfa/verify` | Invalid inputs → `422`; weak password → `422 WEAK_PASSWORD`; lockout returns `401`; DM requires TOTP | `test_bb_auth_signup_password_and_email_partitions` **PASS** locally; `test_bb_auth_weak_password_and_mfa_challenge` skipped (PostGIS offline) | **PASS** (Local EP) / **SKIPPED locally** (DB) |
| **BB-07** | Prevent concurrent resource double-booking (`POST /api/v1/dm/incidents/{id}/dispatches`) | Verified incident; team resource with `available_qty=1` | Concurrent allocations exceeding `available_qty` | Dispatch same resource concurrently | First succeeds (`201`); second returns `409 RESOURCE_CONFLICT` | Verified in `test_dispatch.py` & `test_resources.py` | **PASS** (CI PostGIS) |
| **BB-08** | Reject tampered payment HMAC & handle webhook replay (`POST /api/v1/donations/{id}/verify`, `/payments/webhook/{slug}`) | Pending donation order | Tampered signature; duplicate webhook; wrong amount/currency | Submit verify & webhook requests | Tampered → `400 INVALID_SIGNATURE`; replay → `200 DUPLICATE_EVENT`; wrong amount rejected | Verified in `test_donations.py` & `test_razorpay_gateway.py` | **PASS** (CI PostGIS) |
| **BB-09** | Enforce RBAC anonymous `401` and role/permission `403` boundaries | Anonymous, `NORMAL_USER`, `FIELD_TEAM`, `DISASTER_MGMT` | Anonymous calls to `/incidents`, `/me/incidents`, `/dm/incidents`, `/field/assignments`, `/dm/staff`; unauthorized `/dm/staff` | Send unauthenticated & cross-role requests | Anonymous → `401`; wrong role → `403 ROLE_REQUIRED`; missing permission → `403 PERMISSION_REQUIRED` | `test_bb_anonymous_requests_rejected_401` **PASS** locally; full matrix in `test_rbac_matrix.py` | **PASS** (Local `401`) / **PASS** (CI Matrix) |
| **BB-10** | Validate attachment uploads (`POST /api/v1/me/incidents/{id}/attachments`) | Citizen incident | Valid PNG; non-image bytes; wrong MIME; oversized; over limit | Upload multipart files | Valid → `201` (EXIF stripped); fake → `415 INVALID_IMAGE`; wrong type → `415`; oversized → `413`; over limit → `409` | Verified in `test_units.py` (EXIF stripping passed locally) & `test_citizen_attachments.py` | **PASS** (Local EXIF) / **PASS** (CI DB) |
| **BB-11** | Enforce `InformationReply` BVA (`POST /api/v1/me/incidents/{id}/information-response`) | Incident in `NEEDS_INFORMATION` | Valid 3-char message; whitespace-padded `"  a "`; empty payload | Validate `InformationReply` | 3-char accepted; whitespace-only & empty rejected (`422` / `ValidationError`) | `test_bb_information_reply_bva` **PASS** locally | **PASS** (Local) |
| **BB-12** | Verify AI triage remains strictly advisory (`POST /api/v1/dm/incidents/{id}/ai/triage`) | `VERIFIED` incident | Valid triage request | Call AI triage endpoint, then `GET /api/v1/dm/incidents/{id}` | Returns advisory `200`/`201` (or `503` if model offline); incident stays `VERIFIED` | `test_bb_ai_triage_remains_strictly_advisory` defined; skipped locally (PostGIS offline) | **SKIPPED locally** (PostGIS offline) |
| **BB-13** | Verify field cross-team stealth isolation (`POST /api/v1/field/dispatches/{id}/acknowledge`) | Dispatch assigned to Team A; caller is Team B | Team B attempts to acknowledge Team A's dispatch | `POST /api/v1/field/dispatches/{id}/acknowledge` | `404 Not Found` (stealth isolation) | `test_bb_field_cross_team_stealth_isolation` defined; skipped locally (PostGIS offline) | **SKIPPED locally** (PostGIS offline) |
| **BB-14** | Verify clean `503` degradation when DB is unavailable | Backend process with no reachable database | Calls to `/api/v1/field/profile`, `/field/assignments`, `/dm/dashboard` | Send authenticated/unauthenticated requests without DB | `503 Service Unavailable`, zero demo data leaked | `test_database_unavailable.py` (6/6 tests) **PASS** locally | **PASS** (Local) |

---

## 3. Acceptance Testing Report (End-to-End Workflows)

### AT-01: Citizen Incident Reporting & Public Map Visibility
- **Objective:** Confirm citizen submissions stay private until dispatcher verification and publish without PII.
- **Preconditions:** Registered citizen account; clean coordinates in Gujarat.
- **Execution Steps:**
  1. Citizen submits a `cyclone` report in Porbandar (`POST /api/v1/incidents`).
  2. Query `GET /api/v1/public/incidents` — verify `SUBMITTED` report is hidden.
  3. Dispatcher signs in with password + TOTP MFA and verifies the incident (`VERIFIED`).
  4. Query `GET /api/v1/public/incidents` — verify 4-decimal coordinates and zero reporter PII.
- **Result:** Automated & passing in CI (`scripts/smoke.py`, `frontend/e2e/cyclone.spec.ts`).

### AT-02: Full Operational Dispatch & Field Execution Lifecycle
- **Objective:** Confirm end-to-end coordination from submission to closure with immutable audit logs.
- **Preconditions:** Verified incident; `AVAILABLE` field team assigned to an agency.
- **Execution Steps:**
  1. Dispatcher reviews advisory AI recommendations (`ai_recommendations`) — never auto-dispatches.
  2. Dispatcher creates dispatch (`REQUESTED`) for the field team.
  3. Field responder transitions `ACKNOWLEDGED → EN_ROUTE → ON_SCENE → COMPLETED`.
  4. Dispatcher marks `RESOLVED` → `CLOSED`; citizen timeline matches full progression.
  5. `python -m app.cli verify-audit` confirms SHA-256 hash-chain integrity.
- **Result:** Automated & passing in CI (`backend/tests/test_scenario_dispatch_field_flow.py`); staging execution via `scripts/scenario_run.py --runs 3` (never run against production).

### AT-03: Two-Way Citizen–Dispatcher Information Request
- **Objective:** Confirm dispatcher clarification requests reach citizens and replies re-queue verification.
- **Preconditions:** Incident transitioned to `NEEDS_INFORMATION`.
- **Execution Steps:**
  1. Citizen views dispatcher's question on `/my-reports`.
  2. Citizen submits reply (`InformationReply`); backend refusals render inline without losing input.
  3. Incident returns to `SUBMITTED` / verification queue.
- **Result:** Automated & passing (`frontend/e2e/citizen-information-reply.spec.ts`, `test_bb_information_reply_bva`).

### AT-04: Donation Checkout, Receipt & Failure Handling
- **Objective:** Confirm sandbox donation receipts and deterministic `FAILED` endings.
- **Preconditions:** Active donation campaign.
- **Execution Steps:**
  1. Donor completes sandbox checkout and views printable receipt.
  2. Cancelled, declined, or 30-minute expired orders transition to `FAILED` with audited failure reasons.
- **Result:** Automated & passing (`frontend/e2e/donation-receipts.spec.ts`, `backend/tests/test_donation_endings.py`).

---

## 4. Defect Linkage

| Defect / Issue | Description | Impact on System Testing | Status |
|---|---|---|---|
| **D-07** | Image classifier service not deployed in release | Photo analysis returns labelled `503 AI_PHOTO_UNAVAILABLE`; tested via fallback/mock paths | Open (written decision in `defect-list.md`) |
| **D-08** | Text dataset not frozen; `/triage` uses rules baseline | `AT-02` / `BB-12` validate advisory rules baseline & unavailability handling | Open (`defect-list.md`) |
| **D-11** | Live staging 3-run scenario & rehearsal tracking | Staging-only execution via `scripts/scenario_run.py --runs 3` | Open (`defect-list.md`) |
| **D-14** | Local backend test hang when DB unreachable | Resolved — `conftest.py` clears `DATABASE_URL` and skips `@pytest.mark.db` tests cleanly | Fixed (`defect-list.md`) |
| **#206, #207, #214** | Savepoint rollback, async event-loop blocking, JWT clock skew | Regression tests added (`test_transaction_safety.py`, `test_event_loop_blocking.py`, `test_token_clock_skew.py`) | Closed |
| **#219, #220** | Shelters `db.transaction()` & unbounded public incidents `LIMIT` | Regression tests added in `test_public_api.py` | Closed |
| **#229, #237** | Citizen dashboard untranslated strings & responsive navbar overlap | Playwright regression tests added (`citizen-gujarati-dashboard.spec.ts`, `navbar-responsive-overlap.spec.ts`) | #229 Closed; #237 PR #238 |

---

## 5. Observed Execution Logs & Pass/Fail Summary (3 Dec 2026)

Local Docker Desktop / PostGIS (`localhost:55432`) was offline during this audit run, so **only non-DB black-box/unit tests executed locally** and `@pytest.mark.db` tests skipped cleanly (no results invented):

1. `python -m pytest tests/test_system_blackbox_acceptance.py -v --tb=short`
   - **Result:** **4 passed, 0 failed, 3 skipped** (`REQUIRE_DB_TESTS: OFF`) in `1.00s`.
   - Passed: `test_bb_auth_signup_password_and_email_partitions`, `test_bb_incident_schema_equivalence_and_bva`, `test_bb_information_reply_bva`, `test_bb_anonymous_requests_rejected_401`.
   - Skipped (PostGIS offline): `test_bb_auth_weak_password_and_mfa_challenge`, `test_bb_ai_triage_remains_strictly_advisory`, `test_bb_field_cross_team_stealth_isolation`.
2. `python -m ruff check tests/test_system_blackbox_acceptance.py`
   - **Result:** **All checks passed!**
3. `python -m pytest tests/test_units.py tests/test_database_unavailable.py tests/test_auth_policy.py tests/test_auth_fallbacks.py tests/test_error_handlers.py tests/test_api_docs_exposure.py -v --tb=short`
   - **Result:** **41 passed, 0 failed, 16 skipped** (`DB-backed Tests: Skipped: 16`) in `1.82s`.

To run the full PostGIS-backed system suite locally with the CI guard active:
```bash
export TEST_DATABASE_URL="postgresql://postgres:postgres@localhost:5432/drch_test"
export REQUIRE_DB_TESTS=1
python -m pytest backend/tests/test_system_blackbox_acceptance.py backend/tests/test_scenario_dispatch_field_flow.py backend/tests/test_rbac_matrix.py -v
```
