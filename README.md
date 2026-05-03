# AI Platform

API modular para interactuar con modelos LLM locales y remotos.

## Requisitos

- Python 3.11+
- [Ollama](https://ollama.com) instalado y corriendo

## Setup

```bash
# 1. Clonar / entrar al directorio
cd ai-platform

# 2. Crear entorno virtual
python3 -m venv .venv
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env si tu Ollama corre en otro puerto o querés otro modelo por defecto

# 5. Asegurarse de que Ollama esté corriendo con un modelo descargado
ollama serve                  # en otra terminal si no está como servicio
ollama pull llama3.2          # solo la primera vez
```

## Correr la API

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/health` | Estado de la API |
| POST | `/api/v1/chat` | Enviar prompt al LLM |
| GET | `/docs` | Swagger UI (automático) |

## Probar el endpoint

```bash
# Health check
curl http://localhost:8000/health

# Chat básico
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Qué es Python en una línea?"}' | python3 -m json.tool

# Chat con modelo específico
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hola", "model": "mistral"}' | python3 -m json.tool
```

## Estructura del proyecto

```
ai-platform/
├── api/
│   ├── routes/chat.py      # Rutas FastAPI (solo HTTP)
│   └── schemas/chat.py     # Request/Response models
├── core/
│   └── config.py           # Settings desde .env
├── llm/
│   ├── base.py             # Interfaz abstracta LLMProvider
│   └── providers/
│       └── ollama_provider.py
├── main.py                 # Entry point
├── requirements.txt
└── .env.example
```

## Agregar un nuevo provider

1. Crear `llm/providers/nuevo_provider.py` implementando `LLMProvider`
2. Instanciar el nuevo provider en `api/routes/chat.py`

No hay que modificar nada más.
