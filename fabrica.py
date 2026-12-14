"""fabrica.py · VERSIÓN 2 (definitiva): elige el cliente según el .env + reintentos.

Qué cambió respecto a la versión 1 (versiones/fabrica_v1_solo_mock.py):
  1. crear_cliente() ya no devuelve siempre el mock: lee LLM_PROVIDER del .env
     y crea el cliente de OpenAI, de Anthropic o el mock (patrón Factory).
  2. Antes de crear un cliente real, revisa que exista su API key en el .env.
  3. generar_con_reintentos() ahora tiene timeout de 30 s y reintenta ante
     errores temporales (429, red, timeout), esperando cada vez el doble.
  4. Si el error no tiene arreglo (por ejemplo, una key inválida), avisa y
     devuelve None: el programa no se cae.
Las líneas nuevas están marcadas con  # 🆕 v2
"""

import asyncio  # 🆕 v2: para el timeout y las esperas entre reintentos

import anthropic  # 🆕 v2: para reconocer los errores de cada SDK
import openai  # 🆕 v2

from base import BaseLLMClient
from cliente_anthropic import AnthropicClient  # 🆕 v2: clientes reales
from cliente_openai import OpenAIClient  # 🆕 v2
from config import settings  # 🆕 v2: para leer LLM_PROVIDER y las keys
from schemas import ModelResponse


def crear_cliente() -> BaseLLMClient:
    """Mira LLM_PROVIDER en el .env y devuelve el cliente que corresponde."""
    proveedor = settings.llm_provider  # 🆕 v2: antes siempre era el mock

    if proveedor == "openai":  # 🆕 v2
        if not settings.openai_api_key:  # 🆕 v2: avisa si falta la key
            raise ValueError("Falta OPENAI_API_KEY en el .env")
        return OpenAIClient()

    if proveedor == "anthropic":  # 🆕 v2
        if not settings.anthropic_api_key:
            raise ValueError("Falta ANTHROPIC_API_KEY en el .env")
        return AnthropicClient()

    # if proveedor == "mock":  # igual que en la v1
    #     return MockClient()

    raise ValueError(
        f"Proveedor desconocido: {proveedor}. Usá openai, anthropic o mock"
    )  # 🆕 v2


# 🆕 v2: errores "temporales", en los que vale la pena esperar y volver a intentar
ERRORES_TEMPORALES = (
    openai.RateLimitError,  # 429: demasiados pedidos
    openai.APIConnectionError,  # problema de red (incluye timeouts del SDK)
    anthropic.RateLimitError,
    anthropic.APIConnectionError,
    TimeoutError,  # nuestro propio timeout
)


async def generar_con_reintentos(
    cliente, messages, params, intentos=3
) -> ModelResponse | None:
    """Pide la respuesta; si hay un error temporal, espera y reintenta. Nunca rompe el programa."""
    for intento in range(
        1, intentos + 1
    ):  # 🆕 v2: hasta 3 intentos (en la v1 era uno solo)
        try:
            async with asyncio.timeout(30):  # 🆕 v2: si tarda más de 30 s, cortamos
                return await cliente.generate(messages, params)  # igual que en la v1

        except ERRORES_TEMPORALES as error:  # 🆕 v2
            print(
                f"⚠️  Error temporal ({type(error).__name__}). Intento {intento} de {intentos}: {error}"
            )
            if intento < intentos:
                espera = (
                    2**intento
                )  # 2, 4 segundos... (backoff exponencial: cada vez esperamos el doble)
                await asyncio.sleep(espera)

        except (openai.APIError, anthropic.APIError) as error:  # 🆕 v2
            # Ej.: API key inválida. Reintentar no sirve: avisamos y seguimos
            print(f"❌ Error del proveedor: {type(error).__name__}: {error}")
            return None

    print("❌ No hubo respuesta después de varios intentos")  # 🆕 v2
    return None
