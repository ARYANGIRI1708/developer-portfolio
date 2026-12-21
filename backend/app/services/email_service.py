"""Transactional email notification helper powered by Resend."""

from __future__ import annotations

import html
import logging
import re

import httpx

from app.config import Settings

logger = logging.getLogger(__name__)

RESEND_API_URL = "https://api.resend.com/emails"
_HEADER_BREAK_RE = re.compile(r"[\r\n]+")


def _single_line(value: str) -> str:
    return _HEADER_BREAK_RE.sub(" ", value).strip()


def _safe_error_summary(response: httpx.Response) -> str:
    """Extract a concise, non-sensitive error message from a Resend error response."""
    try:
        body = response.json()
        if isinstance(body, dict):
            msg = body.get("message") or body.get("error") or body.get("name")
            if isinstance(msg, str) and msg.strip():
                return msg.strip()[:200]
    except ValueError:
        pass
    return f"HTTP {response.status_code}"


async def send_contact_notification(
    settings: Settings,
    *,
    name: str,
    email: str,
    subject: str,
    message: str,
) -> bool:
    """Send an HTML + plain-text email notification via the Resend REST API."""
    if not settings.resend_configured:
        return False

    api_key = settings.resend_api_key.strip()
    sender = _single_line(settings.resend_from_email)
    recipient = _single_line(settings.contact_recipient_email)

    clean_name = _single_line(name)
    clean_email = _single_line(email)
    clean_subject = _single_line(subject)
    clean_message = message.strip()

    safe_name = html.escape(clean_name)
    safe_email = html.escape(clean_email)
    safe_subject = html.escape(clean_subject)
    safe_message = html.escape(clean_message).replace("\n", "<br />")

    html_body = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; color: #141413; line-height: 1.6; max-width: 600px;">
      <p style="font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; color: #72706a; margin: 0 0 8px;">
        New Portfolio Inquiry
      </p>
      <h2 style="font-weight: 500; margin: 0 0 16px;">{safe_subject}</h2>
      <p style="margin: 0 0 4px;"><strong>From:</strong> {safe_name} ({safe_email})</p>
      <hr style="border: none; border-top: 1px solid #e8e5de; margin: 16px 0;" />
      <p style="margin: 0; white-space: pre-wrap;">{safe_message}</p>
    </div>
    """

    text_body = (
        f"New Portfolio Inquiry\n"
        f"Subject: {clean_subject}\n"
        f"From: {clean_name} ({clean_email})\n\n"
        f"{clean_message}\n"
    )

    payload = {
        "from": sender,
        "to": [recipient],
        "reply_to": clean_email,
        "subject": f"[Portfolio] {clean_subject}",
        "html": html_body,
        "text": text_body,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(RESEND_API_URL, json=payload, headers=headers)
        if response.status_code in (200, 201, 202):
            return True
        logger.warning(
            "Resend notification rejected (%s): %s",
            response.status_code,
            _safe_error_summary(response),
        )
        return False
    except httpx.TimeoutException:
        logger.warning("Resend notification timed out.")
        return False
    except httpx.HTTPError as exc:
        logger.warning("Resend notification request failed (%s).", type(exc).__name__)
        return False
