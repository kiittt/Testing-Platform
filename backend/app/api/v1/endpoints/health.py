from fastapi import APIRouter

from app.core.config import settings
from app.core.response import ApiResponse, success

router = APIRouter()


@router.get("/health", response_model=ApiResponse[dict[str, str]])
async def health_check() -> ApiResponse[dict[str, str]]:
    return success(
        {
            "service": "automation-platform-backend",
            "version": settings.app_version,
            "environment": settings.app_env,
        }
    )
