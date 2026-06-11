from collections.abc import AsyncIterator

import httpx

from .config import Settings
from .schemas import ModelOption


class ProviderError(RuntimeError):
    pass


class ProviderAdapter:
    provider: str

    async def stream(self, model: str, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        raise NotImplementedError


class MockAdapter(ProviderAdapter):
    def __init__(self, provider: str):
        self.provider = provider

    async def stream(self, model: str, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        del model
        last = messages[-1]["content"]
        for chunk in ("Mock ", f"{self.provider} ", f"response: {last}"):
            yield chunk


class OpenAIAdapter(ProviderAdapter):
    provider = "openai"

    def __init__(self, api_key: str, timeout: float):
        self.api_key = api_key
        self.timeout = timeout

    async def stream(self, model: str, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": model, "messages": messages, "stream": True},
            ) as response:
                if response.status_code >= 400:
                    raise ProviderError("Provider request failed")
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line.removeprefix("data: ")
                    if data == "[DONE]":
                        break
                    # Keep parsing intentionally conservative for MVP; raw provider
                    # deltas are normalized in later hardening.
                    if '"content":"' in data:
                        yield data.split('"content":"', 1)[1].split('"', 1)[0]


class DeepSeekAdapter(OpenAIAdapter):
    provider = "deepseek"

    async def stream(self, model: str, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                "https://api.deepseek.com/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": model, "messages": messages, "stream": True},
            ) as response:
                if response.status_code >= 400:
                    raise ProviderError("Provider request failed")
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line.removeprefix("data: ")
                    if data == "[DONE]":
                        break
                    if '"content":"' in data:
                        yield data.split('"content":"', 1)[1].split('"', 1)[0]


class ProviderRouter:
    def __init__(self, settings: Settings):
        self.settings = settings

    def available_models(self) -> list[ModelOption]:
        models: list[ModelOption] = []
        if self.settings.openai_api_key:
            models.append(
                ModelOption(
                    provider="openai",
                    model=self.settings.openai_default_model,
                    label="OpenAI GPT-4.1 mini",
                )
            )
        if self.settings.deepseek_api_key:
            models.append(
                ModelOption(
                    provider="deepseek",
                    model=self.settings.deepseek_default_model,
                    label="DeepSeek Chat",
                )
            )
        return models

    def validate_model(self, provider: str, model: str) -> None:
        available = self.available_models()
        if not any(item.provider == provider and item.model == model for item in available):
            raise ProviderError("Selected model is not available")

    def adapter_for(self, provider: str) -> ProviderAdapter:
        if self.settings.use_mock_providers:
            return MockAdapter(provider)
        if provider == "openai" and self.settings.openai_api_key:
            return OpenAIAdapter(
                self.settings.openai_api_key, self.settings.provider_timeout_seconds
            )
        if provider == "deepseek" and self.settings.deepseek_api_key:
            return DeepSeekAdapter(
                self.settings.deepseek_api_key, self.settings.provider_timeout_seconds
            )
        raise ProviderError("Selected provider is not configured")
