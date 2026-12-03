# ResQ: Team Contribution Report

This document presents a comprehensive record of individual roles and engineering deliverables across the ResQ platform for final evaluation. Feature prototypes maintained separately on unmerged branches are noted explicitly.

---

## 1. Team & Defined Roles

| Student ID | Member | Defined Engineering Role | Primary Subsystem Ownership |
|---|---|---|---|
| 202401473 | **Siddh Shah** *(Leader)* | Tech Lead, Integration & Release Architect | System architecture, CI/CD cloud delivery, UI/brand redesign & frontend bug fixes, geofencing, alert ingestion & integration |
| TBD | **Zalak Thakkar** | Authentication, Citizen & Admin Architect | User authentication & TOTP MFA, citizen portal APIs/UI, supervisor admin console, shelters, LLM safety & release automation |
| TBD | **Nisarg** | Field Operations, Dispatch & Geo Lead | Field responder backend, concurrency-safe dispatch state machine, PostGIS spatial engine & recommendation ranking |
| TBD | **Shlok** | Disaster Management Core & Payments Engineer | Initial DM operational portal & API, dual-mode payment gateway (`Mock` + `Razorpay`), donation lifecycle, backups & state/activity modeling |
| TBD | **Janvi** | Citizen UX, Navigation & Accessibility Lead | Citizen & responder frontend interfaces, cross-portal persistent navigation, WCAG keyboard/contrast accessibility & UI/UX Figma design |
| TBD | **Tanishq** | Database Architect, Public UI & Performance QA Lead | Relational/PostGIS schema design, Gujarat public map & DM UI, security/concurrency hardening, mutation testing & load/NFR verification |
| 202401433 | **Dhruv** | Quality Assurance Lead & Scenario Test Engineer | End-to-end QA test infrastructure, automated smoke/hazard scenario runners, integration verification, defect management & UML diagrams |
| TBD | **Rudra** | Hazard Ingestion, Crisis NLP & Container Security | CAP & Bluesky/RSS ingestion pipelines, BERTweet/5-lang help-need analysis, text sanitisation & Docker security hardening |
| 202401423 | **Neeti** | AI Evaluation, Session Security & Docs Architect | Crisis NLP baseline evaluation, rotating refresh-token session security, multi-alarm signal clustering, test coverage expansion & formal documentation |
| TBD | **Dhruvil** | Computer Vision, Multilingual ML & Fusion Engineer | Disaster image & multilingual text classifiers (`ConvNeXt`, `IndicBERT`, `MuRIL`), hosted ML microservices & async multimodal fusion pipeline |

---

## 2. Detailed Member Contributions

### 2.1 Siddh *(Group Leader)* — Tech Lead, Integration & CI/CD Release Architect

**Role definition:** Led the overall system architecture, CI/CD pipelines, cross-team module integration, frontend UI unification, geofencing and alert ingestion systems, and core backend reliability across the project lifecycle.

- **UI Redesign, Frontend Architecture & UX Bug Fixes:**
  - Replaced early browser `localStorage` demo placeholders with live API-driven workflows, built the initial donation and citizen notification screens, added photo uploads with safe canvas rendering on the citizen dashboard, and replaced cluttered inline multilingual text with a searchable language selector.
  - Spearheaded the **Q-Radar ResQ UI overhaul**: introduced the official ResQ radar logo and favicon, standardized the navigation header, account menu, and light theme across all role portals; rebuilt base-map accessibility labels, stable view switching, and loading indicators; and redesigned the dispatch dialog with agency-type categorization and fallback guidance.
  - **Improved Accessibility & Fixed Critical Bugs:** Standardized header controls and touch targets, fixed responsive alignment across languages, preserved keyboard navigation, resolved scrolling and hydration bugs, and replaced browser alerts with inline errors; also removed duplicate dashboard controls, stopped SOS buttons from sending fake coordinates, fixed auth/OAuth proxy routing and role-based redirects, enforced report draft deduplication, and resolved payment error and broken link bugs.

