from datetime import datetime

from ..config import Settings
from ..core.exceptions import ValidationError
from ..domain.models import ChatMessage, SummaryResult
from ..schemas.requests import ExternalChat, ExternalChatsPayload, ExternalMessage, LLMOverride, SummaryRequest
from .prompt_service import SYSTEM_PROMPT, build_user_prompt


class SummaryService:
    def __init__(self, settings: Settings, llm_factory) -> None:
        self.settings = settings
        self.llm_factory = llm_factory

    async def summarize(self, payload: SummaryRequest) -> list[SummaryResult]:
        messages = payload.messages
        if not messages:
            raise ValidationError("At least one message must be provided")

        self._validate_message_limits(messages)
        llm_client = self.llm_factory(self.settings, payload.llm)
        topics = await llm_client.generate_topics(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=build_user_prompt(
                messages=messages,
                topic_limit=payload.topic_limit or self.settings.summary_default_topic_limit,
                examples_per_topic=payload.examples_per_topic or self.settings.summary_default_examples_per_topic,
                language=payload.language or self.settings.summary_fallback_language,
            ),
        )

        return [
            SummaryResult(
                chat_id=payload.chat_id or self._resolve_chat_id(messages),
                period={
                    "start": payload.period_start or self._first_timestamp(messages),
                    "end": payload.period_end or self._last_timestamp(messages),
                },
                message_count=len(messages),
                topics=topics,
                model=llm_client.model_name,
                provider=llm_client.provider_name,
                warnings=self._build_warnings(messages),
            )
        ]

    async def summarize_external_payload(self, payload: ExternalChatsPayload) -> list[SummaryResult]:
        if not payload.data:
            raise ValidationError("At least one chat must be provided in payload.data")

        llm_client = self.llm_factory(self.settings, None)
        results: list[SummaryResult] = []

        for chat in payload.data:
            messages = self._map_external_chat_to_messages(chat)
            if not messages:
                continue

            self._validate_message_limits(messages)
            topics = await llm_client.generate_topics(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=build_user_prompt(
                    messages=messages,
                    topic_limit=self.settings.summary_default_topic_limit,
                    examples_per_topic=self.settings.summary_default_examples_per_topic,
                    language=self.settings.summary_fallback_language,
                ),
            )
            results.append(
                SummaryResult(
                    chat_id=chat.chat_title,
                    period={
                        "start": self._first_timestamp(messages),
                        "end": self._last_timestamp(messages),
                    },
                    message_count=len(messages),
                    topics=topics,
                    model=llm_client.model_name,
                    provider=llm_client.provider_name,
                    warnings=self._build_warnings(messages),
                )
            )

        if not results:
            raise ValidationError("No valid messages found in external payload")
        return results

    def _map_external_chat_to_messages(self, chat: ExternalChat) -> list[ChatMessage]:
        mapped: list[ChatMessage] = []
        for index, message in enumerate(chat.messages, start=1):
            text = self._extract_body_text(message)
            if not text:
                continue
            mapped.append(
                ChatMessage(
                    message_id=f"{chat.chat_title}:{index}",
                    chat_id=chat.chat_title,
                    user_id=message.user_id,
                    timestamp=self._normalize_created_at(message.created_at),
                    text=text,
                    metadata={"is_bot": message.is_bot, "source_chat_title": chat.chat_title},
                )
            )
        return mapped

    @staticmethod
    def _extract_body_text(message: ExternalMessage) -> str:
        if isinstance(message.body, str):
            return message.body.strip()
        if isinstance(message.body, dict):
            text = message.body.get("text")
            if isinstance(text, str):
                return text.strip()
            return str(message.body)
        return ""

    @staticmethod
    def _normalize_created_at(value) -> str | None:
        if value is None:
            return None
        if isinstance(value, datetime):
            return value.isoformat()
        return str(value)

    def _validate_message_limits(self, messages: list[ChatMessage]) -> None:
        if len(messages) > self.settings.summary_max_messages_per_request:
            raise ValidationError(
                f"Too many messages for single-pass summarization: {len(messages)} > {self.settings.summary_max_messages_per_request}"
            )
        total_chars = sum(len(message.text) for message in messages)
        if total_chars > self.settings.summary_max_chars_per_request:
            raise ValidationError(
                f"Too many characters for single-pass summarization: {total_chars} > {self.settings.summary_max_chars_per_request}"
            )

    def _build_warnings(self, messages: list[ChatMessage]) -> list[str]:
        warnings: list[str] = []
        if len(messages) > int(self.settings.summary_max_messages_per_request * 0.8):
            warnings.append("Request is close to single-pass message limit.")
        total_chars = sum(len(message.text) for message in messages)
        if total_chars > int(self.settings.summary_max_chars_per_request * 0.8):
            warnings.append("Request is close to single-pass text size limit.")
        return warnings

    @staticmethod
    def _resolve_chat_id(messages: list[ChatMessage]) -> str | None:
        for message in messages:
            if message.chat_id:
                return message.chat_id
        return None

    @staticmethod
    def _first_timestamp(messages: list[ChatMessage]) -> str | None:
        for message in messages:
            if message.timestamp:
                return message.timestamp
        return None

    @staticmethod
    def _last_timestamp(messages: list[ChatMessage]) -> str | None:
        for message in reversed(messages):
            if message.timestamp:
                return message.timestamp
        return None
