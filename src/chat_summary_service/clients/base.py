from abc import ABC, abstractmethod

from ..domain.models import SummaryTopic


class ChatLLMClient(ABC):
    provider_name: str
    model_name: str

    @abstractmethod
    async def generate_topics(self, *, system_prompt: str, user_prompt: str) -> list[SummaryTopic]:
        raise NotImplementedError
