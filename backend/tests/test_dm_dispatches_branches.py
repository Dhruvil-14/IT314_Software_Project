"""Branch coverage for the DM dispatch router (app/routers/dm/dispatches.py).

Covers the paths the main dispatch tests leave out:
- create: duplicate resource lines (422), missing priority (409 PRIORITY_REQUIRED), unknown or
  inactive agency (422 UNKNOWN_AGENCY); none of them creates a dispatch or reserves a resource;
- queue filters (status, active, overdue, incident_id);
- escalation of an acknowledged dispatch (409) and without the supervisor permission (403);
- agency messages: dispatch from another incident (422), unknown recipient (422), list filters by
  incident and status, single-message read (200 / 404) and repeated outcome events (404 / 409).
"""

import uuid
from decimal import Decimal

import pytest

from app.routers.dm import dispatches as dispatches_router

pytestmark = pytest.mark.db

BASE = "/api/v1/dm"


def _err(res) -> dict:
    data = res.json()
    assert "error" in data, data
    return data["error"]


def _verified(make):
    return make.incident(status="VERIFIED", verified_priority="HIGH")


def _create(client, staff, incident, agency, resources, **extra):
    return client.post(
        f"{BASE}/incidents/{incident['incident_id']}/dispatches",
        headers=staff["headers"],
        json={
            "receiving_agency_id": str(agency["agency_id"]),
            "instructions": "Send boat team to the junction",
            "resources": [{"resource_id": str(r["resource_id"]), "quantity": 1} for r in resources],
            **extra,
        },
    )


def _dispatch_count(sql, incident_id):
    return sql.execute("SELECT COUNT(*) AS n FROM dispatch_orders WHERE incident_id = %s",
                       (incident_id,)).fetchone()["n"]


def _available(sql, resource_id):
    return sql.execute("SELECT quantity_available FROM resources WHERE resource_id = %s",
                       (resource_id,)).fetchone()["quantity_available"]


# ── create_dispatch guards ──────────────────────────────────────────────────────


def test_duplicate_resource_lines_are_rejected_before_any_write(client, make, sql):
    dispatcher = make.staff("DISPATCH")
    inc, agency, res = _verified(make), make.agency(), make.resource(quantity=3)

    r = _create(client, dispatcher, inc, agency, [res, res])

    assert r.status_code == 422, r.text
    assert _err(r)["code"] == "VALIDATION_FAILED"
    assert _dispatch_count(sql, inc["incident_id"]) == 0
    assert _available(sql, res["resource_id"]) == Decimal(3)


def test_missing_verified_priority_is_a_conflict(client, make, sql, monkeypatch):
    """The schema forbids a VERIFIED incident without a priority, so the router's own guard is
    reached by handing it such a row; it must refuse before writing anything."""
    dispatcher = make.staff("DISPATCH")
    inc, agency, res = _verified(make), make.agency(), make.resource()
    original = dispatches_router.lock_incident

    def _without_priority(conn, incident_id):
        return {**original(conn, incident_id), "verified_priority": None}

    monkeypatch.setattr(dispatches_router, "lock_incident", _without_priority)

    r = _create(client, dispatcher, inc, agency, [res])

    assert r.status_code == 409, r.text
    assert _err(r)["code"] == "PRIORITY_REQUIRED"
    assert _dispatch_count(sql, inc["incident_id"]) == 0
    assert _available(sql, res["resource_id"]) == Decimal(1)


@pytest.mark.parametrize("agency_kind", ["inactive", "unknown"])
def test_inactive_or_unknown_agency_is_rejected(client, make, sql, agency_kind):
    dispatcher = make.staff("DISPATCH")
    inc, res = _verified(make), make.resource()
    agency = make.agency(active=False) if agency_kind == "inactive" else {"agency_id": uuid.uuid4()}

    r = _create(client, dispatcher, inc, agency, [res])

    assert r.status_code == 422, r.text
    assert _err(r)["code"] == "UNKNOWN_AGENCY"
    assert _dispatch_count(sql, inc["incident_id"]) == 0
    assert _available(sql, res["resource_id"]) == Decimal(1)


# ── queue filters ───────────────────────────────────────────────────────────────


