from typing import Any

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    message_id: str | None = None
    chat_id: str | None = None
    user_id: str | None = None
    user_name: str | None = None
    timestamp: str | None = None
    text: str = Field(min_length=1)
    reply_to_message_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class DialogueExample(BaseModel):
    title: str
    participants: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    messages: list[ChatMessage] = Field(default_factory=list)


class SummaryTopic(BaseModel):
    topic: str
    summary: str
    examples: list[DialogueExample] = Field(default_factory=list)


class SummaryResult(BaseModel):
    chat_id: str | None = None
    period: dict = Field(default_factory=dict)
    message_count: int
    topics: list[SummaryTopic]
    model: str
    provider: str
    warnings: list[str] = Field(default_factory=list)
