from fastapi import APIRouter

from app.api.routes.ebay import router as ebay_router
from app.api.routes.health import router as health_router
from app.api.routes.llm import router as llm_router
from app.api.routes.notifications import router as notifications_router
from app.api.routes.scheduler import router as scheduler_router
from app.api.routes.watchlist import router as watchlist_router


api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(watchlist_router)
api_router.include_router(ebay_router)
api_router.include_router(notifications_router)
api_router.include_router(scheduler_router)
api_router.include_router(llm_router)
