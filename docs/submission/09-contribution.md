# ResQ: Contribution Document

Group 30. **Group leader: Siddh.**

This document records what each member delivered. Every item is taken from the member's own commits (`git log --no-merges --author=<identity>`, read on 30 Nov 2026), grouped by area, together with the sprint tasks the member owned in the [sprint plan](../project/sprints/Sprint-Member-Wise.pdf). The source is `main` and the submission branch `docs/final-documentation`, which the leader merges into `main` before the deadline; an item that exists only on that branch is marked *(submission branch)*. Work on other branches that are not merged is listed in section 3 and not counted. One automated dependency update by Dependabot is not attributed to any member. Commit subjects and dates are in the repository history and can be shown in the viva.

## 1. Team

| # | Member | Git identities | Role |
|---|---|---|---|
| 1 | Siddh *(leader)* | Siddhcreator-1706, Siddh Shah | Tech lead, integration and release owner, CI/CD |
| 2 | Zalak | Zalak | Authentication, citizen backend, administration console |
| 3 | Nisarg | Nisarg Vekariya | Field-team backend, dispatch state machine, recommendations, geo |
| 4 | Shlok | Shlok Gohel | Disaster Management module, payments and donations |
| 5 | Janvi | JanviVPatel | Citizen and field frontend, accessibility, shared navigation |
| 6 | Tanishq | Tanishq7361, Tanishq Shah | Database schema, public site, dispatcher UI, security fixes |
| 7 | Dhruv | D202401433, Dhruvmistri2007 | QA and test lead |
| 8 | Rudra | RudraBhat, Rudra Bhatt | Alert and signal ingestion, English text analysis |
| 9 | Neeti | neeti-gunsai | AI lead, session security, documentation |
| 10 | Dhruvil | Dhruvil Kansagra, Dhruvil-14 | Image and multilingual text classifiers |

## 2. Contribution of each member

### 2.1 Siddh (leader)

**Sprint tasks owned:** S1-01, S1-02, S1-18, S1-19, S2-15, S2-16, S3-02, S3-12, S3-15, S3-18.

- **Project set-up and delivery pipeline (Sep–Nov):**
  - Repository, Docker and compose.
  - CI quality gate: lint, PostGIS tests, gitleaks, Bandit, pip-audit, Trivy, CodeQL, Playwright e2e, Dependabot.
  - CD: images to GHCR, deploy to staging, smoke test, then production; deploy hooks for Render and Vercel.
  - Cancelling superseded runs, and failing the run when an expected deploy is skipped; cancelled runs no longer report a failure *(submission branch)*.
  - Hardening `docker-compose.prod.yml`.
