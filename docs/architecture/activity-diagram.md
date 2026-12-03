# DRCH Activity & Operational Workflow Diagrams

This document illustrates the operational activity workflows of the Disaster Response Coordination Hub (DRCH / ResQ) for the State of Gujarat. The diagrams trace the end-to-end incident management pipeline—from citizen submissions, external ingestion feeds, Gujarat boundary validation, and advisory AI classification/triage to dispatcher verification, concurrency-safe resource allocation, field deployment, and closure—as well as the staff and citizen authentication, MFA, and role-based access control (RBAC) flow.

## Source files used

- [citizen.py](../../backend/app/routers/citizen.py) - Citizen report creation, Gujarat geofence check, information-reply, and classification queueing
- [incidents.py](../../backend/app/routers/dm/incidents.py) - Incident queue filtering, verification decisions, duplicate check, resolution, closure, and reopening
- [dispatches.py](../../backend/app/routers/dm/dispatches.py) - Dispatch order creation, idempotent submission, and resource allocation
- [signals.py](../../backend/app/routers/dm/signals.py) - Pending signal queue, related-signal lookup, promotion to incidents, and dismissal
- [field.py](../../backend/app/routers/field.py) - Field team mission polling, acknowledgement, progress, backup requests, and completion
- [internal.py](../../backend/app/routers/internal.py) - Ingestion trigger and scheduler endpoints protected by session advisory locks
- [auth.py](../../backend/app/routers/auth.py) - Staff two-factor login, lockout counters, refresh sessions, and citizen signup
- [security.py](../../backend/app/security.py) - Argon2id hashing, RFC 6238 TOTP verification, and Fernet encryption
- [ingestion.py](../../backend/app/services/ingestion.py) - Adapter execution, alert deduplication, signal staging, and IndicBERT/help-need pre-labelling
- [ai_provider.py](../../backend/app/services/ai_provider.py) - PII scrubbing, confidence thresholds, and AI triage guardrails
- [worker.py](../../backend/app/services/classification/worker.py) - Fusion-v2 multi-modal report classification worker, retries, and stale sweep
- [signal_matching.py](../../backend/app/services/signal_matching.py) - Heuristic Jaccard and spatiotemporal signal clustering
- [duplicate_similarity.py](../../backend/app/services/duplicate_similarity.py) - Character trigram cosine similarity for incident deduplication
- [dispatch.py](../../backend/app/services/dispatch.py) - Dispatch state transitions and automated background escalation
- [resources.py](../../backend/app/services/resources.py) - Atomic row-level inventory reservations (`SELECT ... FOR UPDATE`)
- [geo.py](../../backend/app/geo.py) - PostGIS Gujarat boundary containment checks and district resolution
- [rules.py](../../ai-workers/rules.py) - Deterministic keyword and point scoring rules in the AI triage service
- [actions.ts](../../frontend/src/app/login/actions.ts) - Next.js server actions handling login and MFA handshake
- [session.ts](../../frontend/src/lib/session.ts) - Access, session-marker, and refresh cookie helpers
- [roles.ts](../../frontend/src/lib/roles.ts) - Role-to-workspace home routing (`homeFor`)
- [page.tsx](../../frontend/src/app/field/page.tsx) - Frontline responder tactical interface and 15s auto-refresh polling

---

## 1. Incident Lifecycle & Ingestion Activity Workflow

The following activity diagram depicts the full operational lifecycle of citizen emergency reports and external disaster feeds across ingestion sources, the validation and ingestion gateway, advisory AI workers (fusion-v2 classification and on-demand triage), the DM dispatcher console, frontline field teams, and the persistence/audit ledger.

