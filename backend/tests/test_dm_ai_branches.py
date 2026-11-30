"""Branch coverage for the DM AI triage router (app/routers/dm/ai.py).

Covers the paths the main AI tests leave out:
- triage and recommendation listing for an unknown incident (404) store nothing;
- the decision model's validation rules (422) leave the recommendation undecided;
- unknown recommendation (404), out-of-scope apply (409 OUT_OF_SCOPE), nothing to apply
  (409 NOTHING_TO_APPLY, including a rejected incident whose priority must not be set),
  stale version (409 VERSION_CONFLICT), a plain rejection, and an explicit MODIFIED apply.

Human-in-the-loop: every refused or non-applied decision leaves the incident exactly as it was,
and even an explicitly applied decision never changes the incident's status.
"""

import uuid

import pytest

pytestmark = pytest.mark.db

BASE = "/api/v1/dm"


def _err(res) -> dict:
    data = res.json()
    assert "error" in data, data
    return data["error"]


def _rec(sql, incident, scenario="URBAN_FLOODING", priority="CRITICAL", status="GENERATED"):
    return sql.execute(
        """
        INSERT INTO ai_recommendations (incident_id, model_name, status, suggested_scenario, suggested_priority,
                                        confidence, uncertainty_note, factors)
        VALUES (%s, 'test-triage', %s, %s, %s, 0.8, 'Water depth not stated', '[]'::jsonb)
        RETURNING *
        """,
        (incident["incident_id"], status, scenario, priority),
    ).fetchone()


def _decide(client, staff, incident, rec_id, **body):
    return client.post(
        f"{BASE}/incidents/{incident['incident_id']}/ai-recommendations/{rec_id}/decision",
        headers=staff["headers"],
        json={"rationale": "Checked against the caller's account", **body},
    )


def _incident_state(sql, incident):
    return sql.execute(
        "SELECT status, scenario, verified_priority, version FROM incidents WHERE incident_id = %s",
        (incident["incident_id"],),
    ).fetchone()


def _decision(sql, rec):
    return sql.execute(
        "SELECT human_action, human_decided_by FROM ai_recommendations WHERE recommendation_id = %s",
        (rec["recommendation_id"],),
    ).fetchone()


# ── unknown incident ────────────────────────────────────────────────────────────


def test_triage_and_listing_for_unknown_incident_are_404(client, make, sql):
    staff = make.staff()
    missing = uuid.uuid4()

    triage = client.post(f"{BASE}/incidents/{missing}/ai-triage", headers=staff["headers"])
    listing = client.get(f"{BASE}/incidents/{missing}/ai-recommendations", headers=staff["headers"])

    assert triage.status_code == 404 and _err(triage)["code"] == "NOT_FOUND"
    assert listing.status_code == 404 and _err(listing)["code"] == "NOT_FOUND"
    assert sql.execute("SELECT 1 FROM ai_recommendations WHERE incident_id = %s", (missing,)).fetchone() is None


def test_listing_returns_items_and_advisory_notice(client, make, sql):
    staff = make.staff()
    inc = make.incident()
    rec = _rec(sql, inc)

    r = client.get(f"{BASE}/incidents/{inc['incident_id']}/ai-recommendations", headers=staff["headers"])

    assert r.status_code == 200, r.text
    body = r.json()
    assert [item["recommendation_id"] for item in body["items"]] == [str(rec["recommendation_id"])]
    assert body["items"][0]["suggested_scenario"] == "urban_flooding"
    assert "advisory" in body["advisory_notice"].lower()


# ── decision validation ─────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ({"action": "MODIFIED"}, "final_scenario or final_priority"),
        ({"action": "REJECTED", "apply_to_incident": True, "version": 1}, "cannot be applied"),
        ({"action": "ACCEPTED", "apply_to_incident": True}, "version is required"),
    ],
)
def test_decision_validation_rules(client, make, sql, body, message):
    staff = make.staff()
    inc = make.incident()
    rec = _rec(sql, inc)
    before = _incident_state(sql, inc)

    r = _decide(client, staff, inc, rec["recommendation_id"], **body)

    assert r.status_code == 422, r.text
    assert _err(r)["code"] == "VALIDATION_FAILED"
    assert message in r.text
    assert _decision(sql, rec)["human_action"] is None
    assert _incident_state(sql, inc) == before


def test_decision_on_unknown_or_foreign_recommendation_is_404(client, make, sql):
    staff = make.staff()
    inc, other = make.incident(), make.incident()
    rec = _rec(sql, other)

    unknown = _decide(client, staff, inc, uuid.uuid4(), action="REJECTED")
    foreign = _decide(client, staff, inc, rec["recommendation_id"], action="REJECTED")

    assert unknown.status_code == 404 and _err(unknown)["code"] == "NOT_FOUND"
    assert foreign.status_code == 404 and _err(foreign)["code"] == "NOT_FOUND"
    assert _decision(sql, rec)["human_action"] is None


