
from fastapi import FastAPI

from routers import category
from database.session import Base, engine

from models.models import Role, User, Category

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product Management API")

app.include_router(category.router)


@app.get("/")
def home():
    return {"message": "Product Management API is running"}
