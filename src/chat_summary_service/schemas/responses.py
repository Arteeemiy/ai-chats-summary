from pydantic import BaseModel, Field

from ..domain.models import SummaryResult, SummaryTopic


class TopicsEnvelope(BaseModel):
    topics: list[SummaryTopic] = Field(default_factory=list)


class SummaryResponse(BaseModel):
    success: bool = True
    data: list[SummaryResult]
    error: str | None = None
