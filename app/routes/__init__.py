from fastapi import APIRouter

from app.routes.hotels import router as hotels_router
from app.routes.uploads import router as uploads_router
from app.routes.data import router as data_router
from app.routes.simulation import router as simulation_router
from app.routes.export import router as export_router

api_router = APIRouter()
api_router.include_router(hotels_router)
api_router.include_router(uploads_router)
api_router.include_router(data_router)
api_router.include_router(simulation_router)
api_router.include_router(export_router)
