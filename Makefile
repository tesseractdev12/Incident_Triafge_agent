.PHONY: install dev test lint clean

install:
	pip install -r requirements.txt

dev:
	cp -n .env.example .env || true
	mkdir -p data
	uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest tests/ -v

lint:
	ruff check backend/ tests/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -f data/incidents.db
