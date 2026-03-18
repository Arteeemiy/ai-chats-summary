from fastapi import FastAPI

from .api.v1.routes import router as v1_router
from .config import get_settings
from .logging import configure_logging

settings = get_settings()
configure_logging(settings.app_log_level)

app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(v1_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
async def ready() -> dict[str, str]:
    return {"status": "ready"}