```mermaid
flowchart TD
    subgraph Sources["1. Ingestion Sources"]
        CitizenReport["Citizen Web/PWA Report (scenario, GPS/pin/manual, <=5 photos)"]
        SachetFeed["NDMA SACHET CAP Feed (SachetAdapter)"]
        SocialFeed["Google News RSS / Bluesky / Replay Signals"]
    end

    subgraph Gateway["2. Validation & Ingestion Gateway"]
        ValidateInput{"Scenario supported, Idempotency-Key present, inside Gujarat?"}
        RejectReport["Reject Report (422 UNSUPPORTED_SCENARIO / IDEMPOTENCY_KEY_REQUIRED / OUTSIDE_GUJARAT)"]
        CheckIdemReplay{"Idempotency-Key already exists for reporter?"}
        ReturnExisting["Return existing incident (200 OK)"]
        CreateIncident["Create incident record (status: SUBMITTED, district resolved)"]
        UploadPhoto["Optional: POST /attachments (strip EXIF metadata, store blob -> PHOTO_ADDED)"]
        QueueFusion["Queue fusion-v2 classification (incident_classifications: QUEUED)"]
        AcquireIngestLock["Acquire session advisory lock (_INGESTION_LOCK) via cron/poller/Poll now"]
        FetchAndFilter["Run enabled adapters, scrub PII, filter hazard & Gujarat relevance"]
        StoreAlert["Store external_alerts (is_fallback flagged if fallback fixture)"]
        StoreSignal["Store source_signals (status: PENDING)"]
        PrelabelSocial["Pre-label up to 50 pending social signals (IndicBERT /predict or /triage + optional /analyze-needs)"]
    end

    subgraph AIWorker["3. Advisory AI Workers (Non-Authoritative)"]
        RunFusion["Run fusion-v2 pipeline (Text IndicBERT + Image ConvNeXt + Citizen label)"]
        StoreClassification["Store classification (COMPLETED / DEGRADED / FAILED; never alters incident)"]
        CallTriage["Optional DM request: POST /ai-triage (PII scrubbed -> /triage)"]
        EvaluateTriage{"Confidence >= 0.6 AND supported scenario?"}
        MarkLowConfidence["Store ai_recommendations (LOW_CONFIDENCE / UNSAFE_OUTPUT / UNAVAILABLE)"]
        MarkGenerated["Store ai_recommendations (GENERATED: advisory scenario + priority)"]
    end

    subgraph DispatcherConsole["4. DM Command Center Console"]
        ReviewSignals["Review PENDING signals + read-only related matches (1km, 6h, Jaccard >= 0.25)"]
        SignalDecision{"Signal decision (PUBLISHER / SUPERVISOR)"}
        DismissSignal["Dismiss signal (status: DISMISSED)"]
        PromoteSignal["Promote signal (status: PROMOTED -> spawns SUBMITTED incident)"]
        RunDuplicateCheck["Optional: GET /duplicates (trigram cosine + distance + time)"]
        DisplayQueue["Display Incident Queue with AI Advisory & Duplicate Badges"]
        DispatcherReview{"Dispatcher Verification Decision"}
        RequestMoreInfo["Set status: NEEDS_INFORMATION (question + rationale)"]
        CitizenReply["Citizen submits /information-response (text / corrected location)"]
        ReturnSubmitted["Return incident to SUBMITTED (re-queues classification)"]
        RejectIncident["Set status: REJECTED (rationale)"]
        VerifyIncident["Set status: VERIFIED (assign priority + rationale)"]
        SelectResources["Inspect ranked team recommendations & select agency/resources"]
        CheckAllocation{"Sufficient available quantity?"}
        AllocationConflict["Return 409 RESOURCE_CONFLICT"]
        CreateDispatch["Create DispatchOrder (status: REQUESTED) + queue agency message"]
        ResolveIncident["Mark incident RESOLVED (when no active dispatches remain)"]
        CloseIncident["Closer marks incident CLOSED (optional override if open dependencies)"]
    end

    subgraph FieldTeams["5. Frontline Field Responders"]
        PollAssignments["Poll /api/v1/field/assignments (15-second cadence)"]
        AckDecision{"Responder assignment decision"}
        RefuseAssignment["POST /rejection (operational reason -> status: REJECTED)"]
        AcknowledgeAssignment["POST /acknowledgement (status: ACKNOWLEDGED)"]
        DepartBase["POST /progress EN_ROUTE (dispatch & verified incident -> DISPATCHED)"]
        ReportOnScene["POST /progress (ON_SCENE / DELAYED / UPDATE)"]
        RequestBackup["Optional: POST /team-requests (DM approves or declines)"]
        CompleteMission["POST /completion (summary, evacuated/treated -> status: COMPLETED)"]
    end

    subgraph Ledger["6. Persistence & Audit Ledger"]
        RowLock["Lock resource rows in sorted order: SELECT ... FOR UPDATE"]
        DecrementStock["Decrement quantity_available, record ResourceAssignment"]
        ReleaseStock["Release reserved quantities back to inventory"]
        OverdueCheck{"Ack timeout exceeded?"}
        EscalateOverdue["Background worker (_ESCALATION_LOCK) logs DISPATCH_ESCALATED"]
        AuditRecord["Write event to audit_logs (immutable SHA-256 hash-chain trigger)"]
    end

    %% Citizen Submission & Validation Flow
    CitizenReport --> ValidateInput
    ValidateInput -- No --> RejectReport
    ValidateInput -- Yes --> CheckIdemReplay
    CheckIdemReplay -- Yes --> ReturnExisting
    CheckIdemReplay -- No --> CreateIncident
    CreateIncident --> AuditRecord
    CreateIncident --> QueueFusion
    CreateIncident -. Optional .-> UploadPhoto
    UploadPhoto --> QueueFusion
    CreateIncident --> DisplayQueue
    QueueFusion --> RunFusion
    RunFusion --> StoreClassification
    StoreClassification --> DisplayQueue

    %% External Alert & Signal Ingestion Flow
    SachetFeed --> AcquireIngestLock
    SocialFeed --> AcquireIngestLock
    AcquireIngestLock --> FetchAndFilter
    FetchAndFilter --> StoreAlert
    FetchAndFilter --> StoreSignal
    StoreSignal --> PrelabelSocial
    PrelabelSocial --> ReviewSignals
    ReviewSignals --> SignalDecision
    SignalDecision -- Dismiss --> DismissSignal
    DismissSignal --> AuditRecord
    SignalDecision -- Promote --> PromoteSignal
    PromoteSignal --> AuditRecord
    PromoteSignal --> CreateIncident

    %% Advisory Triage & Duplicate Review
    DisplayQueue -. Optional .-> CallTriage
    CallTriage --> EvaluateTriage
    EvaluateTriage -- No --> MarkLowConfidence
    EvaluateTriage -- Yes --> MarkGenerated
    MarkLowConfidence --> DisplayQueue
    MarkGenerated --> DisplayQueue
    DisplayQueue -. Optional .-> RunDuplicateCheck
    RunDuplicateCheck --> DisplayQueue

    %% Dispatcher Decision Flow
    DisplayQueue --> DispatcherReview
    DispatcherReview -- "Needs Info" --> RequestMoreInfo
    RequestMoreInfo --> AuditRecord
    RequestMoreInfo --> CitizenReply
    CitizenReply --> ReturnSubmitted
    ReturnSubmitted --> AuditRecord
    ReturnSubmitted --> QueueFusion
    ReturnSubmitted --> DisplayQueue

    DispatcherReview -- "Reject" --> RejectIncident
    RejectIncident --> AuditRecord

    DispatcherReview -- "Verify" --> VerifyIncident
    VerifyIncident --> AuditRecord
    VerifyIncident --> SelectResources

    %% Dispatch & Resource Locking Flow
    SelectResources --> RowLock
    RowLock --> CheckAllocation
    CheckAllocation -- No --> AllocationConflict
    CheckAllocation -- Yes --> DecrementStock
    DecrementStock --> CreateDispatch
    CreateDispatch --> AuditRecord
    CreateDispatch --> PollAssignments
    CreateDispatch --> OverdueCheck
    OverdueCheck -- Yes --> EscalateOverdue
    EscalateOverdue --> AuditRecord

    %% Field Responder Execution Flow
    PollAssignments --> AckDecision
    AckDecision -- Reject --> RefuseAssignment
    RefuseAssignment --> ReleaseStock
    ReleaseStock --> AuditRecord
    AckDecision -- Acknowledge --> AcknowledgeAssignment
    AcknowledgeAssignment --> AuditRecord
    AcknowledgeAssignment --> DepartBase
    DepartBase --> AuditRecord
    DepartBase --> ReportOnScene
    ReportOnScene --> AuditRecord
    ReportOnScene -.-> RequestBackup
    RequestBackup --> AuditRecord
    ReportOnScene --> CompleteMission
    CompleteMission --> AuditRecord
    CompleteMission --> ReleaseStock
    CompleteMission -- "Dispatcher checks no active dispatches" --> ResolveIncident
    ResolveIncident --> AuditRecord
    ResolveIncident --> CloseIncident
    CloseIncident --> AuditRecord
```

