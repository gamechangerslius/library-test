from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.books.models import Book
from apps.loans.models import Loan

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


@pytest.mark.django_db
class TestLoanModel:
    """Tests for the Loan model."""

    def test_create_loan(self, user, book):
        """Test creating a loan."""
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        assert loan.user == user
        assert loan.book == book
        assert loan.borrowed_date is not None
        assert loan.returned_date is None

    def test_loan_str(self, user, book):
        """Test loan string representation."""
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        assert str(loan) == f"{user.email} - {book.title}"

    def test_is_returned_false(self, user, book):
        """Test is_returned returns False when not returned."""
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        assert loan.is_returned is False

    def test_is_returned_true(self, user, book):
        """Test is_returned returns True when returned."""
        loan = Loan.objects.create(
            user=user,
            book=book,
            due_date=timezone.now() + timedelta(days=14),
            returned_date=timezone.now(),
        )

        assert loan.is_returned is True

    def test_is_overdue_false_not_due(self, user, book):
        """Test is_overdue returns False when not past due date."""
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        assert loan.is_overdue is False

    def test_is_overdue_true(self, user, book):
        """Test is_overdue returns True when past due date."""
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() - timedelta(days=1)
        )

        assert loan.is_overdue is True

    def test_is_overdue_false_when_returned(self, user, book):
        """Test is_overdue returns False even if past due date but returned."""
        loan = Loan.objects.create(
            user=user,
            book=book,
            due_date=timezone.now() - timedelta(days=1),
            returned_date=timezone.now() - timedelta(days=2),
        )

        assert loan.is_overdue is False
