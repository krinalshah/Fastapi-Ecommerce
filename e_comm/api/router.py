from api.endpoints.category import router as category_router
from fastapi import APIRouter

router = APIRouter()

router.include_router(
    category_router,
    prefix="/categories",
    tags=["Categories"]
)