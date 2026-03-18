from __future__ import annotations

import json

import httpx

from ..core.exceptions import LLMError, StatusCodeError
from ..domain.models import SummaryTopic
from ..schemas.responses import TopicsEnvelope
from .base import ChatLLMClient


class OpenAICompatibleLLMClient(ChatLLMClient):
    def __init__(
        self,
        *,
        api_key: str,
        api_url: str,
        model: str,
        timeout_sec: int,
        temperature: float,
        max_output_tokens: int,
        provider_name: str = "openai_compatible",
    ) -> None:
        self.api_key = api_key
        self.api_url = api_url
        self.model_name = model
        self.timeout_sec = timeout_sec
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.provider_name = provider_name

    async def generate_topics(self, *, system_prompt: str, user_prompt: str) -> list[SummaryTopic]:
        payload = {
            "model": self.model_name,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_output_tokens,
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        async with httpx.AsyncClient(timeout=self.timeout_sec) as client:
            response = await client.post(self.api_url, json=payload, headers=headers)

        try:
            body = response.json()
        except ValueError as exc:
            raise LLMError("LLM endpoint returned non-JSON response") from exc

        if response.status_code >= 400:
            raise StatusCodeError(f"Upstream status {response.status_code}: {body}")

        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError("Unexpected LLM response schema") from exc

        if isinstance(content, list):
            content = "".join(chunk.get("text", "") for chunk in content if isinstance(chunk, dict))

        try:
            envelope = TopicsEnvelope.model_validate(json.loads(content))
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            raise LLMError("LLM response content is not valid topics JSON") from exc

        return envelope.topics
