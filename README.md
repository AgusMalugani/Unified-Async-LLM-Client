
---

## 🚀 Cómo levantar el proyecto

### 1. Requisitos

- **Python 3.12 o superior** → `python --version`
- **VS Code** con la extensión *Python*
- (Opcional) API key de **OpenAI** y/o **Anthropic**. 

### 2. Crear y activar el entorno virtual

Un entorno virtual (`.venv`) es como el `node_modules` de Node: las librerías quedan dentro del proyecto y no en toda la PC.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> Si PowerShell no te deja activarlo:
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` y volvé a activar.

**Mac / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Vas a ver `(.venv)` al principio de la terminal: eso significa que está activo.

### 3. Instalar las dependencias

```bash
pip install -r requirements.txt
```

| Librería | Para qué sirve | En Node sería… |
|---|---|---|
| `openai` | SDK oficial para hablar con los modelos de OpenAI (ChatGPT) | `openai` |
| `anthropic` | SDK oficial para hablar con los modelos de Anthropic (Claude) | `@anthropic-ai/sdk` |
| `pydantic` | Valida y tipa los datos | `zod` |
| `pydantic-settings` | Lee las variables del `.env` | `dotenv` + `zod` |
| `httpx` | Pedidos HTTP async (lo usamos con PokeAPI) | `fetch` / `axios` |

### 4. Crear el archivo `.env`

Copiá el ejemplo y completalo:

```powershell
copy .env.example .env      # Windows
cp .env.example .env        # Mac / Linux
```

```env
# Proveedor activo: openai | anthropic | mock (mock no necesita key)
LLM_PROVIDER=mock
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-6-luna
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-haiku-5-5
```

⚠️ El `.env` tiene que estar **en la misma carpeta desde donde corrés `python`** (junto a `main.py`). Si no lo encuentra, el programa usa `mock` por defecto sin avisar.

🔒 El `.env` **nunca se sube a GitHub** (ya está en el `.gitignore`). Solo se sube `.env.example`, sin keys reales.

### 5. Correr

```bash
# La app: pregunta "¿Qué es la entropía?" en modo normal y en streaming
python main.py

# Las demos de la primera parte de la clase
python demo-clase/01_sync_vs_async.py
python demo-clase/02_gather_timeout.py
```

Para cambiar de proveedor: editá `LLM_PROVIDER` en el `.env` (`mock` → `openai` → `anthropic`) y volvé a correr `python main.py`. **El código no cambia.**

---
### Cómo se conectan

```
main.py ──► fabrica.crear_cliente() ──► lee LLM_PROVIDER del .env (config.py)
                     │
         ┌───────────┼─────────────┐
         ▼           ▼             ▼
   OpenAIClient  AnthropicClient  MockClient     ← los 3 cumplen BaseLLMClient (base.py)
         │           │             │
         └───────────┴─────────────┘
                     ▼
     generate()  →  ModelResponse (schemas.py)
     stream()    →  pedacitos de texto, uno por uno
```

`main.py` no sabe qué proveedor usa: solo sabe que el cliente tiene `generate()` y `stream()`.

---
### 5. SDK y los dos proveedores

Un **SDK** es la librería oficial que te da cada empresa para usar su API sin armar los pedidos HTTP a mano.

- **OpenAI** es la empresa que hace ChatGPT.
- **Anthropic** es la empresa que hace Claude.

| | OpenAI | Anthropic |
|---|---|---|
| Cliente | `AsyncOpenAI()` | `AsyncAnthropic()` |
| Pedir respuesta | `client.chat.completions.create(...)` | `client.messages.create(...)` |
| Leer el texto | `resp.choices[0].message.content` | `resp.content[0].text` |
| Prompt de sistema | va dentro de `messages` | parámetro aparte: `system=...` |
| Máximo de tokens | `max_completion_tokens` (opcional) | `max_tokens` (**obligatorio**) |
| Streaming | `stream=True` | `client.messages.stream(...)` |

### 6. Patrón Factory y cliente Mock

- **Factory** (`fabrica.py`): una función decide qué objeto crear (`crear_cliente()` mira `LLM_PROVIDER`). El resto del código no se entera.

### 7. Resiliencia: errores y reintentos

`generar_con_reintentos()` en `fabrica.py`:

- **Timeout** de 30 s con `asyncio.timeout(30)`.
- **Errores temporales** (429 *rate limit*, problemas de red, timeout): espera y reintenta, cada vez el doble (2 s, 4 s…). Esto se llama **backoff exponencial**.
- **Errores que no se arreglan reintentando** (por ejemplo una API key inválida → `AuthenticationError`): avisa con un mensaje y **no rompe el programa**.

### 8. Streaming

En vez de esperar la respuesta completa, la mostramos **pedacito por pedacito** apenas llega (como escribe ChatGPT):

```python
async for pedazo in cliente.stream(mensajes, params):
    print(pedazo, end="", flush=True)
```

---

## 🧯 Errores comunes

| Problema | Causa | Solución |
|---|---|---|
| `python` no se reconoce | Python no está en el PATH | Reinstalá Python tildando *Add to PATH* |
| `No module named 'openai'` | El `.venv` no está activo o faltó instalar | Activá el `.venv` y corré `pip install -r requirements.txt` |
| Responde `[mock]` aunque pusiste `anthropic` | No encuentra el `.env` | El `.env` tiene que estar junto a `main.py` y correr desde esa carpeta |
| `Falta ANTHROPIC_API_KEY en el .env` | La variable está vacía o mal escrita | Revisá el nombre exacto en el `.env` |
| `AuthenticationError` (401) | Key inválida, vencida o cortada | Generá una nueva key en la consola del proveedor |
| `RateLimitError` (429) / sin crédito | Demasiados pedidos o cuenta sin saldo | Esperá, o cargá crédito en la cuenta |

---

## 🔒 Seguridad de las API keys

- Las keys van **solo** en el `.env`. Nunca en el código, nunca en capturas, nunca en GitHub.
- Si una key se filtró: **revocala** en la consola del proveedor y generá otra.
- Paso a paso para sacar las keys: ver el PDF **Guía API Keys Claude / OpenAI** que compartimos en la clase.
