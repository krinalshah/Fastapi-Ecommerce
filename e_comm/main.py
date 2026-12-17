
from fastapi import FastAPI

from e_comm.api.router import router
from e_comm.database.session import Base, engine
from celery.result import AsyncResult
from e_comm.celery_app import celery_app
from e_comm.models.models import Role, User, Category
from e_comm.tasks import generate_and_insertdata
from e_comm.api.endpoints.websocket import lifespan

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product Management API", lifespan=lifespan)

app.include_router(router)


@app.get("/")
def home():
    return {"message": "Product Management API is running"}



from e_comm.tasks import generate_and_insertdata

@app.post("/generate-products")
def generate_products(data: int = 1000):

    task = generate_and_insertdata.delay(data)

    return {
        "message": "Product generation started",
        "task_id": task.id
    }



@app.get("/task-status/{task_id}")
def task_status(task_id: str):


    task = AsyncResult(task_id, app=celery_app)

    return {
        "task_id": task_id,
        "status": task.status,
        "result": str(task.result) if task.ready() else None
    }