# ── decision outcomes ───────────────────────────────────────────────────────────


def test_out_of_scope_suggestion_cannot_be_applied(client, make, sql):
    staff = make.staff()
    inc = make.incident()
    rec = _rec(sql, inc, scenario=None, priority="HIGH")
    before = _incident_state(sql, inc)

    r = _decide(client, staff, inc, rec["recommendation_id"], action="ACCEPTED", apply_to_incident=True,
                version=before["version"])

    assert r.status_code == 409, r.text
    assert _err(r)["code"] == "OUT_OF_SCOPE"
    assert _decision(sql, rec)["human_action"] is None
    assert _incident_state(sql, inc) == before


def test_rejection_is_recorded_without_touching_the_incident(client, make, sql):
    staff = make.staff()
    inc = make.incident()
    rec = _rec(sql, inc)
    before = _incident_state(sql, inc)

    r = _decide(client, staff, inc, rec["recommendation_id"], action="REJECTED")

    assert r.status_code == 200, r.text
    assert r.json() == {"recommendation_id": str(rec["recommendation_id"]), "human_action": "REJECTED",
                        "applied": False}
    assert _decision(sql, rec) == {"human_action": "REJECTED", "human_decided_by": staff["user_id"]}
    assert _incident_state(sql, inc) == before
    audit = sql.execute(
        "SELECT after_state FROM audit_logs WHERE action = 'AI_RECOMMENDATION_REJECTED' AND entity_id = %s",
        (inc["incident_id"],),
    ).fetchone()
    assert audit["after_state"]["final_scenario"] is None
    assert audit["after_state"]["final_priority"] is None
    assert audit["after_state"]["applied"] is False


def test_modified_decision_applied_changes_scenario_and_priority_but_not_status(client, make, sql):
    staff = make.staff()
    inc = make.incident(scenario="URBAN_FLOODING")
    rec = _rec(sql, inc, scenario="URBAN_FLOODING", priority="LOW")
    before = _incident_state(sql, inc)

    r = _decide(client, staff, inc, rec["recommendation_id"], action="MODIFIED", final_scenario="cyclone",
                final_priority="CRITICAL", apply_to_incident=True, version=before["version"])

    assert r.status_code == 200, r.text
    assert r.json()["applied"] is True
    after = _incident_state(sql, inc)
    assert after["status"] == before["status"] == "SUBMITTED"
    assert after["scenario"] == "CYCLONE"
    assert after["verified_priority"] == "CRITICAL"
    assert after["version"] == r.json()["version"] == before["version"] + 1
    applied = sql.execute(
        "SELECT actor_id FROM audit_logs WHERE action = 'AI_DECISION_APPLIED' AND entity_id = %s",
        (inc["incident_id"],),
    ).fetchall()
    assert [row["actor_id"] for row in applied] == [staff["user_id"]]


def test_apply_with_stale_version_is_a_conflict(client, make, sql):
    staff = make.staff()
    inc = make.incident()
    rec = _rec(sql, inc, scenario="CYCLONE")
    before = _incident_state(sql, inc)

    r = _decide(client, staff, inc, rec["recommendation_id"], action="ACCEPTED", apply_to_incident=True,
                version=before["version"] + 5)

    assert r.status_code == 409, r.text
    assert _err(r)["code"] == "VERSION_CONFLICT"
    assert _decision(sql, rec)["human_action"] is None
    assert _incident_state(sql, inc) == before


def test_accepting_a_matching_scenario_without_priority_has_nothing_to_apply(client, make, sql):
    staff = make.staff()
    inc = make.incident(scenario="URBAN_FLOODING")
    rec = _rec(sql, inc, scenario="URBAN_FLOODING", priority=None)
    before = _incident_state(sql, inc)

    r = _decide(client, staff, inc, rec["recommendation_id"], action="ACCEPTED", apply_to_incident=True,
                version=before["version"])

    assert r.status_code == 409, r.text
    assert _err(r)["code"] == "NOTHING_TO_APPLY"
    assert _decision(sql, rec)["human_action"] is None
    assert _incident_state(sql, inc) == before


def test_priority_is_never_applied_to_a_rejected_incident(client, make, sql):
    staff = make.staff()
    inc = make.incident(scenario="URBAN_FLOODING", status="REJECTED")
    rec = _rec(sql, inc, scenario="URBAN_FLOODING", priority="CRITICAL")
    before = _incident_state(sql, inc)

    r = _decide(client, staff, inc, rec["recommendation_id"], action="ACCEPTED", apply_to_incident=True,
                version=before["version"])

    assert r.status_code == 409, r.text
    assert _err(r)["code"] == "NOTHING_TO_APPLY"
    assert _incident_state(sql, inc) == before
    assert before["verified_priority"] is None
