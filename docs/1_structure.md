# FastAPI Project Structure
Note: __init__.py file create in each folder.

```text
my_project/
│
├── app/
│   ├── __init__.py
│   ├── main.py                 # App entry point, creates FastAPI instance
│   │
│   ├── core/                   # App-wide config and utilities
│   │   ├── __init__.py
│   │   ├── config.py           # Settings (pydantic-settings, env vars)
│   │   ├── security.py         # JWT, password hashing
│   │   └── logging.py
│   │
│   ├── api/                    # Route layer
│   │   ├── __init__.py
│   │   ├── deps.py             # Shared dependencies (get_db, get_current_user)
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── router.py       # Combines all v1 routers
│   │       └── endpoints/
│   │           ├── users.py
│   │           ├── auth.py
│   │           └── items.py
│   │
│   ├── models/                 # SQLAlchemy / ORM models
│   │   ├── __init__.py
│   │   ├── base.py
│   │   └── user.py
│   │
│   ├── schemas/                # Pydantic request/response models
│   │   ├── __init__.py
│   │   └── user.py
│   │
│   ├── crud/                   # Database operations (or repositories/)
│   │   ├── __init__.py
│   │   └── user.py
│   │
│   ├── services/               # Business logic
│   │   ├── __init__.py
│   │   └── user_service.py
│   │
│   └── db/
│       ├── __init__.py
│       ├── session.py          # Engine, SessionLocal
│       └── init_db.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── api/
│       └── test_users.py
│
├── alembic/                    # Database migrations
│   └── versions/
│
├── alembic.ini
├── .env
├── .gitignore
├── requirements.txt            # or pyproject.toml
├── Dockerfile
└── README.md
```

## FastAPI Architecture Layers

| Layer | Responsibility |
|---|---|
| **api/** | Receives HTTP requests, calls services, and returns responses. |
| **schemas/** | Pydantic models that validate input and define response structures. |
| **services/** | Contains business logic and application rules (checks, hashing, emails). |
| **crud/** | Handles database operations (Create, Read, Update, Delete). |
| **models/** | SQLAlchemy ORM classes that define database tables. |
| **core/** | Manages application settings, environment variables, security, and utilities. |
| **db/** | Handles database engine and session configuration. |
| **alembic/** | Manages database migrations and keeps the database schema in sync with models. |
| **tests/** | Contains automated tests for API endpoints and application layers. |

## Request Flow

A typical request follows this flow:

```text
Client
  │
  ▼
API Endpoint (api/)
  │
  ▼
Schema Validation (schemas/)
  │
  ▼
Service Layer (services/)
  │
  ▼
CRUD / Repository Layer (crud/)
  │
  ▼
Database Models (models/)
  │
  ▼
Database
```

## Purpose of This Architecture

This layered architecture helps to:

- Maintain clean separation of concerns.
- Keep business logic separate from API endpoints.
- Make database operations reusable.
- Improve code readability and maintainability.
- Simplify unit and integration testing.
- Support future scalability and new features.

**Recommendation:** Keep API endpoints thin, put business rules in the service layer, and keep database queries inside the CRUD/repository layer.

What is back_populates ?
back_populates in SQLAlchemy is used to connect two related models with each other. It creates a two-way relationship between database tables at the Python ORM level.

subcategories = relationship(
    "Subcategory",
    back_populates="category"
)

category = relationship(
    "Category",
    back_populates="subcategories"
)

Notice:
- Category.subcategories points to Subcategory.category.
- Subcategory.category points back to Category.subcategories.

# Important:
Layer     	     Responsibility
=====            ==============
Router    	  |  Handles API requests
Schema	      |  Validates request and response data
Service   	  |  Contains business logic
Repository	  |  Communicates with database
Model	Defines |  database tables