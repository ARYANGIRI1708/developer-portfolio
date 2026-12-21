"""Lightweight async Supabase client using HTTPX (PostgreSQL REST, Auth, Storage)."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional
from urllib.parse import quote

import httpx

from app.config import Settings

logger = logging.getLogger(__name__)


def _safe_error_summary(response: httpx.Response) -> str:
    """Extract concise, non-sensitive error details from a Supabase error response."""
    try:
        body = response.json()
        if isinstance(body, dict):
            parts = [
                f"{k}={body[k]}"
                for k in ("code", "message", "hint")
                if body.get(k)
            ]
            if parts:
                return "; ".join(parts)[:220]
    except ValueError:
        pass
    return f"HTTP {response.status_code}"


class SupabaseService:
    """Thin wrapper over Supabase HTTP APIs with zero heavy SDK overhead."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.base_url = settings.supabase_url.strip().rstrip("/")

    @staticmethod
    def _key_headers(key: str, *, content_type: Optional[str] = None) -> Dict[str, str]:
        headers: Dict[str, str] = {"apikey": key}
        # Only legacy JWT keys belong in Authorization: Bearer.
        # Modern sb_secret_ / sb_publishable_ keys are sent via apikey.
        if key.count(".") == 2:
            headers["Authorization"] = f"Bearer {key}"
        if content_type:
            headers["Content-Type"] = content_type
        return headers

    def _rest_headers(self, use_service_role: bool = False) -> Dict[str, str]:
        key = (
            self.settings.supabase_service_role_key.strip()
            if use_service_role and self.settings.has_supabase_service_role_key
            else self.settings.supabase_anon_key.strip()
        )
        return self._key_headers(key, content_type="application/json")

    def public_resume_url(self) -> str:
        if not self.settings.has_supabase_url:
            return ""
        bucket = quote(self.settings.supabase_resume_bucket.strip("/"), safe="")
        path_parts = [quote(part, safe="") for part in self.settings.supabase_resume_path.lstrip("/").split("/") if part]
        encoded_path = "/".join(path_parts)
        return f"{self.base_url}/storage/v1/object/public/{bucket}/{encoded_path}"

    async def check_resume_exists(self) -> bool:
        """Return True only if the public resume PDF object currently exists in Storage."""
        url = self.public_resume_url()
        if not url:
            return False
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.head(url, follow_redirects=True)
            return response.status_code == 200
        except httpx.HTTPError as exc:
            logger.warning("Supabase Storage resume check failed: %s", exc)
            return False

    async def fetch_table(
        self,
        table: str,
        select: str = "*",
        order: Optional[str] = None,
        use_service_role: bool = False,
    ) -> Optional[List[Dict[str, Any]]]:
        if use_service_role and not self.settings.supabase_db_write_configured:
            return None
        if not use_service_role and not self.settings.supabase_configured:
            return None

        params: Dict[str, str] = {"select": select}
        if order:
            params["order"] = order

        url = f"{self.base_url}/rest/v1/{table}"
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                response = await client.get(
                    url,
                    params=params,
                    headers=self._rest_headers(use_service_role=use_service_role),
                )
            if response.status_code == 200:
                return response.json()
            logger.warning(
                "Supabase GET %s returned %s: %s",
                table,
                response.status_code,
                _safe_error_summary(response),
            )
            return None
        except httpx.HTTPError as exc:
            logger.warning("Supabase GET %s failed (%s): %s", table, type(exc).__name__, exc)
            return None

    async def insert_contact_message(self, payload: Dict[str, Any]) -> bool:
        if not self.settings.supabase_db_write_configured:
            return False

        url = f"{self.base_url}/rest/v1/contact_messages"
        headers = {
            **self._rest_headers(use_service_role=True),
            "Prefer": "return=minimal",
        }
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                response = await client.post(url, json=payload, headers=headers)
            if response.status_code in (200, 201, 204):
                return True
            logger.warning(
                "Supabase contact insert failed (%s): %s",
                response.status_code,
                _safe_error_summary(response),
            )
            return False
        except httpx.HTTPError as exc:
            logger.warning("Supabase contact insert error (%s): %s", type(exc).__name__, exc)
            return False

    async def sign_in_with_password(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        if not self.settings.supabase_auth_configured:
            return None

        url = f"{self.base_url}/auth/v1/token"
        headers = {
            "apikey": self.settings.supabase_anon_key.strip(),
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    url,
                    params={"grant_type": "password"},
                    json={"email": email, "password": password},
                    headers=headers,
                )
            if response.status_code == 200:
                return response.json()
            logger.warning("Supabase Auth sign-in returned %s", response.status_code)
            return None
        except httpx.HTTPError as exc:
            logger.warning("Supabase Auth sign-in error: %s", exc)
            return None

    async def verify_access_token(self, access_token: str) -> Optional[Dict[str, Any]]:
        if not self.settings.supabase_auth_configured or not access_token:
            return None

        url = f"{self.base_url}/auth/v1/user"
        headers = {
            "apikey": self.settings.supabase_anon_key.strip(),
            "Authorization": f"Bearer {access_token}",
        }
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                response = await client.get(url, headers=headers)
            if response.status_code == 200:
                return response.json()
            logger.warning("Supabase Auth token check returned %s", response.status_code)
            return None
        except httpx.HTTPError as exc:
            logger.warning("Supabase Auth token verification error: %s", exc)
            return None

    async def upload_resume_pdf(self, content: bytes, content_type: str = "application/pdf") -> Optional[str]:
        if not self.settings.supabase_storage_configured:
            return None

        bucket = quote(self.settings.supabase_resume_bucket.strip("/"), safe="")
        path_parts = [quote(part, safe="") for part in self.settings.supabase_resume_path.lstrip("/").split("/") if part]
        encoded_path = "/".join(path_parts)
        url = f"{self.base_url}/storage/v1/object/{bucket}/{encoded_path}"
        service_key = self.settings.supabase_service_role_key.strip()
        headers = {
            **self._key_headers(service_key, content_type=content_type),
            "x-upsert": "true",
        }
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.post(url, content=content, headers=headers)
            if response.status_code in (200, 201):
                return self.public_resume_url()
            logger.warning(
                "Supabase Storage upload failed (%s): %s",
                response.status_code,
                _safe_error_summary(response),
            )
            return None
        except httpx.HTTPError as exc:
            logger.warning("Supabase Storage upload error (%s): %s", type(exc).__name__, exc)
            return None
