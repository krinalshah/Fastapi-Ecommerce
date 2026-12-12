from fastapi import FastAPI
from fastapi import APIRouter
import httpx


app = FastAPI()

router = APIRouter()

@router.get("/data")
async def get_users():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://jsonplaceholder.typicode.com/photos/"
        )

    return response.json()


@router.get("/data/2")
def get_users_2():
    response = httpx.get(
        "https://jsonplaceholder.typicode.com/photos/"
    )

    return response.json()