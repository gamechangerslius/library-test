"""
Integration tests for the Library Management API.

These tests verify the main functionalities of the API
by testing complete user flows.
"""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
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


@pytest.mark.django_db
class TestUserRegistrationAndAuthFlow:
    """Test complete user registration and authentication flow."""

    def test_register_login_and_access_protected_resource(
        self, api_client, sample_book
    ):
        """
        Test complete flow:
        1. Register a new user
        2. Login to get JWT tokens
        3. Access a protected resource (borrow a book)
        """
        # Step 1: Register
        register_url = reverse("user-register")
        register_data = {
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "SecurePass123!",
            "password_confirm": "SecurePass123!",
            "first_name": "New",
            "last_name": "User",
        }

        response = api_client.post(register_url, register_data)
        assert response.status_code == status.HTTP_201_CREATED
        assert "user" in response.data

        # Step 2: Login
        login_url = reverse("token_obtain_pair")
        login_data = {"email": "newuser@example.com", "password": "SecurePass123!"}

        response = api_client.post(login_url, login_data)
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

        access_token = response.data["access"]

        # Step 3: Use token to borrow a book
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        borrow_url = reverse("loan-borrow")

        response = api_client.post(borrow_url, {"book_id": sample_book.id})
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["book"]["id"] == sample_book.id

    def test_token_refresh_flow(self, api_client):
        """Test JWT token refresh flow."""
        # Create user
        user = User.objects.create_user(
            email="testuser@example.com", username="testuser", password="testpass123"
        )

        # Login to get tokens
        login_url = reverse("token_obtain_pair")
        response = api_client.post(
            login_url, {"email": "testuser@example.com", "password": "testpass123"}
        )

        assert response.status_code == status.HTTP_200_OK
        refresh_token = response.data["refresh"]

        # Refresh the token
        refresh_url = reverse("token_refresh")
        response = api_client.post(refresh_url, {"refresh": refresh_token})

        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data


