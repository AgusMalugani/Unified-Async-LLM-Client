"""Modelos de datos con Pydantic (son como los schemas de Zod en TypeScript).

Pydantic revisa los datos al crearlos: si algo no cumple, lanza un error.
"""

from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Un mensaje de la conversación."""

    role: Literal["system", "user", "assistant"]  # solo acepta estos 3 valores
    content: str = Field(min_length=1)  # el texto no puede estar vacío


class GenerationParams(BaseModel):
    """Parámetros para pedir una respuesta al modelo."""

    # None = no se manda (los modelos nuevos de OpenAI solo aceptan 1 y Anthropic ya no la acepta)
    temperature: float | None = Field(default=None, ge=0, le=2)  # ge = mayor o igual, le = menor o igual
    max_tokens: int = Field(default=300, gt=0)  # gt = mayor que


class ModelResponse(BaseModel):
    """La respuesta, con el mismo formato venga de OpenAI, Anthropic o el mock."""

    provider: str
    content: str
