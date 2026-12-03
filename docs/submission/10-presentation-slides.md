# ResQ: Presentation Content Specification (Slides S1–S10)

Full slide-by-slide written content for the **10-slide presentation (`S1`–`S10`)** followed by the **Live Project Demonstration**, **Git Repository Management Demonstration**, and **Viva Reference Q&A**.

> **Note:** Slide wording below serves as the master content script for presentation slides and oral delivery. Detailed per-member deliverables appear in **Document 09: Team Contribution Report**, and the live click-by-click walkthrough follows the **Live Demonstration Script**.

| Slide | Title | Target Time |
|---|---|---:|
| **S1** | Title Slide | 0:20 |
| **S2** | Group Leader + Assignments of Tasks to Each Team Member | 0:45 |
| **S3** | Objectives | 0:30 |
| **S4** | Milestones | 0:30 |
| **S5** | Use Case Diagram / Backlog of User Stories (Sprint Details) | 0:30 |
| **S6** | Lessons Learnt by Doing the Software Project | 0:35 |
| **S7** | Achievements | 0:35 |
| **S8** | Mistakes | 0:30 |
| **S9** | Rating of Software Artefacts (0–5) | 0:25 |
| **S10** | Overall Rating of Project (Out of 10) & Demo Handover | 0:20 |
| **Total** | **10 Slides** *(followed by 10-min Live Product + Git Repo Demo)* | **5:00** |

---

## S1. Title Slide

**On the slide:**

- **Visual:** Official **ResQ** radar emblem (`assets/resq_logo.png` from `frontend/public/logo.svg`).
- **Course Header:** `IT314 Software Engineering · DA-IICT · Autumn 2026–27 · Group 30`
- **Project Title:** **ResQ — Disaster Response Coordination Hub**
- **Tagline:** *From Citizen Signals to Coordinated Field Action*
- **Key Metadata:**
  - **Instructor:** Prof. Saurabh Tiwari
  - **Group Leader:** Siddh
  - **Live Platform:** `https://it-314-software-project.vercel.app/`
- **Original Problem Statement: Disaster Management Coordination Hub**
  > *A web/mobile platform that ingests live data (social-media distress posts, 112 call volumes, drone imagery) and uses GenAI to triage reported incidents, cluster nearby alerts, and prioritize dispatch. Provides a shared map UI with roles (medic, firefighter, logistician), real-time chat, and auto-generated incident summaries.*

---

## S2. Group Leader + Assignments of Tasks to Each Team Member (Detailed)

**Group Leader Highlight:** **Siddh** *(Group Leader — Tech Lead, Integration & Release Architect)*

**Detailed Task Assignments (All 10 Members):**

