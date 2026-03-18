from ..domain.models import ChatMessage

SYSTEM_PROMPT = """You are a chat analytics assistant.
Return strict JSON with this schema:
{
  \"topics\": [
    {
      \"topic\": \"string\",
      \"summary\": \"string\",
      \"examples\": [
        {
          \"title\": \"string\",
          \"participants\": [\"string\"],
          \"keywords\": [\"string\"],
          \"messages\": [
            {
              \"message_id\": \"string|null\",
              \"chat_id\": \"string|null\",
              \"user_id\": \"string|null\",
              \"user_name\": \"string|null\",
              \"timestamp\": \"string|null\",
              \"text\": \"string\",
              \"reply_to_message_id\": \"string|null\",
              \"metadata\": {}
            }
          ]
        }
      ]
    }
  ]
}
Do not return markdown. Keep examples concise and grounded in the input messages only."""


def build_user_prompt(
    *,
    messages: list[ChatMessage],
    topic_limit: int,
    examples_per_topic: int,
    language: str,
) -> str:
    rendered_messages = "\n".join(_render_message(message) for message in messages)
    return (
        f"Generate a structured summary in language '{language}'.\n"
        f"Return up to {topic_limit} topics and up to {examples_per_topic} examples per topic.\n"
        "Base the answer only on the provided messages.\n\n"
        f"Messages:\n{rendered_messages}"
    )


def _render_message(message: ChatMessage) -> str:
    ts = message.timestamp or "unknown_time"
    user = message.user_name or message.user_id or "unknown_user"
    return f"[{ts}] {user}: {message.text}"
