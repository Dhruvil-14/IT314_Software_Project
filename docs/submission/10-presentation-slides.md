# ResQ: Presentation Content Specification (Slides S1–S10)

| Field | Detail |
|---|---|
| **Project** | ResQ — Disaster Response Coordination Hub (DRCH) for Gujarat |
| **Course / Institution** | IT314 Software Engineering · DA-IICT (Autumn 2026–27) |
| **Group / Instructor** | Group 30 (Leader: Siddh Shah) · Instructor: Prof. Saurabh Tiwari |
| **Document** | 10 · Final Presentation Content (`S1`–`S10`), Live Demo & Viva Brief |
| **Release** | v1.0.0 |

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
  - **Release Version:** `v1.0.0`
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

**Left Column — Problem Context & Gujarat Focus:**

- **The Coordination Gap:** During cyclones, floods, and industrial fires, control rooms are hit by duplicate citizen complaints, unverified social posts, disconnected responder updates, and privacy risks if raw victim data is shared publicly.
- **Why We Focused on Gujarat & 3 Hazards:** Restricting scope to **Gujarat** (`cyclone`, `industrial_fire`, `urban_flooding`) turned a broad idea into a verifiable system—enabling exact PostGIS state/district geofencing, NDMA SACHET + GSDMA safety alignment, trilingual UX (`EN / HI / GU`), and realistic end-to-end validation.

**Right Column — 4 Core System Objectives:**

1. **Structured Incident Reporting & Interactive Map:** Provide idempotent citizen reporting bounded to Gujarat, paired with live hazard feeds (`NDMA SACHET CAP`, `Google News`, `Bluesky`) on an interactive shared map for situational awareness.
2. **Advisory AI Triage, Clustering & Summaries:** Surface `/triage` severity advice, multimodal `fusion-v2` photo/text predictions, 5-language help-need tags, similarity/clustering candidates, and guarded summaries in separate advisory tables—**dispatchers always verify and decide**.
3. **Role-Based Access Control & Coordinated Workflow:** Enforce clean portal isolation across **Citizen**, **DM Dispatcher**, **Field Responder** (acknowledge, progress, team backup, opt-in position), and **Public Map** (`4`-decimal rounded coordinates, verified incidents only).
4. **Transaction Consistency, Security & Auditability:** Guarantee atomic resource allocation (`SELECT ... FOR UPDATE`), TOTP MFA + rotating refresh-token sessions, server-verified donations, and trigger-enforced SHA-256 hash-chained `audit_logs`.

---

## S4. Milestones

**Top Comparison — Planned vs. Actual Execution:**

- **Initial Plan:** `5 × 2-week` rigid sprints (`10` weeks), `3` roles, pan-India scope, `119` initial stories assuming steady day-one integration.
- **Actual Execution:** Extended **Sprint 0 foundations + 3 intense 1-week build sprints + stabilisation Buffers (`B1`–`B3`)**, expanding to **4 active roles** and **141 stories across 18 epics**.

**Four Milestone Blocks:**

- **Sprint 0 — Foundations & Prototype Reconciliation:**
  - Baselined SRS v1, BCNF schema, Docker setup, and blocking CI/CD (`lint`, PostGIS tests, security scans).
  - Delivered staff TOTP MFA, JWT revocation, and initial DM workflows.
  - *Reality:* Reconciled parallel `localStorage`/SQLite UI stand-ins against the real FastAPI backend prior to mid-evaluation cleanup.
- **Sprint 1 + Buffer 1 — End-to-End Core Loop on PostgreSQL:**
  - Connected citizen registration and Gujarat-geofenced intake → dispatcher verification → public map on live `PostgreSQL + PostGIS`.
  - Retired UI mocks, added baseline `/triage`, seeded ingestion/donations, and stabilized CI staging smoke checks (`scripts/smoke.py`) in Buffer 1.