- **Integration and review:**
  - Merged and integrated the team's pull requests: shared dispatch transitions, live health check reporting the deployed commit, the ingestion cron (#56).
  - The AI development orchestration pipeline (#60).
  - The Sprint 3 deployment, security and documentation release (#160).
  - Buffer 3 integration: reviewed and merged PRs #204, #218, #221, #222, #223 and #205, and applied the fusion-v2 and mutation-testing work to `main`.
- **Features:**
  - Gujarat geofence.
  - SACHET CAP adapter with ingest-run lifecycle and fallback alerts; Google News and Bluesky adapters.
  - DM signals page, team-recommendation panel and team-request decisions.
  - Field responder UI with TOTP; guided responder progress from acknowledgement to completion.
  - Donations flow, Razorpay Checkout and citizen notifications; one payments backend with webhook handling and receipts.
  - Invitation list, resend and revoke for administrators.
  - Owner-only evidence upload with metadata stripping.
  - Searchable language selector.
  - Rebuilt live map, shared navigation and light theme across roles.
  - Agency types and assignment dialog.
  - Moving the hosted text and image classifiers into `models/` with their CI checks and pinned builds.
  - Earthquake declared out of scope across the system; the simulated replay feed made opt-in.
- **Security and data:**
  - Trusted proxy IPs; scans set to block the pipeline; S3-02 security regression tests.
  - Removal of unused schema (migration 19).
- **Documentation:**
  - Migration and release runbooks, contribution guide, API contract updates.
  - README and CONTRIBUTING rewrites, SECURITY policy and code of conduct.
  - Agent rules; regenerating the ER diagram.
- **Bug fixes** across citizen, frontend, CI/CD, ingestion, dispatch and auth throughout Sprints 1–3.

### 2.2 Zalak

**Sprint tasks owned:** S1-03, S1-04, S2-08, S2-13, S3-06, S3-16.

- **Authentication (Oct–Nov):**
  - First role-based login and sign-up.
  - Staff MFA, staff management and DM workspace session routing.
  - Google OAuth sign-in.
  - Forgot and reset password; secure email invitations and the set-up page; citizen registration validation.
- **Citizen backend and screens:**
  - Information response with readable timeline labels and abuse limits.
  - Photo attachments.
  - Profile, password change and notifications.
  - Withdrawal requests, account deletion and email copies.
  - Account page; corrected-location reply.
  - Requiring the `Idempotency-Key` on reports.
- **Public information:**
  - Published safety guidance and public updates.
  - Public map centred on Gujarat with district zoom.
- **AI and dispatch:**
  - Optional LLM adapter (second opinion, summaries) in `/triage`; report text can no longer close the prompt block (PR #218, Buffer 3).
  - Wording-similarity scoring of duplicate candidates.
  - Internal incident notes; CSV exports of the incident and dispatch queues.
  - Reopen rules for resolved and rejected incidents.
  - Agency management for supervisors.
  - Shelters for citizens and dispatchers.
- **Administration console:**
  - Staff account directory.
  - Disable, enable and bulk actions.
  - Edit permissions and details; reset sign-in; sign out of every device.
  - Session counts, per-account audit history, CSV export.
  - System status page; `create-admin` CLI.
- **Tests and docs:**
  - OpenAPI contract and role-leak tests.
  - Citizen, public and incident-stage tests.
  - API documentation for each feature; ER diagram generator; final report assembly.
- **Field (Buffer 3, PR #205):** backup-request decisions shown to the filing team only, one open request per capability and a rate limit; opt-in team position sharing on the live map with migration 21; backup requests kept private to the filing team when teams share a dispatch; the dispatcher notification fan-out became one statement.

### 2.3 Nisarg

**Sprint tasks owned:** S1-07, S1-11, S2-01, S2-02, S3-13, S3-14.

- **Early backend and security (Oct):**
  - GIS map rendering and JWT integration.
  - High-entropy `JWT_SECRET` enforcement.
  - Removal of plaintext passwords; CI gate fixes.
- **Field-team backend (S2-01), delivered in five phases on 31 Oct:**
  - Field schemas, auth dependency and CLI provisioning.
  - Unified dispatch state machine with row locking and audit.
  - Field responder REST API with team isolation.
  - Spatial team-ranking engine and backup-decision workflow.
  - Dedicated test suites.
- **Geo and recommendations:**
  - Geospatial utilities, public routers, recommendation engine and Gujarat seed data.
  - PostGIS boundary RAM cache.
  - Sprint 3 recommendation tuning, EXPLAIN checks and scenario steps.
- **Docs and tests:**
  - API contracts for field operations and team recommendations.
  - SACHET ingestion unit tests.
  - Final-report section on dispatch, field and the public map; the first member-wise sprint allocation PDF.
- **Dispatcher and field flow:** role-based dashboard routing; field sign-in requiring an active assignment; backup dispatch drafts targeted by capability.

### 2.4 Shlok

**Sprint tasks owned:** S1-16, S2-10, S2-12, S3-11.

- **Disaster Management module (15 Oct):** backend API, staff login with MFA, DM workspace and live map layer.
- **Payments:**
  - `PaymentGateway` interface with MockGateway and Razorpay adapter.
  - Campaigns and donation-order API with conflict-safe idempotency.
  - Gateway settings and secrets handling.
- **Payment hardening (S3-11):**
  - Server-side endings for unpaid donations (cancel, expiry).
  - Failure-reason breakdown in DM oversight; sandbox notice.
  - Citizen donation-receipts view.
- **Operations:**
  - Guarded database backup and restore script.
  - Load-test script and the recorded public map p95.
  - About 20 demo incidents across Gujarat districts.
- **Tests and docs:** DB-backed payment tests, e2e test for receipts, gateway test-account findings, payments guide.

### 2.5 Janvi

**Sprint tasks owned:** S1-05, S1-06, S2-04, S2-11, S3-03.

- **Citizen screens:**
  - First citizen dashboard (October).
  - Citizen auth proxy, report form and My reports timeline (S1-05, S1-06).
  - Navigation links; information-reply status fixes; "Server unreachable" state.
- **Field and public:** field live polling, public alerts layer and citizen information reply (S2-04, S2-11, S2-13).
- **Accessibility and payments UI:** mobile responsiveness, keyboard focus and contrast (S3-03); UI states for declined, abandoned and timed-out payments.
- **Shared navigation:** `UnifiedSiteHeader` with persistent navigation and mobile drawer, standardised across every screen.
- **Quality:**
  - Keyboard-only e2e tests; navigation-consistency e2e suite.
  - Dependency-audit fixes; ruff fixes.
  - Citizen and field operations guide.

### 2.6 Tanishq

**Sprint tasks owned:** S1-08, S1-09, S2-03, S3-04.

- **Database design (29 Sep):**
  - BCNF-normalised schema and versioned migrations with a runner.
  - FR coverage checks; schema reduced to 20 core tables.
  - CI schema validation and audit-chain test.
- **UI foundation:** shared API and session utilities, whitish theme, unified navigation, simplified map controls.
- **Public site:**
  - Gujarat-locked public map with district filter and legend; mobile overlap fixes.
  - About and How-to pages.
  - Safety guidance with NDMA and GSDMA sources; removal of earthquake reports.
- **Dispatcher UI:**
  - Team-requests queue.
  - AI suggestions labelled "not verified".
  - Resolution prompt after field completion.
  - Duplicate score and explanation.
  - Secondary capability matches.
  - AI-versus-human analytics chart (S3-06); advisory photo-analysis control (S3-08).
- **Auth UX:** sign-in and sign-up redesign for stressed and mobile users; trilingual language switcher; removal of localStorage tokens.
- **Security:** fixed all three open CodeQL alerts (XSS, clear-text logging, ReDoS); token checks tolerate a few seconds of clock difference.
- **Testing (Buffer 3):**
  - Mutation testing of 15 business-critical backend modules with `mutmut` (3,787 mutants; score raised from 64.2% to 84.7%), with targeted tests that kill surviving mutants and the `scripts/mutation_test.sh` runner.
  - Static testing report and stricter CI lint rules (likely-bug, async, datetime and pylint-error checks).
- **Robustness (Buffer 3):** blocking database work moved off async handlers into a worker thread; a failed best-effort statement no longer breaks the caller's transaction; plain-text output of the audit verification.
- **Testing reports (Buffer 3, PRs #221, #223):** unit and white-box, system and black-box, GUI and non-functional testing reports with unit coverage suites; k6 load-testing harness (smoke, load, stress, spike, soak) and performance report.
- **Performance (Buffer 3):** bounded `limit` on the public incidents endpoint (default 200); read-only connection for shelters.
- **Frontend robustness:** error, not-found and loading boundaries; non-interactive CLI provisioning.
- **Docs:** dispatcher and public site guide; index of the testing reports in the submission README *(submission branch)*.

### 2.7 Dhruv

**Sprint tasks owned:** S1-17, S2-14, S3-01, S3-17.

- **Test harness (Oct):**
  - Core-loop smoke test.
  - Seed reset with a safety guard; Makefile targets.
  - Auto-tagged DB fixtures and the CI ran-and-skipped guard.
- **Sprint 2 test hardening:**
  - DB-backed tests for the field router, signals and promotion, donations and payment webhook.
  - AI triage gate tests.
  - Smoke test extended to the field and donation flows.
  - Staging smoke and webhook report; Sprint 2 gate report.
- **Sprint 3:**
  - Automated cyclone scenario runner.
  - Fix for the backend suite hanging without a test database (D-14).
  - Defect list and refreshed demo script.
- **Docs:**
  - Testing guide, Day-3 demo checklist, staging verification report.
  - Architecture class and sequence diagrams (`docs/architecture/class-diagram.md`, `sequence-diagram.md`), merged with PR #196 on 21 Nov.
- **Not merged into `main`:** admin account and security management (`dhruv/feature/admin-account-security`).

### 2.8 Rudra

**Sprint tasks owned:** S1-13, S1-15, S2-09, S3-09, S3-10.

- **Ingestion:**
  - Hazard ingestion and dispatch monitoring.
  - CAP handling of multiple information areas.
  - Reuse of pre-labels for unchanged signals.
  - Live social-signal pipeline; connection of live signals to the disaster classifier.
- **AI:** English crisis text analysis v1 (`/analyze-text`), with a Bandit-clean implementation.
- **Security hardening (PR #204, Buffer 3):** adversarial signal set and sanitisation, including stripping invisible characters before tag and link filters; container security package updates; review findings F-7 and F-8 recorded.
- **AI (Buffer 3, PR #222):** help-need tags in five languages at `/analyze-needs`, stored on GNEWS and BLUESKY signals, with a Gujarat check set and evaluation; negated, submerged and flood-water posts no longer raise tags; read-only fusion-v2 Report classification card for dispatchers.
- **Tests:** CAP regression fixtures.

### 2.9 Neeti

**Sprint tasks owned:** S1-10, S1-12, S2-05, S2-06, S3-05, S3-07.

- **AI:**
  - Text dataset and baseline evaluation tools (S1-10, S1-12).
  - Trained scenario model support in `/triage` when one is configured (S2-06).
  - Class-balanced weights and aggregate multilabel metrics for the English model.
  - Triage rules, model card and evaluation report.
- **Signals:** dispatcher related-signal matching; ingestion geometry fix and staging evidence.
- **Security and sessions:**
  - Rotating refresh tokens with idle, absolute and session-count limits.
  - Hardened staff Google sign-in and authenticator QR codes.
  - Shared staff workspace with wrong-role redirects and fewer database round trips per request.
  - Fix for a CodeQL DOM-XSS alert; a slow backend no longer signs users out on reload.
- **Documentation:**
  - Reorganised `docs/` into purpose folders and moved the AI docs.
  - Moved the English text model into `models/text_model`.
  - **The final submission documentation set** (`docs/submission`: SRS v2 parts A and B, use cases, backlog v6, sprint details, system and object design, UML 2.5.1 diagrams, planning report v2), updated for the Buffer 3 features *(submission branch)*.
  - The reformatted sprint plan PDF; the documentation review and formatting pass; corrected architecture, AI metrics and agent rules *(submission branch)*.
  - The LaTeX (Beamer) presentation *(submission branch)*.
- **Testing and deployment (Buffer 3, submission branch):**
  - Nine backend test suites that raised branch coverage from 79.8% to 89.2%, and test isolation from local service settings.
  - Rewritten unit, GUI, system and non-functional testing reports with measured results; defects D-19 to D-29 recorded.
  - Classifier variables declared for both backends; health check follows `PORT`.

### 2.10 Dhruvil

**Sprint tasks owned:** S1-14, S2-07, S3-08.

- **Image classifier:** ConvNeXt-Tiny training, evaluation notebook and FastAPI service (Oct).
- **Multilingual text classifier:**
  - IndicBERT training and ONNX INT8 export.
  - MuRIL comparison, with its Bandit and ruff fixes.
  - Hosted services and model documentation (`models.md`).
  - Merged into `main` with PR #186 on 20 Nov.
  - Live endpoints of both hosted models; dataset origins and the MuRIL model link documented (Buffer 3).
- **Fusion-v2 report classification (Buffer 3):** delivered in three phases:
  - foundations: migration 20 `incident_classifications`, label mapping and fusion;
  - classifier clients, worker and stale-job sweep;
  - triggers on submit, photo and reply; the sweep endpoint; the `classify-pending` CLI; the `classification-sweep.yml` workflow.
  - Configuration documented; classification failures kept out of citizen submissions.

## 3. Work on branches not merged into `main`

This work is not counted in section 2.

| Branch | Author | Content |
|---|---|---|
| `dhruv/feature/admin-account-security` | Dhruv | Admin account and security management (the merged administration console covers the same functions) |
| `dhruvil/feature/disaster-classifier` | Dhruvil | API server test |
| `chore/render-ml-model-urls` | Siddh | IndicBERT choosing the `/triage` scenario; model URLs on Render (will not be merged) |
| `siddh/cicd` | Siddh | Stop building the frontend image (kept unmerged on purpose) |
| `siddh/documentation-bugs`, `docs/readme-and-setup` | Siddh | README and CONTRIBUTING rewrites, superseded by the version on `main` |
| `zalak/changelog` | Zalak | Project changelog and automatic semantic versioning on every merge to `main` (`release.yml`, `scripts/next_version.py`) |
| `zalak/dedupe-csv-export` | Zalak | Shared CSV helper for the staff export |

The branches `tanishq/mutation-testing` and `tanishq/testing-phase` show as not merged only because their commits were applied to `main` as rebased copies; that work is counted in section 2.6.

## 4. Signatures

| Member | Signature | Date |
|---|---|---|
| Siddh (leader) | | |
| Zalak | | |
| Nisarg | | |
| Shlok | | |
| Janvi | | |
| Tanishq | | |
| Dhruv | | |
| Rudra | | |
| Neeti | | |
| Dhruvil | | |
