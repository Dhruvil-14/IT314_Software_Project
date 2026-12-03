"""DM public updates and safety content routes: filters, not-found and state conflicts, permissions and audit."""

import uuid

import pytest

pytestmark = pytest.mark.db

BASE = "/api/v1/dm"
UPDATES = f"{BASE}/public-updates"
CONTENT = f"{BASE}/safety-content"


def _audit(sql, entity_id, action):
    return sql.execute(
        "SELECT actor_id, rationale, before_state FROM audit_logs WHERE entity_id = %s AND action = %s",
        (entity_id, action),
    ).fetchall()


def _draft_update(client, staff, **fields):
    body = {"scenario": "urban_flooding", "title": "Underpass closed", "body": "Avoid the underpass until noon.",
            **fields}
    r = client.post(UPDATES, headers=staff["headers"], json=body)
    assert r.status_code == 201, r.text
    return r.json()


def _draft_content(client, staff, **fields):
    body = {"scenario": "industrial_fire", "title": f"Smoke guidance {uuid.uuid4().hex[:8]}",
            "body": "Close windows and stay indoors.", "source": "GSDMA advisory", **fields}
    r = client.post(CONTENT, headers=staff["headers"], json=body)
    assert r.status_code == 201, r.text
    return r.json()


# ------------------------------------------------------------- public updates


def test_public_updates_need_the_dm_role(client, make):
    r = client.get(UPDATES, headers=make.citizen()["headers"])
    assert r.status_code == 403 and r.json()["error"]["code"] == "ROLE_REQUIRED"


def test_public_updates_filter_by_incident_status_and_scenario(client, make, sql):
    staff, publisher = make.staff(), make.staff("PUBLISHER")
    inc = make.incident(scenario="CYCLONE")
    sql.execute("UPDATE incidents SET status = 'VERIFIED', verified_priority = 'HIGH', verified_at = now() "
                "WHERE incident_id = %s", (inc["incident_id"],))
    first = _draft_update(client, staff, scenario="cyclone", incident_id=str(inc["incident_id"]))
    second = _draft_update(client, staff, scenario="cyclone", incident_id=str(inc["incident_id"]),
                           title="Shelters open now")
    assert client.post(f"{UPDATES}/{second['update_id']}/publish", headers=publisher["headers"]).status_code == 200
    get = lambda **p: client.get(UPDATES, headers=staff["headers"],
                                 params={"incident_id": str(inc["incident_id"]), **p}).json()

    both = get()
    assert both["total"] == 2 and {i["update_id"] for i in both["items"]} == {first["update_id"],
                                                                              second["update_id"]}
    assert all(i["incident_ref"] == inc["incident_ref"] and i["scenario"] == "cyclone" for i in both["items"])
    assert [i["update_id"] for i in get(status="PUBLISHED")["items"]] == [second["update_id"]]
    assert [i["update_id"] for i in get(status="DRAFT", scenario="cyclone")["items"]] == [first["update_id"]]
    assert get(scenario="industrial_fire") == {"items": [], "page": 1, "limit": 25, "total": 0, "pages": 0}


def test_public_updates_reject_an_unsupported_scenario_filter(client, make):
    r = client.get(UPDATES, headers=make.staff()["headers"], params={"scenario": "earthquake"})
    assert r.status_code == 422 and r.json()["error"]["code"] == "UNSUPPORTED_SCENARIO"


def test_a_draft_linked_to_a_missing_incident_is_refused(client, make, sql):
    title = f"Ghost incident {uuid.uuid4().hex[:8]}"
    r = client.post(UPDATES, headers=make.staff()["headers"], json={
        "scenario": "cyclone", "title": title, "body": "Body text long enough.", "incident_id": str(uuid.uuid4()),
    })
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"
    assert "incident" in r.json()["error"]["message"]
    assert sql.execute("SELECT 1 FROM public_updates WHERE title = %s", (title,)).fetchone() is None