- **Core Backend, Geofencing & Ingestion Architecture:**
  - Implemented strict **Gujarat PostGIS geofencing**, removed out-of-scope earthquake handling across ingestion and app layers, simplified backend startup and shutdown lifecycles, cleaned up unused database tables, views, and columns, and configured proper `503` service-unavailable responses so the system never leaks fallback demo data during database outages.
  - Strengthened backend reliability and security rules: scoped dispatch idempotency keys to specific incidents and payloads, enforced account lockout checks on active bearer tokens, required linked team assignments for field invitations, validated trimmed info-reply lengths, surfaced moderator evidence photos, fixed scenario SQL type casting, corrected agency-message dispatch columns, and preserved legacy team capabilities.

- **Cloud Infrastructure, Multi-Stage CI/CD & Integration Governance:**
  - Set up containerization (`Docker`/`Compose`) and hardened production deployment configurations across `Vercel` (frontend and preview tracking), `Render` (staging/production backends and ML services), and `Neon` (PostgreSQL/PostGIS).
  - Engineered a blocking CI Quality Gate (linting, PostGIS tests, secret/SAST/dependency/container security scans, and E2E checks) alongside a smoke-gated multi-stage CD pipeline featuring commit-pinned images, automated staging smoke tests before production promotion, cancellation of superseded runs, strict failure handling on skipped or unverified deployments, and standalone ML service builds with verified model checksums.
  - Managed cross-team code reviews and resolved integration conflicts across all modules; authored project documentation (overview, contributing guidelines, security policy, Code of Conduct, release/rollback runbooks, API contract updates, and agent workflow rules), built Playwright multi-scenario E2E test suites, added public alert popup checks, and regenerated ER schemas.

### 2.2 Zalak — Authentication, Citizen Portal & Administration Console Architect

**Role definition:** Owned user authentication and staff MFA, citizen reporting and privacy APIs/screens, the supervisor administration console, relief shelters and agencies, LLM prompt safety, and automated semantic release versioning.

- **Authentication, MFA & Identity Recovery:**
  - Built initial role-based login/signup, role dashboards, splash animations, staff TOTP MFA setup, DM workspace session routing, **Google OAuth 2.0** sign-in, forgot/reset password, email invitation onboarding, XML parsing safeguards (`defusedxml` fallback), and clear CLI error handling for invalid MFA encryption keys.
- **Citizen Portal, Privacy & Public Map Features:**
  - Delivered citizen report intake with mandatory `Idempotency-Key` enforcement, photo attachment upload and client management UIs, readable status timeline labels, dispatcher information-request replies (with interactive map pin selection and corrected coordinates), withdrawal requests, self-service account deletion, citizen account profile/password management, notification read-all controls, and email copies.
  - Built Gujarat-centred public map extent controls with national bounding limits (`INDIA_BOUNDS`), district/incident auto-zoom, zoom level `19` street detail, published safety advisories synced to public views, incident lifecycle reopening for resolved/rejected reports, and fixed report progress bars overstating closed outcomes.
- **Supervisor Console, LLM Hardening & Field Isolation:**
  - Built the **`/admin`** console: staff account directory, priority-attention alerts, single/bulk disable, re-enable and force-sign-out controls, permission and detail edits, active multi-device session counts, per-account audit trail views, CSV exports, system health status page, and CLI admin creation/MFA recovery commands.
  - Added the optional LLM second-opinion and incident-summary generator behind prompt-block delimiters blocking citizen report text injection; implemented wording-similarity duplicate scoring, internal dispatcher notes, shared-helper CSV exports, agency CRUD management, and relief shelter publishing/maintenance.
  - Scoped team backup requests privately to the filing field team with rate limits, enabled opt-in live team position sharing, and consolidated dispatcher notification fan-out into single SQL statements.
- **Release Automation, Security & Reporting:**
  - Fixed frontend React hook lint/security issues, incident-detail SQL construction bugs, and CI audit config; built PR-title semantic release automation; authored OpenAPI contract/role-leak and four-stage citizen lifecycle tests, changelog history, ER diagram generator, and assembled the final project report.

### 2.3 Nisarg — Field Operations, Dispatch & Geospatial Engine Lead

**Role definition:** Owned the Field Responder operational subsystem (`FIELD_TEAM`), concurrency-safe dispatch state machine, PostGIS spatial calculation and caching architecture, team-recommendation ranking, early auth security, and final submission reconciliation.

