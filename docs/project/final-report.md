# ResQ — Final Project Report

**ResQ** (Disaster Response Coordination Hub; codebase identifier `DRCH`) is a role-based disaster response web platform built by **Group 30** for IT314 Software Engineering at DA-IICT. ResQ connects citizen incident reporting, official alert and social-signal ingestion, advisory AI triage and multimodal classification, dispatcher verification, atomic resource and field-team dispatch, and a privacy-preserving public awareness map for **Gujarat**.

- **Live Web Application:** https://it-314-software-project.vercel.app/
- **Backend Health Endpoint:** `https://it314-software-project-backend1.onrender.com/api/v1/health`
- **Source Repository:** https://github.com/Siddhcreator-1706/IT314_Software_Project
- **Submission Suite:** [Submission Index](../submission/README.md)

---

## 1. Objectives & Scope Boundaries

ResQ addresses control-room fragmentation during emergencies while keeping scope verifiable and strictly safe against automated mistakes or reporter PII leaks:

1. **Unified Citizen & Hazard Intake:** Enable citizens to submit idempotent, Gujarat-geofenced incident reports (with metadata-stripped photo evidence and multilingual EN/HI/GU screens) alongside ingested NDMA `SACHET` alerts and social/news signals.
2. **Human-in-the-Loop AI:** Provide severity/priority hints, duplicate candidate scoring, help-need tags, and multimodal (`fusion-v2`) report classifications strictly in separate advisory tables—every verification, dispatch, escalation, and closure decision is made and logged by a human.
3. **Strict Role Separation & Privacy:** Separate **Public Visitor**, **Citizen (`NORMAL_USER`)**, **Disaster Management Staff (`DISASTER_MGMT`)**, **Field Responder (`FIELD_TEAM`)**, and **Administrator (`APP_MGMT`)** portals; omit all reporter PII and round public coordinates to `4` decimal places.
4. **Concurrency-Safe, Auditable Operations:** Prevent double-booking of response teams using database row locks (`SELECT ... FOR UPDATE`), protect accounts with Argon2id + TOTP MFA + rotating refresh tokens, keep sandbox donations transparent, and log critical transitions to a tamper-evident SHA-256 hash chain.

### Real vs. Simulated Boundary Matrix

| Platform Component | Operational Mode & Transparency Disclosure |
|---|---|
| Auth, TOTP MFA, RBAC, audit hash chain, Gujarat geofence, dispatch locks, field isolation | **Production-real** (Argon2id, encrypted TOTP secrets, PostGIS checks, PostgreSQL triggers) |
| NDMA SACHET CAP feed (`Gujarat`) | **Live feed** (`If-None-Match` HTTP caching); fallback rows explicitly marked `is_fallback` |
| Social signals (`Bluesky`, `Google News`, `social_replay.jsonl`) | Replay fixture labelled `replay`; live feed adapters gated by environment flags |
| Demo seed incidents | Marked `is_simulated = TRUE` and suppressed from public feeds outside development |
| Monetary donations & payments | **Sandbox mode** (`MockGateway` default; Razorpay test-mode Checkout & HMAC webhooks); no real money moves |
| Advisory AI (`triage`, `fusion-v2`, `analyze-needs`, `photo-analyse`) | Production `/triage` runs guarded rules baseline; `CLASSIFIER_MODE` & `AI_IMAGE_SERVICE_URL` off by default (`503` when disabled) |

---

## 2. Requirements & Product Backlog Summary

Across [Software Requirements Specification (Part A)](../submission/01-requirements-srs.md), [Detailed Specifications (Part B)](../submission/01b-detailed-requirement-specifications.md), [Use Cases](../submission/02-use-cases.md), and [User Stories and Product Backlog](../submission/03-user-stories-backlog.md):

| Artifact Category | Total | Done | Partial | Backlog | Reference |
|---|---:|---:|---:|---:|---|
| **Functional Requirements (FRs)** | **69** | 48 (70%) | 15 (22%) | 6 (8%) | [01-requirements-srs.md](../submission/01-requirements-srs.md) |
| **Non-Functional Requirements (NFRs)** | **47** | 28 (60%) | 16 (34%) | 3 (6%) | [01-requirements-srs.md](../submission/01-requirements-srs.md) |
| **User Stories (`18` Epics)** | **141** | 100 (71%) | 30 (21%) | 11 (8%) | [03-user-stories-backlog.md](../submission/03-user-stories-backlog.md) |

