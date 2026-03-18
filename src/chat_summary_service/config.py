from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="chat-summary-service", alias="APP_NAME")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    app_log_level: str = Field(default="INFO", alias="APP_LOG_LEVEL")

    llm_provider: str = Field(default="openai_compatible", alias="LLM_PROVIDER")
    llm_model: str = Field(default="gpt-4o-mini", alias="LLM_MODEL")
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    llm_api_url: str = Field(
        default="https://api.openai.com/v1/chat/completions",
        alias="LLM_API_URL",
    )
    llm_timeout_sec: int = Field(default=60, alias="LLM_TIMEOUT_SEC", ge=1, le=300)
    llm_temperature: float = Field(default=0.2, alias="LLM_TEMPERATURE", ge=0, le=2)
    llm_max_output_tokens: int = Field(
        default=4000,
        alias="LLM_MAX_OUTPUT_TOKENS",
        ge=256,
        le=32000,
    )

    summary_default_topic_limit: int = Field(
        default=7,
        alias="SUMMARY_DEFAULT_TOPIC_LIMIT",
        ge=1,
        le=10,
    )
    summary_default_examples_per_topic: int = Field(
        default=2,
        alias="SUMMARY_DEFAULT_EXAMPLES_PER_TOPIC",
        ge=1,
        le=3,
    )
    summary_max_messages_per_request: int = Field(
        default=5000,
        alias="SUMMARY_MAX_MESSAGES_PER_REQUEST",
        ge=1,
    )
    summary_max_chars_per_request: int = Field(
        default=250000,
        alias="SUMMARY_MAX_CHARS_PER_REQUEST",
        ge=1000,
    )
    summary_fallback_language: str = Field(
        default="ru",
        alias="SUMMARY_FALLBACK_LANGUAGE",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
