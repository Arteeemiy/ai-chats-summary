from ..config import Settings
from ..schemas.requests import LLMOverride
from .llm_client import OpenAICompatibleLLMClient


def build_llm_client(settings: Settings, override: LLMOverride | None = None) -> OpenAICompatibleLLMClient:
    provider = (override.provider if override and override.provider else settings.llm_provider).lower()
    model = override.model if override and override.model else settings.llm_model
    api_key = override.api_key if override and override.api_key is not None else settings.llm_api_key
    api_url = override.api_url if override and override.api_url else settings.llm_api_url
    timeout_sec = override.timeout_sec if override and override.timeout_sec else settings.llm_timeout_sec
    temperature = override.temperature if override and override.temperature is not None else settings.llm_temperature
    max_output_tokens = (
        override.max_output_tokens
        if override and override.max_output_tokens
        else settings.llm_max_output_tokens
    )

    if provider in {"openai", "openai_compatible", "mistral"}:
        return OpenAICompatibleLLMClient(
            api_key=api_key,
            api_url=api_url,
            model=model,
            timeout_sec=timeout_sec,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            provider_name=provider,
        )

    raise ValueError(f"Unsupported LLM provider: {provider}")
