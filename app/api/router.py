from fastapi import APIRouter
from app.api.endpoints import metering_data, chatbot, bedrock

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(metering_data.router)
api_router.include_router(chatbot.router)
api_router.include_router(bedrock.router)
