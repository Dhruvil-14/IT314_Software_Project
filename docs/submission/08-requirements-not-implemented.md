# ResQ: Requirements Not Completed or Not Implemented

| Field | Detail |
|---|---|
| **Project** | ResQ — Disaster Response Coordination Hub (DRCH) for Gujarat |
| **Course / Institution** | IT314 Software Engineering · DA-IICT (Autumn 2026–27) |
| **Group / Instructor** | Group 30 (Leader: Siddh Shah) · Instructor: Prof. Saurabh Tiwari |
| **Document** | 08 · Unfinished, Partial & Deferred Requirements Register (v1.0.0) |
| **Release** | v1.0.0 |

This register lists every requirement from **Document 01: SRS v2 (Part A)** and every user story from **Document 03: Product Backlog (v6)** that remains **not built** (`Backlog`) or **partially delivered** (`Partial`) at release `v1.0.0`, along with the rationale and remaining work. Out of **69 functional requirements**, **48** are Done, **15** Partial, and **6** Backlog. Out of **141 user stories**, **99** are Done, **31** Partial, and **11** Backlog.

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
| NU-FR-07 Notifications | In-app notifications (source of truth) and an optional email copy (`US-N10`) | SMS or push; delivery tracking and retry for emails (`US-N10`, `US-A24`, `US-X07`) |
| NU-FR-12 Withdraw or update own report | Withdrawal *request* decided by staff (`US-N17`); location correction and photos through the information response | Free editing of the description before verification (`US-N17`) |
| NU-FR-13 (Opt) Browser draft and safe retry | Safe retry with an idempotency key (US-N35) | Save an unsent report in browser storage (US-N18); legacy localStorage prototype was removed on purpose |
| NU-FR-14 (Opt) Data export / deletion | Account deletion | Personal-data export (US-N20, US-N36) |
| DM-FR-10 Inter-agency communication | Agency messages and their status events are recorded by staff; agency directory | Actual delivery to agencies (email or webhook) and their replies (US-D14, US-X01) |
| DM-FR-13 Aid allocation | DM needs, verification, allocation and delivery events (`US-D17`) | Citizen intake (`US-D17`, see `NU-FR-10`) |
| DM-FR-30 Help-need tags on social signals | `/analyze-needs` in five languages; tags stored on GNEWS and BLUESKY signals with aid types and team capabilities | Show the tags in the signal queue (US-D51); a blind, native-speaker-labelled test set for Hindi and Gujarati |
| DM-FR-28 Photo analysis | Endpoint, audit and UI; classifier trained (accuracy 0.839, macro-F1 0.815), integrated and hosted on Render | Before enabling in production: host the service under a project-owned account, require a bearer token, confirm uploads are not stored or logged, record the dataset licence; then configure `AI_IMAGE_SERVICE_URL` |
| AM-FR-03 Configuration management | Environment variables, documented in `env-variables.md` | Admin screen, validation and versioned rollback (US-A05, US-A30) |
| AM-FR-04 Monitoring | `/admin/system`, `/api/v1/health`, ingestion health panel (`US-A06`) | Queue, storage and integration dashboards; alerts (`US-A06`, `US-A19`) |
| AM-FR-06 Data management | CSV exports, account deletion (`US-A08`) | Data correction tools, retention schedules (`US-A08`, `US-A32`) |
| AM-FR-07 Security management | Secrets kept outside the repository, CI security scans, sign out everywhere, lockout (`US-A09`, `US-A27`) | Screen for recording security incidents; formal compliance review (`US-A09`, `US-A27`) |
| AM-FR-08 Backup and recovery | `scripts/db_backup.py` with guarded restore; Neon branches (`US-A10`, `US-A21`) | Rollback drill part B on staging; production backup before the release tag (`US-A10`, `US-A21`) |
| AM-FR-10 Payment monitoring | Webhook event log, audit trail, DM donation oversight (`US-A12`, `US-A23`) | Admin reconciliation screen; live gateway (only sandbox and test mode are used) (`US-A12`, `US-A23`) |
| AM-FR-11 Abuse and rate-limit controls | Per-endpoint, per-IP limits; lockout; generic errors (`US-A13`, `US-N33`) | Configurable limits; block and allow lists; a shared limiter across instances (in-process today); direct-caller `X-Forwarded-For` hardening (`D-19`) and bot-load testing (`US-A13`, `US-N33`, `US-A29`) |
| NU-NFR-02 / DM-NFR-02 Accessibility | Keyboard flows, labels, focus, contrast on the main paths | Formal WCAG audit (`US-N23`, `US-D27`) |
| NU-NFR-04 / DM-NFR-04 Availability | Health endpoints and labelled unavailable states for AI, map and payment dependencies | Free-tier Render hosting sleeps on inactivity and relies on cron/traffic wake-up |
| NU-NFR-06 / AM-NFR-10 Compatibility | Responsive layout; Chromium e2e | Cross-browser matrix (`US-N27`) |
| NU-NFR-12 / AM-NFR-13 Abuse resistance | Rate limits on auth, reporting, uploads and donations; lockout; generic errors (`US-N33`, `US-A13`) | Shared multi-instance rate limiter; direct-caller `X-Forwarded-For` fix (`D-19`); bot-traffic load testing (`US-N33`, `US-A13`, `US-A29`) |
| NU-NFR-15 / AM-NFR-16 Data retention & user rights | Self-service account deletion (`US-N20`, `US-N36`) | Personal-data export (`NU-FR-14`) and formal retention/archival schedules (`US-A08`, `US-A32`, `CR-68`) |
| DM-NFR-14 Moderation backlog | Moderation queue | Backlog threshold and alert (`US-D39`, `US-D25`) |
| AM-NFR-02 Scalability | Stateless API, pooled connections, indexes | Shared rate limiter; tested horizontal scaling (`US-A18`, `US-A29`) |
| AM-NFR-03 Monitoring | Health endpoints, ingestion health (`US-A06`) | Automated operator alerting telemetry (`US-A06`, `US-A19`) |
| AM-NFR-05 Backup and recovery | `scripts/db_backup.py`, guarded restore, Neon branches (`US-A10`, `US-A21`) | Production restore drill and pre-release backup (`US-A10`, `US-A21`, `D-11`) |
| AM-NFR-07 Payment integration monitoring | Webhook event log, audit trail, DM oversight (`US-A12`, `US-A23`) | Admin reconciliation dashboard and outage/mismatch alerts (`US-A12`, `US-A23`) |
| AM-NFR-15 Traceability | Forward traceability across SRS v2, Product Backlog v6, and Verification/Testing Reports | Per-story test-case matrix (`US-A31`) |

