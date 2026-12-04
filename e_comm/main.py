
from fastapi import FastAPI

from e_comm.api.router import router
from e_comm.database.session import Base, engine

from e_comm.models.models import Role, User, Category

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product Management API")

app.include_router(router)


@app.get("/")
def home():
    return {"message": "Product Management API is running"}
