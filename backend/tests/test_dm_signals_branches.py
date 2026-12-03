"""Branch coverage for the DM signal queue router (app/routers/dm/signals.py).

Covers the paths the main signal tests leave out:
- promote and dismiss of an unknown signal (404 NOT_FOUND) leave nothing behind;
- promotion when the ingestion system account is missing (503 CONFIG_ERROR) creates no incident;
- DELETE /signals/{id}: supervisor-only (403 + ACCESS_DENIED audit), unknown signal (404),
  non-social source (422 SOURCE_NOT_DELETABLE), promoted signal (409 SIGNAL_ALREADY_PROMOTED),
  rationale validation (422), and the successful removal with its tombstone and audit row.
"""

import random
import uuid

import pytest

from app.geo import is_in_gujarat
from app.routers.dm import signals as signals_router

pytestmark = pytest.mark.db

BASE = "/api/v1/dm"


def _spot() -> dict:
    """A fresh point in Gujarat. The shared test database keeps rows between runs, and pending signals left
    at one shared point would crowd the related-signal suggestions that other tests read."""
    while True:
        lat, lon = round(random.uniform(20.5, 23.5), 4), round(random.uniform(70.0, 73.5), 4)
        if is_in_gujarat(lat, lon):
            return {"latitude": lat, "longitude": lon}


def _err(res) -> dict:
    data = res.json()
    assert "error" in data, data
    return data["error"]


def _delete(client, signal_id, headers, rationale="Spam post, not about a disaster"):
    body = {} if rationale is None else {"rationale": rationale}
    return client.request("DELETE", f"{BASE}/signals/{signal_id}", headers=headers, json=body)


def _audit(sql, action, entity_id):
    return sql.execute(
        "SELECT actor_id, result, rationale FROM audit_logs WHERE action = %s AND entity_id = %s",
        (action, entity_id),
    ).fetchall()


# ── promote / dismiss: unknown signal and missing system account ────────────────


def test_promote_unknown_signal_is_404(client, make):
    publisher = make.staff("PUBLISHER")
    res = client.post(f"{BASE}/signals/{uuid.uuid4()}/promote", headers=publisher["headers"], json={})
    assert res.status_code == 404, res.text
    assert _err(res)["code"] == "NOT_FOUND"


def test_dismiss_unknown_signal_is_404(client, make):
    supervisor = make.staff("SUPERVISOR")
    res = client.post(f"{BASE}/signals/{uuid.uuid4()}/dismiss", headers=supervisor["headers"],
                      json={"rationale": "Duplicate of an earlier report"})
    assert res.status_code == 404, res.text
    assert _err(res)["code"] == "NOT_FOUND"


def test_promote_without_ingest_system_account_is_503_and_creates_nothing(client, make, sql, monkeypatch):
    monkeypatch.setattr(signals_router, "INGEST_SYSTEM_EMAIL", f"missing-{uuid.uuid4().hex}@drch.test")
    supervisor = make.staff("SUPERVISOR")
    sig = make.signal(**_spot())

    res = client.post(f"{BASE}/signals/{sig['signal_id']}/promote", headers=supervisor["headers"], json={})

    assert res.status_code == 503, res.text
    assert _err(res)["code"] == "CONFIG_ERROR"
    row = sql.execute("SELECT status, promoted_incident_id FROM source_signals WHERE signal_id = %s",
                      (sig["signal_id"],)).fetchone()
    assert row == {"status": "PENDING", "promoted_incident_id": None}
    assert sql.execute("SELECT 1 FROM incidents WHERE source_ref = %s", (sig["source_uid"],)).fetchone() is None
    assert _audit(sql, "SIGNAL_PROMOTED", sig["signal_id"]) == []


# ── DELETE /signals/{id} ────────────────────────────────────────────────────────


def test_delete_signal_requires_supervisor_and_records_denial(client, make, sql):
    publisher = make.staff("PUBLISHER", "DISPATCH")
    sig = make.signal(source="BLUESKY", **_spot())

    res = _delete(client, sig["signal_id"], publisher["headers"])

    assert res.status_code == 403, res.text
    assert _err(res)["code"] == "PERMISSION_REQUIRED"
    assert sql.execute("SELECT 1 FROM source_signals WHERE signal_id = %s", (sig["signal_id"],)).fetchone()
    denied = sql.execute(
        "SELECT result, rationale FROM audit_logs WHERE action = 'ACCESS_DENIED' AND actor_id = %s",
        (publisher["user_id"],),
    ).fetchall()
    assert len(denied) == 1
    assert denied[0]["result"] == "DENIED"
    assert "requires SUPERVISOR" in denied[0]["rationale"]


