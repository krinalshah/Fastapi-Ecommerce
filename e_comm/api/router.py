from e_comm.api.endpoints.category import router as category_router
from fastapi import APIRouter

from e_comm.api.endpoints import auth
from e_comm.api.endpoints.products import router as product_router
from e_comm.api.endpoints.export import router as export_router
from e_comm.api.endpoints.async_file import router as async_router
from e_comm.api.endpoints.websocket import router as websocket_router

router = APIRouter()

router.include_router(
    category_router,
    prefix="/categories",
    tags=["Categories"]
)
router.include_router(
    product_router,
    prefix="/products",
    tags=["Products"]
)
router.include_router(auth.router)
router.include_router(export_router, tags=["Export"])
router.include_router(websocket_router, tags=["WebSocket"])