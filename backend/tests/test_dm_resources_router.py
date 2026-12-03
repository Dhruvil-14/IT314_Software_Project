"""DM resource inventory routes: listing filters, create/update rules, reservations and their release."""

import uuid
from decimal import Decimal

import pytest

pytestmark = pytest.mark.db

BASE = "/api/v1/dm"


def _audit(sql, entity_id, action):
    return sql.execute(
        "SELECT actor_id, rationale, before_state, after_state FROM audit_logs "
        "WHERE entity_id = %s AND action = %s ORDER BY audit_id",
        (entity_id, action),
    ).fetchall()


def _set(sql, resource, *, status=None, quantity_available=None, version=None):
    sql.execute(
        "UPDATE resources "
        "SET status = COALESCE(%s::resource_status, status), "
        "    quantity_available = COALESCE(%s::numeric, quantity_available), "
        "    version = COALESCE(%s::int, version) "
        "WHERE resource_id = %s",
        (status, quantity_available, version, resource["resource_id"]),
    )


def _db_row(sql, resource_id):
    return sql.execute(
        "SELECT name, status, quantity_total, quantity_available, version, capability, "
        "ST_Y(current_geom::geometry) AS lat, ST_X(current_geom::geometry) AS lon "
        "FROM resources WHERE resource_id = %s",
        (resource_id,),
    ).fetchone()


# ------------------------------------------------------------------ access


def test_resource_routes_need_the_dm_role(client, make, sql):
    citizen = make.citizen()
    r = client.get(f"{BASE}/resources", headers=citizen["headers"])
    assert r.status_code == 403 and r.json()["error"]["code"] == "ROLE_REQUIRED"
    denied = sql.execute(
        "SELECT result, rationale FROM audit_logs WHERE actor_id = %s AND action = 'ACCESS_DENIED'",
        (citizen["user_id"],),
    ).fetchall()
    assert [d["result"] for d in denied] == ["DENIED"]
    assert "/api/v1/dm/resources" in denied[0]["rationale"]


def test_resource_routes_need_mfa(client, make):
    user = make.user("DISASTER_MGMT")
    r = client.get(f"{BASE}/resources", headers=make.token(user, mfa=False))
    assert r.status_code == 401 and r.json()["error"]["code"] == "MFA_REQUIRED"


# ------------------------------------------------------------------ listing


@pytest.fixture
def inventory(make, sql):
    """One agency with an available team, a vehicle in maintenance and a fully assigned supply."""
    agency = make.agency()
    team = make.resource(quantity=2, type_="TEAM", agency_id=agency["agency_id"])
    vehicle = make.resource(quantity=1, type_="VEHICLE", agency_id=agency["agency_id"])
    supply = make.resource(quantity=4, type_="SUPPLY", agency_id=agency["agency_id"])
    _set(sql, vehicle, status="MAINTENANCE")
    _set(sql, supply, status="ASSIGNED", quantity_available=0)
    return agency, team, vehicle, supply


def _ids(response):
    assert response.status_code == 200, response.text
    return {i["resource_id"] for i in response.json()["items"]}


def test_listing_filters_by_agency_type_status_and_availability(client, make, inventory):
    staff = make.staff()
    agency, team, vehicle, supply = inventory
    url, aid = f"{BASE}/resources", str(agency["agency_id"])
    get = lambda **p: client.get(url, headers=staff["headers"], params={"agency_id": aid, **p})

    everything = get()
    assert _ids(everything) == {str(r["resource_id"]) for r in (team, vehicle, supply)}
    body = everything.json()
    assert body["total"] == 3 and body["pages"] == 1
    assert {"type", "status", "n"} <= set(body["summary"][0])
    assert all(i["agency_name"] == agency["name"] for i in body["items"])

    assert _ids(get(type="VEHICLE")) == {str(vehicle["resource_id"])}
    assert _ids(get(status="ASSIGNED")) == {str(supply["resource_id"])}
    assert _ids(get(available_only="true")) == {str(team["resource_id"])}
    assert _ids(get(type="TEAM", status="MAINTENANCE")) == set()


def test_listing_searches_names_and_pages(client, make, sql, inventory):
    staff = make.staff()
    agency, team, _, _ = inventory
    url = f"{BASE}/resources"

    found = client.get(url, headers=staff["headers"], params={"q": f"  {team['name']}  "})
    assert _ids(found) == {str(team["resource_id"])}
    assert found.json()["items"][0]["latitude"] == pytest.approx(23.02)

    paged = client.get(url, headers=staff["headers"], params={"agency_id": str(agency["agency_id"]), "limit": 2,
                                                              "page": 2})
    assert paged.json()["total"] == 3 and paged.json()["pages"] == 2 and len(paged.json()["items"]) == 1


@pytest.mark.parametrize("params", [{"type": "BOAT"}, {"status": "LOST"}, {"q": "x" * 101}, {"agency_id": "nope"}])
def test_listing_rejects_bad_filters(client, make, params):
    r = client.get(f"{BASE}/resources", headers=make.staff()["headers"], params=params)
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"


