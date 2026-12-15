.PHONY: setup install services migrate dev test status down

setup: install migrate
	@echo "Ready. Run make dev and open http://127.0.0.1:5173"

install:
	cd backend && uv sync --locked
	cd web && npm ci --no-fund --no-audit

.env:
	@umask 077 && python3 -c "from pathlib import Path; import secrets; Path('.env').open('x').write('POSTGRES_PASSWORD=' + secrets.token_hex(32) + '\n')"

services: .env
	docker compose up -d --wait

migrate: services
	cd backend && .venv/bin/alembic upgrade head

dev: migrate
	bash scripts/dev.sh

test: migrate
	cd backend && .venv/bin/alembic check
	cd backend && .venv/bin/ruff check . && .venv/bin/ruff format --check .
	cd backend && .venv/bin/pytest -q
	cd web && npm test && npm run build

status:
	docker compose ps
	curl --fail --silent --show-error http://127.0.0.1:8000/api/health
	@echo

down:
	docker compose down
