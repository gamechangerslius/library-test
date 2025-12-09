# Library Management System

A REST API-based library management system built with Django and Django REST Framework. Users can browse, search, and borrow books with role-based access control.

## Features

- **User Management**: Registration, authentication (JWT), and admin user management
- **Book Management**: CRUD operations for books with search and filtering
- **Loan Management**: Borrow and return books with automatic availability tracking
- **Admin Panel**: Django admin interface for managing all resources
- **API Documentation**: Auto-generated Swagger/ReDoc documentation

## Tech Stack

- **Backend**: Django 5.1.9, Django REST Framework 3.16.1
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: PostgreSQL
- **Documentation**: drf-yasg (Swagger/OpenAPI)
- **Testing**: pytest, pytest-django, pytest-cov

## User Roles

| Role | Permissions |
|------|-------------|
| Anonymous | Browse and search books |
| Registered User | Browse, search, borrow, and return books |
| Administrator | Full access (manage books, users, and view all loans) |

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register new user |
| POST | `/api/auth/token/` | Obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |

### Users (Admin only)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/auth/users/` | List all users |
| GET | `/api/auth/users/{id}/` | Get user details |
| DELETE | `/api/auth/users/{id}/` | Delete user |

### Books
| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/books/` | List books (with pagination, search, filter) | Public |
| POST | `/api/books/` | Create book | Admin |
| GET | `/api/books/{id}/` | Get book details | Public |
| PUT/PATCH | `/api/books/{id}/` | Update book | Admin |
| DELETE | `/api/books/{id}/` | Delete book | Admin |

### Loans
| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/loans/` | List user's loans | Authenticated |
| POST | `/api/loans/borrow/` | Borrow a book | Authenticated |
| POST | `/api/loans/return/` | Return a book (loan_id in body) | Authenticated |

### Documentation
| Endpoint | Description |
|----------|-------------|
| `/swagger/` | Swagger UI |
| `/redoc/` | ReDoc documentation |
| `/admin/` | Django Admin Panel |

## Installation

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- pip

### Local Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd library-test
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

   Required environment variables:
   ```
    SECRET_KEY=your-secret-key-here
    DEBUG=True
    ALLOWED_HOSTS=localhost,127.0.0.1
    CORS_ALLOWED_ORIGINS=http://localhost

    POSTGRES_DB=library_db
    POSTGRES_USER=postgres
    POSTGRES_PASSWORD=postgres
    POSTGRES_PORT=5432
    POSTGRES_HOST=localhost
   ```

5. **Create PostgreSQL database**
   ```bash
   createdb library_db
   ```

6. **Run migrations**
   ```bash
   python manage.py migrate
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Run the server**
   ```bash
   python manage.py runserver
   ```

   The API will be available at `http://localhost:8000`

## Docker Setup

### Using Docker Compose

1. **Build and start containers**
   ```bash
   docker-compose up --build
   ```
   
   > Migrations run automatically on container startup.

2. **Create superuser** (in another terminal)
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

The API will be available at `http://localhost:8000`

## Heroku Deployment

1. **Install Heroku CLI** and login
   ```bash
   heroku login
   ```

2. **Create Heroku app**
   ```bash
   heroku create your-app-name
   ```

3. **Add PostgreSQL**
   ```bash
   heroku addons:create heroku-postgresql:essential-0
   ```
   > Note: This automatically sets the `DATABASE_URL` environment variable.

4. **Set environment variables**
   ```bash
   heroku config:set SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
   heroku config:set DEBUG=False
   heroku config:set ALLOWED_HOSTS=your-app-name.herokuapp.com
   ```

5. **Deploy**
   ```bash
   git push heroku main
   ```
   > Migrations run automatically via the `release` phase in Procfile.

6. **Create superuser**
   ```bash
   heroku run python manage.py createsuperuser
   ```

7. **Verify deployment**
   ```bash
   heroku open
   ```

## Testing

### Run tests locally
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=apps --cov-report=html
```

### Run specific test file
```bash
pytest apps/books/tests/test_views.py
```

### Run with verbose output
```bash
pytest -v
```

### Run tests with Docker
```bash
# Run all tests in Docker
docker-compose -f docker-compose.test.yml up --build --abort-on-container-exit

# Run and remove containers after tests
docker-compose -f docker-compose.test.yml up --build --abort-on-container-exit; docker-compose -f docker-compose.test.yml down -v
```

## Generate Fake Data

A management command is included to generate fake data for testing and development:

```bash
# Generate default amounts (10 users, 50 books, 20 loans)
python manage.py generate_fake_data

# Generate custom amounts
python manage.py generate_fake_data --users 20 --books 100 --loans 50

# Clear existing data first, then generate new data
python manage.py generate_fake_data --clear

# Combine options
python manage.py generate_fake_data --clear --users 15 --books 75 --loans 30
```

**Generated data:**
- **Users**: Regular users with unique emails (password: `testpass123`)
- **Books**: Books with random titles, authors, ISBNs, and availability
- **Loans**: Mix of active and returned loans with realistic dates

## API Usage Examples

### Register a new user
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!"
  }'
```

### Login (get JWT tokens)
```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### List books (with search)
```bash
curl http://localhost:8000/api/books/?search=python
```

### Borrow a book (authenticated)
```bash
curl -X POST http://localhost:8000/api/loans/borrow/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"book_id": 1}'
```

### Return a book
```bash
curl -X POST http://localhost:8000/api/loans/return/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"loan_id": 1}'
```

## Project Structure

```
library-test/
├── apps/
│   ├── users/          # User authentication and management
│   ├── books/          # Book CRUD and search
│   └── loans/          # Borrowing and returning books
├── config/
│   ├── settings.py     # Django settings
│   ├── urls.py         # URL configuration
│   └── wsgi.py         # WSGI configuration
├── tests/
│   └── test_api_integration.py  # Integration tests
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── Procfile            # Heroku deployment
└── README.md
```

## Security

This application implements security best practices:

- **CSRF Protection**: Enabled by default for session-based requests
- **XSS Protection**: Django templates auto-escape output
- **SQL Injection Protection**: Django ORM uses parameterized queries
- **JWT Authentication**: Secure token-based authentication
- **Password Validation**: Django's built-in password validators

Production settings include:
- HTTPS redirect
- Secure cookies
- HSTS headers
- Content-Type sniffing protection
- Clickjacking protection
