# DRCH Class Diagrams & Architecture Models

This document specifies the structural software architecture of the Disaster Response Coordination Hub (DRCH) for the State of Gujarat. The diagrams reflect the actual implementation across the FastAPI backend, PostgreSQL/PostGIS database schemas, domain service layer, and the advisory AI triage workers.

## Source files used

- [common.py](../../backend/app/common.py) - Shared enumerations and system types
- [01_schema.sql](../../backend/db/migrations/01_schema.sql) - Core PostgreSQL relational tables, PostGIS geometries, and hash-chain audit triggers
- [02_dm_module.sql](../../backend/db/migrations/02_dm_module.sql) - Staff permissions and incident status tracking tables
- [03_core_extensions.sql](../../backend/db/migrations/03_core_extensions.sql) - Ingestion runs, source signals, and field team extensions
- [09_account_invitations_and_passwords.sql](../../backend/db/migrations/09_account_invitations_and_passwords.sql) - Account invitations, token hashes, and password reset expirations
- [10_signal_matching.sql](../../backend/db/migrations/10_signal_matching.sql) - Signal spatial synchronization trigger and pending indexes
- [11_evidence_blobs.sql](../../backend/db/migrations/11_evidence_blobs.sql) - Citizen photo binary content persistence
- [12_payment_webhook_events.sql](../../backend/db/migrations/12_payment_webhook_events.sql) - Payment webhook idempotency event ledger
- [15_refresh_tokens.sql](../../backend/db/migrations/15_refresh_tokens.sql) - Rotating refresh token session limits and revocation tracking
- [16_shelters.sql](../../backend/db/migrations/16_shelters.sql) - Relief shelters and medical posts capacity management
- [17_incident_notes.sql](../../backend/db/migrations/17_incident_notes.sql) - Internal incident notes schema for shift handovers
- [19_drop_unused_schema.sql](../../backend/db/migrations/19_drop_unused_schema.sql) - Clean schema removal of unused legacy views and configurations
- [20_incident_classifications.sql](../../backend/db/migrations/20_incident_classifications.sql) - Multimodal classification job queue and fusion results table
- [citizen.py](../../backend/app/routers/citizen.py) - Pydantic models for citizen incident reporting and timeline (defined next to the citizen router)
- [field.py](../../backend/app/schemas/field.py) - Pydantic models for responder missions, progress milestones, and backup requests
- [recommendations.py](../../backend/app/schemas/recommendations.py) - Schemas for team capability ranking
- [incidents.py](../../backend/app/services/incidents.py) - Incident lifecycle validation, version locking, and history logging
- [dispatch.py](../../backend/app/services/dispatch.py) - Dispatch state transitions, progress tracking, and automated escalation
- [resources.py](../../backend/app/services/resources.py) - Row-level locking (`SELECT ... FOR UPDATE`) resource reservation and release
- [recommendations.py](../../backend/app/services/recommendations.py) - PostGIS spatial distance scoring and capability matching
- [signal_matching.py](../../backend/app/services/signal_matching.py) - Advisory spatiotemporal signal clustering and Jaccard text similarity
- [duplicate_similarity.py](../../backend/app/services/duplicate_similarity.py) - Character trigram cosine similarity for incident deduplication
- [donation_endings.py](../../backend/app/services/donation_endings.py) - Donation expiry (`EXPIRED`) and failure marking (`ABANDONED`, `GATEWAY_DECLINED`)
- [worker.py](../../backend/app/services/classification/worker.py) - Background multimodal classification queue and retry worker
- [fusion.py](../../backend/app/services/classification/fusion.py) - Weighted probability pooling (`0.45` image, `0.35` text, `0.20` citizen)
- [review.py](../../backend/app/services/classification/review.py) - Human review rule evaluation
- [clients.py](../../backend/app/services/classification/clients.py) - HTTP clients calling IndicBERT and ConvNeXt services
- [base.py](../../backend/app/payments/base.py) - Abstract `PaymentGateway`, `MockGateway`, and `RazorpayGateway`
- [ai_provider.py](../../backend/app/services/ai_provider.py) - AI triage boundary, PII scrub, and guardrail validation
- [ingestion.py](../../backend/app/services/ingestion.py) - Feed polling engine, advisory lock management, and external signal ingestion
- [audit.py](../../backend/app/audit.py) - Append-only SHA-256 hash-chained event logger
- [auth.py](../../backend/app/auth.py) - Security principal dependencies and staff role enforcement
- [geo.py](../../backend/app/geo.py) - Gujarat boundary validation and PostGIS containment
- [triage_service.py](../../ai-workers/triage_service.py) - Advisory AI FastAPI microservice
- [rules.py](../../ai-workers/rules.py) - Deterministic keyword and points triage rule engine
- [scenario_model.py](../../ai-workers/service/scenario_model.py) - Trained scenario ML model loader and inference
- [multilingual_text.py](../../ai-workers/service/multilingual_text.py) - Multilingual language detection and help-need extraction (`analyze_needs`)
- [llm.py](../../ai-workers/service/llm.py) - Advisory second-opinion LLM adapter
- [text_classifier/app.py](../../models/text_classifier/deployment/app.py) - Deployed IndicBERT ONNX text classification microservice
- [image_classifier/app.py](../../models/image_classifier/deployment/app.py) - Deployed ConvNeXt image classification microservice

