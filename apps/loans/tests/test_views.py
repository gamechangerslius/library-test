from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.books.models import Book
from apps.loans.models import Loan

User = get_user_model()


@pytest.fixture
def api_client():
    """Return an API client."""
    return APIClient()


@pytest.fixture
def user(db):
    """Create and return a user."""
    return User.objects.create_user(
        email="user@example.com", username="testuser", password="testpass123"
    )


@pytest.fixture
def other_user(db):
    """Create and return another user."""
    return User.objects.create_user(
        email="other@example.com", username="otheruser", password="testpass123"
    )


@pytest.fixture
def book(db):
    """Create and return a book."""
    return Book.objects.create(
        title="Test Book",
        author="Test Author",
        isbn="1234567890123",
        page_count=200,
        available_copies=2,
        total_copies=3,
    )


@pytest.fixture
def unavailable_book(db):
    """Create and return an unavailable book."""
    return Book.objects.create(
        title="Unavailable Book",
        author="Test Author",
        isbn="9876543210123",
        page_count=200,
        available_copies=0,
        total_copies=1,
    )


@pytest.mark.django_db
class TestBorrowBookView:
    """Tests for borrow book endpoint."""

    def test_borrow_book_success(self, api_client, user, book):
        """Test successfully borrowing a book."""
        api_client.force_authenticate(user=user)
        url = reverse("loan-borrow")

        response = api_client.post(url, {"book_id": book.id})

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["book"]["id"] == book.id
        assert Loan.objects.filter(user=user, book=book).exists()

        book.refresh_from_db()
        assert book.available_copies == 1

    def test_borrow_unavailable_book(self, api_client, user, unavailable_book):
        """Test borrowing an unavailable book fails."""
        api_client.force_authenticate(user=user)
        url = reverse("loan-borrow")

        response = api_client.post(url, {"book_id": unavailable_book.id})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_borrow_nonexistent_book(self, api_client, user):
        """Test borrowing a nonexistent book fails."""
        api_client.force_authenticate(user=user)
        url = reverse("loan-borrow")

        response = api_client.post(url, {"book_id": 9999})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_borrow_already_borrowed(self, api_client, user, book):
        """Test borrowing an already borrowed book fails."""
        # Create existing loan
        Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        api_client.force_authenticate(user=user)
        url = reverse("loan-borrow")

        response = api_client.post(url, {"book_id": book.id})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_anonymous_cannot_borrow(self, api_client, book):
        """Test anonymous user cannot borrow."""
        url = reverse("loan-borrow")

        response = api_client.post(url, {"book_id": book.id})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestReturnBookView:
    """Tests for return book endpoint."""

    def test_return_book_success(self, api_client, user, book):
        """Test successfully returning a book."""
        # Create loan and update book
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )
        book.available_copies = 1
        book.save()

        api_client.force_authenticate(user=user)
        url = reverse("loan-return")

        response = api_client.post(url, {"loan_id": loan.id})

        assert response.status_code == status.HTTP_200_OK
        assert response.data["is_returned"] is True

        loan.refresh_from_db()
        assert loan.returned_date is not None

        book.refresh_from_db()
        assert book.available_copies == 2

    def test_return_nonexistent_loan(self, api_client, user):
        """Test returning a nonexistent loan fails."""
        api_client.force_authenticate(user=user)
        url = reverse("loan-return")

        response = api_client.post(url, {"loan_id": 9999})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_return_already_returned(self, api_client, user, book):
        """Test returning an already returned loan fails."""
        loan = Loan.objects.create(
            user=user,
            book=book,
            due_date=timezone.now() + timedelta(days=14),
            returned_date=timezone.now(),
        )

        api_client.force_authenticate(user=user)
        url = reverse("loan-return")

        response = api_client.post(url, {"loan_id": loan.id})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_return_other_users_loan(self, api_client, user, other_user, book):
        """Test returning another user's loan fails."""
        loan = Loan.objects.create(
            user=other_user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        api_client.force_authenticate(user=user)
        url = reverse("loan-return")

        response = api_client.post(url, {"loan_id": loan.id})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_anonymous_cannot_return(self, api_client, user, book):
        """Test anonymous user cannot return."""
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        url = reverse("loan-return")

        response = api_client.post(url, {"loan_id": loan.id})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserLoansView:
    """Tests for user loans list endpoint."""

    def test_list_user_loans(self, api_client, user, book):
        """Test listing user's loans."""
        Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        api_client.force_authenticate(user=user)
        url = reverse("loan-list")

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 1

    def test_user_sees_only_own_loans(self, api_client, user, other_user, book):
        """Test user sees only their own loans."""
        # Create loan for other user
        Loan.objects.create(
            user=other_user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        api_client.force_authenticate(user=user)
        url = reverse("loan-list")

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 0

    def test_anonymous_cannot_list_loans(self, api_client):
        """Test anonymous user cannot list loans."""
        url = reverse("loan-list")

        response = api_client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
