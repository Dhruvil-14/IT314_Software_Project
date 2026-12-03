# Multi-Modal Disaster Report Classification Pipeline (`fusion-v2`)

This document explains the architecture, probability fusion algorithm, automated triggers, background worker, configuration, and operational maintenance for the multi-modal disaster report classification pipeline in ResQ.

---

## 1. Overview & Architecture

When citizens submit emergency reports in Gujarat, they provide a self-selected disaster category, a free-text description in English, Gujarati, Hindi, or transliterated roman script, and optional photos of the incident scene.

The `fusion-v2` pipeline automatically processes these inputs using two deployed deep learning models, fuses their probability distributions with Bayesian weighting, and records the overall disaster classification and confidence score in the PostgreSQL database.

```mermaid
flowchart TD
    subgraph Inputs["Citizen Inputs"]
        CIT_LBL["Reported Category<br/>(Scenario)"]
        CIT_TXT["Description Text<br/>(Multilingual)"]
        CIT_IMG["Uploaded Photos<br/>(1-5 JPEG/PNG/WebP)"]
    end

    subgraph Triggers["Pipeline Triggers & Upload Sanitization"]
        T1["POST /api/v1/incidents"]
        T2["POST /me/incidents/{id}/attachments<br/>(Strip EXIF metadata before storing blob)"]
        T3["POST /me/incidents/{id}/information-response"]
        T4["CLI: classify-pending"]
        T5["Internal Sweep Cron<br/>(POST /api/v1/internal/classification/sweep)"]
    end

    CIT_LBL --> T1
    CIT_TXT --> T1
    CIT_IMG --> T2
    Inputs --> T3
    Triggers -->|Queue row with input_hash| DB_QUEUE[("PostgreSQL<br/>incident_classifications<br/>(status: QUEUED)")]

    subgraph Worker["Background Classification Worker"]
        POLL["Claim with FOR UPDATE SKIP LOCKED<br/>(status: RUNNING, started_at := now)"]
        PII["Scrub PII from text (scrub_pii)"]

        TEXT_API["IndicBERT Text Model<br/>(POST /predict)"]
        IMAGE_API["ConvNeXt Image Model<br/>(POST /predict on stored blobs)"]

        ERR_CHK{"Transient ML error<br/>with attempts < 3?"}
        RETRY["Re-queue with backoff<br/>(30s -> 2m -> 10m)"]

        FUSION["Weighted Probability Fusion<br/>(0.45 image + 0.35 text + 0.20 citizen)"]
        RULES["Evaluate Review Rules<br/>(Confidence, Margins, Conflicts, MODELS_UNAVAILABLE)"]
        ML_OK{"At least one<br/>ML model succeeded?"}
    end

    DB_QUEUE --> POLL
    POLL --> PII --> TEXT_API
    POLL --> IMAGE_API
    TEXT_API --> ERR_CHK
    IMAGE_API --> ERR_CHK
    ERR_CHK -- Yes --> RETRY --> DB_QUEUE
    ERR_CHK -- "No (succeeded or attempts == 3)" --> FUSION
    CIT_LBL --> FUSION
    FUSION --> RULES --> ML_OK

    ML_OK -- Yes --> DB_DONE[("PostgreSQL<br/>incident_classifications<br/>(status: COMPLETED)")]
    ML_OK -- No --> DB_DEG[("PostgreSQL<br/>incident_classifications<br/>(status: DEGRADED / MODELS_UNAVAILABLE)")]
    POLL -- "Stale sweep (>10m, attempts == 3)<br/>/ INCIDENT_NOT_FOUND / PROCESSING_ERROR" --> DB_FAIL[("PostgreSQL<br/>incident_classifications<br/>(status: FAILED)")]
```

---

## 2. Canonical Taxonomy & Label Mapping

Fusion operates over **4 internal classes** (`FLOOD`, `FIRE`, `CYCLONE`, `OTHER`), and maps the winning class to **4 public output labels** (`final_label`):

