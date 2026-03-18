import logging

from fastapi import APIRouter, Depends, HTTPException

from ...core.dependencies import get_summary_service
from ...core.exceptions import AppError, ValidationError
from ...schemas.requests import ExternalChatsPayload, SummaryRequest
from ...schemas.responses import SummaryResponse
from ...services.summary_service import SummaryService

router = APIRouter(prefix="/api/v1", tags=["summary"])
logger = logging.getLogger(__name__)


@router.post("/summary", response_model=SummaryResponse)
async def post_summary(
    payload: SummaryRequest,
    summary_service: SummaryService = Depends(get_summary_service),
) -> SummaryResponse:
    try:
        result = await summary_service.summarize(payload)
        return SummaryResponse(data=result)
    except ValidationError as exc:
        logger.warning("Summary validation failed: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AppError as exc:
        logger.exception("Summary generation failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/summary/external", response_model=SummaryResponse)
async def post_summary_external(
    payload: ExternalChatsPayload,
    summary_service: SummaryService = Depends(get_summary_service),
) -> SummaryResponse:
    try:
        result = await summary_service.summarize_external_payload(payload)
        return SummaryResponse(data=result)
    except ValidationError as exc:
        logger.warning("External summary validation failed: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AppError as exc:
        logger.exception("External summary generation failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