def test_drafting_and_editing_an_update_is_audited(client, make, sql):
    staff = make.staff()
    draft = _draft_update(client, staff, area_label="Ward 4")
    assert (draft["status"], draft["incident_id"], draft["author_name"]) == ("DRAFT", None, "Test Disaster_Mgmt")
    [drafted] = _audit(sql, draft["update_id"], "PUBLIC_UPDATE_DRAFTED")
    assert (drafted["actor_id"], drafted["rationale"]) == (staff["user_id"], "Underpass closed")

    edited = client.patch(f"{UPDATES}/{draft['update_id']}", headers=staff["headers"],
                          json={"title": "Underpass reopened"})
    assert edited.status_code == 200
    # Fields left out keep their values.
    assert (edited.json()["title"], edited.json()["body"], edited.json()["area_label"]) == (
        "Underpass reopened", draft["body"], "Ward 4")
    assert len(_audit(sql, draft["update_id"], "PUBLIC_UPDATE_EDITED")) == 1


@pytest.mark.parametrize(("method", "suffix", "body", "needs_publisher"), [
    ("patch", "", {"title": "Valid title"}, False),
    ("post", "/publish", None, True),
    ("post", "/archive", {"reason": "Out of date"}, True),
])
def test_unknown_public_update_is_404(client, make, method, suffix, body, needs_publisher):
    staff = make.staff("PUBLISHER") if needs_publisher else make.staff()
    r = client.request(method.upper(), f"{UPDATES}/{uuid.uuid4()}{suffix}", headers=staff["headers"], json=body)
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"


def test_publish_without_an_incident_then_archive(client, make, sql):
    author, publisher = make.staff(), make.staff("PUBLISHER")
    uid = _draft_update(client, author)["update_id"]

    published = client.post(f"{UPDATES}/{uid}/publish", headers=publisher["headers"])
    assert published.status_code == 200 and published.json()["status"] == "PUBLISHED"
    again = client.post(f"{UPDATES}/{uid}/publish", headers=publisher["headers"])
    assert again.status_code == 409 and again.json()["error"]["code"] == "NOT_A_DRAFT"
    assert "published" in again.json()["error"]["message"]

    denied = client.post(f"{UPDATES}/{uid}/archive", headers=author["headers"], json={"reason": "Out of date"})
    assert denied.status_code == 403 and denied.json()["error"]["code"] == "PERMISSION_REQUIRED"

    archived = client.post(f"{UPDATES}/{uid}/archive", headers=publisher["headers"], json={"reason": "Out of date"})
    assert archived.status_code == 200 and archived.json()["status"] == "ARCHIVED"
    [entry] = _audit(sql, uid, "PUBLIC_UPDATE_ARCHIVED")
    assert (entry["actor_id"], entry["rationale"], entry["before_state"]) == (
        publisher["user_id"], "Out of date", {"status": "PUBLISHED"})

    twice = client.post(f"{UPDATES}/{uid}/archive", headers=publisher["headers"], json={"reason": "Again"})
    assert twice.status_code == 409 and twice.json()["error"]["code"] == "ALREADY_ARCHIVED"
    republish = client.post(f"{UPDATES}/{uid}/publish", headers=publisher["headers"])
    assert republish.status_code == 409 and "archived" in republish.json()["error"]["message"]


def test_a_draft_can_be_archived_and_then_not_edited(client, make):
    staff, publisher = make.staff(), make.staff("PUBLISHER")
    uid = _draft_update(client, staff)["update_id"]
    r = client.post(f"{UPDATES}/{uid}/archive", headers=publisher["headers"], json={"reason": "Not needed"})
    assert r.json()["status"] == "ARCHIVED" and r.json()["published_at"] is None
    edit = client.patch(f"{UPDATES}/{uid}", headers=staff["headers"], json={"body": "A new body for it."})
    assert edit.status_code == 409 and edit.json()["error"]["code"] == "NOT_A_DRAFT"


