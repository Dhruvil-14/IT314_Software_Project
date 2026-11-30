"""DM aid router: oversight views, contribution review, needs, allocations, delivery events and campaigns.

Complements test_content_aid.py with the filters, refusals (404/409/422), role checks and audit rows
that the happy-path workflow tests there do not reach.
"""

import uuid
from decimal import Decimal

import pytest

from tests.conftest import unique

pytestmark = pytest.mark.db

BASE = "/api/v1/dm"


def _contribution(sql, make, aid_type="WATER", unit="BOXES", quantity=50, status="REGISTERED", need_id=None):
    donor = make.user("NORMAL_USER", mfa=False)
    return sql.execute(
        "INSERT INTO aid_contributions (contributor_id, aid_type, quantity, unit, status, need_id) "
        "VALUES (%s, %s, %s, %s, %s, %s) RETURNING *",
        (donor["user_id"], aid_type, quantity, unit, status, need_id),
    ).fetchone()


def _need(sql, aid_type, unit="BOXES", required=100, fulfilled=0, is_open=True, incident_id=None):
    return sql.execute(
        "INSERT INTO aid_needs (incident_id, aid_type, unit, quantity_required, quantity_fulfilled, is_open) "
        "VALUES (%s, %s, %s, %s, %s, %s) RETURNING *",
        (incident_id, aid_type, unit, required, fulfilled, is_open),
    ).fetchone()


def _aid_type():
    return unique("AID").upper().replace("-", "_")


def _audit(sql, entity_id, action):
    return sql.execute(
        "SELECT actor_id, action, result, rationale, before_state, after_state FROM audit_logs "
        "WHERE entity_id = %s AND action = %s ORDER BY audit_id",
        (entity_id, action),
    ).fetchall()


# ------------------------------------------------------------------- access control


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/oversight/aid"),
        ("get", "/oversight/donations"),
        ("get", "/aid-contributions"),
        ("get", "/needs"),
        ("get", "/allocations"),
        ("get", "/campaigns"),
    ],
)
def test_aid_routes_refuse_non_dm_roles(client, make, sql, method, path):
    citizen = make.citizen()
    r = getattr(client, method)(f"{BASE}{path}", headers=citizen["headers"])
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "ROLE_REQUIRED"
    denied = sql.execute(
        "SELECT result, rationale FROM audit_logs WHERE actor_id = %s AND action = 'ACCESS_DENIED'",
        (citizen["user_id"],),
    ).fetchall()
    assert denied and denied[-1]["result"] == "DENIED" and path in denied[-1]["rationale"]


def test_aid_routes_need_mfa_for_staff(client, make):
    user = make.user("DISASTER_MGMT")
    r = client.get(f"{BASE}/needs", headers=make.token(user, mfa=False))
    assert r.status_code == 401 and r.json()["error"]["code"] == "MFA_REQUIRED"


def test_field_team_cannot_create_needs(client, make):
    field = make.field_team_user()
    r = client.post(f"{BASE}/needs", headers=field["headers"],
                    json={"aid_type": "water", "unit": "boxes", "quantity_required": 5})
    assert r.status_code == 403 and r.json()["error"]["code"] == "ROLE_REQUIRED"


# -------------------------------------------------------------------- aid oversight