| Student ID | Member | Defined Engineering Role | Detailed Tasks & Subsystem Ownership Delivered |
|---|---|---|---|
| 202401473 | **Siddh** *(Leader)* | Tech Lead, Integration & Release Architect | Led system architecture, Docker setup, blocking CI/CD & GHCR/Render/Vercel deploys; executed Q-Radar UI overhaul & critical frontend accessibility/auth/payment bug fixes; built Gujarat PostGIS geofence, SACHET/social adapters, DM signals & responder UI, donations, PR reviews & runbooks. |
| TBD | **Zalak** | Authentication, Citizen & Admin Architect | Built role auth, staff TOTP MFA, Google OAuth & invites; idempotent citizen report intake & photo/map replies; full `/admin` staff/session console; shelters, agencies, wording-similarity duplicate scoring, LLM prompt-block hardening, semantic releases & team backup/position sharing. |
| TBD | **Nisarg** | Field Operations, Dispatch & Geospatial Lead | Built isolated Field Responder APIs (`404` stealth isolation), atomic dispatch state machine (`SELECT ... FOR UPDATE` + audit logs), PostGIS boundary RAM cache & spatial team-ranking engine (`EXPLAIN` tuned), JWT secret/PBKDF2 hardening, and final SRS/backlog/UML reconciliation. |
| TBD | **Shlok** | Disaster Management Core & Payments Engineer | Delivered initial DM operational APIs & workspace live map; extensible `PaymentGateway` (`Mock` + `Razorpay` signed webhooks) with `30`-min donation expiry, sandbox disclaimers & receipts; guarded DB backup/restore scripts, initial load baseline & Mermaid activity/state diagrams. |
| TBD | **Janvi** | Citizen UX, Shared Navigation & Accessibility Lead | Built citizen auth proxy, report form & `/my-reports` timeline; live field polling; unified `UnifiedSiteHeader` navigation across portals; mobile responsiveness, WCAG keyboard/contrast fixes, declined payment UX, dependency audits, Playwright keyboard E2E & Figma UI specs. |
| TBD | **Tanishq** | Database Architect, Public UI & Performance QA Lead | Designed `36`-table BCNF schema & SQL migrations; cleaned out-of-scope earthquake seeds; built Gujarat public map, DM analytics UI & trilingual citizen UX; fixed CodeQL XSS/ReDoS, async threadpool/savepoint/`limit=200` bottlenecks; led `mutmut` (`84.7%`), k6 & Apache JMeter `5.6.3` NFRs. |
| 202401433 | **Dhruv** | Quality Assurance Lead & Scenario Test Engineer | Built core-loop & cyclone automated scenario runners, audit-safe guarded seed reset tooling, isolated DB pytest fixtures & CI skipped-test guards; authored DB-backed integration test suites (field, ingestion, payments), Defect List curation, gate reports & UML class/sequence diagrams. |
| TBD | **Rudra** | Hazard Ingestion, Crisis NLP & Container Security | Built NDMA SACHET CAP XML ingestion (multi-area + label reuse) and Bluesky/RSS hazard feeds; implemented optional BERTweet `/analyze-text` & 5-language `/analyze-needs` tagging (`0.79` blind micro-F1); added DM read-only classification card, adversarial sanitisation & Docker hardening. |
| 202401423 | **Neeti** | AI Evaluation, Session Security & Docs Architect | Built crisis-text dataset baselines, class-balancing & evaluation tools; engineered rotating refresh-token session security & DOM-XSS fix; designed advisory spatiotemporal signal clustering; authored `9` backend test suites (`79.8% → 89.2%` branch cov); restructured `docs/` & led formal IT314 submission/slides. |
| TBD | **Dhruvil** | Computer Vision, Multilingual ML & Fusion Engineer | Trained & packaged `ConvNeXt-Tiny` (`0.839` acc) vision & `IndicBERT` ONNX INT8 / `MuRIL` multilingual NLP classifiers in `models/`; engineered 3-phase async `fusion-v2` worker (`SKIP LOCKED`, SHA-256 dedup, backoff), stale-job sweeps & unclassified backlog auto-backfill. |

---

## S3. Objectives

**Why ResQ Was Built (Problem & Focus):**

- **Solve Control-Room Fragmentation:** During cyclones, floods, and industrial fires, responders get flooded with duplicate complaints, unverified social posts, and slow phone coordination—while sharing raw reports risks leaking victim phone numbers and addresses.
- **Keep Scope Realistic & Verifiable:** Instead of trying to cover every disaster across all of India, we focused on **Gujarat** and three clear emergencies (**Cyclone, Industrial Fire, and Urban Flooding**). This let us validate exact state/district boundaries, match official Indian alert feeds, and support **English, Hindi, and Gujarati**.

**Four Core Objectives:**

1. **One Place for Citizen & Live Hazard Intake:** Let citizens submit location-verified reports safely (even if network retries click Submit twice) alongside official disaster alerts (`NDMA SACHET`), news, and social signals on a shared live map.
2. **Helpful AI That Never Overrides Humans:** Provide severity hints, photo + text classification, duplicate warnings, and multilingual help-need tags in separate advisory panels—a human dispatcher **always** verifies and approves every decision.
3. **Clear Separation by User Role:** Give **Citizens**, **Dispatchers**, **Field Teams**, **Admins**, and the **Public** dedicated portals (`frontend/`)—so field responders manage their own assignments while the public map hides all personal details (`4`-decimal rounded locations).
4. **Reliable, Safe & Auditable Operations:** Prevent two dispatchers from double-booking the same rescue team, protect logins with two-factor authentication, keep sandbox donations honest, and log every status change in a tamper-evident history.

---

## S4. Milestones

**Execution Schedule:** Delivered across **Sprint 0 + 3 weekly sprints + Stabilisation Buffers (`B1`–`B3`)** (`141` stories, `4` roles).

