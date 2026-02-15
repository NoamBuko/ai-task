from fastapi import APIRouter

from api.search import router as search_router
from api.purchase import router as purchase_router
from api.cart import router as cart_router
from api.events import router as events_router

api_router = APIRouter()
api_router.include_router(search_router)
api_router.include_router(purchase_router)
api_router.include_router(cart_router)
api_router.include_router(events_router)
