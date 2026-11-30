.PHONY: install lint format typecheck test check

PYTHON := .venv/bin/python

install:
	python3 -m venv .venv
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e ".[dev]"

lint:
	.venv/bin/ruff check src tests

format:
	.venv/bin/ruff format src tests

typecheck:
	.venv/bin/mypy src tests

test:
	.venv/bin/pytest --cov=nico_trading --cov-report=term-missing

check: lint typecheck test