@pytest.mark.django_db
class TestBookBorrowingFlow:
    """Test complete book borrowing flow."""

    def test_browse_search_borrow_return_flow(self, api_client):
        """
        Test complete flow:
        1. Browse books (anonymous)
        2. Search for a specific book
        3. Register and login
        4. Borrow the book
        5. View my loans
        6. Return the book
        """
        # Create some books
        book1 = Book.objects.create(
            title="1984",
            author="George Orwell",
            isbn="9780451524935",
            page_count=328,
            available_copies=2,
            total_copies=3,
        )
        Book.objects.create(
            title="Animal Farm",
            author="George Orwell",
            isbn="9780451526342",
            page_count=112,
            available_copies=1,
            total_copies=2,
        )

        # Step 1: Browse books (anonymous)
        books_url = reverse("book-list")
        response = api_client.get(books_url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 2

        # Step 2: Search for a specific book
        response = api_client.get(books_url, {"search": "1984"})
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "1984"

        # Step 3: Register and login
        register_url = reverse("user-register")
        api_client.post(
            register_url,
            {
                "email": "reader@example.com",
                "username": "reader",
                "password": "SecurePass123!",
                "password_confirm": "SecurePass123!",
            },
        )

        login_url = reverse("token_obtain_pair")
        response = api_client.post(
            login_url, {"email": "reader@example.com", "password": "SecurePass123!"}
        )
        access_token = response.data["access"]
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        # Step 4: Borrow the book
        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": book1.id})
        assert response.status_code == status.HTTP_201_CREATED
        loan_id = response.data["id"]

        # Verify book availability decreased
        book1.refresh_from_db()
        assert book1.available_copies == 1

        # Step 5: View my loans
        loans_url = reverse("loan-list")
        response = api_client.get(loans_url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1

        # Step 6: Return the book
        return_url = reverse("loan-return")
        response = api_client.post(return_url, {"loan_id": loan_id})
        assert response.status_code == status.HTTP_200_OK
        assert response.data["is_returned"] is True

        # Verify book availability increased
        book1.refresh_from_db()
        assert book1.available_copies == 2

    def test_cannot_borrow_unavailable_book(self, api_client):
        """Test that users cannot borrow unavailable books."""
        # Create unavailable book
        book = Book.objects.create(
            title="Rare Book",
            author="Some Author",
            isbn="1234567890123",
            page_count=100,
            available_copies=0,
            total_copies=1,
        )

        # Create and authenticate user
        user = User.objects.create_user(
            email="user@example.com", username="user", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        # Try to borrow
        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": book.id})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_cannot_borrow_same_book_twice(self, api_client, sample_book):
        """Test that users cannot borrow the same book twice."""
        user = User.objects.create_user(
            email="user@example.com", username="user", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        # Borrow first time
        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": sample_book.id})
        assert response.status_code == status.HTTP_201_CREATED

        # Try to borrow again
        response = api_client.post(borrow_url, {"book_id": sample_book.id})
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestAdminOperationsFlow:
    """Test admin operations flow."""

    def test_admin_book_management_flow(self, api_client):
        """
        Test admin flow:
        1. Login as admin
        2. Create a book
        3. Update the book
        4. Delete the book
        """
        # Create admin user
        admin = User.objects.create_superuser(
            email="admin@example.com", username="admin", password="adminpass123"
        )

        # Login
        login_url = reverse("token_obtain_pair")
        response = api_client.post(
            login_url, {"email": "admin@example.com", "password": "adminpass123"}
        )
        access_token = response.data["access"]
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        # Create a book
        books_url = reverse("book-list")
        book_data = {
            "title": "New Book",
            "author": "New Author",
            "isbn": "1234567890123",
            "page_count": 200,
            "available_copies": 5,
            "total_copies": 5,
        }
        response = api_client.post(books_url, book_data)
        assert response.status_code == status.HTTP_201_CREATED
        book_id = response.data["id"]

        # Update the book
        book_detail_url = reverse("book-detail", kwargs={"pk": book_id})
        response = api_client.patch(book_detail_url, {"title": "Updated Title"})
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Updated Title"

        # Delete the book
        response = api_client.delete(book_detail_url)
        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify book is deleted
        response = api_client.get(book_detail_url)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_admin_user_management_flow(self, api_client):
        """
        Test admin user management:
        1. Login as admin
        2. List users
        3. Delete a user
        """
        # Create admin and regular user
        admin = User.objects.create_superuser(
            email="admin@example.com", username="admin", password="adminpass123"
        )
        regular_user = User.objects.create_user(
            email="user@example.com", username="user", password="userpass123"
        )

        # Login as admin
        login_url = reverse("token_obtain_pair")
        response = api_client.post(
            login_url, {"email": "admin@example.com", "password": "adminpass123"}
        )
        access_token = response.data["access"]
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        # List users
        users_url = reverse("user-list")
        response = api_client.get(users_url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 2

        # Delete regular user
        user_detail_url = reverse("user-detail", kwargs={"pk": regular_user.pk})
        response = api_client.delete(user_detail_url)
        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify user is deleted
        response = api_client.get(users_url)
        assert response.data["count"] == 1


@pytest.mark.django_db
class TestPaginationAndFiltering:
    """Test pagination and filtering functionality."""

    def test_book_pagination(self, api_client):
        """Test book list pagination."""
        # Create 25 books
        for i in range(25):
            Book.objects.create(
                title=f"Book {i}",
                author=f"Author {i % 5}",
                isbn=f"{1000000000000 + i}",
                page_count=100 + i,
            )

        books_url = reverse("book-list")

        # First page (default 10 items)
        response = api_client.get(books_url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 25
        assert len(response.data["results"]) == 10
        assert response.data["next"] is not None

        # Second page
        response = api_client.get(books_url, {"page": 2})
        assert len(response.data["results"]) == 10

        # Third page
        response = api_client.get(books_url, {"page": 3})
        assert len(response.data["results"]) == 5

    def test_book_filtering_combined(self, api_client):
        """Test combined filtering."""
        Book.objects.create(
            title="Python Programming",
            author="John Doe",
            isbn="1111111111111",
            page_count=300,
            available_copies=2,
            total_copies=2,
        )
        Book.objects.create(
            title="Python Advanced",
            author="John Doe",
            isbn="2222222222222",
            page_count=400,
            available_copies=0,
            total_copies=1,
        )
        Book.objects.create(
            title="Java Programming",
            author="Jane Doe",
            isbn="3333333333333",
            page_count=350,
            available_copies=1,
            total_copies=1,
        )

        books_url = reverse("book-list")

        # Filter by author
        response = api_client.get(books_url, {"author": "John"})
        assert response.data["count"] == 2

        # Filter by availability
        response = api_client.get(books_url, {"available": "true"})
        assert response.data["count"] == 2

        # Search by title
        response = api_client.get(books_url, {"search": "Python"})
        assert response.data["count"] == 2

        # Combined: search + available
        response = api_client.get(books_url, {"search": "Python", "available": "true"})
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "Python Programming"


@pytest.mark.django_db
class TestAuthenticationEdgeCases:
    """Test authentication edge cases and error handling."""

    def test_login_with_invalid_credentials(self, api_client):
        """Test login fails with invalid credentials."""
        User.objects.create_user(
            email="user@example.com", username="user", password="correctpass123"
        )

        login_url = reverse("token_obtain_pair")
        response = api_client.post(
            login_url, {"email": "user@example.com", "password": "wrongpassword"}
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_with_nonexistent_user(self, api_client):
        """Test login fails with non-existent user."""
        login_url = reverse("token_obtain_pair")
        response = api_client.post(
            login_url, {"email": "nonexistent@example.com", "password": "anypassword"}
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_access_protected_resource_without_token(self, api_client):
        """Test accessing protected resource without token fails."""
        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": 1})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_access_protected_resource_with_invalid_token(self, api_client):
        """Test accessing protected resource with invalid token fails."""
        api_client.credentials(HTTP_AUTHORIZATION="Bearer invalid-token-here")
        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": 1})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_refresh_with_invalid_token(self, api_client):
        """Test token refresh with invalid token fails."""
        refresh_url = reverse("token_refresh")
        response = api_client.post(refresh_url, {"refresh": "invalid-refresh-token"})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestRegistrationValidation:
    """Test user registration validation."""

    def test_register_with_duplicate_email(self, api_client):
        """Test registration fails with duplicate email."""
        User.objects.create_user(
            email="existing@example.com", username="existing", password="testpass123"
        )

        register_url = reverse("user-register")
        response = api_client.post(
            register_url,
            {
                "email": "existing@example.com",
                "username": "newuser",
                "password": "SecurePass123!",
                "password_confirm": "SecurePass123!",
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email" in response.data

    def test_register_with_password_mismatch(self, api_client):
        """Test registration fails when passwords don't match."""
        register_url = reverse("user-register")
        response = api_client.post(
            register_url,
            {
                "email": "newuser@example.com",
                "username": "newuser",
                "password": "SecurePass123!",
                "password_confirm": "DifferentPass123!",
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "password_confirm" in response.data

    def test_register_with_weak_password(self, api_client):
        """Test registration fails with weak password."""
        register_url = reverse("user-register")
        response = api_client.post(
            register_url,
            {
                "email": "newuser@example.com",
                "username": "newuser",
                "password": "123",
                "password_confirm": "123",
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "password" in response.data

    def test_register_with_invalid_email(self, api_client):
        """Test registration fails with invalid email format."""
        register_url = reverse("user-register")
        response = api_client.post(
            register_url,
            {
                "email": "not-an-email",
                "username": "newuser",
                "password": "SecurePass123!",
                "password_confirm": "SecurePass123!",
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email" in response.data


@pytest.mark.django_db
class TestPermissionRestrictions:
    """Test permission restrictions for different user roles."""

    def test_regular_user_cannot_create_book(self, api_client):
        """Test regular user cannot create a book."""
        user = User.objects.create_user(
            email="user@example.com", username="user", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        books_url = reverse("book-list")
        response = api_client.post(
            books_url,
            {
                "title": "New Book",
                "author": "Author",
                "isbn": "1234567890123",
                "page_count": 200,
            },
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_regular_user_cannot_delete_book(self, api_client, sample_book):
        """Test regular user cannot delete a book."""
        user = User.objects.create_user(
            email="user@example.com", username="user", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        book_url = reverse("book-detail", kwargs={"pk": sample_book.pk})
        response = api_client.delete(book_url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_regular_user_cannot_list_all_users(self, api_client):
        """Test regular user cannot list all users."""
        user = User.objects.create_user(
            email="user@example.com", username="user", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        users_url = reverse("user-list")
        response = api_client.get(users_url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_regular_user_cannot_delete_other_user(self, api_client):
        """Test regular user cannot delete another user."""
        user1 = User.objects.create_user(
            email="user1@example.com", username="user1", password="testpass123"
        )
        user2 = User.objects.create_user(
            email="user2@example.com", username="user2", password="testpass123"
        )
        api_client.force_authenticate(user=user1)

        user_url = reverse("user-detail", kwargs={"pk": user2.pk})
        response = api_client.delete(user_url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_anonymous_user_cannot_borrow(self, api_client, sample_book):
        """Test anonymous user cannot borrow a book."""
        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": sample_book.id})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_anonymous_can_view_books(self, api_client, sample_book):
        """Test anonymous user can view books."""
        books_url = reverse("book-list")
        response = api_client.get(books_url)

        assert response.status_code == status.HTTP_200_OK

        book_url = reverse("book-detail", kwargs={"pk": sample_book.pk})
        response = api_client.get(book_url)

        assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
class TestLoanEdgeCases:
    """Test loan edge cases and error handling."""

    def test_borrow_nonexistent_book(self, api_client):
        """Test borrowing a non-existent book fails."""
        user = User.objects.create_user(
            email="user@example.com", username="user", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": 99999})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_return_nonexistent_loan(self, api_client):
        """Test returning a non-existent loan fails."""
        user = User.objects.create_user(
            email="user@example.com", username="user", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        return_url = reverse("loan-return")
        response = api_client.post(return_url, {"loan_id": 99999})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_return_other_users_loan(self, api_client, sample_book):
        """Test returning another user's loan fails."""
        user1 = User.objects.create_user(
            email="user1@example.com", username="user1", password="testpass123"
        )
        user2 = User.objects.create_user(
            email="user2@example.com", username="user2", password="testpass123"
        )

        # User1 borrows the book
        api_client.force_authenticate(user=user1)
        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": sample_book.id})
        loan_id = response.data["id"]

        # User2 tries to return it
        api_client.force_authenticate(user=user2)
        return_url = reverse("loan-return")
        response = api_client.post(return_url, {"loan_id": loan_id})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_return_already_returned_loan(self, api_client, sample_book):
        """Test returning an already returned loan fails."""
        user = User.objects.create_user(
            email="user@example.com", username="user", password="testpass123"
        )
        api_client.force_authenticate(user=user)

        # Borrow
        borrow_url = reverse("loan-borrow")
        response = api_client.post(borrow_url, {"book_id": sample_book.id})
        loan_id = response.data["id"]

        # Return first time
        return_url = reverse("loan-return")
        response = api_client.post(return_url, {"loan_id": loan_id})
        assert response.status_code == status.HTTP_200_OK

        # Try to return again
        response = api_client.post(return_url, {"loan_id": loan_id})
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_user_sees_only_own_loans(self, api_client, sample_book):
        """Test user only sees their own loans."""
        user1 = User.objects.create_user(
            email="user1@example.com", username="user1", password="testpass123"
        )
        user2 = User.objects.create_user(
            email="user2@example.com", username="user2", password="testpass123"
        )

        # User1 borrows a book
        api_client.force_authenticate(user=user1)
        borrow_url = reverse("loan-borrow")
        api_client.post(borrow_url, {"book_id": sample_book.id})

        # User2 checks their loans
        api_client.force_authenticate(user=user2)
        loans_url = reverse("loan-list")
        response = api_client.get(loans_url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 0


@pytest.mark.django_db
class TestMultipleUsersBorrowingFlow:
    """Test scenarios with multiple users borrowing books."""

    def test_multiple_users_borrow_same_book(self, api_client):
        """Test multiple users can borrow copies of the same book."""
        book = Book.objects.create(
            title="Popular Book",
            author="Famous Author",
            isbn="1234567890123",
            page_count=300,
            available_copies=3,
            total_copies=3,
        )

        users = []
        for i in range(3):
            user = User.objects.create_user(
                email=f"user{i}@example.com",
                username=f"user{i}",
                password="testpass123",
            )
            users.append(user)

        borrow_url = reverse("loan-borrow")

        # All 3 users borrow the book
        for user in users:
            api_client.force_authenticate(user=user)
            response = api_client.post(borrow_url, {"book_id": book.id})
            assert response.status_code == status.HTTP_201_CREATED

        # Verify no copies left
        book.refresh_from_db()
        assert book.available_copies == 0

        # Fourth user cannot borrow
        user4 = User.objects.create_user(
            email="user4@example.com", username="user4", password="testpass123"
        )
        api_client.force_authenticate(user=user4)
        response = api_client.post(borrow_url, {"book_id": book.id})
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_book_becomes_available_after_return(self, api_client):
        """Test book becomes available after being returned."""
        book = Book.objects.create(
            title="Single Copy Book",
            author="Author",
            isbn="1234567890123",
            page_count=200,
            available_copies=1,
            total_copies=1,
        )

        user1 = User.objects.create_user(
            email="user1@example.com", username="user1", password="testpass123"
        )
        user2 = User.objects.create_user(
            email="user2@example.com", username="user2", password="testpass123"
        )

        borrow_url = reverse("loan-borrow")

        # User1 borrows the book
        api_client.force_authenticate(user=user1)
        response = api_client.post(borrow_url, {"book_id": book.id})
        loan_id = response.data["id"]

        # User2 cannot borrow
        api_client.force_authenticate(user=user2)
        response = api_client.post(borrow_url, {"book_id": book.id})
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        # User1 returns the book
        api_client.force_authenticate(user=user1)
        return_url = reverse("loan-return")
        api_client.post(return_url, {"loan_id": loan_id})

        # Now User2 can borrow
        api_client.force_authenticate(user=user2)
        response = api_client.post(borrow_url, {"book_id": book.id})
        assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
class TestBookOrdering:
    """Test book ordering functionality."""

    def test_order_books_by_title(self, api_client):
        """Test ordering books by title."""
        Book.objects.create(
            title="Zebra", author="A", isbn="1111111111111", page_count=100
        )
        Book.objects.create(
            title="Apple", author="B", isbn="2222222222222", page_count=100
        )
        Book.objects.create(
            title="Mango", author="C", isbn="3333333333333", page_count=100
        )

        books_url = reverse("book-list")

        # Ascending order
        response = api_client.get(books_url, {"ordering": "title"})
        titles = [book["title"] for book in response.data["results"]]
        assert titles == ["Apple", "Mango", "Zebra"]

        # Descending order
        response = api_client.get(books_url, {"ordering": "-title"})
        titles = [book["title"] for book in response.data["results"]]
        assert titles == ["Zebra", "Mango", "Apple"]

    def test_order_books_by_author(self, api_client):
        """Test ordering books by author."""
        Book.objects.create(
            title="Book1", author="Zack", isbn="1111111111111", page_count=100
        )
        Book.objects.create(
            title="Book2", author="Alice", isbn="2222222222222", page_count=100
        )
        Book.objects.create(
            title="Book3", author="Mike", isbn="3333333333333", page_count=100
        )

        books_url = reverse("book-list")

        response = api_client.get(books_url, {"ordering": "author"})
        authors = [book["author"] for book in response.data["results"]]
        assert authors == ["Alice", "Mike", "Zack"]


@pytest.mark.django_db
class TestBookDetailOperations:
    """Test book detail view operations."""

    def test_get_book_detail(self, api_client, sample_book):
        """Test getting book details."""
        book_url = reverse("book-detail", kwargs={"pk": sample_book.pk})
        response = api_client.get(book_url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == sample_book.title
        assert response.data["author"] == sample_book.author
        assert response.data["isbn"] == sample_book.isbn
        assert response.data["is_available"] is True

    def test_get_nonexistent_book(self, api_client):
        """Test getting non-existent book returns 404."""
        book_url = reverse("book-detail", kwargs={"pk": 99999})
        response = api_client.get(book_url)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_admin_partial_update_book(self, api_client, sample_book):
        """Test admin can partially update a book."""
        admin = User.objects.create_superuser(
            email="admin@example.com", username="admin", password="adminpass123"
        )
        api_client.force_authenticate(user=admin)

        book_url = reverse("book-detail", kwargs={"pk": sample_book.pk})
        response = api_client.patch(
            book_url, {"available_copies": 10, "total_copies": 15}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["available_copies"] == 10
        assert response.data["total_copies"] == 15
        # Other fields unchanged
        assert response.data["title"] == sample_book.title


@pytest.mark.django_db
class TestISBNValidation:
    """Test ISBN validation in book creation."""

    def test_create_book_with_invalid_isbn_length(self, api_client):
        """Test book creation fails with invalid ISBN length."""
        admin = User.objects.create_superuser(
            email="admin@example.com", username="admin", password="adminpass123"
        )
        api_client.force_authenticate(user=admin)

        books_url = reverse("book-list")
        response = api_client.post(
            books_url,
            {
                "title": "New Book",
                "author": "Author",
                "isbn": "123",  # Too short
                "page_count": 200,
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "isbn" in response.data

    def test_create_book_with_duplicate_isbn(self, api_client, sample_book):
        """Test book creation fails with duplicate ISBN."""
        admin = User.objects.create_superuser(
            email="admin@example.com", username="admin", password="adminpass123"
        )
        api_client.force_authenticate(user=admin)

        books_url = reverse("book-list")
        response = api_client.post(
            books_url,
            {
                "title": "Another Book",
                "author": "Another Author",
                "isbn": sample_book.isbn,  # Duplicate
                "page_count": 200,
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "isbn" in response.data
