"""El "contrato" que tienen que cumplir todos los clientes (como una interface en TS)."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from schemas import ChatMessage, GenerationParams, ModelResponse


class BaseLLMClient(ABC):
    """Todo cliente de LLM tiene que tener estos dos métodos."""

    @abstractmethod
    async def generate(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> ModelResponse:
        """Devuelve la respuesta completa de una vez."""

    @abstractmethod
    def stream(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> AsyncIterator[str]:
        """Devuelve la respuesta de a pedacitos (streaming)."""
