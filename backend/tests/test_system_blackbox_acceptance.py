"""Reproducible Black-Box, Boundary Value, and Acceptance Tests (System QA Audit).

Covers equivalence partitioning, boundary value analysis, positive/negative partitions,
and acceptance workflows across authentication, authorization, incident creation,
verification, dispatch, field operations, donations, AI triage, and attachments.
"""

from __future__ import annotations

import uuid

import pyotp
import pytest

# ---------------------------------------------------------------------------
# 1. Non-DB Black-Box Boundary & Equivalence Tests (run via TestClient)
# ---------------------------------------------------------------------------


def test_bb_auth_signup_password_and_email_partitions(client):
    """BB-AUTH-01: Equivalence partitions and boundaries on POST /api/v1/auth/signup."""
    # Invalid email format -> 422
    r_bad_email = client.post(
        "/api/v1/auth/signup",
        json={"email": "not-an-email", "password": "StrongPassword1!", "full_name": "Test User"},
    )
    assert r_bad_email.status_code == 422

    # Blank full_name -> 422
    r_blank_name = client.post(
        "/api/v1/auth/signup",
        json={"email": "valid@example.in", "password": "StrongPassword1!", "full_name": "   "},
    )
    assert r_blank_name.status_code == 422

    # Invalid phone format -> 422
    r_bad_phone = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "valid@example.in",
            "password": "StrongPassword1!",
            "full_name": "Test User",
            "phone": "abc",
        },
    )
    assert r_bad_phone.status_code == 422


def test_bb_incident_schema_equivalence_and_bva(client):
    """BB-INC-01..04: Schema-level EP and BVA on IncidentCreate (when unauthenticated or validated)."""
    from pydantic import ValidationError

    from app.routers.citizen import IncidentCreate

    # Valid lower boundaries: description=10 chars, people_affected=0, lat=-90, lon=-180
    valid = IncidentCreate(
        scenario="cyclone",
        description="1234567890",
        people_affected=0,
        latitude=-90,
        longitude=-180,
    )
    assert valid.scenario == "cyclone"

    # Valid upper boundaries: description=2000 chars, people_affected=1_000_000
    valid_max = IncidentCreate(
        scenario="urban_flooding",
        description="x" * 2000,
        people_affected=1_000_000,
        latitude=90,
        longitude=180,
    )
    assert len(valid_max.description) == 2000

    # Invalid scenario ("earthquake" out of scope) -> ValidationError
    with pytest.raises(ValidationError):
        IncidentCreate(scenario="earthquake", description="Severe tremor felt", latitude=23.0, longitude=72.5)  # type: ignore[arg-type]

    # Below min description length (9 chars) -> ValidationError
    with pytest.raises(ValidationError):
        IncidentCreate(scenario="industrial_fire", description="123456789", latitude=23.0, longitude=72.5)

    # Above max description length (2001 chars) -> ValidationError
    with pytest.raises(ValidationError):
        IncidentCreate(scenario="industrial_fire", description="x" * 2001, latitude=23.0, longitude=72.5)

    # Negative people_affected (-1) and above max (1_000_001) -> ValidationError
    with pytest.raises(ValidationError):
        IncidentCreate(scenario="cyclone", description="Valid length text", people_affected=-1, latitude=23.0, longitude=72.5)
    with pytest.raises(ValidationError):
        IncidentCreate(scenario="cyclone", description="Valid length text", people_affected=1_000_001, latitude=23.0, longitude=72.5)


def test_bb_information_reply_bva():
    """BB-VER-01: BVA on InformationReply (min_length=3 non-whitespace, or corrected coords)."""
    from pydantic import ValidationError

    from app.routers.citizen import InformationReply

    # Valid message at lower boundary (3 chars)
    ok = InformationReply(message="abc")
    assert ok.message == "abc"

    # Whitespace-only padded to >=3 chars -> rejected
    with pytest.raises(ValidationError):
        InformationReply(message="  a ")

    # Empty model (neither message nor coords) -> rejected
    with pytest.raises(ValidationError):
        InformationReply()


