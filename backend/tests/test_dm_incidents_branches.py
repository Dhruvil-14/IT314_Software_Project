"""Branch coverage for the DM incidents router (app/routers/dm/incidents.py).

Covers the paths the main incident tests leave out: the date-range, text, priority and radius list filters,
an unpaired near_lat/near_lon (422), an unknown incident's detail (404), a priority sent with a
non-verifying decision (422, nothing changes) and setting a priority on a rejected incident (409).
"""

import uuid
from datetime import UTC, datetime, timedelta

import pytest

pytestmark = pytest.mark.db

BASE = "/api/v1/dm"


def _err(res) -> dict:
    data = res.json()
    assert "error" in data, data
    return data["error"]


def _ids(client, staff, **params):
    r = client.get(f"{BASE}/incidents", headers=staff["headers"], params={"limit": 100, **params})
    assert r.status_code == 200, r.text
    return {item["incident_id"] for item in r.json()["items"]}


def _state(sql, incident):
    return sql.execute("SELECT status, verified_priority, version FROM incidents WHERE incident_id = %s",
                       (incident["incident_id"],)).fetchone()


def test_list_filters_by_date_range_and_text(client, make, sql):
    staff = make.staff()
    marker = uuid.uuid4().hex[:10]
    recent = make.incident(address_text=f"Ellis Bridge {marker}", status="VERIFIED", verified_priority="HIGH")
    old = make.incident(address_text=f"Paldi {marker}")
    sql.execute("UPDATE incidents SET submitted_at = now() - interval '40 days' WHERE incident_id = %s",
                (old["incident_id"],))
    today = datetime.now(UTC).date()
    recent_id, old_id = str(recent["incident_id"]), str(old["incident_id"])

    assert _ids(client, staff, q=marker) == {recent_id, old_id}
    assert _ids(client, staff, q=f"  Paldi {marker} ") == {old_id}
    assert _ids(client, staff, q=marker, **{"from": str(today - timedelta(days=7))}) == {recent_id}
    assert _ids(client, staff, q=marker, to=str(today - timedelta(days=30))) == {old_id}
    assert _ids(client, staff, q=marker, **{"from": str(today - timedelta(days=60)),
                                             "to": str(today + timedelta(days=1))}) == {recent_id, old_id}
    assert _ids(client, staff, q=marker, priority="HIGH") == {recent_id}
    assert _ids(client, staff, q=marker, priority=["HIGH", "UNASSIGNED"]) == {recent_id, old_id}
    assert _ids(client, staff, q=marker, near_lat=23.0225, near_lon=72.5714, radius_km=1) == {recent_id, old_id}
    assert _ids(client, staff, q=marker, near_lat=21.17, near_lon=72.83, radius_km=1) == set()


def test_list_requires_both_near_coordinates(client, make):
    staff = make.staff()
    r = client.get(f"{BASE}/incidents", headers=staff["headers"], params={"near_lat": 23.02})
    assert r.status_code == 422, r.text
    assert _err(r)["code"] == "VALIDATION_FAILED"
    assert "together" in _err(r)["message"]


def test_unknown_incident_detail_is_404(client, make):
    staff = make.staff()
    r = client.get(f"{BASE}/incidents/{uuid.uuid4()}", headers=staff["headers"])
    assert r.status_code == 404, r.text
    assert _err(r)["code"] == "NOT_FOUND"


@pytest.mark.parametrize("decision", ["REJECTED", "NEEDS_INFORMATION"])
def test_priority_only_allowed_with_a_verified_decision(client, make, sql, decision):
    staff = make.staff("DISPATCH", "SUPERVISOR")
    inc = make.incident()
    before = _state(sql, inc)

    r = client.post(f"{BASE}/incidents/{inc['incident_id']}/verification", headers=staff["headers"],
                    json={"decision": decision, "rationale": "Caller could not be reached",
                          "priority": "HIGH", "version": before["version"]})

    assert r.status_code == 422, r.text
    assert _err(r)["code"] == "VALIDATION_FAILED"
    assert _state(sql, inc) == before


def test_rejected_incident_cannot_be_prioritised(client, make, sql):
    staff = make.staff("DISPATCH", "SUPERVISOR")
    inc = make.incident(status="REJECTED")
    before = _state(sql, inc)

    r = client.put(f"{BASE}/incidents/{inc['incident_id']}/priority", headers=staff["headers"],
                   json={"priority": "CRITICAL", "rationale": "Escalated by phone", "version": before["version"]})

    assert r.status_code == 409, r.text
    assert _err(r)["code"] == "INVALID_TRANSITION"
    assert _state(sql, inc) == before
    assert sql.execute("SELECT 1 FROM audit_logs WHERE action = 'PRIORITY_SET' AND entity_id = %s",
                       (inc["incident_id"],)).fetchone() is None
