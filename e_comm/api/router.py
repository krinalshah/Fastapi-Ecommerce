from e_comm.api.endpoints.category import router as category_router
from fastapi import APIRouter

from e_comm.api.endpoints import auth

router = APIRouter()

router.include_router(
    category_router,
    prefix="/categories",
    tags=["Categories"]
)
router.include_router(auth.router)