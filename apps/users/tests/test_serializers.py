import pytest
from django.contrib.auth import get_user_model

from apps.users.serializers import UserRegistrationSerializer, UserSerializer

User = get_user_model()


@pytest.mark.django_db
class TestUserRegistrationSerializer:
    """Tests for UserRegistrationSerializer."""

    def test_valid_registration_data(self):
        """Test registration with valid data."""
        data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "SecurePass123!",
            "password_confirm": "SecurePass123!",
            "first_name": "Test",
            "last_name": "User",
        }

        serializer = UserRegistrationSerializer(data=data)
        assert serializer.is_valid(), serializer.errors

        user = serializer.save()
        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.check_password("SecurePass123!")

    def test_password_mismatch(self):
        """Test registration fails when passwords don't match."""
        data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "SecurePass123!",
            "password_confirm": "DifferentPass123!",
        }

        serializer = UserRegistrationSerializer(data=data)
        assert not serializer.is_valid()
        assert "password_confirm" in serializer.errors

    def test_weak_password(self):
        """Test registration fails with weak password."""
        data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "123",
            "password_confirm": "123",
        }

        serializer = UserRegistrationSerializer(data=data)
        assert not serializer.is_valid()
        assert "password" in serializer.errors

    def test_duplicate_email(self):
        """Test registration fails with duplicate email."""
        User.objects.create_user(
            email="test@example.com", username="existinguser", password="testpass123"
        )

        data = {
            "email": "test@example.com",
            "username": "newuser",
            "password": "SecurePass123!",
            "password_confirm": "SecurePass123!",
        }

        serializer = UserRegistrationSerializer(data=data)
        assert not serializer.is_valid()
        assert "email" in serializer.errors


@pytest.mark.django_db
class TestUserSerializer:
    """Tests for UserSerializer."""

    def test_serialize_user(self):
        """Test user serialization."""
        user = User.objects.create_user(
            email="test@example.com",
            username="testuser",
            password="testpass123",
            first_name="Test",
            last_name="User",
        )

        serializer = UserSerializer(user)
        data = serializer.data

        assert data["email"] == "test@example.com"
        assert data["username"] == "testuser"
        assert data["first_name"] == "Test"
        assert data["last_name"] == "User"
        assert "password" not in data