- **Early Auth Security, CI Fixes & Geospatial Caching:**
  - Fixed initial GIS map rendering, integrated FastAPI JWT authentication with startup high-entropy secret enforcement (`>= 32` chars), upgraded legacy passwords to PBKDF2-HMAC hashing with demo-account gating, hardened session endpoints against Base64/`ValueError` malformed inputs, added credential protection scripts, and fixed parallel backend CI gate jobs.
  - Engineered PostGIS geospatial utilities, public routers, Gujarat seed datasets, and a startup **PostGIS boundary RAM cache** accelerating spatial polygon lookups.
- **Field-Team Backend & Atomic Dispatch State Machine:**
  - Delivered the five-phase Field Responder backend: Pydantic schemas, responder authentication requiring an active unreleased assignment, and CLI responder provisioning.
  - Built unified atomic dispatch transitions using PostgreSQL row-level locking (`SELECT ... FOR UPDATE`) preventing double-booking (`409` conflict safeguards) with transactional audit logging.
  - Delivered the team-isolated Field Responder REST API (`404` stealth isolation across teams), guided acknowledgement/rejection/progress transitions, capability-targeted backup drafts, and explicit responder selection validation.
  - Implemented and tuned the spatial **team-recommendation engine** ranking capability matches and PostGIS `ST_Distance` proximity, validated with `EXPLAIN` query profiling.
- **Frontend Fixes, Ingestion Tests & Submission Reconciliation:**
  - Built role-based dashboard routing, fixed DM workspace scroll issues, styled frosted UI toast notifications, resolved TypeScript `apiFetch` type mismatches, and added SACHET CAP unit tests/fixtures.
  - Authored field/recommendation API contracts, contributed the dispatch/field report section, produced the initial team allocation document, and led full submission reconciliation across the SRS, use cases, backlog (`141` user stories / `18` epics), system design, planning report, and regenerated PlantUML diagrams.

### 2.4 Shlok — Disaster Management Core, Payments & Resilience Operations Engineer

**Role definition:** Owned the foundational Disaster Management operational backend and workspace map, the dual-mode donation and payment gateway lifecycle, database backup/restore scripts, synthetic multi-district demo scenarios, and activity/state architecture diagrams.

- **Disaster Management Core & Demo Scenarios:**
  - Built the initial Disaster Management backend API module, staff MFA authentication wiring, DM operational workspace interface, and live DM map layer.
  - Populated ~20 realistic multi-district Gujarat disaster incidents separated cleanly into optional demo datasets so baseline production deployments stay clean.
- **Payments & Donation Lifecycle Architecture:**
  - Designed the extensible `PaymentGateway` interface supporting both `MockGateway` sandbox mode and test-mode **Razorpay** Checkout/webhooks, removed secret fallbacks, added configuration settings, and implemented public campaigns & donation-order APIs with conflict-safe idempotency.
  - Delivered server-side donation expiration and cancellation endings (`30`-minute unpaid timeout), failure-reason breakdowns in DM campaign oversight, transparent sandbox disclaimers, and citizen donation receipt history views across donate and account pages.
- **Operations Scripts & Automated Verification:**
  - Implemented guarded database backup and restore utility scripts protecting live databases during dump/restore maintenance, plus the initial load-test benchmark script recording baseline public map `p95` latency (`633 ms`).
  - Wrote database-backed test suites covering campaigns, donation orders, error envelopes, failure breakdowns, timeouts, and sandbox flags alongside Playwright E2E receipt verification.
- **Documentation & Architecture Modeling:**
  - Documented payment gateway test-account behavior and sandbox limits, and authored comprehensive **Mermaid activity and state diagrams** covering incident response, auth/MFA, ingestion, multimodal classification jobs, donations, safety content moderation, and team backup requests.

### 2.5 Janvi — Citizen UX, Shared Navigation & Accessibility Lead

**Role definition:** Owned citizen and responder frontend interfaces, cross-portal unified navigation, WCAG keyboard and mobile accessibility compliance, payment failure user states, frontend dependency audits, and UI/UX Figma design documentation.

- **Citizen & Field Responder Frontends:**
  - Built the initial citizen dashboard, Leaflet CSS import and dependency locks, map styling, citizen auth proxy, report submission workflow, `/my-reports` timeline, and direct navbar links; cleaned duplicate guest-mode navbar markup and Python lint/type issues.
  - Implemented field responder live polling views, public alert map overlays, citizen information-reply flows (persisting confirmation across reloads), and clear `"Server unreachable"` connectivity UI replacing misleading offline prompts.
