# ResQ: Presentation Content (slides S1–S10)

Group 30. This is the content of the 5-minute presentation, in the slide order the course requires (S1–S10). For each slide it gives what is on the slide and the talking points for the presenter, with a time budget that keeps the talk inside 5 minutes. The slides are built in LaTeX (Beamer) from this content: source [slides/resq-presentation.tex](slides/resq-presentation.tex), output [slides/resq-presentation.pdf](slides/resq-presentation.pdf). Backup slides for the viva (architecture, deployment, incident state machine, testing summary, AI boundaries, repository workflow) follow S10. The live demo (10 minutes) follows [demo-script.md](../project/demo-script.md).

| Slide | Time |
|---|---:|
| S1 Title | 0:15 |
| S2 Group leader and task assignment | 0:40 |
| S3 Objectives | 0:30 |
| S4 Milestones | 0:30 |
| S5 Use cases and backlog | 0:35 |
| S6 Lessons learnt | 0:30 |
| S7 Achievements | 0:40 |
| S8 Mistakes | 0:25 |
| S9 Rating of artefacts | 0:20 |
| S10 Overall rating | 0:15 |
| **Total** | **4:40** |

---

## S1. Title

**On the slide:** ResQ: Disaster Response Coordination Hub for Gujarat · IT314 Software Engineering, Autumn 2026-27, Group 30 · leader and members · live URL https://it-314-software-project.vercel.app/ and the repository URL · the three supported scenarios (cyclone, industrial fire, urban flooding).

**Talking points:**

- ResQ connects four groups in one system: citizens who report, dispatchers who verify and dispatch, field teams who respond, and the public who need verified information.
- It is deployed and live; everything in the demo runs on that URL.

## S2. Group leader and task assignment

**On the slide:** the leader, and a table with every member's role and the sprint tasks they owned.

| Member | Role | Sprint tasks owned |
|---|---|---|
| Siddh *(leader)* | Tech lead, integration and release owner, CI/CD | S1-01, S1-02, S1-18, S1-19, S2-15, S2-16, S3-02, S3-12, S3-15, S3-18 |
| Zalak | Authentication, citizen backend, administration console, field backup and position sharing | S1-03, S1-04, S2-08, S2-13, S3-06, S3-16 |
| Nisarg | Field-team backend, dispatch state machine, recommendations, geo | S1-07, S1-11, S2-01, S2-02, S3-13, S3-14 |
| Shlok | Disaster Management module, payments and donations | S1-16, S2-10, S2-12, S3-11 |
| Janvi | Citizen and field frontend, accessibility, shared navigation | S1-05, S1-06, S2-04, S2-11, S3-03 |
| Tanishq | Database schema, public site, dispatcher UI, security fixes, testing reports | S1-08, S1-09, S2-03, S3-04 |
| Dhruv | QA and test lead | S1-17, S2-14, S3-01, S3-17 |
| Rudra | Alert and signal ingestion, English text analysis, help-need tags | S1-13, S1-15, S2-09, S3-09, S3-10 |
| Neeti | AI lead, session security, documentation | S1-10, S1-12, S2-05, S2-06, S3-05, S3-07 |
| Dhruvil | Image and multilingual text classifiers, fusion-v2 report classification | S1-14, S2-07, S3-08 |

**Talking points:**

- Work was split by module, with one owner per module. Changes reached `main` through pull requests reviewed by the leader (the single code owner) and gated by CI; in Buffer 3 the leader also applied some reviewed branches to `main` directly.
- Task IDs come from the sprint plan ([04-sprint-details.md](04-sprint-details.md)); what each member delivered is in the contribution document ([09-contribution.md](09-contribution.md)), which the leader hands to the instructor.

## S3. Objectives

**On the slide:**

1. Let citizens report cyclone, industrial-fire and urban-flooding incidents in Gujarat and follow them to closure.
2. Give dispatchers one console to verify, prioritise, dispatch and close, with every decision made and recorded by a human.
3. Close the loop with field teams in real time: acknowledge, progress, backup, position, completion.
4. Keep the public informed without exposing personal data: verified map, alerts, shelters, safety guidance.
5. Build it as a production-style system: tested, secured, audited and continuously deployed.

Side box, design rules: AI is advisory only; every state change is in a hash-chained audit log; public coordinates are rounded to 4 decimals with no reporter data; simulated feeds and sandbox payments are labelled.

