# Short commands for the session. Run "make install" once first.
PY = .venv/bin

.PHONY: install run test lint format

install:
	python3 -m venv .venv
	$(PY)/pip install -r requirements.txt

run:
	$(PY)/uvicorn app.main:app --reload

test:
	$(PY)/pytest -v

lint:
	$(PY)/ruff check .
	$(PY)/ruff format --check .

format:
	$(PY)/ruff check --fix .
	$(PY)/ruff format .
