# ResQ: Requirements and Agile Planning Report

This report defines the project scope, stakeholder catalog, requirements elicitation approach, domain rules, key governance decisions, risk management outcomes, and cross-artifact consistency register (`CR-01`–`CR-68`) for the ResQ disaster response coordination platform. Functional and non-functional specifications appear in **Document 01 (Part A)** and **Document 01b (Part B)**, backlog cards appear in **Document 03**, and execution sprints appear in **Document 04**.

## 1. Project overview and scope specification

| Item | Final Project Specification |
|---|---|
| Name | **ResQ** (Disaster Response Coordination Hub; `DRCH` in code and database identifiers) |
| Geography | **Gujarat only.** PostGIS state and district boundaries; reports outside Gujarat are rejected (`422 OUTSIDE_GUJARAT`) |
| Scenarios | **Cyclone**, **Industrial Fire**, and **Urban Flooding** (closed list validated server-side; out-of-scope earthquake data removed) |
| Roles | **Four:** Normal User (`NORMAL_USER`), Disaster Management (`DISASTER_MGMT`), **Field Responder (`FIELD_TEAM`)**, and Application Management (`APP_MGMT`). Field responders view and update only dispatches assigned to their own team |
| DM permissions | **Five:** `PUBLISHER`, `MODERATOR`, `CLOSURE`, `DISPATCH`, `SUPERVISOR` |
| External agencies | No portal login accounts. DM staff record coordination messages and agency events; **field teams acknowledge and report progress directly** |
| AI | **Advisory only.** Guarded rules baseline runs in production; optional multimodal `fusion-v2` and 5-language help-need tagging pipelines operate offline/advisory without altering incident status automatically |
| Contributions | Monetary donations: complete (sandbox mock and Razorpay test mode). **Physical aid: DM needs/allocation/delivery workflow implemented; citizen intake form deferred to Backlog** |
| Method | Scrum: **Sprint 0 plus 3 one-week sprints**, each followed by a stabilisation buffer, across 10 named members |
| Backlog | **141 stories across 18 epics**: 100 done, 30 partial, 11 backlog |
| Requirements | **69 FRs**, **47 NFRs**, **28 error cases** |

## 2. Stakeholders

| # | Stakeholder | Role and Responsibilities |
|---|---|---|
| S1 | Normal User (Citizen) | Registers (email/password or Google sign-in), reports incidents in Gujarat, attaches photos, replies to staff information requests, tracks reports, donates, and uses the English/Hindi/Gujarati UI |
| S2 | Disaster Management staff | Verifies incidents, sets operational priorities, reviews duplicates and advisory AI outputs, manages signals, team recommendations, team-request decisions, shelters, incident notes, aid allocation, and CSV exports |
| S2a | Permission holders | Granular operational permissions inside DM: `PUBLISHER`, `MODERATOR`, `CLOSURE`, `DISPATCH`, and `SUPERVISOR` (`SUPERVISOR` manages staff/agencies and invites users; `PUBLISHER` or `SUPERVISOR` promotes signals) |
| S3 | Application Management | Holds dedicated `/admin` access for staff accounts, permissions, audit chain verification, and system health; denied operational `/dm`, `/field`, and `/me` routes |
| S3b | Field Responder | Primary operational user assigned to a `TEAM` resource; acknowledges or rejects dispatches, logs `EN_ROUTE`/`ON_SCENE`/`DELAYED` progress, requests backup, shares opt-in live position, and completes assignments |
| S4 | External agencies | Directory entities without login accounts; coordination messages and response events are logged by DM staff |
| S5 | Payment gateway | Sandbox mock gateway (default) and Razorpay test mode with HMAC-SHA256 signed verification and replay-safe webhooks |
| S6 | Map service | OpenStreetMap tiles and Nominatim geocoding (with optional Google provider) |
| S7 | AI classification | Separate FastAPI triage service (`rules` baseline in production) plus optional image, text, and multimodal `fusion-v2` classification services |
| S8b | Official alert feeds | NDMA SACHET CAP XML feed for Gujarat alongside optional Google News, Bluesky, and replay fixtures |
| S9 | Notification provider | In-app notifications (source of truth) plus optional SMTP email copy |
| S12 | Verification governance | Measurable performance and timeout targets verified through k6, Apache JMeter `5.6.3`, PostgreSQL `EXPLAIN`, and security audits (Section 5) |

