# ResQ: Supporting Engineering Artifacts, UI/UX & Verification Overview

| Field | Detail |
|---|---|
| **Project** | ResQ — Disaster Response Coordination Hub (DRCH) for Gujarat |
| **Course / Institution** | IT314 Software Engineering · DA-IICT (Autumn 2026–27) |
| **Group / Instructor** | Group 30 (Leader: Siddh Shah) · Instructor: Prof. Saurabh Tiwari |
| **Document** | 11 · Other Supporting Artifacts (Deployment Links, UI/UX Specifications, AI Evaluation & Quality Verification Index) |
| **Release** | v1.0.0 |

This document consolidates the supporting technical, UI/UX, AI/ML evaluation, operations, and quality assurance deliverables that complement the core SRS, design, and sprint documents of ResQ `v1.0.0`.

## 1. Live System & Deployment Endpoints

| Item | Detail |
|---|---|
| **Live Web Application (Production)** | https://it-314-software-project.vercel.app/ |
| **Backend Health Endpoint** | `https://it314-software-project-backend1.onrender.com/api/v1/health` *(free tier instance: cold-start wake-up can take up to 60 seconds)* |
| **Source Repository** | https://github.com/Siddhcreator-1706/IT314_Software_Project |

## 2. Mid-Evaluation Baseline Reconciliation

The four baseline documents submitted at mid-evaluation (*SRS Revised v1*, *User Stories Workbook v5*, *Planning Report 1*, and the initial *21-table ER Diagram*) were formally reconciled against the final `v1.0.0` implementation and superseded by **Documents 01, 01b, 03, 04, 05, and 12**. Every delta and resolved open question (`CR-01`–`CR-68`) is detailed in **Document 12: Requirements & Agile Planning Report v2**.

## 3. Architecture & Data Specifications

| Artifact | Scope & Summary |
|---|---|
| **System Architecture Reference** | End-to-end 3-tier Next.js BFF + FastAPI + Neon PostGIS runtime topology, human-in-the-loop AI boundaries, and security posture |
| **REST API Contracts Specification** | Full HTTP contract definitions under `/api/v1` and uniform error envelope `{"error": {"code", "message", "details"}}` |
| **Entity–Relationship Schema (`36` Tables)** | Database schema derived across SQL migrations `01`–`22` (`36` persistent tables, `58` foreign keys, hash-chain audit triggers) |
| **Environment Configuration Specification** | Exhaustive catalog of `48` runtime configuration keys across web, API, ingestion, payments, and AI services |
| **Related-Signal Matching Design** | Heuristic + spatial + temporal matching rules linking ingested social/alert signals to candidate incidents |
| **UML & Architectural Diagrams** | OMG UML 2.5.1 PlantUML diagram suite (`use-case`, `component`, `deployment`, `sprint0–3 class/sequence`, `activity`, `state`) in **Document 07** |

## 4. UI/UX Design & Frontend Component Inventory

Final brand identity and visual components were authored in Canva and Figma, while interactive screens were built directly in **Next.js 16 (App Router) + Tailwind CSS** across Citizen, DM Dispatcher, Field Responder, Admin, and Public portals:

- **Final UI Design (Figma):** https://www.figma.com/design/ZzlKswTbxLfFigcgPuRqeB/ResQ-AI-%E2%80%93--UI-Design?node-id=0-1&t=JEY5xiUaWzmuOVQe-1
- **Final Brand Logo & Kit (Canva):** https://canva.link/ucvxbga9eozfcsq
- **Logo Explorations (Figma):** https://www.figma.com/design/OUYiCRN7i2qyhmIMtEB4nu/Untitled?node-id=2-28&t=JC7crLJumqo4O0KE-1