This diagram captures the delivered operational pipeline across system boundaries. Citizen reports require an `Idempotency-Key`, a supported scenario (`cyclone`, `industrial_fire`, `urban_flooding`), and coordinates inside Gujarat (`422 OUTSIDE_GUJARAT` otherwise). External feeds (`SACHET`, `GNEWS`, `BLUESKY`, `REPLAY`) run under a PostgreSQL session advisory lock, pre-label pending social signals with IndicBERT and help-need tags (up to 50 per run), and never become incidents until a `PUBLISHER` or `SUPERVISOR` promotes them. Advisory fusion-v2 classification (`incident_classifications`) runs automatically in the background without altering incident fields, while AI triage and duplicate similarity checks assist human dispatchers on demand. Resource allocations lock inventory rows (`SELECT ... FOR UPDATE`), field teams execute missions via 15-second polling (`EN_ROUTE` advances both dispatch and verified incident to `DISPATCHED`), and supervisors with `CLOSURE` permission close resolved incidents.

---

## 2. Authentication, MFA Challenge, & RBAC Gateway Activity Diagram

The following diagram specifies the security workflow for user authentication in [auth.py](../../backend/app/routers/auth.py) and [actions.ts](../../frontend/src/app/login/actions.ts), distinguishing between single-factor citizen access and mandatory two-factor staff authentication (Argon2id password verification + RFC 6238 TOTP validation), account lockout protections, and role-based workspace routing.

