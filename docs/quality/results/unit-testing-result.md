# Unit Testing Execution Result

**Project:** ResQ — Disaster Response Coordination Hub  
**Test area:** Backend automated testing (Pytest)  
**Execution date:** 3 December 2026  
**Environment:** Windows / PowerShell, Python 3.13.7

## 1. Execution Summary

**Command executed:**

```powershell
python -m pytest tests/ -v --tb=short
```

The terminal reported:

| Result | Count |
|---|---:|
| Passed | 1,399 |
| Failed | 1 |
| Skipped | 851 |
| Errors | 4 |
| Warnings | 1 |
| Duration | 9.15 seconds |

**Pytest summary:**

```text
1 failed, 1399 passed, 851 skipped, 1 warning, 4 errors in 9.15s
```

## 2. Interpretation

- **Passed (1,399):** Tests executed and their assertions passed.
- **Failed (1):** One test did not meet its expected result. Its traceback must be inspected.
- **Skipped (851):** Tests were intentionally not executed. Their skip reasons must be reviewed.
- **Errors (4):** Four tests encountered errors during collection, setup, execution, or teardown. Their tracebacks must be inspected.
- **Warnings (1):** One warning was emitted by pytest or a dependency.

## 3. Testing Classification

This execution demonstrates backend automated testing using Pytest, primarily supporting the project's **Unit Testing** activity.

It also contributes to **White-Box Testing** where individual tests exercise internal functions, conditions, branches, and code paths.

Running Pytest alone does not establish that all white-box testing requirements are satisfied.

## 4. Current Status

**Status: Partially successful — investigation required.**

A substantial number of tests passed, but the execution is not fully green because it includes one failure and four errors. The 851 skipped tests also require investigation.

The failure, errors, and skip reasons must be reviewed before presenting the suite as fully passing.

## 5. Code Coverage Status

This command did not generate a code-coverage report because coverage options were not included.

Therefore:
- Line coverage has not been established by this result.
- Branch coverage has not been established by this result.
- A claim of 100% code coverage is not supported by this execution.

To generate coverage evidence, run:

```powershell
python -m pytest tests/ --cov=app --cov-branch --cov-report=term-missing --cov-report=html
```

Review the actual terminal coverage summary and HTML report before recording coverage percentages.

## 6. Follow-up Actions

1. Inspect the failed test and its traceback.
2. Inspect all four error tracebacks.
3. Review the reasons for all 851 skipped tests.
4. Run database-dependent tests using the isolated PostgreSQL/PostGIS test database described in `docs/quality/testing.md`.
5. Re-run the test suite and record the updated result.
6. Generate and preserve line- and branch-coverage reports.
7. Update this document only with results observed from actual executions.

## 7. Evidence and Limitations

This report records the summary supplied from the PowerShell test execution.

The detailed failure name, four error tracebacks, skip reasons, and warning text were not included in the supplied summary. Their causes are therefore not asserted here.

No test result, coverage percentage, or resolution is inferred or fabricated.


---

## 8. Updated Full PostGIS + Branch Coverage Run (3 December 2026)

**Command executed:**

```powershell
cd "C:\Users\DELL\Desktop\VS Code\Git\IT314_Software_Project\backend"
$env:TEST_DATABASE_URL="postgresql://postgres:postgres@localhost:55432/drch_test"
$env:REQUIRE_DB_TESTS="1"
$env:REFRESH_IDLE_HOURS_STAFF="48"
$env:REFRESH_MAX_HOURS_STAFF="168"
$env:REFRESH_IDLE_HOURS_CITIZEN="720"
$env:REFRESH_MAX_HOURS_CITIZEN="2160"
.\.venv\Scripts\python.exe -m pytest tests/ --cov=app --cov-branch --cov-report=term-missing --cov-report=html -q --tb=short
```

*(Note: `REFRESH_*` environment variables were supplied to match standard test/production defaults because local uncommitted edits in `backend/app/config.py` temporarily set all refresh windows to `24`.)*

| Metric | Result |
|---|---:|
| Passed | 2,258 |
| Failed | 0 |
| Skipped | 0 |
| Errors (setup) | 4 (`test_sanitiser_stays_fast_on_hostile_long_input` in `test_ingestion_adversarial.py` — Windows path length on long parametrized ID; passes in Linux Docker) |
| Warnings | 1 |
| Duration | 140.87 seconds |
| Statements (`app/`) | 7,311 (589 missed) |
| Branches (`app/`) | 2,028 (276 missed/partial) |
| **Combined Statement + Branch Coverage** | **89%** |
| HTML Coverage Report | `backend/htmlcov/index.html` |

- **100% Code Coverage Status:** Overall coverage is **89%** (not 100%). Targeted white-box modules documented in [`../unit-testing.md`](../unit-testing.md) reach 93%–100%.