- **Sprint 2 + Buffer 2 — Field Loop, Hazard Feeds & Donations:**
  - Launched **Field Responder portal** (4th role), atomic dispatch state machine (`409` lock protection), and PostGIS spatial team ranking.
  - Integrated NDMA SACHET CAP + News/Bluesky ingestion, `Razorpay` sandbox donations, and guarded `/triage` advice.
  - *Buffer 2:* Absorbed our heaviest cross-module catch-up merges and finalized upload handling.
- **Sprint 3 + Buffer 3 — Hardening, ML Fusion & Convergence:**
  - Shipped `/admin` console, shelters, rotating sessions, trilingual `EN/HI/GU` UX, and `30`-min donation expiry.
  - Removed out-of-scope earthquake records (`migrations 18 & 22`); launched async `fusion-v2` pipeline and 5-language help-need tagging.
  - *Buffer 3:* Completed `mutmut` (`84.7%`), k6 + Apache JMeter `5.6.3` live NFR testing, UML/SRS reconciliation, and `v1.0.0` release.

---

## S5. Use Case Diagram / Backlog of User Stories (Sprint Details)

**Left Panel — As-Built Use Case Diagram:**

- Embeds the Use Case Diagram (**Document 02: Use Case Specification**) across **4 human actors** (`Citizen`, `DM Dispatcher`, `Field Responder`, `Public Viewer / Admin`) and **external systems** (`Google OAuth`, `NDMA SACHET / News / Bluesky`, `Razorpay`, `ML Inference Services`).

**Right Panel — Backlog Totals & Sprint Delivery Table:**

- **Scope Summary:** **`141` user stories across `18` epics** *(grown from `119` at mid-evaluation)* · **`99` Done (`70.2%`) · `31` Partial (`22.0%`) · `11` Backlog (`7.8%`)** · **`69` FRs (`48 Done, 15 Partial, 6 Backlog`) & `47` NFRs**.

| Sprint / Stage | Stories | User Story Scope & Epics Delivered |
|---|---:|---|
| **Sprint 0** | **27** | Staff identity, TOTP MFA, immutable audit logging, BCNF schema, initial DM dispatch |
| **Sprint 1** | **17** | Citizen signup/reporting, Gujarat PostGIS geofence, dispatcher verification, public map |
| **Sprint 2** | **36** | Field Responder loop, atomic dispatch (`FOR UPDATE`), spatial ranking, SACHET feeds, donations |
| **Sprint 3** | **46** | `/admin` console, shelters, agencies, rotating sessions, trilingual UX (`EN/HI/GU`), DM analytics |
| **Buffer 3** *(+1 Config)* | **4** | Async `fusion-v2` report classification, 5-language help-need tags, team backup & position privacy |
| **Backlog** *(Deferred)* | **11** | Citizen physical-aid pickup forms, SMS/push alerts, automated incident archival & exports |

---

## S6. Lessons Learnt by Doing the Software Project (Takeaways)

1. **Software Engineering ≠ Making Features Work Only on Happy Paths:**
   Initially we focused heavily on getting functionality working; reviewing and stress-testing the system taught us that production software demands **state management, transaction consistency, concurrency control, security, and performance testing**—ensuring repeated requests remain idempotent (`Idempotency-Key`), concurrent dispatches lock safely (`SELECT ... FOR UPDATE`), `SAVEPOINT`s prevent outer transaction failures, and every status transition is audited.
2. **Define Scope Early & Know When to Restrict Yourself:**
   Narrowing focus from pan-India and all disasters down to **Gujarat** (`cyclone`, `industrial_fire`, `urban_flooding`) kept delivery achievable and allowed deeper geospatial accuracy, testing, and integration.
3. **Clarity, Teamwork & Continuous Integration Beat Individual Effort:**
   High-level multi-module projects cannot be finished by uncoordinated solo coding; team alignment on API contracts, shared DB schemas, UI consistency, time estimation (especially map & UI polish), and frequent small PRs must come before parallel coding—not late catch-up merges.