---

## 3. System Architecture & Data Design

ResQ uses a **three-tier layered architecture** with a **Next.js 16 Backend-for-Frontend (BFF)**:

1. **Presentation & BFF (`frontend/`):** Next.js 16 App Router (`React 19`, Leaflet maps, Tailwind CSS) serving public, citizen, dispatcher, field responder, and admin portals. Server proxy handlers (`/api/session`, `/api/citizen`, `/api/dm`, `/api/field`, `/api/admin`) hold tokens inside `httpOnly` cookies, enforce `Origin` CSRF validation, and never expose bearer tokens to browser JavaScript.
2. **Application Backend (`backend/`):** FastAPI modular layers (`app/routers/`, `app/services/`, `app/payments/`, `app/auth.py`, `app/audit.py`, `app/geo.py`, `app/uploads.py`, `app/ratelimit.py`) exposing REST contracts under `/api/v1` with standardized error envelopes `{ "error": { "code", "message", "details" } }` ([api_contracts.md](../architecture/api_contracts.md)).
3. **Database (`backend/db/`):** Neon PostgreSQL 16 + PostGIS managed by `22` forward-only SQL migrations (`01`–`22`), comprising **36 tables and 58 foreign keys** ([er-diagram.md](../architecture/er-diagram.md), validated by `scripts/generate_er_diagram.py --check`).
4. **Helper AI & ML Services (`ai-workers/`, `models/`):** Standalone FastAPI workers communicated with over HTTP timeouts so backend core operations continue cleanly when ML services sleep or fail.
5. **Cloud Hosting & CI/CD (`.github/workflows/`):** Vercel (`frontend`), Render (`backend` production + staging + `ai-workers`), GHCR container images, Neon (`PostGIS`), and GitHub Actions (`ci.yml`, `cd.yml`, `codeql.yml`, `ingest-cron.yml`, `release.yml`). See [ARCHITECTURE.md](../architecture/ARCHITECTURE.md), [env-variables.md](../architecture/env-variables.md), and [release-runbook.md](../operations/release-runbook.md).

---

## 4. Delivered Subsystems

### 4.1 Identity, Access Control & Administration

- Four fixed system roles (`NORMAL_USER`, `DISASTER_MGMT`, `FIELD_TEAM`, `APP_MGMT`) and five DM operational permissions (`PUBLISHER`, `MODERATOR`, `CLOSURE`, `DISPATCH`, `SUPERVISOR`) enforced against PostgreSQL on every request via `backend/app/auth.py`.
- Argon2id password hashing, RFC 6238 TOTP MFA (encrypted secrets) mandatory for `DISASTER_MGMT`, `FIELD_TEAM`, and `APP_MGMT`, account lockout after 5 failed attempts, Google OAuth 2.0 citizen sign-in, single-use staff invitations (`/auth/invitations`, `/setup-account`), and rotating refresh tokens (`services/sessions.py`) with per-role idle/absolute limits.
- Dedicated `/admin` console for staff directory filtering, enable/disable (`LAST_ADMIN`, `CANNOT_DISABLE_SELF` guards), force sign-out everywhere (`revoke_all`), system health, and tamper-evident `audit_logs` search and verification (`verify-audit`). Administrators hold zero operational access to `/dm`, `/field`, or `/me`.

### 4.2 Citizen Portal, Evidence Moderation & Public Awareness

- Mandatory `Idempotency-Key` on citizen incident submission (`POST /api/v1/incidents`), one-tap SOS shortcut using device GPS, server-side Gujarat polygon & district lookup (`geo.is_in_gujarat`, `geo.district_for`), and closed scenario enforcement (`cyclone`, `industrial_fire`, `urban_flooding`).
- Uploaded image evidence validated by magic bytes, stripped of EXIF metadata (`uploads.py`), capped at `5 × 5 MB` in `evidence_blobs`, and gated by DM `MODERATOR` review before staff/wider visibility.
- Reporter `/my-reports` timeline, withdrawal requests, DM information-request replies with map coordinate correction, account deletion (`POST /me/account/deletion`), and full English, Hindi, and Gujarati translations (`LanguageSelector`).
- Public `/public/*` portal displaying `VERIFIED`/`DISPATCHED`/`RESOLVED` non-simulated incidents rounded to `4` decimal places with zero PII, alongside NDMA alerts, operational/full shelters, safety guidance (`/safety`), and published updates. See [Citizen & Field Guide](../guides/frontend-citizen-field-guide.md) and [Dispatcher & Public Guide](../guides/frontend-dispatcher-public-guide.md).

