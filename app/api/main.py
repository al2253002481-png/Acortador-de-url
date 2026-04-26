from fastapi.routing import APIRouter
from app.api.enpoints.urls import router as urls
from app.api.enpoints.usuarios import router as usuarios
#se incluye todos los endpoints disponibles del proyecto 
api_router = APIRouter()
api_router.include_router(router=urls, tags=["URLs"], prefix="/urls")
api_router.include_router(router=usuarios, tags=["usuarios"], prefix="/usuarios")