# System & Black-Box Testing Execution Result

**Project:** ResQ — Disaster Response Coordination Hub  
**Test area:** System, Black-Box, BVA, RBAC Matrix, and Acceptance Testing (Pytest + PostGIS + Ruff)  
**Execution date:** 3 December 2026  
**Environment:** Windows 11 / PowerShell, Python 3.13.7, PostGIS 16 (`drch_test_db` on `localhost:55432`)

---

## 1. Execution Summary

### A. Full PostGIS-Backed System, Acceptance & RBAC Suite

**Command executed:**

```powershell
cd "C:\Users\DELL\Desktop\VS Code\Git\IT314_Software_Project\backend"
$env:TEST_DATABASE_URL="postgresql://postgres:postgres@localhost:55432/drch_test"
$env:REQUIRE_DB_TESTS="1"
.\.venv\Scripts\python.exe -m pytest tests/test_system_blackbox_acceptance.py tests/test_scenario_dispatch_field_flow.py tests/test_rbac_matrix.py -v --tb=short
```

| Result | Count |
|---|---:|
| Passed | 391 |
| Failed | 0 |
| Skipped | 0 |
| DB-backed Passed | 387 |
| Non-DB Passed | 4 |
| Warnings | 1 |
| Duration | 39.78 seconds |

**Pytest summary:**

```text
======================== RESQ SUITE EXECUTION SUMMARY =========================
Executed Tests: 391 (Passed: 391, Failed: 0)
Skipped Tests:  0
  DB-backed Tests: Passed: 387, Failed: 0, Skipped: 0
  Non-DB Tests:    Passed: 4, Failed: 0, Skipped: 0
REQUIRE_DB_TESTS: ON (active)
======================= 391 passed, 1 warning in 39.78s =======================
```

- **`tests/test_system_blackbox_acceptance.py` (7/7 passed):**
  - `test_bb_auth_signup_password_and_email_partitions` — **PASSED**
  - `test_bb_incident_schema_equivalence_and_bva` — **PASSED**
  - `test_bb_information_reply_bva` — **PASSED**
  - `test_bb_anonymous_requests_rejected_401` — **PASSED**
  - `test_bb_auth_weak_password_and_mfa_challenge` — **PASSED**
  - `test_bb_ai_triage_remains_strictly_advisory` — **PASSED**
  - `test_bb_field_cross_team_stealth_isolation` — **PASSED**
- **`tests/test_scenario_dispatch_field_flow.py` (3/3 passed):**
  - `test_assignment_and_field_flow_end_to_end` — **PASSED**
  - `test_other_team_cannot_see_or_act_on_the_dispatch` — **PASSED**
  - `test_dispatcher_role_is_required_for_team_request_decisions` — **PASSED**
- **`tests/test_rbac_matrix.py` (381/381 passed):**
  - All route introspection, unauthenticated `401`, citizen/field/DM/admin role segregation, and permission boundary checks — **PASSED**

---

### B. Static Lint Check on New System Tests

**Command executed:**

```powershell
.\.venv\Scripts\python.exe -m ruff check tests/test_system_blackbox_acceptance.py
```

**Result:** `All checks passed!`

---

### C. Current Status

**Status: Fully passing (`391 passed, 0 failed, 0 skipped`).**
