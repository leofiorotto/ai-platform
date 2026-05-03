.PHONY: dev run install docker-up docker-down docker-build pull-models

# ── local dev ────────────────────────────────────────────────────────────────
install:
	python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

dev:
	.venv/bin/uvicorn main:app --reload --host 0.0.0.0 --port 8000

run:
	.venv/bin/gunicorn main:app -w 2 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# ── docker ───────────────────────────────────────────────────────────────────
docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f api

# ── ollama models ─────────────────────────────────────────────────────────────
pull-models:
	ollama pull llama3.2
	ollama pull nomic-embed-text
