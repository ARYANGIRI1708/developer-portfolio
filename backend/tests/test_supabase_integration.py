"""Automated unit/contract tests for Supabase integration paths.

These tests mock Supabase HTTP responses with unittest.mock and call FastAPI in-process
via httpx.ASGITransport so every backend path can be verified safely WITHOUT inventing
credentials or hitting a live Supabase project.

Run from backend/:
    .venv/Scripts/python.exe -m unittest tests/test_supabase_integration.py -v
"""

from __future__ import annotations

import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import httpx

from app.config import Settings, get_settings
from app.main import app


def _make_response(status_code: int, json_body=None, text: str = "") -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text
    resp.json.return_value = json_body
    return resp


def _configured_settings(**overrides) -> Settings:
    defaults = dict(
        _env_file=None,
        app_env="test",
        supabase_url="https://example-unit-test.supabase.co",
        supabase_anon_key="test-anon-key-value",
        supabase_service_role_key="test-service-role-key-value",
        supabase_resume_bucket="portfolio-assets",
        supabase_resume_path="resume/latest-resume.pdf",
        admin_allowed_emails="giriaryan94@gmail.com",
        resend_api_key="",
        contact_recipient_email="",
    )
    defaults.update(overrides)
    return Settings(**defaults)


def _unconfigured_settings(**overrides) -> Settings:
    defaults = dict(
        _env_file=None,
        app_env="development",
        supabase_url="",
        supabase_anon_key="",
        supabase_service_role_key="",
        admin_allowed_emails="",
        resend_api_key="",
        contact_recipient_email="",
    )
    defaults.update(overrides)
    return Settings(**defaults)


def _mock_async_client(get_impl=None, post_impl=None, head_impl=None):
    mock_client = AsyncMock()
    if get_impl is not None:
        mock_client.get.side_effect = get_impl
    if post_impl is not None:
        mock_client.post.side_effect = post_impl
    if head_impl is not None:
        mock_client.head.side_effect = head_impl

    cm = MagicMock()
    cm.__aenter__ = AsyncMock(return_value=mock_client)
    cm.__aexit__ = AsyncMock(return_value=None)
    return cm, mock_client