- **Cross-Portal Shared Navigation (`UnifiedSiteHeader`):**
  - Built and standardised the unified **`UnifiedSiteHeader`** navigation bar with consistent container widths, subtitles, TypeScript session role flags, and responsive mobile drawers across citizen, public informational (`/about`, `/how-to`, `/safety`), donation, and authentication pages.
- **Accessibility, Payment UX & Package Security:**
  - Executed mobile responsiveness, visible keyboard focus indicators, and contrast compliance fixes across citizen and field portals; designed dedicated UI states for declined, abandoned, and timed-out donation flows.
  - Built automated Playwright E2E suites verifying **keyboard-only citizen flows** alongside navigation consistency and mobile drawer behavior.
  - Resolved frontend npm security audit vulnerabilities (`eslint-config-next` and transitive dependency overrides) keeping security checks clean.
- **Operations Guides & UI/UX Specifications:**
  - Authored the Citizen and Field Operations Guide with accessibility verification steps, and documented the final Figma UI/UX design specifications for submission.

### 2.6 Tanishq — Database Architect, Public/Dispatcher UI, Security & Performance QA Lead

**Role definition:** Owned relational/PostGIS database schema design, the Gujarat public portal and dispatcher UI, trilingual citizen auth/dashboard polish, security/async concurrency fixes, mutation testing, and isolated/live NFR performance verification.

- **Relational & Spatial Database Architecture:**
  - Designed the BCNF-normalised PostgreSQL + PostGIS schema, versioned SQL migration runner, Docker auto-initialization, FR schema coverage checks, core table consolidation, automated DDL/trigger CI validation, and audit-chain tests.
  - Authored the database/seed cleanup removing all legacy out-of-scope earthquake records and aligned schema diagrams accordingly.
- **Public Map, Dispatcher UI & Multilingual UX:**
  - Simplified home map controls, built shared frontend session/API utilities, modernised the portal into a unified light theme, added error/loading/not-found UI boundaries, smooth `0.2s` page transitions without unmount flashes, and removed legacy `localStorage` tokens.
  - Built the Gujarat-locked Public Map (district filters, legends, responsive flex mobile controls eliminating overlaps), `/about`, `/how-to`, and verified NDMA/GSDMA `/safety` guidance pages.
  - Delivered the live-data Dispatcher Console featuring AI-vs-human decision analytics charts, explicit `"not verified"` AI labels, duplicate score explanations, secondary team capability matches, backup request queues, resolution prompts, and photo-analysis controls; fixed sign-in link flashing, navbar button stabilisation, and `DispatchModal` hook lint errors.
  - Designed sign-in/sign-up UIs for stressed/mobile users, resolved desktop responsive header overlap across `UnifiedSiteHeader` & `Brand` backed by `navbar-responsive-overlap.spec.ts` (`PR #238`), and completed full English/Hindi/Gujarati citizen dashboard, helpline, and map summary translations backed by Playwright regression checks.
- **Security, Async Concurrency & Reliability Hardening:**
  - Fixed all three open CodeQL alerts (DOM/stored XSS, CLI clear-text MFA logging taint, ReDoS), tolerated 5-second JWT clock skew, built non-interactive CLI provisioning with TTY mock tests, formatted plain-text audit output, and patched container BusyBox vulnerabilities.
  - Offloaded blocking OAuth/webhook DB work onto worker threads, wrapped secondary side-writes inside nested savepoints, bounded public incident reads to `200` rows by default, and switched shelter reads to autocommit read-only mode.
- **Mutation, Static, k6 & Live JMeter NFR Engineering:**
  - Executed **`mutmut`** mutation testing across `15` critical backend modules (`3,787` mutants, lifting kill score **`64.2% → 84.7%`**) and enabled strict bug/async/datetime CI linting rules.
  - Engineered the 5-profile Dockerized **k6** suite (cutting 300-user spike `p95` latency by **95.3%** from `423.6 ms` to `20.1 ms`), ran the live staging **Apache JMeter 5.6.3** verification suite (`9,371` HTTP samples across Smoke, Load, Stress, Spike, 15-min Endurance & Volume), added `test_system_blackbox_acceptance.py` (`7/7`), and authored unit, system, static, GUI, and NFR testing reports plus archived verification result logs (`docs/quality/results/`).

