import pytest
from fastapi.testclient import TestClient

from src.app import app


@pytest.fixture
def activity_client(monkeypatch):
    activities = {
        "Chess Club": {
            "description": "Learn chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["existing@mergington.edu"],
        }
    }
    monkeypatch.setattr("src.app.activities", activities)
    return TestClient(app), activities


def test_get_activities_returns_activity_details(activity_client):
    client, activities = activity_client

    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activities


def test_signup_adds_participant(activity_client):
    client, activities = activity_client

    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "new@mergington.edu"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up new@mergington.edu for Chess Club"
    }
    assert "new@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_rejects_duplicate_participant(activity_client):
    client, activities = activity_client

    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "existing@mergington.edu"},
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student already signed up for this activity"
    }
    assert activities["Chess Club"]["participants"] == ["existing@mergington.edu"]


def test_signup_returns_404_for_unknown_activity(activity_client):
    client, activities = activity_client

    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "new@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activities["Chess Club"]["participants"] == ["existing@mergington.edu"]
