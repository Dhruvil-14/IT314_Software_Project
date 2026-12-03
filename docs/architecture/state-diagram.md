# DRCH State Diagrams & Lifecycle State Machines

This document specifies the discrete state machines and lifecycle transitions in the Disaster Response Coordination Hub (DRCH / ResQ) for the State of Gujarat. The diagrams represent the validated state machines enforced by the backend service layer, PostgreSQL schema constraints, and background workers.

## Source files used

- [common.py](../../backend/app/common.py) - Shared enumerations: `IncidentStatus`, `DispatchStatus`, `Priority`, `Scenario`
- [incidents.py](../../backend/app/services/incidents.py) - Incident state transitions (`TRANSITIONS`), optimistic version locking, and reopening logic (`reopen_target`)
- [dispatch.py](../../backend/app/services/dispatch.py) - Dispatch state transitions (`DISPATCH_TRANSITIONS`), progress milestones, and automated escalation
- [resources.py](../../backend/app/services/resources.py) - Concurrency-safe resource reservation and release rules
- [ingestion.py](../../backend/app/services/ingestion.py) - Source signal lifecycle and advisory pre-labelling
- [ai_provider.py](../../backend/app/services/ai_provider.py) - AI triage outcome status (`ai_rec_status`) and validation guardrails
- [worker.py](../../backend/app/services/classification/worker.py) - Fusion-v2 report classification job states, retry backoff, and stale sweep
- [donation_endings.py](../../backend/app/services/donation_endings.py) - Server-side donation endings, lazy TTL expiry, and late capture recovery
- [content.py](../../backend/app/routers/dm/content.py) - Safety content draft, approval, publishing, and archiving workflow
- [field.py](../../backend/app/routers/field.py) - Field backup `team_requests` creation and dispatcher decision workflow
- [01_schema.sql](../../backend/db/migrations/01_schema.sql) - Database enums: `incident_status`, `dispatch_status`, `ai_rec_status`, `signal_status`, `txn_status`, `content_status`
- [03_core_extensions.sql](../../backend/db/migrations/03_core_extensions.sql) - Dispatch progress milestones and signal table definitions
- [13_donation_endings.sql](../../backend/db/migrations/13_donation_endings.sql) - Donation `failure_reason` (`ABANDONED`, `GATEWAY_DECLINED`, `EXPIRED`) and constraints
- [20_incident_classifications.sql](../../backend/db/migrations/20_incident_classifications.sql) - Fusion-v2 `incident_classifications` job status and trigger constraints

---

## 1. Incident Lifecycle State Diagram

The following state diagram defines the formal state machine (`TRANSITIONS` and `reopen_target`) governing disaster incidents in [incidents.py](../../backend/app/services/incidents.py). Every transition enforces optimistic version locking (`version = version + 1`), appends an `incident_status_history` entry, and records an audit event.

```mermaid
stateDiagram-v2
    [*] --> Open

    state Open {
        [*] --> SUBMITTED : Report submitted / Signal promoted [Inside Gujarat, supported scenario]

        SUBMITTED --> NEEDS_INFORMATION : Request Info [Dispatcher rationale]
        NEEDS_INFORMATION --> SUBMITTED : Citizen Reply [Message or corrected location]
        NEEDS_INFORMATION --> NEEDS_INFORMATION : Request Info Again [Dispatcher rationale]

        SUBMITTED --> VERIFIED : Verify [Priority assigned + rationale]
        NEEDS_INFORMATION --> VERIFIED : Verify [Priority assigned + rationale]

        SUBMITTED --> REJECTED : Reject [Dispatcher rationale]
        NEEDS_INFORMATION --> REJECTED : Reject [Dispatcher rationale]

        VERIFIED --> DISPATCHED : Field Unit EN_ROUTE [Parent incident updated to DISPATCHED]
        VERIFIED --> RESOLVED : Resolve [No active dispatches + rationale]
        DISPATCHED --> RESOLVED : Resolve [All dispatches terminal + rationale]
    }

    Open --> CLOSED : Close [CLOSURE permission, no open dependencies or override rationale]

    CLOSED --> VERIFIED : Reopen [Closed from RESOLVED or VERIFIED with verified_priority]
    CLOSED --> DISPATCHED : Reopen [Closed from DISPATCHED with verified_priority]
    CLOSED --> NEEDS_INFORMATION : Reopen [Closed from NEEDS_INFORMATION]
    CLOSED --> SUBMITTED : Reopen [Closed from SUBMITTED, REJECTED, or missing verified_priority]
```