class SupabaseConfigTests(unittest.TestCase):
    def test_placeholder_env_values_treated_as_unconfigured(self):
        s = Settings(
            _env_file=None,
            supabase_url="https://your-project-ref.supabase.co",
            supabase_anon_key="your-supabase-anon-key",
            supabase_service_role_key="your-supabase-service-role-key",
            resend_api_key="re_your_resend_api_key",
            contact_recipient_email="you@example.com",
        )
        self.assertFalse(s.supabase_configured)
        self.assertFalse(s.supabase_db_write_configured)
        self.assertFalse(s.supabase_auth_configured)
        self.assertFalse(s.supabase_storage_configured)
        self.assertFalse(s.resend_configured)

    def test_service_role_key_normalization(self):
        raw_key = "sb_secret_valid_example_key_1234567890"
        cases = [
            (raw_key, raw_key),
            (f"  {raw_key}\n", raw_key),
            (f'"{raw_key}"', raw_key),
            (f"'{raw_key}'", raw_key),
            (f'  " {raw_key} " \t', raw_key),
            (f'"{raw_key}', f'"{raw_key}'),
            ('""', ""),
            ("   ", ""),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                s = Settings(
                    _env_file=None,
                    supabase_url="https://example-unit-test.supabase.co",
                    supabase_service_role_key=raw,
                )
                self.assertEqual(s.supabase_service_role_key, expected)
                self.assertEqual(s.supabase_db_write_configured, bool(expected))
                self.assertEqual(s.supabase_storage_configured, bool(expected))


class SupabaseEndpointTests(unittest.IsolatedAsyncioTestCase):
    def tearDown(self):
        app.dependency_overrides.clear()

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        )

    async def test_health_unconfigured(self):
        app.dependency_overrides[get_settings] = lambda: _unconfigured_settings()
        async with self._client() as client:
            resp = await client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        services = resp.json()["services"]
        self.assertFalse(services["supabase"])
        self.assertFalse(services["supabase_db_write"])
        self.assertFalse(services["supabase_auth"])
        self.assertFalse(services["supabase_storage"])

    async def test_health_configured(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()
        async with self._client() as client:
            resp = await client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        services = resp.json()["services"]
        self.assertTrue(services["supabase"])
        self.assertTrue(services["supabase_db_write"])
        self.assertTrue(services["supabase_auth"])
        self.assertTrue(services["supabase_storage"])
        self.assertFalse(services["resend"])

    async def test_portfolio_hydrates_from_supabase_and_hides_missing_resume(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()

        async def fake_get(url, params=None, headers=None):
            if url.endswith("/rest/v1/education"):
                return _make_response(200, [{"id": "edu-live", "degree": "B.Tech CSE", "institution": "BIST", "period": "2025-2029", "meta": "8.3"}])
            if url.endswith("/rest/v1/credentials"):
                return _make_response(200, [{"id": "cert-live", "type": "Certification", "title": "CS50P", "issuer": "Harvard", "year": "2026", "url": ""}])
            return _make_response(404)

        async def fake_head(url, follow_redirects=True):
            return _make_response(404)

        cm, _ = _mock_async_client(get_impl=fake_get, head_impl=fake_head)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                resp = await client.get("/api/portfolio")

        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["source"], "supabase")
        self.assertEqual(data["education"][0]["id"], "edu-live")
        self.assertEqual(data["credentials"][0]["id"], "cert-live")
        self.assertEqual(data["profile"]["resumeUrl"], "")

    async def test_portfolio_exposes_resume_url_when_object_exists(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()

        async def fake_get(url, params=None, headers=None):
            return _make_response(200, [])

        async def fake_head(url, follow_redirects=True):
            return _make_response(200)

        cm, _ = _mock_async_client(get_impl=fake_get, head_impl=fake_head)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                resp = await client.get("/api/portfolio")

        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(
            data["profile"]["resumeUrl"],
            "https://example-unit-test.supabase.co/storage/v1/object/public/portfolio-assets/resume/latest-resume.pdf",
        )

    async def test_portfolio_falls_back_on_connection_error(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()

        async def fake_get(url, params=None, headers=None):
            raise httpx.ConnectError("network down")

        async def fake_head(url, follow_redirects=True):
            raise httpx.ConnectError("network down")

        cm, _ = _mock_async_client(get_impl=fake_get, head_impl=fake_head)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                resp = await client.get("/api/portfolio")

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["source"], "fallback")

    async def test_contact_stores_message_in_supabase(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()

        async def fake_post(url, json=None, headers=None):
            self.assertTrue(url.endswith("/rest/v1/contact_messages"))
            self.assertEqual(headers["apikey"], "test-service-role-key-value")
            return _make_response(201)

        cm, _ = _mock_async_client(post_impl=fake_post)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                resp = await client.post(
                    "/api/contact",
                    json={
                        "name": "Recruiter",
                        "email": "recruiter@example.com",
                        "subject": "AI/ML Internship",
                        "message": "Would love to connect about an internship role.",
                    },
                )

        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body["ok"])
        self.assertTrue(body["stored"])
        self.assertFalse(body["emailed"])

    async def test_contact_returns_502_when_supabase_insert_fails(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()

        async def fake_post(url, json=None, headers=None):
            return _make_response(500, text="db unavailable")

        cm, _ = _mock_async_client(post_impl=fake_post)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                resp = await client.post(
                    "/api/contact",
                    json={
                        "name": "Recruiter",
                        "email": "recruiter@example.com",
                        "subject": "AI/ML Internship",
                        "message": "Testing database failure handling path cleanly.",
                    },
                )

        self.assertEqual(resp.status_code, 502)

    async def test_contact_dev_mode_when_unconfigured(self):
        app.dependency_overrides[get_settings] = lambda: _unconfigured_settings()
        async with self._client() as client:
            resp = await client.post(
                "/api/contact",
                json={
                    "name": "Recruiter",
                    "email": "recruiter@example.com",
                    "subject": "Dev Test",
                    "message": "Testing unconfigured contact validation cleanly.",
                },
            )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.json()["stored"])

    async def test_admin_login_success_and_allowlist(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()

        async with self._client() as client:
            disallowed = await client.post(
                "/api/admin/login",
                json={"email": "other@example.com", "password": "secret"},
            )
            self.assertEqual(disallowed.status_code, 403)

            async def fake_post(url, params=None, json=None, headers=None):
                return _make_response(200, {"access_token": "jwt-123", "user": {"email": "giriaryan94@gmail.com"}})

            cm, _ = _mock_async_client(post_impl=fake_post)
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                ok = await client.post(
                    "/api/admin/login",
                    json={"email": "giriaryan94@gmail.com", "password": "secret"},
                )

        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()["access_token"], "jwt-123")

    async def test_admin_messages_requires_jwt_and_fetches_rows(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()

        async with self._client() as client:
            missing = await client.get("/api/admin/messages")
            self.assertEqual(missing.status_code, 401)

            async def fake_get(url, params=None, headers=None):
                if url.endswith("/auth/v1/user"):
                    return _make_response(200, {"email": "giriaryan94@gmail.com"})
                if url.endswith("/rest/v1/contact_messages"):
                    self.assertEqual(headers["apikey"], "test-service-role-key-value")
                    return _make_response(200, [{"id": "m1", "name": "Alice", "email": "a@example.com", "subject": "Hi", "message": "Hello Aryan", "created_at": "2026-12-20T00:00:00Z"}])
                return _make_response(404)

            cm, _ = _mock_async_client(get_impl=fake_get)
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                ok = await client.get("/api/admin/messages", headers={"Authorization": "Bearer jwt-123"})

        self.assertEqual(ok.status_code, 200)
        self.assertEqual(len(ok.json()["messages"]), 1)

    async def test_admin_messages_returns_503_without_service_role_key(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings(supabase_service_role_key="")

        async def fake_get(url, params=None, headers=None):
            if url.endswith("/auth/v1/user"):
                return _make_response(200, {"email": "giriaryan94@gmail.com"})
            return _make_response(404)

        cm, _ = _mock_async_client(get_impl=fake_get)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                resp = await client.get("/api/admin/messages", headers={"Authorization": "Bearer jwt-123"})

        self.assertEqual(resp.status_code, 503)

    async def test_admin_resume_upload_validates_pdf_and_uploads(self):
        app.dependency_overrides[get_settings] = lambda: _configured_settings()

        async def fake_get(url, params=None, headers=None):
            if url.endswith("/auth/v1/user"):
                return _make_response(200, {"email": "giriaryan94@gmail.com"})
            return _make_response(404)

        async def fake_post(url, content=None, headers=None):
            self.assertIn("/storage/v1/object/portfolio-assets/resume/latest-resume.pdf", url)
            self.assertEqual(headers["x-upsert"], "true")
            return _make_response(200)

        cm, _ = _mock_async_client(get_impl=fake_get, post_impl=fake_post)
        async with self._client() as client:
            with patch("app.services.supabase_client.httpx.AsyncClient", return_value=cm):
                bad_magic = await client.post(
                    "/api/admin/resume",
                    headers={"Authorization": "Bearer jwt-123"},
                    files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
                )
                self.assertEqual(bad_magic.status_code, 400)

                good = await client.post(
                    "/api/admin/resume",
                    headers={"Authorization": "Bearer jwt-123"},
                    files={"file": ("resume.pdf", b"%PDF-1.4 valid sample", "application/pdf")},
                )
                self.assertEqual(good.status_code, 200)
                self.assertTrue(good.json()["ok"])
                self.assertIn("portfolio-assets/resume/latest-resume.pdf", good.json()["resume_url"])


if __name__ == "__main__":
    unittest.main()
