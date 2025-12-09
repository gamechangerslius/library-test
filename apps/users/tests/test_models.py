import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    """Tests for the User model."""

    def test_create_user(self):
        """Test creating a regular user."""
        user = User.objects.create_user(
            email="test@example.com", username="testuser", password="testpass123"
        )

        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.is_active is True
        assert user.is_staff is False
        assert user.is_superuser is False
        assert user.check_password("testpass123")

    def test_create_superuser(self):
        """Test creating a superuser."""
        user = User.objects.create_superuser(
            email="admin@example.com", username="adminuser", password="adminpass123"
        )

        assert user.email == "admin@example.com"
        assert user.is_active is True
        assert user.is_staff is True
        assert user.is_superuser is True

    def test_user_str(self):
        """Test user string representation."""
        user = User.objects.create_user(
            email="test@example.com", username="testuser", password="testpass123"
        )

        assert str(user) == "test@example.com"

    def test_email_is_unique(self):
        """Test that email must be unique."""
        User.objects.create_user(
            email="test@example.com", username="testuser1", password="testpass123"
        )

        with pytest.raises(Exception):
            User.objects.create_user(
                email="test@example.com", username="testuser2", password="testpass123"
            )
