# ResQ: Consolidated Work Summary (Main & Submission Branch)

Group 30 (IT314 Software Engineering, DA-IICT). This document summarises all substantive features, infrastructure, quality engineering, documentation, and branch deliverables built across **`main`**, the final submission branch (**`docs/final-documentation`**), and open feature branches as of 3 December 2026. Minor patches (typo fixes, whitespace/formatting edits, trivial style nudges, and merge commits) are intentionally omitted.

## 1. Status Across Branches

| Stream | Scope Covered | Merge State |
|---|---|---|
| **`main`** | Core backend, Neon PostgreSQL/PostGIS schema (`01`–`21`), Citizen/DM/Field/Public portals, SACHET/social ingestion, Sandbox/Razorpay payments, hosted ML models, `fusion-v2` pipeline, `mutmut` mutation testing, `k6` capacity suite, CI/CD, semantic releases | Merged & deployed |
| **`docs/final-documentation`** *(this branch)* | 9 new backend branch-coverage suites (`79.8% → 89.2%`), **Apache JMeter 5.6.3** live staging NFR suite (`9,371` samples), migration `22_remove_earthquake_data.sql` + ER update, `.vs`/`.vscode`/Playwright/LaTeX `.gitignore` hygiene, full IT314 submission set (`01`–`12`), PlantUML & Mermaid diagrams, redesigned non-overlapping slide deck (`.tex`/`.pdf`, `.pptx`), doc consolidation | Active submission branch |
| **`origin/feat/intelligent-signal-clustering`** | Multi-alarm signal clustering with merge and ignore (`22_signal_clustering.sql`, `signal_matching.py`, DM signals router, `RelatedSignalsPanel` UI, cluster tests) | Unmerged feature branch |
| **`dhruv/feature/admin-account-security`** | Additional administrator account and security management UI/backend work | Unmerged feature branch |

---

## 2. Core Platform & Feature Delivery (`main`)

### Database, Geospatial & Audit Core

- Designed BCNF-normalised Neon PostgreSQL 16 + PostGIS schema across **36 tables** and **58 foreign-key relationships** (`er-diagram.md`, `backend/db/migrations/`).
- Enforced strict **Gujarat geofencing** on citizen intake (`ST_Within` against state/district polygons) with a startup PostGIS boundary RAM cache, rejecting out-of-region reports and restricting scenarios cleanly to `cyclone`, `industrial_fire`, and `urban_flooding`.
- Built an append-only, **SHA-256 hash-chained audit log** (`audit_logs`) with database triggers blocking `UPDATE` and `DELETE` (`1,312` records cryptographically verified via `python -m app.cli verify-audit`).
- Separated optional demo seed incidents (`backend/db/seeds/optional/`) from core reference seeds and removed unused views/columns (migration `19`).

### Authentication, RBAC & Administration Console

- Implemented application-managed authentication with **Argon2id** and hardened PBKDF2 legacy paths, mandatory **TOTP MFA** for DM and Field accounts, Google OAuth sign-in, forgot/reset password, email invitations, account lockout (`5` failures for `15` min), and `token_version` revocation.
- Added **rotating refresh-token sessions** (`15_refresh_tokens.sql`) enforcing per-role idle, absolute, and max active device limits, plus silent reload recovery against slow cold starts.
- Built the dedicated **`/admin`** console: staff account directory, attention banners, bulk disable/sign-out actions, permission/detail editing, active session counts, per-account audit history, CSV export, system status page, and non-interactive `create-admin` / `reset-mfa` CLI provisioning.

### Citizen Portal & Privacy-Safe Public Experience