- **Sprint 0 — Foundations:** Requirement gathering (SRS & user stories), System & BCNF database schema design, Docker & blocking CI/CD setup, Staff TOTP MFA, Core DM verification APIs, UI prototype consolidation
- **Sprint 1 + Buffer 1 — Real Core Loop:** Citizen signup & Gujarat-geofenced reporting, Dispatcher verification queue, Public Gujarat map, Baseline `/triage` skeleton, Ingestion & payment foundations, Staging smoke gate, Invitations & password reset
- **Sprint 2 + Buffer 2 — Field Operations, Feeds & Payments:** Field Responder portal (`4` roles), Atomic dispatch & team locking, Distance-ranked team suggestions, `SACHET CAP` & News/Bluesky ingestion, `Razorpay` sandbox donations & receipts, Citizen info-reply flow, Protected evidence photo storage
- **Sprint 3 + Buffer 3 — Hardening, ML & Verification:** `/admin` console, Shelters & agencies, Rotating login sessions, Trilingual UI (`EN / HI / GU`), Server-side donation expiry, Earthquake data cleanup, Async `fusion-v2` & 5-language help tags, `mutmut` (`84.7%`), Playwright & `k6`/JMeter load testing, UML/Docs suite & production release

---

## S5. Use Case Diagram / Backlog of User Stories (Sprint Details)

**Left Panel — Who Uses What (Use Case Diagram):**

- Covers all human roles (**Public Visitor**, **Citizen**, **DM Dispatcher**, **Field Responder**, **Administrator**) and external services (**Google Sign-In**, **NDMA SACHET / News / Bluesky**, **Payment Gateway**, **AI Triage & Models**) from **Document 02: Use Case Specification**.

**Right Panel — Product Backlog Summary (`141` Stories Across `18` Epics):**

- **`141` stories (`18` epics):** **`100` Done (`71%`) · `30` Partial (`21%`) · `11` Backlog (`8%`)** | **`69` Functional Requirements (`48` Done, `15` Partial, `6` Backlog) & `47` NFRs**.

| Stage | Stories | Plain-English Summary of What Was Delivered |
|---|---:|---|
| **Sprint 0** | **27** | Staff login & MFA, tamper-proof audit trail, database schema, initial dispatcher workflows & CI pipeline |
| **Sprint 1** | **17** | Citizen registration & reporting, Gujarat map boundary check, report verification, public disaster map |
| **Sprint 2** | **36** | Field Responder portal, double-booking prevention, proximity team ranking, SACHET alert feeds, sandbox donations |
| **Sprint 3** | **46** | `/admin` user console, shelters & agencies, rotating sessions, English/Hindi/Gujarati citizen UI, analytics & exports |
| **Buffer 3** | **3** *(+1 config)* | Background photo + text classification queue, 5-language help tags on `/dm/signals`, private team backup requests & live team location sharing |
| **Backlog** *(Remaining)* | **11** | Citizen physical-aid pickup registration form, SMS/push alerts, personal data export & automated archival |

---

## S6. Lessons Learnt by Doing the Software Project (Takeaways)

1. **"Working on My Laptop" Is Not Production Software:**
   Early on we focused mainly on making features work for normal happy paths. Testing and reviewing the live system taught us that real software must survive retries without creating duplicates, lock shared rescue teams so two dispatchers cannot book the same unit, recover cleanly from failed emails/alerts without breaking database saves, and stay responsive under traffic spikes.
2. **Choose a Focused Scope Early & Stick to It:**
   Narrowing our scope from pan-India and all hazards to **Gujarat** (`Cyclone, Fire, Flood`) was one of our best decisions—it gave us realistic map boundaries, authentic Indian alerts, and time to test the full response loop properly.
3. **Clear Contracts & Daily Coordination Beat Heroic Solo Coding:**
   Splitting `10` people across frontend (`frontend/`), backend (`backend/`), AI (`ai-workers/`, `models/`), and QA works only when screen designs, API contracts, and database tables are agreed up front—otherwise teams build mismatched halves that require stressful last-minute rework.
4. **Never Rely Blindly on AI — Verify Everything With Real Evidence:**
   Using AI assistants without shared architectural discipline created cleanup work later; automated CI checks, mutation testing (`mutmut`), real cloud load testing (`JMeter`/`k6`), and keeping documentation updated alongside code are what make a project trustworthy.

