.PHONY: setup test seed api web
setup:
	cd backend && python -m pip install -e '.[test]'
	cd frontend && npm install

test:
	cd backend && pytest

seed:
	cd backend && python scripts/seed_ncert.py

api:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

web:
	cd frontend && npm run dev -- --host 0.0.0.0