## 3. Elicitation and validation techniques

| Technique | Execution and Outcome |
|---|---|
| Document analysis of SRS & APIs | Applied across requirements, OpenAPI contracts, database migrations, and environment registers to maintain end-to-end alignment |
| Cross-document consistency review | Checked SRS, user stories, epics, and sprint tasks against delivered code, closing `67` of `68` cross-artifact consistency items (`CR-01`–`CR-67`, Section 7) |
| Prototype walkthroughs | Conducted internal Day-3 walkthrough demos at each sprint integration gate (`S1-19`, `S2-15`) |
| Scripted scenario validation | Verified end-to-end flows via `scripts/smoke.py`, `scripts/scenario_run.py`, Playwright E2E specs, and live demonstration scripts with fallback paths |
| Stakeholder interviews & field observation | **Not conducted.** Direct disaster-management staff or affected citizens were not interviewed externally; requirements were refined through team sprint planning and reviews (recorded as a limitation) |
| Provider documentation analysis | Applied for NDMA CAP XML (`If-None-Match` caching), Razorpay webhook HMAC verification, and ingestion pipeline contracts |

## 4. Domain requirements

| ID | Domain Rule |
|---|---|
| DR-01 | Only **Cyclone**, **Industrial Fire**, and **Urban Flooding** are supported; server-side validation rejects other scenarios with `422 UNSUPPORTED_SCENARIO` |
| DR-02 | **Four roles** exist: Normal User, Disaster Management, Application Management, and Field Responder; moderation, approval, closure, dispatch, and supervision are permissions inside Disaster Management |
| DR-03 | AI outputs are strictly advisory; every operational verification, dispatch, escalation, and closure decision is made and recorded by an authorised human |
| DR-04 | Explicit states are used everywhere; no operation displays success without the matching confirmation event |
| DR-05 | No false success for payment, dispatch, notification, or aid delivery; all payment outcomes terminate explicitly on the server |
| DR-06 | External agencies hold no login accounts; **field teams are first-class authenticated users** reporting their own dispatch progress |
| DR-07 | Only dispatcher-verified incidents and approved, versioned safety content appear on public portals |
| DR-08 | Uploaded photo evidence is validated from file bytes, stripped of metadata, and moderated before staff or public visibility |
| DR-09 | Payment card details never reach ResQ servers; signatures are verified server-side |
| DR-10 | Monetary donations can start independently of an incident; DM physical-aid workflows are implemented while citizen physical-aid intake remains in the backlog |
| DR-11 | Every incident ends in an explicit terminal state; closed incidents can be reopened with an audited rationale |
| DR-12 | Critical state transitions record actor, timestamp, entity, action, outcome, and rationale in an **append-only, SHA-256 hash-chained** `audit_logs` table |
| DR-13 | Deployment enforces data-protection, payment, security, and audit obligations; residual operational gaps are documented in **Document 08** |
| DR-14 | All incident reports and responder positions must fall inside Gujarat (`PostGIS` boundary checks); public coordinates are truncated to `4` decimal places |
| DR-15 | Ingested external alerts and social signals never become incidents automatically; dispatcher promotion (`PUBLISHER` or `SUPERVISOR`) is mandatory |

## 5. Key engineering and scope decisions

