import secrets
from fastapi import APIRouter, Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from app.core.config import settings
from app.chat_extraction.router import router as chat_extraction_router
from app.chat_extraction.schemas import ErrorResponse
from app.duration_prediction.router import router as duration_prediction_router

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
    description="Secret API key untuk mengakses seluruh endpoint AI (`/api/v1/*`).",
)


async def verify_api_key(api_key: str = Security(api_key_header)):
    if not api_key or not secrets.compare_digest(api_key, settings.AI_ENGINE_API_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key",
        )
    return api_key


api_router = APIRouter(
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Unauthorized — Header `X-API-Key` tidak disertakan atau tidak valid",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid or missing API Key"}
                }
            },
        }
    },
)
api_router.include_router(chat_extraction_router)
api_router.include_router(duration_prediction_router)