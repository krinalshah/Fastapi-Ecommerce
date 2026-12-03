# Database Migrations in FastAPI Using Alembic

For database migrations in FastAPI, the recommended tool is **Alembic**, which works with SQLAlchemy.

Alembic helps you:

- Create database tables.
- Add or remove columns.
- Modify existing columns.
- Track database schema changes.
- Roll back migrations.
- Keep development, staging, and production databases in sync.

## 1. Install Dependencies

Install the required packages:

```bash
pip install fastapi sqlalchemy alembic psycopg2-binary
```

## 2. Initialize Alembic

Run the following command from your FastAPI project root:

```bash
alembic init migrations
```

This creates the following directory structure:

```text
project/
├── app/
│   ├── main.py
│   ├── database.py
│   └── models.py
├── migrations/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
└── alembic.ini
```

## 3. Configure Database Connection

Open `alembic.ini` and configure your PostgreSQL database connection:

```ini
sqlalchemy.url = postgresql://postgres:password@localhost/mydb
```

Replace the username, password, host, and database name with your actual database credentials.

## 4. Connect SQLAlchemy Models

Suppose you have the following files:

- `app/database.py`
- `app/models.py`

In `migrations/env.py`, import your SQLAlchemy Base and models:

```python
from app.database import Base
from app import models

target_metadata = Base.metadata
```

This allows Alembic to detect changes in your SQLAlchemy models when using autogenerate.

## 5. Generate Your First Migration

Run:

```bash
alembic revision --autogenerate -m "create users table"
```

This generates a migration file inside:

```text
migrations/versions/
```

Review the generated migration before applying it to your database.

## 6. Apply Migration

Run the following command to apply the migration:

```bash
alembic upgrade head
```

This updates your database schema to the latest migration.

## 7. Workflow for Future Database Changes

Whenever you update your SQLAlchemy models, follow these steps:

### Step 1: Update SQLAlchemy Models

Modify your existing models or add new models and columns.

### Step 2: Generate Migration

```bash
alembic revision --autogenerate -m "add new changes"
```

### Step 3: Apply Migration

```bash
alembic upgrade head
```

## 8. Useful Alembic Commands

| Command | Description |
|---|---|
| `alembic init migrations` | Initialize Alembic |
| `alembic revision --autogenerate -m "message"` | Generate migration automatically |
| `alembic upgrade head` | Apply all pending migrations |
| `alembic downgrade -1` | Roll back one migration |
| `alembic current` | Show current database migration |
| `alembic history` | Show migration history |
| `alembic heads` | Show latest migration heads |

## Conclusion

Alembic is a powerful database migration tool for FastAPI applications using SQLAlchemy.

It helps manage database schema changes safely, maintain migration history, and keep database environments synchronized.

**Recommended workflow:**

```text
Update Models
     ↓
Generate Migration
     ↓
Review Migration
     ↓
Apply Migration
     ↓
Database Schema Updated
```