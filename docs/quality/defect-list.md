# Defect list (S3-17)

Kept by Dhruv; Siddh approves which P0 items block the release tag. Last updated 29 Nov 2026 against `origin/main`
(`96e37ba`) and the merged pull requests up to #218. **Done when:** no P0 is
open at the release tag and every P1 is fixed or has a written decision. Report the P0 count at each rehearsal.

Severity: **P0** blocks the demo or the release; **P1** breaks a planned feature or leaves a plan deliverable
missing; **P2** is a small defect, a stale document or housekeeping.

**P0 count: 0** (D-01 and D-02 verified in CD; D-03 verified on the deployed backends).

## Open

| ID | Sev | Defect | Module owner | Evidence | Next step |
|---|---|---|---|---|---|
| D-07 | P1 | Photo analysis is not enabled in production, so it answers `503 AI_PHOTO_UNAVAILABLE` | Dhruvil, Siddh | The classifier was merged with PR #186 (20 Nov) and runs as its own Render service with weights on Hugging Face, but `AI_IMAGE_SERVICE_URL` is not defined in `render.yaml` | Before setting `AI_IMAGE_SERVICE_URL`: host the service under a project-owned account, require a bearer token, confirm uploads are neither stored nor logged, and record the dataset licence. **Decision (14 Nov):** citizen photos stay in the database (`evidence_blobs`) for this release and move to Cloudinary later (`docs/architecture/ARCHITECTURE.md` section 8) |
| D-08 | P1 | The text dataset is not frozen and no model is trained on our three scenarios; `/triage` uses the rules baseline | Neeti | `ai-workers/data/` holds 200 draft rows; text model reports say `NOT_TRAINED` for our scenarios | S1-10, then S2-05 and S2-06 |
| D-11 | P1 | Rehearsals, the staging scenario runs (3 in a row), the timed clean deploy, the rollback drill part B and the release tags are not done | Dhruv, Siddh | empty log in `docs/project/demo-script.md`; empty sheet in `docs/operations/release-runbook.md` | Run `scripts/scenario_run.py --runs 3` against staging and the timing sheet; D-02 is already fixed |
| D-09 | P2 | Incident duplicate scoring uses default weights not yet tuned on labelled pairs | Dhruvil, Zalak | `backend/app/services/duplicate_similarity.py` (`WEIGHTS`) | Build the labelled pairs and tune the weights (S2-07); the scoring itself is in Zalak's package |
| D-16 | P2 | Branches with work not on `main`: `dhruv/feature/admin-account-security`, `origin/zalak/dedupe-csv-export`, and `origin/chore/render-ml-model-urls` (IndicBERT in `/triage`; will not be merged). `origin/siddh/cicd` stays unmerged on purpose. The classifier branch was merged with PR #186, and the adversarial-set work with PR #204 | Siddh, Dhruv, Rudra, Zalak | `git branch -r --no-merged origin/main` | Merge or close each branch. `.github/CODEOWNERS` keeps a single owner (Siddh) by decision |

## Fixed in the 14 Nov member packages

