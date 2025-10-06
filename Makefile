.PHONY: help install dev-install up down migrate seed test lint format clean checks

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)Latzu Platform - Available Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-15s$(NC) %s\n", $$1, $$2}'

install: ## Install production dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	poetry install --no-dev

dev-install: ## Install development dependencies
	@echo "$(BLUE)Installing development dependencies...$(NC)"
	poetry install
	poetry run pre-commit install

up: ## Neo4j Aura (cloud) - no need to start
	@echo "$(GREEN)✓ Using Neo4j Aura (cloud) - already running$(NC)"
	@echo "$(BLUE)URI: neo4j+s://4fafdec1.databases.neo4j.io$(NC)"

down: ## Neo4j Aura (cloud) - no need to stop
	@echo "$(YELLOW)Using Neo4j Aura (cloud) - managed service$(NC)"

migrate: ## Run database migrations
	@echo "$(BLUE)Running migrations...$(NC)"
	poetry run python scripts/migrate.py

seed: ## Seed development data
	@echo "$(BLUE)Seeding development data...$(NC)"
	poetry run python scripts/seed.py

reset: ## Reset database (clean + migrate + seed)
	@echo "$(YELLOW)⚠️  WARNING: This will delete all data in Neo4j Aura!$(NC)"
	@echo "$(YELLOW)Press Ctrl+C to cancel, or Enter to continue...$(NC)"
	@read dummy
	poetry run python -c "from packages.core.db import get_driver; driver = get_driver(); driver.session().run('MATCH (n) DETACH DELETE n')"
	poetry run python scripts/migrate.py
	poetry run python scripts/seed.py
	@echo "$(GREEN)✓ Database reset complete$(NC)"

test: ## Run all tests
	@echo "$(BLUE)Running tests...$(NC)"
	poetry run pytest

test-unit: ## Run unit tests only
	@echo "$(BLUE)Running unit tests...$(NC)"
	poetry run pytest -m unit

test-integration: ## Run integration tests only
	@echo "$(BLUE)Running integration tests...$(NC)"
	poetry run pytest -m integration

test-cov: ## Run tests with coverage report
	@echo "$(BLUE)Running tests with coverage...$(NC)"
	poetry run pytest --cov-report=html
	@echo "$(GREEN)✓ Coverage report: htmlcov/index.html$(NC)"

lint: ## Run linters (ruff)
	@echo "$(BLUE)Running linters...$(NC)"
	poetry run ruff check .

lint-fix: ## Fix linting issues automatically
	@echo "$(BLUE)Fixing linting issues...$(NC)"
	poetry run ruff check --fix .

format: ## Format code with black
	@echo "$(BLUE)Formatting code...$(NC)"
	poetry run black .

format-check: ## Check code formatting
	@echo "$(BLUE)Checking code formatting...$(NC)"
	poetry run black --check .

type-check: ## Run type checking with mypy
	@echo "$(BLUE)Running type checker...$(NC)"
	poetry run mypy packages apps scripts

checks: ## Run system health checks
	@echo "$(BLUE)Running system checks...$(NC)"
	poetry run python scripts/checks.py

quality: lint type-check format-check ## Run all quality checks
	@echo "$(GREEN)✓ All quality checks passed$(NC)"

clean: ## Clean generated files
	@echo "$(YELLOW)Cleaning generated files...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf dist/ build/ htmlcov/ .coverage
	@echo "$(GREEN)✓ Clean complete$(NC)"

dev: migrate seed ## Start development environment
	@echo "$(GREEN)✓ Development environment ready!$(NC)"
	@echo "$(BLUE)Using Neo4j Aura (cloud)$(NC)"
	@echo "$(BLUE)Run 'make api' to start FastAPI server$(NC)"

api: ## Start FastAPI development server (E2)
	@echo "$(BLUE)Starting FastAPI server...$(NC)"
	poetry run uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

shell: ## Open IPython shell with context
	@echo "$(BLUE)Opening IPython shell...$(NC)"
	poetry run ipython

logs: ## Show Neo4j logs (Aura - use web console)
	@echo "$(BLUE)Neo4j Aura logs available at:$(NC)"
	@echo "$(GREEN)https://console.neo4j.io$(NC)"

.DEFAULT_GOAL := help