**Talking points:**

- Objective 2 is the core: the AI can suggest, but only a human verifies, prioritises, dispatches or closes, and each of those decisions is audited.
- Objective 5 is why the project has CI/CD, security scanning and measured testing, not just features.

## S4. Milestones

**On the slide:** a timeline of Sprint 0 (11 Sep – 29 Oct), Sprint 1 (30 Oct – 4 Nov), Sprint 2 (7 – 12 Nov), Sprint 3 (15 – 22 Nov) and Buffer 3 (23 Nov – 3 Dec), with buffers 1 and 2 after Sprints 1 and 2, and the number of stories delivered per period (27, 17, 36, 46, 3).

- **Sprint 0:** SRS, 119 stories, schema, CI/CD, staff MFA, DM core, mid-evaluation.
- **Sprint 1:** the real core loop: report → verify → public map.
- **Sprint 2:** field teams, recommendations, AI triage, ingestion, donations.
- **Sprint 3:** payment hardening, sessions, admin console, security review, load test.
- **Buffer 3:** report classification, help-need tags, field position sharing, testing reports, release.

**Talking points:**

- Sprint 0 was long because it covered requirements, design and the delivery pipeline before the course's sprint calendar; Sprints 1–3 were one week each.
- Each sprint had a class and a sequence diagram ([04-sprint-details.md](04-sprint-details.md)); the buffers absorbed integration and fixes.

## S5. Use-case diagram and backlog by sprint

**On the slide:**

- Left: the use-case diagram, with five human actors (Public visitor, Citizen, Dispatcher, Field Responder, Administrator) and four external systems.

  ![Use-case diagram](diagrams/png/use-case.png)
- Right: stories delivered per sprint (S0 27 · S1 17 · S2 36 · S3 46 · Buffer 3 3) and the backlog status: **99 done, 31 partial, 11 backlog** of 141 stories in 18 epics; 69 functional requirements, of which 48 done, 15 partial and 6 not built.

**Talking points:**

- The mid-evaluation backlog had 119 stories in 16 epics; 22 stories and 2 epics (field teams, external alerts) were added as the system grew.
- Partial and backlog items are not hidden: each one, with the reason, is in [08-requirements-not-implemented.md](08-requirements-not-implemented.md).

## S6. Lessons learnt

**On the slide:**

- Freeze the database contract and API first. Shared migrations on Day 1 of each sprint unblocked the whole team.
- A strict state machine plus row locks, with an audit trail in the same transaction, is what makes "human in the loop" provable.
- ML depends on data. Labelling is the critical path, so start it in Sprint 0, not Sprint 1.
- A CD pipeline that smoke-tests staging before production catches real deployment mistakes. Our pipeline once reported success with nothing deployed (defect D-01).
- Small pull requests merged daily beat large catch-up merges in the buffer.
- Measure, then optimise. The load test found the 1,000-row public map default; a bounded limit cut spike p95 on the public map from 424 ms to 20 ms.

**Talking points:**

- Pick two to explain: the audit-in-the-same-transaction rule (a decision and its audit row either both happen or neither does), and the load-test fix (measured before and after).

## S7. Achievements

**On the slide:**

- **Product:** end-to-end flow live (report → verify → recommend → dispatch → field progress → close → public map); field app with backup requests, decisions and opt-in position sharing; real SACHET (NDMA) alerts for Gujarat with a human-gated promotion step; advisory AI (triage, photo analysis, multi-modal report classification, help-need tags in five languages); citizen UI in English, Hindi and Gujarati.
- **Quality (measured 30 Nov):** 2,432 backend tests (987 against PostGIS), all passing, with 96.0% statement and 89.2% branch coverage; 642 AI-service tests; 37 Playwright tests in 11 specs; mutation score 84.7% of 3,787 mutants on 15 critical modules; Argon2id + TOTP MFA, permissions checked against the database on every request, hash-chained audit log, security scanners in CI; payments that never show false success (signed verification, replay-safe webhook).

**Talking points:**

- The numbers are measured, not targets: the testing reports in `docs/quality/` give the command, environment and date of each.
- Security is part of the design: a revoked session or a removed permission takes effect on the next request, because the user is reloaded from the database every time.

## S8. Mistakes

**On the slide:**