*(Note: `DM-FR-04` Duplicate scoring, `DM-FR-05` Advisory AI triage, and `DM-FR-08` Resource coordination are counted as **Done** in **Document 01: SRS v2 (Part A)** because the `rules+text` scorer, guarded rules baseline, and `SELECT ... FOR UPDATE` resource locking are deployed; remaining enhancement items are ≥ 100 labelled duplicate pairs for weight tuning, training/scoring a three-scenario text model reaching macro-F1 ≥ 0.75, and tightening resource-reservation permission checks to enforce `DISPATCH` rather than general DM staff role. Also `AM-NFR-11` Compliance is marked **Done** in SRS v2 via explicit simulated/sandbox labels, with a formal compliance review tracked as post-v1.)*

## 3. Open release & verification gaps (`v1.0.0`)

| Item | Status at Release v1.0.0 | Reference |
|---|---|---|
| 100% code coverage target | Not reached: backend `95.96%` statements and `89.15%` branches; AI service `96.3%` and `93.3%` (uncovered guards documented in the Unit & White-Box Testing Report) | Testing Coverage |
| Rate-limiter proxy header trust | Direct-caller `X-Forwarded-For` header spoofing hardening remains open (`D-19`) | Security Audit |
| Resource reservation RBAC granularity | Reservation routes verify DM role but do not yet restrict specifically to `DISPATCH` permission (`D-28`) | Security Audit |
| Production photo inference activation | Endpoint stays at `503` until `AI_IMAGE_SERVICE_URL` and project-owned service token governance are finalized (`D-07`) | AI Activation |
| Release `v1.0.0` verification & drills | Staging restore drill part B and multi-run scenario verification schedules documented as operational follow-ups | Operations |
| Standalone administrative prototype | An independent unmerged admin security prototype exists outside `main`; its core controls are already covered by `/admin` | Prototype Parity |
| Citizen photo object storage | Deferred beyond `v1.0.0`; citizen uploads remain protected in PostgreSQL `evidence_blobs` | Storage |

## 4. Deliberately out of scope

These were excluded by the SRS and are **not** counted as unfinished: other disaster types (earthquake alerts were removed in migration 18 and legacy earthquake data in migration 22), anonymous reporting, agency login accounts, autonomous dispatch, real money movement and native mobile apps.
