"""Automated unit/contract tests for Resend email integration in Phase 5.

Mocks Resend and Supabase HTTP calls with unittest.mock so every path can be verified
safely WITHOUT inventing real API keys or sending unintended external emails.

Run from backend/:
    .venv/Scripts/python.exe -m unittest discover -s tests -t . -v
"""

from __future__ import annotations

import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import httpx

from app.config import Settings, get_settings
from app.main import app
from app.services.email_service import RESEND_API_URL, send_contact_notification


def _make_response(status_code: int, json_body=None, text: str = "") -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text
    if json_body is None:
        resp.json.side_effect = ValueError("No JSON body")
    else:
        resp.json.return_value = json_body
    return resp


def _mock_async_client(post_impl):
    mock_client = AsyncMock()
    mock_client.post.side_effect = post_impl
    cm = MagicMock()
    cm.__aenter__ = AsyncMock(return_value=mock_client)
    cm.__aexit__ = AsyncMock(return_value=None)
    return cm, mock_client


def _settings(**overrides) -> Settings:
    defaults = dict(
        _env_file=None,
        app_env="test",
        supabase_url="",
        supabase_anon_key="",
        supabase_service_role_key="",
        resend_api_key="re_test_mock_key_value",
        resend_from_email="Portfolio <onboarding@resend.dev>",
        contact_recipient_email="giriaryan94@gmail.com",
    )
    defaults.update(overrides)
    return Settings(**defaults)


class ResendConfigTests(unittest.TestCase):
    def test_resend_configured_rejects_placeholders_and_blanks(self):
        self.assertFalse(_settings(resend_api_key="").resend_configured)
        self.assertFalse(_settings(resend_api_key="re_your_resend_api_key").resend_configured)
        self.assertFalse(_settings(contact_recipient_email="").resend_configured)
        self.assertFalse(_settings(contact_recipient_email="you@example.com").resend_configured)
        self.assertFalse(_settings(resend_from_email="").resend_configured)
        self.assertTrue(_settings().resend_configured)


class ResendServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_skips_http_call_when_unconfigured(self):
        s = _settings(resend_api_key="")
        with patch("app.services.email_service.httpx.AsyncClient") as mocked:
            ok = await send_contact_notification(
                s,
                name="Alice",
                email="alice@example.com",
                subject="Hello",
                message="Checking unconfigured path.",
            )
        self.assertFalse(ok)
        mocked.assert_not_called()

    async def test_sends_escaped_html_and_plain_text_and_strips_header_breaks(self):
        captured = {}

        async def fake_post(url, json=None, headers=None):
            captured["url"] = url
            captured["json"] = json
            captured["headers"] = headers
            return _make_response(200, {"id": "email_123"})

        cm, _ = _mock_async_client(fake_post)
        with patch("app.services.email_service.httpx.AsyncClient", return_value=cm):
            ok = await send_contact_notification(
                _settings(),
                name="Bob\r\nBcc: evil@example.com",
                email="bob@example.com",
                subject="Role\r\nInjected",
                message="<script>alert(1)</script>\nLine two",
            )

        self.assertTrue(ok)
        self.assertEqual(captured["url"], RESEND_API_URL)
        self.assertEqual(captured["headers"]["Authorization"], "Bearer re_test_mock_key_value")
        payload = captured["json"]
        self.assertEqual(payload["from"], "Portfolio <onboarding@resend.dev>")
        self.assertEqual(payload["to"], ["giriaryan94@gmail.com"])
        self.assertEqual(payload["reply_to"], "bob@example.com")
        self.assertNotIn("\r", payload["subject"])
        self.assertNotIn("\n", payload["subject"])
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;<br />Line two", payload["html"])
        self.assertNotIn("<script>", payload["html"])
        self.assertIn("<script>alert(1)</script>", payload["text"])

    async def test_handles_api_error_without_leaking_secret(self):
        async def fake_post(url, json=None, headers=None):
            return _make_response(403, {"message": "Domain not verified"})

        cm, _ = _mock_async_client(fake_post)
        with patch("app.services.email_service.httpx.AsyncClient", return_value=cm):
            with self.assertLogs("app.services.email_service", level="WARNING") as logs:
                ok = await send_contact_notification(
                    _settings(),
                    name="Alice",
                    email="alice@example.com",
                    subject="Hello",
                    message="Testing Resend 403 handling.",
                )

        self.assertFalse(ok)
        joined = "\n".join(logs.output)
        self.assertIn("403", joined)
        self.assertIn("Domain not verified", joined)
        self.assertNotIn("re_test_mock_key_value", joined)

    async def test_handles_timeout_and_connect_errors(self):
        async def raise_timeout(url, json=None, headers=None):
            raise httpx.ReadTimeout("timed out")

        cm, _ = _mock_async_client(raise_timeout)
        with patch("app.services.email_service.httpx.AsyncClient", return_value=cm):
            ok = await send_contact_notification(
                _settings(),
                name="Alice",
                email="alice@example.com",
                subject="Hello",
                message="Testing timeout handling.",
            )
        self.assertFalse(ok)

        async def raise_connect(url, json=None, headers=None):
            raise httpx.ConnectError("connection refused")

        cm2, _ = _mock_async_client(raise_connect)
        with patch("app.services.email_service.httpx.AsyncClient", return_value=cm2):
            ok2 = await send_contact_notification(
                _settings(),
                name="Alice",
                email="alice@example.com",
                subject="Hello",
                message="Testing connection error handling.",
            )
        self.assertFalse(ok2)