@pytest.mark.parametrize("body", [{"title": "abc"}, {"body": "short"}, {"area_label": "x" * 201}])
def test_edit_validates_the_body(client, make, body):
    staff = make.staff()
    uid = _draft_update(client, staff)["update_id"]
    r = client.patch(f"{UPDATES}/{uid}", headers=staff["headers"], json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"


def test_archive_needs_a_reason(client, make):
    uid = _draft_update(client, make.staff())["update_id"]
    r = client.post(f"{UPDATES}/{uid}/archive", headers=make.staff("PUBLISHER")["headers"], json={"reason": "x"})
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"


# -------------------------------------------------------------- safety content


def test_safety_content_list_filters_by_scenario_and_state(client, make):
    staff, publisher = make.staff(), make.staff("PUBLISHER")
    draft = _draft_content(client, staff)
    live = _draft_content(client, staff)
    client.post(f"{CONTENT}/{live['content_id']}/approval", headers=publisher["headers"])
    client.post(f"{CONTENT}/{live['content_id']}/publish", headers=publisher["headers"])
    get = lambda **p: client.get(CONTENT, headers=staff["headers"], params=p).json()["items"]

    fire = get(scenario="industrial_fire")
    assert {draft["content_id"], live["content_id"]} <= {i["content_id"] for i in fire}
    assert all(i["scenario"] == "industrial_fire" for i in fire)

    drafts = get(scenario="industrial_fire", state="DRAFT")
    assert draft["content_id"] in {i["content_id"] for i in drafts}
    assert live["content_id"] not in {i["content_id"] for i in drafts}
    assert all(i["state"] == "DRAFT" for i in drafts)

    published = get(state="PUBLISHED")
    assert live["content_id"] in {i["content_id"] for i in published}
    assert {i["state"] for i in published} == {"PUBLISHED"}
    assert draft["content_id"] not in {i["content_id"] for i in get(scenario="cyclone")}


def test_safety_content_list_rejects_an_unknown_state(client, make):
    r = client.get(CONTENT, headers=make.staff()["headers"], params={"state": "ARCHIVED"})
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"


@pytest.mark.parametrize("missing", ["scenario", "title"])
def test_new_content_needs_scenario_and_title(client, make, missing):
    body = {"scenario": "cyclone", "title": "Evacuation basics", "body": "Leave early, carry documents.",
            "source": "NDMA"}
    body.pop(missing)
    r = client.post(CONTENT, headers=make.staff()["headers"], json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_FAILED"
    assert "scenario and title" in r.json()["error"]["message"]


def test_a_new_version_of_unknown_content_is_404(client, make):
    r = client.post(CONTENT, headers=make.staff()["headers"], json={
        "based_on_id": str(uuid.uuid4()), "body": "Updated guidance text.", "source": "NDMA"})
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"


def test_only_one_open_draft_per_title(client, make, sql):
    staff = make.staff()
    first = _draft_content(client, staff)
    [entry] = _audit(sql, first["content_id"], "SAFETY_CONTENT_DRAFTED")
    assert entry["rationale"] == f"{first['title']} v1"

    for body in ({"scenario": "industrial_fire", "title": first["title"]}, {"based_on_id": first["content_id"]}):
        r = client.post(CONTENT, headers=staff["headers"],
                        json={"body": "Another body of guidance.", "source": "GSDMA", **body})
        assert r.status_code == 409 and r.json()["error"]["code"] == "DRAFT_EXISTS"
    assert sql.execute("SELECT COUNT(*) AS n FROM safety_content WHERE title = %s",
                       (first["title"],)).fetchone()["n"] == 1


def test_an_unapproved_draft_is_edited_and_an_approved_one_is_locked(client, make, sql):
    staff, publisher = make.staff(), make.staff("PUBLISHER")
    draft = _draft_content(client, staff)
    url = f"{CONTENT}/{draft['content_id']}"

    edited = client.patch(url, headers=staff["headers"], json={"body": "Close windows; wet cloth over the face."})
    assert edited.status_code == 200
    assert (edited.json()["body"], edited.json()["source"]) == ("Close windows; wet cloth over the face.",
                                                               "GSDMA advisory")
    assert len(_audit(sql, draft["content_id"], "SAFETY_CONTENT_EDITED")) == 1

    assert client.post(f"{url}/approval", headers=publisher["headers"]).json()["state"] == "APPROVED"
    locked = client.patch(url, headers=staff["headers"], json={"source": "Another source"})
    assert locked.status_code == 409 and locked.json()["error"]["code"] == "NOT_EDITABLE"
    again = client.post(f"{url}/approval", headers=publisher["headers"])
    assert again.status_code == 409 and again.json()["error"]["code"] == "ALREADY_APPROVED"
    [entry] = _audit(sql, draft["content_id"], "SAFETY_CONTENT_APPROVED")
    assert entry["actor_id"] == publisher["user_id"]


def test_published_content_cannot_be_edited_approved_or_republished(client, make, sql):
    staff, publisher = make.staff(), make.staff("PUBLISHER")
    url = f"{CONTENT}/{_draft_content(client, staff)['content_id']}"
    client.post(f"{url}/approval", headers=publisher["headers"])
    assert client.post(f"{url}/publish", headers=publisher["headers"]).json()["published_by_name"]

    assert client.patch(url, headers=staff["headers"], json={"source": "Other"}).json()["error"]["code"] == \
        "NOT_EDITABLE"
    approve = client.post(f"{url}/approval", headers=publisher["headers"])
    assert approve.status_code == 409 and approve.json()["error"]["code"] == "NOT_A_DRAFT"
    publish = client.post(f"{url}/publish", headers=publisher["headers"])
    assert publish.status_code == 409 and publish.json()["error"]["code"] == "NOT_A_DRAFT"
    assert "published" in publish.json()["error"]["message"]


def test_publishing_without_supersession_records_an_empty_list(client, make, sql):
    publisher = make.staff("PUBLISHER")
    content = _draft_content(client, make.staff())
    client.post(f"{CONTENT}/{content['content_id']}/approval", headers=publisher["headers"])
    client.post(f"{CONTENT}/{content['content_id']}/publish", headers=publisher["headers"])
    after = sql.execute("SELECT after_state FROM audit_logs WHERE entity_id = %s AND action = %s",
                        (content["content_id"], "SAFETY_CONTENT_PUBLISHED")).fetchone()["after_state"]
    assert after == {"superseded": []}


@pytest.mark.parametrize(("method", "suffix", "needs_publisher"), [
    ("PATCH", "", False), ("GET", "/versions", False), ("POST", "/approval", True), ("POST", "/publish", True),
])
def test_unknown_safety_content_is_404(client, make, method, suffix, needs_publisher):
    staff = make.staff("PUBLISHER") if needs_publisher else make.staff()
    body = {"source": "NDMA"} if method == "PATCH" else None
    r = client.request(method, f"{CONTENT}/{uuid.uuid4()}{suffix}", headers=staff["headers"], json=body)
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"


def test_publishing_content_needs_the_publisher_permission(client, make, sql):
    staff = make.staff("DISPATCH", "MODERATOR")
    content = _draft_content(client, staff)
    sql.execute("UPDATE safety_content SET approved_at = now() WHERE content_id = %s", (content["content_id"],))
    r = client.post(f"{CONTENT}/{content['content_id']}/publish", headers=staff["headers"])
    assert r.status_code == 403 and r.json()["error"]["code"] == "PERMISSION_REQUIRED"
    assert sql.execute("SELECT status FROM safety_content WHERE content_id = %s",
                       (content["content_id"],)).fetchone()["status"] == "DRAFT"
