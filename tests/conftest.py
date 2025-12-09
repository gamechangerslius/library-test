"""
Shared pytest fixtures for integration tests.
"""

import pytest
from django.contrib.auth import get_user_model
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


@pytest.fixture
def authenticated_client(api_client, regular_user):
    """Return an authenticated API client."""
    api_client.force_authenticate(user=regular_user)
    return api_client


@pytest.fixture
def admin_client(api_client, admin_user):
    """Return an admin authenticated API client."""
    api_client.force_authenticate(user=admin_user)
    return api_client