---

## S7. Achievements

1. **End-to-End Gujarat Disaster Coordination Prototype Live:**
   Explored multi-hazard needs and delivered a live-deployed platform (`Vercel` + `Render` + `Neon PostGIS` + `GHCR`) scoped cleanly to **Fire, Flood, and Cyclone**—connecting citizen reporting, interactive spatial map visualization, structured triage, dispatcher verification, responder tracking, and public awareness across 4 RBAC-enforced portals.
2. **Clean Modular Architecture & Guarded AI/ML Integration:**
   Maintained clear separation between `Next.js 16` frontend, `FastAPI` backend (`36`-table BCNF schema), standalone `models/` inference workers, and separate advisory AI storage—delivering `ConvNeXt-Tiny` (`0.839` accuracy), `IndicBERT`/`MuRIL`, async `fusion-v2` (`SKIP LOCKED`), and 5-language help-need tags (`0.79` blind micro-F1) strictly under human-in-the-loop control.
3. **Production Security, Transactions & Fast CI/CD:**
   Achieved cleaner repo structure and fast blocking CI/CD pipelines (`Ruff`, PostGIS tests, `Bandit`, `CodeQL`, `Trivy`, `Gitleaks`, staging smoke gate + semantic releases), backed by TOTP MFA, rotating sessions, idempotent transactions, `SELECT ... FOR UPDATE` dispatch locking, and trigger-enforced SHA-256 hash-chained `audit_logs` (`1,312` verified records).
4. **Measured Testing & NFR Performance Proof:**
   - Executed **`2,432` backend tests (`96.0%` statement / `89.2%` branch coverage; `2,488` total tests collected after final hardening & PRs)**, **`642` AI tests**, `391/391` PostGIS system/RBAC verification (`test_system_blackbox_acceptance.py`), and `13`-spec Playwright WCAG/trilingual/navbar E2E checks.
   - Lifted `mutmut` mutation score from **`64.2%` to `84.7%`** (`3,787` mutants across `15` modules).
   - Validated **`9,371` live Apache JMeter 5.6.3 staging requests** (`0.011%` error across 6 load profiles) and cut 300-VU `k6` spike `p95` latency by **`95.3%` (`423.6 → 20.1 ms`)**.

---

## S8. Mistakes

1. **Starting Code Before Locking Requirements & Workflows:**
   We began building screens and APIs before finalizing edge cases, user flows, and exact scope—causing early UI code (`localStorage`/SQLite prototype) to diverge from the real FastAPI backend, plus out-of-scope earthquake data entering seeds that had to be stripped out later.
2. **Weak Initial Team Coordination & Repo Reorganization Rework:**
   Poor early synchronization caused inconsistent UI navigation across screens, underestimated effort for map integration and frontend polish, two structural reorganizations of `docs/` and `ai-workers/`/`models/`, and large catch-up merges crammed into buffer days.
3. **Postponing Performance Testing, Edge Cases & AI Dataset Freezing:**
   Focusing mainly on basic feature completion meant performance bottlenecks (large `1,000`-row public map payloads, blocking OAuth/webhook calls, and transaction-abort bugs) stayed hidden until late `k6` and static testing—and our text triage dataset stalled at `200` draft rows, keeping production triage on rules and photo analysis disabled (`503`).
4. **Minor Security & Coverage Gaps Found Only at Final Audit:**
   Because dedicated security and branch audits ran late, two medium issues remain open in the delivered system (rate limiting still trusts caller-spoofable IP headers, and resource reservation routes require a staff role rather than the stricter `DISPATCH` permission), and backend branch coverage stands at `89.2%` instead of `100%`.

---

## S9. Rating of Software Artefacts (0–5 Scale)