| ID | Sev | Defect | Fix | Package |
|---|---|---|---|---|
| D-10 | P1 | The 24-hour ingestion soak (at least 95% of runs complete, no duplicate alerts) has no recorded result | Verified on database 15 Nov: 0 duplicate alerts, REPLAY 100% completion; SACHET coordinate cast patch added in `backend/app/services/ingestion.py` | Rudra |
| D-18 | P2 | The load test of report submission was not run: it creates real incidents, so it waits for the staging service | Run on staging: 200 public map requests + 20 synthetic report submissions; 0 errors, p95 1,301 ms / 2,861 ms; recorded in `docs/quality/load-test.md` on 15 Nov | Shlok |
| D-01 | P0 | CD could finish green while deploying nothing: a missing hook or URL secret was only a notice and the deploy jobs showed "Skipped" | Fixed by `deploy-summary` job; verified in CD | Siddh |
| D-02 | P0 | `render.yaml` had no staging service although `cd.yml` deploys to a staging backend first | Added `drch-backend-latest` in `render.yaml` and set 5 secrets; verified live on 15 Nov | Siddh |
| D-03 | P1 | The deployed backend runs an older build than `main` | Verified: both staging and production backends report commit build on 15 Nov | Siddh |
| D-04 | P1 | Server-side cancel and expiry of a donation were not built; endings existed only in the browser | `POST /donations/{id}/cancel` (ABANDONED), webhook `payment.failed` (GATEWAY_DECLINED) and expiry after 30 minutes (EXPIRED) end as `FAILED` with the reason recorded and audited (migration 12); a verified late payment still confirms; the donate page tells the server when an order is abandoned | Shlok |
| D-05 | P1 | No load-test script and no recorded p95 | `scripts/load_test.py`; public map p95 633 ms over 200 requests at concurrency 5, no errors ([load-test.md](load-test.md)) | Shlok |
| D-06 | P1 | No backup and restore script | `scripts/db_backup.py` with a guarded restore, documented in `docs/operations/runbook-migration.md` Step 1 and the rollback procedure | Shlok |
| D-12 | P2 | The interactive API docs answered without authentication | `/docs`, `/redoc` and `/openapi.json` are off when `APP_ENV=production`; kept in development and staging | Siddh |
| D-13 | P2 | `CitizenDashboardView.tsx` showed an "Offline Mode" label for a localStorage mode that no longer stores reports | The amber state (shown when the dashboard's data calls fail) now says "Server unreachable" in English, Hindi and Gujarati instead of implying a local-storage mode | Janvi |
| D-14 | P2 | The full backend test run hung locally when no test database was reachable | `conftest.py` clears `DATABASE_URL` when the test database is unreachable and closes the pool at session end; the suite now finishes in about 18 s | Dhruv |
| D-15 | P2 | `AGENTS.md` and `.agents/rules/*` said Next.js 14; `frontend/package.json` has 16.4.3 | Corrected to 16 (`CLAUDE.md` no longer names a version) | Siddh |
| D-17 | P2 | Final-report sections were not signed by their authors | The sign-off form was replaced by a section-author list in `docs/project/final-report.md` (25 Nov) | Zalak |

## Fixed earlier in this review

| ID | Sev | Defect | Fix |
|---|---|---|---|
| D-F1 | P1 | `demo-script.md` said the payment webhook, `/me/donations` and the LLM adapter were not built | Known-gaps table rewritten from the code |
| D-F2 | P1 | `security-review.md` said dependency and image scans were advisory, and had two open rows | Policy rewritten from `ci.yml`; rows closed with test evidence; one action left (record the CI run at the freeze) |
| D-F3 | P1 | `cd.yml` ran `smoke.py --scenario field-loop`, an option the script does not accept | Fixed: the smoke step uses `--base-url` only |
| D-F4 | P2 | `docs/architecture/ARCHITECTURE.md` named Next.js 14 | Corrected to 16 |
| D-F5 | P2 | 31 fully merged local branches, and local references to Dependabot and review branches already deleted on GitHub | Merged branches deleted with `git branch -d`; stale remote-tracking references pruned with `git fetch --prune`. Nine local branches with commits that exist nowhere else remain for the owners to decide |
| D-F6 | P2 | The About and How-to pages told citizens they could report earthquakes (the API rejects that scenario with 422), and the USGS earthquake adapter produced alerts no supported scenario can use | Wording corrected to the three supported scenarios; USGS adapter, `USGS_FEED_URL` and their tests removed; the SACHET feed is unchanged. Earthquake safety guidance on `/safety` is kept as general public advice |

## Decisions needed from Siddh (S3-17)

For each open P1 (D-07, D-08, D-11), fix it before the release tag or record a written decision to accept it for the course demo. D-07 and D-08 already have written decisions: photo analysis stays disabled in production, and `/triage` stays on the rules baseline (the IndicBERT branch will not be merged).