- Built the Next.js 16 BFF + React 19 citizen flow (`httpOnly` cookies, removing browser `localStorage` tokens): registration, login, Gujarat-validated incident reporting with mandatory `Idempotency-Key`, readable status timeline, info-request replies (with corrected coordinates), owner-only photo uploads (canvas previews + EXIF/metadata stripping into `evidence_blobs`), withdrawal requests, account deletion, and email copies.
- Added complete **trilingual i18n (`English`, `Hindi`, `Gujarati`)** across citizen dashboards, helpline strips, and map summaries (`citizenI18n.ts`), plus WCAG keyboard navigation and contrast polish.
- Delivered the Gujarat-locked **Public Map** (rounding coordinates to `4` decimal places with zero reporter PII), district/scenario/bbox filtering, active alerts overlay, relief shelter directory, `/about`, `/how-to`, and NDMA/GSDMA `/safety` guidance with smooth `0.2s` page transitions.

### Disaster Management & Field Operations

- Delivered the `/dm` workspace with live operational map, incident verification/priority/closure/reopen workflows guarded by optimistic version concurrency (`409 VERSION_CONFLICT`), internal notes, agency directory management, wording-similarity duplicate candidates, and CSV queue exports.
- Built a unified dispatch state machine (`app/services/dispatch.py`) shared between DM and Field APIs, preventing double-allocation via **`SELECT ... FOR UPDATE`** row locks (`409 RESOURCE_CONFLICT`) and automatic escalation of overdue requests (`DISPATCH_ACK_TIMEOUT_MINUTES = 15`).
- Implemented the spatial team-ranking recommendation engine (`ST_Distance` + capability weights + `EXPLAIN` tuning).
- Added the fourth **Field Responder** role (`FIELD_TEAM`) with strict team isolation (`404` stealth responses on foreign assignments), guided progression (`EN_ROUTE → ON_SCENE → DELAYED → COMPLETED`), filing-team-scoped backup requests, and opt-in live team position sharing (`21_team_position_time.sql`).

### External Ingestion, Payments & Advisory AI / ML

- **Ingestion:** Built the NDMA **SACHET CAP** adapter (`If-None-Match` caching, multi-area parsing, `is_fallback` tagging), Google News & Bluesky social adapters, opt-in replay feed (`social_replay.jsonl`), adversarial sanitisation stripping invisible characters/links, and DM signal promotion/dismissal.
- **Donations & Payments:** Implemented `PaymentGateway` (`MockGateway` sandbox default + Razorpay Checkout test mode), signed webhooks, idempotent order creation, server-side cancel/expiry (`30` min), DM failure-reason oversight, and citizen donation receipts (labelled non-monetary sandbox flow).
- **ML Models & Advisory AI:** Separated all AI outputs strictly into advisory tables (`ai_recommendations`, `incident_classifications`). Hosted `ConvNeXt-Tiny` vision (`0.839` acc) and `IndicBERT` / `MuRIL` (ONNX INT8) classifiers under `models/`; shipped rules-based `/triage` (with prompt-hardened optional LLM summaries), 5-language `/analyze-needs` tagging stored on social signals, and the 3-phase asynchronous **`fusion-v2` report classification pipeline** (`20_incident_classifications.sql`, `SKIP LOCKED` worker, backoff retries, stale-job sweep workflow, capped auto-backfill, and read-only DM report card).

---

## 3. Quality, Security, Testing & Performance Engineering

- **Unit, Integration & Coverage (`96.0%` Stmt / `89.2%` Branch):** Reached `2,432` backend tests (`987` PostGIS-backed via per-session `TEST_DB_CLONE=1`) + `642` AI-service tests (`93.3%` branch) across core APIs, payments webhooks, SACHET ingestion, state machines, and RBAC matrix validation. Nine targeted test suites added on `docs/final-documentation` raised backend branch coverage from `79.8%` to `89.2%` and isolated test settings from host environments.
- **Mutation Testing (`84.7%` Kill Score):** Executed `mutmut 3` across `15` business-critical backend modules (`3,787` generated mutants), raising the mutation score from `64.2%` to **`84.7%`** (`3,205` killed + `1` timeout) via `scripts/mutation_test.sh`.
- **GUI & Scenario Automation:** Verified `34` Playwright browser E2E specs covering WCAG keyboard flows, XSS mitigation in map popups, trilingual citizen dashboard parity, mobile responsiveness (`375px` / `1280px`), navigation consistency, and end-to-end smoke & cyclone scenario runners (`scripts/smoke.py`).
- **Load, Stress & Live Staging NFR Suites:**
  - Built the 5-profile Dockerized **k6** capacity suite (`smoke`, `load`, `stress`, `spike`, `soak`), resolving DB lock/serialisation bottlenecks so `300`-VU spike public-map p95 latency dropped **95.3%** (`423.6 → 20.1 ms` via `limit=200` on public incidents `#220` and `db.read_only()` on shelters `#219`), while `10,721` soak requests completed with `0%` errors.
  - Executed the **Apache JMeter 5.6.3** live staging verification suite (`ResQ_Performance_Testing.jmx`) on `docs/final-documentation` across all 6 profiles (`Smoke`, `Load`, `Stress`, `Spike`, `15`-min `Endurance`, `Volume`) totalling **`9,371` HTTP samples** (`0.00%` error across 5 profiles; `0.011%` overall; `6,114` endurance requests at `486 ms` avg).
