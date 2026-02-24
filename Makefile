# =============================================================================
# Finova - Makefile
# Common development and deployment tasks
# =============================================================================

.PHONY: help install dev prod stop clean test lint build deploy

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)Finova Loan Management System$(NC)"
	@echo "================================"
	@echo ""
	@echo "$(GREEN)Development Commands:$(NC)"
	@echo "  make install          Install all dependencies"
	@echo "  make dev              Start development environment"
	@echo "  make dev-logs         View development logs"
	@echo "  make dev-stop         Stop development environment"
	@echo ""
	@echo "$(GREEN)Production Commands:$(NC)"
	@echo "  make prod             Start production environment"
	@echo "  make prod-logs        View production logs"
	@echo "  make prod-stop        Stop production environment"
	@echo ""
	@echo "$(GREEN)Testing & Quality:$(NC)"
	@echo "  make test             Run all tests"
	@echo "  make test-backend     Run backend tests only"
	@echo "  make test-frontend    Run frontend tests only"
	@echo "  make lint             Run linting on all code"
	@echo "  make format           Format all code"
	@echo ""
	@echo "$(GREEN)Build & Deploy:$(NC)"
	@echo "  make build            Build Docker images"
	@echo "  make push             Push images to registry"
	@echo "  make deploy           Deploy to production"
	@echo ""
	@echo "$(GREEN)Maintenance:$(NC)"
	@echo "  make clean            Clean up Docker resources"
	@echo "  make backup           Backup database"
	@echo "  make restore          Restore database"
	@echo "  make shell-backend    Open shell in backend container"
	@echo "  make shell-frontend   Open shell in frontend container"
	@echo "  make logs             View all logs"

# =============================================================================
# Installation
# =============================================================================

install: install-backend install-frontend ## Install all dependencies
	@echo "$(GREEN)✓ All dependencies installed$(NC)"

install-backend: ## Install backend dependencies
	@echo "$(BLUE)Installing backend dependencies...$(NC)"
	cd src/backend && pip install -r requirements.txt

install-frontend: ## Install frontend dependencies
	@echo "$(BLUE)Installing frontend dependencies...$(NC)"
	cd src/frontend && npm install

# =============================================================================
# Development
# =============================================================================

dev: ## Start development environment with Docker
	@echo "$(BLUE)Starting development environment...$(NC)"
	docker-compose -f docker-compose.dev.yml up -d
	@echo "$(GREEN)✓ Development environment started$(NC)"
	@echo "$(YELLOW)Backend: http://localhost:8000$(NC)"
	@echo "$(YELLOW)Frontend: http://localhost:3000$(NC)"
	@echo "$(YELLOW)pgAdmin: http://localhost:5050$(NC)"

dev-logs: ## View development logs
	docker-compose -f docker-compose.dev.yml logs -f

dev-stop: ## Stop development environment
	@echo "$(BLUE)Stopping development environment...$(NC)"
	docker-compose -f docker-compose.dev.yml down
	@echo "$(GREEN)✓ Development environment stopped$(NC)"

dev-clean: ## Stop and remove all development containers and volumes
	@echo "$(RED)Removing all development data...$(NC)"
	docker-compose -f docker-compose.dev.yml down -v
	@echo "$(GREEN)✓ Development environment cleaned$(NC)"

# =============================================================================
# Production
# =============================================================================

prod: ## Start production environment
	@echo "$(BLUE)Starting production environment...$(NC)"
	docker-compose -f docker-compose.prod.yml up -d
	@echo "$(GREEN)✓ Production environment started$(NC)"

prod-logs: ## View production logs
	docker-compose -f docker-compose.prod.yml logs -f

prod-stop: ## Stop production environment
	@echo "$(BLUE)Stopping production environment...$(NC)"
	docker-compose -f docker-compose.prod.yml down
	@echo "$(GREEN)✓ Production environment stopped$(NC)"

prod-update: ## Update production with latest images
	@echo "$(BLUE)Updating production environment...$(NC)"
	docker-compose -f docker-compose.prod.yml pull
	docker-compose -f docker-compose.prod.yml up -d
	docker system prune -f
	@echo "$(GREEN)✓ Production environment updated$(NC)"

# =============================================================================
# Testing
# =============================================================================

test: test-backend test-frontend ## Run all tests
	@echo "$(GREEN)✓ All tests completed$(NC)"

test-backend: ## Run backend tests
	@echo "$(BLUE)Running backend tests...$(NC)"
	cd src/backend && pytest -v

test-frontend: ## Run frontend tests
	@echo "$(BLUE)Running frontend tests...$(NC)"
	cd src/frontend && npm test

test-coverage: ## Run tests with coverage report
	@echo "$(BLUE)Running tests with coverage...$(NC)"
	cd src/backend && pytest --cov=app --cov-report=html --cov-report=term
	@echo "$(GREEN)✓ Coverage report generated in src/backend/htmlcov/$(NC)"

# =============================================================================
# Code Quality
# =============================================================================

