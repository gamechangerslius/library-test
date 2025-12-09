"""
Management command to generate fake data for the Library Management System.

Usage:
    python manage.py generate_fake_data
    python manage.py generate_fake_data --users 20 --books 100 --loans 50
    python manage.py generate_fake_data --clear  # Clear existing data first
"""

import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.books.models import Book
from apps.loans.models import Loan

User = get_user_model()

# Sample data for generating books
BOOK_TITLES = [
    "The Great Gatsby",
    "To Kill a Mockingbird",
    "1984",
    "Pride and Prejudice",
    "The Catcher in the Rye",
    "The Lord of the Rings",
    "Harry Potter and the Sorcerer's Stone",
    "The Hobbit",
    "Fahrenheit 451",
    "Jane Eyre",
    "Brave New World",
    "The Odyssey",
    "Crime and Punishment",
    "The Brothers Karamazov",
    "War and Peace",
    "Anna Karenina",
    "Don Quixote",
    "One Hundred Years of Solitude",
    "The Divine Comedy",
    "Hamlet",
    "Moby Dick",
    "Great Expectations",
    "Wuthering Heights",
    "The Iliad",
    "Les Misérables",
    "The Count of Monte Cristo",
    "A Tale of Two Cities",
    "The Picture of Dorian Gray",
    "Dracula",
    "Frankenstein",
    "The Scarlet Letter",
    "The Adventures of Huckleberry Finn",
    "Oliver Twist",
    "David Copperfield",
    "The Grapes of Wrath",
    "Of Mice and Men",
    "East of Eden",
    "Catch-22",
    "Slaughterhouse-Five",
    "The Sun Also Rises",
    "For Whom the Bell Tolls",
    "A Farewell to Arms",
    "The Old Man and the Sea",
    "On the Road",
    "The Bell Jar",
    "Beloved",
    "The Color Purple",
    "Invisible Man",
    "Native Son",
    "Their Eyes Were Watching God",
    "The Alchemist",
    "Life of Pi",
    "The Kite Runner",
    "A Thousand Splendid Suns",
    "The Book Thief",
    "The Hunger Games",
    "The Fault in Our Stars",
    "Gone Girl",
    "The Girl with the Dragon Tattoo",
    "The Da Vinci Code",
    "Angels & Demons",
    "Inferno",
    "The Shining",
    "It",
    "Carrie",
    "Misery",
    "Pet Sematary",
    "The Stand",
    "Salem's Lot",
    "Jurassic Park",
    "The Andromeda Strain",
    "Timeline",
    "Sphere",
    "Dune",
    "Foundation",
    "Ender's Game",
    "Neuromancer",
    "Snow Crash",
    "The Hitchhiker's Guide to the Galaxy",
    "2001: A Space Odyssey",
    "Brave New World",
    "The Time Machine",
    "The War of the Worlds",
    "Twenty Thousand Leagues Under the Sea",
    "Journey to the Center of the Earth",
    "Around the World in Eighty Days",
    "The Invisible Man",
]

AUTHORS = [
    "F. Scott Fitzgerald",
    "Harper Lee",
    "George Orwell",
    "Jane Austen",
    "J.D. Salinger",
    "J.R.R. Tolkien",
    "J.K. Rowling",
    "Ray Bradbury",
    "Charlotte Brontë",
    "Aldous Huxley",
    "Homer",
    "Fyodor Dostoevsky",
    "Leo Tolstoy",
    "Miguel de Cervantes",
    "Gabriel García Márquez",
    "Dante Alighieri",
    "William Shakespeare",
    "Herman Melville",
    "Charles Dickens",
    "Emily Brontë",
    "Victor Hugo",
    "Alexandre Dumas",
    "Oscar Wilde",
    "Bram Stoker",
    "Mary Shelley",
    "Nathaniel Hawthorne",
    "Mark Twain",
    "John Steinbeck",
    "Joseph Heller",
    "Kurt Vonnegut",
    "Ernest Hemingway",
    "Jack Kerouac",
    "Sylvia Plath",
    "Toni Morrison",
    "Alice Walker",
    "Ralph Ellison",
    "Richard Wright",
    "Zora Neale Hurston",
    "Paulo Coelho",
    "Yann Martel",
    "Khaled Hosseini",
    "Markus Zusak",
    "Suzanne Collins",
    "John Green",
    "Gillian Flynn",
    "Stieg Larsson",
    "Dan Brown",
    "Stephen King",
    "Michael Crichton",
    "Frank Herbert",
    "Isaac Asimov",
    "Orson Scott Card",
    "William Gibson",
    "Neal Stephenson",
    "Douglas Adams",
    "Arthur C. Clarke",
    "H.G. Wells",
    "Jules Verne",
]

FIRST_NAMES = [
    "James",
    "Mary",
    "John",
    "Patricia",
    "Robert",
    "Jennifer",
    "Michael",
    "Linda",
    "William",
    "Elizabeth",
    "David",
    "Barbara",
    "Richard",
    "Susan",
    "Joseph",
    "Jessica",
    "Thomas",
    "Sarah",
    "Charles",
    "Karen",
    "Christopher",
    "Nancy",
    "Daniel",
    "Lisa",
    "Matthew",
    "Betty",
    "Anthony",
    "Margaret",
    "Mark",
    "Sandra",
    "Donald",
    "Ashley",
    "Steven",
    "Kimberly",
    "Paul",
    "Emily",
    "Andrew",
    "Donna",
    "Joshua",
    "Michelle",
    "Kenneth",
    "Dorothy",
    "Kevin",
    "Carol",
    "Brian",
    "Amanda",
    "George",
    "Melissa",
    "Edward",
    "Deborah",
]