---

## 1. Domain & Persistence Entities Class Diagram

The following diagram captures the database tables, domain entities, and data relationships in DRCH. It models the core incident record, lifecycle audit trails, resource reservations, field responder assignments, and external ingestion entities.

```mermaid
classDiagram
    class User {
        +UUID user_id
        +UUID role_id
        +str email
        +str full_name
        +str phone
        +str status
        +datetime created_at
        +datetime updated_at
    }

    class UserAuth {
        +UUID user_id
        +str password_hash
        +bool mfa_enabled
        +str mfa_secret
        +int failed_login_count
        +datetime locked_until
        +int token_version
        +datetime last_login_at
        +str invitation_token_hash
        +datetime invitation_expires_at
        +str password_reset_token_hash
        +datetime password_reset_expires_at
    }

    class RefreshToken {
        +UUID refresh_token_id
        +UUID user_id
        +UUID family_id
        +str token_hash
        +int token_version
        +bool mfa_verified
        +datetime created_at
        +datetime idle_expires_at
        +datetime absolute_expires_at
        +datetime revoked_at
        +str revoked_reason
    }

    class Role {
        +UUID role_id
        +str code
        +str name
        +str description
    }

    class StaffPermission {
        +UUID user_id
        +str permission
        +UUID granted_by
        +datetime granted_at
    }

    class Agency {
        +UUID agency_id
        +str code
        +str name
        +str agency_type
        +str contact_phone
        +bool is_active
        +datetime created_at
        +datetime updated_at
    }

    class Shelter {
        +UUID shelter_id
        +str name
        +str type
        +str address_text
        +str district
        +float latitude
        +float longitude
        +int total_capacity
        +int current_occupancy
        +str contact_number
        +str status
        +str notes
        +bool is_simulated
        +UUID created_by
        +UUID updated_by
        +datetime created_at
        +datetime updated_at
    }

    class Incident {
        +UUID incident_id
        +str incident_ref
        +UUID reporter_id
        +str scenario
        +str status
        +str reported_urgency
        +str verified_priority
        +str priority_rationale
        +UUID verified_by
        +datetime verified_at
        +int people_affected
        +str location_source
        +float latitude
        +float longitude
        +str district
        +str address_text
        +str landmark
        +dict details
        +UUID canonical_incident_id
        +int version
        +datetime submitted_at
        +datetime updated_at
        +datetime closed_at
    }

    class IncidentStatusHistory {
        +UUID history_id
        +UUID incident_id
        +str from_status
        +str to_status
        +UUID changed_by
        +str reason
        +datetime created_at
    }

    class EvidenceFile {
        +UUID evidence_id
        +UUID incident_id
        +UUID uploaded_by
        +str file_name
        +str storage_key
        +str mime_type
        +int size_bytes
        +str sha256
        +str scan_state
        +datetime uploaded_at
    }

    class EvidenceBlob {
        +UUID evidence_id
        +bytes content
    }

    class IncidentNote {
        +UUID note_id
        +UUID incident_id
        +UUID author_id
        +str body
        +datetime created_at
    }

    class AiRecommendation {
        +UUID recommendation_id
        +UUID incident_id
        +str model_name
        +str suggested_scenario
        +str suggested_priority
        +float confidence
        +str uncertainty_note
        +dict factors
        +str status
        +datetime created_at
    }

    class Resource {
        +UUID resource_id
        +UUID agency_id
        +str name
        +str type
        +str status
        +Decimal total_quantity
        +Decimal quantity_available
        +str unit
        +str district
        +dict capability
        +int version
        +datetime updated_at
    }

    class DispatchOrder {
        +UUID dispatch_id
        +str dispatch_ref
        +UUID incident_id
        +UUID created_by
        +UUID receiving_agency_id
        +str status
        +str priority
        +str instructions
        +str idempotency_key
        +str acknowledged_by
        +datetime acknowledged_at
        +datetime created_at
        +datetime updated_at
    }

    class ResourceAssignment {
        +UUID assignment_id
        +UUID dispatch_id
        +UUID resource_id
        +Decimal quantity
        +UUID assigned_by
        +datetime assigned_at
        +datetime released_at
    }

    class DispatchProgress {
        +UUID progress_id
        +UUID dispatch_id
        +str status
        +str note
        +UUID recorded_by
        +datetime recorded_at
    }

    class FieldTeamMember {
        +UUID member_id
        +UUID user_id
        +UUID resource_id
        +str callsign
        +bool is_leader
        +datetime created_at
    }

    class TeamRequest {
        +UUID request_id
        +UUID dispatch_id
        +UUID requested_by
        +str required_capability
        +str note
        +str status
        +datetime created_at
    }

    class AgencyMessage {
        +UUID message_id
        +UUID sender_id
        +UUID recipient_agency_id
        +UUID incident_id
        +UUID dispatch_id
        +str subject
        +str body
        +str status
        +datetime acknowledged_at
        +datetime created_at
    }

    class SourceSignal {
        +UUID signal_id
        +str source
        +str source_uid
        +str content_text
        +float latitude
        +float longitude
        +str status
        +str ai_label
        +float ai_confidence
        +dict ai_details
        +datetime ai_triage_attempted_at
        +datetime created_at
    }

    class ExternalAlert {
        +UUID alert_id
        +str source
        +str source_uid
        +str event_type
        +str severity
        +str urgency
        +str certainty
        +str area_text
        +float latitude
        +float longitude
        +bool is_fallback
        +datetime effective_at
        +datetime expires_at
        +dict raw_payload
    }

    class PaymentWebhookEvent {
        +str gateway_name
        +str event_id
        +str event_type
        +UUID donation_id
        +str outcome
        +datetime received_at
    }

    class DonationCampaign {
        +UUID campaign_id
        +str title
        +str purpose
        +str scenario
        +Decimal target_amount
        +str currency
        +str status
        +datetime created_at
        +datetime updated_at
    }

    class Donation {
        +UUID donation_id
        +UUID campaign_id
        +UUID donor_id
        +Decimal amount
        +str currency
        +str status
        +bool is_anonymous
        +str gateway_name
        +str gateway_order_id
        +str gateway_payment_id
        +str receipt_no
        +str failure_reason
        +datetime confirmed_at
        +datetime failed_at
    }

    class AidNeed {
        +UUID need_id
        +UUID incident_id
        +str aid_type
        +Decimal quantity_required
        +Decimal quantity_fulfilled
        +str unit
        +str delivery_address
        +bool is_open
    }

    class AidContribution {
        +UUID contribution_id
        +UUID contributor_id
        +UUID need_id
        +str aid_type
        +Decimal quantity
        +str unit
        +str status
        +UUID verified_by
    }

    class IncidentClassification {
        +UUID classification_id
        +UUID incident_id
        +int version
        +bool is_current
        +str status
        +str trigger_event
        +str pipeline_version
        +str input_hash
        +int attempts
        +datetime next_attempt_at
        +str final_label
        +str label_source
        +Decimal model_confidence
        +str confidence_level
        +bool human_review_required
        +str review_reasons
        +str error_code
        +UUID reviewed_by
    }

    class SafetyContent {
        +UUID content_id
        +str scenario
        +str title
        +str body
        +str status
        +int version
        +UUID author_id
        +UUID approved_by
        +datetime approved_at
        +UUID published_by
        +datetime published_at
    }

    class PublicUpdate {
        +UUID update_id
        +UUID incident_id
        +str scenario
        +str title
        +str body
        +str area_label
        +str status
        +UUID created_by
        +UUID published_by
        +datetime published_at
    }

    class Notification {
        +UUID notification_id
        +UUID user_id
        +str event_code
        +str channel
        +str title
        +UUID related_id
        +str status
        +datetime created_at
        +datetime read_at
    }

    class IngestRun {
        +UUID run_id
        +str source
        +datetime started_at
        +datetime finished_at
        +str status
        +int items_fetched
        +int items_stored
        +str error_message
    }

    class AdministrativeBoundary {
        +int boundary_id
        +str level
        +str state_name
        +str district_name
        +Geometry boundary_geom
        +Geometry centroid_geom
        +dict metadata
    }

    class BoundarySyncState {
        +str source_key
        +str source_url
        +str etag
        +str last_modified
        +datetime last_synced_at
        +int feature_count
        +str status
    }

    class DeletedSocialSignalId {
        +str source
        +str source_uid
        +datetime deleted_at
        +UUID deleted_by
    }

    class AuditLog {
        +int audit_id
        +datetime occurred_at
        +UUID actor_id
        +str actor_role
        +str action
        +str entity_type
        +UUID entity_id
        +str result
        +str rationale
        +dict before_state
        +dict after_state
        +str ip_address
        +str prev_hash
        +str row_hash
    }

    Role "1" <-- "0..*" User : assigned_to
    User "1" *-- "0..1" UserAuth : manages_credentials
    User "1" *-- "0..*" RefreshToken : active_sessions
    User "1" *-- "0..*" StaffPermission : holds_permissions
    User "1" <-- "0..*" Incident : reports
    Agency "1" <-- "0..*" Resource : owns
    Incident "1" *-- "0..*" IncidentStatusHistory : tracks_history
    Incident "1" *-- "0..*" EvidenceFile : attaches
    EvidenceFile "1" *-- "0..1" EvidenceBlob : binary_content
    Incident "1" *-- "0..*" IncidentNote : internal_notes
    Incident "1" *-- "0..*" AiRecommendation : advisory_output
    Incident "1" *-- "0..*" IncidentClassification : classification_runs
    Incident "1" o-- "0..*" DispatchOrder : initiates
    DispatchOrder "1" *-- "1..*" ResourceAssignment : allocates
    Resource "1" <-- "0..*" ResourceAssignment : allocated_in
    DispatchOrder "1" *-- "0..*" DispatchProgress : logs_milestones
    DispatchOrder "1" *-- "0..*" TeamRequest : requests_reinforcements
    Resource "1" *-- "0..*" FieldTeamMember : staffed_by
    User "1" <-- "0..*" FieldTeamMember : assigned_profile
    DispatchOrder "0..1" <-- "0..*" AgencyMessage : relays_orders
    Agency "1" <-- "0..*" AgencyMessage : receives_messages
    Incident "0..1" <-- "0..*" Incident : canonical_duplicate_of
    Incident "0..1" <-- "0..*" SourceSignal : promoted_to
    Incident "1" *-- "0..*" AidNeed : declares_needs
    AidNeed "1" <-- "0..*" AidContribution : pledged_for
    User "1" <-- "0..*" AidContribution : pledges
    DonationCampaign "1" <-- "0..*" Donation : receives_pledges
    User "0..1" <-- "0..*" Donation : donates
    Donation "0..1" <-- "0..*" PaymentWebhookEvent : reconciles
    User "1" *-- "0..*" Notification : notifies
    Incident "0..1" <-- "0..*" PublicUpdate : broadcasts
    User "0..1" <-- "0..*" SafetyContent : authors_or_publishes
    User "0..1" <-- "0..*" DeletedSocialSignalId : tombstoned_by
    User "0..1" <-- "0..*" Shelter : managed_by
    User "0..1" <-- "0..*" AuditLog : audit_actor
```

