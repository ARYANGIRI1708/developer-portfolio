from copy import deepcopy
from typing import Any, Dict

from fastapi import APIRouter, Depends

from app.config import Settings, get_settings
from app.data.fallback import FALLBACK_PORTFOLIO
from app.services.supabase_client import SupabaseService

router = APIRouter(prefix="/api", tags=["portfolio"])


@router.get("/portfolio")
async def get_portfolio(settings: Settings = Depends(get_settings)) -> Dict[str, Any]:
    """Return portfolio content from Supabase PostgreSQL, falling back cleanly to seed data."""
    payload = deepcopy(FALLBACK_PORTFOLIO)
    source = "fallback"

    if settings.supabase_configured:
        service = SupabaseService(settings)
        education = await service.fetch_table("education", order="sort_order.asc")
        credentials = await service.fetch_table("credentials", order="sort_order.asc")

        if education:
            payload["education"] = [
                {
                    "id": row.get("id"),
                    "degree": row.get("degree"),
                    "institution": row.get("institution", ""),
                    "period": row.get("period", ""),
                    "meta": row.get("meta", ""),
                }
                for row in education
            ]
            source = "supabase"

        if credentials:
            payload["credentials"] = [
                {
                    "id": row.get("id"),
                    "type": row.get("type", "Certification"),
                    "title": row.get("title"),
                    "issuer": row.get("issuer", ""),
                    "year": row.get("year", ""),
                    "url": row.get("url", ""),
                }
                for row in credentials
            ]
            source = "supabase"

        if not payload["profile"].get("resumeUrl") and await service.check_resume_exists():
            payload["profile"]["resumeUrl"] = service.public_resume_url()

    payload["source"] = source
    return payload
