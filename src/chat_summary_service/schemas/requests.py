from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from ..domain.models import ChatMessage


class LLMOverride(BaseModel):
    provider: str | None = None
    model: str | None = None
    api_key: str | None = None
    timeout_sec: int | None = None
    temperature: float | None = None
    max_output_tokens: int | None = None
    api_url: str | None = None


class SummaryRequest(BaseModel):
    chat_id: str | None = None
    period_start: str | None = None
    period_end: str | None = None
    topic_limit: int | None = Field(default=None, ge=1, le=10)
    examples_per_topic: int | None = Field(default=None, ge=1, le=3)
    language: str | None = None
    messages: list[ChatMessage] = Field(default_factory=list)
    llm: LLMOverride | None = None


class ExternalUser(BaseModel):
    url: str | None = None
    type: str | None = None
    id: str | None = None


class ExternalMessage(BaseModel):
    created_at: datetime | int | str | None = None
    body: str | dict[str, Any]
    user_id: str | None = None
    is_bot: bool = False


class ExternalChat(BaseModel):
    chat_title: str
    users: list[ExternalUser] = Field(default_factory=list)
    messages: list[ExternalMessage] = Field(default_factory=list)


class ExternalChatsPayload(BaseModel):
    error: int | None = None
    message: str | None = None
    data: list[ExternalChat] = Field(default_factory=list)
