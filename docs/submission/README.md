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
| 10 | Presentation content (slides S1–S10) and the LaTeX Beamer slides built from it | [10-presentation-slides.md](10-presentation-slides.md), [slides/resq-presentation.pdf](slides/resq-presentation.pdf) (source [resq-presentation.tex](slides/resq-presentation.tex)) |
| 11 | Other artifacts (links, mid-evaluation files, UI/UX, AI, operations) | [11-other-artifacts.md](11-other-artifacts.md) |
| 12 | Requirements and agile planning report v2: what changed since the initial scope, the mid-evaluation open decisions, and the full conflict register (CR-01 to CR-68) | [12-requirements-planning-report-v2.md](12-requirements-planning-report-v2.md) |
| — | UML sources (PlantUML) and rendered PNGs | [diagrams/](diagrams/) |

## Testing & quality artifacts

The testing and quality assurance reports live in [`docs/quality/`](../quality/):

| Testing deliverable | Report | Scope |
|---|---|---|
| Test suite reference & index | [testing.md](../quality/testing.md) | Pytest, PostGIS fixtures, smoke/scenario runners, RBAC matrix |
| Static testing | [static-testing.md](../quality/static-testing.md) | Ruff, mypy, Bandit, Semgrep, pip-audit, npm audit, Trivy, Gitleaks, Hadolint, Radon, Vulture |
| Unit & white-box testing | [unit-testing.md](../quality/unit-testing.md) | 2,432 backend tests (96.0% statements, 89.2% branches) and 642 AI-service tests; state-machine path tests |
| System & black-box testing | [system-testing.md](../quality/system-testing.md) | Equivalence partitioning, boundary value analysis, and acceptance test cases |
| GUI testing (Playwright) | [gui-testing.md](../quality/gui-testing.md) | 34 browser UI tests in 8 specs (accessibility, XSS, responsive) + 3 full-stack scenario specs |
| Mutation testing | [mutation-testing.md](../quality/mutation-testing.md) | `mutmut 3` across 3,787 mutants (64.2% → 84.7% kill rate) |
| Load & performance testing | [load-test.md](../quality/load-test.md) | k6 multi-profile suite (`smoke`, `load`, `stress`, `spike`, `soak`) with before/after fixes |
| Non-functional testing | [non-functional-testing.md](../quality/non-functional-testing.md) | Performance, security, reliability, usability/WCAG, compatibility, maintainability |
| Security, RBAC & privacy review | [security-review.md](../quality/security-review.md) | Role matrix, PII truncation, CSRF, payment tamper/replay, CI scan gates |

## Guideline checklist

| Guideline item | Covered by | State |
|---|---|---|
| Complete, consistent, correct, unambiguous FR/NFR, use cases and user stories | 01, 01b, 02, 03, 12 | Done |
| Sprint details, each sprint with sequence and class diagram | 04 | Done |
| System design (combined for all implemented sprints) | 05 | Done |
| Object design | 06 | Done |
| Unit testing (white-box, Pytest coverage) | [unit-testing.md](../quality/unit-testing.md), [testing.md](../quality/testing.md) | Done; 96.0% statement and 89.2% branch coverage, short of the 100% target (gap listed in unit-testing.md section 6) |
| System testing (black-box & acceptance test cases) | [system-testing.md](../quality/system-testing.md) | Done |
| GUI testing (Playwright E2E) | [gui-testing.md](../quality/gui-testing.md) | Done |
| Mutation testing | [mutation-testing.md](../quality/mutation-testing.md) | Done |
| Non-functional testing (load, security, usability, reliability) | [non-functional-testing.md](../quality/non-functional-testing.md), [load-test.md](../quality/load-test.md), [security-review.md](../quality/security-review.md) | Done |
| Static testing | [static-testing.md](../quality/static-testing.md) | Done |
| Source code | Repository root | Done |
| Design document (class, sequence, activity, state) | 07 | Done |
| Requirements not completed or implemented | 08 | Done |
| Other artifacts (UI/UX, wireframes, test files and reports) | 11 | Done |
| Presentation content (slides S1–S10) | 10, `slides/resq-presentation.pdf` | Done |
| Contribution document | 09 | Done |
| Live deployment URL | 11 | Done |
