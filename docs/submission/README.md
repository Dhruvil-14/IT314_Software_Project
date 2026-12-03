# ResQ: IT314 final submission (Group 30)

This folder holds the Group 30 documents for the IT314 final evaluation, one file per document as the course guidelines require.

- **Live deployment:** https://it-314-software-project.vercel.app/
- **Repository:** https://github.com/Siddhcreator-1706/IT314_Software_Project

## Documents

| # | Document | File |
|---|---|---|
| 1 | Functional and non-functional requirements (SRS v2): Part A, status of every requirement | [01-requirements-srs-v2.md](01-requirements-srs-v2.md) |
| 1b | SRS v2 Part B: full specification of every FR and NFR | [01b-detailed-requirement-specifications.md](01b-detailed-requirement-specifications.md) |
| 2 | Use cases | [02-use-cases.md](02-use-cases.md) |
| 3 | User stories and product backlog (v6) | [03-user-stories-backlog.md](03-user-stories-backlog.md) |
| 4 | Sprint details: Sprint 0–3, each with class and sequence diagrams | [04-sprint-details.md](04-sprint-details.md) |
| 5 | System design (combined for all sprints) | [05-system-design.md](05-system-design.md) |
| 6 | Object design | [06-object-design.md](06-object-design.md) |
| 7 | Design document: class, sequence, activity and state diagrams | [07-design-diagrams.md](07-design-diagrams.md) |
| 8 | Requirements not completed or not implemented | [08-requirements-not-implemented.md](08-requirements-not-implemented.md) |
| 9 | Contribution document | [09-contribution.md](09-contribution.md) |
| 10 | Presentation content (slides S1–S10), LaTeX Beamer PDF and PowerPoint deck | [10-presentation-slides.md](10-presentation-slides.md), [slides/resq-presentation.pdf](slides/resq-presentation.pdf), [slides/resq-presentation.pptx](slides/resq-presentation.pptx) (sources [resq-presentation.tex](slides/resq-presentation.tex), [build_pptx.py](slides/build_pptx.py)) |
| 11 | Other artifacts (links, mid-evaluation files, UI/UX, AI, operations) | [11-other-artifacts.md](11-other-artifacts.md) |
| 12 | Requirements and agile planning report v2: what changed since the initial scope, the mid-evaluation open decisions, and the full conflict register (CR-01 to CR-68) | [12-requirements-planning-report-v2.md](12-requirements-planning-report-v2.md) |
| — | UML sources (PlantUML) and rendered PNGs | [diagrams/](diagrams/) |

## Exported submission PDFs (`pdf/`)

All final submission documents (covering requirements, use cases, backlog, sprints, design, testing suites, gaps, contributions, slides, and supporting artifacts) are compiled into standalone print-ready A4 PDFs under [`pdf/`](pdf/).

## Testing & quality deliverables (`docs/quality/` → `pdf/13`–`19`)

| Testing deliverable | Markdown Source | Submission PDF | Scope |
|---|---|---|---|
| Unit & white-box testing | [unit-testing.md](../quality/unit-testing.md) | `pdf/13-unit-whitebox-testing.pdf` | 2,432 backend tests (95.96% statements, 89.15% branches) and 642 AI-service tests; state-machine path tests; remaining gap list |
| System & black-box testing | [system-testing.md](../quality/system-testing.md) | `pdf/14-system-blackbox-testing.pdf` | Equivalence partitioning, boundary value analysis, and acceptance test cases |
| GUI testing (Playwright) | [gui-testing.md](../quality/gui-testing.md) | `pdf/15-gui-testing.pdf` | 34 browser UI tests in 8 specs (accessibility, XSS, responsive) + 3 scenario specs + i18n checks |
| Mutation testing | [mutation-testing.md](../quality/mutation-testing.md) | `pdf/16-mutation-testing.pdf` | `mutmut 3` across 3,787 mutants (64.2% → 84.7% kill rate) |
| Non-functional testing | [non-functional-testing.md](../quality/non-functional-testing.md) | `pdf/17-non-functional-testing.pdf` | Performance, live endurance/volume, security, reliability, usability/WCAG, compatibility, maintainability |
| Load & performance testing | [load-test.md](../quality/load-test.md) | `pdf/18-load-performance-testing.pdf` | k6 multi-profile suite + Apache JMeter 5.6.3 live staging runs (9,371 samples) |
| Static testing | [static-testing.md](../quality/static-testing.md) | `pdf/19-static-testing.pdf` | Ruff, mypy, Bandit, Semgrep, pip-audit, npm audit, Trivy, Gitleaks, Hadolint, Radon, Vulture |
| Test suite reference & security review | [testing.md](../quality/testing.md), [security-review.md](../quality/security-review.md) | — | Pytest fixtures, RBAC matrix, PII truncation, CSRF, CI scan policy |

## Guideline checklist

| Guideline item | Covered by | PDF Output | State |
|---|---|---|---|
| Complete, consistent, correct, unambiguous FR/NFR, use cases and user stories | 01, 01b, 02, 03, 12 | `pdf/01`, `01b`, `02`, `03`, `12` | Done |
| Sprint details, each sprint with sequence and class diagram | 04 | `pdf/04-sprint-details.pdf` | Done |
| System design (combined for all implemented sprints) | 05 | `pdf/05-system-design.pdf` | Done |
| Object design | 06 | `pdf/06-object-design.pdf` | Done |
| Unit testing (white-box, Pytest coverage) | [unit-testing.md](../quality/unit-testing.md) | `pdf/13-unit-whitebox-testing.pdf` | Done; 95.96% statement and 89.15% branch coverage documented with uncovered paths in section 6 |
| System testing (black-box & acceptance test cases) | [system-testing.md](../quality/system-testing.md) | `pdf/14-system-blackbox-testing.pdf` | Done |
| GUI testing (Playwright E2E) | [gui-testing.md](../quality/gui-testing.md) | `pdf/15-gui-testing.pdf` | Done |
| Mutation testing | [mutation-testing.md](../quality/mutation-testing.md) | `pdf/16-mutation-testing.pdf` | Done |
| Non-functional testing (load, security, usability, reliability) | [non-functional-testing.md](../quality/non-functional-testing.md), [load-test.md](../quality/load-test.md) | `pdf/17`, `18` | Done |
| Static testing | [static-testing.md](../quality/static-testing.md) | `pdf/19-static-testing.pdf` | Done |
| Source code | Repository root (`frontend/`, `backend/`, `ai-workers/`, `models/`) | — | Done |
| Design document (class, sequence, activity, state) | 07 | `pdf/07-design-diagrams.pdf` | Done |
| Requirements not completed or implemented | 08 | `pdf/08-requirements-not-implemented.pdf` | Done |
| Other artifacts (UI/UX, wireframes, test files and reports) | 11 | `pdf/11-other-artifacts.pdf` | Done |
| Presentation content (slides S1–S10) | 10, `slides/resq-presentation.pdf` | `pdf/10-presentation-slides.pdf` | Done |
| Contribution document | 09 | `pdf/09-contribution.pdf` | Done |
| Live deployment URL | 11 | `pdf/11-other-artifacts.pdf` | Done |
