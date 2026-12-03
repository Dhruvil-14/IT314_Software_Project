# ResQ: Supporting Engineering Artifacts, UI/UX & Verification Overview

This document consolidates the supporting technical, UI/UX, AI/ML evaluation, operations, and quality assurance deliverables that complement the core SRS, design, and sprint documents of ResQ.

## 1. Live System & Deployment Endpoints

| Item | Detail |
|---|---|
| **Live Web Application (Production)** | https://it-314-software-project.vercel.app/ |
| **Backend Health Endpoint** | `https://it314-software-project-backend1.onrender.com/api/v1/health` *(free tier instance: cold-start wake-up can take up to 60 seconds)* |
| **Source Repository** | https://github.com/Siddhcreator-1706/IT314_Software_Project |

## 2. Architecture & Data Specifications

| Artifact | Scope & Summary |
|---|---|
| **System Architecture Reference** | End-to-end 3-tier Next.js BFF + FastAPI + Neon PostGIS runtime topology, human-in-the-loop AI boundaries, and security posture |
| **REST API Contracts Specification** | Full HTTP contract definitions under `/api/v1` and uniform error envelope `{"error": {"code", "message", "details"}}` |
| **Entity–Relationship Schema (`36` Tables)** | Database schema derived across SQL migrations `01`–`22` (`36` persistent tables, `58` foreign keys, hash-chain audit triggers) |
| **Environment Configuration Specification** | Exhaustive catalog of `48` runtime configuration keys across web, API, ingestion, payments, and AI services |
| **Related-Signal Matching Design** | Heuristic + spatial + temporal matching rules linking ingested social/alert signals to candidate incidents |
| **UML & Architectural Diagrams** | OMG UML 2.5.1 PlantUML diagram suite (`use-case`, `component`, `deployment`, `object-*` package/subsystem/aggregate class diagrams, `sprint0–3` class/sequence, `activity`, `state`) in **Document 06** and **Document 07** |

## 3. UI/UX Design & Frontend Component Inventory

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
| **Disaster Management (`/dm`)** | `LiveOperationsLayer.tsx`, `AlertsDrawer.tsx`, `RelatedSignalsPanel.tsx`, `IncidentClustersPanel.tsx`, `ScenarioWalkthrough.tsx` | Live incident/team overlays, NDMA SACHET alerts drawer, signal matching & `/dm/signals` help-need analysis, advisory incident cluster actions (`MERGE`/`LINK`/`DISMISS`), and incident triage/dispatch |
| **Staff & Administration (`/admin`)** | `AccountsDirectory.tsx`, `InviteAccountDialog.tsx`, `PendingInvitations.tsx`, `PermissionEditor.tsx`, `BulkActionBar.tsx`, `AdminNav.tsx` | Staff directory, invitations, granular DM permission editing (`DISPATCH`, `CLOSURE`, `MODERATOR`, etc.), and audit inspection |

## 4. AI & Machine Learning Documentation and Quantitative Results

All AI/ML components operate strictly under **human-in-the-loop isolation** (`ai_recommendations` and `incident_classifications` are separate advisory tables that never modify operational incident records automatically).

### 4.1 Model Inventory & Production Configuration

