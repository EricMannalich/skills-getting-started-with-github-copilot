import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def activity(monkeypatch):
    name = "Test Activity"
    monkeypatch.setitem(
        activities,
        name,
        {
            "description": "An activity for API tests",
            "schedule": "Fridays",
            "max_participants": 10,
            "participants": [],
        },
    )
    return name


def test_get_activities_returns_activity(client, activity):
    # Arrange
    expected_description = "An activity for API tests"

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()[activity]["description"] == expected_description
    assert response.json()[activity]["participants"] == []


def test_signup_adds_participant(client, activity):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.post(
        f"/activities/{activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity}"
    assert activities[activity]["participants"] == [email]


def test_signup_rejects_duplicate_participant(client, activity):
    # Arrange
    email = "student@example.edu"
    activities[activity]["participants"].append(email)

    # Act
    response = client.post(
        f"/activities/{activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
    assert activities[activity]["participants"] == [email]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "student@example.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client, activity):
    # Arrange
    email = "student@example.edu"
    activities[activity]["participants"].append(email)

    # Act
    response = client.delete(
        f"/activities/{activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Unregistered {email} from {activity}"
    assert activities[activity]["participants"] == []


def test_unregister_rejects_unregistered_participant(client, activity):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.delete(
        f"/activities/{activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": "student@example.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
