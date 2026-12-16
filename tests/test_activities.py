from concurrent.futures import ThreadPoolExecutor

from src.app import activities


def test_get_activities_returns_all_activities_with_expected_keys(client):
    # Arrange
    expected_keys = {"description", "schedule", "max_participants", "participants"}

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert set(data) == set(activities)
    for details in data.values():
        assert expected_keys <= set(details)


def test_signup_adds_new_email_to_participants(client):
    # Arrange
    activity_name = "Art Club"
    email = "new.student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert email in activities[activity_name]["participants"]


def test_concurrent_signup_only_adds_email_once(client):
    activity_name = "Art Club"
    email = "concurrent.student@mergington.edu"

    def signup():
        return client.post(
            f"/activities/{activity_name}/signup", params={"email": email}
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(lambda _: signup(), range(2)))

    assert sorted(response.status_code for response in responses) == [200, 400]
    assert activities[activity_name]["participants"].count(email) == 1


def test_signup_unknown_activity_returns_404(client):
    # Arrange
    activity_name = "Nonexistent Club"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": "a@mergington.edu"}
    )

    # Assert
    assert response.status_code == 404


def test_signup_duplicate_email_returns_400(client):
    # Arrange
    activity_name = "Chess Club"
    email = "michael@mergington.edu"  # already signed up in the seed data

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 400
    assert activities[activity_name]["participants"].count(email) == 1


def test_delete_removes_participant_and_keeps_others(client):
    # Arrange
    activity_name = "Chess Club"
    removed = "michael@mergington.edu"
    kept = "daniel@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/participants", params={"email": removed}
    )

    # Assert
    assert response.status_code == 200
    assert activities[activity_name]["participants"] == [kept]


def test_delete_unknown_activity_returns_404(client):
    # Arrange
    activity_name = "Nonexistent Club"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/participants", params={"email": "a@mergington.edu"}
    )

    # Assert
    assert response.status_code == 404


def test_delete_email_not_signed_up_returns_404(client):
    # Arrange
    activity_name = "Chess Club"
    email = "not.signed.up@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/participants", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
