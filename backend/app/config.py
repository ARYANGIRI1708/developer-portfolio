from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent

PLACEHOLDER_MARKERS = (
    "your-project-ref.supabase.co",
    "your-supabase-anon-key",
    "your-supabase-service-role-key",
    "re_your_resend_api_key",
)


def _normalize_secret(value: object) -> object:
    if not isinstance(value, str):
        return value
    cleaned = value.strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in ('"', "'"):
        cleaned = cleaned[1:-1].strip()
    return cleaned


def _is_real_value(value: str) -> bool:
    cleaned = (value or "").strip()
    if not cleaned:
        return False
    lowered = cleaned.lower()
    return not any(marker in lowered for marker in PLACEHOLDER_MARKERS)


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=(str(BACKEND_DIR / ".env"), str(PROJECT_ROOT / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_name: str = "Developer Portfolio API"
    port: int = 8000
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Supabase (PostgreSQL, Auth, Storage)
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_resume_bucket: str = "portfolio-assets"
    supabase_resume_path: str = "resume/latest-resume.pdf"
    admin_allowed_emails: str = ""

    @field_validator("supabase_service_role_key", mode="before")
    @classmethod
    def _clean_supabase_service_role_key(cls, value: object) -> object:
        return _normalize_secret(value)

    # Resend (Transactional Email — configured in a later phase)
    resend_api_key: str = ""
    resend_from_email: str = "Portfolio <onboarding@resend.dev>"
    contact_recipient_email: str = ""

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def admin_emails(self) -> List[str]:
        return [e.strip().lower() for e in self.admin_allowed_emails.split(",") if e.strip()]

    @property
    def has_supabase_url(self) -> bool:
        return _is_real_value(self.supabase_url) and self.supabase_url.strip().startswith(("https://", "http://"))

    @property
    def has_supabase_anon_key(self) -> bool:
        return _is_real_value(self.supabase_anon_key)

    @property
    def has_supabase_service_role_key(self) -> bool:
        return _is_real_value(self.supabase_service_role_key)

    @property
    def supabase_configured(self) -> bool:
        return self.has_supabase_url and (self.has_supabase_service_role_key or self.has_supabase_anon_key)

    @property
    def supabase_db_write_configured(self) -> bool:
        return self.has_supabase_url and self.has_supabase_service_role_key

    @property
    def supabase_auth_configured(self) -> bool:
        return self.has_supabase_url and self.has_supabase_anon_key

    @property
    def supabase_storage_configured(self) -> bool:
        return self.has_supabase_url and self.has_supabase_service_role_key

    @property
    def resend_configured(self) -> bool:
        recipient = self.contact_recipient_email.strip().lower()
        sender = self.resend_from_email.strip()
        return (
            _is_real_value(self.resend_api_key)
            and bool(sender)
            and bool(recipient)
            and recipient != "you@example.com"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