This diagram models DRCH's incident verification and resolution lifecycle. Citizen submissions and promoted signals enter `Open` as `SUBMITTED`. Dispatchers may request clarification (`NEEDS_INFORMATION`), and a citizen reply returns the incident to `SUBMITTED`. Verification sets a mandatory priority (`verified_priority`) and rationale; the incident advances to `DISPATCHED` when a field team reports `EN_ROUTE` via `apply_progress`, and moves to `RESOLVED` once no active dispatches remain. `CLOSED` is not terminal: staff with `CLOSURE` permission may reopen a closed incident, restoring `NEEDS_INFORMATION`/`DISPATCHED`/`VERIFIED`/`SUBMITTED` according to `reopen_target` (`RESOLVED` resumes as `VERIFIED`; `REJECTED` or any record missing `verified_priority` resumes as `SUBMITTED`).

---

## 2. Dispatch Order & Field Unit Lifecycle State Diagram

The following state diagram defines the `DISPATCH_TRANSITIONS` state machine in [dispatch.py](../../backend/app/services/dispatch.py), including inventory locking, responder tactical progress milestones, backup team requests, and overdue escalation.

```mermaid
stateDiagram-v2
    [*] --> REQUESTED : Dispatch Created [Incident VERIFIED/DISPATCHED, SELECT ... FOR UPDATE resource lock]

    REQUESTED --> ACKNOWLEDGED : Acknowledge [Responder/Agency accepts]
    REQUESTED --> REQUESTED : Overdue Escalation [created_at < now() - timeout, log DISPATCH_ESCALATED]

    ACKNOWLEDGED --> DISPATCHED : Progress EN_ROUTE [Advances parent incident to DISPATCHED]

    state DISPATCHED {
        [*] --> ON_MISSION : Active field response
        ON_MISSION --> ON_MISSION : Progress Milestone [ON_SCENE, DELAYED, or UPDATE in dispatch_progress]
        ON_MISSION --> ON_MISSION : Backup Team Request [Open team_request for DM approval]
    }

    DISPATCHED --> COMPLETED : Complete [Mission summary submitted, release resources, write audit row]

    REQUESTED --> REJECTED : Reject [Any non-terminal state allowed by apply_rejection]
    ACKNOWLEDGED --> REJECTED : Reject [apply_rejection]
    DISPATCHED --> REJECTED : Reject [apply_rejection]

    REQUESTED --> FAILED : Fail [Any non-terminal state allowed by apply_failure]
    ACKNOWLEDGED --> FAILED : Fail [apply_failure]
    DISPATCHED --> FAILED : Fail [apply_failure]

    COMPLETED --> [*] : Resources Released
    REJECTED --> [*] : Resources Released
    FAILED --> [*] : Resources Released
```

This diagram illustrates the lifecycle of a dispatch order. Creating a dispatch puts it in `REQUESTED` with resource rows locked via `SELECT ... FOR UPDATE`. If left unacknowledged past `dispatch_ack_timeout_minutes`, the background worker logs `DISPATCH_ESCALATED` and notifies supervisors without altering status. Once acknowledged, reporting `EN_ROUTE` transitions both the dispatch and verified incident to `DISPATCHED`; subsequent field milestones (`ON_SCENE`, `DELAYED`, `UPDATE`) are stored in `dispatch_progress` and backup requests in `team_requests`. Completion releases resources and writes an audit row (without notifying the dispatcher), while `apply_rejection` and `apply_failure` allow transitioning from any non-terminal state (`REQUESTED`, `ACKNOWLEDGED`, `DISPATCHED`).

