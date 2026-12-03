# Mutation Testing Execution Result

**Project:** ResQ — Disaster Response Coordination Hub  
**Test area:** Backend Mutation Testing (`mutmut 3.8.1` + PostGIS)  
**Execution date:** 3 December 2026  
**Environment:** Docker `resq_mutation` (`python:3.12-slim`) + `drch_test_db` (`postgis/postgis:16-3.4` on `host.docker.internal:55432`)

---

## 1. Execution Summary (`app.security*` Targeted Run)

**Command executed:**

```bash
docker exec \
  -e REFRESH_IDLE_HOURS_STAFF=48 \
  -e REFRESH_MAX_HOURS_STAFF=168 \
  -e REFRESH_IDLE_HOURS_CITIZEN=720 \
  -e REFRESH_MAX_HOURS_CITIZEN=2160 \
  resq_mutation bash -c "cd /workspace && bash scripts/mutation_test.sh 'app.security*'"
```

*(Note: `REFRESH_*` environment variables were supplied to match production/test defaults because local uncommitted edits in `backend/app/config.py` temporarily set all refresh windows to `24`. Also, `scripts/mutation_test.sh` was updated to symlink `../ai-workers` into `backend/ai-workers` so `tests/test_ingestion_adversarial.py` resolves `ai-workers/data/prompt_injection_posts.jsonl`.)*

| Metric | Count |
|---|---:|
| Mutants Checked (`app/security.py`) | 118 |
| Killed | 92 |
| Survived | 26 |
| Timeout / Suspicious / Skipped | 0 |
| Mutation Score (`app/security.py`) | **78.0%** (92 / 118) |
| Total Mutants Configured Across All 15 Modules | 3,787 |
| Remaining Unchecked Mutants (Other 14 Modules) | 3,669 (`not checked`) |

**CI/CD stats output (`backend/mutants/mutmut-cicd-stats.json`):**

```json
{
    "killed": 92,
    "survived": 26,
    "total": 3787,
    "no_tests": 0,
    "skipped": 0,
    "suspicious": 0,
    "timeout": 0,
    "check_was_interrupted_by_user": 0,
    "segfault": 0
}
```

**Verified `mutmut results` summary for `app.security*`:**

- `92 killed`, `26 survived` (exact match to the `92 / 26 / 0` / `78.0%` figures recorded for `app/security.py` in [`../mutation-testing.md`](../mutation-testing.md)).

---

## 2. Scope & Limitations

- **Executed in this local session:** Only `app.security*` (118 mutants) was executed end-to-end against `drch_mutation_test` due to runtime (~20 minutes for 118 mutants touching the full 2,019-test suite).
- **Not executed in this local session:** The remaining 14 configured modules in `backend/setup.cfg` (3,669 mutants) remain `not checked` in the local `.mutmut-cache`. Their full-suite scores (84.7% overall, 3,205 killed / 581 survived / 1 timeout across 3,787 mutants) are documented from the prior full container run in [`../mutation-testing.md`](../mutation-testing.md).

---

## 3. Current Status

**Status: Targeted module (`app.security*`) verified (`92 killed, 26 survived`, 78.0%); full 15-module re-run pending.**