| Software Artefact | Rating (0–5) | Key Owners | Honest Evidence & Limitations |
|---|---:|---|---|
| **Requirements & SRS** | **3.8 / 5** | Neeti, Nisarg, All | `69` FR & `47` NFR specifications consolidated cleanly, but formal stakeholder interviews were skipped. |
| **User Stories & Backlog** | **3.8 / 5** | Nisarg, Neeti, All | `141` stories across `18` epics traced end to end; `31` remain partial & `11` stay in backlog. |
| **System Design & UML Diagrams** | **3.8 / 5** | Dhruv, Shlok, Tanishq | Strong `36`-table BCNF ER, PlantUML & Mermaid models, but repository layout changed twice mid-build. |
| **Source Code (API, Web, DB)** | **4.0 / 5** | All Members | Modular layers, PostGIS geofencing, `FOR UPDATE` locks & hash-chained audit; `D-19` & `D-28` remain open. |
| **Testing & NFR Verification** | **4.0 / 5** | Dhruv, Tanishq, Neeti, Janvi | `84.7%` `mutmut`, Playwright E2E, `k6` (`-95.3%` spike) & live JMeter; `89.2%` branch coverage below `100%` goal. |
| **Deployment, CI/CD & Infra** | **4.5 / 5** | Siddh, Zalak | Fast blocking security/test gates, GHCR builds, staging smoke test → Render/Vercel prod & semantic releases. |
| **AI Components & ML Models** | **3.0 / 5** | Neeti, Dhruvil, Rudra | Guarded human-in-the-loop `fusion-v2` & trained weights exist, but text dataset unfrozen (`200` rows) & prod photo `503`. |

**Takeaway on Slide:** *Only Deployment & CI/CD (`4.5 / 5`) reached near-complete production maturity; `3.0–4.0` scores transparently account for unfinished ML datasets, partial stories, and late audit findings.*

---

## S10. Overall Rating of Your Project (Out of 10)

### Overall Score: **7.5 / 10** *(shown as `8 / 10` when rounded conservatively)*

**Summary:** *A live, security-conscious, and thoroughly verified disaster coordination hub, held back from a higher score by unfinished AI training data, disconnected ML services in production, and uncompleted secondary features.*

**What Earned Points (+ Strengths):**

- **Real Live Multi-Role Platform:** Shipped a full three-tier web system live on Vercel, Render, and Neon PostGIS—connecting Public Visitors, Citizens, Dispatchers, Field Responders, and Admins across Gujarat with official NDMA feeds, shelters, English/Hindi/Gujarati support, and sandbox donations rather than a static prototype.
- **Built-In Security, Privacy & Reliability:** Safeguarded logins with two-factor authentication and secure server-side cookie proxies, prevented rescue-team double-booking with database row locks, hid victim personal details on public maps, and protected critical actions inside a tamper-evident history log.
- **Standard Engineering Practices & Deep Testing:** Followed automated code-quality and security gates with staging verification before every production deploy, backed by unit, integration, mutation, browser accessibility, and high-traffic load tests proving the core loop holds under pressure.

**What Cost Points (− Deductions):**

- **Incomplete ML Data & Disconnected AI Services (`−1.0`):** The three-scenario text dataset was not completed in time, keeping live triage on deterministic rules; the trained photo classifier stays disconnected in production, multimodal fusion is off by default, and standalone ML containers retain outdated dependency warnings.
- **Unfinished Secondary Features & Late Audit Fixes (`−1.0`):** Non-core conveniences such as citizen physical-aid signup, offline browser drafts, personal-data export, and automated retention schedules stay in the backlog, alongside slightly under-target branch coverage and minor security/permission tightenings found late.
- **Early Coordination Rework & Missing External Links (`−0.5`):** Divergent early prototypes, skipped end-user interviews, and manual-only agency tracking added clean-up rework during integration.

**Transition to Live Demo:** *Citizen Report (Gujarat Geofence) → Advisory AI Triage → Dispatcher Verification & Atomic Dispatch → Field Team Progress → 4-Decimal Public Map.*

---

## Demonstration of the Project [LIVE]

Follow the 10-minute live demonstration runbook on `https://it-314-software-project.vercel.app/`:

1. **Public Map & Safety (`/`, `/safety`):** Show Gujarat-locked clustering, `4`-decimal coordinate privacy rounding, NDMA/GSDMA safety advisories, and trilingual `EN / HI / GU` toggle.
2. **Citizen Submission (`/citizen`):** Submit a disaster report with photo upload inside Gujarat (`Idempotency-Key` enforced), then inspect `/my-reports` live timeline.
3. **DM Triage & Human-in-the-Loop Verification (`/dm`):** Show advisory `/triage` scores, related signals (`SACHET CAP` / `News` / `Bluesky`), and similarity duplicates—verify manually, then dispatch a top-ranked team (`SELECT ... FOR UPDATE` atomic lock).
4. **Field Responder Loop (`/field`):** Acknowledge assignment, update progress (`ON_SITE`), and show team-scoped backup request / opt-in position.
5. **Admin & Sandbox Donations (`/admin`, `/donate`):** Demonstrate staff MFA/session revocation directory, `verify-audit` hash-chain integrity, and `Mock`/`Razorpay` sandbox receipt generation.

---

## Demonstration of the Git Repository: How Have You Managed the Project?

Live walkthrough in GitHub (`Siddhcreator-1706/IT314_Software_Project`) showing disciplined software engineering process:

1. **Clean Modular Structure:** Clear top-level separation across `frontend/`, `backend/`, `models/`, `docs/` (`architecture/`, `submission/`, `quality/`, `guides/`), and `.github/`.
2. **Fork-PR Workflow & Templates:** Enforce pull-request reviews using `.github/PULL_REQUEST_TEMPLATE.md` (`Summary`, `Related issue`, `Changes`, `Verification`, `Checklist`), issue forms (`.github/ISSUE_TEMPLATE/`), and Conventional Commits (`feat`, `fix`, `docs`, `test`, `ci`, etc.).
3. **Blocking CI Quality Gate:** Every PR must pass `Ruff` lint, `PostGIS`-backed `pytest` (with skipped-test guards), Next.js build + Playwright checks, and security scanners (`Bandit`, `CodeQL`, `Trivy`, `Gitleaks`).
4. **Multi-Stage CD & Release Governance:** Commit-pinned `GHCR` images deploy to **Staging**, execute an automated end-to-end **smoke test gate** (`scripts/smoke.py`), and only then promote to **Production** alongside semantic release tagging.
5. **Contribution & Docs Auditability:** Individual project work reconciled equally across `main` and documentation updates in **Document 09: Team Contribution Report**, verified cleanly via automated markdown/audit validation.

---

## Likely Viva Questions

| Question | Short Answer (with Evidence) |
|---|---|
| How is "human in the loop" enforced, not just promised? | AI outputs live apart from operational records (`ai_recommendations`, `incident_classifications`) and never auto-verify or dispatch. A suggestion updates an incident only when a dispatcher explicitly applies it with a reason and current version (`test_dm_ai_branches.py`). |
| How do you stop two dispatchers from allocating the same team? | `SELECT ... FOR UPDATE` on the resource row inside one transaction; four concurrent allocations yield one `201` and three `409 RESOURCE_CONFLICT` responses (`test_dispatch.py`). |
| How can you prove the audit log was not edited? | Every row chains the SHA-256 hash of the previous row; PostgreSQL triggers block `UPDATE` and `DELETE`; `python -m app.cli verify-audit` recomputed `1,312` intact records after the full test suite. |
| Why is backend branch coverage not 100%? | `96.0%` statements and `89.2%` branches are covered. Remaining branches are operator CLI prompts, rare third-party error payloads, and defensive guards documented in the Unit & White-Box Testing Report. |
| How good are the AI models in reality? | `ConvNeXt-Tiny` achieves `0.839` accuracy (`0.815` macro-F1) on MEDIC; 5-language help-need tags reach `0.79` blind micro-F1 on a Gujarat check set. However, the 3-scenario text dataset stays at `200` draft rows (so `/triage` uses rules) and prod photo inference returns `503`. |
| How is victim personal data protected on the public map? | Only dispatcher-verified incidents appear publicly, coordinates are truncated to `4` decimal places in SQL, and reporter PII is omitted (`test_public_api.py`). |
| What would you fix first with more engineering time? | Resolve open security findings `D-19` (`X-Forwarded-For` proxy trust) and `D-28` (`DISPATCH` permission on reservations), complete `NU-FR-10` physical-aid forms, and freeze the 3-scenario text dataset. |
| How is ResQ deployed and promoted? | Frontend on `Vercel`, backend and ML services on `Render` via `GHCR` images, and database on `Neon PostgreSQL 16 + PostGIS`. CD deploys staging, passes the smoke gate, and promotes to production. |
