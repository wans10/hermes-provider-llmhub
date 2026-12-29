"""Run from the repository root with Hermes Agent on the import path."""

import unittest
from unittest.mock import patch

import httpx
import __init__ as integration


class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.profile, = integration.plugin.providers

    def test_profile(self):
        self.assertEqual(self.profile.name, "llmhub")
        self.assertEqual(self.profile.api_mode, "chat_completions")
        self.assertEqual(self.profile.env_vars, ("LLMHUB_API_KEY",))
        self.assertTrue(self.profile.supports_streaming)
        self.assertEqual(self.profile.base_url, "https://api.llmhub.com.cn/v1")

    def test_filter(self):
        rows = [
            {"id": "prefix/model-A", "supported_endpoint_types": ["anthropic", "openai"]},
            {"id": "prefix/model-A", "supported_endpoint_types": ["openai"]},
            {"id": "responses", "supported_endpoint_types": ["openai-response"]},
            {"id": "embedding", "supported_endpoint_types": ["embeddings"]},
            {"id": "route/gemini-3-pro-image", "supported_endpoint_types": ["openai"]},
            {"id": "gemini-nano-banana-3", "supported_endpoint_types": ["openai"]},
            {"id": "glm-5.4", "supported_endpoint_types": ["openai"]},
            {"id": "unknown"}, {"id": "bad", "supported_endpoint_types": "openai"},
            {"id": "", "supported_endpoint_types": ["openai"]}, 5, None,
        ]
        self.assertEqual(integration.chat_ids({"data": rows}), ["prefix/model-A", "glm-5.4"])

    def test_empty_is_distinct_from_bad_response(self):
        self.assertEqual(integration.chat_ids({"data": []}), [])
        for obj in (None, [], {"error": "bad key"}, {"data": {}}):
            self.assertIsNone(integration.chat_ids(obj))

    @patch.object(integration, "provider_http_client")
    def test_no_contact_without_key_or_with_another_origin(self, factory):
        self.assertIsNone(self.profile.fetch_models())
        self.assertIsNone(self.profile.fetch_models(api_key="   "))
        self.assertIsNone(self.profile.fetch_models(api_key="test", base_url="https://example.org"))
        factory.assert_not_called()

    @patch.object(integration, "provider_http_client")
    def test_key_scoped_lookup(self, factory):
        fetch = factory.return_value.__enter__.return_value.get
        fetch.side_effect = [
            httpx.Response(200, json={"data": [{"id": key, "supported_endpoint_types": ["openai"]}]})
            for key in ("one", "two")
        ]
        for key in ("one", "two"):
            self.assertEqual(self.profile.fetch_models(api_key=key, timeout=4), [key])
            fetch.assert_called_with(
                "https://api.llmhub.com.cn/v1/models", timeout=4, follow_redirects=False,
                headers={"Authorization": f"Bearer {key}", "Accept": "application/json"},
            )

    @patch.object(integration, "provider_http_client")
    def test_errors_and_redirects(self, factory):
        fetch = factory.return_value.__enter__.return_value.get
        fetch.side_effect = [
            httpx.Response(302, headers={"Location": "https://example.org/"}),
            httpx.Response(401), httpx.Response(429), httpx.Response(200, text="not JSON"),
            httpx.ReadTimeout("timeout"),
        ]
        for _ in range(5):
            self.assertIsNone(self.profile.fetch_models(api_key="dummy"))
