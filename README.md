# Task Management REST API

A backend API for task creation, assignment, and status tracking, with JWT-based
authentication and role-based access control (admin / user).

Matches the resume project: **Task Management REST API | Python, FastAPI, PostgreSQL, JWT**

## Tech Stack
- Python 3.14
- FastAPI
- SQLAlchemy ORM
- PostgreSQL
- JWT (python-jose) + Passlib (bcrypt) for auth
- Pydantic v2 for validation
- Tested with Postman (`postman_collection.json` included)

## Features
- User registration and login (JWT access tokens)
- Role-based access control: `admin` and `user` roles
  - First user to register automatically becomes `admin`
  - Admins can see/manage every task and every user
  - Regular users can only see/manage tasks they created or were assigned
- Full CRUD on tasks: create, list (with status/priority filters), get by id, update, delete
- Modular routing: `auth`, `tasks`, and `users` are separate routers included in `main.py`

## Project Structure
```
task_management_api/
├── app/
│   ├── main.py            # FastAPI app + router registration
│   ├── database.py         # SQLAlchemy engine/session setup
│   ├── models.py            # User and Task ORM models
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── auth.py               # Password hashing, JWT create/verify, auth dependencies
│   └── routers/
│       ├── auth.py           # /auth/register, /auth/login
│       ├── tasks.py          # /tasks CRUD
│       └── users.py          # /users/me, admin-only user management
├── requirements.txt
├── .env.example
└── postman_collection.json
```

## Setup (Windows + PostgreSQL 18 + VS Code)

### 1. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Create the database
Open pgAdmin (or `psql`) and create a database:
```sql
CREATE DATABASE task_management_db;
```

### 4. Configure environment variables
Copy `.env.example` to `.env` and update it:
```
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/task_management_db
SECRET_KEY=some-long-random-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### 5. Run the app
```bash
uvicorn app.main:app --reload
```
Tables are created automatically on startup (via `Base.metadata.create_all`).

### 6. Open the interactive docs
Visit **http://127.0.0.1:8000/docs** — you can register, log in (Authorize button),
and try every endpoint directly from Swagger UI.

## Testing with Postman
Import `postman_collection.json` into Postman. Flow:
1. **Register User** → creates your account (first user becomes admin)
2. **Login** → copy the `access_token` from the response into the `token` collection variable
3. Use **Create Task**, **List My Tasks**, **Update Task**, **Delete Task**, etc. — the
   Authorization header is already wired to `{{token}}`

## Example API Flow
```
POST /auth/register   -> create account
POST /auth/login      -> get JWT access token
GET  /users/me        -> view your profile
POST /tasks/          -> create a task
GET  /tasks/          -> list your tasks (admins see all tasks)
PUT  /tasks/{id}      -> update status/priority/etc.
DELETE /tasks/{id}    -> delete a task (owner or admin only)
GET  /users/          -> admin-only: list all users
PATCH /users/{id}/role -> admin-only: promote/demote a user
```

## Notes
- Passwords are hashed with bcrypt before being stored — never stored in plain text.
- Tokens are short-lived (default 60 minutes) and signed with `SECRET_KEY`.
- This project intentionally skips Docker/Alembic to keep it lightweight; the
  Job Application Tracker API project covers those instead.