### 4.3 Dispatch Engine, Recommendations & Field Operations

- Optimistic concurrency (`version`, `409 VERSION_CONFLICT`) on incident and resource mutations, verification requiring operational priority, incident closure dependency guards (`OPEN_DEPENDENCIES`), reopen support (`CLOSURE`), internal staff notes (`/notes`), and formula-safe CSV exports (`/export`).
- Unified atomic dispatch transition engine (`services/dispatch.py`: `REQUESTED → ACKNOWLEDGED → DISPATCHED (EN_ROUTE) → COMPLETED` plus `REJECTED`/`FAILED`), `SELECT ... FOR UPDATE` resource reservation locking (`services/resources.py`, `409 RESOURCE_CONFLICT`), and 60-second background escalation (`escalate_overdue()`) emitting `DISPATCH_ESCALATED` events after `DISPATCH_ACK_TIMEOUT_MINUTES`.
- Advisory spatial team recommendations ranking candidate `TEAM` resources by capability match weights and PostGIS `ST_Distance` proximity without auto-dispatching (`requires_confirmation: true`).
- Stealth cross-team isolation (`404` on other teams' dispatches), responder acknowledgement/rejection/progress (`EN_ROUTE`, `ON_SCENE`, `DELAYED`) and completion, team-scoped backup capability requests, and opt-in active-dispatch Gujarat position sharing (`POST /field/location`).

### 4.4 Ingestion, Signal Clustering & Advisory AI (`fusion-v2`)

- Multi-source ingestion (`services/ingest/*`, [ingestion-sources.md](../operations/ingestion-sources.md)) guarded by PostgreSQL advisory locks (`ingest_runs`), NDMA `SACHET` CAP XML parsing, replay fixture, optional Bluesky/Google News adapters, invisible-character XSS sanitisation, heuristic spatial/temporal signal matching ([signal-matching.md](../architecture/signal-matching.md)), and `PUBLISHER`/`SUPERVISOR` signal promotion (`POST /dm/signals/{id}/promote`).
- Advisory `/triage` service running a transparent rules baseline with PII scrubbing (`ai_provider.scrub_pii`) and output guardrails (`LOW_CONFIDENCE`, `UNSAFE_OUTPUT`, `UNAVAILABLE`), plus optional `LLM_ENABLED` second opinion behind prompt delimiters.
- Asynchronous multimodal `fusion-v2` report classification queue (`services/classification/`, `incident_classifications`, weights `0.45` image / `0.35` text / `0.20` citizen, exponential backoff retries, `SKIP LOCKED` worker, stale-job sweep, read-only UI card), advisory incident clustering (`GET /dm/incidents/clusters`, `IncidentClustersPanel`), and 5-language help-need tagging (`/analyze-needs`, surfaced with evidence terms, aid types, and team capabilities on `/dm/signals`).
- Measured ML subsystem performance and limits: `ConvNeXt-Tiny` image classifier achieved **`0.840` accuracy / `0.816` macro-F1** on `3,195` test images (disabled in production via unset `AI_IMAGE_SERVICE_URL` → `503`); 5-language help-need tagger reached `0.79` blind micro-F1 (`0.973` micro-F1 on Gujarat check set); the 3-scenario text dataset remains unfrozen at `200` draft rows (below target `0.75` macro-F1), keeping production `/triage` on deterministic rules. See [Evaluation Report](../ai/evaluation-report.md) and [Model Card](../ai/model-card.md).

### 4.5 Donations, Payment Gateway & Recovery Operations

- Extensible `PaymentGateway` supporting sandbox `MockGateway` (blocked in `APP_ENV=production`) and **Razorpay** test-mode Checkout orders (`POST /donations`), HMAC-SHA256 verification, replay-safe webhooks (`payment_webhook_events`, `DUPLICATE_EVENT`), and printable receipts ([payments.md](../guides/payments.md)).
- Server-enforced payment terminations (`ABANDONED`, `GATEWAY_DECLINED`, `30`-minute `EXPIRED`) audited cleanly with recovery if a valid late webhook arrives.
- Guarded `pg_dump` backup and restore utility (`scripts/db_backup.py`) restricting restores strictly to `_restore`/`_test` targets unless explicitly overridden.

---

## 5. Agile Sprint Execution Summary

Execution adapted cleanly into **Sprint 0 (Foundations)** plus **three 1-week build sprints** with **three stabilisation buffers (`B1`–`B3`)** ([04-sprint-details.md](../submission/04-sprint-details.md)):

| Phase | Core Focus & Key Deliverables | Stories Delivered |
|---|---|---:|
| **Sprint 0** | Requirements specification, `BCNF` schema & migrations, Docker, blocking CI/CD (`ci.yml`/`cd.yml`), Staff TOTP MFA, initial DM core APIs | 27 |
| **Sprint 1 & Buffer 1** | Citizen signup/reporting, Gujarat PostGIS geofence, dispatcher verification, public map, `/triage` skeleton, staging smoke gate, staff invitations | 17 |
| **Sprint 2 & Buffer 2** | Field Responder portal (`FIELD_TEAM`), `FOR UPDATE` dispatch locking, team ranking, SACHET CAP ingestion, Razorpay sandbox webhooks, `evidence_blobs` photos | 36 |
| **Sprint 3 & Buffer 3** | `/admin` console, rotating sessions, shelters & agencies, CSV exports, EN/HI/GU UI, `fusion-v2` queue, 5-language tags, opt-in team location, `mutmut`, k6/JMeter NFRs & submission package | 49 |

*(Plus `1` configuration story without a sprint and `11` remaining Backlog stories.)*

---

## 6. Verification, Quality Assurance & Performance Results

All automated test, static security, mutation, and load-test evidence is documented across the [Quality Test Suite Reference](../quality/testing.md):

| Verification Area | Tooling & Scope | Verified Quantitative Result | Report Link |
|---|---|---|---|
| **Unit & White-Box** | `pytest`, `coverage.py` (serial PostGIS container, migrations `01`–`22`) | **2,432 backend tests pass** (`95.96%` stmt / `89.15%` branch CI coverage run; `2,488` collected after PR #238/#248/#249 + local Windows PostGIS log `2,258` passed / `89%` combined); **642 AI tests pass** (`96.3%` / `93.3%`) | [unit-testing.md](../quality/unit-testing.md), [`results/`](../quality/results/unit-testing-result.md) |
| **System & Black-Box** | Equivalence partitions, boundaries, `smoke.py`, `scenario_run.py`, `test_system_blackbox_acceptance.py`, `test_rbac_matrix.py` | **50 black-box test cases** + **20 acceptance scenarios**; **`391/391` PostGIS system/RBAC run** (`7/7` black-box/acceptance + `3/3` scenarios + `381/381` RBAC) | [system-testing.md](../quality/system-testing.md), [`results/`](../quality/results/system-testing-result.md) |
| **GUI & Accessibility E2E** | Playwright Chromium (`next build` + standalone BFF) | **`39` Playwright tests across `13` specs** (`34/34` mocked-BFF UI log + `navbar-responsive-overlap.spec.ts` + `citizen-gujarati-dashboard.spec.ts` + `3` API scenario specs); WCAG keyboard flows, XSS popup & `375px`/`1024px`/`1280px` layout checks pass | [gui-testing.md](../quality/gui-testing.md), [`results/`](../quality/results/gui-testing-result.md) |
| **Mutation Testing** | `mutmut 3.8.1` on `15` security/financial/state modules | **84.7% mutation score** (**3,205 killed**, `1` timeout, `581` survived across `3,787` mutants; lifted from `64.2%`) | [mutation-testing.md](../quality/mutation-testing.md) |
| **Load & Performance** | `k6` (Docker `1 CPU / 512 MB`) & Apache JMeter `5.6.3` (live Render staging) | **k6:** 50-VU load `16.9 ms` public `p95` (`0%` err); 300-VU spike `p95` cut **95.3%** (`423.6 → 20.1 ms`); 10-min soak `10,721` reqs (`0%` err). **JMeter (`9,371` samples):** `0%` err in Smoke, Load (`499 ms`), Spike (`850 ms`), 15-min Endurance (`486 ms`), Volume (`521 ms`); `0.067%` (`1/1,500`) in 30-thread Stress | [load-test.md](../quality/load-test.md) |
| **Database Plans & Audit** | `scripts/explain_queries.py` (`50,021` incidents), `verify-audit` CLI | Public-map queries use index scans (`27.4`–`126.7 ms`), zero disk sorts; **`1,312` SHA-256 `audit_logs` rows cryptographically verified** | [non-functional-testing.md](../quality/non-functional-testing.md) |
| **Static & Security Review** | `Ruff`, `mypy`, `Bandit`, `Semgrep`, `pip-audit`, `npm audit`, `Trivy`, `Gitleaks`, `CodeQL`, `Radon` | `0` Trivy high/critical findings, `0` `npm audit` / `pip-audit` blockers in `backend`/`ai-workers`, average Radon complexity `A` (`3.95`); `6` Dependabot CVEs in `models/` tracked in `#208` | [static-testing.md](../quality/static-testing.md), [security-review.md](../quality/security-review.md) |

---

## 7. Team Contributions Summary

Full per-member git-verified engineering evidence appears in [Document 09: Team Contribution Report](../submission/09-contribution.md):

| Member | Engineering Role & Core Subsystem Ownership |
|---|---|
| **Siddh** *(Leader)* | System Architecture, CI/CD & Cloud Delivery, UI Redesign, Gujarat Geofencing & Ingestion Integration |
| **Zalak** | Authentication, Staff TOTP MFA, Citizen APIs, `/admin` Supervisor Console, Shelters, Agencies & LLM Safety |
| **Nisarg** | Field Responder Subsystem (`FIELD_TEAM`), `FOR UPDATE` Dispatch State Machine, Spatial Ranking & Docs Reconciliation |
| **Shlok** | DM Core APIs/Live Map, `Mock` + `Razorpay` Payment Gateway Lifecycle, DB Backup Tooling & Mermaid Diagrams |
| **Janvi** | Citizen & Field Frontends, Cross-Portal `UnifiedSiteHeader`, WCAG Keyboard/Responsive UX & Playwright E2E |
| **Tanishq** | `36`-Table BCNF Schema/Migrations, Public Map, Trilingual UX, Security/Concurrency Fixes, `mutmut`, k6 & JMeter NFRs |
| **Dhruv** | QA Infrastructure, Seed Reset Guardrails, Smoke & Cyclone Scenario Runners, Defect Tracking & UML Diagrams |
| **Rudra** | NDMA SACHET CAP & Social Ingestion, BERTweet `/analyze-text`, 5-Language `/analyze-needs` & Container Hardening |
| **Neeti** | Crisis NLP Evaluation, Rotating Refresh Sessions, Signal Clustering, `9` Coverage Suites (`89.15%` branch) & Docs Suite |
| **Dhruvil** | `ConvNeXt-Tiny`, Quantized `IndicBERT` ONNX & `MuRIL` Models, Hosted ML Endpoints & Async `fusion-v2` Pipeline |

---

## 8. Known Limitations, Open Gaps & Future Work

Detailed trace-level gaps and defect statuses are maintained in [Document 08: Requirements Not Implemented](../submission/08-requirements-not-implemented.md) and the [QA Defect List](../quality/defect-list.md):

- **Unimplemented Backlog Scope:** Citizen physical-aid pickup form (`NU-FR-10`), offline browser incident drafts (`NU-NFR-14`), SMS/push alerts (`AM-FR-09`), personal-data export (`NU-FR-14`), and admin runtime configuration UI (`AM-FR-03`, `AM-FR-14`).
- **ML Production Constraints:** The 3-scenario text dataset stays at `200` draft rows (production `/triage` runs deterministic rules), `AI_IMAGE_SERVICE_URL` remains disabled in production (`503`), and `DM-FR-30` help-need tags are surfaced on `/dm/signals` pending a blind native-speaker test set for Hindi and Gujarati.
- **Open Audit & Operational Items:** Open defects `D-19` (`X-Forwarded-For` proxy trust on direct backend calls), `D-28` (`DISPATCH` permission check granularity on resource reservation routes), `#208` (pinned framework versions in standalone `models/` Dockerfiles), remaining `~10.85%` uncovered backend branches, formal WCAG audit, staging Part-B restore drill, and formal backup retention policy (`CR-68`).
