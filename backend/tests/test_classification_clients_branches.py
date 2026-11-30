"""Branch coverage for the classifier HTTP clients (app/services/classification/clients.py).

Covers the paths the contract tests leave out: boolean and non-numeric probabilities, a description
that is empty after PII scrubbing (no request is sent), every malformed-response guard for both the
text and the image client, unexpected errors (logged, never raised), and an image base URL that
already ends in /predict. HTTP is always mocked; nothing leaves the machine.
"""

import logging
from unittest.mock import patch

import httpx
import pytest

from app.services.classification.clients import (
    ClassifierValidationError,
    _validate_probabilities,
    classify_image,
    classify_text,
)

TEXT_URL = "https://text-classifier.example.test/predict"
IMAGE_URL = "https://image-classifier.example.test"
LOGGER = "drch.classification.clients"

TEXT_PROBS = {"Flood": 0.82, "Fire": 0.03, "Cyclone": 0.08, "Earthquake": 0.02, "Non-Disaster": 0.05}
IMAGE_PROBS = {
    "earthquake": 0.01, "fire": 0.01, "flood": 0.91, "hurricane": 0.04,
    "landslide": 0.01, "not_disaster": 0.01, "other_disaster": 0.01,
}


def _text(payload, caplog):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    with patch("httpx.post", return_value=httpx.Response(200, json=payload)) as post:
        result = classify_text("Water entering homes near Ellis Bridge", endpoint_url=TEXT_URL)
    assert post.call_count == 1
    return result


def _image(payload, caplog):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    with patch("httpx.post", return_value=httpx.Response(200, json=payload)) as post:
        result = classify_image(b"jpeg-bytes", base_url=IMAGE_URL)
    assert post.call_count == 1
    return result


# ── probability validation ──────────────────────────────────────────────────────


def test_validate_probabilities_rejects_boolean_values():
    with pytest.raises(ClassifierValidationError, match="boolean probability for key Flood"):
        _validate_probabilities({"Flood": True, "Fire": 0.0})


def test_validate_probabilities_rejects_non_numeric_values():
    with pytest.raises(ClassifierValidationError, match="Non-numeric probability for key Fire") as exc:
        _validate_probabilities({"Flood": 0.5, "Fire": "half"})
    assert isinstance(exc.value.__cause__, ValueError)
    with pytest.raises(ClassifierValidationError, match="Non-numeric"):
        _validate_probabilities({"Flood": None})


@pytest.mark.parametrize("probs", [None, {}, [0.5, 0.5]])
def test_validate_probabilities_rejects_missing_dict(probs):
    with pytest.raises(ClassifierValidationError, match="Missing or invalid"):
        _validate_probabilities(probs)


def test_validate_probabilities_clamps_tiny_rounding_errors():
    cleaned = _validate_probabilities({"Flood": 1.0000005, "Fire": -0.0000005})
    assert cleaned == {"Flood": 1.0, "Fire": 0.0}


# ── text classifier ─────────────────────────────────────────────────────────────


def test_text_blank_after_scrubbing_sends_nothing(caplog):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    with patch("httpx.post") as post:
        assert classify_text("   \n\t ", endpoint_url=TEXT_URL) is None
    post.assert_not_called()
    assert "empty after PII scrubbing" in caplog.text


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (["Flood", 0.9], "not a JSON object"),
        ({"prediction": "  ", "confidence": 0.9, "probabilities": TEXT_PROBS}, "empty prediction"),
        ({"prediction": 7, "confidence": 0.9, "probabilities": TEXT_PROBS}, "empty prediction"),
        ({"prediction": "Flood", "probabilities": TEXT_PROBS}, "Invalid confidence"),
        ({"prediction": "Flood", "confidence": True, "probabilities": TEXT_PROBS}, "Invalid confidence"),
        ({"prediction": "Flood", "confidence": 1.5, "probabilities": TEXT_PROBS}, "Confidence out of bounds"),
        ({"prediction": "Flood", "confidence": -0.1, "probabilities": TEXT_PROBS}, "Confidence out of bounds"),
    ],
)
def test_text_malformed_responses_return_none(caplog, payload, message):
    assert _text(payload, caplog) is None
    assert "Text classifier validation failed" in caplog.text
    assert message in caplog.text


def test_text_unexpected_error_is_logged_not_raised(caplog):
    payload = {"prediction": "Flood", "confidence": "high", "probabilities": TEXT_PROBS}
    assert _text(payload, caplog) is None
    assert "Unexpected error during text classification" in caplog.text


def test_text_invalid_json_body_is_handled(caplog):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    with patch("httpx.post", return_value=httpx.Response(200, text="<html>gateway</html>")):
        assert classify_text("Fire at the chemical plant", endpoint_url=TEXT_URL) is None
    assert "Unexpected error during text classification" in caplog.text


def test_text_connection_error_returns_none(caplog):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    with patch("httpx.post", side_effect=OSError("network down")):
        assert classify_text("Cyclone warning in Kutch", endpoint_url=TEXT_URL) is None
    assert "Text classifier request failed: OSError" in caplog.text


# ── image classifier ────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ("flood", "not a JSON object"),
        ({"prediction": "", "confidence": 0.9, "all_probabilities": IMAGE_PROBS}, "empty prediction"),
        ({"prediction": "flood", "confidence": None, "all_probabilities": IMAGE_PROBS}, "Invalid confidence"),
        ({"prediction": "flood", "confidence": False, "all_probabilities": IMAGE_PROBS}, "Invalid confidence"),
        ({"prediction": "flood", "confidence": 2, "all_probabilities": IMAGE_PROBS}, "Confidence out of bounds"),
    ],
)
def test_image_malformed_responses_return_none(caplog, payload, message):
    assert _image(payload, caplog) is None
    assert "Image classifier validation failed" in caplog.text
    assert message in caplog.text


def test_image_unexpected_error_is_logged_not_raised(caplog):
    payload = {"prediction": "flood", "confidence": [0.9], "all_probabilities": IMAGE_PROBS}
    assert _image(payload, caplog) is None
    assert "Unexpected error during image classification" in caplog.text


def test_image_base_url_already_ending_in_predict_is_not_doubled():
    payload = {"prediction": " fire ", "confidence": 0.7, "needs_review": True,
               "all_probabilities": {**IMAGE_PROBS, "fire": 0.70, "flood": 0.22}}
    with patch("httpx.post", return_value=httpx.Response(200, json=payload)) as post:
        result = classify_image(b"png-bytes", filename="a.png", content_type="image/png",
                                base_url="https://image-classifier.example.test/predict/")
    assert post.call_args.args[0] == "https://image-classifier.example.test/predict"
    assert post.call_args.kwargs["files"] == {"file": ("a.png", b"png-bytes", "image/png")}
    assert result is not None
    assert result.raw_prediction == "fire"
    assert result.needs_review is True
    assert result.evidence_id is None
    assert result.collapsed_top1 == "FIRE"