def test_dispatch_queue_filters(client, make, sql):
    dispatcher = make.staff("DISPATCH")
    inc, agency = _verified(make), make.agency()
    first = _create(client, dispatcher, inc, agency, [make.resource()])
    second = _create(client, dispatcher, inc, agency, [make.resource()])
    assert first.status_code == 201 and second.status_code == 201
    first_id, second_id = first.json()["dispatch_id"], second.json()["dispatch_id"]
    ack = client.post(f"{BASE}/dispatches/{second_id}/acknowledgement", headers=dispatcher["headers"],
                      json={"acknowledged_by": "Control room", "channel": "PHONE"})
    assert ack.status_code == 200, ack.text
    # Age the first order past the acknowledgement timeout so it counts as overdue.
    sql.execute("UPDATE dispatch_orders SET created_at = now() - interval '2 hours' WHERE dispatch_id = %s",
                (first_id,))

    def ids(**params):
        r = client.get(f"{BASE}/dispatches", headers=dispatcher["headers"],
                       params={"incident_id": str(inc["incident_id"]), **params})
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["ack_timeout_minutes"] == 15
        return {item["dispatch_id"] for item in body["items"]}

    assert ids() == {first_id, second_id}
    assert ids(status="ACKNOWLEDGED") == {second_id}
    assert ids(status=["REQUESTED", "ACKNOWLEDGED"]) == {first_id, second_id}
    assert ids(active="true") == {first_id, second_id}
    assert ids(overdue="true") == {first_id}
    assert ids(status="COMPLETED") == set()

    other = client.get(f"{BASE}/dispatches", headers=dispatcher["headers"],
                       params={"incident_id": str(uuid.uuid4())})
    assert other.json()["items"] == []
    bad = client.get(f"{BASE}/dispatches", headers=dispatcher["headers"], params={"status": "LOST"})
    assert bad.status_code == 422


# ── escalation ─────────────────────────────────────────────────────────────────


def test_escalation_needs_supervisor_and_an_unacknowledged_dispatch(client, make, sql):
    dispatcher = make.staff("DISPATCH")
    supervisor = make.staff("DISPATCH", "SUPERVISOR")
    inc, agency = _verified(make), make.agency()
    created = _create(client, dispatcher, inc, agency, [make.resource()])
    dispatch_id = created.json()["dispatch_id"]

    denied = client.post(f"{BASE}/dispatches/{dispatch_id}/escalation", headers=dispatcher["headers"],
                         json={"reason": "No answer from the agency"})
    assert denied.status_code == 403
    assert _err(denied)["code"] == "PERMISSION_REQUIRED"

    client.post(f"{BASE}/dispatches/{dispatch_id}/acknowledgement", headers=dispatcher["headers"],
                json={"acknowledged_by": "Control room", "channel": "RADIO"})
    r = client.post(f"{BASE}/dispatches/{dispatch_id}/escalation", headers=supervisor["headers"],
                    json={"reason": "No answer from the agency"})

    assert r.status_code == 409, r.text
    assert _err(r)["code"] == "DISPATCH_STATE_CONFLICT"
    row = sql.execute("SELECT status FROM dispatch_orders WHERE dispatch_id = %s", (dispatch_id,)).fetchone()
    assert row["status"] == "ACKNOWLEDGED"


# ── agency messages ─────────────────────────────────────────────────────────────


def _send(client, staff, incident, agencies, **extra):
    return client.post(
        f"{BASE}/incidents/{incident['incident_id']}/agency-messages",
        headers=staff["headers"],
        json={
            "recipient_agency_ids": [str(a["agency_id"]) for a in agencies],
            "subject": "Road closure update",
            "body": "Ashram Road underpass closed; use the river front road.",
            **extra,
        },
    )


def test_agency_message_dispatch_must_belong_to_the_incident(client, make, sql):
    dispatcher = make.staff("DISPATCH")
    inc_a, inc_b, agency = _verified(make), _verified(make), make.agency()
    dispatch_b = _create(client, dispatcher, inc_b, agency, [make.resource()]).json()["dispatch_id"]

    r = _send(client, dispatcher, inc_a, [agency], dispatch_id=dispatch_b)

    assert r.status_code == 422, r.text
    assert _err(r)["code"] == "VALIDATION_FAILED"
    assert sql.execute("SELECT 1 FROM agency_messages WHERE incident_id = %s",
                       (inc_a["incident_id"],)).fetchone() is None