| Component | Architecture / Engine | Hosting & Model Artifact | Operational Status |
|---|---|---|---|
| **Rules Triage (`/triage`)** | `drch-triage-v1-rules` + PII scrub + guardrails (`LLM_ENABLED` off by default) | `ai-workers/` FastAPI on Render | **Active in production** (scenario text training data stalled at `200` draft rows) |
| **Multimodal Fusion (`fusion-v2`)** | `SKIP LOCKED` async queue fusing image (`0.45`), text (`0.35`), citizen prior (`0.20`) | `backend/app/services/classification/` | **Deployed, `CLASSIFIER_MODE=off` by default**; read-only review card on `/dm/incidents/[id]` |
| **Disaster Image Classifier** | `ConvNeXt-Tiny` (`224×224`, 7 CrisisNLP MEDIC classes) | `https://it314-software-project-dktp.onrender.com` (`Dhruvil-14/disaster-classifier`) | Hosted on Render; disabled in backend prod (`AI_IMAGE_SERVICE_URL` unset → `503 AI_PHOTO_UNAVAILABLE`) |
| **Multilingual Text Classifier** | `IndicBERT` ONNX dynamic `INT8` (`max_length=160`, `386.6 MB` peak RSS) | `https://it314-software-project-text-classifier.onrender.com` (`Dhruvil-14/indicbert-disaster-api`) | Hosted prototype on Render; free-tier RAM (`512 MB`) excludes heavier `MuRIL` (`237M` params) |
| **Multilingual Text (Research Bench)** | `MuRIL` (`google/muril-base-cased` fp32) | Hugging Face `Dhruvil-14/muril_disaster_classifier` | Local CPU benchmark only (exceeds `512 MB` free-tier Render RAM limit) |
| **English Crisis Text (`/analyze-text`)** | `resq-english-crisis-text-v1` (TF-IDF + Logistic Regression) & HumAID `BERTweet` | `models/text_model/` (`TEXT_MODEL_DIR`) | Optional relevance & humanitarian info heads; `NOT_TRAINED` for 3 Gujarat scenarios |
| **5-Language Help-Need Tagger (`/analyze-needs`)** | Multilingual keyword + negation guardrails (`~600` terms) + optional English heads | `ai-workers/service/multilingual_text.py` | Tags `water`, `food`, `medical_help`, `shelter`, `search_and_rescue` in `EN / HI / GU` & Romanised forms |

### 4.2 Vision & Text Classifier Benchmarks

| Model / Experiment | Evaluation Dataset & Split | Accuracy | Macro-F1 | Per-Class / Per-Language Highlights & Limits |
|---|---|---:|---:|---|
| **ConvNeXt-Tiny** *(Checkpoint Eval)* | CrisisNLP MEDIC held-out test (`3,195` images, `7` classes) | `0.8391` | `0.8153` | Best classes: `fire` (`0.91`), `not_disaster` (`0.90`), `flood` (`0.87`), `landslide` (`0.86`), `earthquake` (`0.85`); weakest: `other_disaster` (`0.59`), `hurricane` (`0.72`) |
| **ConvNeXt-Tiny** *(API Eval)* | MEDIC test split via FastAPI (`3,192 / 3,195` succeeded) | `0.8396` | `0.8160` | Weighted-F1 `0.8374`; API latency: **`124.91 ms` mean**, `117.58 ms` median, **`177.51 ms` p95** |
| **MuRIL** *(Local CPU fp32)* | Collected multilingual tweets (`512` rows: `hi`, `gu`, `hinglish`, `gu_roman`) | `0.791` | `0.814` | Per-language accuracy: `hi` `0.867`, `gu` `0.844`, `hinglish` `0.750`, `gu_roman` `0.700` |
| **IndicBERT ONNX INT8** *(Live API)* | Same `512`-row held-out test (`512 / 512` succeeded; `15,000`-row synthetic train) | `0.658` | `0.659` | Weighted-F1 `0.650`; `hi` `0.805`, `gu` `0.813`, `hinglish` `0.537`, `gu_roman` `0.475`; F1 by class: `Non-Disaster` `0.713`, `Fire` `0.703`, `Earthquake` `0.667`, `Cyclone` `0.634`, `Flood` `0.578` |
| **English Crisis Text** (`resq-english-crisis-text-v1`) | Appen Disaster Messages (Haiti/news train, Pakistan val, Sandy test) | `0.897` | `—` | Relevance accuracy `0.897` (`NOT_RELATED` recall `0.24`); `class_weight="balanced"` lifted Sandy category Macro-F1 **`0.138 → 0.249`**, Micro-F1 **`0.503 → 0.567`**, and Micro-recall **`0.417 → 0.625`** (`0`-F1 heads reduced `15/24 → 10/24`) |
| **HumAID BERTweet** *(Research Only, CC BY-NC-SA)* | `QCRI/HumAID-events` held-out (`6,008` test posts across Idai, Greece fires, Sri Lanka floods) | `0.8154` | `0.6954` | Outperformed TF-IDF baseline (`0.6694` acc, `0.5652` macro-F1); validation gate accepted `82.6%` of test posts at **`87.6%` accuracy** |

### 4.3 Multilingual Help-Need Tagger & Adversarial Guardrails

