"""Cliente real de Anthropic (Claude)."""

from anthropic import NOT_GIVEN, AsyncAnthropic

from base import BaseLLMClient
from config import settings
from schemas import ModelResponse


def separar_system(messages):
    """Anthropic recibe el mensaje "system" aparte, no dentro de la lista."""
    system = " ".join(m.content for m in messages if m.role == "system")
    resto = [
        m.model_dump() for m in messages if m.role != "system"
    ]  # model_dump(): Pydantic → dict
    return (
        system or NOT_GIVEN,
        resto,
    )  # NOT_GIVEN: "no mandes este parámetro" si no hay system


class AnthropicClient(BaseLLMClient):
    def __init__(self):
        # AsyncAnthropic es la versión asíncrona del SDK (la que se usa con await)
        self.client = AsyncAnthropic(
            api_key=settings.anthropic_api_key.get_secret_value()
        )
        self.model = settings.anthropic_model

    async def generate(self, messages, params):
        system, resto = separar_system(messages)
        resp = await self.client.messages.create(
            model=self.model,
            system=system,
            messages=resto,
            max_tokens=params.max_tokens,  # en Anthropic es obligatorio
            # Ojo: la API actual de Anthropic ya no acepta temperature, por eso no lo mandamos
        )
        texto = resp.content[0].text  # en Anthropic el texto viene en content[0].text
        return ModelResponse(provider="anthropic", content=texto)

    async def stream(self, messages, params):
        system, resto = separar_system(messages)
        async with self.client.messages.stream(
            model=self.model,
            system=system,
            messages=resto,
            max_tokens=params.max_tokens,
        ) as respuesta:
            async for pedazo in respuesta.text_stream:
                yield pedazo