class ContactResendEndpointTests(unittest.IsolatedAsyncioTestCase):
    def tearDown(self):
        app.dependency_overrides.clear()

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        )

    def _payload(self):
        return {
            "name": "Recruiter",
            "email": "recruiter@example.com",
            "subject": "AI/ML Role",
            "message": "Interested in discussing an AI/ML internship opportunity.",
        }

    async def test_health_reports_resend_true_when_configured(self):
        app.dependency_overrides[get_settings] = lambda: _settings()
        async with self._client() as client:
            resp = await client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["services"]["resend"])

    async def test_contact_supabase_and_resend_both_succeed(self):
        app.dependency_overrides[get_settings] = lambda: _settings(
            supabase_url="https://example-unit-test.supabase.co",
            supabase_anon_key="test-anon-key-value",
            supabase_service_role_key="test-service-role-key-value",
        )

        async def fake_post(url, json=None, headers=None):
            if url.endswith("/rest/v1/contact_messages"):
                return _make_response(201)
            if url == RESEND_API_URL:
                return _make_response(200, {"id": "email_1"})
            return _make_response(404)

        cm, _ = _mock_async_client(fake_post)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                with patch("app.services.email_service.httpx.AsyncClient", return_value=cm):
                    resp = await client.post("/api/contact", json=self._payload())

        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body["ok"])
        self.assertTrue(body["stored"])
        self.assertTrue(body["emailed"])
        self.assertIn("saved and delivered", body["message"])

    async def test_contact_preserves_supabase_save_when_resend_fails(self):
        app.dependency_overrides[get_settings] = lambda: _settings(
            supabase_url="https://example-unit-test.supabase.co",
            supabase_anon_key="test-anon-key-value",
            supabase_service_role_key="test-service-role-key-value",
        )

        async def fake_post(url, json=None, headers=None):
            if url.endswith("/rest/v1/contact_messages"):
                return _make_response(201)
            if url == RESEND_API_URL:
                return _make_response(500, {"message": "upstream failure"})
            return _make_response(404)

        cm, _ = _mock_async_client(fake_post)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                with patch("app.services.email_service.httpx.AsyncClient", return_value=cm):
                    resp = await client.post("/api/contact", json=self._payload())

        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body["ok"])
        self.assertTrue(body["stored"])
        self.assertFalse(body["emailed"])
        self.assertIn("saved", body["message"])

    async def test_contact_resend_only_success_and_failure(self):
        app.dependency_overrides[get_settings] = lambda: _settings()

        async def fake_ok(url, json=None, headers=None):
            return _make_response(200, {"id": "email_2"})

        cm_ok, _ = _mock_async_client(fake_ok)
        async with self._client() as client:
            with patch("app.services.email_service.httpx.AsyncClient", return_value=cm_ok):
                ok = await client.post("/api/contact", json=self._payload())
        self.assertEqual(ok.status_code, 200)
        self.assertFalse(ok.json()["stored"])
        self.assertTrue(ok.json()["emailed"])

        async def fake_fail(url, json=None, headers=None):
            return _make_response(429, {"message": "Rate limit exceeded"})

        cm_fail, _ = _mock_async_client(fake_fail)
        async with self._client() as client:
            with patch("app.services.email_service.httpx.AsyncClient", return_value=cm_fail):
                fail = await client.post("/api/contact", json=self._payload())
        self.assertEqual(fail.status_code, 502)


if __name__ == "__main__":
    unittest.main()
