"""Punto de entrada: pregunta "¿Qué es la entropía?" en modo normal y en streaming.

Correr:  python main.py
Cambiá LLM_PROVIDER en el .env (openai | anthropic | mock) y volvé a correr: este archivo no cambia.
"""

import asyncio

from fabrica import crear_cliente, generar_con_reintentos
from schemas import ChatMessage, GenerationParams


async def main():
    try:
        cliente = crear_cliente()
    except ValueError as error:  # por ejemplo: falta la API key
        print(f"❌ {error}")
        return

    mensajes = [
        ChatMessage(
            role="system",
            content="Sos un profesor de física. Respondé en dos oraciones.",
        ),
        ChatMessage(role="user", content="¿Qué es la entropía?"),
    ]
    params = GenerationParams(max_tokens=1000)  # sin temperature: cada modelo usa su valor por defecto

    # 1) Modo normal: esperamos la respuesta completa
    print("--- Modo normal ---")
    respuesta = await generar_con_reintentos(cliente, mensajes, params)
    if respuesta:
        print(f"[{respuesta.provider}] {respuesta.content}")

    # 2) Modo streaming: mostramos cada pedacito apenas llega
    print("\n--- Modo streaming ---")
    try:
        async for pedazo in cliente.stream(mensajes, params):
            print(
                pedazo, end="", flush=True
            )  # end="": no salta de línea; flush: muestra ya
        print()
    except Exception as error:
        print(f"\n❌ Se cortó el streaming: {type(error).__name__}")


if __name__ == "__main__":
    asyncio.run(main())  # arranca el event loop y ejecuta main()