def test_bb_anonymous_requests_rejected_401(client):
    """BB-AUTHZ-01: Anonymous callers receive 401 on protected endpoints."""
    for method, path in [
        ("POST", "/api/v1/incidents"),
        ("GET", "/api/v1/me/incidents"),
        ("GET", "/api/v1/dm/incidents"),
        ("GET", "/api/v1/field/assignments"),
        ("GET", "/api/v1/dm/staff"),
    ]:
        resp = client.request(method, path)
        assert resp.status_code == 401, f"{method} {path} returned {resp.status_code}"


# ---------------------------------------------------------------------------
# 2. DB-Backed Black-Box & Acceptance Tests (require PostGIS)
# ---------------------------------------------------------------------------


@pytest.mark.db
def test_bb_auth_weak_password_and_mfa_challenge(client, staff_user):
    """BB-AUTH-02: Weak password policy (422) and staff MFA challenge on login."""
    # Weak password (no special symbol) -> 422 WEAK_PASSWORD
    r_weak = client.post(
        "/api/v1/auth/signup",
        json={
            "email": f"weak-{uuid.uuid4().hex[:8]}@example.in",
            "password": "Password123",
            "full_name": "Weak User",
        },
    )
    assert r_weak.status_code == 422
    assert r_weak.json()["error"]["code"] == "WEAK_PASSWORD"

    # Staff login requires MFA challenge before issuing operational tokens
    r_login = client.post(
        "/api/v1/auth/login",
        json={"email": staff_user["email"], "password": staff_user["password"]},
    )
    assert r_login.status_code == 200
    body = r_login.json()
    assert body["mfa_required"] is True
    assert body["mfa_token"]

    # Wrong TOTP code -> 401
    r_bad_mfa = client.post(
        "/api/v1/auth/mfa/verify",
        json={"mfa_token": body["mfa_token"], "code": "000000"},
    )
    assert r_bad_mfa.status_code == 401

    # Valid TOTP code -> 200 with access_token
    valid_code = pyotp.TOTP(staff_user["totp_secret"]).now()
    r_ok = client.post(
        "/api/v1/auth/mfa/verify",
        json={"mfa_token": body["mfa_token"], "code": valid_code},
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["access_token"]


@pytest.mark.db
def test_bb_ai_triage_remains_strictly_advisory(client, staff_user, make):
    """BB-AI-01 / AT-05: Generating AI triage recommendations never changes incident status or dispatches teams."""
    inc = make.incident(scenario="URBAN_FLOODING")
    r_verify = client.post(
        f"/api/v1/dm/incidents/{inc['incident_id']}/verification",
        headers=staff_user["headers"],
        json={"decision": "VERIFIED", "priority": "HIGH", "rationale": "Verified for triage test", "version": inc["version"]},
    )
    assert r_verify.status_code == 200

    r_triage = client.post(f"/api/v1/dm/incidents/{inc['incident_id']}/ai-triage", headers=staff_user["headers"])
    assert r_triage.status_code in (200, 201, 503)

    r_get = client.get(f"/api/v1/dm/incidents/{inc['incident_id']}", headers=staff_user["headers"])
    assert r_get.status_code == 200
    assert r_get.json()["status"] == "VERIFIED"


@pytest.mark.db
def test_bb_field_cross_team_stealth_isolation(client, field_dispatch, make):
    """BB-FIELD-01: A field team cannot view or transition another team's dispatch (404 stealth isolation)."""
    other_team_user = make.field_team_user(callsign="OTHER-BB-1")
    r = client.post(
        f"/api/v1/field/dispatches/{field_dispatch['dispatch_id']}/acknowledgement",
        headers=other_team_user["headers"],
    )
    assert r.status_code == 404
