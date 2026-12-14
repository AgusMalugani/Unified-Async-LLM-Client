"""Cliente real de OpenAI."""

from openai import AsyncOpenAI

from base import BaseLLMClient
from config import settings
from schemas import ModelResponse


def opciones(params):
    """Arma los parámetros opcionales del pedido según lo que pidió el usuario."""
    # max_completion_tokens incluye los tokens que el modelo usa para "pensar" (razonamiento):
    # si es muy chico, se gasta todo pensando y la respuesta llega vacía
    extra = {"max_completion_tokens": params.max_tokens}
    # ⚠️ Los modelos nuevos de OpenAI (de gpt-5 en adelante) solo aceptan temperature=1.
    #    Si mandás otro valor (ej. 0.5), la API responde error 400 "Unsupported value".
    #    Por eso solo la mandamos si alguien la pidió (útil con modelos viejos como gpt-4o-mini).
    if params.temperature is not None:
        extra["temperature"] = params.temperature
    return extra


class OpenAIClient(BaseLLMClient):
    def __init__(self):
        # AsyncOpenAI es la versión asíncrona del SDK (la que se usa con await)
        self.client = AsyncOpenAI(api_key=settings.openai_api_key.get_secret_value())
        self.model = settings.openai_model

    async def generate(self, messages, params):
        resp = await self.client.chat.completions.create(
            model=self.model,
            messages=[m.model_dump() for m in messages],  # Pydantic → dict
            **opciones(params),  # ** desarma el diccionario en parámetros (≈ ...spread de JS)
        )
        texto = resp.choices[0].message.content or ""  # en OpenAI el texto viene en choices[0].message.content
        return ModelResponse(provider="openai", content=texto)

    async def stream(self, messages, params):
        respuesta = await self.client.chat.completions.create(
            model=self.model,
            messages=[m.model_dump() for m in messages],
            stream=True,  # pedimos la respuesta de a pedazos
            **opciones(params),
        )
        async for chunk in respuesta:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
