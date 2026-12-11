from celery import Celery

celery_app = Celery(
    "fastapi_ecommerce",
    broker="redis://127.0.0.1:6379/0",
    backend="redis://127.0.0.1:6379/1",
    include=["e_comm.tasks"]
)

celery_app.conf.update(
    task_track_started=True,
    result_expires=3600,
    imports=("e_comm.tasks",)
)