4. **Verify With Automated Proof & Keep Ownership Over AI:**
   Relying blindly on AI without architectural clarity causes rework later; blocking CI gates, `mutmut` mutation testing, JMeter/k6 load benchmarks, and up-to-date documentation turn a working prototype into trustworthy engineering.

---

## S7. Achievements

1. **End-to-End Gujarat Disaster Coordination Prototype Live:**
   Explored multi-hazard needs and delivered a live-deployed platform (`Vercel` + `Render` + `Neon PostGIS` + `GHCR`) scoped cleanly to **Fire, Flood, and Cyclone**—connecting citizen reporting, interactive spatial map visualization, structured triage, dispatcher verification, responder tracking, and public awareness across 4 RBAC-enforced portals.
2. **Clean Modular Architecture & Guarded AI/ML Integration:**
   Maintained clear separation between `Next.js 16` frontend, `FastAPI` backend (`36`-table BCNF schema), standalone `models/` inference workers, and separate advisory AI storage—delivering `ConvNeXt-Tiny` (`0.839` accuracy), `IndicBERT`/`MuRIL`, async `fusion-v2` (`SKIP LOCKED`), and 5-language help-need tags (`0.79` blind micro-F1) strictly under human-in-the-loop control.
3. **Production Security, Transactions & Fast CI/CD:**
   Achieved cleaner repo structure and fast blocking CI/CD pipelines (`Ruff`, PostGIS tests, `Bandit`, `CodeQL`, `Trivy`, `Gitleaks`, staging smoke gate + semantic releases), backed by TOTP MFA, rotating sessions, idempotent transactions, `SELECT ... FOR UPDATE` dispatch locking, and trigger-enforced SHA-256 hash-chained `audit_logs` (`1,312` verified records).
4. **Measured Testing & NFR Performance Proof:**
   - Executed **`2,432` backend tests (`96.0%` statement / `89.2%` branch coverage)**, **`642` AI tests**, and Playwright WCAG/trilingual E2E specs.
   - Lifted `mutmut` mutation score from **`64.2%` to `84.7%`** (`3,787` mutants across `15` modules).
   - Validated **`9,371` live Apache JMeter 5.6.3 staging requests** (`0.011%` error across 6 load profiles) and cut 300-VU `k6` spike `p95` latency by **`95.3%` (`423.6 → 20.1 ms`)**.

---

## S8. Mistakes

1. **Incomplete Requirements, Edge Cases & Workflow Finalization Before Coding:**
   Started implementation without finalizing all requirements, state transitions, idempotency checks, and workflow contracts—causing early design changes, rework between a parallel `localStorage`/SQLite UI prototype and the FastAPI backend (`Sprint 0`), and out-of-scope earthquake seeds removed later (`migrations 18 & 22`).
2. **Initial Team Coordination Drift & Repo Restructuring:**
   Lack of strict day-one sync created confusion across frontend/backend boundaries, screen-consistency issues across portals, underestimated time for map integration & UI refinement, two repository restructurings (`ai-workers/` vs. `models/`, `docs/` cleanup), and compressed late verification during Buffer merges.
3. **Delayed Performance Testing, Concurrency & AI Dataset Discipline:**
   Prioritized feature delivery over early load, race-condition, and error-handling rigor—resulting in bottlenecks surfaced later by k6 (`LIMIT 1000` payloads, blocking OAuth/webhooks, missing `SAVEPOINT`s) and leaving the 3-scenario text dataset unfrozen at `200` draft rows (keeping `/triage` on labelled rules and production photo analysis at `503`).
4. **Open Security/Audit Gaps Caught Late:**
   Error-handling and audit checks needed iterative strengthening, and final audit left two open defects at `v1.0.0` release—spoofable `X-Forwarded-For` proxy trust in rate limiting (`D-19`) and reservation routes checking `DMUser` without enforcing `DISPATCH` (`D-28`)—alongside `89.2%` backend branch coverage short of `100%`.

