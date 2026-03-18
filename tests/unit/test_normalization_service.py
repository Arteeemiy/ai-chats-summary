from chat_summary_service.services.normalization_service import NormalizationService


def test_normalize_payload_from_generic_messages_key() -> None:
    service = NormalizationService()
    messages = service.normalize_payload(
        {
            "messages": [
                {
                    "id": 1,
                    "conversation_id": "chat-1",
                    "author_id": "user-1",
                    "author_name": "Alice",
                    "created_at": "2026-03-18T10:00:00Z",
                    "body": "Привет",
                }
            ]
        }
    )

    assert len(messages) == 1
    assert messages[0].chat_id == "chat-1"
    assert messages[0].user_name == "Alice"
    assert messages[0].text == "Привет"