def test_aid_oversight_lists_open_needs_with_in_flight_quantities(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    inc = make.incident()
    open_need = _need(sql, kind, required=100, incident_id=inc["incident_id"])
    closed_need = _need(sql, kind, unit="KITS", is_open=False)
    _contribution(sql, make, kind, "BOXES", 30, status="ALLOCATED", need_id=open_need["need_id"])
    _contribution(sql, make, kind, "BOXES", 15, status="IN_TRANSIT", need_id=open_need["need_id"])
    _contribution(sql, make, kind, "BOXES", 40, status="VERIFIED")

    r = client.get(f"{BASE}/oversight/aid", headers=staff["headers"])

    assert r.status_code == 200
    body = r.json()
    needs = {n["need_id"]: n for n in body["open_needs"]}
    assert str(closed_need["need_id"]) not in needs
    mine = needs[str(open_need["need_id"])]
    assert Decimal(str(mine["in_flight"])) == 45
    assert mine["incident_ref"] == inc["incident_ref"]
    summary = {(row["aid_type"], row["status"]) for row in body["by_type_and_status"]}
    assert {(kind, "ALLOCATED"), (kind, "IN_TRANSIT"), (kind, "VERIFIED")} <= summary


def test_donation_oversight_reports_failure_reasons_and_definitions(client, make, sql):
    staff = make.staff()
    camp = make.campaign()
    sql.execute(
        "INSERT INTO donations (campaign_id, amount, status, is_anonymous, idempotency_key) "
        "VALUES (%s, 75, 'FAILED', TRUE, %s)",
        (camp["campaign_id"], unique("idem")),
    )
    body = client.get(f"{BASE}/oversight/donations", headers=staff["headers"]).json()
    assert "UNKNOWN" in body["failed_by_reason"]
    assert body["failed_by_reason"]["UNKNOWN"]["count"] >= 1
    assert body["is_sandbox"] is True
    assert set(body["definitions"]) == {"confirmed", "pending", "failed", "failed_by_reason"}
    assert str(body["pending_timeout_minutes"]) in body["definitions"]["pending"]


# -------------------------------------------------------------------- contributions


def test_contribution_list_filters_by_status_and_aid_type_case_insensitively(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    registered = _contribution(sql, make, kind, status="REGISTERED")
    verified = _contribution(sql, make, kind, status="VERIFIED")
    _contribution(sql, make, kind, status="REJECTED")

    r = client.get(f"{BASE}/aid-contributions", headers=staff["headers"],
                   params={"aid_type": kind.lower(), "status": ["REGISTERED", "VERIFIED"]})

    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 2
    assert {i["contribution_id"] for i in body["items"]} == {
        str(registered["contribution_id"]), str(verified["contribution_id"])
    }
    assert all(i["contributor_name"] for i in body["items"])

    paged = client.get(f"{BASE}/aid-contributions", headers=staff["headers"],
                       params={"aid_type": kind, "limit": 1}).json()
    assert paged["total"] == 3 and len(paged["items"]) == 1


def test_contribution_list_without_filters_and_invalid_status(client, make, sql):
    staff = make.staff()
    _contribution(sql, make, _aid_type())
    ok = client.get(f"{BASE}/aid-contributions", headers=staff["headers"])
    assert ok.status_code == 200 and ok.json()["total"] >= 1
    bad = client.get(f"{BASE}/aid-contributions", headers=staff["headers"], params={"status": "LOST"})
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "VALIDATION_FAILED"


def test_rejecting_a_contribution_records_reviewer_and_audit(client, make, sql):
    staff = make.staff()
    aid = _contribution(sql, make, _aid_type())
    url = f"{BASE}/aid-contributions/{aid['contribution_id']}/verification"

    r = client.post(url, headers=staff["headers"], json={"decision": "REJECTED", "reason": "Expired stock"})

    assert r.status_code == 200
    assert r.json()["status"] == "REJECTED" and r.json()["verified_by_name"]
    row = sql.execute("SELECT status, verified_by FROM aid_contributions WHERE contribution_id = %s",
                      (aid["contribution_id"],)).fetchone()
    assert row == {"status": "REJECTED", "verified_by": staff["user_id"]}
    [entry] = _audit(sql, aid["contribution_id"], "AID_REJECTED")
    assert entry["actor_id"] == staff["user_id"] and entry["rationale"] == "Expired stock"
    assert entry["before_state"] == {"status": "REGISTERED"} and entry["after_state"] == {"status": "REJECTED"}

    again = client.post(url, headers=staff["headers"], json={"decision": "VERIFIED", "reason": "Second look"})
    assert again.status_code == 409 and again.json()["error"]["code"] == "INVALID_TRANSITION"
    assert "rejected" in again.json()["error"]["message"]


def test_verifying_unknown_contribution_is_404_and_reason_is_required(client, make, sql):
    staff = make.staff()
    missing = client.post(f"{BASE}/aid-contributions/{uuid.uuid4()}/verification", headers=staff["headers"],
                          json={"decision": "VERIFIED", "reason": "Checked"})
    assert missing.status_code == 404 and missing.json()["error"]["code"] == "NOT_FOUND"
    aid = _contribution(sql, make, _aid_type())
    short = client.post(f"{BASE}/aid-contributions/{aid['contribution_id']}/verification",
                        headers=staff["headers"], json={"decision": "VERIFIED", "reason": "ok"})
    assert short.status_code == 422
    assert sql.execute("SELECT status FROM aid_contributions WHERE contribution_id = %s",
                       (aid["contribution_id"],)).fetchone()["status"] == "REGISTERED"


# ----------------------------------------------------------------------------- needs


def test_need_list_filters_by_incident_and_open_state(client, make, sql):
    staff = make.staff()
    inc = make.incident()
    kind = _aid_type()
    open_need = _need(sql, kind, incident_id=inc["incident_id"])
    closed_need = _need(sql, kind, unit="KITS", is_open=False, incident_id=inc["incident_id"])

    only_open = client.get(f"{BASE}/needs", headers=staff["headers"],
                           params={"incident_id": str(inc["incident_id"])}).json()["items"]
    everything = client.get(f"{BASE}/needs", headers=staff["headers"],
                            params={"incident_id": str(inc["incident_id"]), "open_only": "false"}).json()["items"]

    assert [n["need_id"] for n in only_open] == [str(open_need["need_id"])]
    # Open needs are listed first.
    assert [n["need_id"] for n in everything] == [str(open_need["need_id"]), str(closed_need["need_id"])]
    assert all(n["incident_ref"] == inc["incident_ref"] for n in everything)

    unfiltered = client.get(f"{BASE}/needs", headers=staff["headers"]).json()["items"]
    assert all(n["is_open"] for n in unfiltered)
    assert str(closed_need["need_id"]) not in {n["need_id"] for n in unfiltered}


def test_need_creation_normalises_and_audits(client, make, sql):
    staff = make.staff()
    kind = unique("dry ration").replace("-", " ")
    r = client.post(f"{BASE}/needs", headers=staff["headers"], json={
        "aid_type": f"  {kind} ", "unit": "food kits", "quantity_required": "12.5",
        "delivery_address": "Ward 4 relief camp",
    })
    assert r.status_code == 201, r.text
    need = r.json()
    assert need["aid_type"] == kind.strip().upper().replace(" ", "_")
    assert need["unit"] == "FOOD_KITS" and need["incident_id"] is None and need["is_open"] is True
    assert Decimal(str(need["quantity_required"])) == Decimal("12.5")
    [entry] = _audit(sql, need["need_id"], "NEED_CREATED")
    assert entry["actor_id"] == staff["user_id"]
    assert entry["after_state"]["delivery_address"] == "Ward 4 relief camp"


def test_need_for_closed_or_unknown_incident_is_refused(client, make, sql):
    staff = make.staff()
    closed = make.incident(
        status="CLOSED", verified_priority="HIGH", verified_by=staff["user_id"],
        verified_at="2026-10-24T12:00:00Z", closed_at="2026-10-25T00:00:00Z",
    )
    for incident_id in (closed["incident_id"], uuid.uuid4()):
        r = client.post(f"{BASE}/needs", headers=staff["headers"], json={
            "aid_type": _aid_type(), "unit": "kits", "quantity_required": 5, "incident_id": str(incident_id),
        })
        assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"
        assert "closed" in r.json()["error"]["message"]


def test_duplicate_open_need_is_refused_with_existing_id(client, make, sql):
    staff = make.staff()
    inc = make.incident()
    kind = _aid_type()
    payload = {"aid_type": kind, "unit": "boxes", "quantity_required": 5, "incident_id": str(inc["incident_id"])}
    first = client.post(f"{BASE}/needs", headers=staff["headers"], json=payload)
    assert first.status_code == 201
    dup = client.post(f"{BASE}/needs", headers=staff["headers"], json={**payload, "aid_type": kind.lower()})
    assert dup.status_code == 409
    err = dup.json()["error"]
    assert err["code"] == "DUPLICATE_NEED" and err["details"] == {"need_id": first.json()["need_id"]}
    count = sql.execute("SELECT COUNT(*) AS n FROM aid_needs WHERE aid_type = %s", (kind,)).fetchone()["n"]
    assert count == 1


def test_need_update_changes_quantity_address_and_closes(client, make, sql):
    staff = make.staff()
    need = _need(sql, _aid_type(), required=20)
    url = f"{BASE}/needs/{need['need_id']}"

    r = client.patch(url, headers=staff["headers"], json={
        "quantity_required": 35, "delivery_address": "New camp gate", "reason": "Camp population grew",
    })
    assert r.status_code == 200
    assert Decimal(str(r.json()["quantity_required"])) == 35
    assert r.json()["delivery_address"] == "New camp gate" and r.json()["is_open"] is True

    closed = client.patch(url, headers=staff["headers"], json={"is_open": False, "reason": "Covered by state"})
    assert closed.status_code == 200 and closed.json()["is_open"] is False
    # COALESCE keeps fields the request leaves out.
    assert closed.json()["delivery_address"] == "New camp gate"

    entries = _audit(sql, need["need_id"], "NEED_UPDATED")
    assert [e["rationale"] for e in entries] == ["Camp population grew", "Covered by state"]
    assert entries[1]["after_state"] == {"is_open": False, "reason": "Covered by state"}


def test_need_update_refuses_dropping_below_delivered_plus_in_flight(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    need = _need(sql, kind, required=100, fulfilled=30)
    _contribution(sql, make, kind, "BOXES", 25, status="IN_TRANSIT", need_id=need["need_id"])
    url = f"{BASE}/needs/{need['need_id']}"

    too_low = client.patch(url, headers=staff["headers"], json={"quantity_required": 54, "reason": "Recount"})
    assert too_low.status_code == 409 and too_low.json()["error"]["code"] == "OVER_ALLOCATED"

    close = client.patch(url, headers=staff["headers"], json={"is_open": False, "reason": "Wrap up"})
    assert close.status_code == 409 and close.json()["error"]["code"] == "OPEN_ALLOCATIONS"

    exact = client.patch(url, headers=staff["headers"], json={"quantity_required": 55, "reason": "Recount"})
    assert exact.status_code == 200 and Decimal(str(exact.json()["quantity_required"])) == 55
    assert Decimal(str(exact.json()["in_flight"])) == 25
    assert len(_audit(sql, need["need_id"], "NEED_UPDATED")) == 1


def test_need_update_unknown_need_and_validation(client, make, sql):
    staff = make.staff()
    missing = client.patch(f"{BASE}/needs/{uuid.uuid4()}", headers=staff["headers"],
                           json={"is_open": False, "reason": "Close it"})
    assert missing.status_code == 404 and missing.json()["error"]["code"] == "NOT_FOUND"
    need = _need(sql, _aid_type())
    zero = client.patch(f"{BASE}/needs/{need['need_id']}", headers=staff["headers"],
                        json={"quantity_required": 0, "reason": "Zero"})
    assert zero.status_code == 422


# ----------------------------------------------------------------------- allocations


def test_allocation_list_shows_only_linked_active_or_delivered_aid(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    need = _need(sql, kind)
    shown = [
        _contribution(sql, make, kind, status=s, need_id=need["need_id"])
        for s in ("ALLOCATED", "IN_TRANSIT", "DELIVERED")
    ]
    hidden = _contribution(sql, make, kind, status="VERIFIED")

    items = client.get(f"{BASE}/allocations", headers=staff["headers"]).json()["items"]
    ids = {i["contribution_id"] for i in items}

    assert {str(c["contribution_id"]) for c in shown} <= ids
    assert str(hidden["contribution_id"]) not in ids
    mine = [i for i in items if i["need_aid_type"] == kind]
    assert mine and all(i["need_unit"] == "BOXES" for i in mine)


def test_allocation_refusals(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    need = _need(sql, kind)
    closed = _need(sql, kind, unit="KITS", is_open=False)
    aid = _contribution(sql, make, kind, status="VERIFIED")
    kit = _contribution(sql, make, kind, unit="KITS", status="VERIFIED")

    def allocate(contribution_id, need_id):
        return client.post(f"{BASE}/allocations", headers=staff["headers"],
                           json={"contribution_id": str(contribution_id), "need_id": str(need_id)})

    no_need = allocate(aid["contribution_id"], uuid.uuid4())
    assert no_need.status_code == 404 and "Need" in no_need.json()["error"]["message"]
    no_aid = allocate(uuid.uuid4(), need["need_id"])
    assert no_aid.status_code == 404 and "Aid contribution" in no_aid.json()["error"]["message"]
    on_closed = allocate(kit["contribution_id"], closed["need_id"])
    assert on_closed.status_code == 409 and on_closed.json()["error"]["code"] == "NEED_CLOSED"
    wrong_unit = allocate(kit["contribution_id"], need["need_id"])
    assert wrong_unit.status_code == 409 and wrong_unit.json()["error"]["code"] == "INCOMPATIBLE_AID"

    assert sql.execute(
        "SELECT COUNT(*) AS n FROM aid_contributions WHERE contribution_id = ANY(%s) AND need_id IS NOT NULL",
        ([aid["contribution_id"], kit["contribution_id"]],),
    ).fetchone()["n"] == 0


def test_allocation_is_audited(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    need = _need(sql, kind, required=50)
    aid = _contribution(sql, make, kind, quantity=50, status="VERIFIED")
    r = client.post(f"{BASE}/allocations", headers=staff["headers"],
                    json={"contribution_id": str(aid["contribution_id"]), "need_id": str(need["need_id"])})
    assert r.status_code == 201
    assert r.json()["need_id"] == str(need["need_id"]) and r.json()["need_aid_type"] == kind
    [entry] = _audit(sql, aid["contribution_id"], "AID_ALLOCATED")
    assert entry["after_state"] == {"need_id": str(need["need_id"])}


# ------------------------------------------------------------------- delivery events


def test_delivery_event_needs_an_existing_allocation(client, make, sql):
    staff = make.staff()
    unallocated = _contribution(sql, make, _aid_type(), status="VERIFIED")
    for contribution_id in (uuid.uuid4(), unallocated["contribution_id"]):
        r = client.post(f"{BASE}/allocations/{contribution_id}/delivery-events", headers=staff["headers"],
                        json={"event": "PICKED_UP"})
        assert r.status_code == 404 and r.json()["error"]["message"] == "Allocation not found"


def test_delivered_allocation_accepts_no_further_events(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    need = _need(sql, kind)
    done = _contribution(sql, make, kind, status="DELIVERED", need_id=need["need_id"])
    r = client.post(f"{BASE}/allocations/{done['contribution_id']}/delivery-events", headers=staff["headers"],
                    json={"event": "IN_TRANSIT"})
    assert r.status_code == 409 and r.json()["error"]["code"] == "INVALID_TRANSITION"
    assert "delivered" in r.json()["error"]["message"]


def test_failed_delivery_needs_a_note(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    need = _need(sql, kind)
    aid = _contribution(sql, make, kind, status="ALLOCATED", need_id=need["need_id"])
    url = f"{BASE}/allocations/{aid['contribution_id']}/delivery-events"
    for body in ({"event": "FAILED"}, {"event": "FAILED", "note": "  x "}):
        r = client.post(url, headers=staff["headers"], json=body)
        assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"
    assert sql.execute("SELECT status FROM aid_contributions WHERE contribution_id = %s",
                       (aid["contribution_id"],)).fetchone()["status"] == "ALLOCATED"


def test_full_delivery_closes_the_need_and_audits_each_step(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    need = _need(sql, kind, required=40, fulfilled=10)
    aid = _contribution(sql, make, kind, quantity=30, status="ALLOCATED", need_id=need["need_id"])
    url = f"{BASE}/allocations/{aid['contribution_id']}/delivery-events"

    moving = client.post(url, headers=staff["headers"], json={"event": "IN_TRANSIT", "note": "Truck left depot"})
    assert moving.status_code == 200 and moving.json()["status"] == "IN_TRANSIT"
    done = client.post(url, headers=staff["headers"], json={"event": "DELIVERED", "received_by": "Camp lead Shah"})
    assert done.status_code == 200 and done.json()["status"] == "DELIVERED"

    assert sql.execute("SELECT quantity_fulfilled, is_open FROM aid_needs WHERE need_id = %s",
                       (need["need_id"],)).fetchone() == {"quantity_fulfilled": Decimal(40), "is_open": False}
    [transit] = _audit(sql, aid["contribution_id"], "AID_DELIVERY_IN_TRANSIT")
    assert transit["rationale"] == "Truck left depot" and transit["result"] == "SUCCESS"
    [delivered] = _audit(sql, aid["contribution_id"], "AID_DELIVERY_DELIVERED")
    assert delivered["rationale"] == "Received by Camp lead Shah"
    assert delivered["before_state"] == {"status": "IN_TRANSIT"}
    assert delivered["after_state"]["received_by"] == "Camp lead Shah"


def test_failed_delivery_is_audited_as_failure(client, make, sql):
    staff = make.staff()
    kind = _aid_type()
    need = _need(sql, kind)
    aid = _contribution(sql, make, kind, status="IN_TRANSIT", need_id=need["need_id"])
    r = client.post(f"{BASE}/allocations/{aid['contribution_id']}/delivery-events", headers=staff["headers"],
                    json={"event": "FAILED", "note": "Bridge closed"})
    assert r.status_code == 200 and r.json()["status"] == "VERIFIED" and r.json()["need_id"] is None
    [entry] = _audit(sql, aid["contribution_id"], "AID_DELIVERY_FAILED")
    assert entry["result"] == "FAILURE" and entry["rationale"] == "Bridge closed"
    assert entry["after_state"]["need_id"] == str(need["need_id"])


# ------------------------------------------------------------------------- campaigns


def test_campaign_list_puts_closed_campaigns_last(client, make, sql):
    staff = make.staff()
    closed = make.campaign(status="CLOSED")
    draft = make.campaign(status="DRAFT")
    items = client.get(f"{BASE}/campaigns", headers=staff["headers"]).json()["items"]
    ids = [i["campaign_id"] for i in items]
    assert ids.index(str(draft["campaign_id"])) < ids.index(str(closed["campaign_id"]))
    statuses = [i["status"] for i in items]
    assert "CLOSED" not in statuses[: statuses.index("CLOSED")] and set(statuses[statuses.index("CLOSED"):]) == {"CLOSED"}
    mine = next(i for i in items if i["campaign_id"] == str(draft["campaign_id"]))
    assert mine["scenario"] == "urban_flooding"


def test_new_campaign_defaults_to_draft(client, make, sql):
    staff = make.staff()
    r = client.post(f"{BASE}/campaigns", headers=staff["headers"], json={
        "title": f"  {unique('Cyclone relief')}  ", "purpose": "Shelter kits for coastal villages", "scenario": "cyclone",
    })
    assert r.status_code == 201
    assert r.json()["status"] == "DRAFT" and r.json()["scenario"] == "cyclone"
    assert r.json()["title"] == r.json()["title"].strip()
    assert len(_audit(sql, r.json()["campaign_id"], "CAMPAIGN_CREATED")) == 1


def test_draft_campaign_update_and_activation(client, make, sql):
    staff = make.staff()
    camp = make.campaign(status="DRAFT", scenario="CYCLONE")
    url = f"{BASE}/campaigns/{camp['campaign_id']}"

    r = client.patch(url, headers=staff["headers"], json={
        "scenario": "industrial_fire", "target_amount": 250000, "purpose": "Burn care for factory workers",
    })
    assert r.status_code == 200
    assert r.json()["scenario"] == "industrial_fire" and r.json()["status"] == "DRAFT"
    assert Decimal(str(r.json()["target_amount"])) == 250000

    active = client.patch(url, headers=staff["headers"], json={"status": "ACTIVE"})
    assert active.status_code == 200 and active.json()["status"] == "ACTIVE"

    entries = _audit(sql, camp["campaign_id"], "CAMPAIGN_UPDATED")
    assert [e["before_state"] for e in entries] == [{"status": "DRAFT"}, {"status": "DRAFT"}]
    assert entries[1]["after_state"] == {"status": "ACTIVE"}


def test_campaign_update_refusals(client, make, sql):
    staff = make.staff()
    active = make.campaign(status="ACTIVE")
    draft = make.campaign(status="DRAFT")
    closed = make.campaign(status="CLOSED")

    def patch(campaign_id, body):
        return client.patch(f"{BASE}/campaigns/{campaign_id}", headers=staff["headers"], json=body)

    scenario = patch(active["campaign_id"], {"scenario": "cyclone"})
    assert scenario.status_code == 409 and scenario.json()["error"]["code"] == "CAMPAIGN_ACTIVE"
    jump = patch(draft["campaign_id"], {"status": "PAUSED"})
    assert jump.status_code == 409 and jump.json()["error"]["code"] == "INVALID_TRANSITION"
    assert jump.json()["error"]["message"] == "A draft campaign cannot become paused"
    frozen = patch(closed["campaign_id"], {"title": "Reopen this one"})
    assert frozen.status_code == 409 and frozen.json()["error"]["code"] == "CAMPAIGN_CLOSED"
    missing = patch(uuid.uuid4(), {"title": "Nobody home"})
    assert missing.status_code == 404 and missing.json()["error"]["code"] == "NOT_FOUND"
    unsupported = patch(draft["campaign_id"], {"scenario": "earthquake"})
    assert unsupported.status_code == 422

    rows = sql.execute("SELECT campaign_id, status, scenario FROM donation_campaigns WHERE campaign_id = ANY(%s)",
                       ([active["campaign_id"], draft["campaign_id"], closed["campaign_id"]],)).fetchall()
    assert {(r["status"], r["scenario"]) for r in rows} == {
        ("ACTIVE", "URBAN_FLOODING"), ("DRAFT", "URBAN_FLOODING"), ("CLOSED", "URBAN_FLOODING")
    }


def test_campaign_pause_resume_and_same_status_is_a_no_op_move(client, make, sql):
    staff = make.staff()
    camp = make.campaign(status="ACTIVE")
    url = f"{BASE}/campaigns/{camp['campaign_id']}"
    assert client.patch(url, headers=staff["headers"], json={"status": "PAUSED"}).json()["status"] == "PAUSED"
    assert client.patch(url, headers=staff["headers"], json={"status": "PAUSED"}).status_code == 200
    assert client.patch(url, headers=staff["headers"], json={"status": "ACTIVE"}).json()["status"] == "ACTIVE"


def test_campaign_closure_refusals_and_audit(client, make, sql):
    staff = make.staff()
    camp = make.campaign(status="PAUSED")
    url = f"{BASE}/campaigns/{camp['campaign_id']}/closure"
    ok = client.post(url, headers=staff["headers"], json={"reason": "Funds disbursed"})
    assert ok.status_code == 200 and ok.json()["status"] == "CLOSED"
    [entry] = _audit(sql, camp["campaign_id"], "CAMPAIGN_CLOSED")
    assert entry["before_state"] == {"status": "PAUSED"} and entry["rationale"] == "Funds disbursed"

    twice = client.post(url, headers=staff["headers"], json={"reason": "Again"})
    assert twice.status_code == 409 and twice.json()["error"]["code"] == "CAMPAIGN_CLOSED"
    missing = client.post(f"{BASE}/campaigns/{uuid.uuid4()}/closure", headers=staff["headers"],
                          json={"reason": "Gone"})
    assert missing.status_code == 404