# ------------------------------------------------------------------ create


def test_create_without_location_is_audited(client, make, sql):
    staff = make.staff()
    r = client.post(f"{BASE}/resources", headers=staff["headers"],
                    json={"name": "  Water tanker  ", "type": "VEHICLE", "quantity_total": 3})
    assert r.status_code == 201, r.text
    res = r.json()
    assert res["name"] == "Water tanker" and res["agency_id"] is None
    assert (res["latitude"], res["longitude"]) == (None, None)
    assert Decimal(str(res["quantity_available"])) == 3 and res["active_assignments"] == 0
    [entry] = _audit(sql, res["resource_id"], "RESOURCE_CREATED")
    assert entry["actor_id"] == staff["user_id"] and entry["after_state"]["type"] == "VEHICLE"


@pytest.mark.parametrize("agency", ["missing", "inactive"])
def test_create_refuses_an_unknown_or_inactive_agency(client, make, sql, agency):
    agency_id = uuid.uuid4() if agency == "missing" else make.agency(active=False)["agency_id"]
    name = f"Orphan team {uuid.uuid4().hex[:8]}"
    r = client.post(f"{BASE}/resources", headers=make.staff()["headers"],
                    json={"name": name, "type": "TEAM", "agency_id": str(agency_id)})
    assert r.status_code == 422 and r.json()["error"]["code"] == "UNKNOWN_AGENCY"
    assert sql.execute("SELECT 1 FROM resources WHERE name = %s", (name,)).fetchone() is None