---

## 3. Source Signal & Advisory AI Triage State Diagrams

The following state diagram models the lifecycle of ingested external signals (`source_signals.status`) in [ingestion.py](../../backend/app/services/ingestion.py) alongside the four validated advisory AI triage outcomes (`ai_rec_status`) in [ai_provider.py](../../backend/app/services/ai_provider.py).

```mermaid
stateDiagram-v2
    [*] --> PENDING : Signal Ingested [SACHET, GNEWS, BLUESKY, or REPLAY after PII scrub & filter]

    PENDING --> PENDING : Advisory Pre-label [Optional IndicBERT /predict, /analyze-needs, or /triage]
    PENDING --> PROMOTED : Dispatcher Promotes [PUBLISHER or SUPERVISOR, valid Gujarat coordinates, spawns SUBMITTED incident]
    PENDING --> DISMISSED : Dispatcher Dismisses [PUBLISHER or SUPERVISOR with rationale]

    PROMOTED --> [*] : Converted to Incident Lifecycle
    DISMISSED --> [*] : Archived Signal

    state "AI Triage Recommendation Outcomes (ai_rec_status)" as AIRec {
        [*] --> GENERATED : Valid output [confidence >= 0.6 AND supported scenario]
        [*] --> LOW_CONFIDENCE : Low confidence or OTHER [confidence < 0.6 OR out-of-scope scenario]
        [*] --> UNSAFE_OUTPUT : Guardrail rejection [Malformed schema OR unknown priority]
        [*] --> UNAVAILABLE : Service offline [AI_TRIAGE_URL unset OR HTTP error/timeout]
    }
```

Ingested items enter `source_signals` in `PENDING` status. Optional background pre-labelling attaches advisory `ai_label` and help-need metadata (`ai_details`), while related-signal grouping ([signal_matching.py](../../backend/app/services/signal_matching.py)) is evaluated dynamically as read-only advice without changing state. Signals only exit `PENDING` when an authorized staff member promotes them into a `SUBMITTED` incident or dismisses them. Separately, advisory AI triage outcomes record one of four `ai_rec_status` states (`GENERATED`, `LOW_CONFIDENCE`, `UNSAFE_OUTPUT`, `UNAVAILABLE`) and never modify an incident automatically.

---

## 4. Fusion-v2 Report Classification Job State Diagram

The following state diagram models the versioned asynchronous job lifecycle (`incident_classifications.status`) implemented in [worker.py](../../backend/app/services/classification/worker.py) and [20_incident_classifications.sql](../../backend/db/migrations/20_incident_classifications.sql).

```mermaid
stateDiagram-v2
    [*] --> QUEUED : Queue Classification [CLASSIFIER_MODE != off and new input_hash]

    QUEUED --> RUNNING : Claim Job [FOR UPDATE SKIP LOCKED, started_at := now]
    RUNNING --> COMPLETED : ML Succeeded [Fused sources stored, attempts <= 3]
    RUNNING --> DEGRADED : ML Unavailable [attempts == 3 or skipped, MODELS_UNAVAILABLE]
    RUNNING --> QUEUED : Retryable ML Error [attempts < 3, backoff 30s / 2m / 10m]
    RUNNING --> QUEUED : Stale Job Sweep [started_at > 10m and attempts < 3]
    RUNNING --> FAILED : Stale Sweep / Missing Incident / Crash [STALE_TIMEOUT, INCIDENT_NOT_FOUND, PROCESSING_ERROR]

    COMPLETED --> [*]
    DEGRADED --> [*]
    FAILED --> [*]
```