| UI Module Area | Key Implemented Components | Functional Role |
|---|---|---|
| **Design System & Navigation** | `ui.tsx`, `badges.tsx`, `charts.tsx`, `Brand.tsx`, `UnifiedSiteHeader.tsx` | Shared buttons, severity/status pills, DM analytics charts, radar emblem, and persistent role-aware header |
| **Auth & Internationalisation** | `AuthShell.tsx`, `SessionProvider.tsx`, `AuthenticatorQr.tsx`, `LanguageSelector.tsx`, `GoogleSignInButton.tsx` | HttpOnly session context, TOTP MFA QR setup, `EN / HI / GU` selector, and Google sign-in |
| **Citizen Portal** | `CitizenDashboardView.tsx`, `ReportPhotoPicker.tsx`, `EvidencePhotoField.tsx`, `InformationRequestReply.tsx`, `NotificationBell.tsx` | Incident reporting, metadata-stripped photo evidence upload, DM info replies, and notification tray |
| **Public Map & Guidance** | `PublicMap.tsx`, `PublicPage.tsx` | Gujarat-locked Leaflet map (`4`-decimal rounded public markers), `/safety`, `/about`, and `/how-to` pages |
| **Disaster Management (`/dm`)** | `LiveOperationsLayer.tsx`, `AlertsDrawer.tsx`, `RelatedSignalsPanel.tsx`, `ScenarioWalkthrough.tsx` | Live incident/team overlays, NDMA SACHET alerts drawer, signal matching cards, and incident triage/dispatch |
| **Staff & Administration (`/admin`)** | `AccountsDirectory.tsx`, `InviteAccountDialog.tsx`, `PendingInvitations.tsx`, `PermissionEditor.tsx`, `BulkActionBar.tsx`, `AdminNav.tsx` | Staff directory, invitations, granular DM permission editing (`DISPATCH`, `CLOSURE`, `MODERATOR`, etc.), and audit inspection |

## 5. AI & Machine Learning Documentation

| Artifact | Scope & Measured Results |
|---|---|
| **Rules Triage Model Card & Rules Spec** | Transparent fallback heuristic triage specifications (`/triage`), PII scrubbing, and negative/safety guardrails |
| **ML Evaluation & LLM Decision Report** | Evaluation harness metrics, threshold analysis, and formal decision keeping optional LLM summary generation disabled by default |
| **Vision & Multilingual Text Classifiers** | `ConvNeXt-Tiny` (`0.839` accuracy, `0.815` macro-F1 on MEDIC), quantized ONNX `IndicBERT`/`MuRIL`, 5-language help-need tagger (`0.79` blind micro-F1), and `fusion-v2` async worker |
| **Dataset Guidelines & Adversarial Results** | Annotation standards across `flood`, `fire`, `cyclone`, `other_disaster`, and robustness checks against invisible Unicode/HTML injection |

## 6. Verification, Quality Assurance & Operations Summary

| Verification / Operations Area | Scope & Measured Proof (`v1.0.0`) |
|---|---|
| **Unit & White-Box Testing** | `2,432` backend tests (`96.0%` statement / `89.2%` branch coverage) and `642` AI tests (`93.3%` branch coverage), including atomic dispatch state transitions and RBAC matrices |
| **System & Black-Box Testing** | Equivalence partitioning, boundary value analysis, idempotency conflict checks, and acceptance criteria verification |
| **GUI & Accessibility E2E (Playwright)** | `34` browser tests across `8` specs verifying keyboard-only citizen flows, contrast/WCAG labels, XSS resistance, mobile layout, and `3` full-stack scenario specs |
| **Mutation Testing (`mutmut 3`)** | Evaluated `3,787` mutants across `15` critical modules, improving mutant kill rate from `64.2%` to **`84.7%`** |
| **Load & Non-Functional Testing** | `k6` 5-profile suite (`300`-VU spike `p95` reduced **`95.3%`** from `423.6 ms` to **`20.1 ms`**) and live staging **Apache JMeter 5.6.3** verification (`9,371` requests across 6 profiles; **`0.011%`** overall error) |
| **Static Security & Dependency Analysis** | Blocking CI checks enforcing `Ruff`, `mypy`, `Bandit`, `CodeQL`, `Semgrep`, `pip-audit`, `npm audit`, `Trivy`, `Gitleaks`, and `Hadolint` |
| **Security, Privacy & Payments Review** | Argon2id + TOTP MFA + rotating refresh tokens, SHA-256 append-only `audit_logs` (`1,312` verified rows), `4`-decimal public coordinate redaction, and `HMAC-SHA256` signed Razorpay sandbox verification |
| **Release, Backup & Demonstration Runbooks** | Staging smoke-gate promotion (`GHCR` → `Render` + `Vercel`), guarded `pg_dump`/restore scripts, `10`-minute live demo runbook, and Defect List tracking (`D-19`, `D-28` open) |

## 7. Governance & Software Engineering Process Artifacts

- **PR & Issue Standardization:** Pull request template requiring `Summary`, `Related issue`, `Changes`, `Verification`, and `Checklist`, paired with structured Bug/Feature issue templates and Conventional Commits.
- **Automated Quality & Promotion Pipelines:** Multi-stage CI/CD workflows enforcing blocking test/security gates before staging smoke verification, production promotion, and semantic release tagging (`v1.0.0`).