This diagram illustrates the core domain model of DRCH across all 36 schema tables. `Incident` serves as the central entity linking citizen reports to `IncidentClassification` runs, advisory `AiRecommendation` outputs, `IncidentStatusHistory` audit trails, `EvidenceFile` media (with byte contents in `EvidenceBlob`), `AidNeed` relief demands, `PublicUpdate` broadcasts, and shift collaboration logs in `IncidentNote`. When emergency assistance is mobilised, an incident spawns `DispatchOrder` records that reserve `Resource` items via `ResourceAssignment`. Field responders belonging to `FieldTeamMember` update operational milestones in `DispatchProgress` (`EN_ROUTE`, `ON_SCENE`, `DELAYED`, `UPDATE`) and request backup units via `TeamRequest`. Donations (`DonationCampaign`, `Donation`, `PaymentWebhookEvent`), public preparedness guides (`SafetyContent`), GIS boundary state (`AdministrativeBoundary`, `BoundarySyncState`), ingestion audits (`IngestRun`, `ExternalAlert`, `SourceSignal`, `DeletedSocialSignalId`), notifications (`Notification`), sessions (`UserAuth`, `RefreshToken`), and `AuditLog` complete the relational model.

---

## 2. Backend Application Services Class Diagram

The following diagram defines the primary service classes in the FastAPI backend (`backend/app/services/`, `geo.py`, and `audit.py`), highlighting their business methods, responsibilities, and relationships.

