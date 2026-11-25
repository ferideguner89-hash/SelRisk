from datetime import datetime, timedelta, timezone

import pytest
from alembic import command
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.config import get_settings
from app.models import Alert, Measurement, Region, RiskAssessment, Station
from app.seed import seed

PREFIX = "/api/v1"


def make_station(sessions, *, connected=True):
    with sessions.begin() as db:
        region = Region(id="rize", name="Rize")
        db.add(Station(
            id="SR-A", region=region, name="Test Deresi", latitude=41, longitude=40,
            reference_water_m=2, connected=connected,
        ))


def payload(minutes_ago=2, **updates):
    return {
        "observedAt": (datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)).isoformat(),
        "rain": 30, "water": 1.2, "durationMinutes": 60, **updates,
    }


def test_empty_summary_and_documentation(client):
    data = client.get(PREFIX + "/overview").json()
    assert data == {
        "stations": [], "measurements": [], "warnings": [],
        "summary": {"latestDate": None, "maxRain": None, "maxWater": None, "activeAlerts": 0, "monitoredRegions": 0},
    }
    assert PREFIX + "/stations/{station_id}/measurements" in client.get("/openapi.json").json()["paths"]


def test_measurement_risk_alert_and_dashboard(client, database):
    sessions, _ = database
    make_station(sessions)
    assert client.get(PREFIX + "/regions").json() == [{"id": "rize", "name": "Rize"}]
    assert client.get(PREFIX + "/stations").json()[0]["risk"] == "unknown"
    path = PREFIX + "/stations/SR-A/measurements"
    entry = payload()
    response = client.post(path, json=entry)
    assert response.status_code == 201, response.text
    created = response.json()
    assert created["assessment"]["risk"] == "high"
    assert created["alert"]["active"] is True
    later = client.get(PREFIX + "/overview").json()
    assert later["stations"][0]["risk"] == "high"
    assert later["summary"]["activeAlerts"] == 1
    assert later["summary"]["maxRain"] == 30
    assert client.get(PREFIX + "/dashboard").json() == later["summary"]
    assert client.get(path).json() == [created["measurement"]]
    assert client.get(PREFIX + "/alerts", params={"station_id": "SR-A"}).json() == [created["alert"]]
    assert client.get(PREFIX + "/risk-assessments").json() == [created["assessment"]]
    assert client.post(path, json=entry).status_code == 409

    with sessions() as db:
        row = db.get(Measurement, created["measurement"]["id"])
        assert row.station.region.id == "rize"
        assert row.assessment.alert.id == created["alert"]["id"]
        assert db.scalar(select(func.count()).select_from(Measurement)) == 1
        assert db.scalar(select(func.count()).select_from(RiskAssessment)) == 1
        assert db.scalar(select(func.count()).select_from(Alert)) == 1


def test_stale_offline_and_out_of_order(client, database):
    sessions, _ = database
    make_station(sessions, connected=False)
    path = PREFIX + "/stations/SR-A/measurements"
    offline = client.post(path, json=payload(10)).json()
    assert offline["assessment"]["risk"] == "unknown"
    assert offline["alert"] is None
    with sessions.begin() as db:
        db.get(Station, "SR-A").connected = True
    stale = client.post(path, json=payload(180)).json()
    assert stale["assessment"]["risk"] == "high"
    assert stale["alert"]["active"] is False
    assert client.get(PREFIX + "/stations").json()[0]["risk"] == "unknown"
    recent = client.post(path, json=payload(2)).json()
    assert recent["alert"]["active"] is True
    backfill = client.post(path, json=payload(3, rain=16)).json()
    assert backfill["assessment"]["risk"] == "medium"
    assert backfill["alert"]["active"] is False
    client.post(path, json=payload(1, rain=0, water=0))
    assert client.get(PREFIX + "/stations").json()[0]["risk"] == "low"
    assert all(not item["active"] for item in client.get(PREFIX + "/alerts").json())


def test_input_errors_and_unknown_station(client, database):
    sessions, _ = database
    make_station(sessions)
    path = PREFIX + "/stations/SR-A/measurements"
    for invalid in [
        {"rain": -1}, {"water": -0.1}, {"water": "Infinity"}, {"durationMinutes": 0},
        {"durationMinutes": "60"}, {"observedAt": "2026-01-01T12:00:00"},
        {"observedAt": "2026-06-31T12:00:00Z"}, {"observedAt": "9999-01-01T00:00:00Z"},
        {"observedAt": "0001-01-01T00:00:00+03:00"}, {"observedAt": 1234567890},
    ]:
        assert client.post(path, json=payload(**invalid)).status_code == 422
    invalid_json_number = '{"observedAt":"2026-01-01T00:00:00Z","water":1e309,"rain":1,"durationMinutes":60}'
    assert client.post(path, content=invalid_json_number, headers={"Content-Type": "application/json"}).status_code == 422
    missing = PREFIX + "/stations/NOPE/measurements"
    assert client.get(missing).status_code == 404
    assert client.post(missing, json=payload()).status_code == 404
    assert client.get(PREFIX + "/alerts?station_id=NOPE").status_code == 404
    assert client.get(path).json() == []


def test_db_constraints_and_repeatable_seed(database):
    sessions, config = database
    command.check(config)
    now = datetime.now(timezone.utc)
    with sessions.begin() as db:
        assert seed(db, get_settings(), now) == 69
    with sessions.begin() as db:
        assert seed(db, get_settings(), now + timedelta(days=1)) == 0
        assert db.scalar(select(func.count()).select_from(Region)) == 5
        assert db.scalar(select(func.count()).select_from(RiskAssessment)) == 69
    with pytest.raises(IntegrityError), sessions.begin() as db:
        db.add(Measurement(station_id="NOPE", observed_at=now, rain=1, water=1, duration_minutes=60))
    with pytest.raises(IntegrityError), sessions.begin() as db:
        db.add(Measurement(station_id="SR-01", observed_at=now, rain=-1, water=1, duration_minutes=60))
    command.downgrade(config, "base")
    command.upgrade(config, "head")