LAST_NAMES = [
    "Smith",
    "Johnson",
    "Williams",
    "Brown",
    "Jones",
    "Garcia",
    "Miller",
    "Davis",
    "Rodriguez",
    "Martinez",
    "Hernandez",
    "Lopez",
    "Gonzalez",
    "Wilson",
    "Anderson",
    "Thomas",
    "Taylor",
    "Moore",
    "Jackson",
    "Martin",
    "Lee",
    "Perez",
    "Thompson",
    "White",
    "Harris",
    "Sanchez",
    "Clark",
    "Ramirez",
    "Lewis",
    "Robinson",
    "Walker",
    "Young",
    "Allen",
    "King",
    "Wright",
    "Scott",
    "Torres",
    "Nguyen",
    "Hill",
    "Flores",
    "Green",
    "Adams",
    "Nelson",
    "Baker",
    "Hall",
    "Rivera",
    "Campbell",
    "Mitchell",
    "Carter",
]


class Command(BaseCommand):
    help = "Generate fake data for the Library Management System"

    def add_arguments(self, parser):
        parser.add_argument(
            "--users",
            type=int,
            default=10,
            help="Number of users to create (default: 10)",
        )
        parser.add_argument(
            "--books",
            type=int,
            default=50,
            help="Number of books to create (default: 50)",
        )
        parser.add_argument(
            "--loans",
            type=int,
            default=20,
            help="Number of loans to create (default: 20)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing data before generating new data",
        )

    def handle(self, *args, **options):
        num_users = options["users"]
        num_books = options["books"]
        num_loans = options["loans"]
        clear = options["clear"]

        if clear:
            self.stdout.write("Clearing existing data...")
            Loan.objects.all().delete()
            Book.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS("Existing data cleared."))

        # Generate users
        self.stdout.write(f"Creating {num_users} users...")
        users = self._create_users(num_users)
        self.stdout.write(self.style.SUCCESS(f"Created {len(users)} users."))

        # Generate books
        self.stdout.write(f"Creating {num_books} books...")
        books = self._create_books(num_books)
        self.stdout.write(self.style.SUCCESS(f"Created {len(books)} books."))

        # Generate loans
        self.stdout.write(f"Creating {num_loans} loans...")
        loans = self._create_loans(num_loans, users, books)
        self.stdout.write(self.style.SUCCESS(f"Created {len(loans)} loans."))

        self.stdout.write(self.style.SUCCESS("\nFake data generation complete!"))
        self.stdout.write(f"  - Users: {len(users)}")
        self.stdout.write(f"  - Books: {len(books)}")
        self.stdout.write(f"  - Loans: {len(loans)}")

    def _create_users(self, count):
        """Create fake users."""
        users = []
        existing_emails = set(User.objects.values_list("email", flat=True))

        for i in range(count):
            first_name = random.choice(FIRST_NAMES)
            last_name = random.choice(LAST_NAMES)

            # Generate unique email
            base_email = f"{first_name.lower()}.{last_name.lower()}"
            email = f"{base_email}@example.com"
            counter = 1
            while email in existing_emails:
                email = f"{base_email}{counter}@example.com"
                counter += 1
            existing_emails.add(email)

            username = email.split("@")[0].replace(".", "_")

            user = User.objects.create_user(
                email=email,
                username=username,
                password="testpass123",
                first_name=first_name,
                last_name=last_name,
            )
            users.append(user)

        return users

    def _create_books(self, count):
        """Create fake books."""
        books = []
        existing_isbns = set(Book.objects.values_list("isbn", flat=True))
        used_titles = set()

        for i in range(count):
            # Generate unique title (with suffix if needed)
            base_title = random.choice(BOOK_TITLES)
            title = base_title
            counter = 2
            while title in used_titles:
                title = f"{base_title} (Edition {counter})"
                counter += 1
            used_titles.add(title)

            # Generate unique ISBN
            while True:
                isbn = "".join([str(random.randint(0, 9)) for _ in range(13)])
                if isbn not in existing_isbns:
                    existing_isbns.add(isbn)
                    break

            total_copies = random.randint(1, 10)
            available_copies = random.randint(0, total_copies)

            book = Book.objects.create(
                title=title,
                author=random.choice(AUTHORS),
                isbn=isbn,
                page_count=random.randint(100, 1000),
                total_copies=total_copies,
                available_copies=available_copies,
            )
            books.append(book)

        return books

    def _create_loans(self, count, users, books):
        """Create fake loans."""
        if not users or not books:
            self.stdout.write(
                self.style.WARNING("No users or books available for creating loans.")
            )
            return []

        loans = []
        now = timezone.now()

        for i in range(count):
            user = random.choice(users)
            book = random.choice(books)

            # Random borrowed date in the past 60 days
            days_ago = random.randint(1, 60)
            borrowed_date = now - timedelta(days=days_ago)
            due_date = borrowed_date + timedelta(days=14)

            # 60% chance of being returned
            is_returned = random.random() < 0.6
            returned_date = None
            if is_returned:
                # Returned sometime between borrowed and now
                return_days = random.randint(1, min(days_ago, 20))
                returned_date = borrowed_date + timedelta(days=return_days)

            loan = Loan.objects.create(
                user=user,
                book=book,
                due_date=due_date,
                returned_date=returned_date,
            )
            # Override auto_now_add for borrowed_date
            Loan.objects.filter(pk=loan.pk).update(borrowed_date=borrowed_date)

            loans.append(loan)

        return loans
