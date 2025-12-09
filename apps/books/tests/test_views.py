import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.books.models import Book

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
def sample_book(db):
    """Create and return a sample book."""
    return Book.objects.create(
        title="The Great Gatsby",
        author="F. Scott Fitzgerald",
        isbn="9780743273565",
        page_count=180,
        available_copies=3,
        total_copies=5,
    )


@pytest.fixture
def sample_books(db):
    """Create and return multiple sample books."""
    books = [
        Book.objects.create(
            title="1984",
            author="George Orwell",
            isbn="9780451524935",
            page_count=328,
            available_copies=2,
            total_copies=3,
        ),
        Book.objects.create(
            title="Animal Farm",
            author="George Orwell",
            isbn="9780451526342",
            page_count=112,
            available_copies=0,
            total_copies=2,
        ),
        Book.objects.create(
            title="To Kill a Mockingbird",
            author="Harper Lee",
            isbn="9780061120084",
            page_count=281,
            available_copies=1,
            total_copies=1,
        ),
    ]
    return books


@pytest.mark.django_db
class TestBookListView:
    """Tests for book list endpoint."""

    def test_list_books_public(self, api_client, sample_books):
        """Test anonymous user can list books."""
        url = reverse("book-list")

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 3

    def test_search_books_by_title(self, api_client, sample_books):
        """Test searching books by title."""
        url = reverse("book-list")

        response = api_client.get(url, {"search": "1984"})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 1
        assert response.data["results"][0]["title"] == "1984"

    def test_search_books_by_author(self, api_client, sample_books):
        """Test searching books by author."""
        url = reverse("book-list")

        response = api_client.get(url, {"search": "Orwell"})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 2

    def test_filter_books_by_author(self, api_client, sample_books):
        """Test filtering books by author."""
        url = reverse("book-list")

        response = api_client.get(url, {"author": "Orwell"})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 2

    def test_filter_available_books(self, api_client, sample_books):
        """Test filtering available books."""
        url = reverse("book-list")

        response = api_client.get(url, {"available": "true"})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 2  # Animal Farm is not available

    def test_filter_unavailable_books(self, api_client, sample_books):
        """Test filtering unavailable books."""
        url = reverse("book-list")

        response = api_client.get(url, {"available": "false"})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 1
        assert response.data["results"][0]["title"] == "Animal Farm"

    def test_pagination(self, api_client, db):
        """Test book list pagination."""
        # Create 15 books
        for i in range(15):
            Book.objects.create(
                title=f"Book {i}",
                author=f"Author {i}",
                isbn=f"{1234567890123 + i}",
                page_count=100,
            )

        url = reverse("book-list")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 10  # Default page size
        assert response.data["count"] == 15


@pytest.mark.django_db
class TestBookDetailView:
    """Tests for book detail endpoint."""

    def test_get_book_public(self, api_client, sample_book):
        """Test anonymous user can get book details."""
        url = reverse("book-detail", kwargs={"pk": sample_book.pk})

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "The Great Gatsby"

    def test_get_nonexistent_book(self, api_client):
        """Test getting a nonexistent book returns 404."""
        url = reverse("book-detail", kwargs={"pk": 9999})

        response = api_client.get(url)

        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestBookCreateView:
    """Tests for book create endpoint."""

    def test_admin_can_create_book(self, api_client, admin_user):
        """Test admin can create a book."""
        api_client.force_authenticate(user=admin_user)
        url = reverse("book-list")
        data = {
            "title": "New Book",
            "author": "New Author",
            "isbn": "1234567890123",
            "page_count": 200,
            "available_copies": 2,
            "total_copies": 3,
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_201_CREATED
        assert Book.objects.filter(isbn="1234567890123").exists()

    def test_regular_user_cannot_create_book(self, api_client, regular_user):
        """Test regular user cannot create a book."""
        api_client.force_authenticate(user=regular_user)
        url = reverse("book-list")
        data = {
            "title": "New Book",
            "author": "New Author",
            "isbn": "1234567890123",
            "page_count": 200,
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_anonymous_cannot_create_book(self, api_client):
        """Test anonymous user cannot create a book."""
        url = reverse("book-list")
        data = {
            "title": "New Book",
            "author": "New Author",
            "isbn": "1234567890123",
            "page_count": 200,
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestBookUpdateView:
    """Tests for book update endpoint."""

    def test_admin_can_update_book(self, api_client, admin_user, sample_book):
        """Test admin can update a book."""
        api_client.force_authenticate(user=admin_user)
        url = reverse("book-detail", kwargs={"pk": sample_book.pk})

        response = api_client.patch(url, {"title": "Updated Title"})

        assert response.status_code == status.HTTP_200_OK
        sample_book.refresh_from_db()
        assert sample_book.title == "Updated Title"

    def test_regular_user_cannot_update_book(
        self, api_client, regular_user, sample_book
    ):
        """Test regular user cannot update a book."""
        api_client.force_authenticate(user=regular_user)
        url = reverse("book-detail", kwargs={"pk": sample_book.pk})

        response = api_client.patch(url, {"title": "Updated Title"})

        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestBookDeleteView:
    """Tests for book delete endpoint."""

    def test_admin_can_delete_book(self, api_client, admin_user, sample_book):
        """Test admin can delete a book."""
        api_client.force_authenticate(user=admin_user)
        url = reverse("book-detail", kwargs={"pk": sample_book.pk})

        response = api_client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Book.objects.filter(pk=sample_book.pk).exists()

    def test_regular_user_cannot_delete_book(
        self, api_client, regular_user, sample_book
    ):
        """Test regular user cannot delete a book."""
        api_client.force_authenticate(user=regular_user)
        url = reverse("book-detail", kwargs={"pk": sample_book.pk})

        response = api_client.delete(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN
