# Book Review App

A Django REST Framework API for managing books, authors, genres, and user reviews. It includes email OTP verification, password recovery, profile management, JWT-based authentication, and review ratings from 1 to 5.

## Features

- User registration and email OTP verification
- Login, refresh, logout, and password management
- Custom user model with email-based authentication
- Author, genre, and book CRUD operations
- Book search and ordering
- Paginated book listings
- Review creation, editing, deletion, and listing
- One review per user for each book
- Book average ratings and review counts
- Admin-only author and genre management

## Tech Stack

- Python
- Django 5.2
- Django REST Framework
- Simple JWT
- django-filter
- PostgreSQL
- Pillow
- python-decouple

## Project Structure

```text
book_review_app/
|-- backend/
|   |-- accounts/       # Registration, login, profiles, OTP, and passwords
|   |-- books/          # Authors, genres, and books
|   |-- review/         # Book reviews
|   |-- common/         # Shared pagination and utilities
|   |-- config/         # Django project settings and root URLs
|   |-- templates/      # OTP and password email templates
|   `-- manage.py
|-- .env
|-- .env.example
`-- README.md
```

## Prerequisites

- Python 3.10 or newer
- PostgreSQL
- A virtual environment tool such as `venv`

## Installation

1. Clone the repository and enter the project directory:

   ```bash
   cd book_review_app
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   Windows Command Prompt:

   ```bat
   .venv\Scripts\activate.bat
   ```

3. Install the required packages:

   ```bash
   pip install django djangorestframework djangorestframework-simplejwt django-filter psycopg[binary] pillow python-decouple
   ```

4. Create a PostgreSQL database and configure `.env` in the project root:

   ```env
   DATABASE_NAME=book_review_db
   DATABASE_USER=postgres
   DATABASE_PASSWORD=your_database_password
   DATABASE_HOST=localhost
   DATABASE_PORT=5432
   ```

5. Apply migrations:

   ```bash
   cd backend
   python manage.py migrate
   ```

6. Create an administrator account:

   ```bash
   python manage.py createsuperuser
   ```

7. Start the development server:

   ```bash
   python manage.py runserver
   ```

The API is available at `http://127.0.0.1:8000/`, and the Django admin is available at `http://127.0.0.1:8000/admin/`.

## Authentication

Login and refresh responses use HTTP-only cookies:

- `access`: access token
- `refresh`: refresh token

Registration requires email verification through an OTP. The development configuration uses Django's console email backend, so verification and password-reset emails appear in the server terminal.

## API Endpoints

All API routes use the `/api/` prefix.

### Accounts

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `POST` | `/api/register/` | Public | Register a user |
| `POST` | `/api/verify_otp/` | Public | Verify a registration OTP |
| `POST` | `/api/login/` | Public | Log in and set access/refresh cookies |
| `POST` | `/api/refresh_token/` | Cookie | Refresh the access token |
| `POST` | `/api/logout/` | Authenticated | Blacklist the refresh token and clear cookies |
| `GET` | `/api/profile/` | Authenticated | Retrieve the current user's profile |
| `GET` | `/api/all_users/` | Admin | Retrieve all users |
| `POST` | `/api/change_password/` | Authenticated | Change the current user's password |
| `POST` | `/api/forgot_password/` | Public | Request a password-reset OTP |
| `POST` | `/api/reset_password/` | Public | Reset a password with an OTP |

### Authors

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/author_create_list/` | Public | List authors |
| `POST` | `/api/author_create_list/` | Admin | Create an author |
| `GET` | `/api/author_delete_update/<id>/` | Public | Retrieve an author |
| `PATCH` | `/api/author_delete_update/<id>/` | Admin | Update an author |
| `DELETE` | `/api/author_delete_update/<id>/` | Admin | Delete an author |

### Genres

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/genre_create_list/` | Public | List genres |
| `POST` | `/api/genre_create_list/` | Admin | Create a genre |
| `GET` | `/api/genre_delete_update/<id>/` | Public | Retrieve a genre |
| `PATCH` | `/api/genre_delete_update/<id>/` | Admin | Update a genre |
| `DELETE` | `/api/genre_delete_update/<id>/` | Admin | Delete a genre |

### Books

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/book_create_list/` | Public | List paginated books |
| `POST` | `/api/book_create_list/` | Authenticated | Create a book |
| `PATCH` | `/api/book_delete_update/<id>/` | Authenticated | Update a book |
| `DELETE` | `/api/book_delete_update/<id>/` | Admin | Delete a book |

Book listings support:

```text
GET /api/book_create_list/?search=harry
GET /api/book_create_list/?ordering=title
GET /api/book_create_list/?ordering=author__name
GET /api/book_create_list/?ordering=genre__name
GET /api/book_create_list/?ordering=publication_date
GET /api/book_create_list/?page=2
```

Supported search fields include title, description, author name, and genre name.

### Reviews

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/book/<book_id>/review/` | Public | List reviews for a book |
| `POST` | `/api/book/<book_id>/review/` | Authenticated | Create a review |
| `GET` | `/api/review/<id>/` | Authenticated | Retrieve a review |
| `PATCH` | `/api/review/<id>/` | Authenticated | Update a review |
| `DELETE` | `/api/review/<id>/` | Authenticated | Delete a review |
| `GET` | `/api/list_review/` | Authenticated | List the current user's reviews |

Ratings must be between 1 and 5. A user can submit only one review per book.

## Testing

Run the Django test suite from the `backend` directory:

```bash
python manage.py test
```

## Common Commands

```bash
# Create migration files
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Start the development server
python manage.py runserver

# Open the Django shell
python manage.py shell
```