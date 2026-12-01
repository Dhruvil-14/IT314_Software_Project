# ResQ: Other Artifacts

Group 30. This is an index of the supporting artifacts that are not separate submission documents.

## 1. Links

| Item | Value |
|---|---|
| Live deployment | https://it-314-software-project.vercel.app/ |
| Backend health (production) | `https://it314-software-project-backend1.onrender.com/api/v1/health` (free tier: the first request may take up to a minute to wake the service) |
| GitHub repository | https://github.com/Siddhcreator-1706/IT314_Software_Project |

## 2. Mid-evaluation submission (baseline)

The mid-evaluation SRS, story workbook, planning report and ER diagram are kept in git history (`b12ef62^:documents/`) rather than committed again. Their corrected successors, and the problems that made replacing them necessary, are listed in [12-requirements-planning-report-v2.md §0](12-requirements-planning-report-v2.md#0-mid-evaluation-baseline-and-what-replaced-it).

## 3. Design and architecture references

| Artifact | Where |
|---|---|
| Architecture reference | [docs/architecture/ARCHITECTURE.md](../architecture/ARCHITECTURE.md) |
| REST API contracts and the standard error format | [docs/architecture/api_contracts.md](../architecture/api_contracts.md) |
| ER diagram (generated, 36 tables) | [docs/architecture/er-diagram.md](../architecture/er-diagram.md) |
| Environment variables (names only) | [docs/architecture/env-variables.md](../architecture/env-variables.md) |
| Related-signal matching design | [docs/architecture/signal-matching.md](../architecture/signal-matching.md) |
| UML sources and images | [diagrams/](diagrams/) |
| Architecture class and sequence diagrams (Mermaid) | [class-diagram.md](../architecture/class-diagram.md), [sequence-diagram.md](../architecture/sequence-diagram.md) |

## 4. UI/UX

The final brand identity and logo components were designed in Canva and Figma, while UI screens and interactive components were implemented directly in code (Next.js App Router + Tailwind CSS) rather than in a separate wireframing tool:

- **Final UI Design (Figma):** https://www.figma.com/design/ZzlKswTbxLfFigcgPuRqeB/ResQ-AI-%E2%80%93--UI-Design?node-id=0-1&t=JEY5xiUaWzmuOVQe-1
- **Final Logo & Component Kit (Canva):** https://canva.link/ucvxbga9eozfcsq
- **Logo Designs & Explorations (Figma):** https://www.figma.com/design/OUYiCRN7i2qyhmIMtEB4nu/Untitled?node-id=2-28&t=JC7crLJumqo4O0KE-1
- **Exported SVG Assets in Repo:** `frontend/public/logo.svg`, `frontend/public/logo-dark.svg`, `frontend/public/logo-symbol.svg`, `frontend/src/app/icon.svg`
- **Page-by-Page Screen Guides:**
  - [Citizen and field guide](../guides/frontend-citizen-field-guide.md): sign-up and sign-in, report form, My reports, donations, field app.
  - [Dispatcher and public portal guide](../guides/frontend-dispatcher-public-guide.md): public map, DM console pages, admin console.

### Component inventory (`frontend/src/components/`)

| Module / Area | Key Components | Purpose |
|---|---|---|
| Design System & Navigation | `ui.tsx`, `badges.tsx`, `charts.tsx`, `Brand.tsx`, `navigation/UnifiedSiteHeader.tsx` | Shared buttons, cards, severity/status badges, analytics charts, brand logo rendering, and role-aware header |
| Auth & Internationalisation | `auth/AuthShell.tsx`, `auth/SessionProvider.tsx`, `auth/AuthenticatorQr.tsx`, `auth/LanguageSelector.tsx`, `GoogleSignInButton.tsx` | Shared session context, TOTP MFA QR setup, English/Hindi/Gujarati language switcher, and Google sign-in |
| Citizen Portal | `role-views/CitizenDashboardView.tsx`, `citizen/ReportPhotoPicker.tsx`, `citizen/EvidencePhotoField.tsx`, `citizen/InformationRequestReply.tsx`, `citizen/NotificationBell.tsx`, `ReportPhotos.tsx` | Incident dashboard, validated photo evidence upload, DM info-request reply flow, and notification alerts |
| Public Map & Information | `map/PublicMap.tsx`, `public/PublicPage.tsx` | Gujarat-locked interactive Leaflet map (with 4-decimal redacted coordinates) and public safety/updates layout |
| Disaster Management (`/dm`) | `dm/LiveOperationsLayer.tsx`, `dm/AlertsDrawer.tsx`, `dm/RelatedSignalsPanel.tsx`, `dm/ScenarioWalkthrough.tsx` | Live incident/dispatch operations overlay, NDMA SACHET alerts drawer, signal matching suggestions, and walkthroughs |
| Staff & Administration | `staff/AccountsDirectory.tsx`, `staff/InviteAccountDialog.tsx`, `staff/PendingInvitations.tsx`, `staff/PermissionChips.tsx`, `staff/PermissionEditor.tsx`, `staff/BulkActionBar.tsx`, `staff/NeedsAttention.tsx`, `staff/AdminNav.tsx` | Staff account management, invitations, granular DM permission toggling (`DISPATCH`, `CLOSURE`, `MODERATOR`, etc.), and queue oversight |

## 5. AI artifacts

| Artifact | Where |
|---|---|
| Model card (rules baseline) | [docs/ai/model-card.md](../ai/model-card.md) |
| Triage rules | [docs/ai/triage-rules.md](../ai/triage-rules.md) |
| Evaluation report and LLM decision | [docs/ai/evaluation-report.md](../ai/evaluation-report.md) |
| Text and image classifiers | [docs/ai/models.md](../ai/models.md), [docs/ai/text-model.md](../ai/text-model.md) |
| Dataset guideline and sources | [docs/ai/text-label-guideline.md](../ai/text-label-guideline.md), [docs/ai/text-dataset-sources.md](../ai/text-dataset-sources.md) |
| Saved evaluation results | [docs/ai/reports/](../ai/reports/) |

## 6. Operations and quality

| Artifact | Where |
|---|---|
| Release runbook (deploy, tag, rollback) | [docs/operations/release-runbook.md](../operations/release-runbook.md) |
| Migration and backup runbook | [docs/operations/runbook-migration.md](../operations/runbook-migration.md) |
| Ingestion sources memo | [docs/operations/ingestion-sources.md](../operations/ingestion-sources.md) |
| Demo script and rehearsal log | [docs/project/demo-script.md](../project/demo-script.md) |
| Final report (by module) | [docs/project/final-report.md](../project/final-report.md) |
| Security review | [docs/quality/security-review.md](../quality/security-review.md) |
| Load test | [docs/quality/load-test.md](../quality/load-test.md) |
| Static testing | [docs/quality/static-testing.md](../quality/static-testing.md) |
| Unit & white-box testing | [docs/quality/unit-testing.md](../quality/unit-testing.md) |
| System & black-box testing | [docs/quality/system-testing.md](../quality/system-testing.md) |
| GUI & Playwright E2E testing | [docs/quality/gui-testing.md](../quality/gui-testing.md) |
| Mutation testing | [docs/quality/mutation-testing.md](../quality/mutation-testing.md) |
| Non-functional testing | [docs/quality/non-functional-testing.md](../quality/non-functional-testing.md) |
| Defect list | [docs/quality/defect-list.md](../quality/defect-list.md) |
| Payment gateway findings | [docs/quality/payment-gateway-findings.md](../quality/payment-gateway-findings.md) |
| Test suite reference & index | [docs/quality/testing.md](../quality/testing.md) |

## 7. Repository process artifacts

- Pull request template: `.github/PULL_REQUEST_TEMPLATE.md`
- Issue forms: `.github/ISSUE_TEMPLATE/`
- CODEOWNERS: `.github/CODEOWNERS`
- CI, CD, CodeQL and ingestion cron: `.github/workflows/`
- Contribution guide: `CONTRIBUTING.md`
- Agent rules: `AGENTS.md`, `CLAUDE.md`, `.agents/rules/`, [AI workflow guide](../guides/AI_WORKFLOW.md)