Whenever a citizen submits a report, uploads evidence (`PHOTO_ADDED`), or replies to an information request (`INFO_REPLY`), a versioned classification job enters `QUEUED` (deduplicated by `input_hash` and `pipeline_version`). Workers claim jobs with `SKIP LOCKED` and combine citizen label, IndicBERT text predictions, and ConvNeXt image predictions. Transient ML errors retry with backoff (`30s`, `2m`, `10m`) while `attempts < 3`; when ML calls still fail at `attempts == 3`, the worker stores a `COMPLETED` (partial source available) or `DEGRADED` (`MODELS_UNAVAILABLE`) result. `FAILED` occurs only via `sweep_stale_classifications()` (`STALE_TIMEOUT`), a missing incident (`INCIDENT_NOT_FOUND`), or an uncaught `PROCESSING_ERROR`. Completed, degraded, and failed outcomes never alter the incident status or priority.

---

## 5. Donation Lifecycle State Diagram

The following state diagram models server-side donation transitions (`txn_status` and `failure_reason`) implemented in [donation_endings.py](../../backend/app/services/donation_endings.py) and [13_donation_endings.sql](../../backend/db/migrations/13_donation_endings.sql).

```mermaid
stateDiagram-v2
    [*] --> PENDING : Create Donation Order [Gateway order created]

    PENDING --> CONFIRMED : Payment Verified [Valid signature + matching amount & currency, issue receipt]
    PENDING --> FAILED : Donor Cancels [POST /cancel -> failure_reason := ABANDONED]
    PENDING --> FAILED : Gateway Declines [payment.failed webhook -> failure_reason := GATEWAY_DECLINED]
    PENDING --> FAILED : TTL Elapsed [Lazy expiry after 30m -> failure_reason := EXPIRED]

    FAILED --> CONFIRMED : Late Verified Capture [Valid signature + matching amount, clear failure_reason, issue receipt]

    CONFIRMED --> [*] : Receipt Issued
```

A donation remains `PENDING` until a cryptographically verified verification callback or webhook confirms it (`CONFIRMED`) and issues a receipt under a row lock. Donor cancellations (`ABANDONED`), gateway decline webhooks (`GATEWAY_DECLINED`), and lazy 30-minute expiration (`EXPIRED`) transition the donation to `FAILED` with an audit entry. `FAILED` is recoverable on verified capture so that if the gateway captures funds after timeout or abandonment, the donation is still confirmed and issued a receipt.

---

## 6. Safety Content & Team Request State Diagrams

The following state diagrams model versioned safety content (`content_status`) in [content.py](../../backend/app/routers/dm/content.py) and reinforcement backup requests (`team_requests.status`) in [field.py](../../backend/app/routers/field.py) and [dispatches.py](../../backend/app/routers/dm/dispatches.py).

```mermaid
stateDiagram-v2
    state "Safety Content Version (content_status)" as SC {
        [*] --> Draft : Author creates version [status=DRAFT, approved_at=NULL]
        Draft --> Draft : Edit [PATCH while approved_at is NULL]
        Draft --> Approved : Publisher approves [status=DRAFT, approved_at set]
        Approved --> Published : Publisher publishes [status=PUBLISHED]
        Published --> Superseded : Newer version published [status=ARCHIVED]
        Superseded --> [*]
    }

    state "Backup Team Request (team_requests)" as TR {
        [*] --> OPEN : Field Team Requests Backup [Active dispatch, capability specified]
        OPEN --> APPROVED : DM Approves [DISPATCH permission + rationale]
        OPEN --> DECLINED : DM Declines [DISPATCH permission + rationale]
        APPROVED --> [*]
        DECLINED --> [*]
    }
```

Safety content versions follow the lifecycle `Draft` -> `Approved` -> `Published` -> `Superseded` (stored in `safety_content` with `content_status` values `'DRAFT'`, `'PUBLISHED'`, `'ARCHIVED'`, where approval sets `approved_at` while remaining `'DRAFT'` until published and publishing archives prior `'PUBLISHED'` rows). Backup `team_requests` start in `OPEN` and transition to `APPROVED` or `DECLINED` when a dispatcher records a decision with rationale.