---

## S9. Rating of Software Artefacts (0–5 Scale)

| Software Artefact | Rating (0–5) | Key Owners | Honest Evidence & Limitations |
|---|---:|---|---|
| **Requirements & SRS (`v2`)** | **3.8 / 5** | Neeti, Nisarg, All | `69` FR & `47` NFR specifications reconciled cleanly post-build, but formal stakeholder interviews were skipped. |
| **User Stories & Backlog (`v6`)** | **3.8 / 5** | Nisarg, Neeti, All | `141` stories across `18` epics traced end to end; `31` remain partial & `11` stay in backlog. |
| **System Design & UML Diagrams** | **3.8 / 5** | Dhruv, Shlok, Tanishq | Strong `36`-table BCNF ER, PlantUML & Mermaid models, but repository layout changed twice mid-build. |
| **Source Code (API, Web, DB)** | **4.0 / 5** | All Members | Modular layers, PostGIS geofencing, `FOR UPDATE` locks & hash-chained audit; `D-19` & `D-28` remain open. |
| **Testing & NFR Verification** | **4.0 / 5** | Dhruv, Tanishq, Neeti, Janvi | `84.7%` `mutmut`, Playwright E2E, `k6` (`-95.3%` spike) & live JMeter; `89.2%` branch coverage below `100%` goal. |
| **Deployment, CI/CD & Infra** | **4.5 / 5** | Siddh, Zalak | Fast blocking security/test gates, GHCR builds, staging smoke test → Render/Vercel prod & semantic releases. |
| **AI Components & ML Models** | **3.0 / 5** | Neeti, Dhruvil, Rudra | Guarded human-in-the-loop `fusion-v2` & trained weights exist, but text dataset unfrozen (`200` rows) & prod photo `503`. |

**Takeaway on Slide:** *Only Deployment & CI/CD (`4.5 / 5`) reached near-complete production maturity; `3.0–4.0` scores transparently account for unfinished ML datasets, partial stories, and late audit findings.*

---

## S10. Overall Rating of Your Project (Out of 10)

### Overall Score: **7.5 / 10**

- **What Earned `7.5` Points:**
  - Live-deployed 4-role Gujarat emergency coordination platform (`Vercel` + `Render` + `Neon PostGIS`).
  - Verified security & transactional controls (`TOTP MFA`, `SELECT ... FOR UPDATE`, SHA-256 audit chain with `1,312` verified rows, `Bandit`/`CodeQL`/`Trivy`/`Gitleaks`).
  - Measured NFR & quality proof (`2,432` backend tests, `84.7%` mutation score, `9,371` live Apache JMeter staging requests, `95.3%` `k6` spike latency cut) plus real hosted ML models under strict human-in-the-loop isolation.
- **Why `2.5` Points Were Deducted:**
  - **`-0.8`**: Initial coordination confusion, dual prototype rework, earthquake seed cleanup, and two repository reorganisations.
  - **`-0.7`**: Unfrozen 3-scenario ML text dataset (`200` draft rows keeping `/triage` on rules) and disabled production photo analysis (`503`).
  - **`-0.5`**: Skipped real stakeholder interviews; `11` backlog & `31` partial stories (physical aid pickup, SMS/push alerts, exports).
  - **`-0.5`**: `89.2%` backend branch coverage (below `100%` target) plus open audit findings `D-19` (`X-Forwarded-For`) and `D-28` (`DISPATCH` permission check).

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
4. **Multi-Stage CD & Release Governance:** Commit-pinned `GHCR` images deploy to **Staging**, execute an automated end-to-end **smoke test gate** (`scripts/smoke.py`), and only then promote to **Production** alongside semantic release tagging (`v1.0.0`).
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
