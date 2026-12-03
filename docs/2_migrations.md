For database migrations in FastAPI, the recommended tool is Alembic, which works with SQLAlchemy.

Alembic helps you:
- Create database tables.
- Add or remove columns.
- Modify existing columns.
- Track database schema changes.
- Roll back migrations.
- Keep development, staging, and production databases in sync.


1. Install dependencies
pip install fastapi sqlalchemy alembic psycopg2-binary

2. Initialize Alembic
From your FastAPI project root:
alembic init migrations

This creates:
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

3. Configure database connection
In alembic.ini:
sqlalchemy.url = postgresql://postgres:password@localhost/mydb

4. Connect your SQLAlchemy models
Suppose you have app/database.py:
And app/models.py:

In migrations/env.py, import your models and set:
from app.database import Base
from app import models

target_metadata = Base.metadata

5. Generate your first migration
alembic revision --autogenerate -m "create users table"

This generates a migration file inside:
migrations/versions/

6. Apply migration
alembic upgrade head


# 1. Update SQLAlchemy models

# 2. Generate migration
alembic revision --autogenerate -m "add new changes"

# 3. Apply migration
alembic upgrade head