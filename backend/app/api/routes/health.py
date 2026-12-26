from fastapi import APIRouter

from app.schemas.common import APIResponse, HealthResponse
from app.core.config import settings

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=APIResponse[HealthResponse],
)
async def health_check():

    return APIResponse(
        message="Application is running.",
        data=HealthResponse(
            status="healthy",
            application=settings.APP_NAME,
            environment=settings.APP_ENV,
            message="Gym membership API is operational.",
        ),
    )