| Decision Area | CR | Final Resolution |
|---|---|---|
| Performance & timeout targets | CR-25 | Targets grounded in **measured results**: public map `p95` `633 ms` on staging (`200` reqs, `N = 5`), k6 `50`-VU load (`16.9 ms` public `p95`) & `300`-VU spike (`20.1 ms` local host `1`), Apache JMeter `5.6.3` staging suite (`9,371` samples across 6 profiles); dispatch ack timeout `15` min; login lockout `5` failures / `15` min; donation expiry `30` min |
| Operational needs management (`DM-FR-19`) | CR-26 | **Adopted and implemented** (`/dm/needs` API and `/dm/aid` UI) |
| Data rights & account deletion (`NU-FR-14`) | CR-27 | **Account deletion implemented** (`POST /me/account/deletion`); personal-data export and admin oversight queue deferred to Backlog |
| Offline browser drafts (`NU-FR-13`) | CR-28 | **Deferred to Backlog.** Safe duplicate-free retry is enforced via mandatory `Idempotency-Key` |
| Fifth DM permission (`DISPATCH`) | CR-46, CR-66 | **Confirmed.** `DISPATCH` is enforced in `dm_permission` for dispatch creation, manual recording, and backup-request decisions |
| Role settings & immutability (`AM-NFR-14`) | CR-23 | Role list is fixed in code; account role/permission assignments are mutable and audited (`admin/accounts`), while runtime config versioning is not built |
| Uniform HTTP error contract | CR-47 | Standardized JSON error envelope `{ "error": { "code", "message", "details" } }` documented in REST API Contracts |
| Dispatch `ESCALATED`, `COMPLETED`, `FAILED` semantics | CR-22, CR-24 | `COMPLETED` and `FAILED` are terminal states in `DISPATCH_TRANSITIONS`; **Escalated is an audited event** (`DISPATCH_ESCALATED`) while the dispatch remains `REQUESTED` |
| Core scope vs. optional features | CR-48, CR-49 | Evidence moderation (`DM-FR-18`) and content approval (`DM-FR-17`) are implemented as core features; `Idempotency-Key` is mandatory (`422`) on reports and donations |
| Optional requirement triage | CR-50 | `DM-FR-20` (agency directory) built; `DM-NFR-16` & `AM-NFR-15` partially satisfied; `NU-FR-15` & `AM-FR-14` kept in Backlog |
| Backup retention vs. user deletion | CR-68 | **Open operational item:** live account deletion removes database rows, while Neon point-in-time branches and `pg_dump` backups require a formal retention schedule |

## 6. Risk register and mitigation outcomes

| Risk | Observed Outcome and Mitigation |
|---|---|
| High story density per sprint & unknown velocity | Re-structured execution into Sprint 0 plus three weekly build sprints with stabilisation buffers (delivered stories per sprint: `27` / `17` / `36` / `46` + `3` in Buffer 3) |
| External provider dependencies | Settled on OpenStreetMap + Nominatim, Sandbox Mock + Razorpay test mode, NDMA SACHET, SMTP, and self-hosted AI workers; SMS/push deferred |
| Cross-module & schema dependencies | Managed via shared Sprint 0–1 foundations (migrations, auth, unified dispatch state machine) and integration merge buffers |
| Single owner bottleneck for secrets, CI/CD & merges | Automated quality gates and runbooks kept deployments safe while team reviews concentrated on the group leader |
| Team role clarity & stack standardisation | Fixed `10`-member subsystem ownership (**Document 09**) across `FastAPI`, `Neon PostGIS`, `Next.js 16`, and standalone `Python` ML services |
| Labelled crisis ML data availability | Text scenario dataset stalled at `200` draft rows; transparent rules baseline remains active in production behind strict PII-scrubbing and guardrails |

## 7. Cross-artifact consistency register (`CR-01` to `CR-68`)

Cross-referencing requirements, user stories, epics, and sprint schedules identified `68` consistency items (`CR-01`–`CR-68`). **67 items (`CR-01`–`CR-67`) are closed or consolidated**, while **`CR-68` (backup retention alignment with account deletion)** remains open.