lint: lint-backend lint-frontend ## Run linting on all code
	@echo "$(GREEN)✓ Linting completed$(NC)"

lint-backend: ## Run Python linting
	@echo "$(BLUE)Linting Python code...$(NC)"
	cd src/backend && flake8 .
	cd src/backend && mypy app/

lint-frontend: ## Run JavaScript/TypeScript linting
	@echo "$(BLUE)Linting JavaScript/TypeScript code...$(NC)"
	cd src/frontend && npm run lint

format: format-backend format-frontend ## Format all code
	@echo "$(GREEN)✓ Formatting completed$(NC)"

format-backend: ## Format Python code
	@echo "$(BLUE)Formatting Python code...$(NC)"
	cd src/backend && black .
	cd src/backend && isort .

format-frontend: ## Format JavaScript/TypeScript code
	@echo "$(BLUE)Formatting JavaScript/TypeScript code...$(NC)"
	cd src/frontend && npm run format

# =============================================================================
# Building
# =============================================================================

build: build-backend build-frontend ## Build all Docker images
	@echo "$(GREEN)✓ All images built$(NC)"

build-backend: ## Build backend Docker image
	@echo "$(BLUE)Building backend image...$(NC)"
	docker build -t finova/backend:latest ./src/backend --target production

build-frontend: ## Build frontend Docker image
	@echo "$(BLUE)Building frontend image...$(NC)"
	docker build -t finova/frontend:latest ./src/frontend --target production

# =============================================================================
# Deployment
# =============================================================================

push: ## Push images to container registry
	@echo "$(BLUE)Pushing images to registry...$(NC)"
	docker push finova/backend:latest
	docker push finova/frontend:latest
	@echo "$(GREEN)✓ Images pushed$(NC)"

deploy: ## Deploy to production (requires SSH setup)
	@echo "$(BLUE)Deploying to production...$(NC)"
	ssh finova-prod "cd /opt/finova && make prod-update"
	@echo "$(GREEN)✓ Deployed to production$(NC)"

# =============================================================================
# Maintenance
# =============================================================================

clean: ## Clean up Docker resources
	@echo "$(RED)Cleaning up Docker resources...$(NC)"
	docker system prune -f
	docker volume prune -f
	@echo "$(GREEN)✓ Cleanup completed$(NC)"

backup: ## Backup database
	@echo "$(BLUE)Backing up database...$(NC)"
	@mkdir -p backups
	docker-compose -f docker-compose.prod.yml exec -T postgres pg_dump -U finova finova_db > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)✓ Database backup created$(NC)"

restore: ## Restore database (usage: make restore FILE=backups/backup_YYYYMMDD_HHMMSS.sql)
	@if [ -z "$(FILE)" ]; then \
		echo "$(RED)Error: Please specify FILE parameter$(NC)"; \
		echo "Usage: make restore FILE=backups/backup_YYYYMMDD_HHMMSS.sql"; \
		exit 1; \
	fi
	@echo "$(BLUE)Restoring database from $(FILE)...$(NC)"
	docker-compose -f docker-compose.prod.yml exec -T postgres psql -U finova finova_db < $(FILE)
	@echo "$(GREEN)✓ Database restored$(NC)"

# =============================================================================
# Shell Access
# =============================================================================

shell-backend: ## Open shell in backend container
	docker-compose -f docker-compose.dev.yml exec backend /bin/sh

shell-frontend: ## Open shell in frontend container
	docker-compose -f docker-compose.dev.yml exec frontend /bin/sh

shell-db: ## Open PostgreSQL shell
	docker-compose -f docker-compose.dev.yml exec postgres psql -U finova finova_db

# =============================================================================
# Logs
# =============================================================================

logs: ## View all logs
	docker-compose -f docker-compose.dev.yml logs -f

logs-backend: ## View backend logs
	docker-compose -f docker-compose.dev.yml logs -f backend

logs-frontend: ## View frontend logs
	docker-compose -f docker-compose.dev.yml logs -f frontend

logs-db: ## View database logs
	docker-compose -f docker-compose.dev.yml logs -f postgres

# =============================================================================
# Utilities
# =============================================================================

status: ## Check container status
	@echo "$(BLUE)Container Status:$(NC)"
	docker-compose -f docker-compose.dev.yml ps

db-migrate: ## Run database migrations
	@echo "$(BLUE)Running database migrations...$(NC)"
	cd src/backend && alembic upgrade head
	docker-compose -f docker-compose.dev.yml exec backend python init_database.py

seed: ## Seed database with sample data
	@echo "$(BLUE)Seeding database...$(NC)"
	docker-compose -f docker-compose.dev.yml exec backend python -c "from app.database import seed_data; seed_data()"

ollama-pull: ## Pull required Ollama models
	@echo "$(BLUE)Pulling Ollama models...$(NC)"
	docker-compose -f docker-compose.dev.yml exec ollama ollama pull mistral
	docker-compose -f docker-compose.dev.yml exec ollama ollama pull nomic-embed-text
	@echo "$(GREEN)✓ Models pulled$(NC)"
