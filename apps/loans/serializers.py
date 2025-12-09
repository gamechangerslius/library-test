import logging
from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from apps.books.models import Book
from apps.books.serializers import BookSerializer

from .models import Loan

logger = logging.getLogger(__name__)


class LoanSerializer(serializers.ModelSerializer):
    """Serializer for Loan model."""

    book = BookSerializer(read_only=True)
    is_returned = serializers.BooleanField(read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Loan
        fields = [
            "id",
            "book",
            "borrowed_date",
            "due_date",
            "returned_date",
            "is_returned",
            "is_overdue",
        ]
        read_only_fields = ["id", "borrowed_date", "returned_date"]


class BorrowSerializer(serializers.Serializer):
    """Serializer for borrowing a book."""

    book_id = serializers.IntegerField()

    def validate_book_id(self, value):
        """Validate that the book exists and is available."""
        try:
            book = Book.objects.get(pk=value)
        except Book.DoesNotExist:
            logger.warning("Borrow validation failed: Book ID %s not found", value)
            raise serializers.ValidationError("Book not found.")

        if not book.is_available:
            logger.warning(
                "Borrow validation failed: Book '%s' (ID: %s) not available",
                book.title,
                value,
            )
            raise serializers.ValidationError(
                "This book is not available for borrowing."
            )

        return value

    def validate(self, attrs):
        """Check if user already has an active loan for this book."""
        user = self.context["request"].user
        book_id = attrs["book_id"]

        active_loan = Loan.objects.filter(
            user=user, book_id=book_id, returned_date__isnull=True
        ).exists()

        if active_loan:
            logger.warning(
                "Borrow validation failed: User %s already has active loan for book ID %s",
                user.email,
                book_id,
            )
            raise serializers.ValidationError(
                "You already have an active loan for this book."
            )

        return attrs

    def create(self, validated_data):
        """Create a new loan and update book availability."""
        user = self.context["request"].user
        book = Book.objects.get(pk=validated_data["book_id"])

        # Create loan with 14 days due date
        loan = Loan.objects.create(
            user=user, book=book, due_date=timezone.now() + timedelta(days=14)
        )

        # Update book availability
        book.available_copies -= 1
        book.save()

        logger.debug(
            "Book availability updated: '%s' now has %d copies available",
            book.title,
            book.available_copies,
        )

        return loan


class ReturnSerializer(serializers.Serializer):
    """Serializer for returning a book."""

    loan_id = serializers.IntegerField()

    def validate_loan_id(self, value):
        """Validate that the loan exists."""
        try:
            loan = Loan.objects.get(pk=value)
            # Store loan in serializer for later use
            self._loan = loan
        except Loan.DoesNotExist:
            logger.warning("Return validation failed: Loan ID %s not found", value)
            raise serializers.ValidationError("Loan not found.")
        return value

    def validate(self, attrs):
        """Validate that the loan belongs to the user and is not already returned."""
        loan = getattr(self, "_loan", None)
        if not loan:
            loan = Loan.objects.get(pk=attrs["loan_id"])
        
        user = self.context["request"].user

        if loan.user != user and not user.is_staff:
            logger.warning(
                "Return validation failed: User %s attempted to return loan owned by %s",
                user.email,
                loan.user.email,
            )
            raise serializers.ValidationError("You can only return your own loans.")

        if loan.is_returned:
            logger.warning(
                "Return validation failed: Loan ID %s already returned", loan.id
            )
            raise serializers.ValidationError("This book has already been returned.")

        # Store loan in attrs for use in save()
        attrs["_loan"] = loan
        return attrs

    def save(self):
        """Mark the loan as returned and update book availability."""
        # Get loan from validated_data (set in validate method)
        loan = self.validated_data.get("_loan")
        if not loan:
            # Fallback if _loan not set
            loan_id = self.validated_data["loan_id"]
            loan = Loan.objects.get(pk=loan_id)
        
        loan.returned_date = timezone.now()
        loan.save()

        # Update book availability
        loan.book.available_copies += 1
        loan.book.save()

        logger.debug(
            "Book availability updated: '%s' now has %d copies available",
            loan.book.title,
            loan.book.available_copies,
        )

        return loan