def test_delete_signal_refuses_citizen_role(client, make, citizen_user):
    sig = make.signal(source="BLUESKY", **_spot())
    res = _delete(client, sig["signal_id"], citizen_user["headers"])
    assert res.status_code == 403
    assert _err(res)["code"] == "ROLE_REQUIRED"


def test_delete_signal_requires_rationale(client, make, sql):
    supervisor = make.staff("SUPERVISOR")
    sig = make.signal(source="GNEWS", **_spot())

    missing = _delete(client, sig["signal_id"], supervisor["headers"], rationale=None)
    short = _delete(client, sig["signal_id"], supervisor["headers"], rationale="no")

    assert missing.status_code == 422
    assert short.status_code == 422
    assert _err(short)["code"] == "VALIDATION_FAILED"
    assert sql.execute("SELECT 1 FROM source_signals WHERE signal_id = %s", (sig["signal_id"],)).fetchone()


def test_delete_unknown_signal_is_404(client, make):
    supervisor = make.staff("SUPERVISOR")
    res = _delete(client, uuid.uuid4(), supervisor["headers"])
    assert res.status_code == 404, res.text
    assert _err(res)["code"] == "NOT_FOUND"


def test_delete_non_social_signal_is_refused(client, make, sql):
    supervisor = make.staff("SUPERVISOR")
    sig = make.signal(source="REPLAY", **_spot())

    res = _delete(client, sig["signal_id"], supervisor["headers"])

    assert res.status_code == 422, res.text
    assert _err(res)["code"] == "SOURCE_NOT_DELETABLE"
    assert sql.execute("SELECT 1 FROM source_signals WHERE signal_id = %s", (sig["signal_id"],)).fetchone()
    assert sql.execute("SELECT 1 FROM deleted_social_signal_ids WHERE source_uid = %s",
                       (sig["source_uid"],)).fetchone() is None
    assert _audit(sql, "SOCIAL_SIGNAL_DELETED", sig["signal_id"]) == []


def test_delete_promoted_signal_is_conflict(client, make, sql):
    supervisor = make.staff("SUPERVISOR")
    sig = make.signal(source="BLUESKY", **_spot())
    promoted = client.post(f"{BASE}/signals/{sig['signal_id']}/promote", headers=supervisor["headers"], json={})
    assert promoted.status_code == 201, promoted.text

    res = _delete(client, sig["signal_id"], supervisor["headers"])

    assert res.status_code == 409, res.text
    assert _err(res)["code"] == "SIGNAL_ALREADY_PROMOTED"
    row = sql.execute("SELECT status FROM source_signals WHERE signal_id = %s", (sig["signal_id"],)).fetchone()
    assert row["status"] == "PROMOTED"
    assert _audit(sql, "SOCIAL_SIGNAL_DELETED", sig["signal_id"]) == []


@pytest.mark.parametrize("source", ["BLUESKY", "GNEWS"])
def test_delete_social_signal_removes_it_and_keeps_tombstone_and_audit(client, make, sql, source):
    supervisor = make.staff("SUPERVISOR")
    sig = make.signal(source=source, status="DISMISSED", dismiss_rationale="Off topic")

    res = _delete(client, sig["signal_id"], supervisor["headers"], rationale="Personal post, not a report")

    assert res.status_code == 200, res.text
    assert res.json() == {"signal_id": str(sig["signal_id"]), "deleted": True}
    assert sql.execute("SELECT 1 FROM source_signals WHERE signal_id = %s", (sig["signal_id"],)).fetchone() is None
    tomb = sql.execute(
        "SELECT deleted_by FROM deleted_social_signal_ids WHERE source = %s AND source_uid = %s",
        (source, sig["source_uid"]),
    ).fetchone()
    assert tomb == {"deleted_by": supervisor["user_id"]}
    rows = _audit(sql, "SOCIAL_SIGNAL_DELETED", sig["signal_id"])
    assert len(rows) == 1
    assert rows[0]["actor_id"] == supervisor["user_id"]
    assert rows[0]["rationale"] == "Personal post, not a report"

    again = _delete(client, sig["signal_id"], supervisor["headers"])
    assert again.status_code == 404