| ID | Affected | Category | Severity | Consistency Issue | Final Specification Resolution |
|---|---|---|---|---|---|
| CR-01 | US-N15 | Terminology / state mismatch | Medium | Aid stage list omitted Pending Verification and Rejected. | Stage list aligned cleanly across requirements and story cards. |
| CR-02 | US-N16 | Missing criterion | Medium | Information responses restricted to `NEEDS_INFORMATION` status not stated. | Acceptance criterion added and enforced (`POST /me/incidents/{id}/information-response`). |
| CR-03 | US-N19; US-N18; US-N35 | Priority conflict | Medium | Core idempotent retry tied solely to optional browser draft. | Core `Idempotency-Key` anchored directly in incident, dispatch, and donation contracts. |
| CR-04 | US-N24 | Business-rule clarity | Low | Numeric target phrasing clarified around verified benchmarks. | Story aligned with benchmarked performance targets. |
| CR-05 | US-N33; US-A13 | Missing criterion | Medium | Rate-limit feedback message and threshold non-disclosure missing. | Criterion added; rate limiter returns `429` without exposing internal limits. |
| CR-06 | US-N36; US-N20 | Acceptance consistency | Medium | Account deletion must never report success when deletion fails. | Criterion corrected to require explicit error on failure. |
| CR-07 | US-D11 | Missing criterion | Medium | Dispatch completion cannot be inferred implicitly. | Explicit completion action required (`FT-FR-05`, `DM-FR-09`). |
| CR-08 | US-D19 | Missing criterion | Medium | Reopening a closed incident requires `CLOSURE` permission and audit. | Criterion added and enforced in `incidents.py`. |
| CR-09 | US-D22 | Missing criterion | Low | Scanner/moderation outage must hold items Pending, never auto-approve. | Criterion enforced in upload and moderation handlers. |
| CR-10 | US-D25 | Traceability link | Low | Abuse/moderation rate limits omit `AM-FR-11`/`AM-FR-12` links. | Traceability updated to include moderation and rate-limit FRs. |
| CR-11 | US-A17 | Traceability link | Low | Configuration story omitted abuse/moderation sources. | Cross-references updated in backlog traceability. |
| CR-12 | US-A31 | Traceability link | Low | Traceability story is governed by NFR (`AM-NFR-15`), not an FR. | Marked NFR-only in story traceability. |
| CR-13 | US-A16 | Traceability link | Low | `AM-NFR-06` omitted on dual-admin story. | NFR reference added to `US-A16`. |
| CR-14 | US-X04 | Workflow clarification | Medium | Agency responses are recorded by staff since agencies have no login. | Clarified staff-recorded agency events vs. field-responder actions. |
| CR-15 | US-D12; US-D38 | Overlapping stories | Low | Both describe dispatch escalation (`DM-FR-09` & `DM-NFR-13`). | Linked explicitly as functional/NFR companion stories. |
| CR-16 | US-N18; US-N35 | Overlapping stories | Low | Both cover browser drafts / retry safety. | Linked as companion stories; retry implemented via `Idempotency-Key`. |
| CR-17 | US-N20; US-N36 | Overlapping stories | Low | Both cover user data export/deletion requests. | Linked as companion stories (`CR-27`). |
| CR-18 | US-N13; US-N29 | Overlapping stories | Low | Both cover donation duplicate-charge safety. | Functional rules placed in `US-N13`; reliability tests in `US-N29`. |
| CR-19 | US-A11; US-A24 | Overlapping stories | Low | Both cover notification fallback and retry. | Linked as companion stories (in-app source of truth). |
| CR-20 | US-A12; US-A23 | Overlapping stories | Low | Both cover payment monitoring and reconciliation. | Linked as companion stories. |
| CR-21 | US-D15; US-D21; US-D40 | Overlapping stories | Low | Public updates vs. safety content publishing. | Scoped distinctly (`DM-FR-11` updates, `DM-FR-17` safety guides, `US-D40` NFR). |
| CR-22 | US-D11; US-D12; US-D38 | State ambiguity | Medium | Whether `Escalated` is a dispatch state or event. | **Closed:** `COMPLETED` and `FAILED` are terminal states; escalation is an audited event (`DISPATCH_ESCALATED`) while `REQUESTED`. |
| CR-23 | US-A30 | Scope ambiguity | Medium | Meaning of "role settings" reversibility under `AM-NFR-14`. | **Closed:** Role list is fixed (`4` roles); per-account roles/permissions are editable and audited. |
| CR-24 | US-D11; US-X02; US-X03 | State list gap | Medium | `COMPLETED` and `FAILED` omitted in summary text. | **Closed:** Both terminal states defined in `DISPATCH_TRANSITIONS` and SRS. |
| CR-25 | US-N24; US-N32; US-D28; US-A18 | Target placeholders | Medium | Numeric performance targets initially unset. | **Closed:** Replaced with measured k6/JMeter/EXPLAIN values (`633 ms` staging `p95`, `15` min ack timeout, `30` min donation expiry). |
| CR-26 | US-D17; US-D23 | Scope choice | Low | Whether standalone needs management (`DM-FR-19`) is kept. | **Closed:** Kept and implemented (`/dm/needs`, `/dm/aid`). |
| CR-27 | US-N20; US-N36; US-A15; US-A32 | Scope choice | Low | Adoption of data export/deletion/retention suite. | **Partly closed:** Self-service deletion built; export and admin oversight deferred. |
| CR-28 | US-N18; US-N19; US-N35 | Scope choice | Low | Offline browser draft vs. retry idempotency. | **Closed:** Browser draft deferred to Backlog; safe retry enforced by `Idempotency-Key`. |
| CR-29 | US-D22; US-A14; US-A16; US-N01 | Minor criteria gaps | Low | Consent capture, moderation alerts, approval failures missing in card text. | Criteria completed in story cards. |
| CR-30 | US-N02 | Missing criterion | Medium | Generic response on password reset request. | Criterion enforced and tested (`/auth/forgot-password`). |
| CR-31 | US-N07 | Missing criterion | Low | Removing own unverified evidence. | Evidence management rules aligned in `US-N07`. |
| CR-32 | US-N08 | Missing criterion | Low | Non-owned record returns `404` without leaking existence. | Ownership stealth rule verified in RBAC tests. |
| CR-33 | US-N14 | Missing criterion | Medium | `Idempotency-Key` alignment for aid vs. incidents/donations. | Applied to `US-N14`; citizen aid route remains in Backlog (`NU-FR-10`). |
| CR-34 | US-N13 | Criteria consistency | Low | Callback signature plus amount/currency validation required. | Verified in Razorpay webhook and donation confirmation services. |
| CR-35 | US-N19 | Missing criterion | Low | Status check on retry after network interruption. | Handled via `Idempotency-Key` replay returning existing incident. |
| CR-36 | US-D04 | Missing criterion | Low | Information request carries a specific staff question. | Required in `POST /dm/incidents/{id}/information-requests`. |
| CR-37 | US-D10 | Missing criterion | Low | Resource reservation release flow. | Atomic reservation and release implemented in `services/resources.py`. |
| CR-38 | US-D11; US-D02 | Missing criterion | Medium | Dispatch waiting/retry/reassignment and escalated queue display. | Escalated and failed transitions tracked cleanly in `DM` queues. |
| CR-39 | US-D13 | Missing criterion | Medium | Manual acknowledgement during external outage is core behaviour. | Supported cleanly without requiring agency login. |
| CR-40 | US-D15 | Missing criterion | Medium | Public visibility of verified updates on `/` and `/updates`. | Covered by `GET /public/updates`. |
| CR-41 | US-D17 | Missing criterion | Medium | Aid verify/reject and explicit delivery confirmation. | Built into `routers/dm/aid.py`. |
| CR-42 | US-D21 | Missing criterion | Low | Previous published safety content version stays live until replacement approval. | Enforced by safety-content versioning state machine. |
| CR-43 | US-D22 | Missing criterion | Low | Incident remains active when one evidence photo is quarantined. | Implemented cleanly in moderation workflow. |
| CR-44 | US-D25; US-A13 | Missing criterion | Low | Rate-limited duplicate protection. | Enforced via rate limiting and duplicate candidate review. |
| CR-45 | US-D30 | Missing criterion | Low | Route redirect (unauthenticated) vs. `403` access denied (wrong role). | Implemented across Next.js portal guards and verified by RBAC/E2E tests. |
| CR-46 | US-A03; US-D11; US-D13; US-X02..04 | Permission model conflict | Medium | Five DM permissions needed vs. four named in early notes. | **Closed:** Five permissions confirmed (`PUBLISHER`, `MODERATOR`, `CLOSURE`, `DISPATCH`, `SUPERVISOR`). |
| CR-47 | API Error Mapping | Documentation mismatch | Low | Duplicate/unverified HTTP codes misaligned in early error map. | **Closed:** Unified `{ "error": { "code", "message", "details" } }` envelope across `/api/v1`. |
| CR-48 | US-D21; US-D22 | Scope labelling | Low | Content approval and evidence moderation listed ambiguously as optional. | **Closed:** Treated as core requirements and fully implemented. |
| CR-49 | US-N19; US-N18 | Requirement source | Low | Mandatory `Idempotency-Key` tied to optional draft requirement. | **Closed:** Anchored to `NU-FR-03`, `NU-FR-09`, and `EH-12` as core behaviour. |
| CR-50 | NU-FR-15; DM-FR-20; AM-FR-14; DM-NFR-16; AM-NFR-15 | Optional inventory | Low | Explicit keep/skip status needed for optional items. | **Closed:** `DM-FR-20` built; `DM-NFR-16`/`AM-NFR-15` partial; `NU-FR-15`/`AM-FR-14` in Backlog. |
| CR-51 | US-N34 | Traceability link | Low | Content safety depends on both upload check (`NU-FR-05`) and moderation (`DM-FR-18`). | Traceability updated to cite both. |
| CR-52 | US-A13 | Missing criterion | Low | Abuse-control service failure must fail safe. | Rate-limiter behaviour and lockout rules tested cleanly. |
| CR-53 | US-D19; US-D30; US-A03 | Terminology drift | Low | Varying permission capitalization/names (`closer` vs. `CLOSURE`). | Standardized to uppercase enum names (`PUBLISHER`, `MODERATOR`, `CLOSURE`, `DISPATCH`, `SUPERVISOR`). |
| CR-54 | US-D18; US-D37 | Analytics consistency | Low | Out-of-scope and unknown records counted separately from the 3 scenarios. | Implemented in `/dm/analytics`. |
| CR-55 | Traceability summary | Stale summary counts | Low | Open-decision summary counts out of sync with conflict register. | Reconciled in full across requirements and backlog. |
| CR-56 | Optional story inventory | Count mismatch | Low | Optional story count mismatch (`11` vs. `12`). | Reconciled cleanly in Document 03 backlog totals. |
| CR-57 | E05 vs. E06/E07/E08 | Sprint dependency | Medium | Dashboard relies on map, priority, and dispatch features. | **Closed:** Delivered iteratively across Sprint 0–3 architecture. |
| CR-58 | E04 vs. E08 | Sprint dependency | Medium | Withdrawal lock depends on dispatch start. | **Closed:** Enforced once dispatch subsystem landed in Sprint 2. |
| CR-59 | E04/E05 vs. E12 | Sprint dependency | Low | Closure audit depends on `CLOSURE` workflow. | **Closed:** Closure and reopen states unified across backend/UI. |
| CR-60 | E02 vs. E03/E08/E12 | Sprint dependency | Low | Audit log events registered across multiple epics. | **Closed:** Unified append-only hash-chained `audit.record()` across all state transitions. |
| CR-61 | E03 vs. E04/E09 | Sprint dependency | Low | Rate limits cover auth, uploads, reports, and donations. | **Closed:** Applied across endpoints via shared `ratelimit.py` dependencies. |
| CR-62 | E03 vs. E11 | Sprint dependency | Low | Flagged text vs. moderated uploaded evidence. | **Closed:** Uploaded evidence moderation built; public user-content flagging kept in Backlog (`NU-FR-15`). |
| CR-63 | E05 vs. E14 | Sprint dependency | Low | Stale-update check vs. full concurrency control. | **Closed:** Optimistic `version` checks (`409 VERSION_CONFLICT`) + `FOR UPDATE` row locks verified. |
| CR-64 | E13 vs. E09 | Sprint dependency | Low | Notifications covering both incidents and donations. | **Closed:** Unified notification helper across incidents and payments. |
| CR-65 | E04 vs. E09 | Shared mechanism | Low | Separate idempotency implementations risked diverging. | **Closed:** Unified server-side idempotency validation. |
| CR-66 | E01 vs. E08 | Permission dependency | Medium | `DISPATCH` permission across dispatch actions. | **Closed:** Merged with `CR-46`; `DISPATCH` permission active. |
| CR-67 | E09/E12 vs. US-N31 | Privacy across epics | Low | Donor anonymity must hold across analytics and oversight. | **Closed:** Guest/anonymous donor identity suppressed from public and aggregate analytics. |
| CR-68 | E14 vs. E16 | Data retention | Medium | Backup retention duration vs. account deletion. | **Open:** Operational retention policy period for Neon branches/`pg_dump` archives remains to be finalized. |