@pytest.mark.parametrize("body", [
    {"name": "Half located", "type": "TEAM", "latitude": 23.0},
    {"name": "Nothing", "type": "TEAM", "quantity_total": 0},
    {"name": "X", "type": "TEAM"},
    {"name": "Wrong type", "type": "AIRCRAFT"},
])
def test_create_validates_the_body(client, make, body):
    r = client.post(f"{BASE}/resources", headers=make.staff()["headers"], json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"


# ------------------------------------------------------------------ update


def test_update_an_unknown_resource_is_404(client, make):
    r = client.patch(f"{BASE}/resources/{uuid.uuid4()}", headers=make.staff()["headers"], json={"version": 1})
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"


def test_update_with_a_stale_version_reports_the_current_one(client, make, sql):
    res = make.resource()
    _set(sql, res, version=4)
    r = client.patch(f"{BASE}/resources/{res['resource_id']}", headers=make.staff()["headers"],
                     json={"version": 3, "name": "Renamed"})
    assert r.status_code == 409
    err = r.json()["error"]
    assert err["code"] == "VERSION_CONFLICT" and err["details"] == {"current_version": 4}
    assert _db_row(sql, res["resource_id"])["name"] == res["name"]


def test_update_changes_details_and_location_and_is_audited(client, make, sql):
    staff = make.staff()
    res = make.resource(quantity=2)
    r = client.patch(f"{BASE}/resources/{res['resource_id']}", headers=staff["headers"], json={
        "version": res["version"], "name": " Boat team B ", "capability": {"boats": 2},
        "latitude": 21.17, "longitude": 72.83, "reason": "Moved to Surat",
    })
    assert r.status_code == 200, r.text
    assert r.json()["version"] == res["version"] + 1
    row = _db_row(sql, res["resource_id"])
    assert (row["name"], row["capability"], row["status"]) == ("Boat team B", {"boats": 2}, "AVAILABLE")
    assert (row["lat"], row["lon"]) == (pytest.approx(21.17), pytest.approx(72.83))
    [entry] = _audit(sql, res["resource_id"], "RESOURCE_UPDATED")
    assert (entry["actor_id"], entry["rationale"]) == (staff["user_id"], "Moved to Surat")
    assert entry["before_state"]["status"] == entry["after_state"]["status"] == "AVAILABLE"


def test_update_without_location_keeps_the_old_point(client, make, sql):
    res = make.resource()
    r = client.patch(f"{BASE}/resources/{res['resource_id']}", headers=make.staff()["headers"],
                     json={"version": res["version"], "status": "UNAVAILABLE"})
    assert r.json()["status"] == "UNAVAILABLE"
    row = _db_row(sql, res["resource_id"])
    assert (row["lat"], row["lon"]) == (pytest.approx(23.02), pytest.approx(72.57))


def test_total_cannot_drop_below_units_in_use(client, make, sql):
    res = make.resource(quantity=5, type_="SUPPLY")
    _set(sql, res, quantity_available=2)  # three units are out
    r = client.patch(f"{BASE}/resources/{res['resource_id']}", headers=make.staff()["headers"],
                     json={"version": res["version"], "quantity_total": 2})
    assert r.status_code == 409 and r.json()["error"]["code"] == "RESOURCE_IN_USE"
    assert "3" in r.json()["error"]["message"]
    assert _db_row(sql, res["resource_id"])["quantity_total"] == 5


@pytest.mark.parametrize("status", ["UNAVAILABLE", "MAINTENANCE"])
def test_a_resource_in_use_cannot_be_taken_out_of_service(client, make, sql, status):
    res = make.resource(quantity=2)
    _set(sql, res, quantity_available=1)
    r = client.patch(f"{BASE}/resources/{res['resource_id']}", headers=make.staff()["headers"],
                     json={"version": res["version"], "status": status})
    assert r.status_code == 409 and r.json()["error"]["code"] == "RESOURCE_IN_USE"
    assert _db_row(sql, res["resource_id"])["status"] == "AVAILABLE"


def test_raising_the_total_of_an_assigned_resource_frees_units(client, make, sql):
    res = make.resource(quantity=2, type_="SUPPLY")
    _set(sql, res, quantity_available=0, status="ASSIGNED")
    r = client.patch(f"{BASE}/resources/{res['resource_id']}", headers=make.staff()["headers"],
                     json={"version": res["version"], "quantity_total": 5})
    assert r.status_code == 200, r.text
    row = _db_row(sql, res["resource_id"])
    assert (row["quantity_total"], row["quantity_available"], row["status"]) == (5, 3, "AVAILABLE")


def test_setting_available_with_nothing_left_derives_assigned(client, make, sql):
    res = make.resource(quantity=1)
    _set(sql, res, quantity_available=0, status="ASSIGNED")
    r = client.patch(f"{BASE}/resources/{res['resource_id']}", headers=make.staff()["headers"],
                     json={"version": res["version"], "status": "AVAILABLE"})
    assert r.status_code == 200 and r.json()["status"] == "ASSIGNED"


@pytest.mark.parametrize("body", [
    {"status": "ASSIGNED"}, {"quantity_total": -1}, {"longitude": 72.0}, {"version": 0},
])
def test_update_validates_the_body(client, make, body):
    res = make.resource()
    r = client.patch(f"{BASE}/resources/{res['resource_id']}", headers=make.staff()["headers"],
                     json={"version": res["version"], **body})
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"


# ------------------------------------------------------------------ assignments and reservations


def test_assignments_of_an_unknown_resource_is_404(client, make):
    r = client.get(f"{BASE}/resources/{uuid.uuid4()}/assignments", headers=make.staff()["headers"])
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"


def test_assignments_list_the_dispatch_and_incident(client, make):
    dispatch = make.field_dispatch(make.field_team_user())
    r = client.get(f"{BASE}/resources/{dispatch['resource_id']}/assignments", headers=make.staff()["headers"])
    [item] = r.json()["items"]
    assert item["dispatch_ref"] == dispatch["dispatch_ref"]
    assert item["incident_ref"] == dispatch["incident"]["incident_ref"]
    assert item["dispatch_status"] == "REQUESTED" and item["released_at"] is None


def test_reserving_for_an_unknown_dispatch_is_404(client, make, sql):
    res = make.resource(quantity=3, type_="SUPPLY")
    r = client.post(f"{BASE}/resources/{res['resource_id']}/reservations", headers=make.staff()["headers"],
                    json={"dispatch_id": str(uuid.uuid4()), "quantity": 1})
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"
    assert _db_row(sql, res["resource_id"])["quantity_available"] == 3


def test_reserve_then_release_returns_the_units_once(client, make, sql):
    staff = make.staff("DISPATCH")
    dispatch = make.field_dispatch(make.field_team_user())
    res = make.resource(quantity=3, type_="SUPPLY")
    url = f"{BASE}/resources/{res['resource_id']}/reservations"

    made = client.post(url, headers=staff["headers"], json={"dispatch_id": str(dispatch["dispatch_id"]),
                                                            "quantity": 2})
    assert made.status_code == 201, made.text
    assignment_id = made.json()["assignment_id"]
    assert _db_row(sql, res["resource_id"])["quantity_available"] == 1

    released = client.delete(f"{url}/{assignment_id}", headers=staff["headers"])
    assert released.status_code == 200
    assert released.json() == {"assignment_id": assignment_id, "released": True}
    assert _db_row(sql, res["resource_id"])["quantity_available"] == 3
    [entry] = _audit(sql, res["resource_id"], "RESOURCE_RELEASED")
    assert (entry["actor_id"], entry["rationale"]) == (staff["user_id"], "Released by staff")

    again = client.delete(f"{url}/{assignment_id}", headers=staff["headers"])
    assert again.status_code == 409 and again.json()["error"]["code"] == "ALREADY_RELEASED"
    assert _db_row(sql, res["resource_id"])["quantity_available"] == 3


def test_releasing_through_another_resource_is_404(client, make, sql):
    dispatch = make.field_dispatch(make.field_team_user())
    assignment = sql.execute("SELECT assignment_id FROM resource_assignments WHERE dispatch_id = %s",
                             (dispatch["dispatch_id"],)).fetchone()
    other = make.resource()
    r = client.delete(f"{BASE}/resources/{other['resource_id']}/reservations/{assignment['assignment_id']}",
                      headers=make.staff()["headers"])
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"
    still_open = sql.execute("SELECT released_at FROM resource_assignments WHERE assignment_id = %s",
                             (assignment["assignment_id"],)).fetchone()
    assert still_open["released_at"] is None
