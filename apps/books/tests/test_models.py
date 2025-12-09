import pytest

from apps.books.models import Book


@pytest.mark.django_db
class TestBookModel:
    """Tests for the Book model."""

    def test_create_book(self):
        """Test creating a book."""
        book = Book.objects.create(
            title="The Great Gatsby",
            author="F. Scott Fitzgerald",
            isbn="9780743273565",
            page_count=180,
            available_copies=3,
            total_copies=5,
        )

        assert book.title == "The Great Gatsby"
        assert book.author == "F. Scott Fitzgerald"
        assert book.isbn == "9780743273565"
        assert book.page_count == 180
        assert book.available_copies == 3
        assert book.total_copies == 5

    def test_book_str(self):
        """Test book string representation."""
        book = Book.objects.create(
            title="The Great Gatsby",
            author="F. Scott Fitzgerald",
            isbn="9780743273565",
            page_count=180,
        )

        assert str(book) == "The Great Gatsby by F. Scott Fitzgerald"

    def test_is_available_true(self):
        """Test is_available returns True when copies available."""
        book = Book.objects.create(
            title="Test Book",
            author="Test Author",
            isbn="1234567890123",
            page_count=100,
            available_copies=1,
            total_copies=1,
        )

        assert book.is_available is True

    def test_is_available_false(self):
        """Test is_available returns False when no copies available."""
        book = Book.objects.create(
            title="Test Book",
            author="Test Author",
            isbn="1234567890123",
            page_count=100,
            available_copies=0,
            total_copies=1,
        )

        assert book.is_available is False

    def test_isbn_unique(self):
        """Test that ISBN must be unique."""
        Book.objects.create(
            title="Book 1", author="Author 1", isbn="1234567890123", page_count=100
        )

        with pytest.raises(Exception):
            Book.objects.create(
                title="Book 2", author="Author 2", isbn="1234567890123", page_count=200
            )

    def test_default_copies(self):
        """Test default values for copies fields."""
        book = Book.objects.create(
            title="Test Book",
            author="Test Author",
            isbn="1234567890123",
            page_count=100,
        )

        assert book.available_copies == 1
        assert book.total_copies == 1
