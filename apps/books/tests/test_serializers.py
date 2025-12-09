import pytest

from apps.books.models import Book
from apps.books.serializers import BookSerializer


@pytest.mark.django_db
class TestBookSerializer:
    """Tests for BookSerializer."""

    def test_serialize_book(self):
        """Test book serialization."""
        book = Book.objects.create(
            title="The Great Gatsby",
            author="F. Scott Fitzgerald",
            isbn="9780743273565",
            page_count=180,
            available_copies=3,
            total_copies=5,
        )

        serializer = BookSerializer(book)
        data = serializer.data

        assert data["title"] == "The Great Gatsby"
        assert data["author"] == "F. Scott Fitzgerald"
        assert data["isbn"] == "9780743273565"
        assert data["page_count"] == 180
        assert data["available_copies"] == 3
        assert data["total_copies"] == 5
        assert data["is_available"] is True

    def test_create_book_valid(self):
        """Test creating a book with valid data."""
        data = {
            "title": "New Book",
            "author": "New Author",
            "isbn": "1234567890123",
            "page_count": 200,
            "available_copies": 2,
            "total_copies": 3,
        }

        serializer = BookSerializer(data=data)
        assert serializer.is_valid(), serializer.errors

        book = serializer.save()
        assert book.title == "New Book"
        assert book.isbn == "1234567890123"

    def test_invalid_isbn_length(self):
        """Test validation fails with wrong ISBN length."""
        data = {
            "title": "New Book",
            "author": "New Author",
            "isbn": "123",  # Too short
            "page_count": 200,
        }

        serializer = BookSerializer(data=data)
        assert not serializer.is_valid()
        assert "isbn" in serializer.errors

    def test_invalid_isbn_non_digits(self):
        """Test validation fails with non-digit ISBN."""
        data = {
            "title": "New Book",
            "author": "New Author",
            "isbn": "123456789012X",  # Contains letter
            "page_count": 200,
        }

        serializer = BookSerializer(data=data)
        assert not serializer.is_valid()
        assert "isbn" in serializer.errors

    def test_available_exceeds_total(self):
        """Test validation fails when available exceeds total."""
        data = {
            "title": "New Book",
            "author": "New Author",
            "isbn": "1234567890123",
            "page_count": 200,
            "available_copies": 5,
            "total_copies": 3,
        }

        serializer = BookSerializer(data=data)
        assert not serializer.is_valid()
        assert "available_copies" in serializer.errors

    def test_update_book(self):
        """Test updating a book."""
        book = Book.objects.create(
            title="Old Title", author="Old Author", isbn="1234567890123", page_count=100
        )

        serializer = BookSerializer(book, data={"title": "New Title"}, partial=True)
        assert serializer.is_valid(), serializer.errors

        updated_book = serializer.save()
        assert updated_book.title == "New Title"
        assert updated_book.author == "Old Author"  # Unchanged
