import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    """Return an API client."""
    return APIClient()


@pytest.fixture
def admin_user(db):
    """Create and return an admin user."""
    return User.objects.create_superuser(
        email="admin@example.com", username="admin", password="adminpass123"
    )


@pytest.fixture
def regular_user(db):
    """Create and return a regular user."""
    return User.objects.create_user(
        email="user@example.com", username="regularuser", password="userpass123"
    )


@pytest.mark.django_db
class TestUserRegistrationView:
    """Tests for user registration endpoint."""

    def test_register_user_success(self, api_client):
        """Test successful user registration."""
        url = reverse("user-register")
        data = {
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "SecurePass123!",
            "password_confirm": "SecurePass123!",
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_201_CREATED
        assert "user" in response.data
        assert response.data["user"]["email"] == "newuser@example.com"
        assert User.objects.filter(email="newuser@example.com").exists()

    def test_register_user_invalid_data(self, api_client):
        """Test registration with invalid data."""
        url = reverse("user-register")
        data = {
            "email": "invalid-email",
            "username": "newuser",
            "password": "SecurePass123!",
            "password_confirm": "SecurePass123!",
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestUserListView:
    """Tests for user list endpoint."""

    def test_admin_can_list_users(self, api_client, admin_user, regular_user):
        """Test admin can list all users."""
        api_client.force_authenticate(user=admin_user)
        url = reverse("user-list")

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 2

    def test_regular_user_cannot_list_users(self, api_client, regular_user):
        """Test regular user cannot list users."""
        api_client.force_authenticate(user=regular_user)
        url = reverse("user-list")

        response = api_client.get(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_anonymous_cannot_list_users(self, api_client):
        """Test anonymous user cannot list users."""
        url = reverse("user-list")

        response = api_client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserDetailView:
    """Tests for user detail endpoint."""

    def test_admin_can_get_user(self, api_client, admin_user, regular_user):
        """Test admin can get user details."""
        api_client.force_authenticate(user=admin_user)
        url = reverse("user-detail", kwargs={"pk": regular_user.pk})

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["email"] == regular_user.email

    def test_admin_can_delete_user(self, api_client, admin_user, regular_user):
        """Test admin can delete a user."""
        api_client.force_authenticate(user=admin_user)
        url = reverse("user-detail", kwargs={"pk": regular_user.pk})

        response = api_client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not User.objects.filter(pk=regular_user.pk).exists()

    def test_regular_user_cannot_delete_user(
        self, api_client, regular_user, admin_user
    ):
        """Test regular user cannot delete another user."""
        api_client.force_authenticate(user=regular_user)
        url = reverse("user-detail", kwargs={"pk": admin_user.pk})

        response = api_client.delete(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestJWTAuthentication:
    """Tests for JWT authentication."""

    def test_obtain_token(self, api_client, regular_user):
        """Test obtaining JWT tokens."""
        url = reverse("token_obtain_pair")
        data = {
            "email": "user@example.com",
            "password": "userpass123",
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

    def test_refresh_token(self, api_client, regular_user):
        """Test refreshing JWT token."""
        # First obtain tokens
        obtain_url = reverse("token_obtain_pair")
        data = {
            "email": "user@example.com",
            "password": "userpass123",
        }
        obtain_response = api_client.post(obtain_url, data)
        refresh_token = obtain_response.data["refresh"]

        # Then refresh
        refresh_url = reverse("token_refresh")
        response = api_client.post(refresh_url, {"refresh": refresh_token})

        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data

    def test_invalid_credentials(self, api_client, regular_user):
        """Test authentication fails with invalid credentials."""
        url = reverse("token_obtain_pair")
        data = {
            "email": "user@example.com",
            "password": "wrongpassword",
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