### 2.7 Dhruv — Quality Assurance Lead, Test Harness & Scenario Automation Engineer

**Role definition:** Owned QA automation infrastructure, database seeding and reset tooling, automated smoke and hazard scenario runners, DB-backed integration test suites, staging release gates, defect tracking, and UML class/sequence diagrams.

- **QA Infrastructure & Guarded Database Tooling:**
  - Built the core-loop end-to-end smoke verification suite extending across citizen reporting, DM dispatch, field operations, and donations.
  - Built guarded database wipe and dynamic seed-reset utilities safely skipping user rows referenced by immutable append-only audit logs, fixing dictionary-row indexing and PostgreSQL reset syntax issues.
  - Added auto-tagged database pytest fixtures, split CI test telemetry, enforced ran-and-skipped CI guards preventing false green runs, and fixed backend test suite hangs when no database is reachable.
- **Integration Testing & Automated Scenario Execution:**
  - Built database-backed integration test suites validating the field responder router, external signal ingestion & incident promotion, donation orders & signed payment webhooks, and advisory AI triage gates.
  - Delivered the automated **cyclone end-to-end scenario runner**, removed obsolete working notes, and maintained clean seed assertions across test suites.
- **Defect Curation, Gate Reports & UML Architecture:**
  - Maintained the central Defect List, refreshed demonstration scripts, and authored staging verification, cold-start polling, Day-3 demo checklists, testing guides, and release readiness gate reports.
  - Designed the architecture-level **class diagrams** and **sequence diagrams** modeling domain entities and cross-portal protocol flows.
- **Extended Admin Prototyping:**
  - Built additional administrator account and security management capabilities on an independent feature branch outside production.

### 2.8 Rudra — Hazard Ingestion, Crisis NLP & Container Security

**Role definition:** Contributed to hazard-feed ingestion, social-signal processing, multilingual help-need classification, text sanitisation, and Docker security hardening.

- **CAP & Hazard Signal Ingestion:**
  - Implemented NDMA SACHET CAP XML ingestion and dispatch monitoring, including support for multiple information areas within a single CAP alert.
  - Added reuse of previously generated labels for unchanged incoming signals to prevent unnecessary reprocessing, alongside regression test fixtures for CAP ingestion.
- **Social-Signal Ingestion:**
  - Implemented configurable Bluesky and RSS ingestion with source timestamps, provenance tracking, duplicate-safe storage, and dispatcher review/deletion workflows.
  - Connected Bluesky and Google News signals to the configured multilingual disaster classification pipeline and prepared feed configuration for staging environments.
- **English Crisis Text Analysis:**
  - Implemented an optional BERTweet-based `/analyze-text` endpoint (Bandit security-clean) and its training/evaluation workflow for classifying humanitarian information categories, kept separate from the disaster-scenario classifier and optionally contributing English help-need predictions through `/analyze-needs` when configured.
- **Multilingual Help-Need Classification & Dispatcher Classification Interface:**
  - Implemented advisory help-need tagging across five language variants (**English, Hindi, Gujarati, Romanised Hindi, and Romanised Gujarati**) with optional classification persistence on eligible Google News and Bluesky signals, and surfaced the advisory help-need tags, detected language, evidence terms, aid types, and team capabilities on `/dm/signals` (`PR #248`).
  - Evaluated precision on held-out events and Gujarat check sets (`0.79` blind micro-F1), added documentation, and verified false-positive protections covering negation, submerged contexts, rain, and flood-water mentions.
  - Implemented a read-only classification inspection API and integrated a classification-history card into the Disaster Management console allowing dispatchers to review report classification outputs without modifying incident records.
- **Adversarial Input Sanitisation & Container Security:**
  - Developed adversarial input test cases and hardened text sanitisation against encoded markup and invisible Unicode control characters—stripping invisible characters prior to hashtag and URL filtering—while recording formal security review findings.
  - Updated Docker container security configurations to resolve vulnerability findings in `zlib`, Kerberos packages, and base OS security upgrade policies.

### 2.9 Neeti — AI Evaluation, Session Security, Signal Clustering & Docs Architect

