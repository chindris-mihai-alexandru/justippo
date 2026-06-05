.PHONY: dev dev-build test-backend test-frontend test-e2e lint format seed clean logs

# ── Local Development ─────────────────────────────────────────────────────────
dev:
	docker compose up --watch

dev-build:
	docker compose up --build --watch

# ── Testing ───────────────────────────────────────────────────────────────────
test-backend:
	docker compose exec backend pytest backend/tests/ -v

test-frontend:
	cd frontend && npm run test

test-e2e:
	cd frontend && npx playwright test

# ── Lint & Format ─────────────────────────────────────────────────────────────
lint:
	ruff check backend/
	cd frontend && npm run lint

format:
	ruff format backend/
	cd frontend && npm run format

# ── Data ──────────────────────────────────────────────────────────────────────
seed:
	HINDSIGHT_API_URL=http://localhost:8600 python3 scripts/seed_documents.py

seed-multilingual:
	HINDSIGHT_API_URL=http://localhost:8600 python3 scripts/seed_documents.py --multilingual

# ── Utilities ─────────────────────────────────────────────────────────────────
logs:
	docker compose logs -f

clean:
	docker compose down -v --remove-orphans
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -name "*.pyc" -delete
