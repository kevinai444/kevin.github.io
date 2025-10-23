.PHONY: install test run clean help

help:
	@echo "Topic Understanding Service - Makefile Commands"
	@echo "================================================"
	@echo "install     - Install dependencies"
	@echo "test        - Run all tests"
	@echo "run         - Run the main service"
	@echo "example     - Run example scripts"
	@echo "clean       - Clean up generated files"
	@echo "setup       - Initial setup (copy .env.example)"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

setup:
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "Created .env file. Please edit it with your API keys."; \
	else \
		echo ".env file already exists."; \
	fi

test:
	python -m unittest discover tests -v

test-coverage:
	python -m pytest tests/ --cov=src --cov-report=html --cov-report=term

run:
	python -m src.main

example:
	python examples/basic_usage.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf dist build htmlcov .coverage .pytest_cache

format:
	black src/ tests/ examples/

lint:
	flake8 src/ tests/ examples/ --max-line-length=120

type-check:
	mypy src/
