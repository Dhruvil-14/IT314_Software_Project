# ResQ: Requirements Not Completed or Not Implemented

Group 30, as of 30 Nov 2026 (v1.0 release candidate). This document lists every requirement from [01-requirements-srs-v2.md](01-requirements-srs-v2.md) and every story from [03-user-stories-backlog.md](03-user-stories-backlog.md) that is **not built** (Backlog) or **only partly built** (Partial). For each one it gives the reason and what is left. Of 69 functional requirements, 48 are done, 15 partial and 6 not built. Of 141 stories, 99 are done, 31 partial and 11 not built.

## 1. Not implemented (Backlog)

| Requirement | Stories | What is missing | Reason |
|---|---|---|---|
| NU-FR-10 Physical aid contribution by citizens | US-N14, US-N15 | A citizen form and API to register goods (type, quantity, condition, location, contact) and track each stage. The DM side (needs, verification, allocation, delivery events) exists, so this is mostly a citizen screen plus one endpoint. | Lower priority than the incident and dispatch loop; dropped in Sprint 2 planning |
| NU-FR-15 (Opt) Flag published content | US-N21 | Report button on public content; moderation queue entry | Optional; no public user-generated content is shown |
| AM-FR-09 Notification channel configuration | US-A11 | Admin screen for channels, templates, routing and retry; SMS and push channels | In-app plus an email copy was enough for the demo; SMS needs a paid provider |
| AM-FR-12 Moderation policy configuration | US-A14 | Admin-editable allowed types, size limits, auto-quarantine rules, backlog threshold | Rules are fixed in code (images only, 5 × 5 MB) |
| AM-FR-13 (Opt) Data-request oversight | US-A15 | Admin queue for export and deletion requests | Optional; deletion is self-service |
| AM-FR-14 (Opt) Second-admin approval | US-A16 | Four-eyes approval for critical configuration and role changes | Optional |
| NU-NFR-14 (Opt) Offline draft | US-N18 | Offline browser draft with automatic sync when back online | Optional; idempotency keys handle safe retry |
| AM-NFR-14 Configuration governance | US-A30 | Runtime change audit and versioned configuration rollback | Config stays in hosting environment variables |
| DM-NFR-16 (Opt) Operational continuity | US-D41 | Written manual-fallback procedure for long outages (beyond the stage fallbacks in the demo script) | Optional |

## 2. Partly implemented

