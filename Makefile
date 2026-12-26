.PHONY: setup test seed api web deploy down
setup:
	cd backend && python -m pip install -e '.[test]'
	cd frontend && npm ci

test:
	cd backend && pytest
	cd frontend && npm test && npm run build

seed:
	cd backend && python scripts/seed_ncert.py

api:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

web:
	cd frontend && npm run dev -- --host 0.0.0.0

deploy:
	docker compose config
	docker compose up -d --build

down:
	docker compose down
