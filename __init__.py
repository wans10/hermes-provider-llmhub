"""LLM Hub's OpenAI-compatible chat endpoint for Hermes Agent."""

import re

import httpx
from hermes_sdk import Plugin
from hermes_sdk.models import provider_http_client
from hermes_sdk.providers import ProviderProfile

BASE_URL = "https://api.llmhub.com.cn/v1"
MODELS_URL = BASE_URL + "/models"
# These image-generation routes also advertise the OpenAI endpoint.
_IMAGE = re.compile(r"^gemini-(?:.*-image|nano-banana)(?:-|$)", re.IGNORECASE)


def chat_ids(payload: object) -> list[str] | None:
    """Keep the gateway's exact IDs, in server order, for this key only."""
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        return None
    result: dict[str, None] = {}
    for row in payload["data"]:
        if not isinstance(row, dict):
            continue
        name = row.get("id")
        endpoints = row.get("supported_endpoint_types")
        if not isinstance(name, str) or not name.strip():
            continue
        if not isinstance(endpoints, list) or "openai" not in endpoints:
            continue
        if not _IMAGE.match(name.rsplit("/", 1)[-1]):
            result[name] = None
    return list(result)


class LLMHubProfile(ProviderProfile):
    def fetch_models(
        self, *, api_key: str | None = None, base_url: str | None = None, timeout: float = 8.0
    ) -> list[str] | None:
        """Never send a custom endpoint's credential to the hosted catalog."""
        if not api_key or not api_key.strip():
            return None
        if base_url and base_url.rstrip("/") != BASE_URL:
            return None
        try:
            with provider_http_client(BASE_URL) as client:
                response = client.get(
                    MODELS_URL,
                    headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
                    timeout=timeout,
                    follow_redirects=False,
                )
                if response.status_code != 200:
                    return None
                return chat_ids(response.json())
        except (httpx.HTTPError, ValueError):
            return None


plugin = Plugin()
plugin.provider(
    LLMHubProfile(
        name="llmhub",
        display_name="LLM Hub",
        description="Chat Completions models available to your LLM Hub API key",
        signup_url="https://www.llmhub.com.cn/keys",
        env_vars=("LLMHUB_API_KEY",),
        base_url=BASE_URL,
        models_url=MODELS_URL,
        hostname="api.llmhub.com.cn",
        api_mode="chat_completions",
        supports_streaming=True,
        aggregator=True,
    )
)
