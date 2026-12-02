
from fastapi import FastAPI

from api.router import router
from database.session import Base, engine

from models.models import Role, User, Category

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product Management API")

app.include_router(router)


@app.get("/")
def home():
    return {"message": "Product Management API is running"}
