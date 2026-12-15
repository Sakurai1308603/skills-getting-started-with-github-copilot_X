from fastapi.testclient import TestClient

from src.app import app


def test_unregister_removes_participant(monkeypatch):
    activities = {
        "Chess Club": {
            "description": "Chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["student@mergington.edu"],
        }
    }
    monkeypatch.setattr("src.app.activities", activities)

    response = TestClient(app).delete(
        "/activities/Chess%20Club/signup?email=student%40mergington.edu"
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered student@mergington.edu from Chess Club"
    }
    assert activities["Chess Club"]["participants"] == []


def test_unregister_returns_404_for_unknown_activity(monkeypatch):
    monkeypatch.setattr("src.app.activities", {})

    response = TestClient(app).delete(
        "/activities/Chess%20Club/signup?email=student%40mergington.edu"
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_returns_404_for_unregistered_participant(monkeypatch):
    activities = {
        "Chess Club": {
            "description": "Chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": [],
        }
    }
    monkeypatch.setattr("src.app.activities", activities)

    response = TestClient(app).delete(
        "/activities/Chess%20Club/signup?email=student%40mergington.edu"
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Student is not signed up for this activity"}
