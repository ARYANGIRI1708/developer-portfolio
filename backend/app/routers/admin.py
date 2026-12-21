from typing import Any, Dict

from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile, status

from app.config import Settings, get_settings
from app.schemas import AdminLoginRequest, AdminLoginResponse
from app.services.supabase_client import SupabaseService

router = APIRouter(prefix="/api/admin", tags=["admin"])

MAX_RESUME_BYTES = 5 * 1024 * 1024  # 5 MB
PDF_MAGIC_BYTES = b"%PDF-"


async def require_admin(
    authorization: str = Header(default=""),
    settings: Settings = Depends(get_settings),
) -> Dict[str, Any]:
    if not settings.supabase_auth_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase Auth is not configured on this server.",
        )

    if not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization bearer token.",
        )

    token = authorization.split(" ", 1)[1].strip()
    user = await SupabaseService(settings).verify_access_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token.",
        )

    email = (user.get("email") or "").lower()
    if settings.admin_emails and email not in settings.admin_emails:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is not authorized for portfolio administration.",
        )

    return user


@router.post("/login", response_model=AdminLoginResponse)
async def login(
    payload: AdminLoginRequest,
    settings: Settings = Depends(get_settings),
) -> AdminLoginResponse:
    if not settings.supabase_auth_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase Auth is not configured. Set SUPABASE_URL and SUPABASE_ANON_KEY.",
        )

    email = str(payload.email).strip().lower()
    if settings.admin_emails and email not in settings.admin_emails:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This email is not permitted to access the admin console.",
        )

    result = await SupabaseService(settings).sign_in_with_password(email, payload.password)
    if not result or not result.get("access_token"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password, or Supabase Auth could not be reached.",
        )

    return AdminLoginResponse(
        access_token=result["access_token"],
        email=result.get("user", {}).get("email", email),
    )


@router.get("/messages")
async def list_messages(
    _admin: Dict[str, Any] = Depends(require_admin),
    settings: Settings = Depends(get_settings),
) -> Dict[str, Any]:
    if not settings.supabase_db_write_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="SUPABASE_SERVICE_ROLE_KEY is required to read contact messages.",
        )

    rows = await SupabaseService(settings).fetch_table(
        "contact_messages",
        select="id,name,email,subject,message,created_at",
        order="created_at.desc",
        use_service_role=True,
    )
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to retrieve messages from Supabase PostgreSQL.",
        )

    return {"messages": rows}


@router.post("/resume")
async def upload_resume(
    file: UploadFile = File(...),
    _admin: Dict[str, Any] = Depends(require_admin),
    settings: Settings = Depends(get_settings),
) -> Dict[str, Any]:
    if not settings.supabase_storage_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="SUPABASE_SERVICE_ROLE_KEY is required to upload files to Supabase Storage.",
        )

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are accepted for the resume.",
        )

    content = await file.read()
    if len(content) == 0 or len(content) > MAX_RESUME_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Resume file must be between 1 byte and 5 MB.",
        )

    if not content.startswith(PDF_MAGIC_BYTES):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is not a valid PDF document.",
        )

    public_url = await SupabaseService(settings).upload_resume_pdf(content, content_type="application/pdf")
    if not public_url:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to upload resume to Supabase Storage.",
        )

    return {"ok": True, "resume_url": public_url}
