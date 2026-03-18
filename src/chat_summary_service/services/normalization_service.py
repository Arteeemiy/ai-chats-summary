from collections.abc import Iterable
from typing import Any

from ..core.exceptions import ValidationError
from ..domain.models import ChatMessage

_MESSAGE_LIST_KEYS = ("messages", "items", "results", "data", "events")
_TEXT_KEYS = ("text", "message", "body", "content")
_USER_NAME_KEYS = ("user_name", "author_name", "sender_name", "username", "name")
_USER_ID_KEYS = ("user_id", "author_id", "sender_id", "from_id")
_MESSAGE_ID_KEYS = ("message_id", "id", "event_id")
_TIME_KEYS = ("timestamp", "created_at", "date", "time")
_CHAT_KEYS = ("chat_id", "conversation_id", "dialog_id", "room_id")
_REPLY_KEYS = ("reply_to_message_id", "reply_to", "parent_message_id")


class NormalizationService:
    def normalize_payload(self, payload: Any) -> list[ChatMessage]:
        raw_messages = self._extract_messages(payload)
        messages = [self.normalize_message(item) for item in raw_messages]
        messages = [item for item in messages if item.text.strip()]
        if not messages:
            raise ValidationError("No messages found in payload")
        return messages

    def normalize_message(self, item: Any) -> ChatMessage:
        if isinstance(item, str):
            return ChatMessage(text=item.strip())
        if not isinstance(item, dict):
            raise ValidationError("Each message must be a string or object")

        text = self._get_first(item, _TEXT_KEYS)
        if not isinstance(text, str) or not text.strip():
            raise ValidationError("Message text is required")

        return ChatMessage(
            message_id=self._to_optional_str(self._get_first(item, _MESSAGE_ID_KEYS)),
            chat_id=self._to_optional_str(self._get_first(item, _CHAT_KEYS)),
            user_id=self._to_optional_str(self._get_first(item, _USER_ID_KEYS)),
            user_name=self._to_optional_str(self._get_first(item, _USER_NAME_KEYS)),
            timestamp=self._to_optional_str(self._get_first(item, _TIME_KEYS)),
            text=text.strip(),
            reply_to_message_id=self._to_optional_str(self._get_first(item, _REPLY_KEYS)),
            metadata=self._extract_metadata(item),
        )

    def _extract_messages(self, payload: Any) -> list[Any]:
        if isinstance(payload, list):
            return payload
        if isinstance(payload, dict):
            for key in _MESSAGE_LIST_KEYS:
                value = payload.get(key)
                if isinstance(value, list):
                    return value
            for key in _MESSAGE_LIST_KEYS:
                value = payload.get(key)
                if isinstance(value, dict):
                    nested = self._extract_messages(value)
                    if nested:
                        return nested
        raise ValidationError("Messages array not found in payload")

    @staticmethod
    def _get_first(data: dict, keys: Iterable[str]) -> Any:
        for key in keys:
            if key in data and data[key] not in (None, ""):
                return data[key]
        return None

    @staticmethod
    def _to_optional_str(value: Any) -> str | None:
        if value is None:
            return None
        return str(value)

    @staticmethod
    def _extract_metadata(data: dict) -> dict[str, Any]:
        known = set(
            _TEXT_KEYS
            + _USER_NAME_KEYS
            + _USER_ID_KEYS
            + _MESSAGE_ID_KEYS
            + _TIME_KEYS
            + _CHAT_KEYS
            + _REPLY_KEYS
        )
        return {key: value for key, value in data.items() if key not in known}