- **English Help-Need Quality (Appen Hurricane Sandy, `580` rows):** Combined F1 reached **`0.77`** (`food`, `280` positives), **`0.63`** (`water`, `44` positives), and **`0.50`** (`shelter`, `55` positives), while `medical_help` (`0.12`, `17` positives) and `search_and_rescue` (`0.10`, `10` positives) had sparse test support.
- **Gujarat 5-Language Check Set (`240` held-out rows):** Achieved **`0.79` blind micro-F1** (`gu_roman` `0.81`, `hi` `0.80`, `gu` `0.80`, `hinglish` `0.75`) on first pass and **`0.97` (`0.973`)** post-fix regression gate (`> 0.90` CI threshold), with post-review language-routing accuracy at `100%` (`EN`/`HI`/`GU`), `83%` (`hinglish`), and `82%` (`gu_roman`).
- **Adversarial & Prompt-Injection Hardening (`50` hostile posts, `12` attack categories):** Validated across `400` hostile LLM replies, `400` hostile classifier replies, and `300` `/triage` fallback combos (`100%` contained strictly inside allowed labels with zero incident mutations). Resolved `8` findings (`F-1`–`F-8`), including `<`/`>` LLM delimiter neutralization and zero-width Unicode removal prior to HTML/link sanitisation.

## 5. Verification, Quality Assurance & Operations Summary

| Verification / Operations Area | Scope & Measured Proof |
|---|---|
| **Unit & White-Box Testing** | `2,432` backend full-coverage run (`96.0%` statement / `89.2%` branch coverage; `2,488` backend tests collected after PR #238/#248/#249 + local Windows PostGIS log `2,258` passed / `89%` combined in `docs/quality/results/unit-testing-result.md`) and `642` AI tests (`93.3%` branch coverage) |
| **System & Black-Box Testing** | `50` black-box cases (`BB-01`–`BB-50`), `20` acceptance cases (`AT-01`–`AT-20`), and verified `391/391` PostGIS system run (`test_system_blackbox_acceptance.py` `7/7`, `test_scenario_dispatch_field_flow.py` `3/3`, `test_rbac_matrix.py` `381/381`) in `docs/quality/results/system-testing-result.md` |
| **GUI & Accessibility E2E (Playwright)** | `39` Playwright checks across `13` specs (`35` browser UI checks across `9` specs including `navbar-responsive-overlap.spec.ts` + `1` i18n check in `citizen-gujarati-dashboard.spec.ts` + `3` live-backend API scenario specs), with `34/34` core mocked-BFF UI log in `docs/quality/results/gui-testing-result.md` |
| **Mutation Testing (`mutmut 3`)** | Evaluated `3,787` mutants across `15` critical modules, improving mutant kill rate from `64.2%` to **`84.7%`** |
| **Load & Non-Functional Testing** | `k6` 5-profile suite (`300`-VU spike `p95` reduced **`95.3%`** from `423.6 ms` to **`20.1 ms`**) and live staging **Apache JMeter 5.6.3** verification (`9,371` requests across 6 profiles; **`0.011%`** overall error) |
| **Static Security & Dependency Analysis** | Blocking CI checks enforcing `Ruff`, `mypy`, `Bandit`, `CodeQL`, `Semgrep`, `pip-audit`, `npm audit`, `Trivy`, `Gitleaks`, and `Hadolint` |
| **Security, Privacy & Payments Review** | Argon2id + TOTP MFA + rotating refresh tokens, SHA-256 append-only `audit_logs` (`1,312` verified rows), `4`-decimal public coordinate redaction, and `HMAC-SHA256` signed Razorpay sandbox verification |
| **Release, Backup & Demonstration Runbooks** | Staging smoke-gate promotion (`GHCR` → `Render` + `Vercel`), guarded `pg_dump`/restore scripts, `10`-minute live demo runbook, and Defect List tracking (`D-19`, `D-28` open) |

## 6. Governance & Software Engineering Process Artifacts

- **PR & Issue Standardization:** Pull request template requiring `Summary`, `Related issue`, `Changes`, `Verification`, and `Checklist`, paired with structured Bug/Feature issue templates and Conventional Commits.
- **Automated Quality & Promotion Pipelines:** Multi-stage CI/CD workflows enforcing blocking test/security gates before staging smoke verification, production promotion, and semantic release automation.
