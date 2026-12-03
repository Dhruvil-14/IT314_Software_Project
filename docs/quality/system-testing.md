# ResQ: System & Black-Box Testing Report

System testing validates the **complete, integrated ResQ platform** (Next.js BFF + FastAPI + PostGIS) from an external user's perspective without relying on internal implementation details. It provides comprehensive **Black-Box Test Cases (`50` cases across 8 operational categories)** designed with equivalence partitioning, boundary value analysis, decision tables, concurrency checks, and RBAC negative tests, followed by **`20` Detailed Acceptance Level Test Cases** spanning every implemented user role (`NORMAL_USER`, `DISASTER_MGMT`, `FIELD_TEAM`, `APP_MGMT`, public visitors) and disaster scenario (`cyclone`, `industrial_fire`, `urban_flooding`).

---

## 1. Execution Mechanisms & Test Environment

| Mechanism | Scope | Target Environment | Evidence |
|---|---|---|---|
| **HTTP Black-Box Smoke** | Live core loop over HTTP (`/health`, citizen signup, idempotent report submission, Gujarat geofence refusal, public-map redaction, staff TOTP verify, citizen timeline) | Local Docker / Staging | `scripts/smoke.py` |
| **End-to-End Scenario Runner** | Full `SUBMITTED → VERIFIED → DISPATCHED → RESOLVED → CLOSED` lifecycle; `--runs 3` repeats it sequentially and fails unless every run passes | Local / Staging | `scripts/scenario_run.py` |
| **Full-Stack Integration Scenarios** | PostGIS-backed end-to-end API flows for Cyclone, Industrial Fire, and Urban Flooding | CI / Local PostGIS | `backend/tests/test_scenario_dispatch_field_flow.py`, `frontend/e2e/cyclone.spec.ts`, `frontend/e2e/industrial-fire.spec.ts`, `frontend/e2e/urban-flooding.spec.ts` |
| **OpenAPI RBAC Matrix** | Every registered `/api/v1/*` route verified automatically for `401`/`403` authentication, role, TOTP MFA, and DM permission boundaries | CI / Local PostGIS | `backend/tests/test_rbac_matrix.py` |
| `test_system_blackbox_acceptance.py` | Dedicated reproducible pytest suite for boundary value analysis (`IncidentCreate`, `InformationReply`), signup validation, `401` checks, MFA challenge, advisory AI triage, and cross-team stealth isolation | CI / Local PostGIS (`7/7` passed) | `backend/tests/test_system_blackbox_acceptance.py` |
| **Subsystem Integration & Contract Suites** | Black-box API tests covering Auth, Admin, Citizen, DM, Field, Ingestion, Incident Clustering, AI/Classification, Payments, and Public APIs | CI / Local PostGIS | `backend/tests/` (`987` PostGIS-backed tests within `2,432` Linux full-coverage run; `2,488` tests collected after PR #238/#248/#249) |

---

## 2. Detailed Black-Box Test Cases (`BB-01` to `BB-50`)

### 2.1 Authentication, Session Rotation & Security (`BB-01`–`BB-08`)

| TC-ID | Endpoint / Function | Valid Partition / Boundary | Invalid Partition / Boundary | Expected Outcome & Error Contract | Verified By |
|---|---|---|---|---|---|
| **BB-01** | `POST /api/v1/auth/signup` & `/auth/register` (Signup Validation) | Valid unique email, compliant password, optional valid phone, consent | Weak password; malformed email; malformed phone number | Valid creates `NORMAL_USER`, hashed password, session token & audit row (`201`); invalid returns `WEAK_PASSWORD` / `422` validation failure | `test_auth_policy.py`, `test_citizen_contract.py`, `test_system_blackbox_acceptance.py` |
| **BB-02** | `POST /api/v1/auth/register` & `/login` (Duplicates & Rate Limit) | First registration for email; login volume within configured window | Re-registering existing citizen or staff email; exceeding per-IP auth budget | Duplicate email returns `409 DUPLICATE_EMAIL`; staff email rejected as citizen; exceeded rate returns `429 RATE_LIMITED` without extending window | `test_auth_policy.py`, `test_google_auth.py`, `test_ratelimit.py` |
| **BB-03** | `POST /api/v1/auth/login` & `/auth/mfa/verify` (Staff / Field MFA) | Valid password followed by valid TOTP code on MFA-enrolled `DISASTER_MGMT` or `FIELD_TEAM` user | Account lacking enrolled TOTP secret; wrong TOTP (`401`); calling `/dm/*` with pre-MFA token | Step 1 answers `{ mfa_required: true, mfa_token }`; invalid/missing MFA returns `MFA_NOT_ENROLLED` or rejects protected routes; valid TOTP issues operational access token | `test_auth.py`, `test_system_blackbox_acceptance.py` |
| **BB-04** | `POST /api/v1/auth/login` (Lockout Indistinguishability) | Valid credentials prior to 5 failures | Unknown email; wrong password; valid password after 5 consecutive failures | Unknown email, bad password, and locked account return identical generic `401 INVALID_CREDENTIALS` (no user or lock enumeration) | `test_auth.py` |
| **BB-05** | `POST /api/v1/auth/google` (Google OAuth 2.0) | Verified Google ID token matching configured audience for existing or new citizen | Unconfigured client ID; mock token outside config; wrong audience; unverified email; email belonging to staff/field/admin | Verified citizen gets session (`200`); unconfigured → `GOOGLE_AUTH_UNAVAILABLE`; bad token/audience → `GOOGLE_AUTH_FAILED`; unverified → `GOOGLE_EMAIL_NOT_VERIFIED`; staff → `GOOGLE_STAFF_NOT_ALLOWED` + audit | `test_google_auth.py` |
| **BB-06** | `POST /api/v1/auth/invitations` & `/setup-account` | `APP_MGMT` or `SUPERVISOR` inviting `DISASTER_MGMT` (subset of own permissions) or `FIELD_TEAM` with active team resource; valid token + TOTP | Inviting `NORMAL_USER`; supervisor creating `APP_MGMT` or unheld permissions; `FIELD_TEAM` missing `team_resource_id`; non-field with team; wrong TOTP / expired token | Citizen invite → `CANNOT_INVITE_CITIZEN`; escalation → `PRIVILEGE_ESCALATION`; missing team → `422 TEAM_REQUIRED`; non-field team → `TEAM_NOT_APPLICABLE`; bad token → `INVITATION_INVALID` | `test_invitations_and_reset.py` |
| **BB-07** | `POST /api/v1/auth/forgot-password` & `/reset-password` | Existing citizen requesting reset (uniform response); valid unexpired reset token + strong new password | Unknown email on reset request (same outward response); invalid, expired, or reused reset token; weak new password | Request answers generically regardless of account presence; invalid/expired/reused reset token → `RESET_TOKEN_INVALID`; valid reset updates password and revokes sessions | `test_invitations_and_reset.py`, `test_auth_policy.py` |
| **BB-08** | `POST /api/v1/auth/refresh` & `/logout` (Refresh Rotation) | Active refresh token rotated; concurrent refresh within grace window; per-role idle/absolute limits respected; 5 s clock skew tolerance | Expired idle or absolute lifetime; unknown token; rotated token reused after grace window; locked or suspended account; logout prior to reuse | Valid rotation preserves `mfa_verified` and role windows; expiry → `SESSION_EXPIRED`; unknown → `INVALID_REFRESH_TOKEN`; post-grace reuse → `REFRESH_TOKEN_REUSED` revoking family + audit; logout revokes active tokens | `test_refresh_tokens.py`, `test_token_clock_skew.py`, `test_auth.py` |

### 2.2 Administration, Audit Integrity & Platform Security (`BB-09`–`BB-14`)

| TC-ID | Endpoint / Function | Valid Partition / Boundary | Invalid Partition / Boundary | Expected Outcome & Error Contract | Verified By |
|---|---|---|---|---|---|
| **BB-09** | `GET /api/v1/admin/accounts` (Staff Directory & Search) | `APP_MGMT` with MFA filtering by `DISASTER_MGMT`/`FIELD_TEAM`/`APP_MGMT`, status, search (including literal `%`/`_`), paging | Expecting citizen (`NORMAL_USER`) accounts; invalid role/status filters; non-admin caller | Citizens are excluded (`STAFF_ROLES` only); `%` and `_` do not act as wildcards; summary counts reflect total staff; invalid filters → `422`; non-admin → `403` | `test_admin_accounts.py` |
| **BB-10** | `POST /api/v1/admin/accounts/{id}/disable` & `/enable` | Admin disabling/enabling another account (`ACTIVE ↔ DISABLED`), returning incomplete invites to `PENDING_SETUP`, clearing lockout | Disabling self; disabling last active administrator; toggling citizen or unknown user; already disabled/active account | Self-disable → `CANNOT_DISABLE_SELF`; last admin → `LAST_ADMIN`; citizen/unknown → `NOT_FOUND`; redundant transitions → `ALREADY_DISABLED` / `NOT_DISABLED`; state conflicts audited | `test_admin_accounts.py` |
| **BB-11** | `PUT /api/v1/admin/accounts/{id}/permissions` & `/reset-mfa` | Granting/revoking valid DM permissions (`PUBLISHER`, `MODERATOR`, `CLOSURE`, `DISPATCH`, `SUPERVISOR`) on `DISASTER_MGMT`; resetting another's MFA | Assigning DM permissions to `FIELD_TEAM` or `APP_MGMT`; granting unknown permission strings; resetting own credentials/sessions via admin route | Non-DM permissions → `NO_PERMISSIONS_FOR_ROLE`; bogus perms rejected; `CANNOT_RESET_SELF` / `CANNOT_SIGN_OUT_SELF` enforced; before/after states audited | `test_admin_accounts.py`, `test_dm_staff.py` |
| **BB-12** | `GET /api/v1/admin/audit` & `POST /admin/audit/verify` | MFA-verified `APP_MGMT` paging/filtering admin & denied-access events; verifying intact SHA-256 hash chain | Querying citizen PII or operational DM actions from admin audit; invalid date/filter params; chain containing altered link | Never identifies citizens or lists routine DM actions; valid chain returns `AUDIT_CHAIN_VERIFIED`; broken chain accurately flags mismatch & audits verification attempt | `test_admin_audit.py` |
| **BB-13** | All `/api/v1/*` Routes (Automated OpenAPI RBAC Matrix) | Valid role, active MFA, and required DM permission for each route group | Unauthenticated token; wrong role (`NORMAL_USER` / `FIELD_TEAM` / `DISASTER_MGMT`); `APP_MGMT` hitting operational `/dm`, `/field`, `/me`, `/incidents`; missing DM permission | Missing auth → `401`; wrong role → `403 ROLE_REQUIRED`; `APP_MGMT` → `403` on all operational paths; missing permission → `403 PERMISSION_REQUIRED` + audit entry | `test_rbac_matrix.py`, `test_system_blackbox_acceptance.py` |
| **BB-14** | BFF `/api/*` Proxies & `/docs` Exposure & Rate Limiter | Same-origin BFF write with cookie; Swagger `/docs` in staging/dev; calls within sliding window | Cross-site `Origin` header on BFF write; `X-User-Id` header spoofing; calling `/docs`/`/openapi.json` in `APP_ENV=production`; burst past rate window | Cross-site BFF writes → `403`; header trust removed; production `/docs` returns disabled/404; burst past sliding window returns `429 RATE_LIMITED` with accurate `Retry-After` | `test_security_review.py`, `test_api_docs_exposure.py`, `test_ratelimit.py` |

### 2.3 Citizen Reporting, Geofencing, Uploads & Privacy (`BB-15`–`BB-21`)

| TC-ID | Endpoint / Function | Valid Partition / Boundary | Invalid Partition / Boundary | Expected Outcome & Error Contract | Verified By |
|---|---|---|---|---|---|
| **BB-15** | `POST /api/v1/incidents` (Gujarat Geofence Boundary) | Valid latitude/longitude inside Gujarat state polygon (`Porbandar 21.6417, 69.6293`, `Ahmedabad 23.0610, 72.5810`, `Surat`, `Dahej`) | Coordinates outside Gujarat (`Jaipur 26.9124, 75.7873`, `Delhi`, `Mumbai`, extreme out-of-range lat/lon) | Inside → `201 Created`, status `SUBMITTED`, PostGIS district auto-populated; outside → `422 OUTSIDE_GUJARAT` | `test_citizen_incidents.py`, `scripts/smoke.py`, Playwright specs |
| **BB-16** | `POST /api/v1/incidents` (Closed Scenario Enum & Schema BVA) | Strictly `cyclone`, `industrial_fire`, `urban_flooding`; `description` `10`–`2000` chars; `people_affected` `0`–`1,000,000` | Removed scenario `earthquake`, blank, or unrecognized category; `description` `9` chars / whitespace-only / `2001` chars; `people_affected` `-1` / `1,000,001` | Supported scenarios & boundary values accepted; unsupported scenarios or out-of-range boundaries rejected (`422`) | `test_citizen_incidents.py`, `test_incidents.py`, `test_system_blackbox_acceptance.py` |
| **BB-17** | `POST /api/v1/incidents` (Idempotency Key Replay) | Unique non-empty `Idempotency-Key` (`201`); duplicate request sharing key + payload (`200` / original record) | Omitting `Idempotency-Key` header completely | Omission rejected (`422`), nothing persisted; replay returns identical `incident_id` and creates no duplicate row | `test_citizen_incidents.py`, `test_citizen_contract.py`, `scripts/smoke.py` |
| **BB-18** | `POST /api/v1/me/incidents/{id}/attachments` (Magic Bytes) | Real PNG, JPEG, or WebP bytes matching content type | Text/executable payload renamed `.png`; multipart field omitted; disallowed MIME (`application/pdf`, `image/gif`) | Fake bytes → `415 INVALID_IMAGE`; unsupported MIME or malformed framing → `415 UNSUPPORTED_MEDIA_TYPE` | `test_citizen_attachments.py`, `test_uploads.py` |
| **BB-19** | `POST /api/v1/me/incidents/{id}/attachments` (Size, Count & EXIF) | `<= 5 MB` image with EXIF tags (stripped server-side); `1`–`5` attachments; duplicate photo hash | File `> 5 MB`; attempting a `6th` attachment on the same incident; another citizen uploading or reading | EXIF GPS/camera metadata stripped before storage; `> 5 MB` → `413 FILE_TOO_LARGE`; 6th photo → `409 TOO_MANY_ATTACHMENTS`; cross-citizen blocked (`403`/`404`) | `test_citizen_attachments.py`, `test_uploads.py` |
| **BB-20** | `POST /api/v1/me/incidents/{id}/information-response` | Reply `3`–`2000` chars (or valid Gujarat location correction) while incident is `NEEDS_INFORMATION` | Reply `< 3` (`2` chars / whitespace-only) or `> 2000` chars; replying when status is `SUBMITTED`/`VERIFIED`/`CLOSED`; non-owner reply; exceeding rate limit | Accepted when `NEEDS_INFORMATION` and queued for fresh review; out-of-range → `422`; invalid state → `409`; rate excess → `429`; non-owner refused | `test_citizen_incidents.py`, `test_citizen_contract.py`, `test_system_blackbox_acceptance.py` |
| **BB-21** | `/me/profile`, `/withdrawal-requests`, `/account/deletion` | Profile fields (`full_name`, `phone`, optional `email_alerts`); withdrawal before dispatch; deletion with password and zero active reports | Changing email/role via profile patch; disabling in-app notifications; withdrawing after dispatch or another's incident; deleting account with open reports or wrong password | Email/role immutable; in-app alerts forced true; post-dispatch or cross-owner withdrawal refused; wrong password or open reports block deletion; valid deletion erases PII | `test_citizen_account.py` |

### 2.4 Dispatcher Operations, Concurrency, Notes & Exports (`BB-22`–`BB-28`)

| TC-ID | Endpoint / Function | Valid Partition / Boundary | Invalid Partition / Boundary | Expected Outcome & Error Contract | Verified By |
|---|---|---|---|---|---|
| **BB-22** | `POST /dm/incidents/{id}/verification` & `PUT /priority` | `VERIFIED` paired with explicit priority (`LOW`–`CRITICAL`); `REJECTED` or `NEEDS_INFORMATION` with rationale | Verifying without `priority`; setting priority on `REJECTED` or unverified incident; invalid transition | Missing priority → `422 PRIORITY_REQUIRED`; rejected incident priority refused; valid verification logs history, audit, and reporter notification | `test_incidents.py`, `test_dm_incidents_branches.py` |
| **BB-23** | `POST /dm/incidents/{id}/verification`, `PUT /priority`, `PATCH /dm/resources/{id}` | Supplying current integer `version` matching stored row | Supplying stale `version` after another operator's concurrent write | Stale `version` answers `409 VERSION_CONFLICT` with current server version and aborts mutation cleanly | `test_incidents.py`, `test_dm_resources_router.py`, `test_dm_ai_branches.py` |
| **BB-24** | `POST /dm/incidents/{id}/closure` & `/reopen` | `CLOSURE` holder closing with zero open dispatches (or override + rationale); reopening `RESOLVED`/`REJECTED`/`CLOSED` with rationale | Non-`CLOSURE` operator; closing with active dispatches without override rationale; transitions out of `CLOSED` without `/reopen` | Open dependencies → `409 OPEN_DEPENDENCIES`; missing permission → `403`; closed transitions → `409 INCIDENT_CLOSED`; reopen restores workflow state and audits | `test_incidents.py`, `test_incident_lifecycle.py` |
| **BB-25** | `GET /dm/incidents/{id}/duplicates`, `/clusters` & `/link`, `/merge`, `/dismiss` | Incident matching scenario/time/proximity candidates scored via `rules+text`; spatial/temporal cluster review | Auto-linking without human selection; targeting nonexistent/same candidate | Advisory explanation returned; link/merge/dismiss updates explicitly and writes audit without losing history | `test_incidents.py`, `test_duplicate_similarity.py` |
| **BB-26** | `GET/POST /dm/incidents/{id}/notes` | Staff note `1`–`1000` chars (boundary `1000` accepted), newest-first per incident | Empty note `""`; note `> 1000` chars; `PATCH`/`DELETE` note attempts; `APP_MGMT` or `NORMAL_USER` caller; unknown incident | Valid saved & audited (note text kept out of audit log); invalid length refused (`422`); unknown incident → `404`; non-DM role → `403` | `test_incident_notes.py` |
| **BB-27** | `GET /dm/incidents/export` & `/dm/dispatches/export` | DM staff applying valid status/scenario/date filters returning CSV attachment | Records beginning with `=`, `+`, `-`, `@` (CSV formula injection); bad filter strings; non-DM callers; `limit`/route collision with `{id}` | Reporter identity/private text omitted from incident export; leading formula triggers defused cleanly; bad filters rejected; non-DM → `403`; audited with filter & count | `test_dm_exports.py`, `test_csv_export.py` |
| **BB-28** | `GET/POST /dm/moderation/queue`, `GET /dm/incidents/{id}/attachments/{att_id}` | `MODERATOR` opening photo (audited) & approving/quarantining; dispatcher opening only `APPROVED` photo | Dispatcher opening unapproved/quarantined photo; citizen accessing DM photo route; deleted photo retrieval | Unapproved/deleted attachments denied to dispatchers (`404`/`403`); citizens blocked; every staff view & moderation outcome audited | `test_citizen_attachments.py`, `test_content_aid.py` |

### 2.5 Dispatch Engine, Resources, Field Operations & Agencies (`BB-29`–`BB-36`)

| TC-ID | Endpoint / Function | Valid Partition / Boundary | Invalid Partition / Boundary | Expected Outcome & Error Contract | Verified By |
|---|---|---|---|---|---|
| **BB-29** | `POST /dm/incidents/{id}/dispatches` (Row-Lock Concurrency) | Reservation `quantity <= available_qty` on `AVAILABLE` resource for `VERIFIED` incident | 4 parallel dispatch requests competing for `1` remaining unit; single over-allocation (`quantity > available_qty`); duplicate resource lines in payload | Concurrent race yields **exact `1` `201 Created`** and `3` `409 RESOURCE_CONFLICT` responses with zero over-booking; duplicate lines rejected before DB writes | `test_dispatch.py`, `test_resources.py`, `test_dm_dispatches_branches.py` |
| **BB-30** | `/dm/resources/*` (Capacity & Maintenance Guards) | Creating resource with active agency & valid capacity; reducing `total_qty >= units_in_use` | Assigning `MAINTENANCE` resource; `quantity <= 0`; reserving for `COMPLETED`/`REJECTED` dispatch; updating `total_qty < units_in_use`; unknown/inactive agency | Maintenance/zero quantity/finished dispatch refused; shrinking capacity below allocated units → `RESOURCE_IN_USE`; unknown/inactive agency refused cleanly | `test_resources.py`, `test_dm_resources_router.py` |
| **BB-31** | `/field/dispatches/{id}/acknowledgement`, `/rejection`, `/progress`, `/completion` | Owning team stepping `REQUESTED → ACKNOWLEDGED → DISPATCHED (EN_ROUTE) → ON_SCENE/DELAYED → COMPLETED` | `completion` before `EN_ROUTE`; `progress` before ack (`DISPATCH_NOT_ACKNOWLEDGED`); rejecting/failing terminal dispatch (`DISPATCH_FAILURE_CONFLICT`); missing rejection reason or completion summary | All illegal transitions return `409 DISPATCH_STATE_CONFLICT` / specific error and leave state unchanged; missing required fields → `422 VALIDATION_FAILED`; releasing resources on reject/fail/complete | `test_dispatch.py`, `test_field_routes.py` |
| **BB-32** | `POST /dm/dispatches/{id}/escalation` & Background Escalation | `SUPERVISOR` (or background 60 s job after `DISPATCH_ACK_TIMEOUT_MINUTES`) escalating unacknowledged `REQUESTED` dispatch | Non-`SUPERVISOR` calling manual escalation; escalating an already `ACKNOWLEDGED` or `COMPLETED` dispatch; repeated auto-escalation | Missing permission → `403 PERMISSION_REQUIRED`; non-`REQUESTED` refused; auto-escalation notifies every supervisor once (`DISPATCH_ESCALATED` event) while keeping state `REQUESTED` | `test_dispatch.py`, `test_dm_dispatches_branches.py` |
| **BB-33** | All `/field/*` Endpoints (Cross-Team Stealth Isolation) | Authenticated `FIELD_TEAM` accessing assignments/requests/actions bound to own `FieldPrincipal.resource_ids` | Team B accessing Team A's `dispatch_id`; `DISASTER_MGMT` or `NORMAL_USER` calling `/field/*`; field responder calling `/dm/*` | Wrong-role callers receive `403 ROLE_REQUIRED`; another valid team's `dispatch_id` always answers **`404 NOT_FOUND`** (never `403`) | `test_field_routes.py`, `test_ai_gate.py`, `test_scenario_dispatch_field_flow.py`, `test_system_blackbox_acceptance.py` |
| **BB-34** | `/field/dispatches/{id}/team-requests` & `/dm/team-requests/{id}/decision` | Filing one open request per capability; viewing own team's history; DM `DISPATCH` approving (prefill draft only) or declining with rationale | Second open request for same capability from same team on same dispatch; exceeding rate cap; decline with empty rationale; non-`DISPATCH` DM approving | Duplicate open capability refused (`409`); excess rate → `429`; different teams sharing dispatch don't block each other; empty rationale → `RATIONALE_REQUIRED`; missing permission → `PERMISSION_REQUIRED` | `test_field_team_requests.py`, `test_team_recommendations.py`, `test_ai_gate.py` |
| **BB-35** | `POST /api/v1/field/location` (Opt-In Team Tracking) | Active assigned responder posting valid lat/lon inside Gujarat (or sending coords with `/progress`) | Responder with no active dispatch (`NO_ACTIVE_DISPATCH`); coords outside Gujarat (`422 OUTSIDE_GUJARAT`); non-field role; `/progress` outside Gujarat | Valid updates move team marker + `position_updated_at` without bumping resource version; off-duty or outside Gujarat rejected on `/location` while `/progress` succeeds cleanly without moving marker | `test_field_location.py` |
| **BB-36** | `GET/POST/PATCH /dm/agencies` (Directory Integrity) | `SUPERVISOR` adding agency with unique name, valid type, reason, and phone OR email; deactivating idle agency | Duplicate agency name differing only by case (`DUPLICATE_NAME`); missing both email & phone; deactivating agency holding active dispatches (`AGENCY_IN_USE`); non-supervisor editing | Case-insensitive duplicates rejected; active-dispatch agency protected; edits audit before/after; non-supervisor → `403 PERMISSION_REQUIRED` | `test_agencies.py` |

### 2.6 Public Portal, Shelters, Content Publishing & Physical Aid (`BB-37`–`BB-42`)

| TC-ID | Endpoint / Function | Valid Partition / Boundary | Invalid Partition / Boundary | Expected Outcome & Error Contract | Verified By |
|---|---|---|---|---|---|
| **BB-37** | `GET /api/v1/public/incidents` (Privacy & Status Filter) | Unauthenticated fetch returning `VERIFIED`, `DISPATCHED`, `RESOLVED` non-simulated incidents filtered by scenario/district | Expecting `SUBMITTED`, `REJECTED`, `CLOSED`, or `is_simulated=TRUE` outside dev; expecting `reporter_name`, `email`, `phone`, or `> 4` coordinate decimals | Unverified/simulated omitted; reporter PII stripped cleanly; `latitude` & `longitude` truncated to `4` decimal places | `test_public_api.py`, `test_security_review.py`, `scripts/smoke.py` |
| **BB-38** | `GET /api/v1/public/incidents` (Pagination Limit Bounds) | Default omitted `limit` (`<= 200` rows); explicit valid bounds `limit=1`, `limit=2`, `limit=1000` | Out-of-bounds `limit=0`, negative limit, `limit=1001`, invalid scenario filter | Valid bounds cap result row count cleanly; `< 1` or `> 1000` or unknown filter answers `422` (never silent demo data) | `test_public_api.py` |
| **BB-39** | `/dm/shelters` & `GET /api/v1/public/shelters` | Creating `OPERATIONAL`/`FULL` shelter with `0 <= occupancy <= capacity` in Gujarat; read-only public query | `occupancy > capacity`; negative capacity; shelter marked `CLOSED` appearing publicly; non-`DISPATCH`/`SUPERVISOR` editing | Invalid counts → `422`; `FULL` stays visible publicly while `CLOSED` disappears; public query uses `db.read_only()`; unauthorized staff → `403` | `test_shelters.py`, `test_public_api.py` |
| **BB-40** | `/dm/public-updates` & `/dm/safety-content` (Content Lifecycle) | Drafting update/guide matching scenario (`Draft → Approved → Published → Superseded`); archiving draft with reason | Editing after approval/archive (`NOT_EDITABLE`); second simultaneous draft (`DRAFT_EXISTS`); approving twice (`ALREADY_APPROVED`); archive without reason; unsupported scenario filter | Strict state guards enforce explicit error codes; public endpoints expose only `PUBLISHED` records; archive requires rationale and audits | `test_dm_content_router.py`, `test_content_aid.py`, `test_public_api.py` |
| **BB-41** | `/dm/aid/contributions` (Aid Oversight & Filtering) | Filtering by valid status and case-insensitive `aid_type`; verifying or rejecting contribution with mandatory reason | Rejecting or verifying without reason; unknown `contribution_id` (`404`); invalid status filter; `FIELD_TEAM`/`NORMAL_USER` callers | Case-insensitive filtering succeeds; empty reason rejected; unknown ID → `404`; audited `AID_REJECTED`; non-DM roles blocked (`403`) | `test_dm_aid_router.py`, `test_content_aid.py` |
| **BB-42** | `/dm/needs` & `/dm/aid/allocations` (Needs & Delivery Pool) | Creating operational need for active incident; allocating verified compatible aid; recording `DELIVERED` or returning failed item to pool | Creating need against `CLOSED` or unknown incident; allocating incompatible aid type; staff without DM MFA creating needs | `CLOSED`/unknown incident needs rejected; incompatible aid refused; failed delivery restores quantity to available aid pool and writes `AID_DELIVERY_FAILED` audit | `test_dm_aid_router.py`, `test_content_aid.py` |

### 2.7 External Signals, Advisory AI & Classification (`BB-43`–`BB-47`)

| TC-ID | Endpoint / Function | Valid Partition / Boundary | Invalid Partition / Boundary | Expected Outcome & Error Contract | Verified By |
|---|---|---|---|---|---|
| **BB-43** | `POST /dm/signals/{id}/promote` & `/dismiss` & `/poll` | `PUBLISHER`/`SUPERVISOR` promoting Gujarat `PENDING` signal (with optional scenario override); dismiss with rationale; idempotent CAP poll | Promoting non-pending signal (`SIGNAL_NOT_PENDING`), signal missing location (`NO_LOCATION`), outside Gujarat (`OUTSIDE_GUJARAT`), unsupported scenario (`UNSUPPORTED_SCENARIO`); missing `INGEST_SYSTEM_EMAIL` (`503 CONFIG_ERROR`); empty dismiss rationale; overlapping poll | Promote creates `SUBMITTED` incident atomically (hidden from public map until verified); domain errors return exact codes; overlapping poll skipped under advisory lock | `test_signals.py`, `test_dm_signals_branches.py`, `test_ingest.py`, `test_dm_ingestion_router.py` |
| **BB-44** | `DELETE /dm/signals/{id}` (Social Tombstone Cleanup) | `SUPERVISOR` deleting `PENDING` social (`GNEWS`/`BLUESKY`) signal with rationale | Non-`SUPERVISOR` or `NORMAL_USER`; deleting official `SACHET` (non-social) alert; deleting already `PROMOTED` signal; missing rationale | Official or promoted signals refused; unauthorized attempts logged (`DENIED`); deleted social item retains hash tombstone preventing re-ingest + audits rationale | `test_dm_signals_branches.py` |
| **BB-45** | `GET /dm/signals/related` (Clustering Boundaries) | Searching across all pending signals for pairs within spatial/temporal window (including Gujarati/Hindi tokens) | Signals without coordinates (`location_missing`); signals past spatial/time cap; `PROMOTED`/`DISMISSED` signals; unauthenticated request | Excludes unlocated & non-pending items; penalizes conflicting labels unless wording overlaps strongly; avoids chaining distant groups; staff auth required | `test_signal_matching.py` |
| **BB-46** | `POST /dm/incidents/{id}/triage` & `/ai-recommendations/{id}/decision` | Scrubbing PII before worker call; applying valid `ACCEPTED` or `MODIFIED` decision (scenario/priority) with valid version | Unreachable AI (`503 AI_UNAVAILABLE`); `OUT_OF_SCOPE` (e.g., earthquake) applied; duplicate decision (`ALREADY_DECIDED`); `MODIFIED` with `NOTHING_TO_APPLY`; stale `version` (`409`); applying priority to `REJECTED` incident | Incident status never changed by AI; `OUT_OF_SCOPE` cannot apply; `REJECTED` incident refuses priority update; malformed LLM/worker text contained safely | `test_ai.py`, `test_ai_gate.py`, `test_dm_ai_branches.py`, `test_system_blackbox_acceptance.py` |
| **BB-47** | `POST /dm/incidents/{id}/photo-analyse` & `POST /internal/classification/sweep` | Valid photo (`<= 10 MB`) to configured classifier; sweep carrying valid token header or bearer; `fusion-v2` deterministic input hash dedup | Unconfigured or garbage response (`503 AI_PHOTO_UNAVAILABLE`); bad image (`415`); `> 10 MB` (`413`); sweep missing/wrong token (`401`/`403`); `CLASSIFIER_MODE=off` skipping queue | Errors stay isolated (citizen submission never fails); worker crashes mark `FAILED` instead of orphaned `RUNNING`; sweep claims stale jobs past timeout safely | `test_photo_analyse.py`, `test_classification_clients_branches.py`, `test_classification_fusion.py`, `test_classification_triggers.py`, `test_classification_worker.py` |

### 2.8 Monetary Donations & Payment Webhooks (`BB-48`–`BB-50`)

| TC-ID | Endpoint / Function | Valid Partition / Boundary | Invalid Partition / Boundary | Expected Outcome & Error Contract | Verified By |
|---|---|---|---|---|---|
| **BB-48** | `POST /api/v1/donations` (Orders, Idempotency & Prod Guard) | Valid amount against `ACTIVE` campaign + `Idempotency-Key` header | `DRAFT` or `CLOSED` campaign (`CAMPAIGN_NOT_ACTIVE`); zero/negative amount; missing `Idempotency-Key` (`IDEMPOTENCY_KEY_REQUIRED`); `MockGateway` when `APP_ENV=production`; missing Razorpay credentials | Enforces active campaign & positive amount; replayed idempotency returns same order; refuses sandbox payment step in production and missing credentials cleanly | `test_donations.py`, `test_razorpay_gateway.py` |
| **BB-49** | `POST /donations/{id}/verify` & `POST /payments/webhook/{gateway_slug}` | Matching HMAC-SHA256 signature bound to exact order/amount/currency; webhook arriving before client verify | Tampered HMAC signature (`INVALID_SIGNATURE`); wrong order ID; mismatched amount or currency (`AMOUNT_MISMATCH`); replayed event ID / identical webhook body (`DUPLICATE_EVENT`); unknown gateway slug (`404`) | Tampered or mismatched callback never confirms (`400`, stays `PENDING`); replay returns `200 DUPLICATE_EVENT` with zero double credit; client-webhook race resolves idempotently | `test_donations.py`, `test_razorpay_gateway.py` |
| **BB-50** | `POST /donations/{id}/cancel`, `payment.failed` & Expiry Sweep | Donor cancel (`ABANDONED`), gateway decline webhook (`GATEWAY_DECLINED`), or 30-min unpaid expiry (`EXPIRED`) -> `FAILED`; late valid capture webhook recovery | Cancelling an already `CONFIRMED` (`DONATION_ALREADY_CONFIRMED`) or non-pending (`DONATION_NOT_PENDING`) donation; false receipt on failed state | Every path settles cleanly on server with audited failure reason; already confirmed cannot be cancelled; late valid gateway capture can recover & confirm cleanly | `test_donation_endings.py`, `test_donations.py` |

---

## 3. Detailed Acceptance Level Test Cases (`AT-01` to `AT-20`)

### AT-01: End-to-End Citizen Incident Reporting & Gujarat Geofence Enforcement

- **Use Cases / Requirements:** `UC-02` | `NU-FR-03`, `NU-FR-04`, `NU-FR-13`, `NU-NFR-08`, `EH-12`, `EH-27`
- **Preconditions:** Registered and authenticated `NORMAL_USER` citizen account; empty incident history at test coordinates.
- **Test Steps & Inputs:**
  1. Submit `POST /api/v1/incidents` with scenario `urban_flooding` at Ahmedabad (`23.0610, 72.5810`), valid description, `reported_urgency: HIGH`, and `Idempotency-Key: k1`.
  2. Re-submit the exact same payload and `Idempotency-Key: k1`.
  3. Submit a second request with a fresh key and coordinates in Jaipur (`26.9124, 75.7873`).
  4. Submit a third request with scenario `earthquake` at Porbandar (`21.6417, 69.6293`).
- **Expected System Response:**
  - Step 1 creates `SUBMITTED` incident (`201 Created`) with auto-generated `INC-YYYY-NNNNNN` reference and Gujarat district lookup.
  - Step 2 returns the existing incident (`200 OK`) with identical `incident_id` and zero duplicate rows.
  - Step 3 is rejected (`422 Unprocessable Entity`, `OUTSIDE_GUJARAT`).
  - Step 4 is rejected (`422`, scenario validation failure pointing to emergency numbers in UI).
- **Postconditions & Evidence:** Citizen sees 1 incident on `/my-reports`; verified by `scripts/smoke.py`, `backend/tests/test_citizen_incidents.py`, and `frontend/e2e/{cyclone,industrial-fire,urban-flooding}.spec.ts`.

### AT-02: Public Map Privacy Redaction, Coordinate Truncation & Limit Bounds

- **Use Cases / Requirements:** `UC-07` | `NU-FR-16`, `NU-NFR-05`, `DM-NFR-15`
- **Preconditions:** Mix of `SUBMITTED`, `REJECTED`, `CLOSED`, `is_simulated=TRUE`, and dispatcher-`VERIFIED` incidents in PostGIS; unauthenticated browser/client.
- **Test Steps & Inputs:**
  1. Query `GET /api/v1/public/incidents` without credentials and inspect returned JSON keys and coordinate precision.
  2. Dispatcher verifies a fresh `SUBMITTED` report (`VERIFIED` + priority `HIGH`), then re-query `GET /api/v1/public/incidents`.
  3. Query `GET /api/v1/public/incidents?limit=2`, `limit=0`, and `limit=1001`.
  4. Load `/` and verify hostile `<img onerror=...>` alert text is sanitized cleanly when repainting basemaps.
- **Expected System Response:**
  - Only `VERIFIED`, `DISPATCHED`, and `RESOLVED` non-simulated incidents appear; zero `reporter_id`, `reporter_name`, `reporter_phone`, `email`, `description`, or `address_text` keys are present.
  - All `latitude`/`longitude` coordinates are truncated to `<= 4` decimal places.
  - `limit=2` caps rows; `limit=0` and `limit=1001` return `422` validation errors; XSS payloads render safely as plain text.
- **Postconditions & Evidence:** Zero PII leaked publicly; verified by `backend/tests/test_public_api.py`, `backend/tests/test_security_review.py`, and `frontend/e2e/public-alerts.spec.ts`.

### AT-03: Full Cyclone Operational Dispatch, Field Execution & Closure

- **Use Cases / Requirements:** `UC-02`, `UC-08`, `UC-09`, `UC-12`, `UC-15`, `UC-19`, `UC-20`, `UC-25` | `DM-FR-03`, `DM-FR-09`, `DM-FR-15`, `DM-FR-22`, `FT-FR-01`–`FT-FR-05`, `AM-FR-05`
- **Preconditions:** Registered citizen; dispatcher with TOTP MFA + `DISPATCH` & `CLOSURE` permissions; `AVAILABLE` field team resource attached to an active agency with field responder TOTP MFA.
- **Test Steps & Inputs:**
  1. Citizen reports `cyclone` in Porbandar (`21.6417, 69.6293`).
  2. Dispatcher authenticates (`password + TOTP`), verifies report (`VERIFIED`, `HIGH`), checks `GET /dm/incidents/{id}/team-recommendations` (`requires_confirmation: true`).
  3. Dispatcher creates dispatch (`REQUESTED`), atomically reserving the recommended `TEAM` resource.
  4. Field responder signs in (`password + TOTP`), reads `/field/assignments`, calls `/acknowledgement`, logs `EN_ROUTE` and `ON_SCENE` progress, and submits `/completion` with evacuation count/summary.
  5. Dispatcher marks incident `RESOLVED` and closes (`CLOSED`) with closure rationale.
  6. Citizen views `GET /me/incidents/{id}` timeline; operator runs `python -m app.cli verify-audit`.
- **Expected System Response:**
  - Resource transitions cleanly back to `AVAILABLE` upon dispatch completion without closing the incident prematurely.
  - Citizen timeline reflects ordered stages: `SUBMITTED → VERIFIED → DISPATCHED → RESOLVED → CLOSED`.
  - Append-only `audit_logs` hash chain passes `verify-audit` with intact cryptographic hashes.
- **Postconditions & Evidence:** Verified end to end by `scripts/scenario_run.py` (`--runs 3`) and `backend/tests/test_scenario_dispatch_field_flow.py`.

### AT-04: Two-Way Citizen–Dispatcher Information Request & Location Reply

- **Use Cases / Requirements:** `UC-04`, `UC-09` | `NU-FR-11`, `NU-FR-12`, `DM-FR-03`
- **Preconditions:** Submitted incident awaiting dispatcher decision; citizen authenticated on `/my-reports`.
- **Test Steps & Inputs:**
  1. Dispatcher requests information (`POST /dm/incidents/{id}/information-requests`) with specific prompt.
  2. Citizen observes status `NEEDS_INFORMATION` and prompt question, enters corrected Gujarat coordinates + clarification reply (`>= 3` chars), and submits via BFF.
  3. Simulate an upstream backend refusal during submission and verify UI behaviour.
  4. Attempt sending a second information reply once status has transitioned back out of `NEEDS_INFORMATION`.
- **Expected System Response:**
  - Valid reply moves incident cleanly back into verification queue for fresh DM review and persists across page reload.
  - Simulated refusal renders inline error text without clearing user input; follow-up reply after status exit is refused (`409`).
- **Postconditions & Evidence:** Verified by `frontend/e2e/citizen-information-reply.spec.ts` and `backend/tests/test_citizen_incidents.py`.

### AT-05: Citizen Report Withdrawal Request & Post-Dispatch Lock

- **Use Cases / Requirements:** `UC-05` | `NU-FR-12`, `CR-58`
- **Preconditions:** Citizen owns one `SUBMITTED` incident and one `DISPATCHED` incident; another unrelated citizen account exists.
- **Test Steps & Inputs:**
  1. Citizen submits a withdrawal request (`POST /me/incidents/{id}/withdrawal-requests`) on the `SUBMITTED` report with reason.
  2. Dispatcher queries the DM incident list filtering by withdrawal-requested flags.
  3. Original citizen attempts withdrawal on the `DISPATCHED` report; second citizen attempts withdrawal on the first citizen's report.
- **Expected System Response:**
  - Step 1 logs the withdrawal request and audit entry without changing incident status directly (human dispatcher decides).
  - Dispatchers filter and see the pending withdrawal flag; invalid non-boolean filters return `422`.
  - Both post-dispatch and cross-citizen attempts are strictly refused (`409` / `404`).
- **Postconditions & Evidence:** Verified by `backend/tests/test_citizen_account.py`.

### AT-06: Evidence Photo Upload, EXIF Scrubbing & Moderator Quarantine

- **Use Cases / Requirements:** `UC-02`, `UC-18` | `NU-FR-05`, `DM-FR-18`, `NU-NFR-13`, `DM-NFR-14`
- **Preconditions:** Citizen `SUBMITTED` incident; DM staff member holding `MODERATOR` permission; regular DM dispatcher without `MODERATOR`.
- **Test Steps & Inputs:**
  1. Citizen uploads a valid JPEG containing embedded GPS EXIF tags via `POST /me/incidents/{id}/attachments`.
  2. Regular dispatcher attempts to open the raw unapproved attachment before moderation; citizen calls `/dm/incidents/{id}/attachments/{att_id}`.
  3. Moderator opens photo from `/dm/moderation/queue` and transitions one photo to `APPROVED` and a second photo to `QUARANTINED`.
  4. Dispatcher fetches the approved photo; citizen deletes an unverified attachment.
- **Expected System Response:**
  - EXIF metadata is stripped before saving to `evidence_blobs`; unapproved/quarantined photos and citizen requests to DM routes are refused (`403`/`404`).
  - Only `APPROVED` attachments open for dispatchers, and all moderator/dispatcher accesses are audited; owner removal deletes the file cleanly.
- **Postconditions & Evidence:** Verified by `backend/tests/test_citizen_attachments.py` and `backend/tests/test_content_aid.py`.

### AT-07: Multilingual Citizen Portal (`EN / HI / GU`) & Keyboard Accessibility

- **Use Cases / Requirements:** `UC-01`, `UC-07` | `NU-FR-17`, `NU-NFR-01`, `NU-NFR-02`, `NU-NFR-06`
- **Preconditions:** Next.js 16 production build served via `next start` / standalone BFF on desktop (`1280px`) and mobile (`375px`) viewports.
- **Test Steps & Inputs:**
  1. Open portal with keyboard only (`Tab`, `Arrow` keys, `Enter`, `Escape`): complete radio-group selection on `/report` and information reply on `/my-reports`.
  2. Open `LanguageSelector`, search by native script name for **Gujarati (`ગુજરાતી`)**, select it, navigate across pages, and refresh browser.
  3. Test invalid search query ("no match") announcement and `Escape` dismissal, plus touch selection at `375px` width across `/how-to`, `/about`, `/safety`, `/login`, `/signup`, `/forgot-password`.
- **Expected System Response:**
  - Radio groups occupy a single tab stop with arrow navigation; zero horizontal scrollbar overflow occurs at `375px` or `1280px`.
  - Chosen language persists across routes and page reload while API enum keys (`cyclone`, `industrial_fire`, `urban_flooding`) stay intact; screen-reader announcements fire properly.
- **Postconditions & Evidence:** Verified by `frontend/e2e/keyboard-citizen.spec.ts`, `frontend/e2e/language-selector.spec.ts`, `frontend/e2e/navigation-consistency.spec.ts`, and `frontend/e2e/scroll-layout.spec.ts`.

### AT-08: Citizen Profile Updates, Password Rotation & Account Deletion

- **Use Cases / Requirements:** `UC-01` | `NU-FR-02`, `NU-FR-14`, `NU-NFR-15`
- **Preconditions:** Authenticated citizen with two reports (initially one open) and two active session tokens.
- **Test Steps & Inputs:**
  1. Patch `/me/profile` changing name/phone alongside attempted `email`/`role` override and `in_app_alerts: false`.
  2. Change password via `POST /me/password`, then call an API route with the old bearer token vs. new login token.
  3. Call `POST /me/account/deletion` while open report exists, then close/resolve all reports and delete using wrong password vs. valid current password.
- **Expected System Response:**
  - Permitted profile fields update while `email`, `role`, and `in_app_alerts=true` stay locked; email alert copy fires strictly post-commit (dropped if DB rolls back).
  - Password change invalidates old sessions immediately.
  - Account deletion refuses while open reports remain or password fails; valid deletion scrubs citizen PII and terminates access permanently.
- **Postconditions & Evidence:** Verified by `backend/tests/test_citizen_account.py`.

### AT-09: Staff MFA Sign-In, Brute-Force Lockout & Refresh-Token Family Security

- **Use Cases / Requirements:** `UC-08` | `DM-FR-01`, `AM-FR-01`, `AM-FR-16`, `FT-FR-01`
- **Preconditions:** Active `DISASTER_MGMT` staff user with TOTP MFA; active citizen user; idle/absolute expiration windows configured per role.
- **Test Steps & Inputs:**
  1. Sign in as staff (`password + TOTP`), receiving access + rotating refresh token (`mfa_verified: true`).
  2. Refresh within idle/absolute limits (`POST /auth/refresh`), test concurrent refresh inside grace window, then replay the superseded old refresh token outside grace window.
  3. Trigger 5 consecutive failed logins on an account, then try logging in with the *correct* password and refreshing the session while locked.
  4. Sign out (`POST /auth/logout`) and test remaining bearer/refresh tokens.
- **Expected System Response:**
  - Valid refresh rotates token while retaining `mfa_verified` and role expiry caps; post-grace reuse answers `REFRESH_TOKEN_REUSED`, **revokes the entire token family**, and writes a security audit record.
  - Locked account refuses even correct password with generic `401 INVALID_CREDENTIALS` and blocks refresh until lock expires.
  - Logout invalidates refresh family and existing tokens immediately.
- **Postconditions & Evidence:** Verified by `backend/tests/test_auth.py` and `backend/tests/test_refresh_tokens.py`.

### AT-10: Staff Invitations, Password Reset & Google Citizen Exclusion

- **Use Cases / Requirements:** `UC-01`, `UC-21` | `NU-FR-01`, `AM-FR-15`
- **Preconditions:** Active `DISASTER_MGMT` `SUPERVISOR` (holding `DISPATCH`, `MODERATOR`, lacking `CLOSURE`) and an `AVAILABLE` team resource `T1`.
- **Test Steps & Inputs:**
  1. Attempt inviting `NORMAL_USER` or granting `CLOSURE` (unheld by inviter) or omitting team for `FIELD_TEAM`.
  2. Invite valid `FIELD_TEAM` user bound to `T1`; test `/auth/invitations/resend` and revoking another pending invitation.
  3. Invitee visits `/setup-account` via BFF, submits strong password + TOTP code from authenticator setup, then calls `GET /field/assignments`.
  4. Verify Google OAuth sign-in allows a citizen email (`NORMAL_USER`) while refusing and auditing a staff email (`GOOGLE_STAFF_NOT_ALLOWED`).
- **Expected System Response:**
  - Citizen/escalation/unlinked-team invites are refused (`CANNOT_INVITE_CITIZEN`, `PRIVILEGE_ESCALATION`, `422 TEAM_REQUIRED`).
  - Completed `FIELD_TEAM` invitee gains active MFA access linked to `T1`; wrong TOTP leaves invite inactive.
  - Citizen reset links enforce generic email response and work strictly through Next.js BFF without exposing port `8000` (`reset-password.spec.ts`).
- **Postconditions & Evidence:** Verified by `backend/tests/test_invitations_and_reset.py`, `backend/tests/test_google_auth.py`, and `frontend/e2e/reset-password.spec.ts`.

### AT-11: Dispatcher Verification, Optimistic Concurrency & Duplicate Merging

- **Use Cases / Requirements:** `UC-09`, `UC-11` | `DM-FR-02`, `DM-FR-03`, `DM-FR-04`, `DM-FR-06`, `DM-NFR-11`
- **Preconditions:** Two similar `SUBMITTED` flooding incidents at version `v=1`; two concurrent DM tabs/clients.
- **Test Steps & Inputs:**
  1. Client A and Client B both read Incident 1 (`version=1`); Client A verifies it (`VERIFIED`, `priority: HIGH`, `version=1` → updates to `version=2`).
  2. Client B attempts verifying or changing priority with stale `version=1`.
  3. Dispatcher queries `GET /dm/incidents/1/duplicates`, links/merges or dismisses candidate Incident 2 with rationale.
- **Expected System Response:**
  - Client A succeeds (`200`); Client B is blocked with `409 VERSION_CONFLICT` including the updated current version (`2`), preventing lost updates.
  - Duplicate candidates return `rules+text` similarity reasoning cleanly; human decision updates linkage and writes audit record without automatic merging.
- **Postconditions & Evidence:** Verified by `backend/tests/test_incidents.py`, `backend/tests/test_dm_incidents_branches.py`, and `backend/tests/test_duplicate_similarity.py`.

### AT-12: Incident Closure Dependency Guards, Override & Reopen Workflow

- **Use Cases / Requirements:** `UC-09`, `UC-15` | `DM-FR-15`, `DM-FR-25`, `EH-23`
- **Preconditions:** `VERIFIED` incident with one active (`DISPATCHED`) dispatch; DM user holding `CLOSURE` vs. regular DM operator without `CLOSURE`.
- **Test Steps & Inputs:**
  1. Regular DM operator attempts `POST /dm/incidents/{id}/closure`.
  2. `CLOSURE` staff appends internal handover note (`1`–`1000` chars) and tries closing without resolving open dispatch or giving override rationale.
  3. Complete dispatch (or supply override rationale), close incident (`CLOSED`), verify `priority`/verify edits fail (`INCIDENT_CLOSED`), then call `/reopen` with rationale.
- **Expected System Response:**
  - Missing `CLOSURE` → `403 PERMISSION_REQUIRED`; open dispatch without override → `409 OPEN_DEPENDENCIES`.
  - Valid closure records closure reason + optional public summary; `/reopen` restores incident workflow and writes append-only audit entry while keeping internal notes private.
- **Postconditions & Evidence:** Verified by `backend/tests/test_incidents.py`, `backend/tests/test_incident_lifecycle.py`, and `backend/tests/test_incident_notes.py`.

### AT-13: Advisory AI Triage Guardrails & Human Decision Isolation

- **Use Cases / Requirements:** `UC-10` | `DM-FR-05`, `DM-FR-14`, `DM-FR-28`, `DM-NFR-09`, `DM-NFR-10`
- **Preconditions:** `SUBMITTED` incident containing phone/email in description; configured/mocked `/triage` AI worker + photo classifier paths.
- **Test Steps & Inputs:**
  1. Trigger triage (`POST /dm/incidents/{id}/triage`) including simulated prompt-injection text and confirm payload outbound to AI worker.
  2. Record a `MODIFIED` dispatcher decision updating scenario/priority with matching incident `version`, then attempt recording a second decision on the same recommendation.
  3. Test disabled photo analysis (`POST /dm/incidents/{id}/photo-analyse` without `AI_IMAGE_SERVICE_URL`) and `/triage` when AI service is down.
- **Expected System Response:**
  - Outbound payload strips email/phone PII; AI `OUT_OF_SCOPE` / `LOW_CONFIDENCE` suggestions are labelled advisory and never modify incident status automatically.
  - First decision updates incident scenario/priority atomically and writes history (`ALREADY_DECIDED` on retry).
  - Unreachable triage or photo classifier degrades cleanly to `503 AI_UNAVAILABLE` / `503 AI_PHOTO_UNAVAILABLE` while manual DM workflow continues.
- **Postconditions & Evidence:** Verified by `backend/tests/test_ai.py`, `backend/tests/test_ai_gate.py`, `backend/tests/test_dm_ai_branches.py`, and `backend/tests/test_photo_analyse.py`.

### AT-14: Asynchronous `fusion-v2` Classification Queue, Sweep & DM Review Card

- **Use Cases / Requirements:** `UC-27` | `DM-FR-29`, `DM-NFR-09`, `DM-NFR-10`
- **Preconditions:** Incident with text and photo evidence; `CLASSIFIER_MODE` set `shadow`/`live` (plus negative test with `off`).
- **Test Steps & Inputs:**
  1. Citizen submits report and uploads photo; observe background `incident_classifications` job deduplicated by SHA-256 input hash (`PHOTO_ADDED` trigger).
  2. Simulate one classifier service outage (only partial answer -> `DEGRADED`) vs. full agreement (`COMPLETED` with `0.45` image / `0.35` text / `0.20` citizen fusion weights).
  3. Simulate stuck `RUNNING` job past claim window and call `POST /internal/classification/sweep` with valid internal token vs. bad token.
  4. Dispatcher calls `GET /dm/incidents/{id}/classification`; citizen/field calls same route.
- **Expected System Response:**
  - Queueing errors stay contained inside savepoints and never fail citizen report submission; `CLASSIFIER_MODE=off` skips queueing cleanly.
  - Stale sweep resets expired claims up to retry cap; unauthorized sweep returns `401`/`403`.
  - Dispatcher views ordered version history with human-review flags (`LOW_CONFIDENCE`, `LOW_MARGIN`, `CONFLICT`) while incident fields remain unchanged; citizen/field receive `403`.
- **Postconditions & Evidence:** Verified by `backend/tests/test_classification_fusion.py`, `backend/tests/test_classification_worker.py`, `backend/tests/test_classification_triggers.py`, and `backend/tests/test_ai.py`.

### AT-15: Concurrent Dispatch Resource Reservation & Overdue Auto-Escalation

- **Use Cases / Requirements:** `UC-12`, `UC-24`, `UC-25` | `DM-FR-08`, `DM-FR-09`, `DM-FR-22`, `DM-NFR-11`, `DM-NFR-13`
- **Preconditions:** `VERIFIED` incidents; `AVAILABLE` resource with `available_qty = 1`; multiple supervisor accounts.
- **Test Steps & Inputs:**
  1. Query ranked recommendations (`GET /dm/incidents/{id}/team-recommendations`), verify unavailable teams are excluded and no dispatch is created.
  2. Fire 4 concurrent `POST /dm/incidents/{id}/dispatches` requests all requesting `quantity: 1` of the same resource.
  3. Age a `REQUESTED` dispatch past `DISPATCH_ACK_TIMEOUT_MINUTES` (`15` min) and execute `escalate_overdue()`.
  4. Dispatcher records manual agency coordination message and status event (`MESSAGE_QUEUED` → `MESSAGE_ACKNOWLEDGED`).
- **Expected System Response:**
  - Under `SELECT ... FOR UPDATE`, **1 request succeeds (`201`)** and **3 fail (`409 RESOURCE_CONFLICT`)** with zero negative availability.
  - Overdue `REQUESTED` dispatch emits `DISPATCH_ESCALATED` audit entry and notifies each supervisor once while staying `REQUESTED` until acknowledged or rejected.
- **Postconditions & Evidence:** Verified by `backend/tests/test_dispatch.py`, `backend/tests/test_resources.py`, `backend/tests/test_team_recommendations.py`, and `backend/tests/test_dm_dispatches_branches.py`.

### AT-16: Field Responder Team Isolation, Backup Requests & Opt-In Position

- **Use Cases / Requirements:** `UC-13`, `UC-19`, `UC-20`, `UC-26`, `UC-28` | `DM-FR-23`, `FT-FR-01`–`FT-FR-06`
- **Preconditions:** Active dispatch `D1` for Team A; Team B active on separate or shared dispatch; dispatcher with `DISPATCH` permission.
- **Test Steps & Inputs:**
  1. Team A responder files `POST /field/dispatches/{D1}/team-requests` for capability `MEDICAL`; submits duplicate open `MEDICAL` request; Team B files `MEDICAL` on shared dispatch and probes `GET /field/dispatches/{D1}/assignments` / `backup` visibility.
  2. Dispatcher approves Team A's request (`APPROVE` creates prefilled dispatch draft only) or declines (`DECLINE` requires rationale).
  3. Team A responder sends `POST /field/location` inside Gujarat (`ON_SCENE`), then attempts from outside Gujarat (`Jaipur`), and again after dispatch `COMPLETED`.
- **Expected System Response:**
  - Team A cannot duplicate open `MEDICAL` (`409`), while Team B's separate request neither sees nor blocks Team A; cross-team dispatch access answers **`404 NOT_FOUND`**.
  - Valid active Gujarat GPS updates team position + timestamp on dispatcher's live map without bumping resource version; off-duty (`409 NO_ACTIVE_DISPATCH`) and outside Gujarat (`422 OUTSIDE_GUJARAT`) are refused, while completed backup decision remains visible to Team A.
- **Postconditions & Evidence:** Verified by `backend/tests/test_field_routes.py`, `backend/tests/test_field_team_requests.py`, `backend/tests/test_field_location.py`, and `backend/tests/test_ai_gate.py`.

### AT-17: External CAP/Social Ingestion, Signal Clustering & Human Promotion

- **Use Cases / Requirements:** `UC-14`, `UC-23` | `DM-FR-21`, `DM-FR-27`, `DM-FR-30`, `DM-NFR-08`
- **Preconditions:** NDMA SACHET CAP XML payload & social feed/replay signals containing encoded HTML / invisible Unicode chars; DM staff with `PUBLISHER`/`SUPERVISOR` vs. `DISPATCH`.
- **Test Steps & Inputs:**
  1. Run `/dm/ingestion/poll` (and verify concurrent second poll lock skips gracefully), checking `ingest_runs`, `is_fallback` flags, and adversarial sanitisation.
  2. Call `GET /dm/signals/related` to inspect spatially/temporally clustered pending signals and reasoning.
  3. Attempt promotion by citizen/non-publisher, promoting an unlocated signal (`NO_LOCATION`), and valid promotion by `PUBLISHER` (`POST /dm/signals/{id}/promote`).
  4. `SUPERVISOR` dismisses/deletes a noisy social signal with rationale while failing attempt to delete an official CAP alert.
- **Expected System Response:**
  - Promoted signal creates `SUBMITTED` incident atomically (unavailable on public map until verified) and marks `PROMOTED`; duplicate promotion answers `SIGNAL_NOT_PENDING`.
  - Adversarial invisible chars stripped cleanly; deleted social signal retains tombstone preventing duplicate re-ingest and audits rationale.
- **Postconditions & Evidence:** Verified by `backend/tests/test_ingest.py`, `backend/tests/test_sachet_adapter.py`, `backend/tests/test_signals.py`, `backend/tests/test_signal_matching.py`, `backend/tests/test_dm_signals_branches.py`, and `backend/tests/test_ingestion_adversarial.py`.

### AT-18: Donation Checkout, HMAC Webhook Verification, Receipts & Endings

- **Use Cases / Requirements:** `UC-06` | `NU-FR-06`, `NU-FR-09`, `DM-FR-12`, `DM-FR-16`, `AM-FR-10`, `NU-NFR-07`, `NU-NFR-08`, `NU-NFR-10`
- **Preconditions:** Active campaign; mock sandbox gateway (`APP_ENV=development`/`staging`) and Razorpay test-mode adapter.
- **Test Steps & Inputs:**
  1. Guest and citizen donors initiate `POST /donations` with `Idempotency-Key`; verify guest PII stays separate from `users`.
  2. Test invalid HMAC signature on `/verify`, mismatched amount webhook, and valid Razorpay webhook arriving before client `/verify`, followed by replayed duplicate webhook.
  3. Trigger donor cancel (`POST /donations/{id}/cancel`), `payment.failed` webhook, and `30`-min unpaid expiry sweep.
  4. Render receipt view and donation failure state cards in Playwright (`/donate`, `/my-donations`).
- **Expected System Response:**
  - Tampered/wrong-amount callbacks stay `PENDING` (`400 INVALID_SIGNATURE` / `AMOUNT_MISMATCH`); valid confirm issues printable receipt and ignores duplicate webhook events (`200 DUPLICATE_EVENT`).
  - Cancel, decline, and timeout settle explicitly on the server (`ABANDONED`, `GATEWAY_DECLINED`, `EXPIRED`) with clear donor explanations and DM failure breakdown counts.
- **Postconditions & Evidence:** Verified by `backend/tests/test_donations.py`, `backend/tests/test_donation_endings.py`, `backend/tests/test_razorpay_gateway.py`, and `frontend/e2e/donation-receipts.spec.ts`.

### AT-19: Shelters, Versioned Safety Content, Public Updates & Physical Aid Allocation

- **Use Cases / Requirements:** `UC-16`, `UC-17` | `NU-FR-08`, `DM-FR-11`, `DM-FR-13`, `DM-FR-17`, `DM-FR-19`, `DM-FR-24`
- **Preconditions:** DM staff holding `PUBLISHER` and `DISPATCH` permissions; incident in `VERIFIED` state.
- **Test Steps & Inputs:**
  1. Create shelters (`OPERATIONAL`, `FULL`, `CLOSED` + out-of-bounds `occupancy > capacity`) and query `/public/shelters`.
  2. Author safety content & public update drafts (`DRAFT → APPROVED → PUBLISHED → SUPERSEDED`) and query `/safety` & `/public/updates`.
  3. Create operational aid need (`DM-FR-19`), verify submitted aid item, allocate incompatible vs. compatible aid, mark one delivery `DELIVERED` and another `FAILED`.
- **Expected System Response:**
  - `FULL` shelter displays on public map while `CLOSED` disappears; invalid occupancy returns `422`.
  - Unapproved drafts stay invisible publicly; superseded versions retire automatically upon new `PUBLISHED` item.
  - `FAILED` delivery returns aid quantity cleanly back into the allocatable pool with full audit history.
- **Postconditions & Evidence:** Verified by `backend/tests/test_shelters.py`, `backend/tests/test_content_aid.py`, `backend/tests/test_dm_content_router.py`, and `backend/tests/test_dm_aid_router.py`.

### AT-20: Administrator Governance, Role Isolation & Audit Chain Integrity

- **Use Cases / Requirements:** `UC-21`, `UC-22` | `AM-FR-02`, `AM-FR-04`, `AM-FR-05`, `AM-FR-07`, `DM-NFR-05`, `AM-NFR-06`, `AM-NFR-09`
- **Preconditions:** Two `APP_MGMT` accounts (`A1` signed in with TOTP MFA, `A2` backup admin); `NORMAL_USER` and `DISASTER_MGMT` staff accounts; `audit_logs` records populated across prior flows.
- **Test Steps & Inputs:**
  1. `A1` opens `/admin/accounts`, tests filters (`role`, `status`, literal `_`/`%` search), updates staff permissions, disables another staff user, and triggers sign-out-everywhere.
  2. `A1` attempts disabling self (`A1`), disabling last remaining admin (after disabling `A2`), viewing citizens in `/admin/accounts`, or calling `/dm/*`, `/field/*`, `/me/*`, `/incidents`.
  3. `A1` verifies audit hash chain via `POST /api/v1/admin/audit/verify` and checks PostgreSQL immutability trigger refusal on direct `UPDATE`/`DELETE`.
- **Expected System Response:**
  - `A1` receives `CANNOT_DISABLE_SELF`, `LAST_ADMIN`, citizen exclusion (`NOT_FOUND`), and `403` on every operational route across the platform.
  - Disabled account's active sessions fail immediately; `/admin/audit/verify` confirms cryptographic integrity and SQL triggers block tampering cleanly.
- **Postconditions & Evidence:** Verified by `backend/tests/test_admin_accounts.py`, `backend/tests/test_admin_audit.py`, `backend/tests/test_rbac_matrix.py`, and `backend/tests/test_auth.py`.

---

## 4. Requirement Traceability Matrix

| Requirement ID | Requirement Scope | Black-Box Case ID(s) | Acceptance Case ID(s) |
|---|---|---|---|
| **NU-FR-01, 02** | Citizen signup, Google OAuth, password reset, profile, password rotation | BB-01, BB-02, BB-05, BB-07, BB-21 | AT-08, AT-10 |
| **NU-FR-03, 04, 13** | Incident submission, 3-scenario enum, Gujarat geofence, `Idempotency-Key` | BB-15, BB-16, BB-17 | AT-01, AT-03 |
| **NU-FR-05** | Evidence photo upload, magic bytes, EXIF strip, `5 × 5 MB` limits | BB-18, BB-19, BB-28 | AT-06 |
| **NU-FR-06, 07, 11, 12, 14** | Timeline, notifications, info reply, withdrawal, self-service account deletion | BB-20, BB-21 | AT-04, AT-05, AT-08 |
| **NU-FR-08, 16, 17** | Safety guidance, 4-decimal public map, `limit` bounds, `EN / HI / GU` UI | BB-37, BB-38, BB-40 | AT-02, AT-07, AT-19 |
| **NU-FR-09** | Monetary donation orders, HMAC verification, webhooks, receipts & endings | BB-48, BB-49, BB-50 | AT-18 |
| **DM-FR-01** | Staff password + TOTP MFA sign-in, lockout | BB-03, BB-04, BB-08 | AT-09 |
| **DM-FR-02, 03, 04, 06, 15, 25** | Dashboard, verification/priority, duplicates, optimistic `version`, closure/reopen, notes | BB-22, BB-23, BB-24, BB-25, BB-26 | AT-03, AT-11, AT-12 |
| **DM-FR-05, 14, 28, 29, 30** | AI triage guardrails, analytics, photo analyse, `fusion-v2` queue, help-need tags | BB-46, BB-47 | AT-13, AT-14 |
| **DM-FR-07, 08, 09, 10, 20, 22, 23** | Live map, `FOR UPDATE` resource locks, dispatch transitions, escalation, agencies, recs, team decisions | BB-29, BB-30, BB-31, BB-32, BB-34, BB-36 | AT-03, AT-15, AT-16 |
| **DM-FR-11, 12, 13, 16, 17, 18, 19, 24, 26, 27** | Updates, donation oversight, aid needs/delivery, campaigns, safety guides, moderation, shelters, CSV exports, ingestion health | BB-27, BB-28, BB-39, BB-40, BB-41, BB-42, BB-43 | AT-06, AT-17, AT-18, AT-19 |
| **DM-FR-21** | Signal queue, related clustering, social deletion tombstones, promotion to incident | BB-43, BB-44, BB-45 | AT-17 |
| **FT-FR-01`–`FT-FR-06** | Field assignments (`404` stealth), ack/reject, progress, backup requests, completion, Gujarat live location | BB-03, BB-31, BB-33, BB-34, BB-35 | AT-03, AT-16 |
| **AM-FR-01, 02, 04, 05, 07, 10, 11, 15, 16** | Admin MFA, staff directory/enable/disable, system health, audit hash verify, BFF/API security, payment logs, rate limits, invites, rotating sessions | BB-06, BB-08, BB-09, BB-10, BB-11, BB-12, BB-13, BB-14, BB-49 | AT-09, AT-10, AT-20 |
| **Key NFRs** (`NU/DM/AM-NFR`) | PII privacy (`4`-decimal public coords), accessibility/overflow, concurrency integrity, HMAC payment safety, audit immutability, fallback resilience | BB-04, BB-12, BB-13, BB-14, BB-19, BB-23, BB-27, BB-29, BB-37, BB-46, BB-49, BB-50 | AT-02, AT-03, AT-06, AT-07, AT-11, AT-13, AT-15, AT-18, AT-20 |

---

## 5. Verified Execution Log Summary

A standalone reproducible verification run recorded in [`results/system-testing-result.md`](results/system-testing-result.md) executed the automated system, black-box, acceptance, and RBAC suites against a local Docker PostGIS `16-3.4` database (`REQUIRE_DB_TESTS=1`):

| Suite | Tests | Result | Runtime / Scope |
|---|---:|---|---|
| `backend/tests/test_system_blackbox_acceptance.py` | 7 | **7 passed, 0 failed** | `4` non-DB equivalence/BVA + `401` checks; `3` DB-backed MFA, advisory AI, stealth-isolation tests (`ruff check` clean) |
| `backend/tests/test_scenario_dispatch_field_flow.py` | 3 | **3 passed, 0 failed** | End-to-end `cyclone`, `industrial_fire`, `urban_flooding` dispatch-to-field lifecycle flows |
| `backend/tests/test_rbac_matrix.py` | 381 | **381 passed, 0 failed** | Every registered `/api/v1/*` route verified for auth, role, MFA, and permission denial |
| **Combined PostGIS System Run** | **391** | **391 passed, 0 failed, 0 skipped** | **39.78 s** (`387` DB-backed + `4` non-DB tests); `7/7` scenario & black-box assertions + `381/381` RBAC guards |