def test_agency_message_with_unknown_or_inactive_recipient_is_rejected(client, make, sql):
    staff = make.staff()
    inc = make.incident()

    r = _send(client, staff, inc, [make.agency(), make.agency(active=False)])

    assert r.status_code == 422, r.text
    assert _err(r)["code"] == "UNKNOWN_AGENCY"
    assert sql.execute("SELECT 1 FROM agency_messages WHERE incident_id = %s",
                       (inc["incident_id"],)).fetchone() is None


def test_agency_message_list_filters_detail_and_events(client, make, sql):
    staff = make.staff()
    inc, other_inc = make.incident(), make.incident()
    sent = _send(client, staff, inc, [make.agency(), make.agency()])
    assert sent.status_code == 201, sent.text
    first, second = (item["message_id"] for item in sent.json()["items"])
    assert _send(client, staff, other_inc, [make.agency()]).status_code == 201

    def ids(**params):
        r = client.get(f"{BASE}/agency-messages", headers=staff["headers"], params=params)
        assert r.status_code == 200, r.text
        return {item["message_id"] for item in r.json()["items"]}

    assert ids(incident_id=str(inc["incident_id"])) == {first, second}
    assert ids(incident_id=str(inc["incident_id"]), status="QUEUED") == {first, second}

    ack = client.post(f"{BASE}/agency-messages/{first}/events", headers=staff["headers"],
                      json={"outcome": "ACKNOWLEDGED", "note": "Confirmed by duty officer"})
    assert ack.status_code == 200, ack.text
    assert ack.json()["status"] == "ACKNOWLEDGED"
    assert ack.json()["last_recorded_event"]["note"] == "Confirmed by duty officer"

    assert ids(incident_id=str(inc["incident_id"]), status="ACKNOWLEDGED") == {first}
    assert first in ids(status="ACKNOWLEDGED")
    assert ids(incident_id=str(inc["incident_id"]), status="FAILED") == set()

    detail = client.get(f"{BASE}/agency-messages/{first}", headers=staff["headers"])
    assert detail.status_code == 200, detail.text
    assert detail.json()["message_id"] == first
    assert detail.json()["incident_id"] == str(inc["incident_id"])
    assert detail.json()["status"] == "ACKNOWLEDGED"

    repeat = client.post(f"{BASE}/agency-messages/{first}/events", headers=staff["headers"],
                         json={"outcome": "FAILED", "note": "Line dropped"})
    assert repeat.status_code == 409
    assert _err(repeat)["code"] == "MESSAGE_STATE_CONFLICT"
    audit = sql.execute("SELECT action FROM audit_logs WHERE entity_type = 'agency_message' AND entity_id = %s "
                        "ORDER BY audit_id", (first,)).fetchall()
    assert [a["action"] for a in audit] == ["MESSAGE_QUEUED", "MESSAGE_ACKNOWLEDGED"]


def test_agency_message_unknown_id_is_404(client, make, citizen_user):
    staff = make.staff()
    missing = uuid.uuid4()

    read = client.get(f"{BASE}/agency-messages/{missing}", headers=staff["headers"])
    event = client.post(f"{BASE}/agency-messages/{missing}/events", headers=staff["headers"],
                        json={"outcome": "FAILED", "note": "Number unreachable"})
    citizen = client.get(f"{BASE}/agency-messages/{missing}", headers=citizen_user["headers"])

    assert read.status_code == 404 and _err(read)["code"] == "NOT_FOUND"
    assert event.status_code == 404 and _err(event)["code"] == "NOT_FOUND"
    assert citizen.status_code == 403 and _err(citizen)["code"] == "ROLE_REQUIRED"


def test_agency_message_list_rejects_unknown_status(client, make):
    staff = make.staff()
    r = client.get(f"{BASE}/agency-messages", headers=staff["headers"], params={"status": "LOST"})
    assert r.status_code == 422
