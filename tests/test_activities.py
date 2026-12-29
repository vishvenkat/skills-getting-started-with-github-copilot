import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint"""

    def test_returns_all_activities(self, client):
        # Arrange & Act
        response = client.get("/activities")

        # Assert
        assert response.status_code == 200
        activities = response.json()
        assert len(activities) == 9
        assert "Chess Club" in activities
        assert "Programming Class" in activities

    def test_activity_contains_required_fields(self, client):
        # Arrange & Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        activity = activities["Chess Club"]
        assert "description" in activity
        assert "schedule" in activity
        assert "max_participants" in activity
        assert "participants" in activity

    def test_participants_list_included(self, client):
        # Arrange & Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        participants = activities["Chess Club"]["participants"]
        assert isinstance(participants, list)
        assert "michael@mergington.edu" in participants
        assert "daniel@mergington.edu" in participants
        assert len(participants) == 2


class TestSignupActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""

    def test_successful_signup(self, client):
        # Arrange
        activity_name = "Chess Club"
        email = "new_student@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert "Signed up" in result["message"]
        assert email in result["message"]
        assert activity_name in result["message"]

    def test_signup_updates_participants_list(self, client):
        # Arrange
        activity_name = "Chess Club"
        email = "new_student@mergington.edu"

        # Act
        client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )
        response = client.get("/activities")

        # Assert
        activities = response.json()
        assert email in activities[activity_name]["participants"]
        assert len(activities[activity_name]["participants"]) == 3

    def test_signup_duplicate_registration_error(self, client):
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already registered

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 400
        result = response.json()
        assert "already signed up" in result["detail"]

    def test_signup_activity_full_error(self, client):
        # Arrange
        activity_name = "Basketball Team"  # max 15, currently has 2
        email = "new_student@mergington.edu"
        
        # Fill up the activity by adding participants
        from src.app import activities
        activities[activity_name]["participants"] = [
            f"student{i}@mergington.edu" for i in range(15)
        ]

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 400
        result = response.json()
        assert "full" in result["detail"]

    def test_signup_activity_not_found_error(self, client):
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "student@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"]


class TestUnregisterActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint"""

    def test_successful_unregister(self, client):
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert "Unregistered" in result["message"]
        assert email in result["message"]
        assert activity_name in result["message"]

    def test_unregister_updates_participants_list(self, client):
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"

        # Act
        client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )
        response = client.get("/activities")

        # Assert
        activities = response.json()
        assert email not in activities[activity_name]["participants"]
        assert len(activities[activity_name]["participants"]) == 1

    def test_unregister_nonexistent_participant_error(self, client):
        # Arrange
        activity_name = "Chess Club"
        email = "not_registered@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )

        # Assert
        assert response.status_code == 400
        result = response.json()
        assert "not registered" in result["detail"]

    def test_unregister_activity_not_found_error(self, client):
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "student@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )

        # Assert
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"]


class TestRootRedirect:
    """Tests for GET / endpoint"""

    def test_root_redirects_to_static_index(self, client):
        # Arrange & Act
        response = client.get("/", follow_redirects=False)

        # Assert
        assert response.status_code == 307
        assert "/static/index.html" in response.headers["location"]