- Two parallel prototypes (localStorage/SQLite and the real backend) cost time to reconcile in Sprint 0.
- The text-model target (macro-F1 ≥ 0.75 on our three scenarios) was missed; triage ships on a transparent rules baseline.
- Catch-up merges in the buffers instead of small daily pull requests.
- The mid-evaluation documents were deleted in a repository clean-up and had to be restored.
- Sign-offs, rehearsals and release tags were left to the last buffer.
- Rate limiting trusts the forwarded client address; found in the final audit (defect D-19).

**Talking points:**

- The AI miss was handled honestly: the rules baseline is labelled as such, and the model loader is ready for a trained model.
- The final audit and the new tests found defects (D-19, D-28); they are recorded with owners rather than hidden.

## S9. Rating of software artefacts (0–5)

| Artefact | Rating | Why |
|---|---|---|
| Requirements (SRS, FR/NFR) | 4.5 | Complete and traced; v2 reconciles every requirement with what was built |
| User stories and backlog | 4.5 | 141 stories with acceptance criteria, status and delivered sprint |
| Design (system, object, UML) | 4 | Class and sequence diagrams for every sprint; contracts documented |
| Source code | 4.5 | Layered, linted, reviewed through pull requests |
| Testing | 4 | Unit, system, GUI, mutation, load and static testing reports with measured results; 89% branch coverage, not the 100% target |
| Deployment / DevOps | 4.5 | CI quality gate, staging smoke gate before production |
| AI components | 3 | Advisory design is sound; model quality is below the target |

**Talking points:**

- The lowest ratings are where the evidence is weakest: AI model quality and the coverage gap to 100%.

## S10. Overall rating of the project (out of 10)

**8 / 10**. Earned by a complete, secure and deployed coordination loop with honest labelling of what is simulated and what is advisory. Lost for AI model quality below the target, and the backlog and partial items in [08-requirements-not-implemented.md](08-requirements-not-implemented.md).

**Talking points:**

- Hand over to the live demo: citizen report → dispatcher verification → dispatch → field progress → public map.

---

## After the slides

- **Live demo (10 min):** following [demo-script.md](../project/demo-script.md).
- **Git repository walkthrough:** branches and fork pull requests; the pull request template; the CI Quality Gate that blocks a merge (lint, tests on PostGIS, security scans); CD to staging, a smoke test, then production; the issue forms; Conventional Commits.

## Likely viva questions

| Question | Short answer (with evidence) |
|---|---|
| How is "human in the loop" enforced, not just promised? | AI output is stored apart from the incident (`ai_recommendations`, `incident_classifications`) and never writes to it. A suggestion changes an incident only when a dispatcher applies it with a reason and the current version; that decision is audited. Tested in `test_dm_ai_branches.py` (an applied decision never changes the status). |
| How do you stop two dispatchers from allocating the same team? | `SELECT ... FOR UPDATE` on the resource row inside one transaction; four concurrent allocations give one `201` and three `409 RESOURCE_CONFLICT` (`test_dispatch.py`). |
| How can you prove the audit log was not edited? | Each row stores the SHA-256 hash of the previous row; database triggers refuse `UPDATE` and `DELETE`; `python -m app.cli verify-audit` recomputes the chain (1,312 records verified after the full test run). |
| Why is coverage not 100%? | Backend 96.0% statements, 89.2% branches. The rest is mostly operator CLI commands, rare third-party answer shapes and checks the API cannot reach; listed in [unit-testing.md](../quality/unit-testing.md) section 6. |
| How good are the AI models? | Image classifier: accuracy 0.839, macro-F1 0.815 on the MEDIC test split. The text-model target (macro-F1 ≥ 0.75 on our scenarios) was not met, so triage uses labelled rules. Help-need tags: blind micro-F1 0.79 on a Gujarat check set. |
| How is personal data protected on the public map? | Only verified incidents are public, coordinates are rounded to 4 decimals in SQL, and no reporter field is returned (`test_public_api.py`). |
| What would you fix first with more time? | D-19 and D-28 (rate-limit key and the missing `DISPATCH` permission on reservations), then the citizen physical-aid form (NU-FR-10) and a trained text model. |
| How is it deployed? | Frontend on Vercel, backend and AI service on Render from images in GHCR, database on Neon PostgreSQL 16 with PostGIS; CD deploys staging, runs the smoke test, then production. |