| Final Output Label | Internal Winner | Supported Dispatch Scenario |
|---|---|---|
| `FLOOD` | `FLOOD` | `urban_flooding` |
| `FIRE` | `FIRE` | `industrial_fire` |
| `CYCLONE` | `CYCLONE` | `cyclone` |
| `UNDETERMINED` | `OTHER` | None (out of scope or non-disaster; human review decides) |

### Model Output Collapsing

Both external model taxonomies collapse into the 4 internal fusion classes (`FLOOD`, `FIRE`, `CYCLONE`, `OTHER`):

- **Text Classifier (IndicBERT - 5 classes):**
  - `Flood` → `FLOOD`
  - `Fire` → `FIRE`
  - `Cyclone` → `CYCLONE`
  - `Earthquake` → `OTHER`
  - `Non-Disaster` → `OTHER`

- **Image Classifier (ConvNeXt - 7 classes):**
  - `flood` → `FLOOD`
  - `fire` → `FIRE`
  - `hurricane` → `CYCLONE`
  - `earthquake`, `landslide`, `other_disaster`, `not_disaster` → `OTHER`

---

## 3. Probability Fusion Algorithm

The multi-modal fusion combines up to three sources of evidence using weighted linear probability fusion (the citizen prior puts `0.70` on the chosen class and `0.10` on each of the other three internal classes):

$$\vec{P}_{\text{fused}} = w_{\text{image}} \cdot \vec{P}_{\text{image}} + w_{\text{text}} \cdot \vec{P}_{\text{text}} + w_{\text{citizen}} \cdot \vec{P}_{\text{citizen}}$$

### Base Modality Weights

- $w_{\text{image}} = 0.45$
- $w_{\text{text}} = 0.35$
- $w_{\text{citizen}} = 0.20$

### Renormalisation

If a source is unavailable (e.g. no photos uploaded, or an external model service times out), its weight is set to $0$ and the remaining weights are renormalised so they sum to $1.0$.

### Multi-Photo Aggregation

When multiple photos are attached:
1. Photos classified as `not_disaster` are filtered out if at least one photo shows a disaster; if none remain, all photos are kept.
2. The collapsed probability vectors across the kept photos are averaged element-wise into $\vec{P}_{\text{image}}$.

### Deterministic Tie-Breaking

If two internal classes have identical fused probabilities, ties are broken deterministically in this order:
$$\text{FLOOD} \succ \text{FIRE} \succ \text{CYCLONE} \succ \text{OTHER}$$

---

## 4. Human-in-the-Loop Review Rules

Per the core principles of ResQ, AI classification is **strictly advisory**. A human dispatcher reviews every report before dispatching teams. The system flags `human_review_required = TRUE` whenever any of the following 9 conditions are met (evaluated in order):

1. **`NO_SUPPORTED_LABEL`**: `final_label` is `UNDETERMINED` (the `OTHER` internal class won).
2. **`PREDICTED_OTHER_DISASTER`**: Internal top-1 is `OTHER` and either the raw image top-1 is in `{earthquake, landslide, other_disaster}` or the raw text top-1 is `Earthquake`.
3. **`PREDICTED_NOT_DISASTER`**: Internal top-1 is `OTHER` and `PREDICTED_OTHER_DISASTER` did not apply (e.g. `not_disaster` / `Non-Disaster`).
4. **`LOW_CONFIDENCE`**: `model_confidence` (fused top-1 probability when at least one ML source succeeded) is below `0.70`.
5. **`LOW_MARGIN`**: The difference between the #1 and #2 fused probabilities is below `0.20`.
6. **`USER_LABEL_DISAGREES`**: The citizen's mapped scenario label does not match `final_label`.
7. **`TEXT_IMAGE_CONFLICT`**: Collapsed text top-1 differs from collapsed image top-1, and both individual model top-1 probabilities are at least `0.60`.
8. **`IMAGE_NEEDS_REVIEW`**: Any analysed photo returned `needs_review = true`.
9. **`MODELS_UNAVAILABLE`**: Neither external ML model (text or image) returned a valid prediction.

---

## 5. Deployed ML Services

Both models are hosted as independent microservices on Render:

| Component | Architecture | Live Endpoint |
|---|---|---|
| **Text Classifier** | IndicBERT ONNX INT8 | `https://it314-software-project-text-classifier.onrender.com` |
| **Image Classifier** | ConvNeXt-Tiny (PyTorch) | `https://it314-software-project-dktp.onrender.com` |

- **Security & Privacy:** Reporter PII (phone numbers, emails, 12-digit IDs) is scrubbed using `scrub_pii()` before sending text to the text model. Image EXIF, GPS, and text metadata are stripped at upload time in `citizen.py` (`strip_image_metadata()`) before hashing or storing bytes in `evidence_blobs`.
- **Retries & Terminal States:** Transient ML errors re-queue the job when `attempts < 3` with exponential backoff (`30 s`, `2 min`, `10 min`). If ML models remain unavailable at `attempts == 3`, the run finishes as `COMPLETED` (when at least one ML model succeeded) or `DEGRADED` (`MODELS_UNAVAILABLE`); `FAILED` is recorded only on `STALE_TIMEOUT` (swept while `RUNNING` at `attempts == 3`), `INCIDENT_NOT_FOUND`, or an uncaught `PROCESSING_ERROR`.

---

## 6. Database Storage & Versioning

All classification runs are stored in the `incident_classifications` table defined in `backend/db/migrations/20_incident_classifications.sql`.

### Key Columns

- `classification_id`: UUID primary key.
- `incident_id`: Foreign key referencing `incidents`.
- `version`: Integer version (1, 2, ...), incremented whenever new evidence is provided.
- `is_current`: Boolean flag. Only the latest completed version for an incident has `is_current = TRUE`.
- `status`: Lifecycle status (`QUEUED`, `RUNNING`, `COMPLETED`, `DEGRADED`, `FAILED`).
- `input_hash`: SHA-256 digest of `(description + sorted photo sha256s + user_label + pipeline_version)`. Prevents redundant runs when content has not changed.
- `final_label`: Overall output label (`FLOOD`, `FIRE`, `CYCLONE`, or `UNDETERMINED`).
- `model_confidence`: Overall fused confidence score (0.0 to 1.0).
- `confidence_level`: `HIGH` ($\ge 0.80$), `MEDIUM` ($0.60$–$0.79$), or `LOW` ($< 0.60$).
- `fused_probabilities`: JSONB object with the complete probability distribution.
- `human_review_required`: Boolean flag indicating whether human review is necessary.

---

## 7. Operations & Maintenance

### Environment Variables

Configure the following in the backend environment:

| Variable | Default | Purpose |
|---|---|---|
| `CLASSIFIER_MODE` | `off` | Pipeline activation: `off` (disabled), `shadow` (runs in background without affecting operations), or `live`. |
| `CLASSIFIER_SWEEP_TOKEN` | — | Secret token required to trigger the internal sweep endpoint. |
| `DISASTER_CLASSIFIER_URL` | — | `https://it314-software-project-text-classifier.onrender.com/predict` |
| `AI_IMAGE_SERVICE_URL` | — | `https://it314-software-project-dktp.onrender.com` |

### CLI Manual Execution

To manually process pending classification jobs and recover stale rows from the command line:

```bash
cd backend
python -m app.cli classify-pending --limit 50
```

### Automated Stale Job Sweep

If a worker crashes or an external API hangs, jobs stuck in `RUNNING` for longer than 10 minutes are reset back to `QUEUED` via the sweep endpoint:

```bash
curl -X POST "https://<backend-url>/api/v1/internal/classification/sweep?limit=50" \
     -H "X-Classification-Sweep-Token: <CLASSIFIER_SWEEP_TOKEN>"
```

This endpoint is also triggered automatically on a schedule by the `.github/workflows/classification-sweep.yml` GitHub Actions workflow.

---

## 8. Verification & Testing

Run unit tests for the classification service:

```bash
# Test clients, probability fusion, and worker logic
python -m pytest backend/tests/test_classification_clients.py \
                 backend/tests/test_classification_fusion.py \
                 backend/tests/test_classification_worker.py -v

# Linter check
python -m ruff check backend/
```