**Role definition:** Built crisis text baselines, class-balancing, and evaluation (alongside English text model packaging), and owned rotating refresh-token session architecture, advisory multi-alarm signal clustering *(feature branch)*, major backend branch coverage expansion (`89.2%`), repository documentation restructuring, and the final IT314 submission & slide suite.

- **AI Triage Evaluation & Signal Clustering:**
  - Built crisis text datasets and baseline evaluation tools, wired configurable trained scenario models into triage workflows, implemented class-balanced category weights and aggregate multilabel metrics, verified staging ingestion geometry casts, and built initial dispatcher related-signal matching.
  - Designed and built an **intelligent multi-alarm signal clustering** subsystem supporting advisory (human-in-the-loop) spatiotemporal clustering with dispatcher merge and ignore controls.
- **Session Security & Frontend Vulnerability Fixes:**
  - Engineered **rotating refresh-token session management** enforcing per-role idle timeouts, absolute session lifetimes, and active device limits; hardened staff Google OAuth verification, authenticator QR codes, and unified staff workspace role redirects with fewer database round trips; fixed slow-backend reload logouts; and resolved DOM-XSS vulnerabilities in advisory photo previews.
- **Backend Coverage, Repository Architecture & Final Submission Suite:**
  - Authored **nine comprehensive backend test suites** isolating tests from local configuration and lifting backend branch coverage from **`79.8%` to `89.2%`** (`96.0%` statement coverage).
  - Reorganised repository documentation into purpose-oriented folders, modularised English NLP loader packaging, configured cloud classifier environment variables and `PORT`-aware health checks, fixed cancelled CD job reporting, consolidated redundant memos, fixed cross-document references, rewrote QA test reports, regenerated sprint plans, verified team-wide contributions against git history, and authored the formal IT314 submission suite (`SRS`, `Use Cases`, `Product Backlog`, `System/Object Design`, `PlantUML` diagrams, and presentation slide content).

### 2.10 Dhruvil — Computer Vision, Multilingual ML Models & Fusion-v2 Engineer

**Role definition:** Owned training, quantization, evaluation, and cloud deployment of the computer vision (`ConvNeXt-Tiny`) and multilingual NLP (`IndicBERT`, `MuRIL`) classifiers, plus architecture and implementation of the asynchronous multimodal **`fusion-v2`** report classification pipeline.

- **Computer Vision & Multilingual NLP Classifiers:**
  - Reproduced, trained, and evaluated the **ConvNeXt-Tiny** seven-class disaster image classifier (`0.839` test accuracy, `0.815` macro-F1) packaged as a standalone inference microservice.
  - Trained the **IndicBERT** multilingual crisis text classifier, exported quantized **ONNX INT8** weights for efficient CPU inference, conducted comparative **MuRIL** evaluations (fixing lint and static security warnings), organised standalone deployable model packages cleanly, documented dataset provenance, and configured live deployed cloud inference endpoints cleanly across backend clients.
- **Asynchronous Multimodal `fusion-v2` Classification Pipeline:**
  - **Phase 1 (Foundations):** Designed versioned persistent report-classification schemas, weighted image + text probability fusion formulas, label mappings, human-review rules, and comprehensive unit test verification.
  - **Phase 2 (Workers & Clients):** Built validated text and image model HTTP clients, SHA-256 input deduplication queues with concurrency-safe versioning, an asynchronous polling worker using PostgreSQL `SKIP LOCKED` with exponential backoff (`30s`, `2m`, `10m`), graceful fallback handling, audit logging, and stale-job recovery sweeps.
  - **Phase 3 (Triggers, Backfill & Resilience):** Connected automatic classification queueing onto citizen report submit, photo upload, and reply events; built automated scheduled sweep workflows and CLI classification backfills; isolated model cold-start timeouts and service outages so citizen submissions never fail; and added capped startup/sweep backfilling for previously unclassified incidents.

---

## 3. Signatures

| Student ID | Member | Signature |
|---|---|---|
| 202401473 | Siddh *(Leader)* | |
| TBD | Zalak | |
| TBD | Nisarg | |
| TBD | Shlok | |
| TBD | Janvi | |
| TBD | Tanishq | |
| 202401433 | Dhruv | |
| TBD | Rudra | |
| 202401423 | Neeti | |
| TBD | Dhruvil | |
