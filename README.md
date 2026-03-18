# chat-summary-service

Production-style FastAPI service for generating structured summaries from chat conversations.

## Features
- Accepts normalized messages directly in the request payload
- Optional raw payload normalization for external chat exports
- Uses configurable LLM backends through a provider factory
- Returns topic-based summaries with dialogue examples
- Health and readiness endpoints included

## Quick start
```bash
poetry env use python3.11
poetry install
cp .env.example .env
poetry run uvicorn chat_summary_service.main:app --reload
```

## Endpoints
- `GET /health`
- `GET /ready`
- `POST /api/v1/summary`
- `POST /api/v1/summary/external`

## Example request
```json
{
  "chat_id": "team-chat-42",
  "messages": [
    {
      "message_id": "1",
      "chat_id": "team-chat-42",
      "user_id": "u-1",
      "user_name": "Alice",
      "timestamp": "2026-03-18T10:00:00Z",
      "text": "Нужно обсудить релиз и баги"
    }
  ]
}
```
