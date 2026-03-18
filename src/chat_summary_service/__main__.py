import uvicorn

from .config import get_settings


if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "chat_summary_service.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=False,
    )
