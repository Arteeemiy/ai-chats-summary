from fastapi import Depends

from ..clients.factory import build_llm_client
from ..config import Settings, get_settings
from ..services.summary_service import SummaryService


def get_summary_service(settings: Settings = Depends(get_settings)) -> SummaryService:
    return SummaryService(settings=settings, llm_factory=build_llm_client)
