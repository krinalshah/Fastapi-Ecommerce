# pydantic model class
from_attributes = True ''' is a Pydantic configuration option that allows a Pydantic model to read data directly from an object's attributes instead of requiring a dictionary.'''

# Development
- Authentication
- Crud Operations
- Migrations
- API Query Parameters: [Pagination, Sorting, Searching, Filtering]

# Redis/Celery
- Redis – Message broker and temporary task/result storage.
- Celery – Runs background jobs independently of FastAPI.
- Celery Beat – Scheduler for recurring jobs.
- SQLAlchemy – Database operations for bulk inserting categories and products.

For example:
- Admin uploads 50,000 products.
- FastAPI receives the request.
- FastAPI sends a task to Redis.
- Celery worker processes products in batches of 1,000.
- Database receives bulk insert operations.
- FastAPI can return a task ID immediately.
- Admin can check task progress.
