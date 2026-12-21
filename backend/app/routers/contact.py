from fastapi import APIRouter, Depends, HTTPException, status

from app.config import Settings, get_settings
from app.schemas import ContactRequest, ContactResponse
from app.services.email_service import send_contact_notification
from app.services.supabase_client import SupabaseService

router = APIRouter(prefix="/api", tags=["contact"])


@router.post("/contact", response_model=ContactResponse)
async def submit_contact(
    payload: ContactRequest,
    settings: Settings = Depends(get_settings),
) -> ContactResponse:
    """Persist contact message to Supabase PostgreSQL and send notification via Resend."""
    supabase = SupabaseService(settings)
    clean_name = payload.name.strip()
    clean_email = str(payload.email).strip().lower()
    clean_subject = payload.subject.strip()
    clean_message = payload.message.strip()

    stored = False
    if settings.supabase_db_write_configured:
        stored = await supabase.insert_contact_message(
            {
                "name": clean_name,
                "email": clean_email,
                "subject": clean_subject,
                "message": clean_message,
            }
        )

    emailed = await send_contact_notification(
        settings,
        name=clean_name,
        email=clean_email,
        subject=clean_subject,
        message=clean_message,
    )

    if stored and emailed:
        return ContactResponse(
            ok=True,
            stored=True,
            emailed=True,
            message="Thank you for reaching out — your message has been saved and delivered.",
        )

    if stored:
        return ContactResponse(
            ok=True,
            stored=True,
            emailed=False,
            message="Thank you for reaching out — your message has been saved.",
        )

    if emailed:
        return ContactResponse(
            ok=True,
            stored=False,
            emailed=True,
            message="Thank you for reaching out — your message has been delivered.",
        )

    if settings.supabase_db_write_configured:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=(
                "Could not save your message to Supabase right now. "
                "Please verify the contact_messages table and credentials, or try again later."
            ),
        )

    if settings.resend_configured:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=(
                "Could not send your message via email right now. "
                "Please try again later or reach out directly by email."
            ),
        )

    return ContactResponse(
        ok=True,
        stored=False,
        emailed=False,
        message=(
            "Message validated in development mode. Connect Supabase "
            "or Resend environment variables to persist and deliver messages."
        ),
    )
