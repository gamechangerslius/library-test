from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIRequestFactory

from apps.books.models import Book
from apps.loans.models import Loan
from apps.loans.serializers import BorrowSerializer, LoanSerializer, ReturnSerializer

User = get_user_model()


@pytest.fixture
def user(db):
    """Create and return a user."""
    return User.objects.create_user(
        email="user@example.com", username="testuser", password="testpass123"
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


@pytest.fixture
def request_factory():
    """Return a request factory."""
    return APIRequestFactory()


@pytest.mark.django_db
class TestLoanSerializer:
    """Tests for LoanSerializer."""

    def test_serialize_loan(self, user, book):
        """Test loan serialization."""
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        serializer = LoanSerializer(loan)
        data = serializer.data

        assert data["id"] == loan.id
        assert data["book"]["title"] == "Test Book"
        assert data["is_returned"] is False
        assert data["is_overdue"] is False


@pytest.mark.django_db
class TestBorrowSerializer:
    """Tests for BorrowSerializer."""

    def test_borrow_valid_book(self, user, book, request_factory):
        """Test borrowing a valid book."""
        request = request_factory.post("/api/loans/borrow/")
        request.user = user

        serializer = BorrowSerializer(
            data={"book_id": book.id}, context={"request": request}
        )

        assert serializer.is_valid(), serializer.errors

        loan = serializer.save()
        assert loan.user == user
        assert loan.book == book

        book.refresh_from_db()
        assert book.available_copies == 1  # Decreased from 2

    def test_borrow_nonexistent_book(self, user, request_factory):
        """Test borrowing a nonexistent book fails."""
        request = request_factory.post("/api/loans/borrow/")
        request.user = user

        serializer = BorrowSerializer(
            data={"book_id": 9999}, context={"request": request}
        )

        assert not serializer.is_valid()
        assert "book_id" in serializer.errors

    def test_borrow_unavailable_book(self, user, unavailable_book, request_factory):
        """Test borrowing an unavailable book fails."""
        request = request_factory.post("/api/loans/borrow/")
        request.user = user

        serializer = BorrowSerializer(
            data={"book_id": unavailable_book.id}, context={"request": request}
        )

        assert not serializer.is_valid()
        assert "book_id" in serializer.errors

    def test_borrow_already_borrowed(self, user, book, request_factory):
        """Test borrowing a book already borrowed by user fails."""
        # Create existing active loan
        Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        request = request_factory.post("/api/loans/borrow/")
        request.user = user

        serializer = BorrowSerializer(
            data={"book_id": book.id}, context={"request": request}
        )

        assert not serializer.is_valid()
        assert "non_field_errors" in serializer.errors


@pytest.mark.django_db
class TestReturnSerializer:
    """Tests for ReturnSerializer."""

    def test_return_loan(self, user, book, request_factory):
        """Test returning a loan."""
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )
        book.available_copies = 1  # Simulate borrow
        book.save()

        request = request_factory.post("/api/loans/return/")
        request.user = user

        serializer = ReturnSerializer(
            data={"loan_id": loan.id}, context={"request": request}
        )

        assert serializer.is_valid(), serializer.errors

        returned_loan = serializer.save()
        assert returned_loan.is_returned is True

        book.refresh_from_db()
        assert book.available_copies == 2  # Increased back

    def test_return_already_returned(self, user, book, request_factory):
        """Test returning an already returned loan fails."""
        loan = Loan.objects.create(
            user=user,
            book=book,
            due_date=timezone.now() + timedelta(days=14),
            returned_date=timezone.now(),
        )

        request = request_factory.post("/api/loans/return/")
        request.user = user

        serializer = ReturnSerializer(
            data={"loan_id": loan.id}, context={"request": request}
        )

        assert not serializer.is_valid()

    def test_return_other_users_loan(self, user, book, request_factory, db):
        """Test returning another user's loan fails."""
        other_user = User.objects.create_user(
            email="other@example.com", username="otheruser", password="testpass123"
        )
        loan = Loan.objects.create(
            user=other_user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        request = request_factory.post("/api/loans/return/")
        request.user = user

        serializer = ReturnSerializer(
            data={"loan_id": loan.id}, context={"request": request}
        )

        assert not serializer.is_valid()