```mermaid
classDiagram
    class IncidentService {
        <<utility>>
        +lock_incident(conn, incident_id) dict
        +update_incident(conn, principal, row, action, rationale, to_status, fields) dict
        +check_version(row, expected) void
        +ensure_open(row) void
        +reopen_target(previous, verified_priority) str
        +open_dependencies(conn, incident_id) dict
        +require_status(row, allowed, message) void
    }

    class DispatchService {
        <<utility>>
        +fetch_dispatch(conn, dispatch_id) dict
        +lock_dispatch(conn, dispatch_id, dispatch) dict
        +set_dispatch_status(conn, principal, dispatch, status, action, rationale, after) void
        +record_dispatch_progress(conn, dispatch_id, status, note, recorded_by) UUID
        +apply_acknowledgement(conn, principal, target, acknowledged_by, channel, note) dict
        +apply_rejection(conn, principal, target, reason, reported_by, channel) dict
        +apply_progress(conn, principal, target, event, note, reported_by, channel, latitude, longitude) dict
        +apply_completion(conn, principal, target, confirmed_by, channel, summary, civilians_evacuated, civilians_treated) dict
        +apply_failure(conn, principal, target, reason) dict
        +escalate(conn, principal, dispatch, reason) int
        +escalate_overdue() int
    }

    class ResourceService {
        <<utility>>
        +derive_status(current, available) str
        +reserve(conn, principal, resource_id, dispatch, quantity) dict
        +release(conn, principal, assignment, reason) void
        +release_all_for_dispatch(conn, principal, dispatch_id, reason) int
    }

    class TeamRecommendationEngine {
        <<utility>>
        +recommend_candidate_teams(conn, scenario, latitude, longitude, limit, extra_capabilities) list
        +score_and_rank_teams(teams, target_lat, target_lon, scenario, limit) list
        +get_recommended_teams(latitude, longitude, scenario, limit, conn) list
    }

    class SignalMatchingEngine {
        <<utility>>
        +tokenize(text) set
        +text_similarity(text_a, text_b) tuple
        +score_pair(distance_m, minutes_apart, jaccard, agreement) float
        +evaluate_pair(a, b, distance_m) dict
        +build_groups(pairs) list
        +find_related_signals(conn, signal_id, limit) dict
    }

    class DuplicateSimilarityEngine {
        <<utility>>
        +normalise(text) str
        +trigrams(text) Counter
        +text_similarity(a, b) float
        +combined_score(text, distance_m, minutes_apart, same_address, radius_m, window_hours) float
        +explain(score, text) str
        +score_candidates(base_description, candidates, radius_m, window_hours) list
    }

    class IngestionRunner {
        <<utility>>
        +registered_adapters(settings) list
        +run_ingestion(source, settings) list
        +_store_alerts(items) int
        +_store_signals(items, settings) int
        +_prelabel(text, settings) tuple
        +_classify_with_indicbert(text, settings) tuple
        +_analyze_needs(text, settings) dict
        +_triage_unprocessed_social_signals(sources, settings) int
    }

    class ClassificationWorker {
        <<utility>>
        +queue_classification(conn, incident_id, trigger_event) UUID
        +run_classification(classification_id) dict
        +process_pending_classifications(limit) tuple
        +sweep_stale_classifications(timeout_minutes) int
        +queue_unclassified_incidents(limit) int
    }

    class FusionService {
        <<utility>>
        +build_citizen_vector(user_label) dict
        +aggregate_photo_vectors(photos) tuple
        +fuse_sources(citizen_label, text_collapsed, image_collapsed) FusionResult
        +get_top1_with_tiebreak(vector) str
    }

    class ReviewService {
        <<utility>>
        +evaluate_review_rules(...) tuple
    }

    class ClassificationClients {
        <<utility>>
        +classify_text(description, endpoint_url, timeout) TextPredictionResult
        +classify_image(content, filename, content_type, endpoint_url, timeout) ImagePredictionResult
    }

    class DonationEndings {
        <<utility>>
        +timedelta PENDING_TTL
        +tuple FAILURE_REASONS
        +expire_stale_donations(conn, donation_id) int
        +mark_failed(conn, row, reason, actor, rationale, ip) dict
    }

    class PaymentGateway {
        <<abstract>>
        +str name
        +str slug
        +bool is_sandbox*
        +checkout_key() str
        +create_order(amount, currency, reference) Order*
        +verify_payment(order_id, payment_id, signature, amount, currency) Verification*
        +parse_webhook(raw_body, headers) WebhookEvent*
    }

    class MockGateway {
        +name = MOCK_GATEWAY
        +slug = mock
        +create_order(amount, currency, reference) Order
        +verify_payment(order_id, payment_id, signature, amount, currency) Verification
        +parse_webhook(raw_body, headers) WebhookEvent
    }

    class RazorpayGateway {
        +name = RAZORPAY
        +slug = razorpay
        +create_order(amount, currency, reference) Order
        +verify_payment(order_id, payment_id, signature, amount, currency) Verification
        +parse_webhook(raw_body, headers) WebhookEvent
    }

    class GeoService {
        <<utility>>
        +load_boundaries_from_db() bool
        +is_in_gujarat(latitude, longitude) bool
        +district_for(latitude, longitude) str
        +resolve_district_online(latitude, longitude) tuple
        +get_boundary_cache_status() dict
    }

    class AuditService {
        <<utility>>
        +record(conn, actor, action, entity_type, entity_id, rationale, before, after, ip, result) void
        +record_standalone(kwargs) void
        +verify_audit_chain(conn) tuple
    }

    class TriageProvider {
        <<abstract>>
        +str name
        +triage(payload) TriageOutcome*
    }

    class HttpTriageProvider {
        +str url
        +triage(payload) TriageOutcome
    }

    class UnavailableProvider {
        +triage(payload) TriageOutcome
    }

    class SessionService {
        <<utility>>
        +start_session(conn, account, mfa) tuple
        +rotate(conn, raw_token, ip) Rotation
        +revoke_all(conn, user_id, reason) void
    }

    TriageProvider <|-- HttpTriageProvider
    TriageProvider <|-- UnavailableProvider
    PaymentGateway <|-- MockGateway
    PaymentGateway <|-- RazorpayGateway
    DispatchService ..> ResourceService : locks_and_releases_resources
    DispatchService ..> AuditService : writes_audit_events
    IncidentService ..> AuditService : writes_audit_events
    ResourceService ..> AuditService : writes_audit_events
    DonationEndings ..> AuditService : writes_audit_events
    TeamRecommendationEngine ..> GeoService : calculates_distance
    IngestionRunner ..> TriageProvider : obtains_advisory_prelabels
    IngestionRunner ..> GeoService : checks_boundaries
    ClassificationWorker ..> ClassificationClients : invokes_classifiers
    ClassificationWorker ..> FusionService : pools_probabilities
    ClassificationWorker ..> ReviewService : evaluates_review_rules
    ClassificationWorker ..> AuditService : writes_audit_events
```

This diagram presents the service architecture supporting DRCH's operational core. Function-only service modules are annotated with `<<utility>>`, while polymorphic boundaries (`TriageProvider`, `PaymentGateway`) use `<<abstract>>` inheritance hierarchies. `ClassificationWorker` orchestrates `ClassificationClients`, `FusionService`, and `ReviewService`; `DonationEndings` enforces lazy TTL expiry and failure recording alongside `PaymentGateway` implementations (`MockGateway` and `RazorpayGateway`). `DispatchService` interacts with `ResourceService` for row-level locks (`SELECT ... FOR UPDATE`), `GeoService` validates Gujarat spatial containment, and `AuditService` records every state transition in the SHA-256 hash chain.

---

## 3. AI Workers & Inference Architecture Class Diagram

The following diagram captures the microservice architecture of the advisory AI worker (`ai-workers/`), detailing the request schemas, rule-based triage, scenario inference, and optional advisory LLM integration.

```mermaid
classDiagram
    class TriageRequest {
        +str incident_ref
        +str reported_scenario
        +str description
        +str reported_urgency
        +int people_affected
        +bool has_coordinates
        +dict details
    }

    class TextAnalysisRequest {
        +str description
        +str source
        +datetime source_created_at
        +float latitude
        +float longitude
        +validate_source_metadata()
    }

    class NeedsRequest {
        +str description
    }

    class TriageEndpointApp {
        <<utility>>
        +health() dict
        +triage_endpoint(body: TriageRequest, authorization: str) dict
        +analyze_text_endpoint(body: TextAnalysisRequest, authorization: str) dict
        +analyze_needs_endpoint(body: NeedsRequest, authorization: str) dict
    }

    class TriageRules {
        <<utility>>
        +str MODEL_NAME
        +tuple SUPPORTED
        +dict SCENARIO_KEYWORDS
        +tuple DISTRESS_KEYWORDS
        +dict URGENCY_POINTS
        +triage(payload: dict) dict
        +hits(text: str, words: tuple) list
        +normalise(value: str) str
    }

    class ScenarioModel {
        <<utility>>
        +load_model(model_dir) SklearnScenarioModel
        +configured_model() SklearnScenarioModel
        +engine_name(model) str
        +apply_model(result, payload, model) dict
    }

    class LlmAdvisory {
        <<utility>>
        +is_enabled() bool
        +second_opinion(description, result, completer) dict
        +english_summary(description, completer) str
    }

    class TextAnalysisService {
        <<utility>>
        +load_bundle(model_dir) dict
        +predict_text(text, model_dir) dict
    }

    class MultilingualNeedsService {
        <<utility>>
        +detect_language(text) dict
        +needs_from_lexicon(text) dict
        +analyze_needs(text, model_dir) dict
    }

    class BackendAiProviderBoundary {
        <<utility>>
        +scrub_pii(value) Any
        +apply_guardrails(raw) TriageOutcome
        +get_provider() TriageProvider
    }

    class BackendClassificationClients {
        <<utility>>
        +classify_text(description, endpoint_url, timeout) TextPredictionResult
        +classify_image(content, filename, content_type, endpoint_url, timeout) ImagePredictionResult
    }

    class IndicBERTTextClassifier {
        <<service>>
        +health() dict
        +predict(request: PredictRequest) dict
    }

    class ConvNeXtImageClassifier {
        <<service>>
        +health() dict
        +predict(file: UploadFile) dict
    }

    TriageEndpointApp ..> TriageRules : evaluates_baseline_rules
    TriageEndpointApp ..> ScenarioModel : applies_trained_model_if_present
    TriageEndpointApp ..> LlmAdvisory : attaches_advisory_second_opinion
    TriageEndpointApp ..> TextAnalysisService : analyzes_english_text
    TriageEndpointApp ..> MultilingualNeedsService : analyzes_help_needs
    BackendAiProviderBoundary ..> TriageEndpointApp : calls_over_http_with_bearer_token
    BackendClassificationClients ..> IndicBERTTextClassifier : POST_predict_text
    BackendClassificationClients ..> ConvNeXtImageClassifier : POST_predict_image
```

This diagram shows the AI services and classifier microservices. Inside `ai-workers/`, `TriageEndpointApp` exposes `/health`, `/triage`, `/analyze-text`, and `/analyze-needs`, backed by `TriageRules`, optional `ScenarioModel`, `LlmAdvisory`, `TextAnalysisService`, and `MultilingualNeedsService` (`analyze_needs`). Separately, the backend's `ClassificationClients` calls two deployed standalone microservices over HTTP: `IndicBERTTextClassifier` (`models/text_classifier/deployment/app.py`, 5 classes) and `ConvNeXtImageClassifier` (`models/image_classifier/deployment/app.py`, 7 classes). All outputs return to the backend where `scrub_pii`, `apply_guardrails`, and probability validation enforce schema integrity.
