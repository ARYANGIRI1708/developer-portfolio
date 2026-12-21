from fastapi import APIRouter, Depends

from app.config import Settings, get_settings
from app.schemas import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        environment=settings.app_env,
        services={
            "supabase": settings.supabase_configured,
            "supabase_db_write": settings.supabase_db_write_configured,
            "supabase_auth": settings.supabase_auth_configured,
            "supabase_storage": settings.supabase_storage_configured,
            "resend": settings.resend_configured,
        },
    )
