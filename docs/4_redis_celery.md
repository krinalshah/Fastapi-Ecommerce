# Fastapi Redis - Celery Worker - Background jobs Documentation.

## Architecture Diagram
![alt text](mermaid-diagram.png)

We'll configure:
- FastAPI – your existing backend.
- Redis – message broker and task result backend.
- Celery – background task processing.
- Celery Worker – executes background jobs independently of FastAPI.

## Components

- FastAPI
- Redis
- Celery Worker
- Database
- Celery Beat Scheduler


# How to Use:

1. Install Python dependencies
Activate your existing virtual environment.
pip install "celery[redis]" redis

Add these to requirements.txt:
celery[redis]
redis


2. Create tasks dir:

│   ├── tasks/
│   │   ├── __init__.py
│   │   └── catalog_tasks.py


3. Configure Redis in .env
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1

We use separate Redis databases:
Redis DB	Purpose
0	Celery task queue
1	Celery task results

4. Create Celery configuration
File: e_comm/core/celery_app.py




# Memurai
- Memurai, which is Redis-compatible and runs natively on Windows as a Windows service.

Celery run = python -m celery -A e_comm.celery_app:celery_app worker --pool=solo --loglevel=info

# if not found memurai in vs code then use below command:
set PATH=%PATH%;C:\Program Files\Memurai
memurai-cli ping         # Result: PONG