- **Security & Reliability Hardening:** Fixed CodeQL DOM-XSS, CLI MFA clear-text logging, and ReDoS alerts; moved sync OAuth/webhook DB calls onto worker threads (`#207`); added `SAVEPOINT` protection on swallowed side statements (`#206`) and `5s` JWT leeway (`#214`); patched BusyBox/Kerberos/zlib container vulnerabilities; and removed legacy earthquake records from DB/seeds (migrations `18`, `22`).
- **CI/CD & Release Automation:** Enforced a blocking PR Quality Gate (`ruff` with bug/async/pylint rules, `mypy`, Bandit, Semgrep, Gitleaks, Trivy, `pip-audit`, `npm audit`, PostGIS tests, Playwright E2E), staging smoke-gated CD (`GHCR → Render + Vercel`), cancellation/skip failure guards, and automated semantic versioning (`release.yml`).

---

## 4. Documentation, Architecture & Final Submission Deliverables (`docs/final-documentation`)

- **Purpose-Folder Consolidation:** Reorganised `docs/` into clear domain folders ([README.md](../README.md)), folded superseded memos (`runbook-migration.md` into [release-runbook.md](../operations/release-runbook.md), `final-report-dispatch-field.md` into [final-report.md](final-report.md)), removed obsolete working notes, fixed `env-variables.md` & `ingestion-sources.md` consistency, and passed automated audits (`75` Markdown files, `0` broken links/lint/image findings).
- **Architecture & UML Diagrams:** Authored `13` rendered **UML 2.5.1 PlantUML** diagrams (`use-case`, per-sprint class/sequence, activity, deployment, component, state machines in `docs/submission/diagrams/`) alongside live **Mermaid** diagrams (`er-diagram.md`, `class-diagram.md`, `sequence-diagram.md`, `activity-diagram.md`, `state-diagram.md`).
- **IT314 Submission Package:** Reconciled full [SRS v2](../submission/01-requirements-srs-v2.md) (`69` FRs, `47` NFRs), [Detailed Specs](../submission/01b-detailed-requirement-specifications.md), [Use Cases](../submission/02-use-cases.md), [User Stories Backlog v6](../submission/03-user-stories-backlog.md) (`141` stories / `18` epics), [Sprint Details](../submission/04-sprint-details.md), [System](../submission/05-system-design.md) & [Object Design](../submission/06-object-design.md), [Not-Implemented Inventory](../submission/08-requirements-not-implemented.md), functionally grouped [Contribution Document](../submission/09-contribution.md), [Planning Report v2](../submission/12-requirements-planning-report-v2.md), and the redesigned non-overlapping **10-slide presentation** ([slides content](../submission/10-presentation-slides.md), PDF, and geometry-validated PPTX featuring the official ResQ logo).
- **Repository & Agent Alignment:** Cleaned `.vs`/`.vscode`, Playwright, and LaTeX build tracking rules in `.gitignore`, updated `AGENTS.md`, `.agents/rules/`, skills, and PR/issue templates to match implemented code.