| Requirement | Done | Left to do |
|---|---|---|
| NU-FR-07 Notifications | In-app notifications (source of truth) and an optional email copy | SMS or push; delivery tracking and retry for emails (US-A24, US-X07) |
| NU-FR-12 Withdraw or update own report | Withdrawal *request* decided by staff; location correction and photos through the information response | Free editing of the description before verification |
| NU-FR-13 (Opt) Browser draft and safe retry | Safe retry with an idempotency key (US-N35) | Save an unsent report in browser storage (US-N18); legacy localStorage prototype was removed on purpose |
| NU-FR-14 (Opt) Data export / deletion | Account deletion | Personal-data export (US-N20, US-N36) |
| DM-FR-10 Inter-agency communication | Agency messages and their status events are recorded by staff; agency directory | Actual delivery to agencies (email or webhook) and their replies (US-D14, US-X01) |
| DM-FR-13 Aid allocation | DM needs, verification, allocation and delivery events | Citizen intake (see NU-FR-10) |
| DM-FR-30 Help-need tags on social signals | `/analyze-needs` in five languages; tags stored on GNEWS and BLUESKY signals with aid types and team capabilities | Show the tags in the signal queue (US-D51); a blind, native-speaker-labelled test set for Hindi and Gujarati |
| DM-FR-28 Photo analysis | Endpoint, audit and UI; classifier trained (accuracy 0.839, macro-F1 0.815), merged with PR #186 and hosted on Render | Before turning it on: host the service under a project-owned account, require a bearer token, confirm uploads are not stored or logged, record the dataset licence; then set `AI_IMAGE_SERVICE_URL` (defect D-07) |
| AM-FR-03 Configuration management | Environment variables, documented in `env-variables.md` | Admin screen, validation and versioned rollback (US-A05, US-A30) |
| AM-FR-04 Monitoring | `/admin/system`, `/api/v1/health`, ingestion health panel | Queue, storage and integration dashboards; alerts |
| AM-FR-06 Data management | CSV exports, account deletion | Data correction tools, retention schedules (US-A32) |
| AM-FR-07 Security management | Secrets kept outside the repository, CI security scans, sign out everywhere, lockout | Screen for recording security incidents |
| AM-FR-08 Backup and recovery | `scripts/db_backup.py` with guarded restore; Neon branches | Rollback drill part B on staging; production backup before the release tag |
| AM-FR-10 Payment monitoring | Webhook event log, audit trail, DM donation oversight | Admin reconciliation screen; live gateway (only sandbox and test mode are used) |
| AM-FR-11 Abuse and rate-limit controls | Per-endpoint, per-IP limits; lockout; generic errors | Configurable limits; block and allow lists; a shared limiter across instances (today it lives in each process's memory) |
| NU-NFR-02 / DM-NFR-02 Accessibility | Keyboard flows, labels, focus, contrast on the main paths | Formal WCAG audit (US-N23, US-D27) |
| NU-NFR-06 / AM-NFR-10 Compatibility | Responsive layout; Chromium e2e | Cross-browser matrix (US-N27) |
| DM-NFR-14 Moderation backlog | Moderation queue | Backlog threshold and alert (US-D39, US-D25) |
| AM-NFR-02 Scalability | Stateless API, pooled connections, indexes | Shared rate limiter; tested horizontal scaling (US-A18, US-A29) |
| AM-NFR-03 / AM-NFR-16 Monitoring & retention | Health endpoints, ingestion health, account deletion | Automated operator alerting telemetry (`US-A19`) and formal retention/archival schedules (`US-A32`) |
| AM-NFR-15 Traceability | SRS v2 → story workbook → testing reports in `docs/quality/` | Per-story test-case matrix (US-A31) |

*(Note: `DM-FR-04` Duplicate scoring and `DM-FR-05` Advisory AI triage are counted as **Done** in [01-requirements-srs-v2.md](01-requirements-srs-v2.md) because the `rules+text` scorer and guarded rules baseline are deployed; future enhancements remaining are ≥ 100 labelled duplicate pairs for weight tuning (`S2-07`, `D-09`) and training/scoring a three-scenario text model reaching macro-F1 ≥ 0.75 (`S1-10`, `S2-05`, `S3-05`, `S3-07`, `D-08`). Also `AM-NFR-11` Compliance is marked **Done** in SRS v2 via explicit simulated/sandbox labels, with a formal compliance review tracked as a post-v1 item.)*

## 3. Release and process items open on 30 Nov 2026

| Item | Status on 30 Nov 2026 | Reference |
|---|---|---|
| 100% code coverage (course guideline for unit testing) | Not reached: backend 95.96% statements and 89.15% branches, AI service 96.3% and 93.3%; the uncovered parts are listed in [unit-testing.md](../quality/unit-testing.md) section 6 | — |
| Two demo rehearsals recorded in the demo script, with no open P0 defect | Scheduled for Buffer 3 | S3-15, D-11 |
| Scenario runner executed three times against staging; timed clean deploy | Runner done; repeated runs scheduled | S3-12, D-11 |
| Release `v1.0.0`; production pinned to the version image | Automatic versioning works (`v0.0.1`, `v0.0.2`, `v0.0.3` published); `v1.0.0` comes with the final pull request, and pinning production to it is a manual step | S3-18 |
| Branch `dhruv/feature/admin-account-security` | Not merged; the merged administration console covers the same functions | D-16 |
| Citizen photo storage moved to Cloudinary | Not started; photos stay in PostgreSQL for v1.0 | — |

## 4. Deliberately out of scope

These were excluded by the SRS and are **not** counted as unfinished: other disaster types (earthquake alerts were removed in migration 18 and legacy earthquake data in migration 22), anonymous reporting, agency login accounts, autonomous dispatch, real money movement and native mobile apps.