```mermaid
flowchart TD
    subgraph Client["1. User Browser / Client UI"]
        InputCreds["User submits email and password"]
        PromptTotp["Prompt for 6-digit TOTP authenticator code"]
        InputTotp["User enters 6-digit TOTP code"]
        DirectToWorkspace["Redirect to role workspace (/dm, /field, /admin, or /citizen/dashboard)"]
    end

    subgraph BFF["2. Next.js Server Actions (BFF)"]
        PostLogin["POST /api/v1/auth/login"]
        SetMfaCookie["Set httpOnly mfa_token cookie (5 min)"]
        PostMfaVerify["POST /api/v1/auth/mfa/verify"]
        SetSessionCookies["Set httpOnly session_token, drch_session, and refresh_token cookies"]
        DetermineHome["homeFor(role) / safeNext(next, role)"]
    end

    subgraph FastAPIAuth["3. FastAPI Backend Auth Router"]
        FetchAccount["Load account from users, roles, and user_auth (FOR UPDATE OF a)"]
        CheckAccountValid{"Account exists, ACTIVE, and not locked?"}
        CheckPendingSetup{"Status == PENDING_SETUP?"}
        ReturnPendingErr["Return 403 ACCOUNT_NOT_SETUP"]
        ReturnInvalidEarly["Return 401 INVALID_CREDENTIALS"]
        VerifyArgon2["security.verify_password(password_hash, password)"]
        CheckPasswordMatch{"Password matches?"}
        RegisterFailure["Increment failed_login_count"]
        CheckMaxAttempts{"failed_login_count >= 5?"}
        LockAccount["Set locked_until = now() + 15m AND increment token_version"]
        ReturnAuthFailed["Return 401 INVALID_CREDENTIALS / MFA_INVALID"]
        CheckStaffRole{"Role in STAFF_ROLES (DM, FIELD, APP_MGMT)?"}
        CheckMfaEnrolled{"mfa_enabled == True AND mfa_secret != None?"}
        ReturnNotEnrolled["Return 403 MFA_NOT_ENROLLED"]
        IssueMfaToken["Issue short-lived mfa_token (typ='mfa', 5 min)"]
        VerifyMfaToken["Decode MFA JWT (typ=='mfa', tv==token_version, ACTIVE, not locked)"]
        CheckMfaTokenValid{"MFA challenge valid?"}
        DecryptSecret["Decrypt Fernet mfa_secret"]
        VerifyTotp["Verify TOTP code (RFC 6238)"]
        CheckTotpValid{"TOTP code valid?"}
        ResetFailures["Reset failed_login_count = 0, locked_until = NULL, last_login_at = now()"]
        IssueTokens["Issue JWT access_token + rotating refresh_token"]
    end

    subgraph AuditDB["4. PostgreSQL & Hash-Chained Audit Ledger"]
        LogFailAudit["Record LOGIN_FAILED event in audit_logs"]
        LogSuccessAudit["Record LOGIN_SUCCEEDED event in audit_logs"]
        SaveSession["Store hashed token & family in refresh_tokens"]
    end

    %% Flow Connections
    InputCreds --> PostLogin
    PostLogin --> FetchAccount
    FetchAccount --> CheckAccountValid
    CheckAccountValid -- No --> CheckPendingSetup
    CheckPendingSetup -- Yes --> ReturnPendingErr
    CheckPendingSetup -- No --> ReturnInvalidEarly
    CheckAccountValid -- Yes --> VerifyArgon2

    VerifyArgon2 --> CheckPasswordMatch
    CheckPasswordMatch -- No --> RegisterFailure
    RegisterFailure --> CheckMaxAttempts
    CheckMaxAttempts -- Yes --> LockAccount
    CheckMaxAttempts -- No --> LogFailAudit
    LockAccount --> LogFailAudit
    LogFailAudit --> ReturnAuthFailed

    CheckPasswordMatch -- Yes --> CheckStaffRole
    CheckStaffRole -- No (Citizen) --> ResetFailures
    CheckStaffRole -- Yes (Staff) --> CheckMfaEnrolled
    CheckMfaEnrolled -- No --> ReturnNotEnrolled
    CheckMfaEnrolled -- Yes --> IssueMfaToken

    IssueMfaToken --> SetMfaCookie
    SetMfaCookie --> PromptTotp
    PromptTotp --> InputTotp
    InputTotp --> PostMfaVerify

    PostMfaVerify --> VerifyMfaToken
    VerifyMfaToken --> CheckMfaTokenValid
    CheckMfaTokenValid -- No --> ReturnInvalidEarly
    CheckMfaTokenValid -- Yes --> DecryptSecret
    DecryptSecret --> VerifyTotp
    VerifyTotp --> CheckTotpValid
    CheckTotpValid -- No --> RegisterFailure
    CheckTotpValid -- Yes --> ResetFailures

    ResetFailures --> IssueTokens
    IssueTokens --> SaveSession
    IssueTokens --> LogSuccessAudit
    LogSuccessAudit --> SetSessionCookies
    SetSessionCookies --> DetermineHome
    DetermineHome --> DirectToWorkspace
```

This diagram reflects DRCH's role-based authentication and lockout architecture. Citizen (`NORMAL_USER`) accounts authenticate with password credentials and land on `/citizen/dashboard` (or a validated `next` path outside staff areas). Staff roles (`DISASTER_MGMT`, `FIELD_TEAM`, `APP_MGMT`) must complete a mandatory second factor: after Argon2id password verification, the server issues a 5-minute purpose-bound `mfa_token` stored in an `httpOnly` cookie, then validates a 6-digit RFC 6238 TOTP code against the Fernet-encrypted secret. Wrong passwords or wrong TOTP codes increment `failed_login_count` and audit `LOGIN_FAILED`; five consecutive failures lock the account for 15 minutes and bump `token_version` to revoke active sessions, while requests for locked, disabled, or non-existent accounts fail immediately with `401`.
